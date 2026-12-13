#!/usr/bin/env python3
"""Render Matchstick from the private Studio model as transparent WebP artwork.

The Studio ``.io`` source remains outside the public site tree.  This helper reads its
embedded LDraw model, uses Studio's parts library, renders a portrait and a sixty-frame
turntable with POV-Ray, then encodes them as WebP.
"""

from __future__ import annotations

import argparse
import collections
import math
import pathlib
import shutil
import subprocess
import tempfile
import zipfile

import render_track_model as ldraw


ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "matchstick" / "Dragon_Mascot.io"
PORTRAIT = ROOT / "LOCAL_ONLY" / "matchstick" / "portrait-preview.webp"
TURNTABLE = ROOT / "site_src" / "assets" / "images" / "brand" / "matchstick_turntable.webp"
DEFAULT_ANGLE = 291  # Three-quarter view, frame 9 of the original rotation.
FRAME_COUNT = 60
SIZE = 1120
PORTRAIT_CROP = (316, 100, 524, 970)
TURNTABLE_CROP = (260, 204, 604, 752)
TURNTABLE_SIZE = (389, 485)


def part_path(name: str) -> pathlib.Path:
	"""Find official Studio parts, including its LEGO extension directory."""
	normalized = name.replace("\\", "/").lower()
	for root in (
		ldraw.LDRAW / "parts", ldraw.LDRAW / "p", ldraw.LDRAW / "models",
		ldraw.LDRAW / "UnOfficial" / "parts", ldraw.LDRAW / "UnOfficial" / "p",
		ldraw.LDRAW / "LEGO",
	):
		candidate = root / normalized
		if candidate.is_file():
			return candidate
	raise FileNotFoundError(name)


def use_curved_cheeks(local_parts: dict[str, list[str]]) -> None:
	"""Use matching 48-segment sphere and cylinder sections for the cheek domes."""
	dome = "1871.dat"
	lines = part_path(dome).read_text().splitlines()
	for index, line in enumerate(lines):
		if line.startswith("1 "):
			transform, name = line.rsplit(maxsplit=1)
			if (ldraw.LDRAW / "p" / "48" / name).is_file():
				lines[index] = f"{transform} 48/{name}"
	local_parts[dome] = lines


def model_triangles(segments: int = 48) -> dict[int, list[tuple[tuple[float, float, float], ...]]]:
	"""Expand the LDraw model embedded in the supplied Studio archive."""
	with tempfile.TemporaryDirectory() as temporary:
		model = pathlib.Path(temporary) / "dragon.ldr"
		with zipfile.ZipFile(MODEL) as archive:
			model.write_bytes(archive.read("model.ldr"))
		main_part, local_parts = ldraw.mpd_parts(model)
		if segments == 48:
			use_curved_cheeks(local_parts)
		triangles: dict[int, list[tuple[tuple[float, float, float], ...]]] = collections.defaultdict(list)
		identity = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
		original_part_path = ldraw.part_path
		ldraw.part_path = part_path
		try:
			ldraw.expand(local_parts[main_part], main_part, 16, identity, (0.0, 0.0, 0.0), triangles, set(), local_parts)
		finally:
			ldraw.part_path = original_part_path
	return triangles


def shaded_faces(faces: list[tuple[tuple[float, float, float], ...]]) -> list[str]:
	"""Blend normals across shallow facets, preserving the hard edges of plates and studs."""
	vertex_normals = collections.defaultdict(set)
	surfaces = []
	for face in faces:
		a, b, c = face
		u = tuple(y - x for x, y in zip(a, b))
		v = tuple(y - x for x, y in zip(a, c))
		cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
		length = math.hypot(*cross)
		if length < 1e-8:
			continue
		normal = tuple(round(axis / length, 6) for axis in cross)
		points = tuple(ldraw.pov_vector(point) for point in face)
		surfaces.append((points, normal))
		for point in points:
			vertex_normals[point].add(normal)

	lines = []
	min_cosine = math.cos(math.radians(32))
	for points, normal in surfaces:
		vertices = []
		for point in points:
			nearby = [n for n in vertex_normals[point] if sum(a * b for a, b in zip(normal, n)) >= min_cosine]
			total = tuple(map(sum, zip(*nearby)))
			length = math.hypot(*total)
			vertices.extend((point, ldraw.pov_vector(tuple(axis / length for axis in total))))
		lines.append('  smooth_triangle { ' + ', '.join(vertices) + ' }')
	return lines


def write_geometry(
	geometry: pathlib.Path,
	triangles: dict[int, list[tuple[tuple[float, float, float], ...]]],
	placement: str = "translate <30, .4, 35>",
) -> None:
	"""Write the model meshes once for every portrait and turntable frame."""
	colors = ldraw.colour_map()
	lines = ['#declare Matchstick = union {']
	for color, faces in triangles.items():
		value = colors.get(color, "#a0a5a9")
		rgb = tuple(int(value[index:index + 2], 16) / 255 for index in (1, 3, 5))
		lines.append('mesh {')
		lines.extend(shaded_faces(faces))
		lines.append(
			f'  texture {{ pigment {{ color srgb <{rgb[0]:.3f}, {rgb[1]:.3f}, {rgb[2]:.3f}> }} '
			'finish { ambient .38 diffuse .75 specular .24 roughness .025 } }'
		)
		lines.append('}')
	# Center the LDraw bounds x=-30, y=-.4, z=-35 in POV coordinates before applying a view angle.
	lines.extend((placement, '}'))
	geometry.write_text("\n".join(lines) + "\n")


