"""Inventory loose images under LOCAL_ONLY and describe them with local caption models."""

import io
import os
import sys
import json
import fcntl
import sqlite3
import hashlib
import pathlib
import argparse
import tempfile
import importlib
import subprocess
import contextlib
import itertools
from collections.abc import Iterator

import PIL.Image
import PIL.ExifTags
import PIL.ImageOps


ARCHIVE = pathlib.Path(__file__).resolve().parents[1] / 'LOCAL_ONLY'
RENAMER = pathlib.Path.home() / 'nsh/screenshot-ai-renamer-macos'
BACKENDS = ('moondream', 'vit-gpt2')
IMAGE_SUFFIXES = {
	'.avif', '.bmp', '.gif', '.heic', '.heif', '.ico', '.jpeg', '.jpg',
	'.png', '.svg', '.tif', '.tiff', '.webp',
}
PROMPT = (
	'Describe this image in two to four sentences for a searchable LEGO club archive. '
	'Identify the type of image, the main visible subject, and distinctive details. '
	'For a build, mention visible structures, vehicles, terrain, minifigures, and layout '
	'details where relevant. For a flyer, screenshot, or diagram, describe its purpose '
	'and prominent readable labels. Include names, dates, venues, and set numbers when '
	'they are visible in the image.'
)


#============================================
def open_database(catalog: pathlib.Path) -> sqlite3.Connection:
	"""Open the local cache and initialize it on the first run."""
	database = sqlite3.connect(catalog / 'image_catalog.sqlite3', timeout=30)
	database.row_factory = sqlite3.Row
	database.executescript(
		'CREATE TABLE IF NOT EXISTS files '
		'(path TEXT PRIMARY KEY, stamp TEXT, sha256 TEXT, error TEXT);'
		'CREATE INDEX IF NOT EXISTS files_sha256 ON files(sha256);'
		'CREATE TABLE IF NOT EXISTS descriptions '
		'(sha256 TEXT PRIMARY KEY, complete INTEGER, result TEXT);'
	)
	return database


#============================================
def stat_signature(stat: os.stat_result) -> tuple[int, int, int, int, int]:
	"""Identify a particular version of a file and its exact aliases."""
	return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


#============================================
def archive_paths(archive: pathlib.Path, *, include_linked_photos: bool = False) -> Iterator[pathlib.Path]:
	"""Walk image paths, including the archive's linked photo root when requested."""
	def raise_walk_error(error: OSError) -> None:
		raise error

	roots = [archive]
	photos = archive / 'photos'
	if include_linked_photos and photos.is_symlink():
		roots.append(photos)
	for root in roots:
		for folder, _, filenames in os.walk(root, onerror=raise_walk_error):
			for filename in filenames:
				image = pathlib.Path(folder) / filename
				if image.suffix.lower() in IMAGE_SUFFIXES:
					yield image


#============================================
def resolve_archive_path(archive: pathlib.Path, path: pathlib.Path) -> pathlib.Path:
	"""Resolve a catalog path within the archive or its linked photo root."""
	if not path.is_relative_to(archive):
		raise ValueError('Expected a path within the archive')
	source = path.resolve(strict=True)
	if source.is_relative_to(archive):
		return source
	photos = archive / 'photos'
	if path.is_relative_to(photos) and source.is_relative_to(photos.resolve(strict=True)):
		return source
	raise ValueError('Expected a path within the archive or its linked photo root')


#============================================
def refresh_inventory(database: sqlite3.Connection, archive: pathlib.Path) -> None:
	"""Replace the inventory in one transaction, preserving captions by hash."""
	known = {row['stamp']: row['sha256'] for row in database.execute(
		'SELECT stamp, sha256 FROM files WHERE sha256 IS NOT NULL'
	)}
	rows = []
	for image in archive_paths(archive, include_linked_photos=True):
		path = image.relative_to(archive).as_posix()
		try:
			source = resolve_archive_path(archive, image)
			if not source.is_file():
				raise ValueError('Expected an image file')
			stamp = json.dumps(stat_signature(source.stat()))
			digest = known.get(stamp)
			if digest is None:
				with source.open('rb') as stream:
					digest = hashlib.file_digest(stream, 'sha256').hexdigest()
				if stamp != json.dumps(stat_signature(source.stat())):
					raise OSError('File changed while being inventoried')
				known[stamp] = digest
			rows.append((path, stamp, digest, None))
		except (OSError, RuntimeError, ValueError) as error:
			rows.append((path, None, None, str(error)))
	with database:
		database.execute('DELETE FROM files')
		database.executemany('INSERT INTO files VALUES (?, ?, ?, ?)', rows)
	unique_images = len({row[2] for row in rows if row[2]})
	print(f'Indexed {len(rows):,} paths with {unique_images:,} unique hashes.')


