"""Load the public, hand-transcribed show layout format."""

import dataclasses
import pathlib
import re

import yaml


Point = tuple[float, float]


@dataclasses.dataclass(frozen=True)
class CatalogSegment:
	part: str
	count: int
	entry: str


@dataclasses.dataclass(frozen=True)
class TraceSegment:
	points: tuple[Point, ...]


@dataclasses.dataclass(frozen=True)
class Route:
	id: str
	start: tuple[float, float, float] | None
	segments: tuple[CatalogSegment | TraceSegment, ...]
	closed: bool


@dataclasses.dataclass(frozen=True)
class Label:
	first_name: str
	areas: tuple[tuple[Point, ...], ...]
	exhibit: str | None = None


@dataclasses.dataclass(frozen=True)
class Exhibitor:
	"""A public exhibit credit that intentionally has no location on the plan."""
	first_name: str
	exhibit: str


def member_roster(credits: tuple[Label | Exhibitor, ...]) -> str:
	"""Format alphabetized public member credits with source-order exhibits."""
	exhibits_by_member: dict[str, list[str]] = {}
	for credit in credits:
		exhibits_by_member.setdefault(credit.first_name, [])
		exhibit = getattr(credit, "exhibit", None)
		if exhibit and exhibit not in exhibits_by_member[credit.first_name]:
			exhibits_by_member[credit.first_name].append(exhibit)
	return ", ".join(
		f"{name} ({', '.join(exhibits_by_member[name])})" if exhibits_by_member[name] else name
		for name in sorted(exhibits_by_member, key=str.casefold)
	)


@dataclasses.dataclass(frozen=True)
class Bridge:
	routes: tuple[str, ...]
	deck: tuple[Point, ...]


@dataclasses.dataclass(frozen=True)
class Display:
	"""One public builder area used to tint a reviewed display plan."""
	member: str
	areas: tuple[tuple[Point, ...], ...]
	variant: int = 1
	roger_color: str | None = None


@dataclasses.dataclass(frozen=True)
class Layout:
	title: str
	description: str
	revision: str
	schematic: bool
	tables: tuple[tuple[Point, ...], ...]
	routes: tuple[Route, ...]
	labels: tuple[Label, ...]
	bridges: tuple[Bridge, ...]
	exhibitors: tuple[Exhibitor, ...] = ()
	displays: tuple[Display, ...] = ()


ROOT_FIELDS = {
	"title", "description", "revision", "schematic", "tables", "routes", "labels", "bridges", "exhibitors", "displays",
}
ROUTE_FIELDS = {"id", "points", "start", "segments", "closed"}
SEGMENT_FIELDS = {"part", "count", "entry", "trace"}
LABEL_FIELDS = {"first_name", "display", "areas", "exhibit"}
EXHIBITOR_FIELDS = {"first_name", "exhibit"}
BRIDGE_FIELDS = {"routes", "deck"}
DISPLAY_FIELDS = {"member", "areas", "variant", "roger_color"}
FIRST_NAME = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*\Z")
EXHIBIT = re.compile(r"[A-Za-z0-9][A-Za-z0-9 &'()-]*\Z")
ROUTE_ID = re.compile(r"[a-z][a-z0-9_-]*\Z")
MEMBER_KEY = re.compile(r"[a-z][a-z0-9-]*\Z")
COLOR = re.compile(r"#[0-9a-fA-F]{6}\Z")


def _error(path: pathlib.Path, detail: str) -> ValueError:
	return ValueError(f"{path}: {detail}")


def _mapping(path: pathlib.Path, value: object, name: str) -> dict[str, object]:
	if not isinstance(value, dict):
		raise _error(path, f"{name} must be a mapping")
	return value


def _fields(path: pathlib.Path, value: dict[str, object], allowed: set[str], name: str) -> None:
	unknown = set(value) - allowed
	if unknown:
		listed = ", ".join(sorted(unknown))
		raise _error(path, f"{name} has unknown or private field(s): {listed}")


def _text(path: pathlib.Path, value: object, name: str) -> str:
	if not isinstance(value, str) or not value.strip():
		raise _error(path, f"{name} must be non-empty text")
	if any(ord(character) < 32 or ord(character) > 126 for character in value):
		raise _error(path, f"{name} must use printable ASCII")
	return value


