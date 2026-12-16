"""Protect catalog support for the permanent linked photo archive."""

# Standard library
import sys
import json
import pathlib
import sqlite3
import contextlib
import subprocess

# Third-party modules
import PIL.Image


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'tools/catalog_local_images.py'


#============================================
def run_catalog(archive: pathlib.Path, *arguments: str) -> None:
	"""Run the inventory through its normal command line."""
	result = subprocess.run(
		[sys.executable, str(SCRIPT), '--archive', str(archive), *arguments],
		capture_output=True,
		text=True,
	)
	assert result.returncode == 0, result.stdout + result.stderr


#============================================
def read_catalog(archive: pathlib.Path) -> sqlite3.Connection:
	"""Connect to the database written by the catalog."""
	database = sqlite3.connect(archive / 'catalog/image_catalog.sqlite3')
	database.row_factory = sqlite3.Row
	return database


#============================================
def save_png(path: pathlib.Path, color: tuple[int, int, int]) -> None:
	"""Write a small valid image at a test-owned path."""
	path.parent.mkdir(parents=True, exist_ok=True)
	PIL.Image.new('RGB', (5, 7), color).save(path, 'PNG')


#============================================
def test_catalog_indexes_the_linked_photo_archive_and_preserves_captions(
	tmp_path: pathlib.Path,
) -> None:
	"""Keep the supported LOCAL_ONLY/photos link visible to the catalog."""
	archive = tmp_path / 'LOCAL_ONLY'
	archive.mkdir()
	photo_source = tmp_path / 'permanent_photo_archive'
	canonical = photo_source / 'discord/2026/show/scene.png'
	variant = photo_source / 'source_records/discord/2026/show/variants/scene_large.png'
	save_png(canonical, (20, 40, 60))
	save_png(variant, (60, 40, 20))
	(archive / 'photos').symlink_to(photo_source, target_is_directory=True)
	run_catalog(archive, '--inventory-only')
	with contextlib.closing(read_catalog(archive)) as database:
		rows = database.execute(
			'SELECT path, sha256, error FROM files ORDER BY path'
		).fetchall()
		assert [row['path'] for row in rows] == [
			'photos/discord/2026/show/scene.png',
			'photos/source_records/discord/2026/show/variants/scene_large.png',
		]
		assert all(row['sha256'] and row['error'] is None for row in rows)
		digest = rows[0]['sha256']
		with database:
			database.execute(
				'INSERT INTO descriptions VALUES (?, ?, ?)',
				(digest, 1, json.dumps({'captions': {'moondream': {'text': 'A test image.'}}})),
			)
	run_catalog(archive, '--inventory-only')
	with contextlib.closing(read_catalog(archive)) as database:
		result = database.execute(
			'SELECT complete, result FROM descriptions WHERE sha256 = ?', (digest,)
		).fetchone()
		assert result['complete'] == 1
		assert json.loads(result['result'])['captions']['moondream']['text'] == 'A test image.'

	jsonl = archive / 'catalog/image_catalog.jsonl'
	records = [json.loads(line) for line in jsonl.read_text().splitlines()]
	exported = next(record for record in records if record['sha256'] == digest)
	assert exported['paths'] == ['photos/discord/2026/show/scene.png']
	assert exported['captions']['moondream']['text'] == 'A test image.'


#============================================
def test_catalog_folder_keeps_the_linked_photo_path(tmp_path: pathlib.Path) -> None:
	"""Select a linked show folder by its archive path."""
	archive = tmp_path / 'LOCAL_ONLY'
	archive.mkdir()
	photo_source = tmp_path / 'permanent_photo_archive'
	save_png(photo_source / 'discord/show/scene.png', (20, 40, 60))
	(archive / 'photos').symlink_to(photo_source, target_is_directory=True)
	run_catalog(archive, '--inventory-only')
	result = {
		'captions': {'moondream': {'text': 'A model.'}, 'vit-gpt2': {'text': 'A display.'}},
		'ocr': '',
	}
	with contextlib.closing(read_catalog(archive)) as database, database:
		digest = database.execute('SELECT sha256 FROM files').fetchone()['sha256']
		database.execute('INSERT INTO descriptions VALUES (?, ?, ?)', (digest, 1, json.dumps(result)))

	run_catalog(archive, '--folder', 'photos/discord/show')

	export = json.loads((archive / 'catalog/image_catalog.jsonl').read_text())
	assert export['paths'] == ['photos/discord/show/scene.png']
	assert export['status'] == 'complete'


#============================================
def test_catalog_rejects_unmanaged_external_symlinks(tmp_path: pathlib.Path) -> None:
	"""Keep arbitrary links outside the managed photo archive out of the catalog."""
	archive = tmp_path / 'LOCAL_ONLY'
	archive.mkdir()
	photo_source = tmp_path / 'permanent_photo_archive'
	save_png(photo_source / 'canonical.png', (20, 40, 60))
	(archive / 'photos').symlink_to(photo_source, target_is_directory=True)
	external_folder = tmp_path / 'unmanaged_folder'
	save_png(external_folder / 'unmanaged.png', (60, 40, 20))
	(archive / 'reference_link').symlink_to(external_folder, target_is_directory=True)
	external_image = tmp_path / 'unmanaged_image.png'
	save_png(external_image, (80, 100, 120))
	(archive / 'unmanaged_image.png').symlink_to(external_image)
	(photo_source / 'escape.png').symlink_to(external_image)
	run_catalog(archive, '--inventory-only')
	with contextlib.closing(read_catalog(archive)) as database:
		rows = database.execute('SELECT path, sha256, error FROM files ORDER BY path').fetchall()

	assert [row['path'] for row in rows] == [
		'photos/canonical.png',
		'photos/escape.png',
		'unmanaged_image.png',
	]
	assert rows[0]['sha256']
	assert rows[0]['error'] is None
	for row in rows[1:]:
		assert row['sha256'] is None
		assert 'linked photo root' in row['error']
