"""Render public show-layout data as standalone SVG artwork."""

from __future__ import annotations

import base64
import dataclasses
import functools
import html
import math
import pathlib
import re

import show_layouts.labels
import show_layouts.model
import show_layouts.palette
import show_layouts.support
import show_layouts.track


STANDALONE_SCALE = 2


@dataclasses.dataclass(frozen=True)
class RenderedLayout:
	"""The standalone SVG and the dimensions used to embed it on a show page."""

	svg: str
	width: int
	height: int


@functools.cache
def _embedded_font_face() -> str:
	"""Return the bundled display font as a self-contained SVG font face."""
	font_path = (
		pathlib.Path(__file__).resolve().parents[1]
		/ "site_src/assets/fonts/atkinson/atkinson-hyperlegible-next.woff2"
	)
	encoded = base64.b64encode(font_path.read_bytes()).decode("ascii")
	return (
		"@font-face { font-family: 'Atkinson Hyperlegible Next'; "
		"font-style: normal; font-weight: 100 900; "
		f"src: url(data:font/woff2;base64,{encoded}) format('woff2'); }}"
	)


def _value(item: object, name: str, default: object = None) -> object:
	"""Read one contract value from a dataclass or mapping."""
	if isinstance(item, dict):
		return item.get(name, default)
	return getattr(item, name, default)


def _number(value: object) -> str:
	"""Format finite coordinates without presentation noise."""
	number = float(value)
	if not math.isfinite(number):
		raise ValueError("SVG coordinates must be finite")
	result = f"{number:.3f}".rstrip("0").rstrip(".")
	return result or "0"


def _point(value: object) -> tuple[float, float]:
	"""Coerce a public two-coordinate point from the layout contract."""
	if not isinstance(value, (list, tuple)) or len(value) != 2:
		raise ValueError(f"Expected [x, y] point, got {value!r}")
	point = (float(value[0]), float(value[1]))
	if not all(math.isfinite(coordinate) for coordinate in point):
		raise ValueError(f"Expected finite point, got {value!r}")
	return point


def _points(value: object) -> list[tuple[float, float]]:
	"""Return a non-empty polygon or route point sequence."""
	if not isinstance(value, (list, tuple)):
		raise ValueError("Expected a point sequence")
	points = [_point(point) for point in value]
	if not points:
		raise ValueError("Expected at least one point")
	return points


def _polygon(value: object) -> list[tuple[float, float]]:
	"""Normalize a rectangle or point polygon to a closed drawable shape."""
	if isinstance(value, dict):
		if "points" in value:
			points = _points(value["points"])
		elif all(key in value for key in ("x", "y", "width", "height")):
			x, y = float(value["x"]), float(value["y"])
			width, height = float(value["width"]), float(value["height"])
			points = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
		else:
			raise ValueError("A polygon needs points or x, y, width, and height")
	elif isinstance(value, (list, tuple)) and len(value) == 4 and all(
		isinstance(number, (int, float)) for number in value
	):
		x, y, width, height = map(float, value)
		points = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
	else:
		points = _points(value)
	if len(points) < 3:
		raise ValueError("A polygon needs at least three points")
	return points


def _path(points: list[tuple[float, float]], closed: bool = False) -> str:
	"""Make compact SVG path data from a point list."""
	commands = [f"M {_number(points[0][0])} {_number(points[0][1])}"]
	commands.extend(f"L {_number(x)} {_number(y)}" for x, y in points[1:])
	if closed:
		commands.append("Z")
	result = " ".join(commands)
	return result


def _bounds(polygons: list[list[tuple[float, float]]]) -> tuple[float, float, float, float]:
	"""Find the content bounds with a nonzero default canvas."""
	coordinates = [point for polygon in polygons for point in polygon]
	if not coordinates:
		return 0, 0, 160, 120
	x_values = [point[0] for point in coordinates]
	y_values = [point[1] for point in coordinates]
	return min(x_values), min(y_values), max(x_values), max(y_values)


def _asset_parts(assets: object) -> object:
	"""Read exported catalog parts without tying the renderer to storage details."""
	parts = _value(assets, "parts")
	if parts is None:
		raise ValueError("Planner asset bundle has no parts")
	return parts


