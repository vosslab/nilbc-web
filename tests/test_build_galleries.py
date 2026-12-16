"""Check the generated What We Build galleries against their media catalog."""

import pathlib
import runpy

import pytest


ROOT = pathlib.Path(__file__).resolve().parents[1]
MODULE = runpy.run_path(str(ROOT / "devel" / "build_galleries.py"))


def test_build_gallery_uses_show_metadata_in_its_caption_and_opens_the_photo() -> None:
	"""A theme manifest stores paths only; its photo remains the primary link."""
	show = type("Show", (), {"id": "sample", "name": "Sample Library", "start": __import__("datetime").date(2026, 1, 1)})
	gallery = [{
		"path": "assets/images/shows/sample/photos/display.webp", "show_id": "sample",
		"show_title": "Sample Library", "alt": "A LEGO display", "caption": "A display.",
		"credit": "Club archive", "width": 1600, "height": 1200,
	}]
	markdown = MODULE["gallery_markdown"](gallery, {"sample": show})
	assert "[Sample Library, January 2026](../shows/sample/index.md)" in markdown
	assert markdown.count("../shows/sample/index.md") == 1
	assert "<figcaption markdown=\"1\">" in markdown
	assert "##" not in markdown
	assert "](../assets/images/shows/sample/photos/display.webp)" in markdown
	assert "Credit: Club archive." in markdown
	assert 'width="1600" height="1200"' in markdown
	assert 'loading="lazy"' not in markdown


def test_build_gallery_falls_back_to_catalog_show_name() -> None:
	"""Show-media entries may omit a redundant display title."""
	show = type("Show", (), {"id": "sample", "name": "Sample Library", "start": __import__("datetime").date(2026, 1, 1)})
	gallery = [{
		"path": "assets/images/shows/sample/photos/display.webp", "show_id": "sample",
		"show_title": None, "alt": "A LEGO display", "caption": "A display.",
		"credit": "Club archive", "width": 1600, "height": 1200,
	}]
	assert "Sample Library, January 2026" in MODULE["gallery_markdown"](gallery, {"sample": show})


def test_build_gallery_keeps_linked_photo_attribution_with_reused_photo() -> None:
	"""A licensed show photo retains source, license, and edit details in each reuse."""
	show = type("Show", (), {"id": "sample", "name": "Sample Library", "start": __import__("datetime").date(2026, 1, 1)})
	gallery = [{
		"path": "assets/images/shows/sample/photos/display.webp", "show_id": "sample",
		"show_title": "Sample Library", "alt": "A LEGO display", "caption": "A display.",
		"credit": "Example photographer", "source_url": "https://example.org/photo",
		"license": "CC BY-SA 2.0", "license_url": "https://creativecommons.org/licenses/by-sa/2.0/",
		"changes": "Resized and converted to WebP.", "width": 1600, "height": 1200,
	}]
	markdown = MODULE["gallery_markdown"](gallery, {"sample": show})
	assert 'Photo by <a href="https://example.org/photo">Example photographer</a>' in markdown
	assert '(<a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>).' in markdown
	assert "Resized and converted to WebP." in markdown


def test_build_gallery_rejects_a_duplicate_theme_path(tmp_path: pathlib.Path) -> None:
	"""A photograph occurs at most once in each themed gallery."""
	data = tmp_path / "data"
	data.mkdir()
	(data / "build_galleries.yml").write_text(
		"sample:\n  images:\n    - assets/images/shows/show/photos/display.webp\n"
		"    - assets/images/shows/show/photos/display.webp\n",
		encoding="utf-8",
	)
	media = {"show": {"images": [{"path": "assets/images/shows/show/photos/display.webp"}]}}
	with pytest.raises(ValueError, match="repeats"):
		MODULE["load_galleries"](tmp_path, media)


def test_build_gallery_rejects_a_duplicate_club_path(tmp_path: pathlib.Path) -> None:
	"""A club-owned photo occurs at most once in each themed gallery."""
	data = tmp_path / "data"
	data.mkdir()
	(data / "build_galleries.yml").write_text(
		"sample:\n  club_images:\n"
		"  - path: assets/images/club/display.webp\n"
		"  - path: assets/images/club/display.webp\n",
		encoding="utf-8",
	)
	with pytest.raises(ValueError, match="repeats"):
		MODULE["load_galleries"](tmp_path, {})


def test_build_gallery_renders_unassigned_club_photo_without_a_show_link() -> None:
	"""Club social photos may remain useful without inventing an event association."""
	image = {
		"path": "assets/images/club/character.webp", "alt": "A LEGO character", "caption": "Character model.",
		"credit": "NILTC archive", "width": 1200, "height": 900,
	}
	markdown = MODULE["gallery_markdown"]([image], {})
	assert "shows/" not in markdown
	assert "assets/images/club/character.webp" in markdown
	assert "<section" not in markdown
	assert "Credit: NILTC archive." in markdown


def test_build_gallery_validates_rich_attribution_for_club_photos(tmp_path: pathlib.Path) -> None:
	"""Standalone photos use the same complete linked-attribution contract as show photos."""
	data = tmp_path / "data"
	data.mkdir()
	image_path = tmp_path / "site_src" / "assets" / "images" / "club" / "character.webp"
	image_path.parent.mkdir(parents=True)
	image_path.touch()
	(data / "build_galleries.yml").write_text(
		"sample:\n  club_images:\n"
		"  - path: assets/images/club/character.webp\n"
		"    alt: A LEGO character\n"
		"    caption: Character model.\n"
		"    credit: NILTC archive\n"
		"    source_title: Club archive\n"
		"    width: 1200\n"
		"    height: 900\n",
		encoding="utf-8",
	)
	with pytest.raises(ValueError, match="needs a source_url"):
		MODULE["load_galleries"](tmp_path, {})


def test_build_gallery_keeps_linked_attribution_for_unassigned_club_photo() -> None:
	"""Standalone club photos retain a linked source when their catalog record provides one."""
	image = {
		"path": "assets/images/club/character.webp", "alt": "A LEGO character", "caption": "Character model.",
		"credit": "NILTC archive", "source_url": "https://example.org/club-photo", "width": 1200, "height": 900,
	}
	markdown = MODULE["gallery_markdown"]([image], {})
	assert 'Photo by <a href="https://example.org/club-photo">NILTC archive</a>.' in markdown
	assert "Credit: NILTC archive." not in markdown
