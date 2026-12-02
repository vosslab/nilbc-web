"""Build private, source-verified member footage reports."""

import collections
import csv
import dataclasses
import io
import math
import pathlib
import tempfile
from collections.abc import Callable

import yaml

from show_layouts import footage, model, track


MeasureLayout = Callable[[object, object, dict[str, object]], tuple[dict[str, float], float, float, float]]
MEMBER_FIELDS = {"areas", "displays", "status", "note", "public_name", "exhibit"}
MEMBER_COLUMNS = ("show_id", "source", "revision", "member", "final_mainline_feet", "exhibit", "coverage", "note")
TOTAL_COLUMNS = (
	"show_id", "source", "revision", "assigned_mainline_feet", "shared_bridge_feet",
	"unassigned_mainline_feet", "total_mainline_feet", "coverage", "note",
)
MEASUREMENT_EPSILON = 0.000001


class UniqueKeyLoader(yaml.SafeLoader):
	"""Reject duplicate YAML keys before a private assignment can overwrite itself."""


def _unique_mapping(loader: yaml.SafeLoader, node: yaml.MappingNode, deep: bool = False) -> dict[object, object]:
	mapping = {}
	for key_node, value_node in node.value:
		key = loader.construct_object(key_node, deep=deep)
		if key in mapping:
			raise ValueError(f"Duplicate YAML key: {key}")
		mapping[key] = loader.construct_object(value_node, deep=deep)
	return mapping


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def _load_yaml(path: pathlib.Path) -> object:
	"""Load private YAML with SafeLoader behavior and duplicate-key rejection."""
	loader = UniqueKeyLoader(path.read_text(encoding="utf-8"))
	try:
		return loader.get_single_data()
	finally:
		loader.dispose()


def _number(value: object, detail: str) -> float:
	if isinstance(value, bool) or not isinstance(value, (int, float)):
		raise ValueError(f"{detail} must be a number")
	result = float(value)
	if not math.isfinite(result) or result < 0:
		raise ValueError(f"{detail} must be a finite non-negative number")
	return result


def _assignment(path: pathlib.Path) -> dict[str, object]:
	loaded = _load_yaml(path)
	if not isinstance(loaded, dict):
		raise ValueError(f"{path}: assignment must be a mapping")
	if set(loaded) - {"revision", "source", "members", "notes", "routes"}:
		raise ValueError(f"{path}: assignment has unknown fields")
	for field in ("revision", "source", "members"):
		if field not in loaded:
			raise ValueError(f"{path}: assignment needs {field}")
	if not isinstance(loaded["revision"], str) or not loaded["revision"].strip():
		raise ValueError(f"{path}: revision must be non-empty text")
	if not isinstance(loaded["source"], str) or not loaded["source"].strip():
		raise ValueError(f"{path}: source must be non-empty text")
	if not isinstance(loaded["members"], dict) or not loaded["members"]:
		raise ValueError(f"{path}: members must be a non-empty mapping")
	if "notes" in loaded and not isinstance(loaded["notes"], str):
		raise ValueError(f"{path}: notes must be text")
	if "routes" in loaded and (
		not isinstance(loaded["routes"], list)
		or not loaded["routes"]
		or any(not isinstance(route, str) or not route for route in loaded["routes"])
		or len(set(loaded["routes"])) != len(loaded["routes"])
	):
		raise ValueError(f"{path}: routes must be a non-empty list of unique route ids")
	for name, value in loaded["members"].items():
		if not isinstance(name, str) or not name.strip() or not isinstance(value, dict):
			raise ValueError(f"{path}: members must map names to assignment details")
		if set(value) - MEMBER_FIELDS:
			raise ValueError(f"{path}: {name} has unsupported member fields")
		has_areas = "areas" in value
		has_displays = "displays" in value
		if has_areas == has_displays:
			raise ValueError(f"{path}: {name} needs exactly one of areas or displays")
		if has_areas and not isinstance(value["areas"], list):
			raise ValueError(f"{path}: {name}.areas must be a list")
		if has_displays:
			displays = value["displays"]
			if not isinstance(displays, dict) or not displays:
				raise ValueError(f"{path}: {name}.displays must be a non-empty mapping")
			for display_name, display_areas in displays.items():
				if (
					not isinstance(display_name, str)
					or not display_name.strip()
					or not isinstance(display_areas, list)
					or not display_areas
				):
					raise ValueError(f"{path}: {name}.displays must map display names to non-empty area lists")
		if "status" in value and value["status"] != "unresolved":
			raise ValueError(f"{path}: {name}.status must be unresolved")
		if "note" in value and not isinstance(value["note"], str):
			raise ValueError(f"{path}: {name}.note must be text")
		if "public_name" in value:
			public_name = value["public_name"]
			if public_name is not None and (not isinstance(public_name, str) or not public_name.strip()):
				raise ValueError(f"{path}: {name}.public_name must be non-empty text or null")
			if public_name is None and not value.get("note", "").strip():
				raise ValueError(f"{path}: {name}.public_name null needs a note explaining the collective")
		if "exhibit" in value and (not isinstance(value["exhibit"], str) or not value["exhibit"].strip()):
			raise ValueError(f"{path}: {name}.exhibit must be non-empty text")
	return loaded


