"""Resolve show-map routes through Brick Track Planner export data."""

import dataclasses
import json
import math
import pathlib

import show_layouts.model


Point = tuple[float, float]

TRACE_BED_WIDTH = 7.5
TRACE_TIE_WIDTH = 0.95
TRACE_RAIL_WIDTH = 1.25


@dataclasses.dataclass(frozen=True)
class Entry:
	place: tuple[float, float, float]
	exit: tuple[float, float, float]


@dataclasses.dataclass(frozen=True)
class Part:
	symbol_id: str
	svg: str
	entries: dict[str, Entry]
	footprint: tuple[Point, ...]


@dataclasses.dataclass(frozen=True)
class PlannerAssets:
	revision: str
	gauge: float
	sleeper_spacing: float
	sleeper_half_width: float
	plate_size: float
	baseplate_svg: str
	parts: dict[str, Part]


@dataclasses.dataclass(frozen=True)
class Piece:
	symbol_id: str
	x: float
	y: float
	angle: float
	footprint: tuple[Point, ...]


@dataclasses.dataclass(frozen=True)
class Trace:
	points: tuple[Point, ...]


def _number(value: object, name: str) -> float:
	if isinstance(value, bool) or not isinstance(value, (int, float)):
		raise ValueError(f"planner assets {name} must be a number")
	try:
		result = float(value)
	except OverflowError as error:
		raise ValueError(f"planner assets {name} must be finite") from error
	if not math.isfinite(result):
		raise ValueError(f"planner assets {name} must be finite")
	return result


def _positive_number(value: object, name: str) -> float:
	result = _number(value, name)
	if result <= 0:
		raise ValueError(f"planner assets {name} must be positive")
	return result


def _pose(value: object, name: str) -> tuple[float, float, float]:
	if not isinstance(value, list) or len(value) != 3:
		raise ValueError(f"planner assets {name} must be [x, y, angle]")
	return tuple(_number(item, name) for item in value)  # type: ignore[return-value]


def _points(value: object, name: str) -> tuple[Point, ...]:
	if not isinstance(value, list):
		raise ValueError(f"planner assets {name} must be a point list")
	points: list[Point] = []
	for index, point in enumerate(value):
		if not isinstance(point, list) or len(point) != 2:
			raise ValueError(f"planner assets {name}[{index}] must be [x, y]")
		points.append((_number(point[0], name), _number(point[1], name)))
	return tuple(points)


def load_planner_assets(path: pathlib.Path) -> PlannerAssets:
	"""Load the deterministic asset bundle exported from Brick Track Planner."""
	data = json.loads(path.read_text(encoding="utf-8"))
	if not isinstance(data, dict):
		raise ValueError(f"{path}: planner asset bundle must be an object")
	parts_value = data["parts"]
	if not isinstance(parts_value, dict):
		raise ValueError(f"{path}: planner asset bundle parts must be an object")
	parts: dict[str, Part] = {}
	for part_id, value in parts_value.items():
		if not isinstance(value, dict):
			raise ValueError(f"{path}: part {part_id} must be an object")
		entries_value = value["entries"]
		if not isinstance(entries_value, dict):
			raise ValueError(f"{path}: part {part_id} entries must be an object")
		entries: dict[str, Entry] = {}
		for name in ("a", "b"):
			entry = entries_value[name]
			if not isinstance(entry, dict):
				raise ValueError(f"{path}: part {part_id} entry {name} must be an object")
			entries[name] = Entry(_pose(entry["place"], "place"), _pose(entry["exit"], "exit"))
		parts[part_id] = Part(value["symbol_id"], value["svg"], entries, _points(value["footprint"], "footprint"))
	return PlannerAssets(
		data["revision"],
		_positive_number(data["gauge"], "gauge"),
		_positive_number(data["sleeper_spacing"], "sleeper_spacing"),
		_positive_number(data["sleeper_half_width"], "sleeper_half_width"),
		_positive_number(data["plate_size"], "plate_size"),
		data["baseplate_svg"],
		parts,
	)


def _transform(point: Point, pose: tuple[float, float, float]) -> Point:
	x, y, angle = pose
	radians = math.radians(angle)
	cosine = math.cos(radians)
	sine = math.sin(radians)
	return x + cosine * point[0] - sine * point[1], y + sine * point[0] + cosine * point[1]


