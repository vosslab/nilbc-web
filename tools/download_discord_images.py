#!/usr/bin/env python3
"""Save original image attachments from one authorized Discord channel."""

import argparse
import collections.abc
import datetime
import hashlib
import http.client
import io
import json
import os
import pathlib
import random
import re
import subprocess
import tempfile
import time
import urllib.parse
import zoneinfo

import PIL.Image


ID_PATTERN = re.compile(r'[0-9]{1,20}')
IMAGE_SUFFIXES = {'.avif', '.bmp', '.gif', '.jpeg', '.jpg', '.png', '.tif', '.tiff', '.webp'}
CDN_HOSTS = {'cdn.discordapp.com', 'media.discordapp.net'}
CLUB_ZONE = zoneinfo.ZoneInfo('America/Chicago')
MAX_IMAGE_BYTES = 32 * 1024 * 1024


#============================================
def parse_after(value: str) -> datetime.datetime:
	"""Convert a whole excluded Central calendar date to the next midnight."""
	if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
		raise argparse.ArgumentTypeError('use YYYY-MM-DD')
	next_day = datetime.date.fromisoformat(value) + datetime.timedelta(days=1)
	cutoff = datetime.datetime.combine(next_day, datetime.time.min, CLUB_ZONE)
	return cutoff


#============================================
def read_discord(action: str, channel_id: str, *options: str) -> dict:
	"""Call the managed Hermes CLI without handling any credentials."""
	time.sleep(random.random())
	command = ['hermes', 'discord', 'read', action, '--channel-id', channel_id, *options]
	result = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
	if result.returncode != 0:
		raise RuntimeError(f'Hermes {action} failed for channel {channel_id} (exit {result.returncode})')
	return json.loads(result.stdout)


#============================================
def fetch_posts(channel_id: str, cutoff: datetime.datetime) -> collections.abc.Iterator[dict]:
	"""Page backwards from the newest direct message until crossing midnight."""
	cursor = None
	while True:
		options = ('--before', cursor) if cursor is not None else ()
		page = read_discord('fetch_messages', channel_id, '--limit', '100', *options)
		messages = page['messages']
		if len(messages) != page['count']:
			raise RuntimeError('Hermes returned an inconsistent Discord message count')
		if not messages:
			return
		yield from messages
		oldest = min(messages, key=lambda post: int(post['id']))
		if datetime.datetime.fromisoformat(oldest['timestamp']) < cutoff:
			return
		if len(messages) < 100:
			return
		if cursor is not None and int(oldest['id']) >= int(cursor):
			raise RuntimeError('Discord history pagination stopped advancing')
		cursor = oldest['id']


#============================================
def attachment_source(attachment: dict, channel_id: str) -> tuple[str, urllib.parse.SplitResult]:
	"""Only retrieve literal attachments returned for this channel on the Discord CDN."""
	filename = attachment['filename']
	url = urllib.parse.urlsplit(attachment['url'])
	parts = url.path.split('/', 4)
	if (url.scheme != 'https' or url.netloc not in CDN_HOSTS or len(parts) != 5
			or parts[:3] != ['', 'attachments', channel_id] or not ID_PATTERN.fullmatch(parts[3])
			or urllib.parse.unquote(parts[4]) != filename or '/' in filename or '\\' in filename
			or not filename.isprintable()):
		raise ValueError('Unexpected Discord image attachment source or filename')
	return parts[3], url


#============================================
def select_images(
	posts: collections.abc.Iterable[dict], channel_id: str, cutoff: datetime.datetime,
) -> list[tuple[dict, urllib.parse.SplitResult]]:
	"""Keep signed download URLs separate from the private, persistent metadata."""
	selected = {}
	for post in posts:
		posted = datetime.datetime.fromisoformat(post['timestamp'])
		if posted < cutoff:
			continue
		for attachment in post['attachments']:
			filename = attachment['filename']
			if pathlib.Path(filename).suffix.lower() not in IMAGE_SUFFIXES:
				continue
			attachment_id, url = attachment_source(attachment, channel_id)
			receipt = {
				'attachment_id': attachment_id,
				'message_id': post['id'],
				'posted_at_utc': posted.astimezone(datetime.UTC).isoformat(),
				'uploader': post['author']['username'],
				'original_filename': filename,
				'file': f'{attachment_id}_{filename}',
				'discord_size': attachment['size'],
				'cdn_url': url._replace(query='', fragment='').geturl(),
			}
			selected[attachment_id] = (receipt, url)
	return list(selected.values())


