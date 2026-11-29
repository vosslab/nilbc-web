"""Validate route footprints against their physical support in stud coordinates."""

import dataclasses
import itertools

import shapely
import shapely.ops

import show_layouts.model
import show_layouts.track


# The overlay and distance operations use double precision.
_DISTANCE_EPSILON = 1e-8
_AREA_EPSILON = 1e-8


@dataclasses.dataclass(frozen=True)
class UnsupportedTrack:
	"""One route's uncovered footprint, with a representative point in studs."""

	route_id: str
	area: float
	bounds: tuple[float, float, float, float]
	at: show_layouts.track.Point
	unanchored_bridge: bool


def _polygon(points: tuple[show_layouts.track.Point, ...], name: str) -> shapely.Polygon:
	"""Reject invalid outlines before applying topology operations."""
	polygon = shapely.Polygon(points)
	if not polygon.is_valid or polygon.area == 0:
		raise ValueError(f"{name} has an invalid outline ({shapely.is_valid_reason(polygon)})")
	return polygon


def _footprint(
	items: tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...],
	assets: show_layouts.track.PlannerAssets,
	name: str,
) -> tuple[shapely.Geometry, list[tuple[shapely.LineString, float]]]:
	"""Return occupied polygons and the lines behind round SVG strokes."""
	polygons = []
	round_strokes = []
	for item in items:
		if isinstance(item, show_layouts.track.Piece):
			points = show_layouts.track.piece_footprint(item)
			polygons.append(_polygon(points, f"{name}, planner piece {item.symbol_id}"))
			continue

		rails, ties = show_layouts.track.trace_lines(item.points, assets)
		round_strokes.append((shapely.LineString(item.points), show_layouts.track.TRACE_BED_WIDTH / 2))
		round_strokes.extend(
			(shapely.LineString(rail), show_layouts.track.TRACE_RAIL_WIDTH / 2) for rail in rails
		)
		polygons.extend(
			shapely.LineString(tie).buffer(show_layouts.track.TRACE_TIE_WIDTH / 2, cap_style="square")
			for tie in ties
		)

	polygons.extend(line.buffer(radius, quad_segs=16) for line, radius in round_strokes)
	footprint = shapely.union_all(polygons)
	return footprint, round_strokes


def route_centerlines(
	items: tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...],
) -> shapely.Geometry:
	"""Return the centerlines of the placed track pieces and traced spans in studs."""
	centerlines = []
	for item in items:
		if isinstance(item, show_layouts.track.Trace):
			centerlines.append(item.points)
			continue
		# The exported straight and curves pair each vertex across the track width.
		footprint = show_layouts.track.piece_footprint(item)
		midpoints = [
			((lx + rx) / 2, (ly + ry) / 2)
			for (lx, ly), (rx, ry) in zip(footprint[:len(footprint) // 2], reversed(footprint))
		]
		centerlines.append(midpoints)
	return shapely.MultiLineString(centerlines)


def _table_centerlines(
	items: tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...],
	tables: shapely.Geometry,
) -> shapely.Geometry:
	"""Find route centerline segments that approach a bridge from a table."""
	on_tables = route_centerlines(items).intersection(tables)
	# A single touching vertex does not provide an approach from the table.
	segments = [part for part in shapely.get_parts(on_tables) if part.length > _DISTANCE_EPSILON]
	supported = shapely.union_all(segments)
	return supported


def _outside_round_stroke(
	strokes: list[tuple[shapely.LineString, float]],
	covered: shapely.Geometry,
) -> shapely.Point | None:
	"""Find a round stroke that extends beyond support between buffer vertices."""
	boundary = covered.boundary
	for line, radius in strokes:
		if not covered.covers(line):
			return line.difference(covered).representative_point()
		# A round stroke occupies every point within its radius of the line.
		if line.distance(boundary) < radius - _DISTANCE_EPSILON:
			_, contact = shapely.ops.nearest_points(line, boundary)
			return contact
	return None


def unsupported_track(
	layout: show_layouts.model.Layout,
	assets: show_layouts.track.PlannerAssets,
	route_items: dict[str, tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...]] | None = None,
) -> list[UnsupportedTrack]:
	"""Find occupied areas outside the union of tables and matching anchored decks."""
	tables = shapely.union_all([
		_polygon(table, f"{layout.title}, table {index}")
		for index, table in enumerate(layout.tables, start=1)
	])
	bank_boundary = tables.boundary.buffer(_DISTANCE_EPSILON)
	bridge_gaps = []
	for index, bridge in enumerate(layout.bridges, start=1):
		deck = _polygon(bridge.deck, f"{layout.title}, bridge {index}")
		for gap in shapely.get_parts(deck.difference(tables)):
			if gap.is_empty:
				continue
			# Overlay vertices can drift from a sloped bank. Match whole edges to exclude point touches.
			edges = (
				shapely.LineString(pair)
				for ring in shapely.get_parts(gap.boundary)
				for pair in itertools.pairwise(ring.coords)
			)
			contacts = shapely.MultiLineString([edge for edge in edges if bank_boundary.covers(edge)])
			bridge_gaps.append((bridge.routes, gap, contacts))

	failures = []
	for route in layout.routes:
		items = show_layouts.track.build_route(route, assets) if route_items is None else route_items[route.id]
		footprint, round_strokes = _footprint(items, assets, f"{layout.title}, route {route.id}")
		usable_gaps = []
		unanchored_bridge = False
		bank_centerlines = None
		for route_ids, gap, contacts in bridge_gaps:
			if route.id not in route_ids or gap.intersection(footprint).area <= _AREA_EPSILON:
				continue
			if bank_centerlines is None:
				bank_centerlines = _table_centerlines(items, tables)
			# Clip before merging so connected banks can still serve separate approaches.
			near_track = shapely.line_merge(contacts.intersection(footprint))
			approaches = [
				contact.interpolate(0.5, normalized=True)
				for contact in shapely.get_parts(near_track)
				if contact.length > _DISTANCE_EPSILON and contact.distance(bank_centerlines) <= _DISTANCE_EPSILON
			]
			# Separate track approaches can still land on the same straight table edge.
			if any(
				not bank_boundary.covers(shapely.LineString((first, second)))
				for first, second in itertools.combinations(approaches, 2)
			):
				usable_gaps.append(gap)
			else:
				unanchored_bridge = True
		covered = shapely.union_all([tables, *usable_gaps])
		outside = footprint.difference(covered)
		if outside.area > _AREA_EPSILON:
			point = outside.representative_point()
			failures.append(UnsupportedTrack(route.id, outside.area, outside.bounds, (point.x, point.y),
				unanchored_bridge))
			continue

		point = _outside_round_stroke(round_strokes, covered)
		if point is not None:
			location = (point.x, point.y)
			failures.append(UnsupportedTrack(
				route.id, outside.area, (point.x, point.y, point.x, point.y), location, unanchored_bridge,
			))
	return failures
