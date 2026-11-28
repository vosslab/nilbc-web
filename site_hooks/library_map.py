"""Render the static Chicagoland library-show map and its text directory."""

from __future__ import annotations

from datetime import date
from html import escape
import json
import math
from pathlib import Path
import re
import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page

if __package__ == "site_hooks":
	from site_hooks.shows import Show, _today, catalog, is_confirmed
else:
	# MkDocs adds the hook directory to the import path while loading it.
	from shows import Show, _today, catalog, is_confirmed


ROOT = Path(__file__).resolve().parent.parent
LOCATION_DIRECTORY = ROOT / "data" / "locations"
COUNTIES_PATH = LOCATION_DIRECTORY / "chicagoland_counties.json"
MUNICIPALITIES_PATH = LOCATION_DIRECTORY / "municipalities.yml"
LIBRARY_TOWNS_PATH = LOCATION_DIRECTORY / "library_towns.yml"
MARKER = "<!-- library-show-map -->"

MAP_WIDTH = 620
MAP_HEIGHT = 650
MAP_PADDING = 42
LAKE_WIDTH = 100

# Keep the two county labels in the densest part of the map clear of town markers.
COUNTY_LABEL_LOCATIONS = {"Cook": (-87.70, 41.84), "DuPage": (-88.16, 41.73)}


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Place the map only on the library history page."""
	if page.file.src_uri != "shows/library-map.md":
		return markdown
	if markdown.count(MARKER) != 1:
		raise ValueError(f"shows/library-map.md must contain one {MARKER} marker")
	return markdown.replace(MARKER, render_library_map(catalog(), _today()))


def render_library_map(shows: list[Show], today: date) -> str:
	"""Return a static SVG map and complete linked directory of past library shows."""
	counties = _load_counties()
	municipalities = _load_municipalities()
	overrides = _load_library_towns()
	towns = _library_towns(shows, today, municipalities, overrides)
	if not towns:
		html = (
			'<section class="library-map library-map__empty" aria-labelledby="library-map-heading">'
		'<h2 class="visually-hidden" id="library-map-heading">Past library hosts</h2>'
			"<p>Completed library shows will appear here as the catalog is mapped.</p>"
			"</section>"
		)
		return html
	projection = _projection(counties)
	county_svg = _county_svg(counties, projection)
	marker_svg, legend = _marker_svg(towns, municipalities, projection)
	directory = _directory_html(towns)
	place_count = len(towns)
	show_count = sum(len(show_list) for venues in towns.values() for show_list in venues.values())
	html = (
		'<section class="library-map" aria-labelledby="library-map-heading">'
		'<h2 id="library-map-heading">Past library hosts</h2>'
		f"<p>{place_count} Chicagoland communities have hosted {show_count} recorded library shows.</p>"
		'<figure class="library-map__graphic">'
		f'<svg viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}" role="group" '
		'aria-labelledby="library-map-svg-title library-map-svg-description">'
		'<title id="library-map-svg-title">Map of past library shows in Chicagoland</title>'
		'<desc id="library-map-svg-description">County outlines and numbered links identify '
		"communities where the club has displayed at a library. Lake Michigan is east of the map.</desc>"
		f'<rect class="library-map__water" width="{MAP_WIDTH}" height="{MAP_HEIGHT}" />'
		f'<text class="library-map__water-label" x="{MAP_WIDTH - LAKE_WIDTH + 10:.1f}" '
		f'y="{MAP_PADDING + 28}" text-anchor="middle">Lake Michigan</text>'
		f"{county_svg}{marker_svg}"
		"</svg>"
		'<figcaption><p class="library-map__legend-title">Map key</p>'
		f'<ol class="library-map__legend">{legend}</ol></figcaption>'
		"</figure>"
		'<section class="library-map__directory" aria-labelledby="library-map-directory-heading">'
		'<h2 id="library-map-directory-heading">Library show directory</h2>'
		f"{directory}</section></section>"
	)
	return html


def _load_counties() -> list[dict]:
	"""Load the checked-in county boundary rings used for the local SVG."""
	with COUNTIES_PATH.open() as handle:
		counties = json.load(handle)
	if not isinstance(counties, list) or not counties:
		raise ValueError("chicagoland counties need a nonempty JSON array")
	for county in counties:
		if not isinstance(county, dict) or not isinstance(county.get("name"), str):
			raise ValueError("each Chicagoland county needs a name")
		polygons = county.get("polygons")
		if not isinstance(polygons, list) or not polygons:
			raise ValueError(f"{county['name']}: county needs exterior polygon rings")
		for ring in polygons:
			_validate_ring(ring, county["name"])
	return counties


def _validate_ring(ring: object, county_name: str) -> None:
	"""Fail clearly when a boundary does not contain usable longitude/latitude points."""
	if not isinstance(ring, list) or len(ring) < 3:
		raise ValueError(f"{county_name}: polygon ring needs at least three points")
	for point in ring:
		if not isinstance(point, list) or len(point) != 2:
			raise ValueError(f"{county_name}: polygon points need longitude and latitude")
		if not all(isinstance(value, int | float) and math.isfinite(value) for value in point):
			raise ValueError(f"{county_name}: polygon coordinates need finite numbers")


def _load_municipalities() -> dict[str, tuple[float, float]]:
	"""Load municipality representative points, expressed as latitude then longitude."""
	with MUNICIPALITIES_PATH.open() as handle:
		raw = yaml.safe_load(handle)
	if not isinstance(raw, dict) or not raw:
		raise ValueError("municipalities.yml needs a nonempty mapping")
	municipalities = {}
	for name, coordinate in raw.items():
		if not isinstance(name, str) or not isinstance(coordinate, list) or len(coordinate) != 2:
			raise ValueError("municipalities.yml needs `Municipality: [latitude, longitude]`")
		latitude, longitude = coordinate
		if not all(isinstance(value, int | float) and math.isfinite(value) for value in coordinate):
			raise ValueError(f"{name}: municipality coordinates need finite numbers")
		municipalities[name] = (float(latitude), float(longitude))
	return municipalities


def _load_library_towns() -> dict[str, str]:
	"""Load the reviewed catalog-venue to municipality assignments."""
	with LIBRARY_TOWNS_PATH.open() as handle:
		raw = yaml.safe_load(handle)
	if not isinstance(raw, dict):
		raise ValueError("library_towns.yml needs a mapping of venue ids to municipalities")
	overrides = {}
	for venue_id, municipality in raw.items():
		if not isinstance(venue_id, str) or not isinstance(municipality, str):
			raise ValueError("library_towns.yml needs string venue ids and municipality names")
		overrides[venue_id] = municipality
	return overrides


def _library_towns(
	shows: list[Show],
	today: date,
	municipalities: dict[str, tuple[float, float]],
	overrides: dict[str, str],
) -> dict[str, dict[str, list[Show]]]:
	"""Group only completed, active library shows by their displayed municipality."""
	towns: dict[str, dict[str, list[Show]]] = {}
	for show in shows:
		if show.end >= today or not is_confirmed(show):
			continue
		municipality = overrides.get(show.venue_id)
		if municipality is None:
			if show.venue.get("type") != "library":
				continue
			city = show.venue.get("city")
			if not isinstance(city, str):
				continue
			municipality = city
		if municipality not in municipalities:
			continue
		by_venue = towns.setdefault(municipality, {})
		by_venue.setdefault(show.venue_id, []).append(show)
	for by_venue in towns.values():
		for show_list in by_venue.values():
			show_list.sort(key=lambda show: (show.start, show.id), reverse=True)
	return dict(sorted(towns.items(), key=lambda item: item[0].casefold()))


def _projection(counties: list[dict]) -> dict[str, float]:
	"""Fit county longitude/latitude data into one uniformly scaled SVG coordinate system."""
	points = [
		point
		for county in counties
		for ring in county["polygons"]
		for point in ring
	]
	minimum_longitude = min(point[0] for point in points)
	maximum_longitude = max(point[0] for point in points)
	minimum_latitude = min(point[1] for point in points)
	maximum_latitude = max(point[1] for point in points)
	mean_latitude = (minimum_latitude + maximum_latitude) / 2
	longitude_scale = math.cos(math.radians(mean_latitude))
	usable_width = MAP_WIDTH - (2 * MAP_PADDING) - LAKE_WIDTH
	usable_height = MAP_HEIGHT - (2 * MAP_PADDING)
	x_span = (maximum_longitude - minimum_longitude) * longitude_scale
	y_span = maximum_latitude - minimum_latitude
	if x_span <= 0 or y_span <= 0:
		raise ValueError("county boundaries need a nonzero width and height")
	scale = min(usable_width / x_span, usable_height / y_span)
	land_width = x_span * scale
	land_height = y_span * scale
	return {
		"minimum_longitude": minimum_longitude,
		"minimum_latitude": minimum_latitude,
		"longitude_scale": longitude_scale,
		"scale": scale,
		"x_offset": MAP_PADDING + (usable_width - land_width) / 2,
		"y_offset": MAP_PADDING + (usable_height - land_height) / 2,
		"land_height": land_height,
	}


def _point(longitude: float, latitude: float, projection: dict[str, float]) -> tuple[float, float]:
	"""Project one longitude/latitude position into SVG coordinates."""
	x = projection["x_offset"] + (
		(longitude - projection["minimum_longitude"]) * projection["longitude_scale"] * projection["scale"]
	)
	y = MAP_HEIGHT - projection["y_offset"] - (
		(latitude - projection["minimum_latitude"]) * projection["scale"]
	)
	return x, y


def _county_svg(counties: list[dict], projection: dict[str, float]) -> str:
	"""Render county outlines and low-contrast labels without map-service dependencies."""
	parts = []
	for county in counties:
		paths = "".join(_ring_path(ring, projection) for ring in county["polygons"])
		label_position = COUNTY_LABEL_LOCATIONS.get(county["name"])
		if label_position is None:
			label_x, label_y = _county_label_position(county["polygons"], projection)
		else:
			label_x, label_y = _point(*label_position, projection)
		name = escape(county["name"])
		parts.append(
			f'<g class="library-map__county-group"><title>{name} County</title>'
			f'<path class="library-map__county" d="{paths}" />'
			f'<text class="library-map__county-label" x="{label_x:.1f}" y="{label_y:.1f}" '
			f'text-anchor="middle">{name}</text></g>'
		)
	return "".join(parts)


def _ring_path(ring: list[list[float]], projection: dict[str, float]) -> str:
	"""Make one closed SVG path from an exterior county ring."""
	coordinates = [_point(float(point[0]), float(point[1]), projection) for point in ring]
	start_x, start_y = coordinates[0]
	segments = [f"M {start_x:.1f} {start_y:.1f}"]
	segments.extend(f"L {x:.1f} {y:.1f}" for x, y in coordinates[1:])
	segments.append("Z")
	path = " ".join(segments)
	return path


def _county_label_position(
	polygons: list[list[list[float]]], projection: dict[str, float]
) -> tuple[float, float]:
	"""Place a quiet county label near the center of its boundary's extent."""
	points = [point for ring in polygons for point in ring]
	minimum_longitude = min(point[0] for point in points)
	maximum_longitude = max(point[0] for point in points)
	minimum_latitude = min(point[1] for point in points)
	maximum_latitude = max(point[1] for point in points)
	longitude = (minimum_longitude + maximum_longitude) / 2
	latitude = (minimum_latitude + maximum_latitude) / 2
	position = _point(longitude, latitude, projection)
	return position


