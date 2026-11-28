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
CONTEXT_PATH = LOCATION_DIRECTORY / "chicagoland_context.json"
MARKER = "<!-- library-show-map -->"

MAP_WIDTH = 680
MAP_HEIGHT = 590
MAP_PADDING = 28
MAP_BOUNDS = (-88.63, -87.18, 41.43, 42.35)

# A few widely spaced labels orient the map without competing with its host towns.
COUNTY_LABELS = {"McHenry", "Lake", "Kane"}
FEATURED_TOWN_LABELS = {
	"Barrington": (10, -10),
	"Elgin": (9, -8),
	"Joliet": (10, 13),
	"Schaumburg": (9, -12),
}
PHONE_TOWN_LABELS = {"Barrington", "Elgin", "Joliet"}
ROAD_LABEL_LOCATIONS = {
	"I-55": (-88.163, 41.600), "I-88": (-88.495, 41.843), "I-90": (-88.546, 42.154),
	"I-94": (-87.724, 41.948), "I-294": (-87.810, 41.730),
}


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
	context = _load_context()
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
	projection = _projection()
	county_svg = _county_svg(counties, projection)
	context_svg = _context_svg(context, projection)
	place_svg = _place_svg(towns, municipalities, context["places"], projection)
	label_svg = _orientation_labels_svg(context, towns, municipalities, projection)
	directory = _directory_html(towns)
	place_count = len(towns)
	show_count = sum(len(show_list) for venues in towns.values() for show_list in venues.values())
	html = (
		'<section class="library-map" aria-labelledby="library-map-heading">'
		'<h2 class="visually-hidden" id="library-map-heading">Past library hosts</h2>'
		f"<p>{place_count} Chicagoland communities have hosted {show_count} recorded library shows.</p>"
		'<p class="library-map__directory-link"><a href="#library-map-directory-heading">Find a town in the list</a></p>'
		'<figure class="library-map__graphic">'
		f'<svg viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}" role="group" '
		'aria-labelledby="library-map-svg-title library-map-svg-description">'
		'<title id="library-map-svg-title">Map of past library shows in Chicagoland</title>'
		'<desc id="library-map-svg-description">Colored municipal shapes and dots link to communities where '
		"the club has shown at libraries. The complete directory follows below. Lake Michigan, "
		"Chicago, and selected interstates provide regional orientation.</desc>"
		f'<rect class="library-map__land" width="{MAP_WIDTH}" height="{MAP_HEIGHT}" />'
		f"{county_svg}{context_svg}{place_svg}{label_svg}"
		"</svg>"
		'<figcaption>Select a colored town to see its libraries and past shows.</figcaption>'
		"</figure>"
		'<section class="library-map__directory" aria-labelledby="library-map-directory-heading">'
		'<h2 id="library-map-directory-heading" tabindex="-1">Library show directory</h2>'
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


def _load_context() -> dict:
	"""Load reviewed local context geometry used to make the regional map legible."""
	with CONTEXT_PATH.open() as handle:
		raw = json.load(handle)
	if not isinstance(raw, dict):
		raise ValueError("chicagoland_context.json needs an object")
	places = raw.get("places", {})
	lake = raw.get("lake", [])
	roads = raw.get("roads", {})
	if not isinstance(places, dict) or not isinstance(roads, dict) or not isinstance(lake, list):
		raise ValueError("map context needs place and road mappings")
	for name, rings in places.items():
		if not isinstance(name, str) or not isinstance(rings, list):
			raise ValueError("map context places need named polygon rings")
		for ring in rings:
			_validate_ring(ring, name)
	for ring in lake:
		_validate_ring(ring, "Lake Michigan")
	for name, lines in roads.items():
		if not isinstance(name, str) or not isinstance(lines, list):
			raise ValueError("map context roads need named line strings")
		for line in lines:
			if not isinstance(line, list) or len(line) < 2:
				raise ValueError(f"{name}: road segments need at least two points")
			for point in line:
				_validate_point(point, name)
	return {"places": places, "lake": lake, "roads": roads}


def _validate_ring(ring: object, county_name: str) -> None:
	"""Fail clearly when a boundary does not contain usable longitude/latitude points."""
	if not isinstance(ring, list) or len(ring) < 3:
		raise ValueError(f"{county_name}: polygon ring needs at least three points")
	for point in ring:
		_validate_point(point, county_name)


def _validate_point(point: object, feature_name: str) -> None:
	"""Check a longitude/latitude pair shared by polygon and line geometry."""
	if not isinstance(point, list) or len(point) != 2:
		raise ValueError(f"{feature_name}: coordinates need longitude and latitude")
	if not all(isinstance(value, int | float) and math.isfinite(value) for value in point):
		raise ValueError(f"{feature_name}: coordinates need finite numbers")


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


def _projection() -> dict[str, float]:
	"""Frame the host cluster and Chicago at a legible regional scale."""
	minimum_longitude, maximum_longitude, minimum_latitude, maximum_latitude = MAP_BOUNDS
	mean_latitude = (minimum_latitude + maximum_latitude) / 2
	longitude_scale = math.cos(math.radians(mean_latitude))
	usable_width = MAP_WIDTH - (2 * MAP_PADDING)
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
		name = escape(county["name"])
		label = ""
		if county["name"] in COUNTY_LABELS:
			label_x, label_y = _county_label_position(county["polygons"], projection)
			label = (
				f'<text class="library-map__county-label" x="{label_x:.1f}" y="{label_y:.1f}" '
				f'text-anchor="middle">{name}</text>'
			)
		parts.append(
			f'<g class="library-map__county-group"><title>{name} County</title>'
			f'<path class="library-map__county" d="{paths}" />{label}</g>'
		)
	return "".join(parts)


def _context_svg(context: dict, projection: dict[str, float]) -> str:
	"""Draw noninteractive water, road, and city context behind library communities."""
	parts = []
	lake_paths = "".join(_ring_path(ring, projection) for ring in context["lake"])
	parts.append(f'<path class="library-map__water" fill-rule="evenodd" d="{lake_paths}" />')
	for name, lines in context["roads"].items():
		paths = "".join(_line_path(line, projection) for line in lines)
		parts.append(f'<path class="library-map__road" d="{paths}"><title>{escape(name)}</title></path>')
		longitude, latitude = ROAD_LABEL_LOCATIONS[name]
		x, y = _point(longitude, latitude, projection)
		parts.append(
			f'<text class="library-map__road-label" text-anchor="middle" x="{x:.1f}" y="{y:.1f}">{escape(name)}</text>'
		)
	return "".join(parts)


def _place_svg(
	towns: dict[str, dict[str, list[Show]]],
	municipalities: dict[str, tuple[float, float]],
	places: dict[str, list],
	projection: dict[str, float],
) -> str:
	"""Draw approximate municipal areas as the map's colorful primary layer."""
	parts = []
	for index, (town, venues) in enumerate(towns.items()):
		rings = places.get(town)
		x, y = _point(municipalities[town][1], municipalities[town][0], projection)
		anchor = _town_anchor(town)
		show_count = sum(len(show_list) for show_list in venues.values())
		venue_count = len(venues)
		label = f"{town}: {venue_count} library venue"
		if venue_count != 1:
			label += "s"
		label += f", {show_count} completed show"
		if show_count != 1:
			label += "s"
		contents = [f'<title>{escape(label)}</title>']
		if rings:
			path = "".join(_ring_path(ring, projection) for ring in rings)
			contents.append(
				f'<path class="library-map__place library-map__place--{index % 6}" fill-rule="evenodd" d="{path}" />'
			)
		contents.append(f'<circle class="library-map__marker-hit" cx="{x:.1f}" cy="{y:.1f}" r="15" />')
		contents.append(f'<circle class="library-map__marker-pin" cx="{x:.1f}" cy="{y:.1f}" r="7" />')
		parts.append(f'<a class="library-map__marker" href="#{anchor}" aria-label="{escape(label)}">{"".join(contents)}</a>')
	return "".join(parts)


def _orientation_labels_svg(
	context: dict,
	towns: dict[str, dict[str, list[Show]]],
	municipalities: dict[str, tuple[float, float]],
	projection: dict[str, float],
) -> str:
	"""Draw orientation labels above towns so shapes and pins never cover them."""
	parts = []
	chicago = context["places"].get("Chicago")
	if chicago:
		x, y = _county_label_position(chicago, projection)
		parts.append(
			f'<text class="library-map__context-label" x="{x:.1f}" y="{y:.1f}" '
			'text-anchor="middle">Chicago</text>'
		)
	lake_label_x, lake_label_y = _point(-87.31, 42.14, projection)
	parts.append(
		f'<text class="library-map__lake-label" x="{lake_label_x:.1f}" y="{lake_label_y:.1f}" '
		'text-anchor="middle">Lake Michigan</text>'
	)
	for town, (offset_x, offset_y) in FEATURED_TOWN_LABELS.items():
		if town not in towns:
			continue
		latitude, longitude = municipalities[town]
		x, y = _point(longitude, latitude, projection)
		phone_class = " library-map__town-label--phone" if town in PHONE_TOWN_LABELS else ""
		parts.append(
			f'<text class="library-map__town-label{phone_class}" x="{x + offset_x:.1f}" '
			f'y="{y + offset_y:.1f}">{escape(town)}</text>'
		)
	return "".join(parts)


def _ring_path(ring: list[list[float]], projection: dict[str, float]) -> str:
	"""Make one closed SVG path from an exterior county ring."""
	return f"{_line_path(ring, projection)} Z"


def _line_path(line: list[list[float]], projection: dict[str, float]) -> str:
	"""Make one SVG path from an open road polyline."""
	coordinates = [_point(float(point[0]), float(point[1]), projection) for point in line]
	start_x, start_y = coordinates[0]
	return " ".join([f"M {start_x:.1f} {start_y:.1f}"] + [f"L {x:.1f} {y:.1f}" for x, y in coordinates[1:]])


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
