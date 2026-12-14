from datetime import date, datetime, timezone
from urllib.parse import parse_qs, urlsplit

from site_hooks.calendar_exports import calendar_export
from site_hooks.shows import Show


SITE_URL = "https://vosslab.github.io/nilbc-web/"


def make_show(
	show_id: str,
	date_ranges: tuple[tuple[date, date], ...],
	data: dict | None = None,
	visitor_periods: tuple[tuple[date, tuple[str, ...]], ...] = (),
) -> Show:
	"""Create a concrete show with compact catalog data for calendar exports."""
	show = Show(
		show_id,
		"Brick Days, North; East",
		"venue",
		{"name": "Library, North; East", "type": "library"},
		date_ranges,
		data or {},
		visitor_periods,
	)
	return show


def test_exact_calendar_export_uses_exclusive_all_day_end_and_escapes_text() -> None:
	show = make_show(
		"2027-05-brick_days",
		((date(2027, 5, 1), date(2027, 5, 2)),),
		{"source_hours": "Saturday 9 a.m. to 5 p.m."},
		((date(2027, 5, 1), ("morning", "afternoon")), (date(2027, 5, 2), ("afternoon",))),
	)
	export = calendar_export(show, date(2027, 4, 1), SITE_URL, "1 Main St, North; East")

	assert export is not None
	assert export.asset_path == "assets/calendars/2027-05-brick_days.ics"
	content = export.icalendar(datetime(2026, 12, 14, 18, 30, tzinfo=timezone.utc)).decode()
	assert content.startswith("BEGIN:VCALENDAR\r\n")
	assert "DTSTART;VALUE=DATE:20270501\r\nDTEND;VALUE=DATE:20270503" in content
	assert "SUMMARY:Brick Days\\, North\\; East" in content
	assert "LOCATION:1 Main St\\, North\\; East" in content
	unfolded = content.replace("\r\n ", "")
	assert "DESCRIPTION:https://vosslab.github.io/nilbc-web/shows/2027-05-brick_days/\\nVisitor hours: " in unfolded
	assert "Saturday: Morning and afternoon · Sunday: Afternoon" in unfolded
	assert "9 a.m." not in unfolded
	assert "UID:2027-05-brick_days-1@vosslab.github.io" in content


def test_disjoint_calendar_ranges_get_separate_events_and_google_dates() -> None:
	show = make_show(
		"2027-05-split",
		((date(2027, 5, 1), date(2027, 5, 2)), (date(2027, 5, 15), date(2027, 5, 16))),
		visitor_periods=(
			(date(2027, 5, 1), ("morning",)), (date(2027, 5, 2), ("afternoon",)),
			(date(2027, 5, 15), ("morning", "afternoon")), (date(2027, 5, 16), ("afternoon",)),
		),
	)
	export = calendar_export(show, date(2027, 4, 1), SITE_URL, None)

	assert export is not None
	content = export.icalendar(datetime(2026, 12, 14, tzinfo=timezone.utc)).decode()
	assert content.count("BEGIN:VEVENT") == 2
	assert "UID:2027-05-split-1@vosslab.github.io" in content
	assert "UID:2027-05-split-2@vosslab.github.io" in content
	assert content.count("DTSTART;VALUE=DATE:20270501") == 1
	assert content.count("DTSTART;VALUE=DATE:20270515") == 1
	assert [label for label, _ in export.google_links] == [
		"Add May 1-2, 2027 to Google Calendar",
		"Add May 15-16, 2027 to Google Calendar",
	]
	parameters = [parse_qs(urlsplit(url).query) for _, url in export.google_links]
	assert [query["dates"] for query in parameters] == [["20270501/20270503"], ["20270515/20270517"]]
	assert parameters[1]["location"] == ["Library, North; East"]
	assert parameters[0]["details"] == [
		"https://vosslab.github.io/nilbc-web/shows/2027-05-split/\n"
		"Visitor hours: Saturday: Morning · Sunday: Afternoon",
	]
	assert parameters[1]["details"] == [
		"https://vosslab.github.io/nilbc-web/shows/2027-05-split/\n"
		"Visitor hours: Saturday: Morning and afternoon · Sunday: Afternoon",
	]


def test_ongoing_range_keeps_its_actual_start_date() -> None:
	show = make_show("2027-05-ongoing", ((date(2027, 5, 1), date(2027, 5, 2)),))
	export = calendar_export(show, date(2027, 5, 2), SITE_URL, None)

	assert export is not None
	content = export.icalendar(datetime(2026, 12, 14, tzinfo=timezone.utc)).decode()
	assert "DTSTART;VALUE=DATE:20270501" in content


def test_month_only_and_finished_shows_have_no_calendar_export() -> None:
	month_only = make_show("2028-11-month", ((date(2028, 11, 1), date(2028, 11, 30)),), {"month": "2028-11"})
	finished = make_show("2026-01-finished", ((date(2026, 1, 2), date(2026, 1, 3)),))

	assert calendar_export(month_only, date(2027, 1, 1), SITE_URL, None) is None
	assert calendar_export(finished, date(2027, 1, 1), SITE_URL, None) is None


def test_icalendar_folds_unicode_content_lines_at_75_octets() -> None:
	show = make_show("2027-05-unicode", ((date(2027, 5, 1), date(2027, 5, 1)),))
	address = "Avenue " + "caf\u00e9 \U0001f9f1 " * 30
	export = calendar_export(show, date(2027, 1, 1), SITE_URL, address)

	assert export is not None
	content = export.icalendar(datetime(2026, 12, 14, tzinfo=timezone.utc)).decode()
	for line in content.split("\r\n"):
		assert len(line.encode()) <= 75
	assert address in content.replace("\r\n ", "")
