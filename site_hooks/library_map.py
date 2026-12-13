"""Render the static Chicagoland library-show map and its text directory."""

from __future__ import annotations

from datetime import date
from html import escape
import json
import math
from pathlib import Path
import re
from urllib.parse import quote_plus
import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page
from shapely import get_parts, union_all
from shapely.geometry import Polygon

if __package__ == "site_hooks":
	from site_hooks.coverage_regions import coverage_background
	from site_hooks.shows import Show, _ranges_label, _today, catalog, show_calendar_html, venue_locations
else:
	# MkDocs adds the hook directory to the import path while loading it.
	from coverage_regions import coverage_background
	from shows import Show, _ranges_label, _today, catalog, show_calendar_html, venue_locations

from site_hooks.show_record import show_record_markdown


ROOT = Path(__file__).resolve().parent.parent
LOCATION_DIRECTORY = ROOT / "data" / "locations"
COUNTIES_PATH = LOCATION_DIRECTORY / "chicagoland_counties.json"
MUNICIPALITIES_PATH = LOCATION_DIRECTORY / "municipalities.yml"
LIBRARY_DISTRICTS_PATH = LOCATION_DIRECTORY / "library_service_areas.json"
CONTEXT_PATH = LOCATION_DIRECTORY / "chicagoland_context.json"
MIDWEST_STATES_PATH = LOCATION_DIRECTORY / "midwest_states.json"
MARKER = "<!-- library-show-map -->"
DIRECTORY_MARKER = "<!-- library-show-directory -->"
DIRECTORY_RECENT_SHOWS = 4
SHOW_PAGE_PATTERN = re.compile(r"shows/([a-z0-9][a-z0-9_-]*)/index\.md")
VENUE_MAP_ASSET = "assets/maps/chicagoland.svg"
MIDWEST_MAP_ASSET = "assets/maps/midwest.svg"

# MkDocs calls on_files before rendering pages. It creates this complete card mapping once.
SHOW_VENUE_CARDS: dict[str, str] = {}
SHOW_CALENDARS: dict[str, str] = {}

MAP_WIDTH = 680
MAP_HEIGHT = 590
MAP_PADDING = 28
MAP_BOUNDS = (-88.63, -87.18, 41.43, 42.35)
# Leave a narrow margin below Joliet's southern city limit (41.43016).
LIBRARY_MAP_SOUTH_EDGE = 41.42
# These thresholds are in SVG viewBox units and square viewBox units.
DISTRICT_CLOSING_RADIUS = 2.4
DISTRICT_SIMPLIFY_TOLERANCE = .8
DISTRICT_MIN_RING_AREA = 1.5
DISTRICT_MAX_FILLED_HOLE_AREA = 180
MIDWEST_MAP_BOUNDS = (-104.15, -80.45, 35.9, 49.5)
GENEVA_CURRENT_LIBRARY = "geneva_public_library_seventh_street"
GENEVA_FORMER_LIBRARY = "geneva_public_library"
MIDWEST_STATE_COLORS = {
	"IA": "#d9e6ca", "IL": "#c8ded9", "IN": "#f6ddb0", "KS": "#c8ded9",
	"MI": "#d1e4f2", "MN": "#f6ddb0", "MO": "#f2d4c6", "ND": "#d9e6ca",
	"NE": "#f6ddb0", "OH": "#d9e6ca", "SD": "#f2d4c6", "WI": "#d9e6ca",
}

# A few widely spaced labels orient the map without competing with its host towns.
COUNTY_LABELS = {"McHenry", "Lake", "Kane", "Kendall", "Will"}
CITY_LABEL_OFFSETS = {
	"Aurora": (21, 5),
	"Elgin": (-15, 7),
	"Evanston": (13, 3),
	"Joliet": (12, 18),
	"Naperville": (0, 22),
}
ROAD_LABEL_LOCATIONS = {
	"I-55": (-88.163, 41.600), "I-88": (-88.495, 41.843), "I-90": (-88.546, 42.154),
	"I-94": (-87.724, 41.948), "I-294": (-87.83104, 41.74199),
	"I-290": (-87.85985, 41.87047), "I-355": (-88.01398, 41.64781), "IL-53": (-88.02901, 42.1615),
}
# Archive region names determine the fills. Colors are paired for paper and slate.
REGION_COLORS = {
	"McHenry County": ("#d4e1bd", "#3c593e"),
	"North Suburbs": ("#b7ddd8", "#265d5c"),
	"Northwest Suburbs": ("#f1d193", "#72542e"),
	"Kane County": ("#d9cce9", "#594574"),
	"West Suburbs": ("#efbfb1", "#754a49"),
	"Kendall County": ("#e9ed9e", "#596129"),
	"Southwest Suburbs": ("#b9d4eb", "#385975"),
	"South Suburbs": ("#ecd4e4", "#694a63"),
	"Chicago": ("#c1c6cf", "#4b5065"),
}