def write_scene(
	scene: pathlib.Path, geometry: pathlib.Path, angle: float | str, field_of_view: float = 32,
) -> None:
	"""Write one transparent scene that includes the centered shared model geometry."""
	scene.write_text("\n".join((
		'#version 3.7;',
		# Reserve one stop above display white in a linear 16-bit intermediate.
		'#declare Exposure = 0.5;',
		'global_settings { assumed_gamma 1.0 ambient_light rgb Exposure }',
		'background { color rgbt <1, 1, 1, 1> }',
		f'camera {{ location <350, 100, -690> look_at <0, 0, 0> right x*1 up y angle {field_of_view} }}',
		'light_source { <-230, 360, -490> color rgb <1.02, 1.0, .96>*Exposure '
		'area_light <510, 0, 0>, <0, 410, 190>, 7, 7 adaptive 1 area_illumination on }',
		'light_source { <340, 50, -500> color rgb <.52, .53, .55>*Exposure shadowless }',
		'light_source { <210, 310, 300> color rgb <.55, .56, .58>*Exposure '
		'area_light <310, 0, 0>, <0, 240, -120>, 5, 5 adaptive 1 area_illumination on }',
		f'#include "{geometry}"',
		f'object {{ Matchstick rotate y*{angle} }}',
	)) + "\n")


def render(scene: pathlib.Path, output: pathlib.Path) -> None:
	"""Render one square transparent PNG."""
	subprocess.run([
		"povray", f"+I{scene}", f"+O{output}", f"+W{SIZE}", f"+H{SIZE}", "+FN16", "+UA", "File_Gamma=1",
		"+A0.2", "+R3", "+Q9", "-D",
	], check=True)
	tone_map(output)


def tone_map(output: pathlib.Path) -> None:
	"""Map a linear POV-Ray PNG into the shared Matchstick display color space."""
	linear = output.with_suffix(".linear.png")
	output.rename(linear)
	# Undo the exposure offset, then gently roll off values above 0.6 toward display white.
	subprocess.run([
		"magick", str(linear), "-set", "colorspace", "RGB", "-channel", "RGB",
		"-fx", "u<=0.3?2*u:0.6+0.4*(1-exp(-(2*u-0.6)/0.4))", "+channel",
		"-colorspace", "sRGB", "-depth", "8", f"PNG32:{output}",
	], check=True)
	linear.unlink()


def webp(png: pathlib.Path, output: pathlib.Path) -> None:
	"""Encode the designed portrait crop as a lossless transparent WebP."""
	output.parent.mkdir(parents=True, exist_ok=True)
	left, top, width, height = PORTRAIT_CROP
	subprocess.run([
		"cwebp", "-quiet", "-lossless", "-crop", str(left), str(top), str(width), str(height),
		str(png), "-o", str(output),
	], check=True)


def turntable_frame(png: pathlib.Path, output: pathlib.Path) -> None:
	"""Give every rotation frame one shared, tightly framed transparent canvas."""
	left, top, width, height = TURNTABLE_CROP
	output_width, output_height = TURNTABLE_SIZE
	subprocess.run([
		"cwebp", "-quiet", "-lossless", "-crop", str(left), str(top), str(width), str(height),
		"-resize", str(output_width), str(output_height), str(png), "-o", str(output),
	], check=True)


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--portrait", action="store_true", help="render only the static portrait")
	parser.add_argument("--turntable", action="store_true", help="render only the animated turntable")
	parser.add_argument("--curve-segments", type=int, choices=(16, 48), default=48,
		help="LDraw segments per full circle for the cheek domes (default: 48)")
	arguments = parser.parse_args()
	render_portrait = arguments.portrait
	render_turntable = arguments.turntable or not arguments.portrait
	triangles = model_triangles(arguments.curve_segments)
	with tempfile.TemporaryDirectory() as temporary:
		temporary_path = pathlib.Path(temporary)
		geometry = temporary_path / "matchstick.inc"
		write_geometry(geometry, triangles)
		if render_portrait:
			scene = temporary_path / "portrait.pov"
			png = temporary_path / "portrait.png"
			write_scene(scene, geometry, DEFAULT_ANGLE, 24)
			render(scene, png)
			webp(png, PORTRAIT)
		if render_turntable:
			frames = []
			for index in range(FRAME_COUNT):
				scene = temporary_path / f"frame-{index:02}.pov"
				png = temporary_path / f"frame-{index:02}.png"
				frame = temporary_path / f"frame-{index:02}.webp"
				write_scene(scene, geometry, DEFAULT_ANGLE + index * 360 / FRAME_COUNT)
				render(scene, png)
				turntable_frame(png, frame)
				frames.append(frame)
			TURNTABLE.parent.mkdir(parents=True, exist_ok=True)
			shutil.copyfile(frames[0], TURNTABLE.with_name("matchstick_default_pose.webp"))
			subprocess.run([
				"img2webp", "-loop", "0", "-d", "150", "-lossy", "-q", "88", "-m", "6", "-exact",
				*map(str, frames), "-o", str(TURNTABLE),
			], check=True)
	print(f"Rendered {sum(map(len, triangles.values()))} triangles from {MODEL.name}")


if __name__ == "__main__":
	main()