def _missing_public_labels(members: dict[str, object], labels: tuple[object, ...]) -> list[str]:
	"""Require at least one public credit per publishable private identity."""
	available = collections.Counter(label.first_name.casefold() for label in labels)
	expected = {}
	for identity, detail in members.items():
		name = detail.get("public_name", identity.split(maxsplit=1)[0])
		if name is not None:
			expected.setdefault(name.casefold(), []).append(identity)
	missing = []
	for name, identities in expected.items():
		if available[name] < len(identities):
			missing.append(f"{', '.join(identities)} (found {available[name]} of {len(identities)} credits for {name})")
	return missing


def _check_roster(show_id: str, roster: object, source: str, members: dict[str, object]) -> None:
	"""Compare the independent reading of the PDF with the full private ledger."""
	names = roster.get("members") if isinstance(roster, dict) else None
	if not isinstance(names, list) or not names or any(not isinstance(name, str) for name in names):
		raise ValueError(f"{show_id}: record the final PDF's member list in pdf_rosters.yml")
	if roster.get("source") != source:
		raise ValueError(f"{show_id}: assignments and independent roster must use the same final PDF")
	missing = sorted(set(names) - members.keys())
	extra = sorted(members.keys() - set(names))
	if missing or extra:
		raise ValueError(f"{show_id}: missing from assignments {missing}, missing from PDF roster {extra}")


def _source_path(root: pathlib.Path, source: str) -> pathlib.Path:
	archive = root / "LOCAL_ONLY/niltc/layouts/Roger-Snow"
	path = (archive / source).resolve()
	if not path.is_relative_to(archive.resolve()) or path.suffix.casefold() != ".pdf" or not path.is_file():
		raise ValueError(f"Final drawing PDF is missing: {source}")
	return path


def _csv(columns: tuple[str, ...], rows: list[dict[str, object]]) -> str:
	output = io.StringIO(newline="")
	writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
	writer.writeheader()
	writer.writerows(rows)
	return output.getvalue()


def _feet(value: float | None) -> str:
	return "" if value is None else f"{value:.1f}"


def _member_rows(
	show_id: str, source: str, revision: str, members: dict[str, object], credits: dict[str, float],
) -> list[dict[str, object]]:
	rows = []
	for name in sorted(members, key=str.casefold):
		detail = members[name]
		if not isinstance(detail, dict):
			raise ValueError(f"{show_id}: member detail for {name} must be a mapping")
		feet = _number(credits.get(name, 0), f"{show_id}: footage for {name}")
		unresolved = detail.get("status") == "unresolved"
		coverage = "partial" if unresolved and feet > MEASUREMENT_EPSILON else "unresolved" if unresolved else "complete"
		trackless = round(feet, 1) == 0
		exhibit = detail.get("exhibit") or ", ".join(detail.get("displays", {}))
		rows.append({
			"show_id": show_id, "source": source, "revision": revision, "member": name,
			"final_mainline_feet": _feet(None if trackless else feet),
			"exhibit": exhibit or ("Exhibitor" if trackless else ""),
			"coverage": coverage, "note": detail.get("note", ""),
		})
	return rows


def _selected_layout(layout: model.Layout, assignment: dict[str, object]) -> model.Layout:
	"""Restrict a club tally to documented closed routes when a drawing has partner routes."""
	if "routes" not in assignment:
		return layout
	selected_ids = assignment["routes"]
	if not isinstance(selected_ids, list):
		raise ValueError("routes must be a list")
	routes = {route.id: route for route in layout.routes}
	if any(route_id not in routes or not routes[route_id].closed for route_id in selected_ids):
		raise ValueError("routes must name existing closed layout routes")
	return dataclasses.replace(layout, routes=tuple(routes[route_id] for route_id in selected_ids))