#============================================
def download_image(url: urllib.parse.SplitResult, record: dict) -> bytes:
	"""Read a bounded CDN response, without redirects or image conversion."""
	attachment_id = record['attachment_id']
	time.sleep(random.random())
	connection = http.client.HTTPSConnection(url.netloc, timeout=45)
	target = urllib.parse.urlunsplit(('', '', url.path, url.query, ''))
	try:
		connection.request('GET', target, headers={'User-Agent': 'NILBC photo intake'})
		response = connection.getresponse()
		if response.status != 200:
			raise RuntimeError(f'Discord CDN returned HTTP {response.status} for attachment {attachment_id}')
		content_type = response.getheader('Content-Type', '')
		if not content_type.startswith('image/'):
			raise ValueError(f'Discord CDN did not return an image for attachment {attachment_id}')
		# The size in the message can describe a smaller rendition than the CDN response.
		length = response.getheader('Content-Length')
		body = response.read(MAX_IMAGE_BYTES + 1)
	finally:
		connection.close()
	if len(body) > MAX_IMAGE_BYTES or (length is not None and len(body) != int(length)):
		raise ValueError(f'CDN response exceeds the size limit or is incomplete for attachment {attachment_id}')
	with PIL.Image.open(io.BytesIO(body)) as image:
		image.load()
		record['width'], record['height'] = image.size
		record['format'] = image.format
	record['size'] = len(body)
	return body


#============================================
def file_sha256(path: pathlib.Path) -> str:
	"""Hash an existing original without reading it all into memory."""
	with path.open('rb') as stream:
		digest = hashlib.file_digest(stream, 'sha256').hexdigest()
	return digest


#============================================
def save_image(output: pathlib.Path, record: dict, url: urllib.parse.SplitResult, records: dict) -> bool:
	"""Record a new original, or verify the one already saved for this attachment."""
	attachment_id = record['attachment_id']
	path = output / record['file']
	previous = records.get(attachment_id)
	if previous is not None and previous['file'] != path.name:
		raise ValueError(f'Filename changed for attachment {attachment_id}')
	if previous is not None and path.exists():
		if file_sha256(path) != previous['sha256']:
			raise ValueError(f'Existing file failed its hash check for attachment {attachment_id}')
		return False
	body = download_image(url, record)
	digest = hashlib.sha256(body).hexdigest()
	if previous is not None and previous['sha256'] != digest:
		raise ValueError(f'Download did not match the saved hash for attachment {attachment_id}')
	if path.exists():
		if file_sha256(path) != digest:
			raise ValueError(f'Refusing to overwrite an existing file for attachment {attachment_id}')
	else:
		with path.open('xb') as stream:
			stream.write(body)
	record['sha256'] = digest
	records[attachment_id] = record
	return True


#============================================
def write_manifest(path: pathlib.Path, channel_id: str, records: dict) -> None:
	"""Replace the private receipt atomically after saving originals."""
	manifest = {'channel_id': channel_id, 'attachments': records}
	with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as stream:
		json.dump(manifest, stream, indent=2, sort_keys=True)
		stream.write('\n')
	pathlib.Path(stream.name).replace(path)


#============================================
def main() -> None:
	"""Download candidates privately; review and publication are separate operations."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--channel-id', required=True, help='authorized numeric Discord channel ID')
	parser.add_argument('--after', required=True, type=parse_after,
		help='exclude this Central calendar date (YYYY-MM-DD) and earlier posts')
	parser.add_argument('--output', required=True, type=pathlib.Path, help='private destination for this channel')
	args = parser.parse_args()
	if not ID_PATTERN.fullmatch(args.channel_id):
		parser.error('--channel-id must be 1-20 ASCII digits')
	manifest_path = args.output / 'manifest.json'
	records = {}
	if manifest_path.exists():
		manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
		if manifest['channel_id'] != args.channel_id:
			parser.error('output already belongs to another Discord channel')
		records = manifest['attachments']
	channel = read_discord('channel_info', args.channel_id)
	if channel['id'] != args.channel_id:
		raise RuntimeError('Hermes returned the wrong Discord channel')
	images = select_images(fetch_posts(args.channel_id, args.after), args.channel_id, args.after)
	os.umask(0o077)
	args.output.mkdir(parents=True, exist_ok=True)
	saved = 0
	try:
		for record, url in images:
			saved += save_image(args.output, record, url, records)
	finally:
		if saved or not manifest_path.exists():
			write_manifest(manifest_path, args.channel_id, records)
	print(f'{len(images)} image attachments matched: {saved} saved, {len(images) - saved} already verified.')


if __name__ == '__main__':
	main()
