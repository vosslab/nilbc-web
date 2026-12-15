"""Build the standalone SVG resources used behind compact venue maps."""

from __future__ import annotations

from collections.abc import Callable
from html import escape


def midwest_map_svg(
	states: dict,
	state_colors: dict[str, str],
	*,
	width: int,
	height: int,
	projection: dict[str, float],
	point: Callable[[float, float, dict[str, float]], tuple[float, float]],
	ring_path: Callable[[list[list[float]], dict[str, float]], str],
) -> str:
	"""Draw the checked-in Midwest state boundaries for distant show venues."""
	paths = []
	labels = []
	for state, fill in state_colors.items():
		label = states[state]["label"]
		rings = states[state]["rings"]
		path = " ".join(ring_path(ring, projection) for ring in rings)
		x, y = point(*label, projection)
		paths.append(f'<path data-state="{state}" fill="{fill}" d="{path}" />')
		labels.append(f'<text x="{x:.1f}" y="{y:.1f}">{state}</text>')
	return (
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
		"<title>Midwest states</title>"
		"<desc>State outlines from the 2025 U.S. Census Bureau Cartographic Boundary Files.</desc>"
		f'<rect width="{width}" height="{height}" fill="#f6f4ee" />'
		f'<g fill-rule="evenodd" stroke="#798d91" stroke-width="2.5" stroke-linejoin="round">{"".join(paths)}</g>'
		'<g fill="#354951" font-family="system-ui, sans-serif" font-size="33" font-weight="650" text-anchor="middle">'
		f'{"".join(labels)}</g>'
		'<text x="650" y="72" text-anchor="end" fill="#354951" font-family="system-ui, sans-serif" '
		'font-size="35" font-weight="700">Midwest</text></svg>\n'
	)