def _first_name(path: pathlib.Path, value: object, name: str) -> str:
	"""Return one public-facing first name."""
	result = _text(path, value, name)
	if not FIRST_NAME.fullmatch(result):
		raise _error(path, f"{name} must be one public first name")
	return result


def _exhibit(path: pathlib.Path, value: object, name: str) -> str:
	"""Return a safe public exhibit title."""
	result = _text(path, value, name)
	if not EXHIBIT.fullmatch(result):
		raise _error(path, f"{name} must be a public display name")
	return result


def _number(path: pathlib.Path, value: object, name: str) -> float:
	if isinstance(value, bool) or not isinstance(value, (int, float)):
		raise _error(path, f"{name} must be a number")
	result = float(value)
	if result != result or result in (float("inf"), float("-inf")):
		raise _error(path, f"{name} must be finite")
	return result


def _point(path: pathlib.Path, value: object, name: str) -> Point:
	if not isinstance(value, list) or len(value) != 2:
		raise _error(path, f"{name} must be [x, y]")
	return _number(path, value[0], f"{name}[0]"), _number(path, value[1], f"{name}[1]")


def _polygon(path: pathlib.Path, value: object, name: str) -> tuple[Point, ...]:
	if not isinstance(value, list):
		raise _error(path, f"{name} must be a rectangle or polygon")
	if len(value) == 4 and all(isinstance(item, (int, float)) and not isinstance(item, bool) for item in value):
		x, y, width, height = (_number(path, item, name) for item in value)
		if width <= 0 or height <= 0:
			raise _error(path, f"{name} rectangle width and height must be positive")
		return ((x, y), (x + width, y), (x + width, y + height), (x, y + height))
	if len(value) < 3:
		raise _error(path, f"{name} polygon needs at least three points")
	polygon = tuple(_point(path, point, f"{name}[{index}]") for index, point in enumerate(value))
	area = sum(
		first[0] * second[1] - second[0] * first[1]
		for first, second in zip(polygon, polygon[1:] + polygon[:1])
	)
	if abs(area) < 0.000001:
		raise _error(path, f"{name} polygon must enclose an area")
	return polygon


def _route(path: pathlib.Path, value: object, index: int) -> Route:
	data = _mapping(path, value, f"routes[{index}]")
	_fields(path, data, ROUTE_FIELDS, f"routes[{index}]")
	if "id" not in data:
		raise _error(path, f"routes[{index}] needs id")
	route_id = _text(path, data["id"], f"routes[{index}].id")
	if not ROUTE_ID.fullmatch(route_id):
		raise _error(path, f"routes[{index}].id must be lowercase ASCII")
	closed = data.get("closed", False)
	if not isinstance(closed, bool):
		raise _error(path, f"routes[{index}].closed must be true or false")
	if "points" in data:
		if "start" in data or "segments" in data:
			raise _error(path, f"routes[{index}] points cannot mix with start or segments")
		points_value = data["points"]
		if not isinstance(points_value, list) or len(points_value) < 2:
			raise _error(path, f"routes[{index}].points needs at least two points")
		points = tuple(_point(path, point, f"routes[{index}].points[{number}]")
			for number, point in enumerate(points_value))
		return Route(route_id, None, (TraceSegment(points),), closed)
	if "start" not in data or "segments" not in data:
		raise _error(path, f"routes[{index}] needs points or start and segments")
	start_value = data["start"]
	if not isinstance(start_value, list) or len(start_value) != 3:
		raise _error(path, f"routes[{index}].start must be [x, y, heading]")
	start = (
		_number(path, start_value[0], f"routes[{index}].start[0]"),
		_number(path, start_value[1], f"routes[{index}].start[1]"),
		_number(path, start_value[2], f"routes[{index}].start[2]"),
	)
	segments_value = data["segments"]
	if not isinstance(segments_value, list) or not segments_value:
		raise _error(path, f"routes[{index}].segments must have at least one segment")
	segments: list[CatalogSegment | TraceSegment] = []
	for segment_index, segment_value in enumerate(segments_value):
		segment = _mapping(path, segment_value, f"routes[{index}].segments[{segment_index}]")
		_fields(path, segment, SEGMENT_FIELDS, f"routes[{index}].segments[{segment_index}]")
		if ("part" in segment) == ("trace" in segment):
			raise _error(path, f"routes[{index}].segments[{segment_index}] needs exactly one of part or trace")
		if "part" in segment:
			part = _text(path, segment["part"], f"routes[{index}].segments[{segment_index}].part")
			count = segment.get("count", 1)
			if isinstance(count, bool) or not isinstance(count, int) or count < 1:
				raise _error(path, f"routes[{index}].segments[{segment_index}].count must be a positive integer")
			entry = segment.get("entry", "a")
			if entry not in {"a", "b"}:
				raise _error(path, f"routes[{index}].segments[{segment_index}].entry must be a or b")
			segments.append(CatalogSegment(part, count, entry))
		elif "trace" in segment:
			points_value = segment["trace"]
			if not isinstance(points_value, list) or not points_value:
				raise _error(path, f"routes[{index}].segments[{segment_index}].trace needs points")
			points = tuple(_point(path, point, f"routes[{index}].segments[{segment_index}].trace[{number}]")
				for number, point in enumerate(points_value))
			segments.append(TraceSegment(points))
	return Route(route_id, start, tuple(segments), closed)


