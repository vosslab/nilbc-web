#!/usr/bin/env python3
"""Render an LDraw track model with Studio's installed parts library and POV-Ray.

The model remains editable in LDraw or Studio. This helper expands its geometric primitives
into a temporary POV-Ray mesh and renders the public WebP source image.
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import re
import subprocess
import tempfile


STUDIO = pathlib.Path("/Applications/Studio 2.0")
LDRAW = STUDIO / "ldraw"
COLOUR_FILE = LDRAW / "LDConfig.ldr"
STUDIO_COLOUR_FILE = STUDIO / "data" / "StudioColorDefinition.txt"
COLOUR_RE = re.compile(r"^0 !COLOUR .*? CODE\s+(\d+)\s+VALUE\s+(#[0-9A-Fa-f]{6})")


def colour_map() -> dict[int, str]:
	"""Read LDraw colors, including Studio-specific material definitions."""
	colors = {16: "#a0a5a9"}
	for line in COLOUR_FILE.read_text().splitlines():
		match = COLOUR_RE.match(line)
		if match:
			colors[int(match.group(1))] = match.group(2)
	for line in STUDIO_COLOUR_FILE.read_text().splitlines()[1:]:
		fields = line.split("\t")
		if len(fields) > 8 and fields[2].lstrip("-").isdigit() and re.fullmatch(r"#[0-9A-Fa-f]{6}", fields[8]):
			colors.setdefault(int(fields[2]), fields[8])
	return colors


def part_path(name: str) -> pathlib.Path:
	"""Find a part or primitive from the Studio LDraw library."""
	name = name.replace("\\", "/").lower()
	for root in (
		LDRAW / "parts", LDRAW / "p", LDRAW / "models", LDRAW / "UnOfficial" / "parts", LDRAW / "UnOfficial" / "p",
	):
		candidate = root / name
		if candidate.is_file():
			return candidate
	raise FileNotFoundError(name)


def multiply(matrix: tuple[float, ...], point: tuple[float, float, float]) -> tuple[float, float, float]:
	"""Apply an LDraw 3x3 matrix to a point."""
	return (
		matrix[0] * point[0] + matrix[1] * point[1] + matrix[2] * point[2],
		matrix[3] * point[0] + matrix[4] * point[1] + matrix[5] * point[2],
		matrix[6] * point[0] + matrix[7] * point[1] + matrix[8] * point[2],
	)


def compose(
	parent_matrix: tuple[float, ...], parent_offset: tuple[float, float, float],
	child_matrix: tuple[float, ...], child_offset: tuple[float, float, float],
) -> tuple[tuple[float, ...], tuple[float, float, float]]:
	"""Combine parent and child LDraw transforms."""
	matrix = tuple(
		sum(parent_matrix[row * 3 + item] * child_matrix[item * 3 + column] for item in range(3))
		for row in range(3)
		for column in range(3)
	)
	offset_part = multiply(parent_matrix, child_offset)
	return matrix, tuple(parent_offset[index] + offset_part[index] for index in range(3))


def expand(
	lines: list[str],
	part_name: str,
	current_color: int,
	matrix: tuple[float, ...],
	offset: tuple[float, float, float],
	triangles: dict[int, list[tuple[tuple[float, float, float], ...]]],
	stack: set[str],
	local_parts: dict[str, list[str]],
) -> None:
	"""Recursively expand LDraw triangles and quads into world-space triangles."""
	if part_name in stack:
		return
	stack.add(part_name)
	for raw in lines:
		fields = raw.split()
		if not fields or fields[0] not in {"1", "3", "4"}:
			continue
		try:
			line_type, color = int(fields[0]), int(fields[1])
		except ValueError:
			continue
		color = current_color if color == 16 else color
		if line_type == 1:
			if len(fields) < 15:
				continue
			values = tuple(float(value) for value in fields[2:14])
			child_offset = values[:3]
			child_matrix = values[3:]
			child_name = " ".join(fields[14:]).replace("\\", "/").lower()
			if child_name in local_parts:
				child_lines = local_parts[child_name]
			else:
				child_lines = part_path(child_name).read_text(errors="ignore").splitlines()
			next_matrix, next_offset = compose(matrix, offset, child_matrix, child_offset)
			expand(child_lines, child_name, color, next_matrix, next_offset, triangles, stack, local_parts)
			continue
		point_count = 3 if line_type == 3 else 4
		if len(fields) < 2 + point_count * 3:
			continue
		# Studio's LEGO parts can append per-vertex normals after standard
		# LDraw coordinates. Geometry expansion only needs the coordinate prefix.
		coordinates = tuple(float(value) for value in fields[2 : 2 + point_count * 3])
		points = []
		for index in range(point_count):
			local = coordinates[index * 3 : index * 3 + 3]
			position = multiply(matrix, local)
			points.append(tuple(position[item] + offset[item] for item in range(3)))
		triangles[color].append((points[0], points[1], points[2]))
		if line_type == 4:
			triangles[color].append((points[0], points[2], points[3]))
	stack.remove(part_name)


def mpd_parts(model: pathlib.Path) -> tuple[str, dict[str, list[str]]]:
	"""Split an LDraw MPD into named virtual files, preserving plain-LDraw input too."""
	parts: dict[str, list[str]] = {}
	name = model.name.lower()
	current = name
	parts[current] = []
	for line in model.read_text(errors="ignore").splitlines():
		fields = line.split(maxsplit=2)
		if len(fields) == 3 and fields[0] == "0" and fields[1].upper() == "FILE":
			current = fields[2].replace("\\", "/").lower()
			parts[current] = []
			if len(parts) == 1:
				name = current
			continue
		parts[current].append(line)
	return name, parts


def pov_vector(point: tuple[float, float, float]) -> str:
	"""Convert LDraw's downward-positive Y axis to POV-Ray's upward-positive Y axis."""
	return f"<{point[0]:.3f}, {-point[1]:.3f}, {point[2]:.3f}>"


def write_scene(
	scene: pathlib.Path,
	triangles: dict[int, list[tuple[tuple[float, float, float], ...]]],
	camera: str = 'camera { orthographic location <30, 1200, -310> right x*736 up y*720 look_at <0, 8, 0> }',
) -> None:
	"""Write a softly lit product-render scene."""
	colors = colour_map()
	lines = [
		'#version 3.7;',
		'global_settings { assumed_gamma 1.0 ambient_light rgb 1 }',
		'background { color srgb <0.96, 0.945, 0.91> }',
		camera,
		'light_source { <350, 1500, -450> color rgb <0.62, 0.60, 0.57> '
		'area_light <900, 0, 0>, <0, 0, 900>, 7, 7 adaptive 1 }',
		'light_source { <-650, 900, -240> color rgb <0.44, 0.46, 0.48> shadowless }',
		'plane { y, -5 texture { pigment { color srgb <0.84, 0.80, 0.73> } finish { ambient .48 diffuse .6 } } }',
	]
	for color, faces in triangles.items():
		value = colors.get(color, "#a0a5a9")
		rgb = tuple(int(value[index : index + 2], 16) / 255 for index in (1, 3, 5))
		lines.append('mesh {')
		for face in faces:
			lines.append(f'  triangle {{ {pov_vector(face[0])}, {pov_vector(face[1])}, {pov_vector(face[2])} }}')
		lines.append(
			f'  texture {{ pigment {{ color srgb <{rgb[0]:.3f}, {rgb[1]:.3f}, {rgb[2]:.3f}> }} '
			'finish { ambient .42 diffuse .7 phong .16 phong_size 40 } }'
		)
		lines.append('}')
	scene.write_text("\n".join(lines) + "\n")


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("model", type=pathlib.Path)
	parser.add_argument("output", type=pathlib.Path)
	arguments = parser.parse_args()
	triangles: dict[int, list[tuple[tuple[float, float, float], ...]]] = collections.defaultdict(list)
	identity = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
	main_part, local_parts = mpd_parts(arguments.model)
	expand(local_parts[main_part], main_part, 16, identity, (0.0, 0.0, 0.0), triangles, set(), local_parts)
	if not triangles:
		raise ValueError("The model did not resolve to LDraw geometry")
	with tempfile.TemporaryDirectory() as temporary:
		scene = pathlib.Path(temporary) / "track.pov"
		png = pathlib.Path(temporary) / "track.png"
		write_scene(scene, triangles)
		povray_command = [
			"povray", f"+I{scene}", f"+O{png}", "+W2352", "+H2301", "+FN", "+UA",
			"+A0.25", "+R3", "+Q9", "-D",
		]
		subprocess.run(povray_command, check=True)
		arguments.output.parent.mkdir(parents=True, exist_ok=True)
		subprocess.run(["cwebp", "-quiet", "-q", "90", str(png), "-o", str(arguments.output)], check=True)
	print(f"Rendered {sum(map(len, triangles.values()))} triangles to {arguments.output}")


if __name__ == "__main__":
	main()
