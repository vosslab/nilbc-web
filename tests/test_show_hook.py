from datetime import date
import re
from types import SimpleNamespace

from site_hooks import library_map, shows


def make_show(
	show_id: str,
	name: str,
	venue_id: str,
	venue: dict,
	start: date,
	end: date,
	data: dict,
	date_ranges: tuple[tuple[date, date], ...] | None = None,
) -> shows.Show:
	"""Build a show with one normalized public date range by default."""
	return shows.Show(show_id, name, venue_id, venue, date_ranges or ((start, end),), data)


def test_home_next_show_links_through_shows_directory(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))

	html = shows._next_show_html(shows.catalog())

	assert 'href="shows/2026-12-glendale_heights/"' in html


def test_calendar_marks_each_same_month_show(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 1))
	entries = [
		make_show(
			"first", "First", "venue", {"name": "Venue"}, date(2026, 12, 2), date(2026, 12, 2),
			{"status": "confirmed"},
		),
		make_show(
			"second", "Second", "venue", {"name": "Venue"}, date(2026, 12, 20), date(2026, 12, 21),
			{"status": "confirmed"},
		),
	]

	html = shows._calendar_html(entries)

	assert html.count("show-calendar__day--show") == 3


def test_cross_month_show_stays_up_through_its_last_day(monkeypatch: object) -> None:
	show = make_show(
		"weekend", "Weekend", "venue", {}, date(2026, 12, 31), date(2027, 1, 2), {"status": "confirmed"},
	)
	monkeypatch.setattr(shows, "_today", lambda: date(2027, 1, 2))

	html = shows._calendar_html([show])
	assert "January 2027" in html
	assert html.count("show-calendar__day--show") == 2

	monkeypatch.setattr(shows, "_today", lambda: date(2027, 1, 3))
	assert shows._calendar_html([show]) == ""
	assert 'href="shows/past-shows/"' in shows._next_show_html([show])


def test_disjoint_show_weekends_keep_one_show_and_mark_only_public_days(monkeypatch: object) -> None:
	show = make_show(
		"thomas", "Day Out with Thomas", "museum", {"name": "Museum"},
		date(2003, 8, 15), date(2003, 8, 24), {"status": "confirmed"},
		((date(2003, 8, 15), date(2003, 8, 17)), (date(2003, 8, 23), date(2003, 8, 24))),
	)
	monkeypatch.setattr(shows, "_today", lambda: date(2003, 8, 19))

	calendar = shows._calendar_html([show])

	assert "August 15-17 and 23-24, 2003" in shows._next_show_html([show])
	assert calendar.count("show-calendar__day--show") == 5
	assert 'class="show-calendar__day show-calendar__day--show" datetime="2003-08-19"' not in calendar

	monkeypatch.setattr(shows, "_today", lambda: date(2003, 8, 25))
	assert "2003, Aug 15-17 and 23-24" in shows._archive_html([show])


def test_individual_show_calendar_marks_only_exact_disjoint_days_across_months() -> None:
	show = make_show(
		"split-weekends", "Split weekends", "venue", {"name": "Venue"},
		date(2026, 8, 30), date(2026, 9, 7), {"status": "confirmed"},
		((date(2026, 8, 30), date(2026, 8, 31)), (date(2026, 9, 5), date(2026, 9, 7))),
	)

	calendar = shows.show_calendar_html(show)
	highlighted = set(re.findall(
		r'<time class="show-calendar__day show-calendar__day--show" datetime="([^"]+)">',
		calendar,
	))

	assert "August 2026" in calendar
	assert "September 2026" in calendar
	assert highlighted == {"2026-08-30", "2026-08-31", "2026-09-05", "2026-09-06", "2026-09-07"}


def test_individual_show_calendar_omits_month_only_plans() -> None:
	show = make_show(
		"month-only", "Month-only plan", "venue", {"name": "Venue"},
		date(2028, 11, 1), date(2028, 11, 30),
		{"status": "tentative", "planned_month": "2028-11"},
	)

	assert shows.show_calendar_html(show) == ""


def test_archive_uses_semantic_table_and_links_to_past_shows(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))

	html = shows._archive_html(shows.catalog())

	assert '<table class="show-archive">' in html
	assert 'role="status"' in html
	assert 'data-sort="village">Village</th>' in html
	assert "../2026-11-downers_grove/" in html
	assert "2026-12-glendale_heights" not in html


