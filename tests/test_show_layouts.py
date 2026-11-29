"""Behavioral contracts for public, planner-derived show layout SVGs."""

import dataclasses
import json
import pathlib
import re
import xml.etree.ElementTree as element_tree

import pytest
import shapely

from show_layouts.labels import place_labels
from show_layouts.model import load_layout, member_roster
from show_layouts.palette import Palette, load_palette
from show_layouts.support import route_centerlines
from show_layouts.svg import render_svg
from show_layouts.track import Piece, Trace, build_route, load_planner_assets


ROOT = pathlib.Path(__file__).parents[1]
ASSETS = load_planner_assets(ROOT / "data/show_layouts/planner_assets.json")
LEGO_SWATCHES = load_palette(scheme="lego").swatches
TEST_PALETTE = Palette("lego", dict.fromkeys(("adam", "alex", "anne", "kerry"), LEGO_SWATCHES[0]), LEGO_SWATCHES)


def _layout_file(tmp_path: pathlib.Path, body: str) -> pathlib.Path:
	path = tmp_path / "layout.yml"
	path.write_text(body, encoding="utf-8")
	return path


def _yaml(*lines: str) -> str:
	"""Build a compact YAML fixture without source-indented content."""
	return "\n".join(lines) + "\n"


def test_exported_assets_keep_known_planner_track_primitives() -> None:
	"""The renderer consumes exported planner geometry, not substitutes."""
	assert (ASSETS.gauge, ASSETS.sleeper_spacing, ASSETS.sleeper_half_width) == (5.0, 4.0, 3.75)
	assert ASSETS.plate_size == 32.0
	assert {"planner-lego-rc-s16", "planner-bricktracks-r104", "planner-bricktracks-r120"} <= {
		part.symbol_id for part in ASSETS.parts.values()
	}
	fragments = ASSETS.baseplate_svg + "".join(part.svg for part in ASSETS.parts.values())
	ids = re.findall(r'\bid="([^"]+)"', fragments)
	assert "planner-baseplate" in ids
	assert len(ids) == len(set(ids))
	root = element_tree.fromstring(
		f'<svg xmlns="http://www.w3.org/2000/svg">{fragments}</svg>'  # nosec B314
	)
	for node in root.iter():
		for attribute, value in node.attrib.items():
			if attribute == "href" and value.startswith("#"):
				assert value[1:] in ids
			for reference in re.findall(r"url\(#([^)]*)\)", value):
				assert reference in ids
	for part in ASSETS.parts.values():
		assert set(part.entries) == {"a", "b"}
		for entry in part.entries.values():
			assert entry.exit[0] > 0
	assert ASSETS.parts["lego:rc-s16"].entries["a"].place == (8.0, 0.0, 0.0)
	assert ASSETS.parts["lego:rc-s16"].entries["b"].place == (8.0, 0.0, 180.0)
	assert ASSETS.parts["bricktracks:r104"].entries["a"].exit[2] == 11.25
	assert ASSETS.parts["bricktracks:r104"].entries["b"].exit[2] == 348.75
	assert ASSETS.parts["bricktracks:r120"].entries["a"].exit[2] == 11.25
	assert ASSETS.parts["bricktracks:r120"].entries["b"].exit[2] == 348.75


@pytest.mark.parametrize(("field", "value", "reason"), [
	("gauge", -1, "positive"),
	("sleeper_spacing", 0, "positive"),
	("sleeper_half_width", -1, "positive"),
	("plate_size", 0, "positive"),
	("sleeper_spacing", float("inf"), "finite"),
])
def test_planner_assets_require_finite_positive_dimensions(
	tmp_path: pathlib.Path, field: str, value: float, reason: str,
) -> None:
	data = {"revision": "A", "gauge": 5, "sleeper_spacing": 4, "sleeper_half_width": 3.75,
		"plate_size": 32, "baseplate_svg": "", "parts": {}}
	data[field] = value
	path = tmp_path / "assets.json"
	path.write_text(json.dumps(data), encoding="utf-8")
	with pytest.raises(ValueError, match=f"{field} must be {reason}"):
		load_planner_assets(path)


