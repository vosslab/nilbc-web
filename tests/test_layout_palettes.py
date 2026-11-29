"""Check coloring where builder displays meet on a table."""

import pathlib

import show_layouts.model
import show_layouts.palette


def _plan(tmp_path: pathlib.Path, areas: dict[str, list]) -> show_layouts.model.Layout:
	path = tmp_path / "layout.yml"
	path.write_text("\n".join([
		"title: Display colors", "description: Neighboring displays", "revision: A",
		"tables: [[0, 0, 64, 64]]", "routes: [{id: main, points: [[8, 8], [56, 8]]}]",
		"displays:", *[f"  - {{member: {key}, areas: [{area}]}}" for key, area in areas.items()],
	]), encoding="utf-8")
	return show_layouts.model.load_layout(path)


def test_three_families_separate_edges_and_shades_separate_four_way_corner(tmp_path: pathlib.Path) -> None:
	layout = _plan(tmp_path, {
		"a": [0, 0, 32, 32], "b": [32, 0, 32, 32], "c": [32, 32, 32, 32], "d": [0, 32, 32, 32],
	})
	swatches = show_layouts.palette.load_palette(scheme="lego").swatches
	palette = show_layouts.palette.Palette("lego", dict.fromkeys("abcd", swatches[0]), swatches)
	colors = palette.fills(layout)
	families = [swatches.index(c) // 2 for c in colors]
	assert all(families[i] != families[(i + 1) % 4] for i in range(4))
	assert len(set(colors)) == 4


def test_four_mutually_adjacent_displays_can_use_four_swatch_colors(tmp_path: pathlib.Path) -> None:
	# Three outer display polygons surround a fourth. Every pair shares an edge.
	layout = _plan(tmp_path, {
		"a": [[0, 0], [32, 0], [32, 16], [16, 40], [0, 48]],
		"b": [[32, 0], [64, 0], [64, 48], [48, 40], [32, 16]],
		"c": [[0, 48], [16, 40], [48, 40], [64, 48], [64, 64], [0, 64]],
		"d": [[32, 16], [48, 40], [16, 40]],
	})
	swatches = show_layouts.palette.load_palette(scheme="lego").swatches
	palette = show_layouts.palette.Palette("lego", dict.fromkeys("abcd", swatches[0]), swatches)
	colors = palette.fills(layout)
	assert len(set(colors)) == 4
	assert len({swatches.index(c) // 2 for c in colors}) == 3