def test_archive_keeps_distinct_venue_and_recorded_statistics_with_the_show(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	planned_show = make_show(
		"planned-show", "Planned show", "library", {"name": "Library", "city": "Exampleville"},
		date(2018, 11, 30), date(2018, 12, 2),
		{"status": "confirmed", "planned_main_track_feet": 170},
	)
	reported_show = make_show(
		"reported-show", "Reported show", "library", {"name": "Library", "city": "Exampleville"},
		date(2018, 11, 30), date(2018, 12, 2),
		{
			"status": "confirmed", "track_feet": 180, "track_feet_approximate": True,
			"planned_main_track_feet": 170,
		},
	)

	archive = shows._archive_html([planned_show, reported_show])

	assert '<time datetime="2018-11-30">2018, Nov 30\N{EN DASH}Dec 02</time>' in archive
	assert '<span class="show-archive__venue">Library</span>' in archive
	assert "<td>Exampleville</td>" in archive
	assert "Track length (ft)" in archive
	assert '<td data-sort-value="170">About 170 (plan)</td>' in archive
	assert '<td data-sort-value="180">About 180</td>' in archive
	reported_row = archive.partition("Reported show")[2].partition("</tr>")[0]
	assert "About 180" in reported_row
	assert "170" not in reported_row


def test_tentative_shows_stay_out_of_confirmed_public_views(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	confirmed_future = make_show(
		"confirmed-future", "Confirmed future", "future-library",
		{"name": "Future Library", "city": "Future Town", "type": "library"},
		date(2026, 12, 12), date(2026, 12, 13), {"status": "confirmed"},
	)
	tentative_future = make_show(
		"tentative-future", "Tentative future", "tentative-library",
		{"name": "Tentative Library", "city": "Tentative Town", "type": "library"},
		date(2026, 12, 19), date(2026, 12, 20), {"status": "tentative"},
	)
	confirmed_past = make_show(
		"confirmed-past", "Confirmed past", "past-library",
		{"name": "Past Library", "city": "Past Town", "type": "library"},
		date(2026, 10, 10), date(2026, 10, 11), {"status": "confirmed"},
	)
	tentative_past = make_show(
		"tentative-past", "Tentative past", "tentative-past-library",
		{"name": "Tentative Past Library", "city": "Tentative Town", "type": "library"},
		date(2026, 10, 17), date(2026, 10, 18), {"status": "tentative"},
	)
	entries = [confirmed_future, tentative_future, confirmed_past, tentative_past]

	assert shows.is_confirmed(confirmed_future)
	assert not shows.is_confirmed(tentative_future)
	assert "Confirmed future" in shows._next_show_html(entries)
	assert "Tentative future" not in shows._next_show_html(entries)
	assert shows._calendar_html(entries).count("show-calendar__day--show") == 2
	assert "Confirmed past" in shows._archive_html(entries)
	assert "Tentative past" not in shows._archive_html(entries)

	towns = library_map._library_towns(
		entries,
		date(2026, 11, 28),
		{"Past Town": (42.0, -88.0), "Tentative Town": (42.1, -88.1)},
	)
	assert list(towns) == ["Past Town"]


def test_member_only_show_stays_out_of_public_calendar_and_zip_cards(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	member_only = make_show(
		"member-display", "Member display", "garden",
		{"name": "Garden", "city": "Lisle", "type": "garden"},
		date(2026, 12, 5), date(2026, 12, 6),
		{
			"status": "confirmed",
			"visitor_access": "members_only",
			"visitor_access_note": "Open only to host members with timed tickets.",
		},
	)
	public_show = make_show(
		"public-show", "Public show", "library",
		{"name": "Library", "city": "Lisle", "type": "library"},
		date(2026, 12, 12), date(2026, 12, 13), {"status": "confirmed"},
	)

	assert not shows.is_public(member_only)
	assert 'href="shows/public-show/"' in shows._next_show_html([member_only, public_show])
	assert "Member display" not in shows._calendar_html([member_only, public_show])
	visit_html = shows._upcoming_html([member_only, public_show])
	public_list, restricted_list = visit_html.split('<section class="restricted-shows"', maxsplit=1)
	assert "Member display" not in public_list
	assert "Member display" in restricted_list


def test_month_only_planned_show_uses_month_precision(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	planned = make_show(
		"tinley-park", "Tinley Park", "tinley-park-library",
		{"name": "Tinley Park Library", "city": "Tinley Park", "type": "library"},
		date(2028, 11, 1), date(2028, 11, 30),
		{"status": "tentative", "planned_month": "2028-11"},
	)

	html = shows._upcoming_html([planned])

	assert 'id="planned-shows"' in html
	assert 'datetime="2028-11"' in html
	assert "November 2028" in html
	assert 'href="tinley-park/"' in html
	assert 'class="show-card"' not in html



def test_show_source_remains_editable_while_breadcrumb_follows_the_date(monkeypatch: object) -> None:
	show = make_show(
		"weekend", "Weekend", "library", {"name": "Library"},
		date(2026, 12, 12), date(2026, 12, 13), {"status": "confirmed"},
	)
	monkeypatch.setattr(shows, "catalog", lambda: [show])
	page = SimpleNamespace(file=SimpleNamespace(src_uri="shows/weekend/index.md"), meta={})
	markdown = "# My edited show page\n\nA member added this description.\n"
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 12))

	assert shows.on_page_markdown(markdown, page, None, None) == markdown
	assert page.meta["breadcrumb_parent"] == "shows/index.md"

	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 14))
	assert shows.on_page_markdown(markdown, page, None, None) == markdown
	assert page.meta["breadcrumb_parent"] == "shows/past-shows.md"