def piece_footprint(piece: Piece) -> tuple[Point, ...]:
	"""Place the exported piece footprint in layout stud coordinates."""
	pose = (piece.x, piece.y, piece.angle)
	footprint = tuple(_transform(point, pose) for point in piece.footprint)
	return footprint


def _compose(parent: tuple[float, float, float], child: tuple[float, float, float]) -> tuple[float, float, float]:
	x, y = _transform((child[0], child[1]), parent)
	return x, y, parent[2] + child[2]


def _heading(points: tuple[Point, ...], current: tuple[float, float, float]) -> tuple[float, float, float]:
	if len(points) < 2:
		return current
	before, after = points[-2], points[-1]
	if before == after:
		return after[0], after[1], current[2]
	angle = math.degrees(math.atan2(after[1] - before[1], after[0] - before[0]))
	return after[0], after[1], angle


def _point_along(start: Point, tangent: Point, distance: float) -> Point:
	return start[0] + tangent[0] * distance, start[1] + tangent[1] * distance


def _same_direction(first: Point, second: Point) -> bool:
	return abs(first[0] * second[1] - first[1] * second[0]) < 0.000001 and first[0] * second[0] + first[1] * second[1] > 0


def _s16(assets: PlannerAssets) -> Part | None:
	for part_id, part in assets.parts.items():
		if part_id == "lego:rc-s16" or part.symbol_id.lower() == "s16":
			return part
	return None