def build_report(root: pathlib.Path, measure_layout: MeasureLayout = footage.measure_layout) -> tuple[str, str]:
	"""Validate every private assignment and return the member and show CSV reports."""
	assets = track.load_planner_assets(root / "data/show_layouts/planner_assets.json")
	assignment_directory = root / "LOCAL_ONLY/niltc/layouts/members/assignments"
	assignment_paths = {}
	if assignment_directory.exists():
		assignment_paths = {path.stem: path for path in assignment_directory.glob("*.yml")}
	rosters = {}
	if assignment_paths:
		roster_path = assignment_directory.parent / "pdf_rosters.yml"
		if not roster_path.is_file():
			raise ValueError(f"Missing independent final-drawing roster: {roster_path}")
		rosters = _load_yaml(roster_path)
		if not isinstance(rosters, dict):
			raise ValueError(f"{roster_path}: expected a roster for each reviewed show")
	layout_paths = sorted((root / "data/show_layouts").glob("*.yml"))
	unknown_assignments = sorted(set(assignment_paths) - {path.stem for path in layout_paths})
	if unknown_assignments:
		raise ValueError(f"Assignment files have no public layout: {', '.join(unknown_assignments)}")
	member_rows = []
	total_rows = []
	missing_labels = []
	for layout_path in layout_paths:
		show_id = layout_path.stem
		if show_id not in assignment_paths:
			total_rows.append({
				"show_id": show_id, "source": "", "revision": "", "assigned_mainline_feet": "",
				"shared_bridge_feet": "", "unassigned_mainline_feet": "", "total_mainline_feet": "",
				"coverage": "not reviewed", "note": "No final-drawing assignment file.",
			})
			continue
		assignment = _assignment(assignment_paths[show_id])
		layout = model.load_layout(layout_path)
		if assignment["revision"] != layout.revision:
			raise ValueError(f"{show_id}: assignment revision does not match public layout revision")
		source = str(assignment["source"])
		_source_path(root, source)
		members = assignment["members"]
		if not isinstance(members, dict):
			raise ValueError(f"{show_id}: members must be a mapping")
		_check_roster(show_id, rosters.get(show_id), source, members)
		missing = _missing_public_labels(members, (*layout.labels, *layout.exhibitors))
		if missing:
			missing_labels.append(f"{show_id}: {', '.join(missing)}")
		selected_layout = _selected_layout(layout, assignment)
		credits, bridge_feet, unassigned_feet, total_feet = measure_layout(
			selected_layout, assets, members,
		)
		credits = {name: _number(value, f"{show_id}: footage for {name}") for name, value in credits.items()}
		bridge_feet = _number(bridge_feet, f"{show_id}: bridge footage")
		unassigned_feet = _number(unassigned_feet, f"{show_id}: unassigned footage")
		total_feet = _number(total_feet, f"{show_id}: total footage")
		if set(credits) != set(members):
			raise ValueError(f"{show_id}: calculator must return footage for exactly the assigned members")
		assigned_feet = sum(credits.values())
		if not math.isclose(assigned_feet + bridge_feet + unassigned_feet, total_feet, abs_tol=MEASUREMENT_EPSILON):
			raise ValueError(f"{show_id}: member, bridge, and unassigned footage must equal the route total")
		member_rows.extend(_member_rows(show_id, source, layout.revision, members, credits))
		is_partial = (
			any(detail.get("status") == "unresolved" for detail in members.values())
			or unassigned_feet > MEASUREMENT_EPSILON
		)
		coverage = "partial" if is_partial else "complete"
		total_rows.append({
			"show_id": show_id, "source": source, "revision": layout.revision,
			"assigned_mainline_feet": _feet(assigned_feet), "shared_bridge_feet": _feet(bridge_feet),
			"unassigned_mainline_feet": _feet(unassigned_feet), "total_mainline_feet": _feet(total_feet),
			"coverage": coverage, "note": str(assignment.get("notes", "")),
		})
	if missing_labels:
		raise ValueError("Public layout labels missing verified private members: " + "; ".join(missing_labels))
	return _csv(MEMBER_COLUMNS, member_rows), _csv(TOTAL_COLUMNS, total_rows)


def _replace(path: pathlib.Path, content: str) -> None:
	with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as file:
		file.write(content)
		temporary = pathlib.Path(file.name)
	temporary.replace(path)


def write_reports(root: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
	"""Write validated private reports atomically and return their paths."""
	member_csv, totals_csv = build_report(root)
	output_directory = root / "LOCAL_ONLY/niltc/layouts/members"
	output_directory.mkdir(parents=True, exist_ok=True)
	member_path = output_directory / "member_footage.csv"
	total_path = output_directory / "show_totals.csv"
	_replace(member_path, member_csv)
	_replace(total_path, totals_csv)
	return member_path, total_path