def _asset_part(assets: object, symbol_id: str) -> object:
	"""Resolve a rendered symbol from a built route item."""
	parts = _asset_parts(assets)
	if isinstance(parts, dict):
		if symbol_id in parts:
			return parts[symbol_id]
		for part in parts.values():
			if _value(part, "symbol_id") == symbol_id:
				return part
	else:
		for part in parts:
			if _value(part, "symbol_id") == symbol_id:
				return part
	raise ValueError(f"Unknown planner symbol: {symbol_id}")


def _definitions(assets: object, used_symbols: set[str]) -> str:
	"""Embed the planner symbols used by this show."""
	parts = _asset_parts(assets)
	values = parts.values() if isinstance(parts, dict) else parts
	definitions = []
	for part in values:
		fragment = _value(part, "svg", "")
		if fragment and _value(part, "symbol_id") in used_symbols:
			# The planner fragment already owns its stable group and route IDs.
			definitions.append(str(fragment))
	baseplate = _value(assets, "baseplate_svg", "")
	if baseplate:
		definitions.append(str(baseplate))
	result = "".join(definitions)
	return result


def _piece_transform(piece: object) -> str:
	"""Place a planner symbol in stud coordinates."""
	x = _value(piece, "x")
	y = _value(piece, "y")
	angle = _value(piece, "angle", 0)
	transform = f"translate({_number(x)} {_number(y)}) rotate({_number(angle)})"
	return transform


def _route_svg(items: tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...], assets: object) -> str:
	"""Render exact planner pieces and traced spans at the same visual weight."""
	result = []
	for item in items:
		if _value(item, "symbol_id") is not None:
			symbol_id = html.escape(str(_value(item, "symbol_id")), quote=True)
			result.append(f'<use href="#{symbol_id}" transform="{_piece_transform(item)}"/>')
			continue
		points = _value(item, "points")
		if points is None:
			raise ValueError(f"Unknown route item: {item!r}")
		rails, ties, centerline = show_layouts.track.trace_geometry(_points(points), assets)
		result.append(
			'<g class="traced-track">'
			f'<path d="{centerline}" class="track-bed"/>'
			f'<path d="{ties}" class="track-ties"/>'
			f'<path d="{rails}" class="track-rails"/>'
			'</g>'
		)
	return "".join(result)


def _bridge_svg(
	bridge: show_layouts.model.Bridge,
	route_items: dict[str, tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...]],
	assets: show_layouts.track.PlannerAssets,
	index: int,
) -> str:
	"""Draw an elevated span after lower routes and before its selected routes."""
	deck = _polygon(_value(bridge, "deck"))
	deck_path = _path(deck, closed=True)
	route_ids = _value(bridge, "routes", [])
	bridge_id = "bridge-" + "-".join(re.sub(r"[^a-z0-9]+", "-", str(route_id).lower()) for route_id in route_ids)
	if index > 1:
		bridge_id = f"{bridge_id}-{index}"
	clip_id = f"{bridge_id}-clip"
	track = []
	for route_id in route_ids:
		track.append(_route_svg(route_items[str(route_id)], assets))
	return (
		f'<g id="{html.escape(bridge_id, quote=True)}" class="bridge">'
		f'<clipPath id="{html.escape(clip_id, quote=True)}"><path d="{deck_path}"/></clipPath>'
		f'<path d="{deck_path}" class="bridge-shadow"/>'
		f'<path d="{deck_path}" class="bridge-deck"/>'
		f'<path d="{deck_path}" class="bridge-edge"/>'
		f'<g clip-path="url(#{html.escape(clip_id, quote=True)})">{"".join(track)}</g>'
		'</g>'
	)


