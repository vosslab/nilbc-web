"""Measure final planned running-track footage by source-verified member area."""

import math
from collections.abc import Mapping, Sequence

import shapely

import show_layouts.model
import show_layouts.support
import show_layouts.track


STUDS_PER_FOOT = 38.4
_BRIDGE = object()


def rounded_main_track_feet(
	layout: show_layouts.model.Layout, assets: show_layouts.track.PlannerAssets,
) -> int | None:
	"""Estimate the length of the closed running routes depicted in the SVG."""
	studs = math.fsum(
		show_layouts.support.route_centerlines(show_layouts.track.build_route(route, assets)).length
		for route in layout.routes if route.closed
	)
	feet = studs / STUDS_PER_FOOT
	increment = 10 if feet >= 10 else 1
	return round(feet / increment) * increment or None


def _polygon(value: object, name: str) -> shapely.Polygon:
	"""Turn a source rectangle or point ring into a finite nonempty polygon."""
	if isinstance(value, Sequence) and len(value) == 4 and all(
		isinstance(item, (int, float)) and not isinstance(item, bool) and math.isfinite(item)
		for item in value
	):
		x, y, width, height = value
		if width <= 0 or height <= 0:
			raise ValueError(f"{name} must have positive width and height")
		coordinates = ((x, y), (x + width, y), (x + width, y + height), (x, y + height))
	else:
		if not isinstance(value, Sequence):
			raise ValueError(f"{name} must be a rectangle or point list")
		coordinates = []
		for index, point in enumerate(value):
			if not isinstance(point, Sequence) or len(point) != 2:
				raise ValueError(f"{name}[{index}] must be [x, y]")
			if any(
				not isinstance(item, (int, float)) or isinstance(item, bool) or not math.isfinite(item)
				for item in point
			):
				raise ValueError(f"{name}[{index}] must have finite numeric coordinates")
			coordinates.append(tuple(point))
	try:
		polygon = shapely.Polygon(coordinates)
	except (TypeError, ValueError) as error:
		raise ValueError(f"{name} must have finite numeric coordinates") from error
	if not polygon.is_valid or polygon.area <= 0:
		raise ValueError(f"{name} must be a valid nonempty polygon")
	return polygon


def _member_areas(
	members: Mapping[str, Mapping[str, object]],
	tables: shapely.Geometry,
) -> dict[str, shapely.Geometry]:
	"""Validate member area records and clip them to the visible table surfaces."""
	result = {}
	for name, record in members.items():
		if not isinstance(name, str) or not name:
			raise ValueError("member names must be nonempty text")
		if not isinstance(record, Mapping):
			raise ValueError(f"{name} needs an areas list or displays mapping")
		has_areas = "areas" in record
		has_displays = "displays" in record
		if has_areas == has_displays:
			raise ValueError(f"{name} needs exactly one of areas or displays")
		if has_areas:
			areas = record["areas"]
			if not isinstance(areas, list):
				raise ValueError(f"{name}.areas must be a list")
			area_items = [
				(area, f"{name}.areas[{index}]")
				for index, area in enumerate(areas)
			]
		else:
			displays = record["displays"]
			if not isinstance(displays, Mapping) or not displays:
				raise ValueError(f"{name}.displays must be a nonempty mapping")
			area_items = []
			display_labels = set()
			for display_name, display_areas in displays.items():
				if not isinstance(display_name, str) or not display_name.strip():
					raise ValueError(f"{name}.displays labels must be nonempty text")
				normalized_label = display_name.strip()
				if normalized_label in display_labels:
					raise ValueError(f"{name}.displays labels must be distinct")
				display_labels.add(normalized_label)
				if not isinstance(display_areas, list) or not display_areas:
					raise ValueError(f"{name}.displays[{display_name!r}] must be a nonempty list")
				area_items.extend(
					(area, f"{name}.displays[{display_name!r}][{index}]")
					for index, area in enumerate(display_areas)
				)
		result[name] = shapely.union_all([
			part for area, area_name in area_items
			for part in shapely.get_parts(_polygon(area, area_name).intersection(tables))
			if part.geom_type == "Polygon"
		])
	return result


def _event_parameters(
	start: tuple[float, float],
	end: tuple[float, float],
	boundaries: list[shapely.Geometry],
) -> list[float]:
	"""Find where one directed centerline passage can change its assignment."""
	dx = end[0] - start[0]
	dy = end[1] - start[1]
	length_squared = dx * dx + dy * dy
	segment = shapely.LineString((start, end))
	parameters = [0.0, 1.0]
	for boundary in boundaries:
		intersection = shapely.intersection(segment, boundary, grid_size=0.00000001)
		for x, y in shapely.get_coordinates(intersection):
			parameter = ((x - start[0]) * dx + (y - start[1]) * dy) / length_squared
			parameters.append(min(1.0, max(0.0, parameter)))
	parameters.sort()
	return [
		parameter for index, parameter in enumerate(parameters)
		if index == 0 or parameter - parameters[index - 1] > 0.00000001
	]


def _classify(
	point: shapely.Point,
	areas: dict[str, shapely.Geometry],
	bridge: shapely.Geometry,
) -> str | object | None:
	"""Return the exclusive member whose surface covers point, if any."""
	owners = [name for name, area in areas.items() if not area.is_empty and area.covers(point)]
	if len(owners) == 1:
		return owners[0]
	if bridge.covers(point):
		return _BRIDGE
	return None


def measure_layout(
	layout: show_layouts.model.Layout,
	assets: show_layouts.track.PlannerAssets,
	members: Mapping[str, Mapping[str, object]],
) -> tuple[dict[str, float], float, float, float]:
	"""Return member, bridge, unassigned, and total planned footage for closed routes."""
	tables = shapely.union_all([shapely.Polygon(table) for table in layout.tables])
	areas = _member_areas(members, tables)
	credits = {name: 0.0 for name in members}
	shared_bridge = 0.0
	unassigned = 0.0
	total = 0.0
	for route in layout.routes:
		if not route.closed:
			continue
		items = show_layouts.track.build_route(route, assets)
		centerlines = show_layouts.support.route_centerlines(items)
		bridge = shapely.union_all([
			shapely.Polygon(item.deck).difference(tables)
			for item in layout.bridges if route.id in item.routes
		])
		boundaries = [area.boundary for area in areas.values() if not area.is_empty]
		if not bridge.is_empty:
			boundaries.append(bridge.boundary)
		for source in shapely.get_parts(centerlines):
			for start, end in zip(source.coords, source.coords[1:]):
				length = math.dist(start, end)
				if length == 0:
					continue
				parameters = _event_parameters(start, end, boundaries)
				for left, right in zip(parameters, parameters[1:]):
					interval = (right - left) * length / STUDS_PER_FOOT
					middle = (left + right) / 2
					point = shapely.Point(
						start[0] + (end[0] - start[0]) * middle,
						start[1] + (end[1] - start[1]) * middle,
					)
					owner = _classify(point, areas, bridge)
					total += interval
					if owner is _BRIDGE:
						shared_bridge += interval
					elif owner is None:
						unassigned += interval
					else:
						credits[owner] += interval
	return credits, shared_bridge, unassigned, total
