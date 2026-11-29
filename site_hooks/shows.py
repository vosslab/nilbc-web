"""Render the public show catalog from one reviewed YAML file."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime, date
from html import escape
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "shows.yml"
LOCATIONS = ROOT / "data" / "locations"
VENUE_LOCATIONS_PATH = LOCATIONS / "venue_locations.yml"
CHICAGO = ZoneInfo("America/Chicago")


@dataclass(frozen=True)
class Show:
	"""A public exhibition and the venue at which it happened."""

	id: str
	name: str
	venue_id: str
	venue: dict
	date_ranges: tuple[tuple[date, date], ...]
	data: dict

	@property
	def start(self) -> date:
		"""Return the first public date."""
		return self.date_ranges[0][0]

	@property
	def end(self) -> date:
		"""Return the final public date."""
		return self.date_ranges[-1][1]


def catalog() -> list[Show]:
	"""Load and validate the checked-in show catalog."""
	with CATALOG_PATH.open() as handle:
		raw = yaml.safe_load(handle) or {}
	venues = raw.get("venues", {})
	events = raw.get("events", [])
	if not isinstance(venues, dict) or not isinstance(events, list):
		raise ValueError("data/shows.yml needs `venues:` and `events:` collections")
	shows = []
	seen = set()
	for event in events:
		if not isinstance(event, dict):
			raise ValueError("each catalog event must be a mapping")
		for key in ("id", "venue", "status"):
			if key not in event:
				raise ValueError(f"catalog event needs `{key}`")
		show_id = event["id"]
		if not isinstance(show_id, str):
			raise ValueError(f"invalid show id: {show_id!r}")
		if show_id in seen:
			raise ValueError(f"invalid or duplicate show id: {show_id!r}")
		seen.add(show_id)
		venue_id = event["venue"]
		if venue_id not in venues:
			raise ValueError(f"{show_id}: unknown venue `{venue_id}`")
		status = event["status"]
		if status not in {"confirmed", "tentative"}:
			raise ValueError(f"{show_id}: status must be `confirmed` or `tentative`")
		date_ranges = _schedule_dates(event, show_id)
		if not re.fullmatch(rf"{date_ranges[0][0]:%Y-%m}-[a-z0-9]+(?:_[a-z0-9]+)*", show_id):
			raise ValueError(f"{show_id}: use YYYY-MM-short_name matching the opening month")
		visitor_access = event.get("visitor_access", "public")
		if visitor_access not in {"public", "members_only"}:
			raise ValueError(f"{show_id}: visitor_access must be `public` or `members_only`")
		name = event.get("name") or venues[venue_id].get("name", show_id)
		shows.append(
			Show(show_id, name, venue_id, venues[venue_id], date_ranges, event)
		)
	return sorted(shows, key=lambda show: (show.start, show.id), reverse=True)


def _schedule_dates(event: dict, show_id: str) -> tuple[tuple[date, date], ...]:
	"""Use month bounds for listing and expiry when the planned weekend is unknown."""
	if "date_ranges" in event:
		if {"start_date", "end_date", "planned_month"} & event.keys():
			raise ValueError(f"{show_id}: date_ranges cannot be combined with other date fields")
		raw_ranges = event["date_ranges"]
		if not isinstance(raw_ranges, list) or not raw_ranges:
			raise ValueError(f"{show_id}: date_ranges needs one or more date pairs")
		ranges = []
		for index, date_range in enumerate(raw_ranges, start=1):
			if not isinstance(date_range, list) or len(date_range) != 2:
				raise ValueError(f"{show_id}: date_ranges item {index} needs start and end dates")
			start = _date(date_range[0], show_id, f"date_ranges item {index} start")
			end = _date(date_range[1], show_id, f"date_ranges item {index} end")
			if end < start:
				raise ValueError(f"{show_id}: date_ranges item {index} ends before it starts")
			if ranges and start <= ranges[-1][1]:
				raise ValueError(f"{show_id}: date_ranges must be chronological and non-overlapping")
			ranges.append((start, end))
		return tuple(ranges)
	if "planned_month" not in event:
		start = _date(event.get("start_date"), show_id, "start_date")
		end = _date(event.get("end_date"), show_id, "end_date")
		if end < start:
			raise ValueError(f"{show_id}: end_date is before start_date")
		return ((start, end),)
	month = event["planned_month"]
	if not isinstance(month, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}", month):
		raise ValueError(f"{show_id}: planned_month needs a YYYY-MM value")
	if event.get("status") != "tentative" or {"start_date", "end_date"} & event.keys():
		raise ValueError(f"{show_id}: use planned_month for tentative shows without exact dates")
	start = _date(f"{month}-01", show_id, "planned_month")
	return ((start, start.replace(day=monthrange(start.year, start.month)[1])),)


def _date(value: object, show_id: str, field: str) -> date:
	if isinstance(value, date):
		return value
	if isinstance(value, str):
		try:
			return date.fromisoformat(value)
		except ValueError as error:
			raise ValueError(f"{show_id}: invalid {field} `{value}`") from error
	raise ValueError(f"{show_id}: {field} needs an ISO date")


def _today() -> date:
	return datetime.now(CHICAGO).date()


def _label(show: Show) -> str:
	if "planned_month" in show.data:
		return show.start.strftime("%B %Y")
	if len(show.date_ranges) > 1:
		return _ranges_label(show.date_ranges, "%B %-d")
	if show.start == show.end:
		return show.start.strftime("%B %-d, %Y")
	if show.start.year == show.end.year and show.start.month == show.end.month:
		return f"{show.start.strftime('%B %-d')} - {show.end.strftime('%-d, %Y')}"
	return f"{show.start.strftime('%B %-d, %Y')} - {show.end.strftime('%B %-d, %Y')}"


def _ranges_label(
	date_ranges: tuple[tuple[date, date], ...], date_format: str, *, year_first: bool = False,
) -> str:
	"""Format one or more public date ranges."""
	first_year = date_ranges[0][0].year
	if date_ranges[-1][1].year != first_year:
		full_date = f"%Y, {date_format}" if year_first else f"{date_format}, %Y"
		return " and ".join(
			start.strftime(full_date) if start == end
			else f"{start.strftime(full_date)}-{end.strftime(full_date)}"
			for start, end in date_ranges
		)
	labels = []
	previous_start = None
	for start, end in date_ranges:
		same_month = previous_start and start.month == previous_start.month
		start_label = start.strftime("%-d" if same_month else date_format)
		if start == end:
			labels.append(start_label)
		elif start.month == end.month:
			labels.append(f"{start_label}-{end.strftime('%-d')}")
		else:
			labels.append(f"{start_label}-{end.strftime(date_format)}")
		previous_start = start
	label = " and ".join(labels)
	return f"{first_year}, {label}" if year_first else f"{label}, {first_year}"


def _venue_line(show: Show, include_name: bool = True) -> str:
	venue = show.venue
	name = venue.get("name", show.name) if include_name else ""
	return ", ".join(value for value in (name, venue.get("city"), venue.get("state")) if value)


def _link(show: Show, prefix: str = "") -> str:
	return f"<a href=\"{escape(prefix + show.id)}/\">{escape(show.name)}</a>"


def is_confirmed(show: Show) -> bool:
	"""Return whether the catalog explicitly marks a show as confirmed."""
	return show.data["status"] == "confirmed"


def is_public(show: Show) -> bool:
	"""Return whether a confirmed listing is open to the general public."""
	return show.data.get("visitor_access", "public") == "public"


def _upcoming(shows: list[Show], today: date) -> list[Show]:
	"""Return confirmed future shows that a general visitor can attend."""
	upcoming = (
		show
		for show in shows
		if _next_date(show, today) is not None and is_confirmed(show) and is_public(show)
	)
	return sorted(upcoming, key=lambda show: _next_date(show, today))


def _next_date(show: Show, today: date) -> date | None:
	"""Return the next public date, including a current multi-day range."""
	for start, end in show.date_ranges:
		if end >= today:
			return max(start, today)
	return None


def _next_show_html(shows: list[Show]) -> str:
	upcoming = _upcoming(shows, _today())
	if not upcoming:
		return (
			"<p class=\"next-show next-show--empty\">Our next public show will be announced here. "
			"<a href=\"shows/past-shows/\">Explore past shows</a>.</p>"
		)
	show = upcoming[0]
	venue = _venue_line(show, include_name=show.name != show.venue.get("name", show.name))
	location = f"<br>{escape(venue)}" if venue else ""
	return (
		"<section class=\"next-show-card\" aria-labelledby=\"next-show-title\">"
		"<p class=\"next-show-card__label\">Next public show</p>"
		f"<h2 id=\"next-show-title\">{_link(show, 'shows/')}</h2>"
		f"<p><time datetime=\"{show.start.isoformat()}\">{escape(_label(show))}</time>{location}</p></section>"
	)


def _calendar_html(shows: list[Show]) -> str:
	"""Render the month containing the next public show on the Visit page."""
	today = _today()
	upcoming = _upcoming(shows, today)
	if not upcoming:
		return ""
	show = upcoming[0]
	next_date = _next_date(show, today)
	month_start = next_date.replace(day=1)
	html = _month_calendar_html(month_start, upcoming, "show-calendar-title")
	return html


def _next_month(month_start: date) -> date:
	"""Return the first day of the month after month_start."""
	if month_start.month == 12:
		return month_start.replace(year=month_start.year + 1, month=1)
	return month_start.replace(month=month_start.month + 1)


def _month_calendar_html(
	month_start: date, selected_shows: list[Show], heading_id: str, planned: bool = False,
) -> str:
	"""Render one calendar month with dates from the selected shows highlighted."""
	weekday = month_start.weekday()
	first_sunday = (weekday + 1) % 7
	next_month = _next_month(month_start)
	days = (next_month - month_start).days
	cells = [
		'<span class="show-calendar__blank" aria-hidden="true"></span>'
		for _ in range(first_sunday)
	]
	for day in range(1, days + 1):
		current = month_start.replace(day=day)
		matching = [entry for entry in selected_shows if any(
			start <= current <= end for start, end in entry.date_ranges
		)]
		highlighted = bool(matching)
		classes = "show-calendar__day show-calendar__day--show" if highlighted else "show-calendar__day"
		label = ", ".join(entry.name for entry in matching)
		details = f'<span class="visually-hidden">: {escape(label)}</span>' if label else ""
		cells.append(f'<time class="{classes}" datetime="{current.isoformat()}">{day}{details}</time>')
	key = "Circled dates are planned show days." if planned else "Circled dates are show days."
	lines = [
		f'<section class="show-calendar" aria-labelledby="{heading_id}">',
		f'<h2 id="{heading_id}">{escape(month_start.strftime("%B %Y"))}</h2>',
		'<div class="show-calendar__weekdays" aria-hidden="true">',
		"<span>Sun</span><span>Mon</span><span>Tue</span><span>Wed</span>",
		"<span>Thu</span><span>Fri</span><span>Sat</span></div>",
		'<div class="show-calendar__days">',
		*cells,
		"</div>",
		f'<p class="show-calendar__key">{key}</p>',
		"</section>",
	]
	html = "\n".join(lines)
	return html


def _show_months(show: Show) -> list[date]:
	"""Return each calendar month containing one or more dated show days."""
	months = []
	for start, end in show.date_ranges:
		month_start = start.replace(day=1)
		last_month = end.replace(day=1)
		while month_start <= last_month:
			if month_start not in months:
				months.append(month_start)
			month_start = _next_month(month_start)
	return months


def show_calendar_html(show: Show) -> str:
	"""Render compact calendar context for one individually authored show page."""
	if "planned_month" in show.data:
		return ""
	planned = show.data["status"] == "tentative"
	sections = []
	for month_start in _show_months(show):
		heading_id = f"show-calendar-{show.id}-{month_start:%Y-%m}"
		sections.append(_month_calendar_html(month_start, [show], heading_id, planned))
	lines = ['<div class="show-date-calendars">', *sections, "</div>"]
	html = "\n".join(lines)
	return html


def venue_locations() -> dict[str, dict]:
	"""Load verified coordinates and directions addresses for catalog venues."""
	with VENUE_LOCATIONS_PATH.open(encoding="utf-8") as handle:
		locations = yaml.safe_load(handle)
	if not isinstance(locations, dict):
		raise ValueError("data/locations/venue_locations.yml must contain venues keyed by ID")
	for venue_id, location in locations.items():
		if not isinstance(venue_id, str) or not isinstance(location, dict):
			raise ValueError("venue locations need string venue IDs and mapping values")
		coordinates = location.get("coordinates")
		if not isinstance(coordinates, list) or len(coordinates) != 2:
			raise ValueError(f"{venue_id}: location needs [latitude, longitude] coordinates")
		latitude, longitude = coordinates
		if not (
			type(latitude) in (int, float) and -90 <= latitude <= 90
			and type(longitude) in (int, float) and -180 <= longitude <= 180
		):
			raise ValueError(f"{venue_id}: location coordinates are invalid")
		if not isinstance(location.get("address"), str) or not location["address"]:
			raise ValueError(f"{venue_id}: location needs an address")
		if not isinstance(location.get("source"), str) or not location["source"]:
			raise ValueError(f"{venue_id}: location needs a source")
	return locations


def _show_coordinates(venue_id: str, locations: dict[str, dict]) -> str:
	"""Attach verified venue coordinates when a distance can be calculated."""
	location = locations.get(venue_id)
	if location is None:
		return ""
	latitude, longitude = location["coordinates"]
	return f' data-show-lat="{latitude}" data-show-lon="{longitude}"'


def _upcoming_html(shows: list[Show]) -> str:
	today = _today()
	upcoming = _upcoming(shows, today)
	restricted = _restricted_html(shows, today)
	planned = _planned_html(shows, today)
	if not upcoming:
		return "<p>Check back for our next public show.</p>" + restricted + planned
	locations = venue_locations()
	items = []
	for show in upcoming:
		hours = f"<p>{escape(str(show.data['hours']))}</p>" if show.data.get("hours") else ""
		items.append(
			f'<article class="show-card"{_show_coordinates(show.venue_id, locations)}>'
			f"<h3>{_link(show)}</h3>"
			f"<p><time datetime=\"{show.start.isoformat()}\">"
			f"{escape(_label(show))}</time><br>{escape(_venue_line(show))}</p>"
			f"{hours}</article>"
		)
	return (
		'<div class="visit-schedule">'
		'<section class="show-list" aria-labelledby="public-shows-title">'
		'<h2 id="public-shows-title">Upcoming public shows</h2>'
		f'{"".join(items)}</section>{_calendar_html(shows)}</div>'
		f'{restricted}{planned}'
	)


def _restricted_html(shows: list[Show], today: date) -> str:
	"""List upcoming shows for members of the host venue."""
	restricted = sorted(
		(
			show for show in shows
			if _next_date(show, today) is not None and is_confirmed(show) and not is_public(show)
		),
		key=lambda show: _next_date(show, today),
	)
	if not restricted:
		return ""
	items = []
	for show in restricted:
		note = escape(str(show.data.get("visitor_access_note", "")))
		item = (
			"<article>"
			f"<h3>{_link(show)}</h3>"
			f"<p><time datetime=\"{show.start.isoformat()}\">{escape(_label(show))}</time><br>"
			f"{escape(_venue_line(show))}</p>"
		)
		if note:
			item += f"<p>{note}</p>"
		items.append(item + "</article>")
	return (
		'<section class="restricted-shows" aria-labelledby="restricted-shows-title">'
		'<h2 id="restricted-shows-title">Member-only Shows</h2>'
		"<p>These shows are open to members of the host venue.</p>"
		f"{''.join(items)}</section>"
	)


def _planned_html(shows: list[Show], today: date) -> str:
	planned = sorted(
		(show for show in shows if show.end >= today and show.data["status"] == "tentative"),
		key=lambda show: show.start,
	)
	if not planned:
		return ""
	items = []
	for show in planned:
		date_value = show.data.get("planned_month") or show.start.isoformat()
		items.append(
			f'<li><time datetime="{date_value}">{escape(_label(show))}</time> '
			f'&ndash; {_link(show)}</li>'
		)
	return (
		'<h2 id="planned-shows">Planned shows</h2>'
		'<p>Dates and venues may change. Check back before making plans.</p>'
		f"<ul>{''.join(items)}</ul>"
	)


def _archive_html(shows: list[Show]) -> str:
	"""Render the complete past-show table with a keyboard-scrollable container."""
	headings = (
		("date", "Date"), ("name", "Show"), ("village", "Village"),
		("region", "Region"), ("type", "Venue type"),
		("members", "Members exhibiting"), ("track", "Track length (ft)"), ("layout", "Track layout"),
	)
	today = _today()
	rows = [_archive_row(show) for show in shows if show.end < today and is_confirmed(show)]
	headers = []
	for key, label in headings:
		order = ' aria-sort="descending"' if key == "date" else ""
		headers.append(f'<th scope="col" data-sort="{key}"{order}>{label}</th>')
	html = (
		'<div class="show-table-wrap" tabindex="0" role="region" aria-labelledby="show-archive-caption">'
		'<table class="show-archive"><caption class="visually-hidden" id="show-archive-caption">'
		"Every documented past club show.</caption>"
		f"<thead><tr>{''.join(headers)}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
		'<p class="visually-hidden" role="status" data-sort-status></p>'
	)
	return html


def _archive_date_label(show: Show) -> str:
	"""Use year-first dates and retain the full public date range."""
	if len(show.date_ranges) > 1:
		return _ranges_label(show.date_ranges, "%b %-d", year_first=True)
	label = show.start.strftime("%Y, %b %d")
	if show.start == show.end:
		return label
	if show.start.year != show.end.year:
		end_format = "%Y, %b %d"
	elif show.start.month != show.end.month:
		end_format = "%b %d"
	else:
		end_format = "%d"
	label += "\N{EN DASH}" + show.end.strftime(end_format)
	return label


def _archive_row(show: Show) -> str:
	"""List distinct venue names beneath the title and use the catalog municipality."""
	venue_name = show.venue.get("name", "")
	venue = ""
	if venue_name and venue_name.casefold() != show.name.casefold():
		venue = f'<span class="show-archive__venue">{escape(venue_name)}</span>'
	venue_type = show.venue.get("type")
	cells = (
		show.venue.get("city"), show.venue.get("region"),
		venue_type.capitalize() if venue_type else None, show.data.get("members_exhibiting"),
	)
	track = show.data.get("track_feet")
	planned_track = show.data.get("planned_main_track_feet")
	if track is not None and show.data.get("track_feet_approximate"):
		track_value = escape(str(track))
		track_cell = f'<td data-sort-value="{track_value}">About {track_value}</td>'
	elif track is not None:
		track_cell = _archive_cell(track)
	elif planned_track is not None:
		track_value = escape(str(planned_track))
		track_cell = f'<td data-sort-value="{track_value}">About {track_value} (plan)</td>'
	else:
		track_cell = _archive_cell(track)
	date_key = show.start.strftime("%Y%m%d")
	row = (
		f'<tr><td data-sort-value="{date_key}"><time datetime="{show.start.isoformat()}">'
		f"{escape(_archive_date_label(show))}</time></td>"
		f'<th scope="row" data-sort-value="{escape(show.name)}">{_link(show, "../")}{venue}</th>'
		f"{''.join(_archive_cell(value) for value in cells)}{track_cell}"
		f"{_archive_cell(show.data.get('layout_style'))}</tr>"
	)
	return row


def _archive_cell(value: object) -> str:
	if value is None or value == "":
		return '<td class="show-archive__unknown" data-sort-value="">&#8212;</td>'
	cell = f"<td>{escape(str(value))}</td>"
	return cell


def on_files(files: Files, config: MkDocsConfig) -> Files:
	"""Expose the ZIP data used by the browser."""
	# Material copies its default favicon even when the theme uses our brand icon.
	default_favicon = files.get_file_from_path("assets/images/favicon.png")
	if default_favicon is not None:
		files.remove(default_favicon)
	files.append(File.generated(
		config, "assets/data/zip_centroids.csv", abs_src_path=str(LOCATIONS / "zip_centroids.csv")
	))
	return files


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Render time-sensitive listings and assign the current show breadcrumb."""
	if re.fullmatch(r"shows/[a-z0-9][a-z0-9_-]*/index\.md", page.file.src_uri):
		show_id = page.file.src_uri.split("/")[1]
		show = next((entry for entry in catalog() if entry.id == show_id), None)
		if show is not None:
			page.meta["breadcrumb_parent"] = (
				"shows/past-shows.md" if is_confirmed(show) and show.end < _today() else "shows/index.md"
			)
		return markdown
	if page.file.src_uri not in ("index.md", "shows/index.md", "shows/past-shows.md"):
		return markdown
	shows = catalog()
	if page.file.src_uri == "index.md":
		return markdown.replace("<!-- next-show -->", _next_show_html(shows))
	if page.file.src_uri == "shows/index.md":
		return markdown.replace("<!-- upcoming-shows -->", _upcoming_html(shows))
	return markdown.replace("<!-- show-archive -->", _archive_html(shows))