def on_files(files: Files, config: MkDocsConfig) -> Files:
	"""Generate the shared basemaps and cache the individual show venue cards."""
	global SHOW_VENUE_CARDS, SHOW_CALENDARS
	locations = venue_locations()
	municipalities = _load_municipalities()
	events = catalog(include_unlisted=True)
	SHOW_CALENDARS = {show.id: show_calendar_html(show) for show in events}
	SHOW_VENUE_CARDS = {
		show.id: _show_venue_html(show, locations, municipalities) for show in events
	}
	files.append(File.generated(config, VENUE_MAP_ASSET, content=_venue_map_base_svg()))
	files.append(File.generated(config, MIDWEST_MAP_ASSET, content=_midwest_map_base_svg()))
	return files


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Render the library map, its directory, or the venue box on an individual show page."""
	if page.file.src_uri == "shows/library-map.md":
		if markdown.count(MARKER) != 1:
			raise ValueError(f"shows/library-map.md must contain one {MARKER} marker")
		return markdown.replace(MARKER, render_library_map(catalog(), _today()))
	if page.file.src_uri == "shows/library-directory.md":
		if markdown.count(DIRECTORY_MARKER) != 1:
			raise ValueError(f"shows/library-directory.md must contain one {DIRECTORY_MARKER} marker")
		today = _today()
		towns = _library_towns(catalog(), today, _load_municipalities())
		return markdown.replace(DIRECTORY_MARKER, _directory_html(towns, venue_locations(), today))
	show_match = SHOW_PAGE_PATTERN.fullmatch(page.file.src_uri)
	if show_match is None:
		return markdown
	show_id = show_match.group(1)
	if show_id not in SHOW_VENUE_CARDS:
		raise ValueError(f"{show_id}: generated show page has no venue card")
	return show_record_markdown(markdown, SHOW_VENUE_CARDS[show_id], SHOW_CALENDARS[show_id])


def render_library_map(shows: list[Show], today: date) -> str:
	"""Return the static SVG map and its links to the separate show directory."""
	counties = _load_counties()
	context = _load_context()
	municipalities = _load_municipalities()
	towns = _library_towns(shows, today, municipalities)
	if not towns:
		html = (
			'<section class="library-map library-map__empty" aria-labelledby="library-map-heading">'
			'<h2 class="visually-hidden" id="library-map-heading">Library show hosts</h2>'
			"<p>Library shows will appear here as the catalog is mapped.</p>"
			"</section>"
		)
		return html
	west, east, south, north = _library_map_bounds(counties)
	projection = _projection((west, east, south, north))
	left, top = _point(west, north, projection)
	right, bottom = _point(east, south, projection)
	frame = (left, top, right, bottom)
	locations = venue_locations()
	venue_regions = {
		venue_id: _show_region(shows[0]) for venues in towns.values() for venue_id, shows in venues.items()
	}
	region_svg, background_regions = _regional_background_svg(
		counties, context, shows, municipalities, locations, projection,
	)
	host_regions = set(venue_regions.values())
	district_svg = _district_svg(venue_regions, projection)
	county_svg = _county_svg(counties, projection)
	context_svg = _context_svg(context, projection)
	marker_svg = _markers_svg(towns, municipalities, locations, projection, frame)
	label_svg = _orientation_labels_svg(municipalities, projection)
	place_count = len(towns)
	show_count = sum(len(show_list) for venues in towns.values() for show_list in venues.values())
	html = (
		'<section class="library-map" aria-labelledby="library-map-heading">'
		'<h2 class="visually-hidden" id="library-map-heading">Library show locations</h2>'
		f"<p>{show_count} library show records across {place_count} Chicagoland communities.</p>"
		'<p class="library-map__directory-link"><a href="../library-directory/">'
		"Open the library show directory</a></p>"
		'<figure class="library-map__graphic">'
		f'<svg viewBox="{left:.2f} {top:.2f} {right - left:.2f} {bottom - top:.2f}" role="group" '
		'aria-labelledby="library-map-svg-title" aria-describedby="library-map-svg-description">'
		'<title id="library-map-svg-title">Map of library show records in Chicagoland</title>'
		'<desc id="library-map-svg-description">Stronger colors mark library districts represented by a show record. '
		"Pale colors show the surrounding regions. Interstate and state route signs help orient the map. "
		"Pins open library or town entries in the library show directory.</desc>"
		'<g aria-hidden="true">'
		f'<rect class="library-map__land" width="{MAP_WIDTH}" height="{MAP_HEIGHT}" />'
		f"{region_svg}{district_svg}{county_svg}{context_svg}</g>{marker_svg}"
		f'<g aria-hidden="true">{label_svg}</g>'
		"</svg>"
		'<div class="library-map__tooltip" aria-hidden="true" hidden></div>'
		'<figcaption>'
		f"{_region_legend(host_regions, background_regions)}"
		'<ul class="library-map__legend library-map__symbols" role="list" aria-label="Map key">'
		'<li><span class="library-map__key library-map__key--branch" aria-hidden="true"></span>Library building</li>'
		'<li><span class="library-map__key library-map__key--approximate" aria-hidden="true"></span>Town center</li>'
		'<li><span class="library-map__key library-map__key--road" aria-hidden="true"></span>Interstate</li>'
		'<li><span class="library-map__key library-map__key--state-road" aria-hidden="true"></span>Illinois route</li>'
		"</ul>"
		'<p>Select a pin to see the library show records. The suburban regions are approximate. '
		'Generalized district boundaries from the '
		'<a href="https://www.arcgis.com/home/item.html?id=675906ae06b5460296154760b7fb1367">'
		"Illinois Broadband Office and Connected Nation</a>.</p></figcaption>"
		'</figure><script src="../../assets/library_map_tooltip.js" defer></script></section>'
	)
	return html


def _show_venue_html(
	show: Show,
	locations: dict[str, dict],
	municipalities: dict[str, tuple[float, float]],
) -> str:
	"""Render one self-contained venue card with an exact or town-center map pin."""
	venue = show.venue
	venue_name = _venue_name(show)
	location = locations.get(show.venue_id)
	address = _venue_address(venue, location)
	town = venue.get("city")
	state = venue.get("state")
	coordinate = None
	if location is not None:
		coordinate = location["coordinates"]
	elif state == "IL":
		coordinate = municipalities.get(town)

	local_map = coordinate is not None and _is_in_map(coordinate)
	midwest_map = coordinate is not None and not local_map and _is_in_map(coordinate, MIDWEST_MAP_BOUNDS)
	card_class = "show-venue show-venue--midwest" if midwest_map else "show-venue"
	parts = [
		f'<aside class="{card_class}" aria-label="Show venue">',
		f'<p class="show-venue__name">{escape(venue_name)}</p>',
	]
	if address:
		parts.append(f'<p class="show-venue__address">{escape(address)}</p>')
	if (local_map or midwest_map) and location is None:
		parts.append(f"<p>Approximate pin: {escape(town)} town center.</p>")
	parts.append(_venue_map_link(address, town, state))
	if local_map or midwest_map:
		midwest_town = (town or state or "the Midwest") if midwest_map else None
		parts.append(_venue_pin_svg(coordinate, exact=location is not None, midwest_town=midwest_town))
	parts.append("</aside>")
	html = "".join(parts)
	return html


def _venue_address(venue: dict, location: dict | None) -> str | None:
	"""Use the verified location address or a complete address in the catalog."""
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


def _is_in_map(coordinate: list[float] | tuple[float, float], bounds: tuple[float, ...] = MAP_BOUNDS) -> bool:
	"""Return whether latitude/longitude falls inside the selected map frame."""
	latitude, longitude = coordinate
	minimum_longitude, maximum_longitude, minimum_latitude, maximum_latitude = bounds
	return minimum_latitude <= latitude <= maximum_latitude and minimum_longitude <= longitude <= maximum_longitude


def _venue_map_link(address: str | None, town: str | None, state: str | None) -> str:
	"""Link only to the recorded address or the clearly identified town area."""
	if address:
		url = f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(address)}"
		return f'<p><a href="{escape(url)}">Directions in Google Maps</a></p>'
	if town and state:
		area = f"{town}, {state}"
		url = f"https://www.google.com/maps/search/?api=1&query={quote_plus(area)}"
		return f'<p><a href="{escape(url)}">View {escape(town)} on Google Maps</a></p>'
	return ""


def _venue_pin_svg(
	coordinate: list[float] | tuple[float, float], exact: bool, *, midwest_town: str | None = None,
) -> str:
	"""Place a pin using the same projection as its shared basemap."""
	latitude, longitude = coordinate
	bounds = MIDWEST_MAP_BOUNDS if midwest_town else MAP_BOUNDS
	x, y = _point(longitude, latitude, _projection(bounds))
	pin_class = "show-venue__pin"
	if not exact:
		pin_class += " show-venue__pin--approximate"
	asset_href = "../../" + (MIDWEST_MAP_ASSET if midwest_town else VENUE_MAP_ASSET)
	accessibility = 'aria-hidden="true"'
	label = ""
	if midwest_town:
		accessibility = f'role="img" aria-label="Midwest map with a venue pin in {escape(midwest_town)}"'
		label_margin = 12 + 11 * len(midwest_town)
		label_x = max(label_margin, min(MAP_WIDTH - label_margin, x))
		label_y = y + 54 if y < MAP_HEIGHT - 65 else y - 27
		label = f'<text class="show-venue__map-label" x="{label_x:.1f}" y="{label_y:.1f}">{escape(midwest_town)}</text>'
	radius = 19 if midwest_town else 16
	html = (
		f'<svg class="show-venue__map" viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}" '
		f'{accessibility} focusable="false">'
		f'<image href="{asset_href}" width="{MAP_WIDTH}" height="{MAP_HEIGHT}" />'
		f'<circle class="{pin_class}" cx="{x:.1f}" cy="{y:.1f}" r="{radius}" />'
		f"{label}</svg>"
	)
	return html


#============================================
def _midwest_map_base_svg() -> str:
	"""Draw the 12 Midwest states from the checked-in Census boundary rings."""
	states = json.loads(MIDWEST_STATES_PATH.read_text(encoding="utf-8"))
	projection = _projection(MIDWEST_MAP_BOUNDS)
	paths = []
	labels = []
	for state, fill in MIDWEST_STATE_COLORS.items():
		label = states[state]["label"]
		_validate_point(label, state)
		rings = states[state]["rings"]
		for ring in rings:
			_validate_ring(ring, state)
		path = " ".join(_ring_path(ring, projection) for ring in rings)
		x, y = _point(*label, projection)
		paths.append(f'<path data-state="{state}" fill="{fill}" d="{path}" />')
		labels.append(f'<text x="{x:.1f}" y="{y:.1f}">{state}</text>')
	return (
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}">'
		"<title>Midwest states</title>"
		"<desc>State outlines from the 2025 U.S. Census Bureau Cartographic Boundary Files.</desc>"
		f'<rect width="{MAP_WIDTH}" height="{MAP_HEIGHT}" fill="#f6f4ee" />'
		f'<g fill-rule="evenodd" stroke="#798d91" stroke-width="2.5" stroke-linejoin="round">{"".join(paths)}</g>'
		'<g fill="#354951" font-family="system-ui, sans-serif" font-size="33" font-weight="650" text-anchor="middle">'
		f'{"".join(labels)}</g>'
		'<text x="650" y="72" text-anchor="end" fill="#354951" font-family="system-ui, sans-serif" '
		'font-size="35" font-weight="700">Midwest</text></svg>\n'
	)


def _venue_map_base_svg() -> str:
	"""Build the local map base used behind each show-page venue pin.

	The compact map uses the same water, road hierarchy, and quiet county lines as the
	library-history map.  It deliberately omits district fills and local labels because
	the pin and the venue card provide the page's precise location.
	"""
	projection = _projection()
	counties = _load_counties()
	context = _load_context()
	county_paths = "".join(
		f'<path class="venue-map__county" d="{_ring_path(ring, projection)}" />'
		for county in counties for ring in county["polygons"]
	)
	lake_paths = "".join(_ring_path(ring, projection) for ring in context["lake"])
	interstate_paths = "".join(
		f'<path d="{_line_path(line, projection)}"><title>{escape(name)}</title></path>'
		for name, lines in context["roads"].items() if not name.startswith("IL-")
		for line in lines
	)
	state_road_paths = "".join(
		f'<path d="{_line_path(line, projection)}"><title>{escape(name)}</title></path>'
		for name, lines in context["roads"].items() if name.startswith("IL-")
		for line in lines
	)
	chicago = context["places"].get("Chicago")
	labels = _venue_map_labels(chicago, projection)
	svg = (
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}">'
		"<style>"
		".venue-map__land{fill:#e1e5e8}.venue-map__water{fill:url(#venue-map-lake);stroke:#82aeb6;stroke-width:1}"
		".venue-map__water-texture{fill:url(#venue-map-ripples)}.venue-map__ripple{fill:none;stroke:#fff;"
		"stroke-linecap:round;stroke-width:1.3;opacity:.39}.venue-map__county{fill:none;stroke:#a3adb4;stroke-width:.85}"
		".venue-map__road,.venue-map__road-case,.venue-map__state-road{fill:none;stroke-linecap:round;stroke-linejoin:round}"
		".venue-map__road{stroke:#2559a4;stroke-width:3.6}.venue-map__road-case{stroke:#fff8e7;stroke-width:6.4}"
		".venue-map__state-road{stroke:#a66c2d;stroke-width:2.8}"
		".venue-map__label{fill:#2b4352;font:650 24px 'Atkinson Hyperlegible Next',sans-serif;letter-spacing:.02em}"
		".venue-map__lake-label{fill:#2b4352;font:italic 19px 'Atkinson Hyperlegible Next',sans-serif;letter-spacing:.06em}"
		"</style>"
		'<defs><linearGradient id="venue-map-lake" x1="4%" y1="82%" x2="78%" y2="22%">'
		'<stop stop-color="#d6ece8" offset="0%"/><stop stop-color="#a6d3de" offset="52%"/>'
		'<stop stop-color="#71afcc" offset="100%"/></linearGradient>'
		'<pattern id="venue-map-ripples" width="117" height="76" patternUnits="userSpaceOnUse">'
		'<path class="venue-map__ripple" d="M 9 15 q 4 -2.4 8 0 t 8 0 M 67 29 q 3 -1.6 6 0 t 6 0 '
		'M 34 55 q 4 -2 8 0 t 8 0 M 94 62 q 3 -1.6 6 0 t 6 0"/></pattern></defs>'
		f'<rect class="venue-map__land" width="{MAP_WIDTH}" height="{MAP_HEIGHT}" />'
		f'<path class="venue-map__water" fill-rule="evenodd" d="{lake_paths}" />'
		f'<path class="venue-map__water-texture" fill-rule="evenodd" d="{lake_paths}" />'
		f'<g class="venue-map__state-road">{state_road_paths}</g>'
		f'<g class="venue-map__road-case">{interstate_paths}</g>'
		f'<g class="venue-map__road">{interstate_paths}</g>{county_paths}{labels}</svg>'
	)
	return svg


def _venue_map_labels(chicago: list[list[list[float]]] | None, projection: dict[str, float]) -> str:
	"""Add only the two labels that remain readable on a small show-page map."""
	parts = []
	if chicago:
		x, y = _county_label_position(chicago, projection)
		parts.append(f'<text class="venue-map__label" x="{x:.1f}" y="{y:.1f}" text-anchor="middle">Chicago</text>')
	lake_x, lake_y = _point(-87.35, 42.14, projection)
	parts.append(
		f'<text class="venue-map__lake-label" x="{lake_x:.1f}" y="{lake_y:.1f}" text-anchor="middle">'
		f'Lake<tspan x="{lake_x:.1f}" dy="1.15em">Michigan</tspan></text>'
	)
	return "".join(parts)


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


def _library_towns(
	shows: list[Show],
	today: date,
	municipalities: dict[str, tuple[float, float]],
) -> dict[str, dict[str, list[Show]]]:
	"""Group completed and featured public library shows by municipality."""
	towns: dict[str, dict[str, list[Show]]] = {}
	for show in shows:
		if show.venue.get("type") != "library":
			continue
		featured = (
			show.data.get("include_on_library_map") is True
			and show.data.get("visitor_access", "public") == "public"
		)
		if not (show.is_past(today) or featured):
			continue
		municipality = show.venue.get("city")
		if not isinstance(municipality, str):
			continue
		if municipality not in municipalities:
			continue
		by_venue = towns.setdefault(municipality, {})
		by_venue.setdefault(show.venue_id, []).append(show)
	for by_venue in towns.values():
		for show_list in by_venue.values():
			show_list.sort(key=lambda show: (show.start, show.id), reverse=True)
	return dict(sorted(towns.items(), key=lambda item: item[0].casefold()))


def _library_map_bounds(counties: list[dict]) -> tuple[float, float, float, float]:
	"""Frame the map by western Kane and Kendall, eastern Cook, southern Joliet, and Wisconsin."""
	bounds = {county["name"]: _geographic_bounds(county["polygons"]) for county in counties}
	west = min(bounds["Kane"][0], bounds["Kendall"][0])
	north = max(bounds["McHenry"][3], bounds["Lake"][3])
	return west, bounds["Cook"][1], LIBRARY_MAP_SOUTH_EDGE, north


def _projection(bounds: tuple[float, ...] = MAP_BOUNDS) -> dict[str, float]:
	"""Fit the selected longitude/latitude bounds into the common SVG viewport."""
	minimum_longitude, maximum_longitude, minimum_latitude, maximum_latitude = bounds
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


def _show_region(show: Show) -> str:
	"""Read the archive's classification from the shared venue record."""
	region = show.venue.get("region") or "Unclassified"
	return region


