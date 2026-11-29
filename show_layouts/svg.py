"""Render public show-layout data as standalone SVG artwork."""

from __future__ import annotations

import base64
import dataclasses
import functools
import html
import math
import pathlib
import re

import show_layouts.model
import show_layouts.support
import show_layouts.track


@dataclasses.dataclass(frozen=True)
class RenderedLayout:
	"""The standalone SVG and its intrinsic display size."""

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


def _definitions(assets: object) -> str:
	"""Gather compact definitions once for reusable planner symbols."""
	parts = _asset_parts(assets)
	values = parts.values() if isinstance(parts, dict) else parts
	definitions = []
	for part in values:
		fragment = _value(part, "svg", "")
		if fragment:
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


def _table_svg(table: object, index: int, plate_id: str, plate_size: float) -> str:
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
	return (
		f'<g class="display-table" id="table-{index}">'
		f'<clipPath id="{clip_id}"><path d="{path}"/></clipPath>'
		f'<path d="{path}" class="table-base"/>'
		f'<rect x="{_number(left)}" y="{_number(top)}" width="{_number(right - left)}" '
		f'height="{_number(bottom - top)}" fill="url(#{html.escape(plate_id, quote=True)})" '
		f'clip-path="url(#{clip_id})"/>'
		f'<path d="{path}" class="table-tint"/>'
		f'<g clip-path="url(#{clip_id})">{"".join(seams)}</g>'
		f'<path d="{path}" class="table-edge"/>'
		'</g>'
	)


def _label_svg(label: object, index: int) -> str:
	"""Render one editable first-name label with an optional quiet leader."""
	name = html.escape(str(_value(label, "first_name")))
	x, y = _point(_value(label, "at"))
	leader = _value(label, "leader")
	leader_svg = ""
	if leader:
		lx, ly = _point(leader)
		leader_svg = f'<path d="M {_number(x)} {_number(y)} L {_number(lx)} {_number(ly)}" class="label-leader"/>'
	return (
		f'<g class="builder-label" id="builder-{index}">{leader_svg}'
		f'<text x="{_number(x)}" y="{_number(y)}">{name}</text></g>'
	)