#============================================
def export_catalog(database: sqlite3.Connection, catalog: pathlib.Path) -> None:
	"""Atomically publish one JSONL record per hash or unresolved path."""
	rows = database.execute(
		'SELECT path, stamp, files.sha256, error, complete, result FROM files '
		'LEFT JOIN descriptions USING (sha256) ORDER BY files.sha256, path'
	)
	with tempfile.NamedTemporaryFile(mode='w', dir=catalog, encoding='utf-8', delete=False) as stream:
		temporary = pathlib.Path(stream.name)
		try:
			for digest, group in itertools.groupby(rows, key=lambda row: row['sha256']):
				paths = list(group)
				if digest is None:
					for row in paths:
						record = {'status': 'unreadable', 'paths': [row['path']], 'error': row['error']}
						stream.write(json.dumps(record, ensure_ascii=False) + '\n')
					continue
				first = paths[0]
				status = 'pending'
				if first['result'] is not None:
					status = 'complete' if first['complete'] else 'partial'
				record = {
					'sha256': digest, 'paths': [row['path'] for row in paths],
					'bytes': json.loads(first['stamp'])[2], 'status': status,
				}
				record.update(json.loads(first['result'] or '{}'))
				stream.write(json.dumps(record, ensure_ascii=False) + '\n')
			stream.close()
			temporary.replace(catalog / 'image_catalog.jsonl')
		finally:
			temporary.unlink(missing_ok=True)


#============================================
def save_description(catalog: pathlib.Path, digest: str, complete: bool, result: dict) -> None:
	"""Commit a model result to the current archive database."""
	payload = (digest, complete, json.dumps(result, ensure_ascii=False))
	statement = 'INSERT OR REPLACE INTO descriptions VALUES (?, ?, ?)'
	for attempt in range(2):
		try:
			with contextlib.closing(sqlite3.connect(catalog / 'image_catalog.sqlite3', timeout=30)) as database:
				with database:
					database.execute(statement, payload)
			return
		except sqlite3.OperationalError as error:
			# A sync can replace the database between opening it and committing the row.
			if attempt or error.sqlite_errorcode != sqlite3.SQLITE_READONLY_DBMOVED:
				raise


#============================================
def embedded_preview(image: PIL.Image.Image) -> PIL.Image.Image | None:
	"""Read the camera's JPEG preview when the full-size JPEG cannot be decoded."""
	if image.format != 'JPEG' or 'exif' not in image.info:
		return None
	thumbnail = image.getexif().get_ifd(PIL.ExifTags.IFD.IFD1)
	offset = thumbnail.get(PIL.ExifTags.Base.JpegIFOffset)
	length = thumbnail.get(PIL.ExifTags.Base.JpegIFByteCount)
	# EXIF offsets start at the TIFF header after the six-byte EXIF identifier.
	data = image.info['exif'].removeprefix(b'Exif\x00\x00')
	if not isinstance(offset, int) or not isinstance(length, int):
		return None
	if offset < 0 or length <= 0 or offset + length > len(data):
		return None
	with PIL.Image.open(io.BytesIO(data[offset:offset + length]), formats=('JPEG',)) as preview:
		orientation = PIL.ExifTags.Base.Orientation
		preview.getexif()[orientation] = thumbnail.get(orientation, image.getexif().get(orientation, 1))
		return PIL.ImageOps.exif_transpose(preview).convert('RGBA')


