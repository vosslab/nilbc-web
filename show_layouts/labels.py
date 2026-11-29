"""Place upright builder names on reviewed display footprints in the oriented map."""

import dataclasses
import itertools
import math
import string

import shapely
import shapely.affinity

import show_layouts.model
import show_layouts.support
import show_layouts.track


# Glyph advances in thousandths of an em, measured from the embedded Atkinson Next at weight 600.
_ADVANCE = dict(zip(string.ascii_uppercase + string.ascii_lowercase + "-' .", (
	663, 634, 655, 683, 589, 562, 711, 700, 415, 546, 654, 549, 848, 710, 737, 618, 747, 639, 605, 592, 688,
	629, 877, 666, 627, 615, 544, 587, 503, 586, 556, 350, 583, 565, 286, 255, 536, 301, 871, 565, 568, 587,
	592, 368, 497, 361, 559, 509, 723, 522, 500, 492, 370, 195, 303, 253,
), strict=True))


@dataclasses.dataclass(frozen=True)
class PlacedLabel:
	name: str
	at: show_layouts.model.Point
	size: float
	box: shapely.Polygon
	leader: shapely.LineString | None


def _centers(low: float, high: float, preferred: float, step: float) -> list[float]:
	"""Sample both edges and the visual center, even in an exact-fit strip."""
	if high < low:
		return []
	count = max(1, math.ceil((high - low) / step))
	values = {low + (high - low) * i / count for i in range(count + 1)}
	values.add(max(low, min(high, preferred)))
	return sorted(values)


def _fit(
	name: str, region: shapely.Geometry, frame: tuple[float, float, float, float],
	blocked: shapely.Geometry, other_tables: shapely.Geometry, size: float, allow_aisle: bool,
) -> PlacedLabel | None:
	"""Try centered names first, then the nearest clear table edge or aisle."""
	# Include the painted halo and some breathing room around the actual glyphs.
	half_width = (sum(_ADVANCE[c] for c in name) / 2000 + 0.21) * size
	half_height = 0.68 * size
	left, top, right, bottom = frame
	best = None
	best_score = None
	for part in sorted(shapely.get_parts(region), key=lambda p: -p.area):
		if part.area == 0:
			continue
		x0, y0, x1, y1 = part.bounds
		cx, cy = part.centroid.coords[0]
		# Allow the center to reach a nearby aisle even beside a narrow vertical table.
		reach = half_width + 2 * size
		dx, dy = (reach, reach) if allow_aisle else (-half_width, -half_height)
		xs = _centers(max(x0 - dx, left + half_width), min(x1 + dx, right - half_width), cx, size / 2)
		ys = _centers(max(y0 - dy, top + half_height), min(y1 + dy, bottom - half_height), cy, size / 2)
		centers = sorted(itertools.product(xs, ys), key=lambda p: math.hypot(p[0] - cx, p[1] - cy))
		for x, y in centers:
			box = shapely.box(x - half_width, y - half_height, x + half_width, y + half_height)
			if blocked.intersects(box):
				continue
			placed = PlacedLabel(name, (x, y + 0.25 * size), size, box, None)
			if part.covers(box):
				return placed
			if not allow_aisle:
				continue
			overlap = box.intersection(part).area / box.area
			# A name centered on its owner can straddle a seam at a tight inside curve.
			crosses_seam = other_tables.intersects(box)
			if crosses_seam and not part.covers(box.centroid):
				continue
			distance = box.distance(part)
			score = (crosses_seam and overlap < 0.5, -overlap, distance, math.hypot(x - cx, y - cy))
			if best_score is not None and score >= best_score:
				continue
			if distance > 0:
				# Aim toward the module's middle so adjacent builders never share an endpoint.
				leader = shapely.shortest_line(box, part.representative_point()).difference(part)
				if leader.geom_type != "LineString":
					continue
				if blocked.intersects(leader) or other_tables.intersects(leader):
					continue
				placed = dataclasses.replace(placed, leader=leader)
			best_score, best = score, placed
	return best


def place_labels(
	layout: show_layouts.model.Layout,
	routes: dict[str, tuple[show_layouts.track.Piece | show_layouts.track.Trace, ...]],
	assets: show_layouts.track.PlannerAssets,
	frame: tuple[float, float, float, float], rotated: bool, unit: float,
) -> tuple[PlacedLabel, ...]:
	"""Keep names on their own supported displays and inside the physical map frame."""
	if not layout.labels:
		return ()

	def orient(shape: shapely.Geometry) -> shapely.Geometry:
		if rotated:
			return shapely.affinity.rotate(shape, 90, origin=(0, 0))
		return shape

	tables = orient(shapely.union_all([shapely.Polygon(p) for p in layout.tables]))
	rail_width = max(assets.sleeper_half_width, assets.gauge / 2, show_layouts.track.TRACE_BED_WIDTH / 2)
	track = [show_layouts.support.route_centerlines(items).buffer(rail_width + unit) for items in routes.values()]
	decks = [shapely.Polygon(bridge.deck) for bridge in layout.bridges]
	blocked = orient(shapely.union_all(track + decks))
	regions = [
		tables.intersection(orient(shapely.union_all([shapely.Polygon(p) for p in label.areas])))
		for label in layout.labels
	]
	placed = {}
	# Give the narrowest assignments first choice of space in a shared aisle.
	for index in sorted(range(len(regions)), key=lambda i: regions[i].area):
		region = regions[index]
		name = layout.labels[index].first_name
		others = tables.difference(region)
		shapely.prepare(blocked)
		shapely.prepare(others)
		for pixels, allow_aisle in ((15, False), (13, False), (15, True), (13, True)):
			label = _fit(name, region, frame, blocked, others, pixels * unit, allow_aisle)
			if label is not None:
				break
		if label is None:
			raise ValueError(f"{layout.title}: no clear space near {name}'s display; check its assigned areas")
		placed[index] = label
		reserved = [blocked, label.box]
		if label.leader is not None:
			reserved.append(label.leader.buffer(unit))
		blocked = shapely.union_all(reserved)
	return tuple(placed[i] for i in range(len(regions)))
