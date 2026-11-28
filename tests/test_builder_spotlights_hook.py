from datetime import date

from site_hooks import builder_spotlights


def test_builder_spotlights_preserve_the_reviewed_archive() -> None:
	"""Keep every vetted profile, credited name, and primary source link public."""
	entries = builder_spotlights.catalog()

	assert len(entries) == 12
	assert [entry["name"] for entry in entries][4] == "Sarah"
	assert [entry["name"] for entry in entries][7] == "JIM"
	assert all(str(entry["source_url"]).startswith("https://www.facebook.com/NILTC/posts/") for entry in entries)
	assert sum(len(entry["photo_urls"]) for entry in entries) == 134


def test_builder_spotlights_mark_time_limited_descriptions_and_source_links() -> None:
	"""Keep profile claims dated and route people to the original club posts."""
	markdown = builder_spotlights._spotlights_markdown()

	assert "As club president at the time" in markdown
	assert "then in progress" in markdown
	assert markdown.count("Read the original Facebook post") == 12
	assert markdown.count("original Facebook photo links") == 12
	assert markdown.count('href="https://www.facebook.com/photo/?') == 134


def test_builder_spotlights_allow_a_profile_pending_photo_links(monkeypatch: object) -> None:
	"""Keep a future profile public when only its original post is ready."""
	monkeypatch.setattr(
		builder_spotlights,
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

	markdown = builder_spotlights._spotlights_markdown()

	assert "Future Builder" in markdown
	assert "Read the original Facebook post" in markdown
	assert "original Facebook photo links" not in markdown
