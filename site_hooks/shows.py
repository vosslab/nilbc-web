"""Render the public show catalog from one reviewed YAML file."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime, date, timedelta
from html import escape
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page

ROOT = Path(__file__).resolve().parent.parent
if __package__ != "site_hooks":
	# MkDocs temporarily adds only the hook directory during CLI loading.
	sys.path.insert(0, str(ROOT))
import show_layouts.footage
import show_layouts.model
import show_layouts.track
from site_hooks.region_palette import ARCHIVE_REGION_COLORS, NEUTRAL_REGION_COLORS

CATALOG_PATH = ROOT / "data" / "shows.yml"
LAYOUTS = ROOT / "data" / "show_layouts"
PLANNER_ASSETS_PATH = LAYOUTS / "planner_assets.json"
LOCATIONS = ROOT / "data" / "locations"
VENUE_LOCATIONS_PATH = LOCATIONS / "venue_locations.yml"
CHICAGO = ZoneInfo("America/Chicago")
EVENT_TYPES = ("Library Show", "Club Show", "Convention", "Community Event")
VISITOR_PERIODS = ("morning", "afternoon", "evening")
ARCHIVE_FIRST_YEAR = 2002
# Alternate hue families and fill grades from docs/COLOR_PALETTE.md.
ARCHIVE_YEAR_COLORS = (
	"#cce6ff", "#ffd080", "#bfe3bf", "#efd1fa", "#80ffe5", "#e3bfbf", "#ccd9ff",
	"#ffff80", "#bfe3e3", "#ffccee", "#bfff80", "#c0d5e2", "#ffcce6", "#ffae80",
	"#bfd1e3", "#ffeccc", "#80ff80", "#d8c3e0", "#ccfff5", "#ff8080", "#bfc8e3",
	"#ffffcc", "#80feff", "#e3bfd7", "#e6ffcc", "#84cdfa", "#e3bfd1", "#ffdfcc",
	"#80c0ff", "#e3d6bf", "#ccffcc", "#d78df2", "#bfe3dc", "#ffcccc", "#809fff",
	"#e3e3bf", "#ccffff", "#ff80d4", "#d1e3bf", "#ceebfd", "#ff80bf", "#e3ccbf",
)


@dataclass(frozen=True)
class Show:
	"""A club event, its scheduled dates, and its venue."""

	id: str
	name: str
	venue_id: str
	venue: dict
	date_ranges: tuple[tuple[date, date], ...]
	data: dict
	visitor_periods: tuple[tuple[date, tuple[str, ...]], ...] = ()

	@property
	def start(self) -> date:
		"""Return the opening day or the start of the scheduled month."""
		return self.date_ranges[0][0]

	@property
	def end(self) -> date:
		"""Return the closing day or the end of the scheduled month."""
		return self.date_ranges[-1][1]

	@property
	def has_exact_dates(self) -> bool:
		"""Return whether the catalog specifies individual show days."""
		return "month" not in self.data

	@property
	def archive_name(self) -> str:
		"""Return the normalized label used in Past shows."""
		return self.data.get("archive_name") or self.name

	@property
	def event_type(self) -> str | None:
		"""Resolve an event's classification using the catalog's venue defaults."""
		default = self.venue.get("default_event_type")
		if default is None and self.venue.get("type") == "library":
			default = "Library Show"
		return self.data.get("event_type", default)

	def is_past(self, today: date) -> bool:
		"""Identify dated shows whose last day has passed."""
		return self.has_exact_dates and self.end < today

	def visitor_periods_text(
		self, *, short_days: bool = False, within: tuple[date, date] | None = None,
	) -> str:
		"""Format the published periods for the show or one of its calendar ranges."""
		start, end = within or (self.start, self.end)
		day_format = "%a" if short_days else "%A"
		if (end - start).days >= 7:
			day_format += ", %b %-d"
		labels = []
		for day, periods in self.visitor_periods:
			if start <= day <= end:
				period_label = (
					f"{', '.join(periods[:-1])} and {periods[-1]}" if len(periods) > 1 else periods[0]
				)
				labels.append(f"{day.strftime(day_format)}: {period_label.capitalize()}")
		return " · ".join(labels)


def catalog(*, include_unlisted: bool = False) -> list[Show]:
	"""Load the show listings, including standalone event pages when requested."""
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
		for key in ("id", "venue"):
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
		date_ranges = _schedule_dates(event, show_id)
		if not re.fullmatch(rf"{date_ranges[0][0]:%Y-%m}-[a-z0-9]+(?:_[a-z0-9]+)*", show_id):
			raise ValueError(f"{show_id}: use YYYY-MM-short_name matching the opening month")
		visitor_access = event.get("visitor_access", "public")
		if visitor_access not in {"public", "members_only"}:
			raise ValueError(f"{show_id}: visitor_access must be `public` or `members_only`")
		listed_as_show = event.get("listed_as_show", True)
		if not isinstance(listed_as_show, bool):
			raise ValueError(f"{show_id}: listed_as_show must be a boolean")
		series = event.get("series")
		if "series" in event and (not isinstance(series, str) or not series.strip()):
			raise ValueError(f"{show_id}: series must be a nonempty string")
		holiday_builds = event.get("holiday_builds", False)
		if not isinstance(holiday_builds, bool):
			raise ValueError(f"{show_id}: holiday_builds must be a boolean")
		name = event.get("name") or venues[venue_id].get("name", show_id)
		visitor_periods = _visitor_periods(event, show_id, date_ranges)
		show = Show(show_id, name, venue_id, venues[venue_id], date_ranges, event, visitor_periods)
		if show.event_type is not None and show.event_type not in EVENT_TYPES:
			raise ValueError(f"{show_id}: unknown event type {show.event_type!r}")
		if listed_as_show or include_unlisted:
			shows.append(show)
	return sorted(shows, key=lambda show: (show.start, show.id), reverse=True)


def show_media(root: Path) -> dict:
	"""Read the checked-in photo catalog keyed by show ID."""
	with (root / "data" / "show_media.yml").open(encoding="utf-8") as handle:
		media = yaml.safe_load(handle)
	if media is None:
		media = {}
	if not isinstance(media, dict):
		raise ValueError("data/show_media.yml needs a mapping keyed by show id")
	return media


def _schedule_dates(event: dict, show_id: str) -> tuple[tuple[date, date], ...]:
	"""Use month bounds for listing and expiry when exact days are unknown."""
	if "date_ranges" in event:
		if {"start_date", "end_date", "month"} & event.keys():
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
	if "month" not in event:
		start = _date(event.get("start_date"), show_id, "start_date")
		end = _date(event.get("end_date"), show_id, "end_date")
		if end < start:
			raise ValueError(f"{show_id}: end_date is before start_date")
		return ((start, end),)
	month = event["month"]
	if not isinstance(month, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}", month):
		raise ValueError(f"{show_id}: month needs a YYYY-MM value")
	if {"start_date", "end_date"} & event.keys():
		raise ValueError(f"{show_id}: month cannot be combined with exact dates")
	start = _date(f"{month}-01", show_id, "month")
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


def _visitor_periods(
	event: dict, show_id: str, date_ranges: tuple[tuple[date, date], ...],
) -> tuple[tuple[date, tuple[str, ...]], ...]:
	"""Read only explicitly published periods on scheduled show days."""
	raw = event.get("visitor_periods", {})
	if not isinstance(raw, dict):
		raise ValueError(f"{show_id}: visitor_periods must map dates to lists of periods")
	if raw and "month" in event:
		raise ValueError(f"{show_id}: visitor_periods require exact show dates")
	days: dict[date, tuple[str, ...]] = {}
	for key, periods in raw.items():
		if not isinstance(key, str) and type(key) is not date:
			raise ValueError(f"{show_id}: visitor_periods needs ISO dates")
		day = _date(key, show_id, "visitor_periods")
		if day in days or not any(start <= day <= end for start, end in date_ranges):
			raise ValueError(f"{show_id}: visitor_periods needs a unique scheduled date, got {day}")
		if not isinstance(periods, list) or not periods or any(period not in VISITOR_PERIODS for period in periods):
			raise ValueError(f"{show_id}: visitor_periods for {day} needs morning, afternoon, or evening")
		if len(set(periods)) != len(periods):
			raise ValueError(f"{show_id}: visitor_periods for {day} repeats a period")
		days[day] = tuple(period for period in VISITOR_PERIODS if period in periods)
	return tuple(sorted(days.items()))


def _today() -> date:
	return datetime.now(CHICAGO).date()


def _label(show: Show) -> str:
	if not show.has_exact_dates:
		return show.start.strftime("%B %Y")
	if len(show.date_ranges) > 1:
		return _ranges_label(show.date_ranges, "%B %-d")
	if show.start == show.end:
		return show.start.strftime("%B %-d, %Y")
	if show.start.year == show.end.year and show.start.month == show.end.month:
		return f"{show.start.strftime('%B %-d')} - {show.end.strftime('%-d, %Y')}"
	return f"{show.start.strftime('%B %-d, %Y')} - {show.end.strftime('%B %-d, %Y')}"


def _ranges_label(
	date_ranges: tuple[tuple[date, date], ...], date_format: str, *, include_year: bool = True,
) -> str:
	"""Format one or more public date ranges."""
	first_year = date_ranges[0][0].year
	if date_ranges[-1][1].year != first_year:
		full_date = f"{date_format}, %Y" if include_year else date_format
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
	return f"{label}, {first_year}" if include_year else label


def _venue_line(show: Show, include_name: bool = True) -> str:
	venue = show.venue
	name = venue.get("name", show.name) if include_name else ""
	place = ", ".join(value for value in (venue.get("city"), venue.get("state")) if value)
	if name and place and name != place:
		return f"{name}, {place}"
	return place or name


def _link(show: Show, prefix: str = "", *, label: str | None = None) -> str:
	return f"<a href=\"{escape(prefix + show.id)}/\">{escape(label or show.name)}</a>"


def _split_show_name(name: str) -> tuple[str, str]:
	"""Split a branch or place qualifier without splitting words like In-Town."""
	title, _, subtitle = name.partition(" - ")
	return title, subtitle


def _show_page_title(show: Show) -> tuple[str, str]:
	"""Use the archive title and retain a branch, place, or distinct edition name."""
	title, subtitle = _split_show_name(show.archive_name)
	if subtitle:
		return title, subtitle
	old_title, qualifier = _split_show_name(show.name)
	if title.startswith(f"{old_title} "):
		return title, ""
	if title in {old_title, old_title.removesuffix(" Show")}:
		return title, qualifier
	return title, old_title


def _archive_title_cell(show: Show) -> str:
	"""Keep a show title and its branch in one link and one row header."""
	title, subtitle = _split_show_name(show.archive_name)
	if not subtitle:
		return f'<th scope="row">{_link(show, "../", label=title)}</th>'
	return (
		f'<th scope="row" data-sort-value="{escape(show.archive_name)}">'
		f'<a href="../{escape(show.id)}/"><span class="show-archive__title">{escape(title)}</span> '
		f'<span class="show-archive__subtitle">{escape(subtitle)}</span></a></th>'
	)


def is_public(show: Show) -> bool:
	"""Return whether the show is open to the general public."""
	return show.data.get("visitor_access", "public") == "public"


def _next_date(show: Show, today: date) -> date | None:
	"""Return the next scheduled day, or the remaining month's lower bound."""
	for start, end in show.date_ranges:
		if end >= today:
			return max(start, today)
	return None


