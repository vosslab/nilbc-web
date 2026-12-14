"""Build portable calendar exports from reviewed show catalog dates."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlencode, urlsplit

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files

from site_hooks.shows import Show, _ranges_label, is_public


GOOGLE_CALENDAR_URL = "https://calendar.google.com/calendar/render"


@dataclass(frozen=True)
class CalendarRange:
	"""One confirmed all-day range that a calendar can represent accurately."""

	index: int
	start: date
	end: date


@dataclass(frozen=True)
class CalendarExport:
	"""A static ICS asset and matching Google Calendar compose links."""

	asset_path: str
	google_links: tuple[tuple[str, str], ...]
	_show: Show
	_site_url: str
	_location: str
	_ranges: tuple[CalendarRange, ...]

	def icalendar(self, stamp: datetime) -> bytes:
		"""Return an RFC 5545 calendar with one event for every confirmed range."""
		if stamp.tzinfo is None:
			stamp = stamp.replace(tzinfo=timezone.utc)
		stamp_utc = stamp.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
		host = urlsplit(self._site_url).hostname or "nilbc-web"
		lines = [
			"BEGIN:VCALENDAR",
			"VERSION:2.0",
			"PRODID:-//Northern Illinois Brick Club//Show Calendar//EN",
			"CALSCALE:GREGORIAN",
		]
		for calendar_range in self._ranges:
			end_exclusive = calendar_range.end + timedelta(days=1)
			lines.extend((
				"BEGIN:VEVENT",
				f"UID:{self._show.id}-{calendar_range.index}@{host}",
				f"DTSTAMP:{stamp_utc}",
				f"DTSTART;VALUE=DATE:{calendar_range.start:%Y%m%d}",
				f"DTEND;VALUE=DATE:{end_exclusive:%Y%m%d}",
				f"SUMMARY:{_ical_text(self._show.name)}",
				f"LOCATION:{_ical_text(self._location)}",
				f"DESCRIPTION:{_ical_text(_description(self._show, self._site_url, calendar_range))}",
				f"URL:{_show_url(self._site_url, self._show)}",
				"TRANSP:TRANSPARENT",
				"END:VEVENT",
			))
		lines.append("END:VCALENDAR")
		content = "\r\n".join(_fold_line(line) for line in lines) + "\r\n"
		payload = content.encode("utf-8")
		return payload


def calendar_export(
	show: Show, today: date, site_url: str, address: str | None,
) -> CalendarExport | None:
	"""Create an exact-date calendar export when at least one show day remains."""
	if not show.has_exact_dates:
		return None
	ranges = tuple(
		CalendarRange(index, start, end)
		for index, (start, end) in enumerate(show.date_ranges, start=1)
		if end >= today
	)
	if not ranges:
		return None
	location = address or str(show.venue.get("name") or show.name)
	clean_site_url = site_url.rstrip("/")
	links = tuple(
		(_google_label(calendar_range, len(ranges)), _google_url(show, clean_site_url, location, calendar_range))
		for calendar_range in ranges
	)
	export = CalendarExport(
		f"assets/calendars/{show.id}.ics", links, show, clean_site_url, location, ranges,
	)
	return export


def register_calendar_exports(
	files: Files,
	config: MkDocsConfig,
	shows: list[Show],
	today: date,
	address_for: Callable[[Show], str | None],
) -> dict[str, CalendarExport]:
	"""Add current exact-date show calendars and return them by show identifier."""
	stamp = datetime.now(timezone.utc)
	exports = {}
	for show in shows:
		export = calendar_export(show, today, config.site_url, address_for(show))
		if export is None:
			continue
		files.append(File.generated(config, export.asset_path, content=export.icalendar(stamp)))
		exports[show.id] = export
	return exports


def _description(show: Show, site_url: str, calendar_range: CalendarRange) -> str:
	"""Keep confirmed visitor information in a plain-text calendar description."""
	parts = [_show_url(site_url, show)]
	visitor_periods = show.visitor_periods_text(within=(calendar_range.start, calendar_range.end))
	if visitor_periods:
		parts.append(f"Visitor hours: {visitor_periods}")
	if not is_public(show):
		note = show.data.get("visitor_access_note", "Open to members of the host venue only.")
		parts.append(f"Access: {note}")
	description = "\n".join(parts)
	return description


def _show_url(site_url: str, show: Show) -> str:
	"""Return the canonical public page for a catalog show."""
	url = f"{site_url.rstrip('/')}/shows/{show.id}/"
	return url


def _google_url(show: Show, site_url: str, location: str, calendar_range: CalendarRange) -> str:
	"""Build Google Calendar's documented all-day compose URL."""
	end_exclusive = calendar_range.end + timedelta(days=1)
	parameters = {
		"action": "TEMPLATE",
		"text": show.name,
		"dates": f"{calendar_range.start:%Y%m%d}/{end_exclusive:%Y%m%d}",
		"details": _description(show, site_url, calendar_range),
		"location": location,
	}
	url = GOOGLE_CALENDAR_URL + "?" + urlencode(parameters)
	return url


def _google_label(calendar_range: CalendarRange, count: int) -> str:
	"""Name a compose action without ambiguity when a show has multiple ranges."""
	if count == 1:
		return "Add to Google Calendar"
	dates = _ranges_label(((calendar_range.start, calendar_range.end),), "%b %-d")
	label = f"Add {dates} to Google Calendar"
	return label


def _ical_text(value: str) -> str:
	"""Escape a TEXT property value without changing its visible meaning."""
	escaped = value.replace("\\", "\\\\")
	escaped = escaped.replace(";", "\\;").replace(",", "\\,")
	escaped = escaped.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")
	return escaped


def _fold_line(line: str) -> str:
	"""Fold a content line at 75 UTF-8 octets without splitting a code point."""
	parts = []
	current = ""
	current_bytes = 0
	for character in line:
		character_bytes = len(character.encode("utf-8"))
		if current_bytes + character_bytes > 75:
			parts.append(current)
			current = " " + character
			current_bytes = 1 + character_bytes
		else:
			current += character
			current_bytes += character_bytes
	if current:
		parts.append(current)
	folded = "\r\n".join(parts)
	return folded