def test_catalog_and_trace_segments_join_at_the_current_catalog_exit(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Joined route", "description: Planner piece followed by a hand-traced continuation",
		"revision: A", "tables: [[0, 0, 128, 64]]",
		"routes: [{id: joined, start: [0, 0, 0], segments: [{part: lego:rc-s16, count: 2},",
		"{trace: [[44, 0], [60, 0]]}]}]",
	)))
	items = build_route(layout.routes[0], ASSETS)
	pieces = [item for item in items if isinstance(item, Piece)]
	traces = [item for item in items if isinstance(item, Trace)]
	assert [piece.x for piece in pieces] == [8.0, 24.0, 46.0]
	assert traces[0].points[0] == (32.0, 0.0)
	assert traces[-1].points[-1] == (60.0, 0.0)


def test_explicit_closed_route_rejects_an_unclosed_piece_sequence(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Invalid declared loop", "description: A loop must return to its stated start.",
		"revision: A", "tables: [[0, 0, 64, 64]]",
		"routes: [{id: mainline, start: [0, 0, 0], segments: [{part: lego:rc-s16}], closed: true}]",
	)))
	with pytest.raises(ValueError, match="closed route"):
		build_route(layout.routes[0], ASSETS)


def test_public_sidings_connect_to_a_running_circuit() -> None:
	for source in sorted((ROOT / "data/show_layouts").glob("*.yml")):
		layout = load_layout(source)
		if all(route.closed for route in layout.routes):
			continue
		running = []
		sidings = {}
		for route in layout.routes:
			# Round away placement drift so adjacent pieces have a shared endpoint.
			line = shapely.set_precision(route_centerlines(build_route(route, ASSETS)), 0.0001)
			if route.closed:
				running.append(line)
			else:
				sidings[route.id] = line
		while sidings:
			track = shapely.union_all(running)
			joined = [key for key, line in sidings.items() if line.boundary.distance(track) <= 0.05]
			assert joined, f"{source.stem}: trace the junctions or remove detached routes {list(sidings)}"
			running.extend(sidings.pop(key) for key in joined)


@pytest.mark.parametrize("route", [
	"{id: mainline, points: [[24, 24], [24, 24]]}",
	"{id: mainline, start: [24, 24, 0], segments: [{trace: [[24, 24]]}]}",
])
def test_svg_requires_drawable_track(tmp_path: pathlib.Path, route: str) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Empty route", "description: The route never moves.",
		"revision: A", "tables: [[0, 0, 64, 64]]", f"routes: [{route}]",
	)))
	with pytest.raises(ValueError, match="route mainline has no drawable track"):
		render_svg(layout, ASSETS)


def test_svg_covers_every_table_and_places_bridge_after_under_track(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Bridged plan", "description: Two baseplated display tables and a crossing",
		"revision: A", "tables: [[0, 0, 64, 64], [72, 0, 64, 64]]",
		"routes: [{id: mainline, start: [56, 24, 0], segments: [{part: bricktracks:r104}]}]",
		"bridges: [{routes: [mainline], deck: [48, 12, 32, 24]}]",
	)))
	rendered = render_svg(layout, ASSETS)
	root = element_tree.fromstring(rendered.svg)  # nosec B314
	namespace = {"svg": "http://www.w3.org/2000/svg"}
	for table_id in ("table-1", "table-2"):
		table = root.find(f".//svg:g[@id='{table_id}']", namespace)
		assert table is not None
		assert table.find("svg:rect", namespace).attrib["fill"] == "url(#planner-baseplate)"
	assert 'id="under-track"' in rendered.svg
	assert 'id="bridges"' in rendered.svg
	assert rendered.svg.index('id="under-track"') < rendered.svg.index('id="bridges"')
	bridge = root.find(".//svg:g[@id='bridge-mainline']", namespace)
	assert bridge is not None
	clip_path = bridge.find("svg:g", namespace).attrib["clip-path"]
	clip_id = re.fullmatch(r"url\(#([^)]*)\)", clip_path).group(1)
	assert root.find(f".//svg:clipPath[@id='{clip_id}']", namespace) is not None


