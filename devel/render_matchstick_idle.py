#!/usr/bin/env python3
"""Render a looping idle pose from the joints of the assembled Studio dragon."""

import argparse
import collections
import concurrent.futures
import math
import pathlib
import shutil
import subprocess
import tempfile
import zipfile

from PIL import Image
from PIL import ImageOps
from PIL import ImageSequence

import render_matchstick_model as mascot
import render_track_model as ldraw
import render_matchstick_fall as falling


VIDEO_FPS = 60
LOOP_SECONDS = 12
FRAMES = VIDEO_FPS * LOOP_SECONDS
IDENTITY = (1, 0, 0, 0, 1, 0, 0, 0, 1)
MOVING_PARTS = {"submodel group 4": "Arm", "submodel group 9": "Horn", "5984.dat": "Wing"}
HOME_SIZE = (144, 224)


def world_point(matrix: tuple, offset: tuple, point: tuple) -> tuple:
	return tuple(a + b for a, b in zip(offset, ldraw.multiply(matrix, point)))


def write_rig(work: pathlib.Path) -> pathlib.Path:
	model = work / "model.ldr"
	with zipfile.ZipFile(mascot.MODEL) as archive:
		model.write_text(archive.read("model.ldr").decode("utf-8-sig"))
	_, parts = ldraw.mpd_parts(model)
	# The first authored FILE is the assembled dragon in this Studio MPD.
	root = next(name for name, lines in parts.items() if lines)
	submodels = set(parts)
	mascot.use_curved_cheeks(parts)
	ldraw.part_path = mascot.part_path
	meshes = collections.defaultdict(lambda: collections.defaultdict(list))
	mounts = collections.defaultdict(list)
	origins = {}
	feet = []
	instances = collections.Counter()

	def visit(name: str, matrix: tuple, offset: tuple, color: int, group: str) -> None:
		for line in parts[name]:
			fields = line.split(maxsplit=14)
			if fields[:1] != ["1"]:
				continue
			child = fields[14].lower()
			values = tuple(map(float, fields[2:14]))
			m, o = ldraw.compose(matrix, offset, values[3:], values[:3])
			c = color if fields[1] == "16" else int(fields[1])
			target = group
			if child == "head copy 2_mirrored":
				target = "Head"
			family = MOVING_PARTS.get(child)
			if family:
				target = f"{family}{instances[family]}"
				instances[family] += 1
				origins[target] = o
			if child in submodels:
				visit(child, m, o, c, target)
				continue
			if child == "15456.dat":
				# Sphere centre in the towball plate's own LDraw file.
				mounts["Head"].append((world_point(m, o, (0, 4, -40)), (0, 1, 0)))
			elif child == "87087.dat" and group == "Body":
				mounts["Arm"].append((world_point(m, o, (0, 10, -10)), ldraw.multiply(m, (0, 0, 1))))
			elif child == "20482.dat" and group == "Head":
				mounts["Horn"].append((o, ldraw.multiply(m, (0, 1, 0))))
			elif child == "5984.dat":
				mounts["Wing"].append((o, ldraw.multiply(m, (0, 1, 0))))
			elif child == "27261.dat" and group == "Body":
				feet.append(o)
			data = parts[child] if child in parts else mascot.part_path(child).read_text().splitlines()
			ldraw.expand(data, child, c, m, o, meshes[target], set(), parts)

	visit(root, IDENTITY, (0, 0, 0), 16, "Body")
	if instances != {"Arm": 2, "Horn": 2, "Wing": 2} or len(feet) != 2 or len(mounts["Head"]) != 1:
		raise ValueError("Check the moving assemblies and pivots against the current Studio model.")
	lines = [
		'#include "transforms.inc"',
		f"#declare LoopPhase = 2*pi*(frame_number-1)/{FRAMES};",
		"#declare Beat = 2*LoopPhase;",
		"#declare FlapPhase = 11*LoopPhase + .18*sin(2*LoopPhase);",
		"#declare WingSweep = 18 + 2*sin(LoopPhase+.55);",
	]
	for group, triangles in meshes.items():
		file = work / f"{group}.inc"
		mascot.write_geometry(file, triangles, "")
		lines.extend([f'#include "{file}"', f"#declare {group} = object {{ Matchstick }};"])

	def hinge(group: str, point: tuple, axis: tuple, angle: str) -> str:
		p = ldraw.pov_vector(point)
		return (f"object {{ {group} translate -{p} "
			f"Axis_Rotate_Trans({ldraw.pov_vector(axis)}, {angle}) translate {p} }}")

	# Phase offsets keep small gestures from reaching their extremes together.
	angles = {"Horn": ["4*sin(2*Beat+.4)", "-3.5*sin(2*Beat+.8)"],
		"Wing": ["WingSweep*sin(FlapPhase+.2)", "-WingSweep*sin(FlapPhase+.36)"],
		"Arm": ["4*sin(Beat+.8)", "-4*sin(Beat+1.6)"]}
	moving = {}
	for family, motions in angles.items():
		available = mounts[family].copy()
		if len(available) != 2:
			raise ValueError(f"Expected two {family} mounting points")
		for index, motion in enumerate(motions):
			group = f"{family}{index}"
			mount = min(available, key=lambda item: math.dist(origins[group], item[0]))
			available.remove(mount)
			moving[group] = hinge(group, *mount, motion)
	lines.extend(["#declare HeadWithHorns = union { object { Head }", moving["Horn0"], moving["Horn1"], "}"])
	head = hinge("HeadWithHorns", *mounts["Head"][0], "5*sin(Beat-.65)+1.2*sin(2*Beat+.3)")
	lines.extend(["#declare Dragon = union { object { Body }", head, moving["Wing0"], moving["Wing1"],
		moving["Arm0"], moving["Arm1"], "}"])
	stance = tuple((a + b) / 2 for a, b in zip(*feet))
	lines.extend(["#declare Matchstick = union {", hinge("Dragon", stance, (0, 1, 0), "3*sin(Beat)"),
		"translate <30,.4,35> }"])
	geometry = work / "idle.inc"
	geometry.write_text("\n".join(lines))
	scene = work / "idle.pov"
	mascot.write_scene(scene, geometry, mascot.DEFAULT_ANGLE, 25)
	return scene