def _region_attributes(region: str) -> str:
	"""Use the same pair of colors for a district and its legend swatch."""
	light, dark = REGION_COLORS.get(region, ("#d6cbb8", "#595449"))
	attributes = f'data-region="{escape(region)}" style="--region-light:{light};--region-dark:{dark}"'
	return attributes


def _region_legend(host_regions: set[str], background_regions: set[str]) -> str:
	"""List the archive labels that appear on this map."""
	regions = host_regions | background_regions
	ordered = [region for region in REGION_COLORS if region in regions]
	ordered.extend(sorted(regions.difference(REGION_COLORS)))
	swatches = []
	for region in ordered:
		tint_only = "" if region in host_regions else " library-map__region-key--tint"
		swatches.append(
			f'<li><span class="library-map__key library-map__region-key{tint_only}" aria-hidden="true" '
			f'{_region_attributes(region)}></span>{escape(region)}</li>'
		)
	legend = (
		'<p class="library-map__legend-title">Library show regions</p>'
		'<p class="library-map__legend-note">Strong color marks a district represented by a library show record. '
		'Pale color marks the surrounding region.</p>'
		f'<ul class="library-map__legend" role="list" aria-label="Library show regions">{"".join(swatches)}</ul>'
	)
	return legend


def _regional_background_svg(
	counties: list[dict], context: dict, shows: list[Show],
	municipalities: dict[str, tuple[float, float]], locations: dict[str, dict], projection: dict[str, float],
) -> tuple[str, set[str]]:
	"""Color the areas surrounding recorded host districts using archive regions."""
	county_shapes = {
		county["name"]: union_all([_projected_polygon(ring, projection) for ring in county["polygons"]])
		for county in counties
	}
	anchors = []
	for show in shows:
		region = _show_region(show)
		if show.venue.get("state") != "IL" or region not in REGION_COLORS:
			continue
		city = show.venue.get("city")
		coordinates = locations.get(show.venue_id, {}).get("coordinates") or municipalities.get(city)
		if coordinates is not None:
			latitude, longitude = coordinates
			anchors.append((region, _point(longitude, latitude, projection)))
	background = coverage_background(county_shapes, anchors)
	if chicago := context["places"].get("Chicago"):
		background["Chicago"] = union_all([_projected_polygon(ring, projection) for ring in chicago])
	paths = []
	for region, geometry in background.items():
		polygons = [polygon for polygon in get_parts(geometry) if isinstance(polygon, Polygon)]
		path = _polygon_paths(polygons)
		paths.append(
			f'<path class="library-map__region-tint" {_region_attributes(region)} fill-rule="evenodd" d="{path}" />'
		)
	return "".join(paths), set(background)