def test_table_only_plan_preserves_surfaces_and_public_credit(tmp_path: pathlib.Path) -> None:
	"""Exhibit footprints must render without invented tracks or a track legend."""
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Exhibit tables", "description: Two tables separated by an opening.",
		"revision: unlettered", "tables: [[0, 0, 192, 96], [224, 0, 96, 96]]", "routes: []",
		"displays: [{member: alex, areas: [[0, 0, 192, 96]]}]", "labels: [Alex]",
	)))
	root = element_tree.fromstring(render_svg(layout, ASSETS, TEST_PALETTE).svg)  # nosec B314
	table_edges = root.findall(".//{*}g[@id='display-tables']//{*}path[@class='table-base']")
	assert [list(map(float, re.findall(r"-?\d+(?:\.\d+)?", edge.attrib["d"]))) for edge in table_edges] == [
		[0, 0, 192, 0, 192, 96, 0, 96], [224, 0, 320, 0, 320, 96, 224, 96],
	]
	assert [text.text for text in root.findall(".//{*}g[@class='builder-label']/{*}text")] == ["Alex"]
	assert not root.findall(".//{*}g[@id='under-track']/*")
	assert [text.text for text in root.findall(".//{*}g[@id='legend']/{*}text")] == ["Displays"]


def test_svg_accepts_track_across_touching_tables(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Joined tables", "description: A route crossing a table seam",
		"revision: A", "tables: [[0, 0, 64, 64], [64, 0, 64, 64]]",
		"routes: [{id: mainline, start: [56, 24, 0], segments: [{part: lego:rc-s16}]}]",
	)))
	assert '<use href="#planner-lego-rc-s16"' in render_svg(layout, ASSETS).svg


def test_tall_display_rotates_with_its_labels_and_crops_to_the_long_layout(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Narrow display", "description: Track runs between the two ends of the table.",
		"revision: A", "tables: [[0, -64, 128, 480]]",
		"routes: [{id: mainline, points: [[16, -48], [16, 404]]}]",
		"displays: [{member: alex, areas: [[0, -64, 128, 480]]}]", "labels: [Alex]",
	)))
	plan = render_svg(layout, ASSETS, TEST_PALETTE)
	root = element_tree.fromstring(plan.svg)  # nosec B314
	assert plan.height < plan.width / 3
	unlabeled = render_svg(dataclasses.replace(layout, labels=()), ASSETS, TEST_PALETTE)
	assert element_tree.fromstring(unlabeled.svg).get("viewBox") == root.get("viewBox")  # nosec B314
	detail_width, detail_height = int(root.get("width")), int(root.get("height"))
	assert detail_width > plan.width
	assert detail_width * plan.height == detail_height * plan.width
	footprint = root.find(".//{*}g[@id='display-tables']/..")
	assert footprint.get("transform") == "rotate(90)"
	label = root.find(".//{*}g[@class='builder-label']")
	text = label.find("{*}text")
	label_x, label_y = float(text.get("x")), float(text.get("y"))
	assert -416 < label_x < 64
	assert 0 < label_y < 128
	left, top, width, height = map(float, root.get("viewBox").split())
	assert left < -416 < 64 < left + width
	assert top < 0 < label_y < top + height


def test_label_boxes_clear_the_track_and_bridge_inside_the_map_frame(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Bridge crossing", "description: A bridged display and a separate island.", "revision: A",
		"tables: [[0, 0, 80, 64], [96, 0, 288, 64], [0, 80, 32, 32]]",
		"routes: [{id: main, points: [[8, 20], [184, 20]]}]",
		"bridges: [{routes: [main], deck: [72, 12, 56, 40]}]",
		"displays: [{member: alex, areas: [[0, 0, 56, 40]]}, {member: blair, areas: [[96, 0, 20, 64]]},",
		"{member: christopher, areas: [[0, 80, 32, 32]]}]",
		"labels: [Alex, Blair, Christopher]",
	)))
	# Centering these names would cover the rails, cover the deck, or run off the island's outer edge.
	frame = shapely.box(0, 0, 384, 112)
	routes = {"main": build_route(layout.routes[0], ASSETS)}
	rails = shapely.box(8, 20 - ASSETS.sleeper_half_width, 184, 20 + ASSETS.sleeper_half_width)
	deck = shapely.Polygon(layout.bridges[0].deck)
	placed = place_labels(layout, routes, ASSETS, frame.bounds, rotated=False, unit=384 / 720)
	assert {label.name for label in placed} == {"Alex", "Blair", "Christopher"}
	for label in placed:
		assert frame.covers(label.box) and label.box.disjoint(rails) and label.box.disjoint(deck)