def _marker_svg(
	towns: dict[str, dict[str, list[Show]]],
	municipalities: dict[str, tuple[float, float]],
	projection: dict[str, float],
) -> tuple[str, str]:
	"""Render numbered marker links and their visible town legend."""
	markers = []
	legend_items = []
	points = [
		_point(municipalities[town][1], municipalities[town][0], projection)
		for town in towns
	]
	label_positions = _marker_label_positions(points)
	for number, (town, venues) in enumerate(towns.items(), start=1):
		x, y = points[number - 1]
		label_x, label_y = label_positions[number - 1]
		anchor = _town_anchor(town)
		show_count = sum(len(show_list) for show_list in venues.values())
		venue_count = len(venues)
		label = f"{number}. {town}: {venue_count} library venue"
		if venue_count != 1:
			label += "s"
		label += f", {show_count} completed show"
		if show_count != 1:
			label += "s"
		markers.append(
			f'<a class="library-map__marker" href="#{anchor}" aria-label="{escape(label)}">'
			f"<title>{escape(label)}</title>"
			f'<circle class="library-map__marker-pin" cx="{x:.1f}" cy="{y:.1f}" r="3" />'
			f'<line class="library-map__marker-leader" x1="{x:.1f}" y1="{y:.1f}" '
			f'x2="{label_x:.1f}" y2="{label_y:.1f}" />'
			f'<circle class="library-map__marker-label-background" cx="{label_x:.1f}" '
			f'cy="{label_y:.1f}" r="10" />'
			f'<text class="library-map__marker-label" x="{label_x:.1f}" y="{label_y + 0.5:.1f}" '
			f'text-anchor="middle" dominant-baseline="middle">{number}</text></a>'
		)
		legend_items.append(
			f'<li><a href="#{anchor}">{escape(town)}</a></li>'
		)
	return "".join(markers), "".join(legend_items)