def _table_svg(
	table: object,
	index: int,
	plate_id: str,
	plate_size: float,
	has_displays: bool,
) -> str:
	"""Render one baseplated table with 32-stud seams clipped to its shape."""
	polygon = _polygon(_value(table, "points", table))
	path = _path(polygon, closed=True)
	left, top, right, bottom = _bounds([polygon])
	clip_id = f"table-{index}-clip"
	seams = []
	first_x = math.floor(left / plate_size) * plate_size + plate_size
	first_y = math.floor(top / plate_size) * plate_size + plate_size
	for x in range(math.ceil(first_x), math.ceil(right), math.ceil(plate_size)):
		seams.append(f'<path d="M {_number(x)} {_number(top)} V {_number(bottom)}" class="plate-seam"/>')
	for y in range(math.ceil(first_y), math.ceil(bottom), math.ceil(plate_size)):
		seams.append(f'<path d="M {_number(left)} {_number(y)} H {_number(right)}" class="plate-seam"/>')
	colored_areas = (
		f'<g clip-path="url(#{clip_id})"><use href="#member-display-areas"/></g>' if has_displays else ""
	)
	classes = "display-table colored-layout" if has_displays else "display-table"
	return (
		f'<g class="{classes}" id="table-{index}">'
		f'<clipPath id="{clip_id}"><path d="{path}"/></clipPath>'
		f'<path d="{path}" class="table-base"/>'
		f'<rect x="{_number(left)}" y="{_number(top)}" width="{_number(right - left)}" '
		f'height="{_number(bottom - top)}" fill="url(#{html.escape(plate_id, quote=True)})" '
		f'clip-path="url(#{clip_id})"/>'
		f'<path d="{path}" class="table-tint"/>'
		f'{colored_areas}'
		f'<g clip-path="url(#{clip_id})">{"".join(seams)}</g>'
		f'<path d="{path}" class="table-edge"/>'
		'</g>'
	)


def _display_definitions(display_fills: tuple[tuple[show_layouts.model.Display, str], ...]) -> str:
	"""Define member polygons once for reuse under each table's support clip."""
	paths = []
	for display_index, (display, color) in enumerate(display_fills, start=1):
		for area_index, area in enumerate(display.areas, start=1):
			paths.append(
				f'<path id="display-{display_index}-{area_index}" '
				f'd="{_path(list(area), closed=True)}" class="display-tint" '
				f'fill="{html.escape(color, quote=True)}"/>'
			)
	return f'<g id="member-display-areas">{"".join(paths)}</g>' if paths else ""


def _label_svg(label: show_layouts.labels.PlacedLabel, index: int) -> str:
	"""Render an upright name and connect an aisle label to its own display."""
	name = html.escape(label.name)
	x, y = label.at
	leader_svg = ""
	if label.leader is not None:
		leader_svg = f'<path d="{_path(list(label.leader.coords))}" class="label-leader"/>'
	return (
		f'<g class="builder-label" id="builder-{index}">{leader_svg}'
		f'<text x="{_number(x)}" y="{_number(y)}" font-size="{_number(label.size)}">{name}</text></g>'
	)


def _crop_view(
	bounds: tuple[float, float, float, float],
	width: int,
) -> tuple[float, float, float, float, float]:
	"""Frame the oriented tables and bridges with a single legend row in studs."""
	left, top, right, bottom = bounds
	unit = max(right - left, bottom - top) / width
	# Leave room for table strokes and the two-stud bridge shadow at any scale.
	padding = 8 * unit + 2
	left, top = left - padding, top - padding
	right, bottom = right + padding, bottom + padding + 23 * unit
	# A near-square layout can gain more height from its legend than from its tables.
	extra_width = max(0, (bottom - top) + unit - (right - left))
	return left - extra_width / 2, top, right + extra_width / 2, bottom, unit


