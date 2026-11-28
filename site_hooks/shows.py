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


def _load_media() -> dict:
	"""Load the reviewed public photographs by show ID."""
	if not MEDIA_PATH.exists():
		return {}
	with MEDIA_PATH.open() as handle:
		media = yaml.safe_load(handle) or {}
	if not isinstance(media, dict):
		raise ValueError("data/show_media.yml needs a mapping keyed by show id")
	return media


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
	for show_id, entry in _load_media().items():
		if show_id not in valid_ids:
			raise ValueError(f"show media names unknown show `{show_id}`")
		if not isinstance(entry, dict):
			raise ValueError(f"show media for {show_id} must be a mapping")
		source_url = entry.get("source_url")
		if source_url and (not isinstance(source_url, str) or urlparse(source_url).scheme not in {"http", "https"}):
			raise ValueError(f"{show_id}: photo source needs an HTTP(S) URL")
		for image in entry.get("images", []):
			path = image.get("path") if isinstance(image, dict) else None
			expected = f"assets/images/shows/{show_id}/photos"
			if not isinstance(path, str) or Path(path).parent.as_posix() != expected:
				raise ValueError(f"{show_id}: show image must be under `{expected}`")
			if not (ROOT / "site_src" / path).is_file():
				raise ValueError(f"{show_id}: missing show image `{path}`")
			if not isinstance(image.get("alt"), str) or not image["alt"].strip():
				raise ValueError(f"{show_id}: describe what {path} shows")
			for dimension in ("width", "height"):
				value = image.get(dimension)
				if not isinstance(value, int) or value <= 0:
					raise ValueError(f"{show_id}: show image needs a positive `{dimension}`")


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
	"""Render the complete past-show table with a keyboard-scrollable container."""
	headings = (
		("date", "Date"), ("name", "Show"), ("village", "Village"),
		("region", "Region"), ("type", "Venue type"),
		("members", "Members exhibiting"), ("track", "Track length (ft)"), ("layout", "Layout style"),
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
	if track is not None and show.data.get("track_feet_approximate"):
		track_value = escape(str(track))
		track_cell = f'<td data-sort-value="{track_value}">About {track_value}</td>'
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


def gallery_markdown() -> str:
	"""Render selected show photos and credited albums for the checked-in gallery."""
	shows = catalog()
	_validate_images(shows)
	show_media = _load_media()
	photos = []
	albums = []
	for show in shows:
		media = show_media.get(show.id, {})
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


def show_photo_regions() -> dict[str, str]:
	"""Generate only the photo region so the rest of each show page stays editable."""
	regions = {}
	for show_id, media in _load_media().items():
		images = media.get("images", [])
		if not images:
			continue
		parts = [_show_photo(images[0], lead=True)]
		if len(images) > 1:
			gallery = "\n".join(_show_photo(image, lead=False) for image in images[1:])
			parts.extend(("## Show photos", f'<div class="show-photo-grid">\n{gallery}\n</div>'))
		if media.get("source_url"):
			parts.append(f"[Original club gallery](<{media['source_url']}>)")
		regions[show_id] = "\n\n".join(parts)
	return regions


def _show_photo(photo: dict, lead: bool) -> str:
	"""A linked photo with its actual dimensions and available attribution."""
	path = escape(f"../../{photo['path']}")
	classes = "show-photo"
	priority = 'loading="lazy"'
	if lead:
		classes += " show-photo--lead"
		if photo["height"] > photo["width"]:
			classes += " show-photo--portrait"
		priority = 'fetchpriority="high"'
	caption = photo.get("caption", "")
	if photo.get("credit"):
		credit = f"Photo by {photo['credit']}."
		caption = f"{caption} {credit}".strip()
	caption_html = f"\n<figcaption>{escape(caption)}</figcaption>" if caption else ""
	figure = (
		f'<figure class="{classes}">\n<a href="{path}">'
		f'<img src="{path}" alt="{escape(photo["alt"])}" width="{photo["width"]}" '
		f'height="{photo["height"]}" {priority}></a>{caption_html}\n</figure>'
	)
	return figure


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