def _marker_label_positions(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
	"""Set apart numbered labels while retaining each small pin at its true town point."""
	label_positions = []
	offsets = [
		(0, -20), (20, 0), (0, 20), (-20, 0),
		(18, -18), (18, 18), (-18, 18), (-18, -18),
		(32, 0), (0, -32), (-32, 0), (0, 32),
	]
	for x, y in points:
		candidates = [(x + offset_x, y + offset_y) for offset_x, offset_y in offsets]
		position = max(
			candidates,
			key=lambda candidate: _nearest_label_distance(candidate, label_positions),
		)
		for candidate in candidates:
			if _nearest_label_distance(candidate, label_positions) >= 27:
				position = candidate
				break
		label_positions.append(position)
	return label_positions


def _nearest_label_distance(
	candidate: tuple[float, float],
	positions: list[tuple[float, float]],
) -> float:
	"""Measure the closest already-placed label, or infinity for the first label."""
	if not positions:
		return math.inf
	distance = min(math.dist(candidate, position) for position in positions)
	return distance


def _directory_html(towns: dict[str, dict[str, list[Show]]]) -> str:
	"""Create the no-JavaScript A-Z directory backing every map marker."""
	entries = []
	for town, venues in towns.items():
		venue_html = []
		for venue_id, show_list in sorted(venues.items(), key=lambda item: _venue_name(item[1][0]).casefold()):
			show_links = []
			for show in show_list:
				show_links.append(_show_link(show))
			venue_name = escape(_venue_name(show_list[0]))
			venue_html.append(
				f'<li><h4>{venue_name}</h4><ul class="library-map__shows">'
				f"{''.join(show_links)}</ul></li>"
			)
		entries.append(
			f'<section class="library-map__town" id="{_town_anchor(town)}">'
			f"<h3>{escape(town)}</h3><ul>{''.join(venue_html)}</ul></section>"
		)
	directory = "".join(entries)
	return directory


def _show_link(show: Show) -> str:
	"""Link a past show by date, omitting a venue-name duplicate in its own listing."""
	date_label = _date_label(show)
	date_html = (
		f'<time class="library-map__show-date" datetime="{show.start.isoformat()}">'
		f"{escape(date_label)}</time>"
	)
	venue_name = _venue_name(show)
	if show.name == venue_name:
		link_text = date_html
	else:
		link_text = f"{date_html} - {escape(show.name)}"
	link = f'<a href="../{escape(show.id)}/">{link_text}</a>'
	item = f"<li>{link}</li>"
	return item


def _venue_name(show: Show) -> str:
	"""Return the catalog venue name, which is required for a linked library listing."""
	name = show.venue["name"]
	if not isinstance(name, str):
		raise ValueError(f"{show.venue_id}: venue name needs text")
	return name


def _date_label(show: Show) -> str:
	"""Format a show date range in a compact, scan-friendly form."""
	if show.start == show.end:
		label = show.start.strftime("%b %-d, %Y")
	elif show.start.year == show.end.year and show.start.month == show.end.month:
		label = f"{show.start.strftime('%b %-d')}-{show.end.strftime('%-d, %Y')}"
	else:
		label = f"{show.start.strftime('%b %-d, %Y')}-{show.end.strftime('%b %-d, %Y')}"
	return label


def _town_anchor(town: str) -> str:
	"""Generate stable unique section identifiers from municipality names."""
	slug = re.sub(r"[^a-z0-9]+", "-", town.casefold()).strip("-")
	anchor = f"library-town-{slug}"
	return anchor
