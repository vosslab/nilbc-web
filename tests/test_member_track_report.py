"""Behavioral contracts for the private member-track report."""

import pathlib
import shutil

import pytest

from show_layouts import report


ROOT = pathlib.Path(__file__).parents[1]


def test_private_report_keeps_trackless_and_unresolved_members_distinct(tmp_path: pathlib.Path) -> None:
	assignment_directory = tmp_path / "LOCAL_ONLY/member_track/assignments"
	assignment_directory.mkdir(parents=True)
	source_directory = tmp_path / "LOCAL_ONLY/niltc-roger-snow-layouts/2026-01-01-example"
	source_directory.mkdir(parents=True)
	(source_directory / "final.pdf").write_bytes(b"%PDF")
	layout_directory = tmp_path / "data/show_layouts"
	layout_directory.mkdir(parents=True)
	shutil.copyfile(ROOT / "data/show_layouts/planner_assets.json", layout_directory / "planner_assets.json")
	(layout_directory / "reviewed.yml").write_text("""title: Reviewed display
description: A supported route.
revision: A
tables: [[0, 0, 64, 64]]
routes:
  - id: mainline
    closed: true
    points: [[8, 8], [56, 8], [56, 56], [8, 56], [8, 8]]
displays:
  - {member: alex, areas: [[0, 0, 20, 64]]}
  - {member: blake, areas: [[20, 0, 20, 64]]}
  - {member: casey, areas: [[40, 0, 24, 64]]}
labels: [Alex, Blake, Casey]
""", encoding="utf-8")
	(assignment_directory / "reviewed.yml").write_text("""revision: A
source: 2026-01-01-example/final.pdf
routes: [mainline]
members:
  Alex: {areas: [], exhibit: Castle Collab}
  Blake: {areas: [], status: unresolved, note: Waiting for a source label.}
  Casey: {displays: {Drive: [[0, 0, 64, 64]]}, status: unresolved, exhibit: Horse}
""", encoding="utf-8")
	roster = assignment_directory.parent / "pdf_rosters.yml"
	roster.write_text(
		"reviewed: {source: 2026-01-01-example/final.pdf, members: [Alex, Blake, Casey]}\n", encoding="utf-8",
	)
	def measure(
		layout: object, assets: object, members: dict[str, object],
	) -> tuple[dict[str, float], float, float, float]:
		assert [route.id for route in layout.routes] == ["mainline"]
		return {"Alex": 0, "Blake": 0, "Casey": 4.0}, 1.0, 3.0, 8.0

	member_csv, totals_csv = report.build_report(tmp_path, measure)
	assert "reviewed,2026-01-01-example/final.pdf,A,Alex,,Castle Collab,complete," in member_csv
	assert "reviewed,2026-01-01-example/final.pdf,A,Blake,,Exhibitor,unresolved," in member_csv
	assert "reviewed,2026-01-01-example/final.pdf,A,Casey,4.0,Horse,partial," in member_csv
	assert "reviewed,2026-01-01-example/final.pdf,A,4.0,1.0,3.0,8.0,partial," in totals_csv
	roster.write_text(
		"reviewed: {source: 2026-01-01-example/final.pdf, members: [Alex, Blake, Casey, Pat]}\n", encoding="utf-8",
	)
	with pytest.raises(ValueError, match=r"reviewed: missing from assignments \['Pat'\]"):
		report.build_report(tmp_path, measure)
	assignment_directory.rename(tmp_path / "saved_assignments")

	def unexpected_measure(layout: object, assets: object, members: dict[str, object]) -> object:
		raise AssertionError("An absent assignment must not be measured")

	member_csv, totals_csv = report.build_report(tmp_path, unexpected_measure)
	assert member_csv == ",".join(report.MEMBER_COLUMNS) + "\n"
	assert "reviewed,,,,,,,not reviewed,No final-drawing assignment file." in totals_csv


def test_private_report_rejects_missing_trackless_public_label(tmp_path: pathlib.Path) -> None:
	assignment_directory = tmp_path / "LOCAL_ONLY/member_track/assignments"
	assignment_directory.mkdir(parents=True)
	source_directory = tmp_path / "LOCAL_ONLY/niltc-roger-snow-layouts/example"
	source_directory.mkdir(parents=True)
	(source_directory / "final.pdf").write_bytes(b"%PDF")
	layout_directory = tmp_path / "data/show_layouts"
	layout_directory.mkdir(parents=True)
	shutil.copyfile(ROOT / "data/show_layouts/planner_assets.json", layout_directory / "planner_assets.json")
	(layout_directory / "reviewed.yml").write_text("""title: Reviewed display
description: A supported route.
revision: A
tables: [[0, 0, 64, 64]]
routes: [{id: mainline, closed: true, points: [[8, 8], [56, 8], [56, 56], [8, 56], [8, 8]]}]
displays: [{member: alex, areas: [[0, 0, 64, 64]]}]
labels: [Alex]
""", encoding="utf-8")
	(assignment_directory / "reviewed.yml").write_text("""revision: A
source: example/final.pdf
members:
  Alex: {areas: [[0, 0, 64, 64]]}
  Trackless Pat: {areas: []}
""", encoding="utf-8")
	(assignment_directory.parent / "pdf_rosters.yml").write_text(
		"reviewed: {source: example/final.pdf, members: [Alex, Trackless Pat]}\n", encoding="utf-8",
	)

	def measure(
		layout: object, assets: object, members: dict[str, object],
	) -> tuple[dict[str, float], float, float, float]:
		return {"Alex": 5.0, "Trackless Pat": 0.0}, 0.0, 0.0, 5.0

	with pytest.raises(ValueError, match=r"reviewed: Trackless Pat \(expected public label Trackless\)"):
		report.build_report(tmp_path, measure)


def test_private_assignment_rejects_duplicate_member_names(tmp_path: pathlib.Path) -> None:
	assignment = tmp_path / "assignment.yml"
	assignment.write_text("""revision: A
source: final.pdf
members:
  Alex: {areas: []}
  Alex: {areas: []}
""", encoding="utf-8")
	with pytest.raises(ValueError, match="Duplicate YAML key"):
		report._assignment(assignment)