def _district_svg(venue_regions: dict[str, str], projection: dict[str, float]) -> str:
	"""Draw districts with recorded shows over the neutral land tint."""
	with LIBRARY_DISTRICTS_PATH.open() as handle:
		districts = json.load(handle)
	parts = []
	for district in districts:
		regions = {venue_regions[venue] for venue in district.get("venues", []) if venue in venue_regions}
		if not regions:
			continue
		name = district["library"]
		for ring in district["polygons"]:
			_validate_ring(ring, name)
		path = _district_path(district["polygons"], projection)
		if not path:
			continue
		label = escape(f"{name} - {', '.join(sorted(regions))}")
		attributes = f" {_region_attributes(next(iter(regions)))}" if len(regions) == 1 else ""
		parts.append(
			f'<path class="library-map__district--host"{attributes} fill-rule="evenodd" d="{path}">'
			f"<title>{label}</title></path>"
		)
	return "".join(parts)


def _district_path(rings: list[list[list[float]]], projection: dict[str, float]) -> str:
	"""Serialize the smoothed district shells and retained holes as SVG subpaths."""
	return _polygon_paths(_generalized_district(rings, projection))


def _polygon_paths(polygons: list[Polygon]) -> str:
	"""Serialize projected exteriors and interiors for an even-odd SVG fill."""
	return "".join(
		f"{_svg_line(list(ring.coords))} Z"
		for polygon in polygons for ring in (polygon.exterior, *polygon.interiors)
	)