def _displays(path: pathlib.Path, value: object) -> tuple[Display, ...]:
	"""Load reviewed display footprints before labels select among them."""
	if not isinstance(value, list):
		raise _error(path, "displays must be a list")
	displays: list[Display] = []
	for index, item in enumerate(value):
		display = _mapping(path, item, f"displays[{index}]")
		_fields(path, display, DISPLAY_FIELDS, f"displays[{index}]")
		if "member" not in display or "areas" not in display:
			raise _error(path, f"displays[{index}] needs member and areas")
		member = _text(path, display["member"], f"displays[{index}].member")
		if not MEMBER_KEY.fullmatch(member):
			raise _error(path, f"displays[{index}].member must be a lowercase public key")
		areas_value = display["areas"]
		if not isinstance(areas_value, list) or not areas_value:
			raise _error(path, f"displays[{index}].areas needs at least one area")
		variant = display.get("variant", 1)
		if isinstance(variant, bool) or not isinstance(variant, int) or variant < 1:
			raise _error(path, f"displays[{index}].variant must be a positive integer")
		roger_color = display.get("roger_color")
		if roger_color is not None:
			roger_color = _text(path, roger_color, f"displays[{index}].roger_color")
			if roger_color != "uncolored" and not COLOR.fullmatch(roger_color):
				raise _error(path, f"displays[{index}].roger_color must be a six-digit hex color or uncolored")
		displays.append(Display(
			member,
			tuple(_polygon(path, area, f"displays[{index}].areas[{area_index}]")
				for area_index, area in enumerate(areas_value)),
			variant,
			roger_color,
		))
	return tuple(displays)


def _display_reference(path: pathlib.Path, value: object, name: str) -> tuple[str, int]:
	"""Parse a public display key such as ``mark`` or ``mark/2``."""
	reference = _text(path, value, name)
	member, slash, variant_text = reference.partition("/")
	if not MEMBER_KEY.fullmatch(member):
		raise _error(path, f"{name} must name a public display")
	if not slash:
		return member, 1
	if not variant_text.isdecimal() or int(variant_text) < 2:
		raise _error(path, f"{name} must use a positive variant such as mark/2")
	return member, int(variant_text)


def _label(
	path: pathlib.Path,
	value: object,
	index: int,
	displays: tuple[Display, ...],
) -> Label:
	"""Resolve one public name to its owned, reviewed display areas."""
	name = f"labels[{index}]"
	if isinstance(value, str):
		data = {"first_name": value}
	elif isinstance(value, dict):
		data = _mapping(path, value, name)
		_fields(path, data, LABEL_FIELDS, name)
	else:
		raise _error(path, f"{name} must be a first name or mapping")
	if "first_name" not in data:
		raise _error(path, f"{name} needs first_name")
	first_name = _first_name(path, data["first_name"], f"{name}.first_name")
	reference_value = data.get("display", first_name.casefold())
	member, variant = _display_reference(path, reference_value, f"{name}.display")
	matches = [display for display in displays if (display.member, display.variant) == (member, variant)]
	if not matches:
		raise _error(path, f"{name}.display {reference_value!r} has no matching display")
	if len(matches) != 1:
		raise _error(path, f"{name}.display {reference_value!r} is ambiguous; add distinct display variants")
	display = matches[0]
	area_indices = data.get("areas")
	if area_indices is None:
		areas = display.areas
	else:
		if not isinstance(area_indices, list) or not area_indices:
			raise _error(path, f"{name}.areas must be a non-empty list of area numbers")
		if any(isinstance(area, bool) or not isinstance(area, int) for area in area_indices):
			raise _error(path, f"{name}.areas must contain positive area numbers")
		if any(area < 1 or area > len(display.areas) for area in area_indices):
			raise _error(path, f"{name}.areas must select areas from {reference_value!r}")
		if len(set(area_indices)) != len(area_indices):
			raise _error(path, f"{name}.areas cannot repeat an area")
		areas = tuple(display.areas[area - 1] for area in area_indices)
	exhibit = _exhibit(path, data["exhibit"], f"{name}.exhibit") if "exhibit" in data else None
	return Label(first_name, areas, exhibit)