#============================================
def prepare_frame(source: pathlib.Path, frame: pathlib.Path) -> dict:
	"""Normalize orientation and transparency before OCR and inference."""
	is_svg = source.suffix.lower() == '.svg'
	if is_svg:
		subprocess.run(
			['rsvg-convert', '--keep-aspect-ratio', '--width', '1800', '--height', '1800', '--output', str(frame)],
			input=source.read_bytes(), capture_output=True, check=True, timeout=30,
		)
	with PIL.Image.open(frame if is_svg else source) as image:
		metadata = {'format': 'SVG' if is_svg else image.format, 'frames': getattr(image, 'n_frames', 1)}
		try:
			pixels = PIL.ImageOps.exif_transpose(image).convert('RGBA')
			metadata['width'], metadata['height'] = pixels.size
		except OSError as error:
			pixels = embedded_preview(image)
			if pixels is None:
				raise
			metadata['width'], metadata['height'] = image.size
			metadata['analysis_source'] = 'exif_thumbnail'
			metadata['preview_width'], metadata['preview_height'] = pixels.size
			metadata['decode_error'] = str(error)
		pixels.thumbnail((2400, 2400))
		background = PIL.Image.new('RGB', pixels.size, 'white')
		background.paste(pixels, mask=pixels.getchannel('A'))
	background.save(frame)
	return metadata


#============================================
def describe_inventory(
	archive: pathlib.Path, catalog: pathlib.Path, backend: str, limit: int, *, folder_prefix: str = '',
) -> None:
	"""Fill missing descriptions for one model and save each result."""
	with contextlib.closing(open_database(catalog)) as database:
		pending = database.execute(
			'SELECT files.sha256, path, stamp, result FROM files '
			'LEFT JOIN descriptions USING (sha256) '
			'WHERE path IN (SELECT min(path) FROM files WHERE sha256 IS NOT NULL '
			'AND substr(path, 1, length(:folder)) = :folder GROUP BY sha256) '
			"AND (length(trim(coalesce(json_extract(result, :caption), ''))) = 0 OR json_type(result, '$.ocr') IS NULL) "
			'ORDER BY result IS NOT NULL, path LIMIT :limit',
			{'folder': folder_prefix, 'caption': f'$.captions."{backend}".text', 'limit': limit},
		).fetchall()
	if not pending:
		return
	if not (RENAMER / 'screenshot_lib/image_captions.py').is_file():
		raise FileNotFoundError(f'Expected the single-image caption module in {RENAMER}')
	sys.path.insert(0, str(RENAMER))
	os.environ['HF_HUB_OFFLINE'] = '1'
	caption_api = importlib.import_module('screenshot_lib.image_captions')
	with caption_api.open_captioners(PROMPT, (backend,)) as captioners, tempfile.TemporaryDirectory() as folder:
		models, errors = captioners
		if backend not in models:
			raise RuntimeError(f'{backend} could not load: {errors.get(backend)}')
		frame = pathlib.Path(folder) / 'frame.png'
		for count, row in enumerate(pending, start=1):
			previous = json.loads(row['result'] or '{}')
			try:
				source = resolve_archive_path(archive, archive / row['path'])
				if row['stamp'] != json.dumps(stat_signature(source.stat())):
					continue
				result = prepare_frame(source, frame)
				if row['stamp'] != json.dumps(stat_signature(source.stat())):
					continue
				result.update(caption_api.describe_image(frame, captioners, previous))
				complete = isinstance(result.get('ocr'), str) and all(
					result['captions'].get(name, {}).get('text', '').strip() for name in BACKENDS
				)
			except (OSError, ValueError, PIL.Image.DecompressionBombError, subprocess.SubprocessError) as error:
				result = previous | {'error': str(error)}
				complete = False
			save_description(catalog, row['sha256'], complete, result)
			if count % 100 == 0:
				print(f'{backend}: attempted {count:,} of {len(pending):,} image descriptions.', file=sys.stderr)
				with contextlib.closing(open_database(catalog)) as database:
					export_catalog(database, catalog)
		print(f'{backend}: attempted {len(pending):,} image descriptions.', file=sys.stderr)