def _projected_polygon(ring: list[list[float]], projection: dict[str, float]) -> Polygon:
	"""Project one ring into display units."""
	return Polygon([_point(longitude, latitude, projection) for longitude, latitude in ring])


def _generalized_district(rings: list[list[list[float]]], projection: dict[str, float]) -> list[Polygon]:
	"""Close narrow gaps at display scale and retain larger uncovered pockets."""
	shells = []
	holes = []
	for ring in rings:
		polygon = _projected_polygon(ring, projection)
		# Projection flips the snapshot's clockwise exteriors and counterclockwise holes.
		parts = shells if polygon.exterior.is_ccw else holes
		parts.append(polygon if polygon.is_valid else polygon.buffer(0))
	district = union_all(shells).difference(union_all(holes))
	grown = district.buffer(DISTRICT_CLOSING_RADIUS, quad_segs=4)
	closed = grown.buffer(-DISTRICT_CLOSING_RADIUS, quad_segs=4)
	components = [polygon for polygon in get_parts(closed) if not polygon.is_empty]
	if not components:
		return []
	visible = [polygon for polygon in components if polygon.area >= DISTRICT_MIN_RING_AREA]
	if not visible:
		visible = [max(components, key=lambda polygon: polygon.area)]
	return [
		Polygon(
			polygon.exterior,
			[ring for ring in polygon.interiors if Polygon(ring).area > DISTRICT_MAX_FILLED_HOLE_AREA],
		).simplify(DISTRICT_SIMPLIFY_TOLERANCE, preserve_topology=True)
		for polygon in visible
	]


