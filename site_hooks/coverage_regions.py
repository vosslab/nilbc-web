"""Build pale regional backgrounds for the library-show coverage map."""

from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path

import shapely
import shapely.geometry
import shapely.geometry.base
import yaml


# These region names are the archive's editorial categories, not municipal boundaries.
COUNTY_REGIONS = {
	"McHenry": "McHenry County",
	"Kane": "Kane County",
	"Kendall": "Kendall County",
}
SUBURBAN_REGIONS = frozenset({
	"North Suburbs",
	"Northwest Suburbs",
	"Near West Suburbs",
	"Far West Suburbs",
	"Southwest Suburbs",
	"South Suburbs",
})
ANCHOR_COUNTIES = frozenset({"Cook", "DuPage", "Will"})
LOCATION_DIRECTORY = Path(__file__).resolve().parent.parent / "data" / "locations"
NORTHERN_DIVIDE_PATH = LOCATION_DIRECTORY / "northern_suburbs_divide.json"
REGION_ANCHORS_PATH = LOCATION_DIRECTORY / "region_anchors.yml"


def load_suburban_anchors(municipalities: dict[str, tuple[float, float]]) -> list[tuple[str, tuple[float, float]]]:
	"""Resolve reference towns to their Census latitude and longitude."""
	with REGION_ANCHORS_PATH.open() as handle:
		regions = yaml.safe_load(handle)
	if not isinstance(regions, dict) or regions.keys() != SUBURBAN_REGIONS:
		raise ValueError("region_anchors.yml needs a town list for each suburban region")
	anchors = []
	used_towns = set()
	for region, towns in regions.items():
		if not isinstance(towns, list) or not towns:
			raise ValueError(f"{region}: add at least one reference town")
		for town in towns:
			if not isinstance(town, str) or town not in municipalities:
				raise ValueError(f"{region}: unknown reference town {town!r}")
			if town in used_towns:
				raise ValueError(f"{region}: duplicate reference town {town!r}")
			used_towns.add(town)
			anchors.append((region, municipalities[town]))
	return anchors


def load_northern_divide() -> list[tuple[float, float]]:
	"""Load the North and Northwest divider in longitude and latitude, south to north."""
	coordinates = json.loads(NORTHERN_DIVIDE_PATH.read_text(encoding="utf-8"))
	if not isinstance(coordinates, list) or len(coordinates) < 2:
		raise ValueError("northern_suburbs_divide.json needs at least two points")
	points = []
	for point in coordinates:
		if not isinstance(point, list) or len(point) != 2 or not all(
			isinstance(value, int | float) and math.isfinite(value) for value in point
		):
			raise ValueError("Northern divide points need finite longitude and latitude")
		points.append((point[0], point[1]))
	return points


def coverage_background(
	counties: dict[str, shapely.geometry.base.BaseGeometry],
	anchors: list[tuple[str, tuple[float, float]]],
	northern_divide: list[tuple[float, float]],
) -> dict[str, shapely.geometry.base.BaseGeometry]:
	"""Return polygon-only regional backgrounds in the supplied projection.

	Use county boundaries, the North-Northwest divide, and the closest
	reference towns for the rest of the suburban shading.
	"""
	backgrounds = _county_backgrounds(counties)
	suburban_land = _county_union(counties, ANCHOR_COUNTIES)
	if suburban_land is not None:
		backgrounds.update(_anchor_backgrounds(suburban_land, anchors))
	_apply_northern_divide(backgrounds, counties, northern_divide)
	return backgrounds


def _anchor_backgrounds(
	suburban_land: shapely.geometry.base.BaseGeometry, anchors: list[tuple[str, tuple[float, float]]],
) -> dict[str, shapely.geometry.base.BaseGeometry]:
	"""Assign territory to the closest reference town."""
	points, labels = _unique_suburban_anchors(anchors)
	if not points:
		return {}
	if len(points) == 1:
		return {labels[0]: suburban_land}
	anchor_points = shapely.geometry.MultiPoint(points)
	cells = shapely.get_parts(shapely.voronoi_polygons(anchor_points, extend_to=suburban_land, ordered=True))

	backgrounds = {}
	for label, cell in zip(labels, cells, strict=True):
		area = _polygonal_part(cell.intersection(suburban_land))
		if area is None:
			continue
		previous = backgrounds.get(label)
		backgrounds[label] = area if previous is None else previous.union(area)

	return backgrounds


