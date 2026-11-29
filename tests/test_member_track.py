"""Tests for private member-footage measurements."""

import math
import pathlib

import pytest

from show_layouts.footage import measure_layout
from show_layouts.model import load_layout
from show_layouts.track import load_planner_assets


ROOT = pathlib.Path(__file__).parents[1]
ASSETS = load_planner_assets(ROOT / "data/show_layouts/planner_assets.json")


def _layout(tmp_path: pathlib.Path, body: str) -> object:
	path = tmp_path / "layout.yml"
	path.write_text(body, encoding="utf-8")
	return load_layout(path)


def test_member_footage_leaves_track_on_a_facing_member_boundary_unassigned(tmp_path: pathlib.Path) -> None:
	layout = _layout(tmp_path, """title: Shared boundary
description: A closed rectangular route.
revision: A
tables: [[0, 0, 128, 64]]
routes:
  - id: main
    closed: true
    points: [[16, 32], [112, 32], [112, 48], [16, 48], [16, 32]]
""")
	credits, bridge, unassigned, total = measure_layout(layout, ASSETS, {
		"North": {"areas": [[0, 0, 128, 32]]},
		"South": {"areas": [[0, 32, 128, 32]]},
	})
	assert credits["North"] == 0
	assert credits["South"] == pytest.approx(128 / 38.4)
	assert bridge == 0
	assert unassigned == pytest.approx(96 / 38.4)
	assert sum(credits.values()) + bridge + unassigned == pytest.approx(total)


def test_member_footage_reports_unassigned_boundary_and_bridge_spans(tmp_path: pathlib.Path) -> None:
	layout = _layout(tmp_path, """title: Bridged route
description: A closed route with a bridge.
revision: A
tables: [[0, 0, 64, 64], [80, 0, 64, 64]]
routes:
  - id: main
    closed: true
    points: [[8, 24], [136, 24], [136, 48], [8, 48], [8, 24]]
bridges:
  - routes: [main]
    deck: [64, 16, 16, 40]
""")
	credits, bridge, unassigned, total = measure_layout(layout, ASSETS, {
		"bridge": {"areas": [[0, 0, 64, 64]]},
		"East": {"areas": [[80, 0, 64, 64]]},
	})
	assert bridge == pytest.approx(32 / 38.4)
	assert unassigned == pytest.approx(0)
	assert sum(credits.values()) + bridge == pytest.approx(total)


def test_member_footage_splits_an_angled_route_at_a_member_boundary(tmp_path: pathlib.Path) -> None:
	layout = _layout(tmp_path, """title: Diagonal route
description: A closed route crosses a member boundary at an angle.
revision: A
tables: [[0, 0, 128, 64]]
routes:
  - id: main
    closed: true
    points: [[16, 16], [112, 48], [16, 48], [16, 16]]
""")
	credits, bridge, unassigned, total = measure_layout(layout, ASSETS, {
		"Left": {"areas": [[0, 0, 64, 64]]},
		"Right": {"areas": [[64, 0, 64, 64]]},
	})
	half_diagonal = (48 ** 2 + 16 ** 2) ** .5
	assert credits == pytest.approx({
		"Left": (half_diagonal + 48 + 32) / 38.4,
		"Right": (half_diagonal + 48) / 38.4,
	})
	assert bridge == unassigned == 0
	assert sum(credits.values()) == pytest.approx(total)


def test_member_footage_uses_catalog_curve_centerlines(tmp_path: pathlib.Path) -> None:
	layout = _layout(tmp_path, """title: Catalog curve
description: A complete R104 circle.
revision: A
tables: [[-160, -160, 512, 512]]
routes:
  - id: main
    start: [0, 0, 0]
    closed: true
    segments:
      - {part: bricktracks:r104, count: 32}
""")
	credits, bridge, unassigned, total = measure_layout(layout, ASSETS, {
		"Curve": {"areas": [[-160, -160, 512, 512]]},
	})
	assert credits["Curve"] == pytest.approx(total)
	assert bridge == unassigned == 0
	# Compare at the tenth-of-a-foot precision published in the member report.
	assert round(total, 1) == round(math.tau * 104 / 38.4, 1)


def test_member_footage_displays_match_the_same_flattened_areas(tmp_path: pathlib.Path) -> None:
	layout = _layout(tmp_path, """title: Named modules
description: A closed route across two display modules.
revision: A
tables: [[0, 0, 128, 64]]
routes:
  - id: main
    closed: true
    points: [[16, 16], [112, 16], [112, 48], [16, 48], [16, 16]]
""")
	areas_result = measure_layout(layout, ASSETS, {
		"Mark": {"areas": [[0, 0, 64, 64], [64, 0, 64, 64]]},
	})
	displays_result = measure_layout(layout, ASSETS, {
		"Mark": {"displays": {
			"Drive": [[0, 0, 64, 64]],
			"Horse": [[64, 0, 64, 64]],
		}},
	})
	assert displays_result[0] == pytest.approx(areas_result[0])
	assert displays_result[1:] == pytest.approx(areas_result[1:])


def test_member_footage_drops_zero_area_table_clip_artifacts(tmp_path: pathlib.Path) -> None:
	layout = _layout(tmp_path, """title: Separated tables
description: A member area touches one table only along an edge.
revision: A
tables: [[0, 0, 64, 64], [0, 128, 64, 64]]
routes:
  - id: main
    closed: true
    points: [[16, 48], [48, 48], [48, 208], [16, 208], [16, 48]]
""")
	credits, bridge, unassigned, total = measure_layout(layout, ASSETS, {
		"Member": {"areas": [[0, 64, 64, 128]]},
	})
	assert credits["Member"] == pytest.approx(128 / 38.4)
	assert bridge == 0
	assert credits["Member"] + unassigned == pytest.approx(total)


@pytest.mark.parametrize("area", [[0, 0, 0, 10], [[0, 0], [10, 0], [10, float("nan")]]])
def test_member_footage_rejects_invalid_areas(tmp_path: pathlib.Path, area: object) -> None:
	layout = _layout(tmp_path, """title: Valid loop
description: A closed route.
revision: A
tables: [[0, 0, 64, 64]]
routes:
  - id: main
    closed: true
    points: [[8, 8], [56, 8], [56, 56], [8, 56], [8, 8]]
""")
	with pytest.raises(ValueError):
		measure_layout(layout, ASSETS, {"Bad": {"areas": [area]}})
