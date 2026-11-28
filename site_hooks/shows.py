"""Render the public show catalog from one reviewed YAML file."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime, date
from html import escape
from pathlib import Path
import re
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "shows.yml"
MEDIA_PATH = ROOT / "data" / "show_media.yml"
LOCATIONS = ROOT / "data" / "locations"
CHICAGO = ZoneInfo("America/Chicago")


@dataclass(frozen=True)
class Show:
	"""A public exhibition and the venue at which it happened."""

	id: str
	name: str
	venue_id: str
	venue: dict
	start: date
	end: date
	data: dict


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
		for key in ("id", "venue"):
			if key not in event:
				raise ValueError(f"catalog event needs `{key}`")
		show_id = event["id"]
		if not isinstance(show_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", show_id):
			raise ValueError(f"invalid show id: {show_id!r}")
		if show_id in seen:
			raise ValueError(f"invalid or duplicate show id: {show_id!r}")
		seen.add(show_id)
		venue_id = event["venue"]
		if venue_id not in venues:
			raise ValueError(f"{show_id}: unknown venue `{venue_id}`")
		start, end = _schedule_dates(event, show_id)
		if end < start:
			raise ValueError(f"{show_id}: end_date is before start_date")
		visitor_access = event.get("visitor_access", "public")
		if visitor_access not in {"public", "members_only"}:
			raise ValueError(f"{show_id}: visitor_access must be `public` or `members_only`")
		name = event.get("name") or venues[venue_id].get("name", show_id)
		shows.append(
			Show(show_id, name, venue_id, venues[venue_id], start, end, event)
		)
	return sorted(shows, key=lambda show: (show.start, show.id), reverse=True)


def _schedule_dates(event: dict, show_id: str) -> tuple[date, date]:
	"""Use month bounds for listing and expiry when the planned weekend is unknown."""
	if "planned_month" not in event:
		return (
			_date(event.get("start_date"), show_id, "start_date"),
			_date(event.get("end_date"), show_id, "end_date"),
		)
	month = event["planned_month"]
	if not isinstance(month, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}", month):
		raise ValueError(f"{show_id}: planned_month needs a YYYY-MM value")
	if event.get("status") != "tentative" or {"start_date", "end_date"} & event.keys():
		raise ValueError(f"{show_id}: use planned_month for tentative shows without exact dates")
	start = _date(f"{month}-01", show_id, "planned_month")
	return start, start.replace(day=monthrange(start.year, start.month)[1])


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


def _media(show_id: str) -> dict:
	"""Return optional, reviewed public show media without making it required."""
	if not MEDIA_PATH.exists():
		return {}
	with MEDIA_PATH.open() as handle:
		media = yaml.safe_load(handle) or {}
	entry = media.get(show_id, {})
	if not isinstance(entry, dict):
		raise ValueError(f"show media for {show_id} must be a mapping")
	return entry


def _validate_images(shows: list[Show]) -> None:
	"""Keep public image files in their owner-specific, predictable locations."""
	image_root = ROOT / "site_src" / "assets" / "images"
	valid_ids = {show.id for show in shows}
	if image_root.exists():
		for asset in image_root.rglob("*"):
			if not asset.is_file():
				continue
			relative = asset.relative_to(image_root).parts
			valid_brand = len(relative) == 2 and relative[0] in {"brand", "club"}
			valid_layout = (
				len(relative) == 3
				and relative[0] == "shows"
				and relative[1] in valid_ids
				and relative[2] == "layout.svg"
			)
			valid_photo = len(relative) == 4 and relative[0] == "shows" and relative[1] in valid_ids and relative[2] == "photos"
			if not (valid_brand or valid_layout or valid_photo):
				raise ValueError(f"public image has an invalid location: assets/images/{asset.relative_to(image_root)}")
	if not MEDIA_PATH.exists():
		return
	with MEDIA_PATH.open() as handle:
		media = yaml.safe_load(handle) or {}
	if not isinstance(media, dict):
		raise ValueError("data/show_media.yml needs a mapping keyed by show id")
	for show_id, entry in media.items():
		if show_id not in valid_ids:
			raise ValueError(f"show media names unknown show `{show_id}`")
		if not isinstance(entry, dict):
			raise ValueError(f"show media for {show_id} must be a mapping")
		for image in entry.get("images", []):
			path = image.get("path") if isinstance(image, dict) else None
			expected = f"assets/images/shows/{show_id}/photos/"
			if not isinstance(path, str) or not path.startswith(expected):
				raise ValueError(f"{show_id}: show image must be under `{expected}`")
			if not (ROOT / "site_src" / path).is_file():
				raise ValueError(f"{show_id}: missing show image `{path}`")
			if image.get("gallery"):
				for dimension in ("width", "height"):
					value = image.get(dimension)
					if not isinstance(value, int) or value <= 0:
						raise ValueError(f"{show_id}: gallery image needs a positive `{dimension}`")


def _label(show: Show) -> str:
	if "planned_month" in show.data:
		return show.start.strftime("%B %Y")
	if show.start == show.end:
		return show.start.strftime("%B %-d, %Y")
	if show.start.year == show.end.year and show.start.month == show.end.month:
		return f"{show.start.strftime('%B %-d')} - {show.end.strftime('%-d, %Y')}"
	return f"{show.start.strftime('%B %-d, %Y')} - {show.end.strftime('%B %-d, %Y')}"


def _venue_line(show: Show, include_name: bool = True) -> str:
	venue = show.venue
	name = venue.get("name", show.name) if include_name else ""
	return ", ".join(value for value in (name, venue.get("city"), venue.get("state")) if value)


def _link(show: Show, prefix: str = "") -> str:
	return f"<a href=\"{escape(prefix + show.id)}/\">{escape(show.name)}</a>"


def is_confirmed(show: Show) -> bool:
	"""Include legacy catalog entries that predate the status field."""
	return show.data.get("status", "confirmed") == "confirmed"


def is_public(show: Show) -> bool:
	"""Return whether a confirmed listing is open to the general public."""
	return show.data.get("visitor_access", "public") == "public"


def _upcoming(shows: list[Show], today: date) -> list[Show]:
	"""Return confirmed future shows that a general visitor can attend."""
	upcoming = (
		show
		for show in shows
		if show.end >= today and is_confirmed(show) and is_public(show)
	)
	return sorted(upcoming, key=lambda show: show.start)


def _next_show_html(shows: list[Show]) -> str:
	upcoming = _upcoming(shows, _today())
	if not upcoming:
		return (
			"<p class=\"next-show next-show--empty\">Our next public show will be announced here. "
			"<a href=\"shows/archive/\">Explore past shows</a>.</p>"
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
	upcoming = _upcoming(shows, _today())
	if not upcoming:
		return ""
	show = upcoming[0]
	today = _today()
	month_start = (today if show.start <= today <= show.end else show.start).replace(day=1)
	weekday = month_start.weekday()
	first_sunday = (weekday + 1) % 7
	if month_start.month == 12:
		next_month = month_start.replace(year=month_start.year + 1, month=1)
	else:
		next_month = month_start.replace(month=month_start.month + 1)
	days = (next_month - month_start).days
	cells = ["<span class=\"show-calendar__blank\" aria-hidden=\"true\"></span>" for _ in range(first_sunday)]
	for day in range(1, days + 1):
		current = month_start.replace(day=day)
		matching = [entry for entry in upcoming if entry.start <= current <= entry.end]
		highlighted = bool(matching)
		classes = "show-calendar__day show-calendar__day--show" if highlighted else "show-calendar__day"
		label = ", ".join(entry.name for entry in matching)
		details = f'<span class="visually-hidden">: {escape(label)}</span>' if label else ""
		cells.append(f'<time class="{classes}" datetime="{current.isoformat()}">{day}{details}</time>')
	return (
		"<section class=\"show-calendar\" aria-labelledby=\"show-calendar-title\">"
		f"<h2 id=\"show-calendar-title\">{escape(month_start.strftime('%B %Y'))}</h2>"
		"<div class=\"show-calendar__weekdays\" aria-hidden=\"true\">"
		"<span>Sun</span><span>Mon</span><span>Tue</span><span>Wed</span>"
		"<span>Thu</span><span>Fri</span><span>Sat</span></div>"
		f"<div class=\"show-calendar__days\">{''.join(cells)}</div>"
		"<p class=\"show-calendar__key\">Circled dates are show days.</p></section>"
	)


def _show_coordinates(venue_id: str, points: dict) -> str:
	"""Attach the verified venue coordinates when a distance can be calculated."""
	point = points.get(venue_id)
	if point is None:
		return ""
	if not isinstance(point, dict):
		raise ValueError(f"data/locations/show_venues.yml: expected a mapping for {venue_id}")
	latitude = point.get("lat")
	longitude = point.get("lon")
	if not (
		type(latitude) in (int, float) and -90 <= latitude <= 90
		and type(longitude) in (int, float) and -180 <= longitude <= 180
	):
		raise ValueError(f"data/locations/show_venues.yml: invalid coordinates for {venue_id}")
	return f' data-show-lat="{latitude}" data-show-lon="{longitude}"'


def _upcoming_html(shows: list[Show]) -> str:
	today = _today()
	upcoming = _upcoming(shows, today)
	restricted = _restricted_html(shows, today)
	planned = _planned_html(shows, today)
	if not upcoming:
		return "<p>New confirmed public dates will appear here.</p>" + restricted + planned
	with (LOCATIONS / "show_venues.yml").open(encoding="utf-8") as handle:
		points = yaml.safe_load(handle)
	if not isinstance(points, dict):
		raise ValueError("data/locations/show_venues.yml must contain venues keyed by ID")
	items = []
	for show in upcoming:
		hours = f"<p>{escape(str(show.data['hours']))}</p>" if show.data.get("hours") else ""
		items.append(
			f'<article class="show-card"{_show_coordinates(show.venue_id, points)}>'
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
	"""List confirmed host-member displays apart from public visitor listings."""
	restricted = sorted(
		(
			show for show in shows
			if show.end >= today and is_confirmed(show) and not is_public(show)
		),
		key=lambda show: show.start,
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
		'<h2 id="restricted-shows-title">Confirmed member-only displays</h2>'
		"<p>Check the host's admission requirements before planning your visit.</p>"
		f"{''.join(items)}</section>"
	)


def _planned_html(shows: list[Show], today: date) -> str:
	planned = sorted(
		(show for show in shows if show.end >= today and show.data.get("status") == "tentative"),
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
		'<p>Dates and venues may change. Check back for confirmation before making plans.</p>'
		f"<ul>{''.join(items)}</ul>"
	)


def _archive_html(shows: list[Show]) -> str:
	show_headings = (
		("date", "Date"), ("name", "Show"), ("venue", "Venue and location"),
		("region", "Region"), ("type", "Venue type"),
	)
	detail_headings = (
		("date", "Date"), ("name", "Show"), ("members", "Members exhibiting"),
		("track", "Track length (ft)"), ("layout", "Layout style"),
	)
	today = _today()
	past_shows = [show for show in shows if show.end < today and is_confirmed(show)]
	show_rows = []
	detail_rows = []
	for show in past_shows:
		venue = show.venue
		show_cells = (
			_venue_line(show), venue.get("region"), str(venue.get("type") or "").capitalize(),
		)
		show_rows.append(_archive_row(show, show_cells))
		detail_cells = (
			show.data.get("members_exhibiting"), show.data.get("track_feet"), show.data.get("layout_style"),
		)
		if any(value not in (None, "") for value in detail_cells):
			detail_rows.append(_archive_row(show, detail_cells))
	archive = _archive_table(show_headings, show_rows, "Every documented past club show.", "show-archive")
	if not detail_rows:
		return archive
	details = _archive_table(
		detail_headings, detail_rows, "Recorded display details from past club shows.", "show-archive show-archive--details"
	)
	return (
		f"<details class=\"show-archive__details\"><summary>Recorded display details "
		f"({len(detail_rows)} shows)</summary><p>These figures appear only when a club record or "
		"published source documents them. A dash means unrecorded.</p>"
		f"{details}</details>{archive}"
	)


def _archive_table(
	headings: tuple[tuple[str, str], ...], rows: list[str], caption: str, classes: str
) -> str:
	"""Render one keyboard-sortable archive table with its live status message."""
	headers = []
	for key, label in headings:
		order = ' aria-sort="descending"' if key == "date" else ""
		headers.append(f'<th scope="col" data-sort="{key}"{order}>{label}</th>')
	caption_id = "show-archive-details-caption" if "--details" in classes else "show-archive-caption"
	return (
		'<section class="show-archive__table" data-show-table>'
		f'<div class="show-table-wrap" tabindex="0" role="region" aria-labelledby="{caption_id}">'
		f'<table class="{classes}"><caption class="visually-hidden" id="{caption_id}">{caption}</caption>'
		f"<thead><tr>{''.join(headers)}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
		'<p class="visually-hidden" role="status" data-sort-status></p></section>'
	)


def _archive_row(show: Show, cells: tuple[object, ...]) -> str:
	"""Render the date and linked show title shared by archive tables."""
	return (
		f'<tr><td data-sort-value="{show.start.isoformat()}"><time datetime="{show.start.isoformat()}">'
		f"{escape(_label(show))}</time></td>"
		f"<th scope=\"row\"><a href=\"../{escape(show.id)}/\">{escape(show.name)}</a></th>"
		f"{''.join(_archive_cell(value) for value in cells)}</tr>"
	)


def _archive_cell(value: object) -> str:
	if value is None or value == "":
		return '<td data-sort-value="">&#8212;</td>'
	return f"<td>{escape(str(value))}</td>"


def gallery_markdown() -> str:
	"""Render selected show photos and credited albums for the checked-in gallery."""
	shows = catalog()
	_validate_images(shows)
	photos = []
	albums = []
	for show in shows:
		media = _media(show.id)
		show_path = f"{show.id}/index.md"
		title = f"{media.get('title', show.name)}, {show.start.strftime('%B %Y')}"
		for image in media.get("images", []):
			if not image.get("gallery"):
				continue
			loading = ' loading="lazy"' if photos else ""
			attributes = f'width="{image["width"]}" height="{image["height"]}"{loading}'
			photos.extend((
				f"## [{title}]({show_path})",
				f"[![{image['alt']}](../{image['path']}){{ {attributes} }}]({show_path})",
			))
		for album in show.data.get("pictures", []):
			if not isinstance(album, dict) or not album.get("gallery"):
				continue
			url = album["url"]
			if not isinstance(url, str) or urlparse(url).scheme not in {"http", "https"}:
				raise ValueError(f"{show.id}: gallery album needs an HTTP(S) URL")
			description = f' {album["description"]}' if album.get("description") else ""
			albums.append(
				f"- [{show.name}, {show.start.year}]({show_path}) &middot; "
				f"[{album['title']}]({url}) by {album['credit']}.{description}"
			)
	if albums:
		photos.extend(("## Historic public albums", "\n".join(albums)))
	markdown = "\n\n".join(photos) + "\n"
	return markdown


def on_files(files: Files, config: MkDocsConfig) -> Files:
	"""Validate public media and expose the ZIP data used by the browser."""
	shows = catalog()
	_validate_images(shows)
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
				"shows/archive.md" if is_confirmed(show) and show.end < _today() else "shows/index.md"
			)
		return markdown
	if page.file.src_uri not in ("index.md", "shows/index.md", "shows/archive.md"):
		return markdown
	shows = catalog()
	if page.file.src_uri == "index.md":
		return markdown.replace("<!-- next-show -->", _next_show_html(shows))
	if page.file.src_uri == "shows/index.md":
		return markdown.replace("<!-- upcoming-shows -->", _upcoming_html(shows))
	return markdown.replace("<!-- show-archive -->", _archive_html(shows))