def _apply_northern_divide(
	backgrounds: dict[str, shapely.geometry.base.BaseGeometry],
	counties: dict[str, shapely.geometry.base.BaseGeometry],
	divide: list[tuple[float, float]],
) -> None:
	"""Split Lake County and the existing northern Cook coverage up to the airport."""
	northwest_label = "Northwest Suburbs"
	north_label = "North Suburbs"
	northwest = backgrounds.get(northwest_label)
	north = backgrounds.get(north_label)
	lake = counties.get("Lake")
	cook = counties.get("Cook")
	south_edge = divide[0][1]
	parts = [lake]
	if cook is not None:
		west, top, east, _ = cook.bounds
		northern_cook = shapely.union_all([north, northwest]).intersection(cook)
		parts.append(northern_cook.intersection(shapely.geometry.box(west, top, east, south_edge)))
	territory = shapely.union_all(parts)
	if territory.is_empty:
		return
	west, north_edge, _, _ = territory.bounds
	west = min(west, min(x for x, _ in divide)) - 1
	north_edge = min(north_edge, divide[-1][1]) - 1
	west_mask = shapely.geometry.Polygon([
		(west, south_edge), *divide, (divide[-1][0], north_edge), (west, north_edge),
	])
	if not west_mask.is_valid:
		raise ValueError("Northern divide must form a valid line from south to north")
	west_side = _polygonal_part(territory.intersection(west_mask))
	east_side = _polygonal_part(territory.difference(west_mask))
	if west_side is None or east_side is None:
		raise ValueError("Northern divide must leave an area on both sides")
	for label, existing, area in (
		(northwest_label, northwest, west_side),
		(north_label, north, east_side),
	):
		backgrounds[label] = area.union(existing.difference(territory)) if existing is not None else area


def _county_backgrounds(
	counties: dict[str, shapely.geometry.base.BaseGeometry],
) -> dict[str, shapely.geometry.base.BaseGeometry]:
	"""Keep county-named regions exact when their source polygons are available."""
	backgrounds = {}
	for county, region in COUNTY_REGIONS.items():
		area = _polygonal_part(counties.get(county))
		if area is not None:
			backgrounds[region] = area
	return backgrounds


def _county_union(
	counties: dict[str, shapely.geometry.base.BaseGeometry],
	names: frozenset[str],
) -> shapely.geometry.base.BaseGeometry | None:
	"""Join only the requested polygonal county footprints."""
	parts = [
		area for name in names
		if (area := _polygonal_part(counties.get(name))) is not None
	]
	if not parts:
		return None
	return _polygonal_part(shapely.union_all(parts))


def _unique_suburban_anchors(
	anchors: list[tuple[str, tuple[float, float]]],
) -> tuple[list[tuple[float, float]], list[str]]:
	"""Make one deterministic representative for each coordinate."""
	labels_by_point: dict[tuple[float, float], list[str]] = {}
	for label, point in anchors:
		if label in SUBURBAN_REGIONS:
			labels_by_point.setdefault(point, []).append(label)

	points = sorted(labels_by_point)
	labels = [_most_common_label(labels_by_point[point]) for point in points]
	return points, labels


def _most_common_label(labels: list[str]) -> str:
	"""Resolve coincident venue anchors without duplicating a Voronoi input."""
	counts = Counter(labels)
	return min(counts, key=lambda label: (-counts[label], label))


def _polygonal_part(
	geometry: shapely.geometry.base.BaseGeometry | None,
) -> shapely.geometry.base.BaseGeometry | None:
	"""Discard lines and points left by an overlay or a boundary-touching clip."""
	if geometry is None or geometry.is_empty:
		return None
	polygons = [
		part for part in shapely.get_parts(geometry)
		if isinstance(part, shapely.geometry.Polygon) and part.area > 0
	]
	if not polygons:
		return None
	area = shapely.union_all(polygons)
	return area