def _fitted_trace(points: tuple[Point, ...], assets: PlannerAssets) -> tuple[Piece | Trace, ...]:
	"""Use compact S16 symbols for long straight portions of a hand-traced route."""
	if not any(point != points[0] for point in points):
		return ()
	part = _s16(assets)
	if part is None:
		return (Trace(points),)
	span = math.hypot(part.entries["a"].exit[0], part.entries["a"].exit[1])
	if span <= 0:
		return (Trace(points),)
	result: list[Piece | Trace] = []
	index = 0
	while index + 1 < len(points):
		end = index + 1
		tangent = _unit(points[index], points[end])
		if tangent == (0.0, 0.0):
			index += 1
			continue
		while end + 1 < len(points):
			next_tangent = _unit(points[end], points[end + 1])
			if not _same_direction(tangent, next_tangent):
				break
			end += 1
		length = sum(math.dist(points[number], points[number + 1]) for number in range(index, end))
		count = int((length + 0.000001) // span)
		if count == 0:
			result.append(Trace(tuple(points[index:end + 1])))
			index = end
			continue
		margin = (length - count * span) / 2
		cursor = _point_along(points[index], tangent, margin)
		if margin > 0.000001:
			result.append(Trace((points[index], cursor)))
		heading = math.degrees(math.atan2(tangent[1], tangent[0]))
		for _ in range(count):
			placed = _compose((cursor[0], cursor[1], heading), part.entries["a"].place)
			result.append(Piece(part.symbol_id, *placed, part.footprint))
			cursor = _point_along(cursor, tangent, span)
		if margin > 0.000001:
			result.append(Trace((cursor, points[end])))
		index = end
	merged: list[Piece | Trace] = []
	_append_route_items(merged, tuple(result))
	return tuple(merged)


def _append_route_items(result: list[Piece | Trace], items: tuple[Piece | Trace, ...]) -> None:
	"""Join adjacent traced spans so rails and sleepers remain continuous."""
	for item in items:
		if (
			result
			and isinstance(result[-1], Trace)
			and isinstance(item, Trace)
			and math.dist(result[-1].points[-1], item.points[0]) <= 0.000001
		):
			result[-1] = Trace(result[-1].points + item.points[1:])
		else:
			result.append(item)


def _require_closed(route: show_layouts.model.Route, start: Point, end: Point) -> None:
	"""Reject a declared loop whose rendered centerline leaves a gap."""
	if route.closed and math.dist(start, end) > 0.05:
		raise ValueError(f"closed route {route.id} ends {math.dist(start, end):.3f} studs from its start")


def build_route(route: show_layouts.model.Route, assets: PlannerAssets) -> tuple[Piece | Trace, ...]:
	"""Resolve one declarative route into planner pieces and traced spans."""
	result: list[Piece | Trace] = []
	if route.start is None:
		trace = route.segments[0]
		if not isinstance(trace, show_layouts.model.TraceSegment):
			raise ValueError(f"route {route.id} needs a starting trace")
		_require_closed(route, trace.points[0], trace.points[-1])
		result.extend(_fitted_trace(trace.points, assets))
	else:
		current = route.start
		for segment in route.segments:
			if isinstance(segment, show_layouts.model.CatalogSegment):
				part = assets.parts.get(segment.part)
				if part is None:
					raise ValueError(f"route {route.id} uses unknown planner part {segment.part}")
				entry = part.entries[segment.entry]
				for _ in range(segment.count):
					placed = _compose(current, entry.place)
					result.append(Piece(part.symbol_id, *placed, part.footprint))
					current = _compose(current, entry.exit)
			else:
				points = ((current[0], current[1]), *segment.points)
				_append_route_items(result, _fitted_trace(points, assets))
				current = _heading(points, current)
		_require_closed(route, route.start[:2], current[:2])
	if not result:
		raise ValueError(f"route {route.id} has no drawable track; add a distinct point or catalog piece")
	return tuple(result)


def _path(points: tuple[Point, ...]) -> str:
	return "M " + " L ".join(f"{x:.4f} {y:.4f}" for x, y in points)


def _unit(first: Point, second: Point) -> Point:
	length = math.hypot(second[0] - first[0], second[1] - first[1])
	if not length:
		return 0.0, 0.0
	return (second[0] - first[0]) / length, (second[1] - first[1]) / length


def _offset(points: tuple[Point, ...], offset: float) -> tuple[Point, ...]:
	result: list[Point] = []
	for index, point in enumerate(points):
		before = points[index - 1] if index else None
		after = points[index + 1] if index + 1 < len(points) else None
		first = _unit(before, point) if before else _unit(point, after) if after else (1.0, 0.0)
		second = _unit(point, after) if after else first
		scale = offset / max(0.5, 1 + first[0] * second[0] + first[1] * second[1])
		result.append((point[0] - (first[1] + second[1]) * scale, point[1] + (first[0] + second[0]) * scale))
	return tuple(result)


def _ties(points: tuple[Point, ...], assets: PlannerAssets) -> list[tuple[Point, Point]]:
	segments: list[tuple[Point, Point]] = []
	chainage = 0.0
	next_tie = 0.0
	for start, end in zip(points, points[1:]):
		length = math.hypot(end[0] - start[0], end[1] - start[1])
		if not length:
			continue
		tangent = _unit(start, end)
		while next_tie <= chainage + length + 0.000001:
			along = next_tie - chainage
			center = start[0] + tangent[0] * along, start[1] + tangent[1] * along
			left = center[0] - tangent[1] * assets.sleeper_half_width, center[1] + tangent[0] * assets.sleeper_half_width
			right = center[0] + tangent[1] * assets.sleeper_half_width, center[1] - tangent[0] * assets.sleeper_half_width
			segments.append((left, right))
			next_tie += assets.sleeper_spacing
		chainage += length
	return segments


def trace_lines(
	points: tuple[Point, ...],
	assets: PlannerAssets,
) -> tuple[tuple[tuple[Point, ...], tuple[Point, ...]], list[tuple[Point, Point]]]:
	"""Return the rail and sleeper coordinates used by the SVG renderer."""
	if len(points) < 2:
		raise ValueError("a traced route needs at least two points")
	half_gauge = assets.gauge / 2
	rails = _offset(points, -half_gauge), _offset(points, half_gauge)
	return rails, _ties(points, assets)


def trace_geometry(points: tuple[Point, ...], assets: PlannerAssets) -> tuple[str, str, str]:
	"""Return rail, sleeper, and center-line paths matching planner schematic track."""
	rails, ties = trace_lines(points, assets)
	rail_paths = " ".join(_path(rail) for rail in rails)
	tie_paths = " ".join(_path(tie) for tie in ties)
	return rail_paths, tie_paths, _path(points)
