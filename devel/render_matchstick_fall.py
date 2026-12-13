#!/usr/bin/env python3
"""Animate the flat Studio model's authored steps on a slowly rotating turntable."""

import argparse
import collections
import concurrent.futures
import pathlib
import shutil
import subprocess
import tempfile
import zipfile

from PIL import Image, ImageDraw, ImageFont

import render_matchstick_model as mascot
import render_track_model as ldraw


MODEL = mascot.MODEL.with_name("Dragon_Mascot_Copy.io")
SIZE = 600
FRAME_RATES = {"mp4": 60, "webp": 24}
STEP_SECONDS = 0.625
FINAL_HOLD_SECONDS = 1.25


def brick_geometry(work: pathlib.Path) -> list[list[pathlib.Path]]:
	"""Keep file order within each nonempty Studio step, including repeated bricks."""
	with zipfile.ZipFile(MODEL) as archive:
		lines = archive.read("model.ldr").decode("utf-8-sig").splitlines()
	if sum(line.startswith("0 FILE ") for line in lines) != 1:
		raise ValueError("Expected a Studio model with a single flat part list.")
	parts = {}
	mascot.use_curved_cheeks(parts)
	ldraw.part_path = mascot.part_path
	steps = []
	step = []
	count = 0
	for line in lines:
		if line.strip() == "0 STEP" and step:
			steps.append(step)
			step = []
		fields = line.split(maxsplit=14)
		if fields[:1] != ["1"]:
			continue
		name = fields[14].lower()
		transform = tuple(float(value) for value in fields[2:14])
		triangles = collections.defaultdict(list)
		mesh = parts[name] if name in parts else mascot.part_path(name).read_text().splitlines()
		ldraw.expand(mesh, name, int(fields[1]), transform[3:], transform[:3], triangles, set(), parts)
		file = work / f"brick_{count}.inc"
		mascot.write_geometry(file, triangles)
		step.append(file)
		count += 1
	if step:
		steps.append(step)
	if count != 151 or not steps:
		raise ValueError(f"Expected 151 Matchstick bricks, found {count}.")
	return steps


def write_sequence(work: pathlib.Path, steps: list[list[pathlib.Path]], fps: int) -> pathlib.Path:
	"""Translate incoming pieces in world space so the whole scene shares depth and lighting."""
	geometry = work / "sequence.inc"
	lines = [f"#declare Seconds = (frame_number-1)/{fps};", "#declare Assembly = union {"]
	for index, step in enumerate(steps):
		start = index * STEP_SECONDS
		lines.append(f"#if (Seconds >= {start})")
		for order, brick in enumerate(step):
			# Stagger partners by up to an eighth of a second, then leave a seated frame before the next step.
			delay = 0.125 * order / max(1, len(step) - 1)
			lines.extend([
				f'#include "{brick}"',
				f"#local T = min(1,max(0,(Seconds-{start}-{delay:.9f})/0.375));",
				"object { Matchstick translate y*(340*(1-T*T)) }",
			])
		lines.append("#end")
	lines.extend(["}", "#declare Matchstick = object { Assembly };"])
	geometry.write_text("\n".join(lines))
	scene = work / "build.pov"
	frames = round(len(steps) * STEP_SECONDS * fps)
	# Rotate about Matchstick's vertical axis, returning to the selected three-quarter view.
	angle = f"({mascot.DEFAULT_ANGLE}+720*(frame_number-1)/{frames - 1})"
	mascot.write_scene(scene, geometry, angle, 26)
	return scene


def render_range(scene: pathlib.Path, frames: int, first: int, last: int) -> None:
	subprocess.run(["povray", f"+I{scene}", f"+O{scene.parent}/frame.png", f"+W{SIZE}", f"+H{SIZE}",
		"+FN16", "+UA", "File_Gamma=1", "+A0.2", "+R3", "+Q9", "-D", "+WT4",
		"+KFI1", f"+KFF{frames}", f"+SF{first}", f"+EF{last}"], check=True)


def encode(work: pathlib.Path, steps: int, fmt: str, fps: int) -> None:
	frames = round(steps * STEP_SECONDS * fps)
	font = ImageFont.truetype("Helvetica.ttc", 20)
	output = work / f"build.{fmt}"
	if fmt == "mp4":
		options = ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
	else:
		options = ["-c:v", "libwebp_anim", "-quality", "85", "-loop", "0"]
	command = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
		"-s", f"{SIZE}x{SIZE}", "-r", str(fps), "-i", "-", "-an", *options, str(output)]
	with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
		for index in range(frames):
			image = work / f"frame{index + 1:0{len(str(frames))}d}.png"
			mascot.tone_map(image)
			with Image.open(image) as layer:
				card = Image.new("RGB", (SIZE, SIZE), "#f6f3ec")
				card.paste(layer, mask=layer.getchannel("A"))
			draw = ImageDraw.Draw(card)
			draw.rounded_rectangle((12, SIZE - 41, 169, SIZE - 10), radius=12, fill="#193449")
			step = int(index // (STEP_SECONDS * fps)) + 1
			draw.text((24, SIZE - 38), f"Step {step} of {steps}", fill="white", font=font)
			encoder.stdin.write(card.tobytes())
		for _ in range(round(FINAL_HOLD_SECONDS * fps)):
			encoder.stdin.write(card.tobytes())
		encoder.stdin.close()
		if encoder.wait():
			raise RuntimeError("Failed to encode Matchstick build")
	shutil.copyfile(output, mascot.TURNTABLE.with_name(f"matchstick_fall.{fmt}"))


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--format", choices=FRAME_RATES, help="render only this output format")
	args = parser.parse_args()
	with tempfile.TemporaryDirectory() as directory:
		work = pathlib.Path(directory)
		steps = brick_geometry(work)
		for fmt in ([args.format] if args.format else FRAME_RATES):
			fps = FRAME_RATES[fmt]
			scene = write_sequence(work, steps, fps)
			frames = round(len(steps) * STEP_SECONDS * fps)
			# Each renderer owns a disjoint range of numbered PNGs.
			with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
				jobs = [pool.submit(render_range, scene, frames, start, min(start + 24, frames))
					for start in range(1, frames + 1, 25)]
				for job in jobs:
					job.result()
			encode(work, len(steps), fmt, fps)


if __name__ == "__main__":
	main()