def _next_show_html(shows: list[Show]) -> str:
	today = _today()
	upcoming = (
		entry for entry in shows if entry.has_exact_dates and is_public(entry) and entry.end >= today
	)
	show = min(upcoming, key=lambda entry: _next_date(entry, today), default=None)
	if show is None:
		return (
			"<p class=\"next-show next-show--empty\">Our next public show will be announced here. "
			"<a href=\"shows/past-shows/\">Explore past shows</a>.</p>"
		)
	venue = _venue_line(show, include_name=show.name != show.venue.get("name", show.name))
	location = f"<br>{escape(venue)}" if venue else ""
	return (
		"<section class=\"next-show-card\" aria-labelledby=\"next-show-title\">"
		"<p class=\"next-show-card__label\">Next public show</p>"
		f"<h2 id=\"next-show-title\">{_link(show, 'shows/')}</h2>"
		f"<p><time datetime=\"{show.start.isoformat()}\">{escape(_label(show))}</time>{location}</p></section>"
	)


def _past_show_spotlight_html(shows: list[Show], today: date) -> str:
	"""Feature one gallery photo from the public show archive for the week."""
	# Freeze eligibility at Monday so a show ending midweek cannot change that week's photo.
	monday = today - timedelta(days=today.weekday())
	media = show_media(ROOT)
	eligible = []
	for show in shows:
		if not (show.is_past(monday) and is_public(show)):
			continue
		images = media.get(show.id, {}).get("images", [])
		photo = next((image for image in images if image.get("gallery")), None)
		if photo is not None:
			eligible.append((show, photo))
	links = (
		'<div class="home-spotlight__links"><a href="shows/past-shows/">All past shows</a> '
		'<a href="builds/">Explore builds</a></div>'
	)
	if not eligible:
		html = (
			'<article class="home-spotlight home-spotlight--empty" aria-labelledby="past-show-spotlight-title">'
			'<div class="home-spotlight__copy"><h2 id="past-show-spotlight-title">From past shows</h2>'
			f'{links}</div></article>'
		)
		return html
	week_index = (monday.toordinal() - 1) // 7
	show, photo = eligible[week_index % len(eligible)]
	show_title, _ = _show_page_title(show)
	caption = photo.get("caption")
	caption_html = f'<p class="home-spotlight__caption">{escape(caption)}</p>' if caption else ""
	html = (
		'<article class="home-spotlight" aria-labelledby="past-show-spotlight-title">'
		f'<img src="{escape(photo["path"])}" alt="{escape(photo["alt"])}" '
		f'width="{photo["width"]:d}" height="{photo["height"]:d}" fetchpriority="high">'
		'<div class="home-spotlight__copy"><p class="eyebrow">From past shows</p>'
		f'<h2 id="past-show-spotlight-title">{_link(show, "shows/", label=show_title)}</h2>'
		f'<p><time datetime="{show.start:%Y-%m}">{show.start:%B %Y}</time></p>'
		f'{caption_html}{links}</div></article>'
	)
	return html