def _context_svg(context: dict, projection: dict[str, float]) -> str:
	"""Draw the lake, roads, and route signs behind the community pins."""
	lake_paths = "".join(_ring_path(ring, projection) for ring in context["lake"])
	interstates = []
	state_roads = []
	shields = []
	for name, lines in context["roads"].items():
		is_state_route = name.startswith("IL-")
		roads = state_roads if is_state_route else interstates
		paths = "".join(_line_path(line, projection) for line in lines)
		roads.append(f'<path d="{paths}"><title>{escape(name)}</title></path>')
		label_position = ROAD_LABEL_LOCATIONS.get(name)
		if label_position is None:
			continue
		longitude, latitude = label_position
		x, y = _point(longitude, latitude, projection)
		shield = "state-shield" if is_state_route else "interstate-shield"
		label_class = "library-map__road-label"
		if is_state_route:
			label_class += " library-map__road-label--state"
		_, number = name.split("-", 1)
		shields.append(
			f'<g class="library-map__road-shield" transform="translate({x:.1f} {y:.1f}) scale(.58)">'
			f'<title>{escape(name)}</title><use href="#library-map-{shield}" />'
			f'<text class="{label_class}" y="8" text-anchor="middle">{escape(number)}</text></g>'
		)
	svg = (
		'<defs><linearGradient id="library-map-lake" x1="4%" y1="82%" x2="78%" y2="22%">'
		'<stop class="library-map__water-shore" offset="0%" />'
		'<stop class="library-map__water-middle" offset="52%" />'
		'<stop class="library-map__water-deep" offset="100%" /></linearGradient>'
		'<pattern id="library-map-ripples" width="117" height="76" patternUnits="userSpaceOnUse">'
		'<path class="library-map__ripple" d="M 9 15 q 4 -2.4 8 0 t 8 0 M 67 29 q 3 -1.6 6 0 t 6 0 '
		'M 34 55 q 4 -2 8 0 t 8 0 M 94 62 q 3 -1.6 6 0 t 6 0" />'
		'</pattern>'
		f'<path id="library-map-lake-shape" fill-rule="evenodd" d="{lake_paths}" />'
		f'<g id="library-map-interstates">{"".join(interstates)}</g>'
		f'<g id="library-map-state-roads">{"".join(state_roads)}</g>'
		'<g id="library-map-interstate-shield">'
		'<path class="library-map__shield-body" d="M -21 -14 Q -13 -11 0 -15 Q 13 -11 21 -14 '
		'L 21 0 Q 21 12 0 17 Q -21 12 -21 0 Z" />'
		'<path class="library-map__shield-cap" d="M -19 -12 Q -11 -9 0 -13 Q 11 -9 19 -12 V -6 H -19 Z" />'
		'</g><rect id="library-map-state-shield" class="library-map__state-shield" '
		'x="-16" y="-12" width="32" height="28" rx="6" /></defs>'
		'<use class="library-map__water" href="#library-map-lake-shape" />'
		'<use class="library-map__water-texture" href="#library-map-lake-shape" />'
		'<use class="library-map__state-road" href="#library-map-state-roads" />'
		'<use class="library-map__road-case" href="#library-map-interstates" />'
		'<use class="library-map__road" href="#library-map-interstates" />'
		f'{"".join(shields)}'
	)
	return svg


