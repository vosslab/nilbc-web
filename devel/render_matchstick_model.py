#!/usr/bin/env python3
"""Render Matchstick from the private Studio model as transparent WebP artwork.

The Studio ``.io`` source remains outside the public site tree.  This helper reads its
embedded LDraw model, uses Studio's parts library, renders a portrait and a sixty-frame
turntable with POV-Ray, then encodes them as WebP.
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import subprocess
import tempfile
import zipfile

import render_track_model as ldraw


ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "matchstick" / "Dragon_Mascot.io"
PORTRAIT = ROOT / "site_src" / "assets" / "images" / "brand" / "matchstick_portrait.webp"
TURNTABLE = ROOT / "site_src" / "assets" / "images" / "brand" / "matchstick_turntable.webp"
FRAME_COUNT = 60
SIZE = 560
PORTRAIT_CROP = (158, 50, 262, 485)
TURNTABLE_CROP = (130, 102, 302, 376)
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


def model_triangles() -> dict[int, list[tuple[tuple[float, float, float], ...]]]:
	"""Expand the LDraw model embedded in the supplied Studio archive."""
	with tempfile.TemporaryDirectory() as temporary:
		model = pathlib.Path(temporary) / "dragon.ldr"
		with zipfile.ZipFile(MODEL) as archive:
			model.write_bytes(archive.read("model.ldr"))
		main_part, local_parts = ldraw.mpd_parts(model)
		triangles: dict[int, list[tuple[tuple[float, float, float], ...]]] = collections.defaultdict(list)
		identity = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
		original_part_path = ldraw.part_path
		ldraw.part_path = part_path
		try:
			ldraw.expand(local_parts[main_part], main_part, 16, identity, (0.0, 0.0, 0.0), triangles, set(), local_parts)
		finally:
			ldraw.part_path = original_part_path
	return triangles


def write_geometry(
	geometry: pathlib.Path,
	triangles: dict[int, list[tuple[tuple[float, float, float], ...]]],
) -> None:
	"""Write the model meshes once for every portrait and turntable frame."""
	colors = ldraw.colour_map()
	lines = ['#declare Matchstick = union {']
	for color, faces in triangles.items():
		value = colors.get(color, "#a0a5a9")
		rgb = tuple(int(value[index:index + 2], 16) / 255 for index in (1, 3, 5))
		lines.append('mesh {')
		for face in faces:
			points = ", ".join(ldraw.pov_vector(point) for point in face)
			lines.append(f'  triangle {{ {points} }}')
		lines.append(
			f'  texture {{ pigment {{ color srgb <{rgb[0]:.3f}, {rgb[1]:.3f}, {rgb[2]:.3f}> }} '
			'finish { ambient .42 diffuse .70 phong .22 phong_size 70 } }'
		)
		lines.append('}')
	# Center the LDraw bounds x=-30, y=-.4, z=-35 in POV coordinates before applying a view angle.
	lines.extend(('translate <30, .4, 35>', '}'))
	geometry.write_text("\n".join(lines) + "\n")


def write_scene(
	scene: pathlib.Path, geometry: pathlib.Path, angle: float, field_of_view: float = 32,
) -> None:
	"""Write one transparent scene that includes the centered shared model geometry."""
	scene.write_text("\n".join((
		'#version 3.7;',
		'global_settings { assumed_gamma 1.0 ambient_light rgb 1 }',
		'background { color rgbt <1, 1, 1, 1> }',
		f'camera {{ location <350, 100, -690> look_at <0, 0, 0> right x*1 up y angle {field_of_view} }}',
		'light_source { <-360, 560, -520> color rgb <0.92, 0.91, 0.88> '
		'area_light <230, 0, 0>, <0, 230, 0>, 6, 6 adaptive 1 }',
		'light_source { <390, 260, -320> color rgb <0.46, 0.61, 0.78> }',
		'light_source { <0, 80, 500> color rgb <0.28, 0.32, 0.4> shadowless }',
		f'#include "{geometry}"',
		f'object {{ Matchstick rotate y*{angle:.3f} }}',
	)) + "\n")


def render(scene: pathlib.Path, output: pathlib.Path) -> None:
	"""Render one square transparent PNG."""
	subprocess.run([
		"povray", f"+I{scene}", f"+O{output}", f"+W{SIZE}", f"+H{SIZE}", "+FN", "+UA",
		"+A0.2", "+R3", "+Q9", "-D",
	], check=True)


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
	arguments = parser.parse_args()
	render_portrait = arguments.portrait or not arguments.turntable
	render_turntable = arguments.turntable or not arguments.portrait
	triangles = model_triangles()
	with tempfile.TemporaryDirectory() as temporary:
		temporary_path = pathlib.Path(temporary)
		geometry = temporary_path / "matchstick.inc"
		write_geometry(geometry, triangles)
		if render_portrait:
			scene = temporary_path / "portrait.pov"
			png = temporary_path / "portrait.png"
			write_scene(scene, geometry, 243, 24)
			render(scene, png)
			webp(png, PORTRAIT)
		if render_turntable:
			frames = []
			for index in range(FRAME_COUNT):
				scene = temporary_path / f"frame-{index:02}.pov"
				png = temporary_path / f"frame-{index:02}.png"
				frame = temporary_path / f"frame-{index:02}.webp"
				write_scene(scene, geometry, 243 + index * 360 / FRAME_COUNT)
				render(scene, png)
				turntable_frame(png, frame)
				frames.append(frame)
			TURNTABLE.parent.mkdir(parents=True, exist_ok=True)
			subprocess.run([
				"img2webp", "-loop", "0", "-d", "100", "-lossy", "-q", "88", "-m", "6", "-exact",
				*map(str, frames), "-o", str(TURNTABLE),
			], check=True)
	print(f"Rendered {sum(map(len, triangles.values()))} triangles from {MODEL.name}")


if __name__ == "__main__":
	main()
