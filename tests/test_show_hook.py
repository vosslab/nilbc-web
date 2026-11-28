from datetime import date

from site_hooks import shows


def test_catalog_creates_unique_public_show_pages() -> None:
	entries = shows.catalog()

	assert entries
	assert len({entry.id for entry in entries}) == len(entries)
	assert all(entry.start <= entry.end for entry in entries)


def test_home_next_show_links_through_shows_directory(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))

	html = shows._next_show_html(shows.catalog())

	assert 'href="shows/2026-12-12-glenside_library/"' in html


def test_calendar_marks_each_same_month_show(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 1))
	entries = [
		shows.Show("first", "First", "venue", {"name": "Venue"}, date(2026, 12, 2), date(2026, 12, 2), {}),
		shows.Show("second", "Second", "venue", {"name": "Venue"}, date(2026, 12, 20), date(2026, 12, 21), {}),
	]

	html = shows._calendar_html(entries)

	assert html.count("show-calendar__day--show") == 3


def test_cross_month_show_stays_up_through_its_last_day(monkeypatch: object) -> None:
	show = shows.Show("weekend", "Weekend", "venue", {}, date(2026, 12, 31), date(2027, 1, 2), {})
	monkeypatch.setattr(shows, "_today", lambda: date(2027, 1, 2))

	html = shows._calendar_html([show])
	assert "January 2027" in html
	assert html.count("show-calendar__day--show") == 2

	monkeypatch.setattr(shows, "_today", lambda: date(2027, 1, 3))
	assert shows._calendar_html([show]) == ""
	assert 'href="shows/archive/"' in shows._next_show_html([show])


def test_archive_uses_semantic_table_and_links_to_past_shows(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))

	html = shows._archive_html(shows.catalog())

	assert '<table class="show-archive">' in html
	assert 'role="status"' in html
	assert "../2026-11-14-downers_grove_public_library/" in html
	assert "2026-12-12-glenside_library" not in html