def test_svg_accepts_a_bridge_between_arms_of_one_table(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Notch bridge", "description: A deck spanning the arms of a U-shaped table",
		"revision: A",
		"tables: [[[0, 0], [24, 0], [24, 40], [40, 40], [40, 0], [64, 0], [64, 64], [0, 64]]]",
		"routes: [{id: mainline, points: [[8, 24], [56, 24]]}]",
		"bridges: [{routes: [mainline], deck: [18, 10, 28, 40]}]",
	)))
	assert 'id="bridge-mainline"' in render_svg(layout, ASSETS).svg


def test_svg_accepts_a_deck_touching_banks_at_its_edges(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Flush bridge", "description: A deck touching both tables without overlap",
		"revision: A", "tables: [[0, 0, 64, 64], [72, 0, 64, 64]]",
		"routes: [{id: mainline, points: [[56, 24], [80, 24]]}]",
		"bridges: [{routes: [mainline], deck: [64, 16, 8, 16]}]",
	)))
	assert 'id="bridge-mainline"' in render_svg(layout, ASSETS).svg


def test_svg_accepts_bridge_across_sloped_table_edges(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Angled bridge", "description: A deck spanning two sloped banks",
		"revision: A",
		"tables: [[[0, 0], [28, 0], [38, 18], [34, 37], [69, 40], [63, 22], [72, 0], [100, 0], [100, 75], [0, 75]]]",
		"routes: [{id: mainline, points: [[16, 12], [48, 19], [83, 25]]}]",
		"bridges: [{routes: [mainline], deck: [[22, 4], [83, 11], [91, 31], [21, 30]]}]",
	)))
	assert 'id="bridge-mainline"' in render_svg(layout, ASSETS).svg


def test_svg_requires_bridge_support_for_each_route(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Parallel crossing", "description: Two routes crossing the same opening",
		"revision: A", "tables: [[0, 0, 64, 64], [72, 0, 64, 64]]",
		"routes: [{id: outer, points: [[56, 24], [80, 24]]},",
		"{id: inner, points: [[56, 36], [80, 36]]}]",
		"bridges: [{routes: [outer], deck: [48, 12, 40, 36]}]",
	)))
	with pytest.raises(ValueError, match=r"route 'inner'.*unsupported"):
		render_svg(layout, ASSETS)


@pytest.mark.parametrize(("tables", "points", "deck"), [
	pytest.param("[[0, 0, 64, 64], [84, 0, 64, 64]]", "[[56, 24], [72, 24]]", "[60, 12, 20, 24]",
		id="one-ended-cantilever"),
	pytest.param("[[0, 0, 32, 21], [0, 27, 32, 21]]", "[[8, 24], [24, 24]]", "[4, 18, 24, 12]",
		id="side-contact-only"),
	pytest.param(
		"[[0, 0, 64, 64]]", "[[56, 16], [76, 16], [84, 24], [84, 40], [76, 48], [56, 48]]",
		"[48, 8, 48, 48]", id="two-approaches-on-one-bank",
	),
])
def test_svg_requires_supported_bridge_approaches(
	tmp_path: pathlib.Path, tables: str, points: str, deck: str,
) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Incomplete bridge", "description: A deck without two track approaches",
		"revision: A", f"tables: {tables}",
		f"routes: [{{id: mainline, points: {points}}}]",
		f"bridges: [{{routes: [mainline], deck: {deck}}}]",
	)))
	with pytest.raises(ValueError, match=r"route 'mainline'.*unsupported"):
		render_svg(layout, ASSETS)


