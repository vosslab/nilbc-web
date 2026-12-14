"""Build pale regional backgrounds for the library-show coverage map."""

from __future__ import annotations

from collections import Counter

import shapely
import shapely.geometry
import shapely.geometry.base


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
SUBURBAN_COUNTIES = frozenset({"Cook", "DuPage", "Lake", "Will"})


def coverage_background(
	counties: dict[str, shapely.geometry.base.BaseGeometry],
	anchors: list[tuple[str, tuple[float, float]]],
) -> dict[str, shapely.geometry.base.BaseGeometry]:
	"""Return polygon-only regional backgrounds in the supplied projection.

	The county regions retain their recorded boundaries. The suburban
	regions use the nearest anchor within the four remaining counties.
	"""
	backgrounds = _county_backgrounds(counties)
	suburban_land = _county_union(counties, SUBURBAN_COUNTIES)
	if suburban_land is None:
		return backgrounds

	points, labels = _unique_suburban_anchors(anchors)
	if not points:
		return backgrounds
	if len(points) == 1:
		backgrounds[labels[0]] = suburban_land
		return backgrounds

	anchor_points = shapely.geometry.MultiPoint(points)
	cells = shapely.voronoi_polygons(anchor_points, extend_to=suburban_land, ordered=True)
	for label, cell in zip(labels, shapely.get_parts(cells), strict=True):
		area = _polygonal_part(cell.intersection(suburban_land))
		if area is None:
			continue
		previous = backgrounds.get(label)
		backgrounds[label] = area if previous is None else previous.union(area)

	return backgrounds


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