def _markers_svg(
	towns: dict[str, dict[str, list[Show]]],
	municipalities: dict[str, tuple[float, float]],
	locations: dict[str, dict],
	projection: dict[str, float],
	frame: tuple[float, float, float, float],
) -> str:
	"""Link building points or town centers, sharing a pin for Geneva's two addresses."""
	pins: list[tuple[tuple[float, float], str, str, bool]] = []
	for town, venues in towns.items():
		shared_geneva = {GENEVA_CURRENT_LIBRARY, GENEVA_FORMER_LIBRARY}.issubset(venues.keys() & locations.keys())
		if any(venue_id not in locations for venue_id in venues):
			latitude, longitude = municipalities[town]
			point = _point(longitude, latitude, projection)
			pins.append((point, _town_anchor(town), f"{town}: town center", True))
		for venue_id, show_list in venues.items():
			location = locations.get(venue_id)
			if location is None or (shared_geneva and venue_id == GENEVA_FORMER_LIBRARY):
				continue
			latitude, longitude = location["coordinates"]
			point = _point(longitude, latitude, projection)
			if shared_geneva and venue_id == GENEVA_CURRENT_LIBRARY:
				pins.append((point, _town_anchor(town), "Geneva Public Library", False))
			else:
				pins.append((point, _venue_anchor(venue_id), _venue_name(show_list[0]), False))

	left, top, right, bottom = frame
	pins = [pin for pin in pins if left <= pin[0][0] <= right and top <= pin[0][1] <= bottom]
	parts = []
	for point, anchor, label, approximate in pins:
		distances = [math.dist(point, other) for other, _, _, _ in pins if point != other]
		# Keep the hit circle clear of nearby pin centers, including after SVG rounding.
		radius = min(15, max(1, min(distances, default=16) - 1))
		parts.append(_marker_link(*point, anchor, label, radius=radius, approximate=approximate))
	return "".join(parts)


def _marker_link(x: float, y: float, anchor: str, label: str, *, radius: float, approximate: bool) -> str:
	"""Render a named SVG link with a visible dot and larger pointer target."""
	class_name = "library-map__marker"
	if approximate:
		class_name += " library-map__marker--approximate"
	label_html = escape(label)
	return (
		f'<a class="{class_name}" href="../library-directory/#{anchor}" aria-label="{label_html}">'
		f"<title>{label_html}</title>"
		f'<circle class="library-map__marker-hit" cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" />'
		f'<circle class="library-map__marker-pin" cx="{x:.1f}" cy="{y:.1f}" r="5" />'
		"</a>"
	)


def _orientation_labels_svg(
	municipalities: dict[str, tuple[float, float]],
	projection: dict[str, float],
) -> str:
	"""Place recognizable city names in open space near their Census centers."""
	chicago_x, chicago_y = _point(-87.712, 41.769, projection)
	lake_label_x, lake_label_y = _point(-87.665, 42.405, projection)
	parts = [
		f'<text class="library-map__context-label" x="{chicago_x:.1f}" y="{chicago_y:.1f}" '
		'text-anchor="middle">Chicago</text>',
		f'<text class="library-map__lake-label" x="{lake_label_x:.1f}" y="{lake_label_y:.1f}" '
		f'text-anchor="middle">Lake <tspan x="{lake_label_x:.1f}" dy="1.15em">Michigan</tspan></text>',
	]
	for town, (offset_x, offset_y) in CITY_LABEL_OFFSETS.items():
		if town not in municipalities:
			continue
		latitude, longitude = municipalities[town]
		x, y = _point(longitude, latitude, projection)
		parts.append(
			f'<text class="library-map__town-label" x="{x + offset_x:.1f}" '
			f'y="{y + offset_y:.1f}" text-anchor="middle">{escape(town)}</text>'
		)
	return "".join(parts)


def _ring_path(ring: list[list[float]], projection: dict[str, float]) -> str:
	"""Make one closed SVG path from an exterior county ring."""
	return f"{_line_path(ring, projection)} Z"


def _line_path(line: list[list[float]], projection: dict[str, float]) -> str:
	"""Project geographic coordinates into an SVG path."""
	coordinates = [_point(float(point[0]), float(point[1]), projection) for point in line]
	return _svg_line(coordinates)


