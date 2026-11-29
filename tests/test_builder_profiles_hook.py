from base64 import b64decode
from datetime import date
from pathlib import Path

import pytest

from site_hooks import builder_profiles


def test_builder_profiles_allow_a_profile_pending_photo_links(monkeypatch: object) -> None:
	"""Keep a future profile public when only its original post is ready."""
	monkeypatch.setattr(
		builder_profiles,
		"catalog",
		lambda: [{
			"id": "future-builder",
			"name": "Future Builder",
			"published": date(2026, 11, 28),
			"source_url": "https://www.facebook.com/NILTC/posts/example",
			"summary": "A future profile.",
			"photo_urls": [],
		}],
	)

	markdown = builder_profiles.profiles_markdown()

	assert "Future Builder" in markdown
	assert "Read the original Facebook post" in markdown
	assert "original Facebook photo links" not in markdown


def test_builder_profiles_render_credited_local_photos(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
	"""Promote the photo-bearing cards and display photo attribution beside the local image."""
	photo_path = "assets/images/builders/brick-maker.png"
	asset = tmp_path / "site_src" / photo_path
	asset.parent.mkdir(parents=True)
	asset.write_bytes(b64decode(
		"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a+t8AAAAASUVORK5CYII="
	))
	archive = tmp_path / "builder_profiles.yml"
	archive.write_text(
		"- id: first-builder\n"
		"  name: First Builder\n"
		"  published: '2021-11-05'\n"
		"  source_url: https://www.facebook.com/NILTC/posts/first\n"
		"  summary: An early profile.\n"
		"- id: brick-maker\n"
		"  name: Brick Maker\n"
		"  published: '2022-01-10'\n"
		"  source_url: https://www.facebook.com/NILTC/posts/second\n"
		"  summary: A later profile.\n"
		"  photo_urls: ['https://example.org/photos/one']\n"
		"  photo:\n"
		f"    path: {photo_path}\n"
		"    width: 1\n"
		"    height: 1\n"
		"    alt: A castle & trees\n"
		"    caption: The builder's castle.\n"
		"    credit: Photographer & Club\n"
		"    source_url: https://example.org/album?photo=2&page=1\n"
		"    license: CC BY-ND 2.0\n"
		"    license_url: https://creativecommons.org/licenses/by-nd/2.0/\n",
		encoding="utf-8",
	)
	monkeypatch.setattr(builder_profiles, "ROOT", tmp_path)
	monkeypatch.setattr(builder_profiles, "PROFILES_PATH", archive)

	markdown = builder_profiles.profiles_markdown()

	assert markdown.index("#brick-maker") < markdown.index("#first-builder")
	assert f'src="../../{photo_path}"' in markdown
	assert 'alt="A castle &amp; trees"' in markdown
	assert 'href="https://example.org/photos/one"' in markdown
	assert "The builder&#x27;s castle." in markdown
	assert 'href="https://example.org/album?photo=2&amp;page=1">Photographer &amp; Club</a>' in markdown
	assert 'href="https://creativecommons.org/licenses/by-nd/2.0/">CC BY-ND 2.0</a>' in markdown