def render_svg(
	layout: show_layouts.model.Layout,
	assets: show_layouts.track.PlannerAssets,
	palette: show_layouts.palette.Palette | None = None,
) -> RenderedLayout:
	"""Render an accessible, self-contained SVG display plan from public layout data."""
	tables = list(_value(layout, "tables", []))
	if not tables:
		raise ValueError("A show layout needs at least one display table")
	displays = layout.displays
	if displays and palette is None:
		palette = show_layouts.palette.load_palette()
	colors = palette.fills(layout) if displays else ()
	if len(colors) != len(displays):
		raise ValueError("Display palette must return one color per display")
	display_fills = tuple(zip(displays, colors, strict=True))
	if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", color) for _, color in display_fills):
		raise ValueError("Display palettes must return six-digit hex colors")
	plate_size = float(_value(assets, "plate_size", 32))
	baseplate = str(_value(assets, "baseplate_svg", ""))
	match = re.search(r'id=["\']([^"\']+)["\']', baseplate)
	plate_id = match.group(1) if match else "planner-baseplate"
	route_items = {route.id: show_layouts.track.build_route(route, assets) for route in layout.routes}
	failures = show_layouts.support.unsupported_track(layout, assets, route_items)
	if failures:
		details = []
		for failure in failures:
			x, y = failure.at
			message = f"route {failure.route_id!r} has unsupported track near ({x:.3f}, {y:.3f}) studs"
			if failure.unanchored_bridge:
				message += " (its bridge needs table contact at both track approaches)"
			details.append(message)
		raise ValueError("\n".join([layout.title, *details]))
	polygons = [_polygon(_value(table, "points", table)) for table in tables]
	polygons.extend(list(bridge.deck) for bridge in layout.bridges)
	left, top, right, bottom = _bounds(polygons)
	rotated = bottom - top > right - left
	transform = ""
	if rotated:
		transform = ' transform="rotate(90)"'
		left, top, right, bottom = -bottom, left, -top, right
	frame = (left, top, right, bottom)
	width = 720
	left, top, right, bottom, unit = _crop_view(frame, width)
	map_labels = show_layouts.labels.place_labels(layout, route_items, assets, frame, rotated, unit)
	content_width = right - left
	content_height = bottom - top
	height = max(1, round(width * content_height / content_width))
	title = html.escape(str(_value(layout, "title")))
	description = html.escape(str(_value(layout, "description")))
	revision = html.escape(str(_value(layout, "revision")))
	table_svg = "".join(
		_table_svg(table, index, plate_id, plate_size, bool(display_fills))
		for index, table in enumerate(tables, start=1)
	)
	all_track = "".join(_route_svg(items, assets) for items in route_items.values())
	bridges = "".join(
		_bridge_svg(bridge, route_items, assets, index)
		for index, bridge in enumerate(layout.bridges, start=1)
	)
	labels = "".join(_label_svg(label, index) for index, label in enumerate(map_labels, start=1))
	used_symbols = {
		item.symbol_id for items in route_items.values() for item in items if isinstance(item, show_layouts.track.Piece)
	}
	definitions = _definitions(assets, used_symbols) + _display_definitions(display_fills)
	if display_fills:
		legend_width = 270 if layout.bridges else 195
	else:
		legend_width = 222 if layout.bridges else 150
	legend_x = (left + right - legend_width * unit) / 2
	legend_y = bottom - 9 * unit
	table_label = "Displays" if display_fills else "Tables"
	track_x = 108 if display_fills else 75
	area_colors = tuple(dict.fromkeys(color for _, color in display_fills))[:3]
	legend_key = '<rect class="legend-table-key" y="-10" width="12" height="12" rx="2"/>'
	if area_colors:
		stripe_width = 12 / len(area_colors)
		stripes = "".join(
			f'<rect x="{_number(index * stripe_width)}" y="-10" width="{_number(stripe_width)}" height="12" '
			f'fill="{html.escape(color, quote=True)}"/>'
			for index, color in enumerate(area_colors)
		)
		legend_key = (
			f'<g clip-path="url(#legend-builder-areas-clip)">{stripes}</g>'
			'<rect class="legend-table-key" y="-10" width="12" height="12" rx="2"/>'
		)
		definitions += '<clipPath id="legend-builder-areas-clip"><rect y="-10" width="12" height="12" rx="2"/></clipPath>'
	legend_parts = [
		legend_key,
		f'<text x="18">{table_label}</text>',
		f'<path class="legend-track-key" d="M {track_x} -4 h 20"/>',
		f'<text x="{track_x + 26}">Main track</text>',
	]
	if layout.bridges:
		bridge_x = 207 if display_fills else 167
		legend_parts.extend((
			f'<rect class="legend-bridge-key" x="{bridge_x}" y="-10" width="12" height="12" rx="2"/>',
			f'<text x="{bridge_x + 18}">Bridge</text>',
		))
	legend = "".join(legend_parts)
	style = f"""
{_embedded_font_face()}
.canvas {{ fill: #f7f3ea; }}
.table-base {{ fill: #9daf91; }}
.table-tint {{ fill: #b8c7ad; opacity: .44; }}
.colored-layout .table-tint {{ fill: {show_layouts.palette.UNCOLORED}; opacity: 1; }}
.table-edge {{ fill: none; stroke: #42543e; stroke-width: 1.6; }}
.plate-seam {{ fill: none; stroke: #dedede; stroke-width: .5px; stroke-opacity: .65;
	vector-effect: non-scaling-stroke; }}
.display-table, .planner-track, .traced-track, .bridge {{ vector-effect: non-scaling-stroke; }}
.planner-track, .traced-track {{
	--track-bed: #889088; --track-rail: #1d2825; --track-tie: #e7e4cf;
	--track-compact: inline; --track-sleepers: inline;
}}
.track-bed {{ fill: none; stroke: var(--track-bed); stroke-width: {show_layouts.track.TRACE_BED_WIDTH};
	stroke-linecap: round; stroke-linejoin: round; }}
.track-ties {{ fill: none; stroke: var(--track-tie); stroke-width: {show_layouts.track.TRACE_TIE_WIDTH};
	stroke-linecap: square; }}
.track-rails {{ fill: none; stroke: var(--track-rail); stroke-width: {show_layouts.track.TRACE_RAIL_WIDTH};
	stroke-linecap: round; stroke-linejoin: round; }}
.bridge-shadow {{ fill: #263126; opacity: .32; transform: translate(0 2px); }}
.bridge-deck {{ fill: #754e2d; stroke: #3c2718; stroke-width: 1.1; }}
.bridge-edge {{ fill: none; stroke: #d7b17a; stroke-width: .62; stroke-dasharray: 2 2; }}
.builder-label text {{ fill: #172118;
	font-family: 'Atkinson Hyperlegible Next', system-ui, sans-serif; font-weight: 600;
	text-anchor: middle; paint-order: stroke; stroke: #f7f3ea;
	stroke-width: .21em; stroke-linejoin: round;
}}
.label-leader {{ fill: none; stroke: #40513b; stroke-width: {_number(1.1 * unit)}; }}
.legend {{ fill: #344433; font: 600 13px 'Atkinson Hyperlegible Next', system-ui, sans-serif; }}
.legend-table-key {{ fill: {"none" if display_fills else "#b8c7ad"}; stroke: #42543e; stroke-width: 1.5; }}
.legend-track-key {{ fill: none; stroke: #1d2825; stroke-width: 4; stroke-linecap: round; }}
.legend-bridge-key {{ fill: #754e2d; stroke: #3c2718; stroke-width: 1.5; }}
""".strip()
	svg = (
		'<?xml version="1.0" encoding="UTF-8"?>'
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_number(left)} {_number(top)} '
		f'{_number(content_width)} {_number(content_height)}" '
		f'width="{width * STANDALONE_SCALE}" height="{height * STANDALONE_SCALE}" '
		'role="img" aria-labelledby="layout-title layout-description">'
		f'<title id="layout-title">{title}</title>'
		f'<desc id="layout-description">{description}</desc>'
		f"<metadata>Based on Roger Snow's final drawing (revision {revision}).</metadata>"
		f'<style>{style}</style><defs>{definitions}</defs>'
		f'<rect class="canvas" x="{_number(left)}" y="{_number(top)}" width="{_number(content_width)}" '
		f'height="{_number(content_height)}" rx="8"/>'
		f'<g{transform}><g id="display-tables">{table_svg}</g>'
		f'<g id="under-track" class="planner-track">{all_track}</g>'
		f'<g id="bridges" class="planner-track">{bridges}</g></g>'
		f'<g id="builder-labels">{labels}</g>'
		f'<g id="legend" class="legend" aria-label="Map legend" '
		f'transform="translate({_number(legend_x)} {_number(legend_y)}) scale({_number(unit)})">{legend}</g>'
		'</svg>'
	)
	return RenderedLayout(svg, width, height)