def _next_month(month_start: date) -> date:
	"""Return the first day of the month after month_start."""
	if month_start.month == 12:
		return month_start.replace(year=month_start.year + 1, month=1)
	return month_start.replace(month=month_start.month + 1)


def _month_calendar_html(
	month_start: date, selected_shows: list[Show], heading_id: str, upcoming_from: date | None = None,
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
		)] if upcoming_from is None or current >= upcoming_from else []
		highlighted = bool(matching)
		classes = "show-calendar__day show-calendar__day--show" if highlighted else "show-calendar__day"
		if upcoming_from is None:
			label = ", ".join(entry.name for entry in matching)
			details = f'<span class="visually-hidden">: {escape(label)}</span>' if label else ""
		else:
			details = "".join(
				f'<span class="visually-hidden" data-calendar-show="{escape(entry.id)}">. '
				f'{escape(current.strftime("%B %-d"))}, {escape(entry.name)}</span>'
				for entry in matching
			)
		cells.append(f'<time class="{classes}" datetime="{current.isoformat()}">{day}{details}</time>')
	month_label = escape(month_start.strftime("%B %Y"))
	key = (
		'<p class="show-calendar__key">Circled dates are show days.</p>'
		if selected_shows and upcoming_from is None else ""
	)
	if upcoming_from is None:
		opening = f'<section class="show-calendar" aria-labelledby="{heading_id}">'
		heading = f'<h2 id="{heading_id}">{month_label}</h2>'
		closing = "</section>"
	else:
		opening = f'<div class="show-calendar" role="group" aria-label="{month_label} calendar">'
		heading = ""
		closing = "</div>"
	lines = [
		opening,
		heading,
		'<div class="show-calendar__weekdays" aria-hidden="true">',
		(
			"<span>Su</span><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span>"
			if upcoming_from is not None else
			"<span>Sun</span><span>Mon</span><span>Tue</span><span>Wed</span>"
			"<span>Thu</span><span>Fri</span><span>Sat</span>"
		),
		"</div>",
		'<div class="show-calendar__days">',
		*cells,
		"</div>",
		key,
		closing,
	]
	html = "\n".join(line for line in lines if line)
	return html


