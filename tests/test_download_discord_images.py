"""Keep Discord image intake keyed to the requested channel and posting date."""

import io
import pathlib
import runpy
import urllib.parse

import PIL.Image
import pytest

import file_utils


#============================================
def test_image_intake_starts_after_the_local_calendar_date() -> None:
	"""Exclude the whole show date and keep signed queries out of the receipt."""
	path = pathlib.Path(file_utils.get_repo_root()) / 'tools/download_discord_images.py'
	assert path.is_file(), 'The channel image downloader is missing'
	tool = runpy.run_path(str(path))
	channel_id = '123456789012345678'
	cdn = f'https://cdn.discordapp.com/attachments/{channel_id}'
	image = {'filename': 'layout.jpg', 'size': 900, 'url': f'{cdn}/223456789012345678/layout.jpg?ex=abc'}
	video = {'filename': 'layout.mp4', 'size': 1200, 'url': f'{cdn}/323456789012345678/layout.mp4?ex=abc'}
	posts: list[dict] = [
		{'id': '123456789012345601', 'timestamp': '2026-12-13T06:00:00+00:00', 'attachments': [image]},
		{'id': '123456789012345602', 'timestamp': '2026-12-14T05:59:59+00:00', 'attachments': [image]},
		{'id': '123456789012345603', 'timestamp': '2026-12-14T06:00:00+00:00', 'attachments': [image, video]},
	]
	for post in posts:
		post['author'] = {'username': 'uploader'}
	cutoff = tool['parse_after']('2026-12-13')
	result = tool['select_images'](posts, channel_id, cutoff)
	assert len(result) == 1
	receipt, _ = result[0]
	assert receipt['message_id'] == posts[2]['id']
	assert receipt['cdn_url'] == f'{cdn}/223456789012345678/layout.jpg'


#============================================
def test_download_keeps_the_cdn_original_when_discord_reports_a_different_size(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	"""Use the response length, not the message's attachment size, to verify integrity."""
	path = pathlib.Path(file_utils.get_repo_root()) / 'tools/download_discord_images.py'
	tool = runpy.run_path(str(path))
	with io.BytesIO() as stream:
		PIL.Image.new('RGB', (5, 7)).save(stream, 'PNG')
		body = stream.getvalue()

	class Response(io.BytesIO):
		status = 200

		def getheader(self, name: str, default: str | None = None) -> str | None:
			return {'Content-Length': str(len(body)), 'Content-Type': 'image/png'}.get(name, default)

	class Connection:
		def __init__(self, *_options, **_kwargs) -> None:
			pass

		def request(self, *_options, **_kwargs) -> None:
			pass

		def getresponse(self) -> Response:
			return Response(body)

		def close(self) -> None:
			pass

	monkeypatch.setattr(tool['http'].client, 'HTTPSConnection', Connection)
	monkeypatch.setattr(tool['time'], 'sleep', lambda _seconds: None)
	record = {'attachment_id': '223456789012345678', 'discord_size': 1}
	url = urllib.parse.urlsplit('https://cdn.discordapp.com/attachments/123/456/layout.png')
	assert tool['download_image'](url, record) == body
	assert record['size'] == len(body)
	assert record['discord_size'] == 1