def render_svg(
	layout: show_layouts.model.Layout,
	assets: show_layouts.track.PlannerAssets,
) -> RenderedLayout:
	"""Render an accessible, self-contained SVG display plan from public layout data."""
	tables = list(_value(layout, "tables", []))
	if not tables:
		raise ValueError("A show layout needs at least one display table")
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
	for label in _value(layout, "labels", []):
		polygons.append([_point(_value(label, "at"))])
	left, top, right, bottom = _bounds(polygons)
	# Keep editable names clear of the edge at the eventual 720px presentation size.
	margin = max(96.0, plate_size * 2)
	footer_band = max(48.0, plate_size * 1.5)
	left -= margin
	top -= margin
	right += margin
	bottom += margin + footer_band
	content_width = max(right - left, 1)
	content_height = max(bottom - top, 1)
	width = 720
	height = max(300, round(width * content_height / content_width))
	title = html.escape(str(_value(layout, "title")))
	description = html.escape(str(_value(layout, "description")))
	revision = html.escape(str(_value(layout, "revision")))
	table_svg = "".join(
		_table_svg(table, index, plate_id, plate_size) for index, table in enumerate(tables, start=1)
	)
	all_track = "".join(_route_svg(items, assets) for items in route_items.values())
	bridges = "".join(
		_bridge_svg(bridge, route_items, assets, index)
		for index, bridge in enumerate(layout.bridges, start=1)
	)
	labels = "".join(_label_svg(label, index) for index, label in enumerate(_value(layout, "labels", []), start=1))
	definitions = _definitions(assets)
	label_size = 15 * content_width / width
	revision_size = 10 * content_width / width
	legend_size = 13 * content_width / width
	key_size = 12 * content_width / width
	footer_y = bottom - footer_band / 2
	legend_parts = [
		f'<rect class="legend-table-key" x="{_number(right - 355 * content_width / width)}" '
		f'y="{_number(footer_y - key_size)}" width="{_number(key_size)}" height="{_number(key_size)}" rx="2"/>',
		f'<text x="{_number(right - 337 * content_width / width)}" y="{_number(footer_y)}">Tables</text>',
		f'<path class="legend-track-key" '
		f'd="M {_number(right - 255 * content_width / width)} {_number(footer_y - key_size / 2)} '
		f'H {_number(right - 231 * content_width / width)}"/>',
		f'<text x="{_number(right - 223 * content_width / width)}" y="{_number(footer_y)}">Mainline</text>',
	]
	if layout.bridges:
		legend_parts.extend((
			f'<rect class="legend-bridge-key" x="{_number(right - 125 * content_width / width)}" '
			f'y="{_number(footer_y - key_size)}" width="{_number(key_size)}" height="{_number(key_size)}" rx="2"/>',
			f'<text x="{_number(right - 107 * content_width / width)}" y="{_number(footer_y)}">Bridge</text>',
		))
	legend = "".join(legend_parts)
	style = f"""
{_embedded_font_face()}
.canvas {{ fill: #f7f3ea; }}
.table-base {{ fill: #9daf91; }}
.table-tint {{ fill: #b8c7ad; opacity: .44; }}
.table-edge {{ fill: none; stroke: #42543e; stroke-width: 1.6; }}
.plate-seam {{ fill: none; stroke: #dce8cc; stroke-width: .32; opacity: .58; }}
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
	font: 600 {_number(label_size)}px 'Atkinson Hyperlegible Next', system-ui, sans-serif;
	text-anchor: middle; paint-order: stroke; stroke: #f7f3ea;
	stroke-width: {_number(label_size / 4)}; stroke-linejoin: round;
}}
.label-leader {{ fill: none; stroke: #40513b; stroke-width: .65; }}
.revision {{ fill: #44523f;
	font: 600 {_number(revision_size)}px 'Atkinson Hyperlegible Next', system-ui, sans-serif;
	letter-spacing: .08em; text-transform: uppercase;
}}
.legend {{ fill: #344433; font: 600 {_number(legend_size)}px 'Atkinson Hyperlegible Next', system-ui, sans-serif; }}
.legend-table-key {{ fill: #b8c7ad; stroke: #42543e; stroke-width: {_number(key_size / 8)}; }}
.legend-track-key {{ fill: none; stroke: #1d2825; stroke-width: {_number(key_size / 3)}; stroke-linecap: round; }}
.legend-bridge-key {{ fill: #754e2d; stroke: #3c2718; stroke-width: {_number(key_size / 8)}; }}
""".strip()
	svg = (
		'<?xml version="1.0" encoding="UTF-8"?>'
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_number(left)} {_number(top)} '
		f'{_number(content_width)} {_number(content_height)}" width="{width}" height="{height}" '
		'role="img" aria-labelledby="layout-title layout-description">'
		f'<title id="layout-title">{title}</title>'
		f'<desc id="layout-description">{description}</desc>'
		f'<style>{style}</style><defs>{definitions}</defs>'
		f'<rect class="canvas" x="{_number(left)}" y="{_number(top)}" width="{_number(content_width)}" '
		f'height="{_number(content_height)}" rx="8"/>'
		f'<g id="display-tables">{table_svg}</g>'
		f'<g id="under-track" class="planner-track">{all_track}</g>'
		f'<g id="bridges" class="planner-track">{bridges}</g>'
		f'<g id="builder-labels">{labels}</g>'
		f'<text class="revision" x="{_number(left + 10)}" y="{_number(bottom - 10)}">'
		f'Display plan - Roger Snow revision {revision}</text>'
		f'<g id="legend" class="legend" aria-label="Map legend">{legend}</g>'
		'</svg>'
	)
	return RenderedLayout(svg, width, height)