def _show_months(show: Show, upcoming_from: date | None = None) -> list[date]:
	"""Return each scheduled month, optionally starting with the remaining days."""
	months = []
	for start, end in show.date_ranges:
		if upcoming_from is not None:
			if end < upcoming_from:
				continue
			start = max(start, upcoming_from)
		month_start = start.replace(day=1)
		last_month = end.replace(day=1)
		while month_start <= last_month:
			if month_start not in months:
				months.append(month_start)
			month_start = _next_month(month_start)
	return months


def show_calendar_html(show: Show) -> str:
	"""Render compact calendar context for one individually authored show page."""
	if not show.has_exact_dates:
		return ""
	sections = []
	for month_start in _show_months(show):
		heading_id = f"show-calendar-{show.id}-{month_start:%Y-%m}"
		sections.append(_month_calendar_html(month_start, [show], heading_id))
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


def venue_address(venue: dict, location: dict | None) -> str | None:
	"""Use the verified location address or a complete address from the catalog."""
	if location is not None:
		return location["address"]
	street = venue.get("address")
	town = venue.get("city")
	state = venue.get("state")
	if not (street and town and state):
		return None
	address = f"{street}, {town}, {state}"
	if venue.get("postal_code"):
		address += f" {venue['postal_code']}"
	return address