#============================================
def check_intake(archive: pathlib.Path, incoming: pathlib.Path) -> None:
	"""Compare a download with the archive and other files in the same pull."""
	archived = {}
	with (archive / 'photos/manifest.jsonl').open(encoding='utf-8') as stream:
		for line in stream:
			record = json.loads(line)
			for digest in (record['sha256'], *record['variant_hashes']):
				archived.setdefault(digest, set()).add(record['path'])

	seen = {}
	images = [incoming] if incoming.is_file() else sorted(archive_paths(incoming))
	for path in images:
		with path.open('rb') as stream:
			digest = hashlib.file_digest(stream, 'sha256').hexdigest()
		record = {'path': str(path), 'sha256': digest}
		if digest in archived:
			record['status'] = 'archived'
			record['archive_paths'] = sorted(archived[digest])
		elif digest in seen:
			record['status'] = 'duplicate_in_batch'
			record['first_path'] = str(seen[digest])
		else:
			record['status'] = 'new'
			seen[digest] = path
		print(json.dumps(record, ensure_ascii=False))


#============================================
def main() -> None:
	"""Update the catalog or export the current progress."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--archive', type=pathlib.Path, default=ARCHIVE)
	parser.add_argument('--limit', type=int, default=-1, help='Maximum unfinished images per model (default: all)')
	parser.add_argument('--folder', type=pathlib.Path, help='Describe images under this folder within the archive')
	mode = parser.add_mutually_exclusive_group()
	mode.add_argument('--inventory-only', action='store_true', help='Scan paths and hashes without inference')
	mode.add_argument('--export-only', action='store_true', help='Export the saved inventory and descriptions')
	mode.add_argument('--backend', choices=BACKENDS, help='Run one caption model and OCR')
	mode.add_argument('--check-intake', type=pathlib.Path, metavar='PATH',
		help='Report archive matches and duplicate files in a downloaded image or folder')
	args = parser.parse_args()
	archive = args.archive.resolve()
	if not archive.is_dir():
		parser.error(f'Archive directory does not exist: {archive}')
	if args.limit != -1 and args.limit < 1:
		parser.error('--limit must be a positive integer')
	folder_prefix = ''
	if args.folder is not None:
		if args.inventory_only or args.export_only or args.check_intake is not None:
			parser.error('--folder is available when generating captions')
		folder = pathlib.Path(os.path.abspath(archive / args.folder))
		try:
			resolved = resolve_archive_path(archive, folder)
		except (OSError, RuntimeError, ValueError):
			parser.error('--folder must be an existing directory within the archive')
		if not resolved.is_dir():
			parser.error('--folder must be an existing directory within the archive')
		photos = archive / 'photos'
		if not (photos.is_symlink() and folder.is_relative_to(photos)):
			folder = resolved
		if folder != archive:
			folder_prefix = folder.relative_to(archive).as_posix() + '/'
	if args.check_intake is not None:
		incoming = args.check_intake.resolve()
		if not (incoming.is_file() or incoming.is_dir()):
			parser.error(f'Intake path does not exist: {incoming}')
		check_intake(archive, incoming)
		return

	if not (args.backend or args.inventory_only or args.export_only):
		# Each Apple Metal model owns its runtime in a separate process.
		for backend in BACKENDS:
			command = [sys.executable, str(pathlib.Path(__file__).resolve()), '--archive', str(archive),
				'--limit', str(args.limit), '--backend', backend]
			if folder_prefix:
				command.extend(('--folder', folder_prefix))
			status = subprocess.run(command, check=False).returncode
			if status:
				parser.exit(1, f'{backend} worker stopped with exit status {status}.\n')
		return

	catalog = archive / 'catalog'
	catalog.mkdir(exist_ok=True)
	with (catalog / 'image_catalog.lock').open('a') as lock:
		try:
			fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
		except BlockingIOError:
			parser.exit(1, 'An image catalog job is already running.\n')
		with contextlib.closing(open_database(catalog)) as database:
			if args.export_only:
				export_catalog(database, catalog)
				return
			refresh_inventory(database, archive)
			export_catalog(database, catalog)
		if args.backend:
			try:
				describe_inventory(archive, catalog, args.backend, args.limit, folder_prefix=folder_prefix)
			finally:
				with contextlib.closing(open_database(catalog)) as database:
					export_catalog(database, catalog)


if __name__ == '__main__':
	main()