def write_home_media(source: pathlib.Path) -> None:
	"""Crop the entire sweep to a shared frame and keep a 12 fps version for the homepage."""
	with Image.open(source) as animation:
		frames = []
		durations = []
		for index, frame in enumerate(ImageSequence.Iterator(animation)):
			frame.load()
			if index % 2 == 0:
				frames.append(frame.convert("RGBA"))
				durations.append(0)
			durations[-1] += frame.info["duration"]

	boxes = [frame.getbbox() for frame in frames]
	left, top, right, bottom = zip(*boxes)
	crop = (min(left) - 4, min(top) - 4, max(right) + 4, max(bottom) + 4)
	miniatures = []
	# At this size eight opacity levels retain soft edges and compress well.
	alpha_levels = [round(round(value * 7 / 255) * 255 / 7) for value in range(256)]
	for frame in frames:
		miniature = Image.new("RGBA", HOME_SIZE)
		figure = ImageOps.contain(frame.crop(crop), HOME_SIZE, Image.Resampling.LANCZOS)
		figure.putalpha(figure.getchannel("A").point(alpha_levels))
		origin = tuple((extent - used) // 2 for extent, used in zip(HOME_SIZE, figure.size))
		miniature.paste(figure, origin)
		miniatures.append(miniature)

	with tempfile.TemporaryDirectory(dir=mascot.ROOT) as directory:
		still = pathlib.Path(directory) / "matchstick_home_still.webp"
		loop = still.with_name("matchstick_home.webp")
		miniatures[0].save(still, quality=83, method=6)
		miniatures[0].save(
			loop, save_all=True, append_images=miniatures[1:], duration=durations,
			loop=0, quality=68, method=6, minimize_size=True, allow_mixed=True,
		)
		still.replace(source.with_name(still.name))
		loop.replace(source.with_name(loop.name))


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--home-only", action="store_true", help="crop the existing idle WebP for the homepage")
	args = parser.parse_args()
	idle_webp = mascot.TURNTABLE.with_name("matchstick_idle.webp")
	if args.home_only:
		write_home_media(idle_webp)
		return
	with tempfile.TemporaryDirectory() as directory:
		work = pathlib.Path(directory)
		scene = write_rig(work)
		with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
			jobs = [pool.submit(falling.render_range, scene, FRAMES, n, min(n + 23, FRAMES))
				for n in range(1, FRAMES + 1, 24)]
			for job in jobs:
				job.result()
		for image in sorted(work.glob("frame*.png")):
			mascot.tone_map(image)
		# The video uses the page's warm backdrop; the downloadable WebP keeps its alpha.
		subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(VIDEO_FPS), "-start_number", "1",
			"-i", str(work / "frame%03d.png"), "-filter_complex",
			f"color=c=0xf6f3ec:s=600x600:r={VIDEO_FPS}[bg];[bg][0:v]overlay=shortest=1[video]",
			"-map", "[video]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
			"-movflags", "+faststart", str(work / "idle.mp4"), "-map", "0:v", "-vf", "fps=24",
			"-c:v", "libwebp_anim", "-quality", "88", "-loop", "0", str(work / "idle.webp")], check=True)
		for suffix in ("mp4", "webp"):
			shutil.copyfile(work / f"idle.{suffix}", mascot.TURNTABLE.with_name(f"matchstick_idle.{suffix}"))
	write_home_media(idle_webp)


if __name__ == "__main__":
	main()