def _svg_line(coordinates: list[tuple[float, float]]) -> str:
	"""Format a path from coordinates in the SVG viewport."""
	start_x, start_y = coordinates[0]
	return " ".join([f"M {start_x:.1f} {start_y:.1f}"] + [f"L {x:.1f} {y:.1f}" for x, y in coordinates[1:]])


def _county_label_position(
	polygons: list[list[list[float]]], projection: dict[str, float]
) -> tuple[float, float]:
	"""Place a quiet county label near the center of its boundary's extent."""
	west, east, south, north = _geographic_bounds(polygons)
	return _point((west + east) / 2, (south + north) / 2, projection)


def _geographic_bounds(polygons: list[list[list[float]]]) -> tuple[float, float, float, float]:
	"""Return west, east, south, and north from the recorded rings."""
	points = [point for ring in polygons for point in ring]
	minimum_longitude = min(point[0] for point in points)
	maximum_longitude = max(point[0] for point in points)
	minimum_latitude = min(point[1] for point in points)
	maximum_latitude = max(point[1] for point in points)
	return minimum_longitude, maximum_longitude, minimum_latitude, maximum_latitude


def _directory_html(towns: dict[str, dict[str, list[Show]]], locations: dict[str, dict], today: date) -> str:
	"""Render one card per venue in town and branch order."""
	if not towns:
		return "<p>Library shows will appear here as the catalog is mapped.</p>"
	entries = []
	for town, venues in towns.items():
		town_anchor = _town_anchor(town)
		branches = sorted(venues.values(), key=lambda shows: _venue_name(shows[0]).casefold())
		for show_list in branches:
			entries.append(_library_card(town, show_list, locations.get(show_list[0].venue_id), town_anchor, today))
			# A shared pin starts at that town's first card in reading order.
			town_anchor = ""
	carousel = (
		'<section class="library-carousel" hidden aria-label="Browse library cards" aria-roledescription="carousel">'
		'<div class="library-carousel__scene"><div class="library-carousel__ring" aria-hidden="true"></div>'
		'<a class="library-carousel__open"></a></div>'
		'<div class="library-carousel__controls"><button type="button" data-step="-1">Previous</button>'
		'<output aria-live="polite" aria-atomic="true"></output><button type="button" data-step="1">Next</button>'
		'<a href="#library-cards">All library cards</a></div></section>'
	)
	return (
		f'{carousel}<div class="library-directory" id="library-cards" tabindex="-1">{"".join(entries)}</div>'
		'<script src="../../assets/library_carousel.js" defer></script>'
	)


def _library_card(town: str, shows: list[Show], location: dict | None, town_anchor: str, today: date) -> str:
	"""Keep the town and venue fragment targets with the corresponding card content."""
	show = shows[0]
	venue_anchor = _venue_anchor(show.venue_id)
	heading_id = f"{venue_anchor}-heading"
	town_attributes = f' id="{town_anchor}" tabindex="-1"' if town_anchor else ""
	address = _venue_address(show.venue, location)
	directions = ""
	if address:
		url = f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(address)}"
		address_html = escape(address)
		directions = (
			f'<p class="library-directory__address">{address_html}<br />'
			f'<a href="{escape(url)}" aria-label="Directions to {address_html}">Directions</a></p>'
		)
	recent_links = "".join(_show_link(show) for show in shows[:DIRECTORY_RECENT_SHOWS])
	earlier_shows = shows[DIRECTORY_RECENT_SHOWS:]
	earlier_dates = ""
	if earlier_shows:
		earlier_links = "".join(_show_link(show) for show in earlier_shows)
		earlier_dates = (
			'<details class="library-directory__earlier">'
			f'<summary>Earlier dates ({len(earlier_shows)})</summary>'
			f'<ul class="library-directory__shows" role="list">{earlier_links}</ul></details>'
		)
	list_heading = "Past shows" if show.is_past(today) else "Show dates"
	card = (
		f'<article class="library-directory__card" id="{venue_anchor}" '
		f'tabindex="-1" aria-labelledby="{heading_id}">'
		f'<h2 id="{heading_id}">{escape(_venue_name(show))}</h2>'
		f'<p class="library-directory__location"{town_attributes}>'
		f"{escape(town)} &middot; {escape(_show_region(show))}</p>"
		f'{directions}<div class="library-directory__ledger"><h3>{list_heading}</h3>'
		f'<ul class="library-directory__shows" role="list">{recent_links}</ul>{earlier_dates}</div>'
		"</article>"
	)
	return card


def _show_link(show: Show) -> str:
	"""Link a show by date, omitting a venue-name duplicate in its own listing."""
	date_label = _date_label(show)
	date_html = (
		f'<time datetime="{show.start.isoformat()}">'
		f"{escape(date_label)}</time>"
	)
	venue_name = _venue_name(show)
	if show.name == venue_name:
		link_text = date_html
	else:
		link_text = f'{date_html} <span class="library-directory__show-name">{escape(show.name)}</span>'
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
	if len(show.date_ranges) > 1:
		return _ranges_label(show.date_ranges, "%b %-d")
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


def _venue_anchor(venue_id: str) -> str:
	"""Use the catalog key for a stable library directory destination."""
	return f"library-venue-{escape(venue_id)}"