def _archive_html(shows: list[Show]) -> str:
	"""Render the complete past-show table with a keyboard-scrollable container."""
	headings = (
		("year", "Year", "number", ""),
		("date", "Date", "number", ""),
		("name", "Show", "text", ""),
		("village", "Village", "text", ""),
		("region", "Region", "text", ""),
		("type", "Event type", "text", ""),
		("members", "Members with a display", "number", "show-archive__number"),
		("track", "Track length", "number", "show-archive__number"),
		("layout", "Track layout", "text", ""),
	)
	today = _today()
	assets = show_layouts.track.load_planner_assets(PLANNER_ASSETS_PATH)
	rows = [_archive_row(show, assets) for show in shows if show.is_past(today)]
	headers = []
	for key, label, sort_type, class_name in headings:
		order = ' aria-sort="descending"' if key == "year" else ""
		class_attribute = f' class="{class_name}"' if class_name else ""
		headers.append(
			f'<th scope="col" data-sort="{key}" data-sort-type="{sort_type}"'
			f"{class_attribute}{order}>{label}</th>"
		)
	html = (
		'<div class="show-table-wrap" tabindex="0" role="region" aria-labelledby="show-archive-caption">'
		'<table class="show-archive"><caption class="visually-hidden" id="show-archive-caption">'
		"Past club shows</caption>"
		f"<thead><tr>{''.join(headers)}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
		'<p class="visually-hidden" role="status" data-sort-status></p>'
	)
	return html


def _archive_date_label(show: Show) -> str:
	"""Format the months and days for the archive's Date column."""
	if len(show.date_ranges) > 1:
		return _ranges_label(show.date_ranges, "%b %-d", include_year=False)
	label = show.start.strftime("%b %d")
	if show.start == show.end:
		return label
	same_month = (show.start.year, show.start.month) == (show.end.year, show.end.month)
	end_format = "%d" if same_month else "%b %d"
	label += "\N{EN DASH}" + show.end.strftime(end_format)
	return label


def _archive_member_count(show: Show, layout: show_layouts.model.Layout | None) -> int | None:
	"""Use the recorded headcount or count unique public display credits."""
	recorded = show.data.get("members_exhibiting")
	if recorded is not None:
		return recorded
	if layout is None:
		return None
	return len({credit.first_name for credit in (*layout.labels, *layout.exhibitors)}) or None


