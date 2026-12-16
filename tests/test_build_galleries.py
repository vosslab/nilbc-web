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