def load_layout(path: pathlib.Path) -> Layout:
	"""Load one public layout YAML file and reject private source data."""
	try:
		loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
	except yaml.YAMLError as error:
		raise _error(path, f"invalid YAML: {error}") from error
	data = _mapping(path, loaded, "layout")
	_fields(path, data, ROOT_FIELDS, "layout")
	for field in ("title", "description", "revision", "tables", "routes"):
		if field not in data:
			raise _error(path, f"layout needs {field}")
	tables_value = data["tables"]
	if not isinstance(tables_value, list) or not tables_value:
		raise _error(path, "tables must have at least one table")
	routes_value = data["routes"]
	if not isinstance(routes_value, list) or not routes_value:
		raise _error(path, "routes must have at least one route")
	routes = tuple(_route(path, route, index) for index, route in enumerate(routes_value))
	if len({route.id for route in routes}) != len(routes):
		raise _error(path, "route ids must be unique")
	displays = _displays(path, data.get("displays", []))
	labels_value = data.get("labels", [])
	if not isinstance(labels_value, list):
		raise _error(path, "labels must be a list")
	labels = tuple(_label(path, value, index, displays) for index, value in enumerate(labels_value))
	exhibitors_value = data.get("exhibitors", [])
	if not isinstance(exhibitors_value, list):
		raise _error(path, "exhibitors must be a list")
	exhibitors: list[Exhibitor] = []
	for index, value in enumerate(exhibitors_value):
		exhibitor = _mapping(path, value, f"exhibitors[{index}]")
		_fields(path, exhibitor, EXHIBITOR_FIELDS, f"exhibitors[{index}]")
		if "first_name" not in exhibitor or "exhibit" not in exhibitor:
			raise _error(path, f"exhibitors[{index}] needs first_name and exhibit")
		exhibitors.append(Exhibitor(
			_first_name(path, exhibitor["first_name"], f"exhibitors[{index}].first_name"),
			_exhibit(path, exhibitor["exhibit"], f"exhibitors[{index}].exhibit"),
		))
	bridges_value = data.get("bridges", [])
	if not isinstance(bridges_value, list):
		raise _error(path, "bridges must be a list")
	bridges: list[Bridge] = []
	for index, value in enumerate(bridges_value):
		bridge = _mapping(path, value, f"bridges[{index}]")
		_fields(path, bridge, BRIDGE_FIELDS, f"bridges[{index}]")
		if "routes" not in bridge or "deck" not in bridge:
			raise _error(path, f"bridges[{index}] needs routes and deck")
		route_ids = bridge["routes"]
		if not isinstance(route_ids, list) or not route_ids:
			raise _error(path, f"bridges[{index}].routes needs route ids")
		if any(route_id not in {route.id for route in routes} for route_id in route_ids):
			raise _error(path, f"bridges[{index}].routes references an unknown route")
		bridges.append(Bridge(tuple(route_ids), _polygon(path, bridge["deck"], f"bridges[{index}].deck")))
	schematic = data.get("schematic", False)
	if not isinstance(schematic, bool):
		raise _error(path, "schematic must be true or false")
	return Layout(
		_text(path, data["title"], "title"),
		_text(path, data["description"], "description"),
		_text(path, data["revision"], "revision"),
		schematic,
		tuple(_polygon(path, table, f"tables[{index}]") for index, table in enumerate(tables_value)),
		routes,
		labels,
		tuple(bridges),
		tuple(exhibitors),
		displays,
	)