def _archive_row(show: Show, assets: show_layouts.track.PlannerAssets) -> str:
	"""Render the archive label and catalog municipality for one show."""
	village = show.venue.get("city")
	state = show.venue.get("state")
	if village and state and state != "IL":
		village = f"{village}, {state}"
	layout_path = LAYOUTS / f"{show.id}.yml"
	layout = show_layouts.model.load_layout(layout_path) if layout_path.is_file() else None
	region = show.venue.get("region")
	if region:
		region_color = ARCHIVE_REGION_COLORS.get(region, NEUTRAL_REGION_COLORS[0])
		region_cell = (
			f'<td class="show-archive__region" style="--archive-region-color: {region_color}">'
			f"{escape(region)}</td>"
		)
	else:
		region_cell = _archive_cell(region)
	member_cell = _archive_cell(_archive_member_count(show, layout), "show-archive__number")
	if layout is None:
		track = show.data.get("track_feet")
	else:
		track = show_layouts.footage.rounded_main_track_feet(layout, assets)
	if track is not None:
		track_value = escape(str(track))
		track_cell = (
			f'<td class="show-archive__number" data-sort-value="{track_value}">'
			f"&asymp;{track_value}&nbsp;ft</td>"
		)
	else:
		track_cell = _archive_cell(track, "show-archive__number")
	year = show.start.year
	year_label = str(year) if year == show.end.year else f"{year}\N{EN DASH}{show.end.year}"
	year_color = ARCHIVE_YEAR_COLORS[(year - ARCHIVE_FIRST_YEAR) % len(ARCHIVE_YEAR_COLORS)]
	date_key = show.start.strftime("%Y%m%d")
	row = (
		f'<tr><td class="show-archive__year" data-sort-value="{year}" '
		f'style="--archive-year-color: {year_color}">{year_label}</td>'
		f'<td data-sort-value="{date_key}"><time datetime="{show.start.isoformat()}">'
		f"{escape(_archive_date_label(show))}</time></td>"
		f"{_archive_title_cell(show)}"
		f"{_archive_cell(village)}{region_cell}{_archive_cell(show.event_type)}{member_cell}{track_cell}"
		f"{_archive_cell(show.data.get('layout_style'))}</tr>"
	)
	return row


def _archive_cell(value: object, class_name: str = "") -> str:
	"""Render one archive data cell, retaining classes for absent numeric values."""
	class_attribute = f' class="{class_name}"' if class_name else ""
	if value is None or value == "":
		unknown_class = "show-archive__unknown"
		if class_name:
			unknown_class += f" {class_name}"
		cell = f'<td class="{unknown_class}" data-sort-value="">&#8212;</td>'
		return cell
	cell = f"<td{class_attribute}>{escape(str(value))}</td>"
	return cell


def _show_link_data(show: Show) -> dict[str, str]:
	"""Build the small public link record used by show-page navigation."""
	return {
		"url": f"shows/{show.id}/",
		"name": show.name,
		"month": show.start.strftime("%b %Y"),
	}


def _navigation_location(show: Show) -> str:
	"""Name a venue compactly in chronological navigation."""
	if show.venue.get("type") == "library" and show.venue.get("city"):
		return str(show.venue["city"])
	if show.venue.get("name"):
		return str(show.venue["name"])
	return show.name


def _sequence_link(show: Show, *, direction: str, at_venue: str | None = None) -> dict[str, str]:
	"""Build one navigation target with its action, dates and tooltip."""
	month = show.start.strftime("%B %Y")
	destination = show.archive_name if show.event_type in ("Convention", "Community Event") else _navigation_location(show)
	if at_venue:
		label = f"{direction} at {at_venue}: {month}"
		action = f"{direction} at this venue:"
	else:
		label = f"{direction} show: {destination}, {month}"
		action = f"{direction} show:"
	return {
		"url": f"shows/{show.id}/",
		"label": label,
		"action": action,
		"destination": destination,
		"date": month,
		"short_date": show.start.strftime("%b %Y"),
		"brief_date": show.start.strftime("%b '%y"),
		"month": show.start.strftime("%Y-%m"),
	}


def _adjacent_shows(show: Show, candidates: list[Show]) -> tuple[Show | None, Show | None]:
	"""Return the previous and next show in chronological order."""
	ordered = sorted(candidates, key=lambda candidate: (candidate.start, candidate.id))
	for index, candidate in enumerate(ordered):
		if candidate.id == show.id:
			previous = ordered[index - 1] if index else None
			next_show = ordered[index + 1] if index + 1 < len(ordered) else None
			return previous, next_show
	return None, None