@pytest.mark.parametrize(("tables", "route"), [
	pytest.param(
		"[[[0, 0], [12.01, 0], [12.01, 12.2], [12.03, 12.2], [12.03, 0], [32, 0], [32, 32], [0, 32]]]",
		"{id: mainline, points: [[8, 8], [18, 18]]}",
		id="angled-trace-crosses-narrow-notch",
	),
	pytest.param(
		"[[0, 0, 64, 29.9]]",
		"{id: mainline, start: [16, 24, 0], segments: [{part: bricktracks:r104}]}",
		id="curve-extends-over-table-edge",
	),
])
def test_svg_rejects_unsupported_track_footprint(
	tmp_path: pathlib.Path, tables: str, route: str,
) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Unsupported track", "description: Track endpoints are above tables",
		"revision: A", f"tables: {tables}", f"routes: [{route}]",
	)))
	with pytest.raises(ValueError, match=r"route 'mainline'.*unsupported"):
		render_svg(layout, ASSETS)


def test_public_input_rejects_private_fields_and_unsafe_builder_names(tmp_path: pathlib.Path) -> None:
	private_field = _layout_file(tmp_path, _yaml(
		"title: No private source", "description: Public plan", "revision: A",
		"source_pdf: Roger-private.pdf", "tables: [[0, 0, 64, 64]]",
		"routes: [{id: mainline, points: [[0, 0], [20, 0]]}]",
	))
	with pytest.raises(ValueError, match="unknown or private"):
		load_layout(private_field)
	unsafe_name = _layout_file(tmp_path, _yaml(
		"title: Public", "description: Public plan", "revision: A", "tables: [[0, 0, 64, 64]]",
		"routes: [{id: mainline, points: [[0, 0], [20, 0]]}]",
		"labels: [{first_name: '<script>'}]",
	))
	with pytest.raises(ValueError, match="public first name"):
		load_layout(unsafe_name)
	unsafe_exhibit = _layout_file(tmp_path, _yaml(
		"title: Public", "description: Public plan", "revision: A", "tables: [[0, 0, 64, 64]]",
		"routes: [{id: mainline, points: [[0, 0], [20, 0]]}]",
		"displays: [{member: alex, areas: [[0, 0, 64, 64]]}]",
		"labels: [{first_name: Alex, exhibit: '<script>'}]",
	))
	with pytest.raises(ValueError, match="public display name"):
		load_layout(unsafe_exhibit)
	unsafe_display = _layout_file(tmp_path, _yaml(
		"title: Public", "description: Public plan", "revision: A", "tables: [[0, 0, 64, 64]]",
		"routes: [{id: mainline, points: [[0, 32], [64, 32]]}]",
		"displays: [{member: 'Scott H', areas: [[0, 0, 64, 64]]}]",
	))
	with pytest.raises(ValueError, match="lowercase public key"):
		load_layout(unsafe_display)


def test_labels_resolve_to_display_areas_and_can_select_one_named_module(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Label ownership", "description: Display space identifies each public name.", "revision: A",
		"tables: [[0, 0, 128, 64]]", "routes: [{id: mainline, points: [[8, 32], [120, 32]]}]",
		"displays: [{member: mark, areas: [[0, 0, 64, 64], [64, 0, 64, 64]], variant: 2}]",
		"labels: [{first_name: Mark, display: mark/2, areas: [2]}]",
	)))
	assert layout.labels[0].areas == layout.displays[0].areas[1:]


@pytest.mark.parametrize(("label", "reason"), [
	("{first_name: Alex, display: alex/2}", "no matching display"),
	("{first_name: Alex, areas: [2]}", "select areas"),
])
def test_labels_require_a_reviewed_display_reference(
	tmp_path: pathlib.Path, label: str, reason: str,
) -> None:
	path = _layout_file(tmp_path, _yaml(
		"title: Label ownership", "description: Display space identifies each public name.", "revision: A",
		"tables: [[0, 0, 64, 64]]", "routes: [{id: mainline, points: [[8, 32], [56, 32]]}]",
		"displays: [{member: alex, areas: [[0, 0, 64, 64]]}]", f"labels: [{label}]",
	))
	with pytest.raises(ValueError, match=reason):
		load_layout(path)