def venue_map_svg(
	counties: list[dict],
	context: dict,
	region_paths: str,
	*,
	width: int,
	height: int,
	view_box: str,
	projection: dict[str, float],
	ring_path: Callable[[list[list[float]], dict[str, float]], str],
	line_path: Callable[[list[list[float]], dict[str, float]], str],
	county_positions: dict[str, tuple[float, float]],
	point: Callable[[float, float, dict[str, float]], tuple[float, float]],
) -> str:
	"""Draw a compact Chicagoland venue map with shared regional geography."""
	county_paths = "".join(
		f'<path class="venue-map__county" d="{ring_path(ring, projection)}" />'
		for county in counties for ring in county["polygons"]
	)
	lake_paths = "".join(ring_path(ring, projection) for ring in context["lake"])
	interstates = "".join(
		f'<path d="{line_path(line, projection)}"><title>{escape(name)}</title></path>'
		for name, lines in context["roads"].items() if not name.startswith("IL-")
		for line in lines
	)
	state_roads = "".join(
		f'<path d="{line_path(line, projection)}"><title>{escape(name)}</title></path>'
		for name, lines in context["roads"].items() if name.startswith("IL-")
		for line in lines
	)
	labels = _venue_map_labels(county_positions, projection, point)
	style = (
		":root{--land:#e1e5e8;--region-base:#f8f8f5;--line:#a3adb4;--city-outline:#465263;--label:#2b4352;"
		"--road:#2559a4;--road-case:#fff8e7;--state-road:#a66c2d;--water-shore:#d6ece8;"
		"--water-middle:#a6d3de;--water-deep:#71afcc;--ripple:#fff;--shoreline:#82aeb6}"
		"@media(prefers-color-scheme:dark){:root{--land:#283740;--region-base:#1b242d;--line:#63777e;"
		"--city-outline:#bec8d2;"
		"--label:#e4f0f5;--road:#9ebeff;--road-case:#162c45;--state-road:#d9aa61;--water-shore:#34687a;"
		"--water-middle:#25546b;--water-deep:#173853;--ripple:#b0d9e7;--shoreline:#53828b}}"
		".venue-map__land{fill:var(--land)}"
		".venue-map__region-tint{--region-fill:var(--region-light);"
		"fill:color-mix(in srgb,var(--region-fill) var(--region-tint-strength,58%),var(--region-base))}"
		"@media(prefers-color-scheme:dark){.venue-map__region-tint{--region-fill:var(--region-dark)}}"
		'.venue-map__region-tint[data-region="Chicago"]{--region-tint-strength:78%;'
		"stroke:var(--city-outline);stroke-width:3.2;stroke-linejoin:round}"
		".venue-map__water{fill:url(#venue-map-lake);stroke:var(--shoreline);stroke-width:1}"
		".venue-map__water-texture{fill:url(#venue-map-ripples)}"
		".venue-map__ripple{fill:none;stroke:var(--ripple);stroke-linecap:round;stroke-width:1.3;opacity:.39}"
		".venue-map__county{fill:none;stroke:var(--line);stroke-width:.85}"
		".venue-map__road,.venue-map__road-case,.venue-map__state-road{fill:none;stroke-linecap:round;"
		"stroke-linejoin:round}.venue-map__road{stroke:var(--road);stroke-width:3.6}"
		".venue-map__road-case{stroke:var(--road-case);stroke-width:6.4}"
		".venue-map__state-road{stroke:var(--state-road);stroke-width:2.8}"
		".venue-map__label{fill:var(--label);font:650 24px 'Atkinson Hyperlegible Next',sans-serif;"
		"letter-spacing:.02em;paint-order:stroke;stroke:var(--region-base);stroke-width:2;stroke-linejoin:round}"
		".venue-map__lake-label{fill:var(--label);font:italic 19px "
		"'Atkinson Hyperlegible Next',sans-serif;letter-spacing:.06em}"
		".venue-map__county-label{fill:var(--label);font:600 24px 'Atkinson Hyperlegible Next',sans-serif;"
		"letter-spacing:.03em;paint-order:stroke;stroke:var(--region-base);stroke-width:2;"
		"stroke-linejoin:round;opacity:.84}"
	)
	return (
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}"><style>{style}</style>'
		'<defs><linearGradient id="venue-map-lake" x1="4%" y1="82%" x2="78%" y2="22%">'
		'<stop stop-color="var(--water-shore)" offset="0%"/><stop stop-color="var(--water-middle)" offset="52%"/>'
		'<stop stop-color="var(--water-deep)" offset="100%"/></linearGradient>'
		'<pattern id="venue-map-ripples" width="117" height="76" patternUnits="userSpaceOnUse">'
		'<path class="venue-map__ripple" d="M 9 15 q 4 -2.4 8 0 t 8 0 M 67 29 q 3 -1.6 6 0 t 6 0 '
		'M 34 55 q 4 -2 8 0 t 8 0 M 94 62 q 3 -1.6 6 0 t 6 0"/></pattern></defs>'
		f'<rect class="venue-map__land" width="{width}" height="{height}" />{region_paths}'
		f'<path class="venue-map__water" fill-rule="evenodd" d="{lake_paths}" />'
		f'<path class="venue-map__water-texture" fill-rule="evenodd" d="{lake_paths}" />'
		f'<g class="venue-map__state-road">{state_roads}</g><g class="venue-map__road-case">{interstates}</g>'
		f'<g class="venue-map__road">{interstates}</g>{county_paths}{labels}</svg>'
	)


def _venue_map_labels(
	county_positions: dict[str, tuple[float, float]],
	projection: dict[str, float],
	point: Callable[[float, float, dict[str, float]], tuple[float, float]],
) -> str:
	"""Label the outer counties, Chicago, and Lake Michigan on the cropped map."""
	parts = []
	for name, (x, y) in county_positions.items():
		if name == "McHenry":
			x += 10
		parts.append(
			f'<text class="venue-map__county-label" x="{x:.1f}" y="{y:.1f}" '
			f'text-anchor="middle">{escape(name)}</text>'
		)
	chicago_x, chicago_y = point(-87.55, 41.94, projection)
	parts.append(
		f'<text class="venue-map__label" x="{chicago_x:.1f}" y="{chicago_y:.1f}" '
		'text-anchor="end">Chicago</text>'
	)
	lake_x, lake_y = point(-87.65, 42.23, projection)
	parts.append(
		f'<text class="venue-map__lake-label" x="{lake_x:.1f}" y="{lake_y:.1f}" text-anchor="middle">'
		f'Lake<tspan x="{lake_x:.1f}" dy="1.15em">Michigan</tspan></text>'
	)
	return "".join(parts)