def _show_sequence(show: Show, shows: list[Show]) -> dict[str, dict[str, str] | None]:
	"""Describe chronological and same-venue targets for a five-button control row."""
	previous, next_show = _adjacent_shows(show, shows)
	venue_shows = [candidate for candidate in shows if candidate.venue_id == show.venue_id]
	previous_at_venue, next_at_venue = _adjacent_shows(show, venue_shows)
	venue_name = _navigation_location(show)
	return {
		"previous_at_venue": (
			_sequence_link(previous_at_venue, direction="Previous", at_venue=venue_name)
			if previous_at_venue else None
		),
		"previous": _sequence_link(previous, direction="Previous") if previous else None,
		"next": _sequence_link(next_show, direction="Next") if next_show else None,
		"next_at_venue": (
			_sequence_link(next_at_venue, direction="Next", at_venue=venue_name)
			if next_at_venue else None
		),
	}


def _public_neighbors(show: Show, candidates: list[Show]) -> list[Show]:
	"""Find public neighbors while retaining a members-only page as the anchor."""
	public_candidates = [candidate for candidate in candidates if is_public(candidate)]
	if show not in public_candidates:
		public_candidates.append(show)
	neighbors = _adjacent_shows(show, public_candidates)
	public_neighbors = [candidate for candidate in neighbors if candidate is not None and is_public(candidate)]
	return public_neighbors


def _show_discovery(show: Show, shows: list[Show]) -> dict[str, object]:
	"""Describe a show's closest venue, series, seasonal, and library connections."""
	venue_shows = [candidate for candidate in shows if candidate.venue_id == show.venue_id]
	venue_neighbors = _public_neighbors(show, venue_shows)
	series_name = show.data.get("series", show.archive_name)
	series_shows = [
		candidate
		for candidate in shows
		if candidate.data.get("series", candidate.archive_name) == series_name
	]
	series_neighbors = _public_neighbors(show, series_shows)
	venue_neighbor_ids = {candidate.id for candidate in venue_neighbors}
	series_neighbors = [
		candidate for candidate in series_neighbors if candidate.id not in venue_neighbor_ids
	]
	discovery = {
		"venue": [_show_link_data(candidate) for candidate in venue_neighbors],
		"series": [_show_link_data(candidate) for candidate in series_neighbors],
		"holiday": show.data.get("holiday_builds", False),
		"is_library": show.event_type == "Library Show",
	}
	return discovery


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
	"""Render time-sensitive listings and set navigation for each show page."""
	if re.fullmatch(r"shows/[a-z0-9][a-z0-9_-]*/index\.md", page.file.src_uri):
		show_id = page.file.src_uri.split("/")[1]
		shows = catalog()
		for show in shows:
			if show.id != show_id:
				continue
			page.meta["breadcrumb_parent"] = (
				"shows/past-shows.md" if show.is_past(_today()) else "shows/index.md"
			)
			page.meta.pop("show_previous", None)
			page.meta.pop("show_next", None)
			page.meta["show_sequence"] = _show_sequence(show, shows)
			page.meta["show_discovery"] = _show_discovery(show, shows)
			title, subtitle = _show_page_title(show)
			if (title, subtitle) != (show.name, "") and f"# {show.name}" in markdown.splitlines():
				page.meta["show_heading"] = (title, subtitle)
				page.meta.setdefault("title", title)
			break
		return markdown
	if page.file.src_uri not in ("index.md", "shows/past-shows.md"):
		return markdown
	shows = catalog()
	if page.file.src_uri == "index.md":
		markdown = markdown.replace("<!-- next-show -->", _next_show_html(shows))
		return markdown.replace("<!-- past-show-spotlight -->", _past_show_spotlight_html(shows, _today()))
	return markdown.replace("<!-- show-archive -->", _archive_html(shows))


def on_page_content(html: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Present the series and subtitle while preserving the original heading anchor."""
	heading = page.meta.get("show_heading")
	if heading is None:
		return html
	match = re.search(r"(<h1\b[^>]*>)[^<]*(.*?)</h1>", html, re.DOTALL)
	if match is None:
		return html
	title, subtitle = heading
	replacement = f"{match[1]}{escape(title)}{match[2]}</h1>"
	if subtitle:
		replacement += f'\n<p class="show-page__subtitle">{escape(subtitle)}</p>'
	return html[:match.start()] + replacement + html[match.end():]