def test_svg_clips_member_area_tints_to_the_table_and_uses_palette_fill(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Builder colors", "description: Builder areas remain within the display table.", "revision: A",
		"tables: [[[0, 0], [64, 0], [48, 64], [0, 64]]]",
		"routes: [{id: mainline, points: [[4, 32], [44, 32]]}]",
		"displays: [{member: alex, areas: [[0, 0, 64, 64]], variant: 2, roger_color: '#aa4400'}]",
	)))

	palette = Palette("roger", {"alex/2": "#123456"}, ())
	root = element_tree.fromstring(render_svg(layout, ASSETS, palette).svg)  # nosec B314
	namespace = {"svg": "http://www.w3.org/2000/svg"}
	tint = root.find(".//svg:path[@id='display-1-1']", namespace)
	assert tint is not None
	assert tint.attrib["fill"] == "#aa4400"
	table = root.find(".//svg:g[@id='table-1']", namespace)
	parent_clip = next(group for group in table.findall("svg:g", namespace)
		if group.find("svg:use[@href='#member-display-areas']", namespace) is not None)
	assert parent_clip.attrib["clip-path"] == "url(#table-1-clip)"
	ids = [node.attrib["id"] for node in root.iter() if "id" in node.attrib]
	assert len(ids) == len(set(ids))


def test_public_exhibits_decorate_deduplicated_member_list_not_svg_labels(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		"title: Public", "description: Public plan", "revision: A", "tables: [[0, 0, 128, 64]]",
		"routes: [{id: mainline, points: [[8, 32], [120, 32]]}]",
		"displays: [{member: adam, areas: [[0, 0, 32, 64], [32, 0, 16, 64], [48, 0, 16, 64]]},",
		"{member: kerry, areas: [[64, 0, 64, 64]]}]",
		"labels: [{first_name: Adam, exhibit: Castle Collab, areas: [1]},",
		"{first_name: Adam, exhibit: Castle Collab, areas: [2]},",
		"{first_name: Adam, exhibit: Train Yard, areas: [3]}, Kerry]",
		"exhibitors: [{first_name: Adam, exhibit: Castle Collab},",
		"{first_name: Adam, exhibit: City of Lights}, {first_name: Kerry, exhibit: Garden Railway}]",
	)))
	assert member_roster((*layout.labels, *layout.exhibitors)) == (
		"Adam (Castle Collab, Train Yard, City of Lights), Kerry (Garden Railway)"
	)
	assert len(layout.labels) == 4
	assert [(exhibitor.first_name, exhibitor.exhibit) for exhibitor in layout.exhibitors] == [
		("Adam", "Castle Collab"), ("Adam", "City of Lights"), ("Kerry", "Garden Railway"),
	]
	assert "Castle Collab" not in render_svg(layout, ASSETS, TEST_PALETTE).svg


def test_svg_escapes_public_text_and_is_reproducible(tmp_path: pathlib.Path) -> None:
	layout = load_layout(_layout_file(tmp_path, _yaml(
		'title: "<North & Loop>"', 'description: "<not markup> & still a public description"',
		"revision: A", "tables: [[0, 0, 64, 64]]",
		"routes: [{id: mainline, points: [[8, 24], [56, 24]]}]",
		"displays: [{member: anne, areas: [[0, 0, 64, 64]]}]", 'labels: ["Anne"]',
	)))
	first = render_svg(layout, ASSETS, TEST_PALETTE)
	second = render_svg(layout, ASSETS, TEST_PALETTE)
	assert first == second
	assert "&lt;North &amp; Loop&gt;" in first.svg
	assert "&lt;not markup&gt; &amp; still a public description" in first.svg
	element_tree.fromstring(first.svg)  # nosec B314
