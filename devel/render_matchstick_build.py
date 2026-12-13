#!/usr/bin/env python3
"""Render the 42-step Matchstick booklet and its nested callouts from local Studio data."""

import bisect
import collections
import collections.abc
import pathlib
import subprocess
import tempfile
import zipfile

import lxml.etree
from PIL import Image, ImageDraw, ImageFont

import render_matchstick_model as mascot
import render_track_model as ldraw


def reference(line: str) -> str:
	return line.split(maxsplit=14)[14].lower()


def grouped_parts(parts: dict[str, list[str]]) -> dict[str, list[list[str]]]:
	groups = {}
	for name, lines in parts.items():
		steps = [[]]
		for line in lines:
			if line == "0 STEP":
				steps.append([])
			elif line.startswith("1 "):
				steps[-1].append(line)
		groups[name] = [step for step in steps if step]
	return groups


def sequence(
	groups: dict[str, list[list[str]]], name: str, path: tuple = (), copies: int = 1,
) -> collections.abc.Iterator[tuple]:
	"""Build a child once, then install every authored instance in its parent."""
	lines = []
	for step in groups[name]:
		children = [reference(line) for line in step]
		for child in dict.fromkeys(children):
			if child in groups:
				placement = step[children.index(child)]
				yield from sequence(groups, child, (*path, (name, placement)), children.count(child))
		lines.extend(step)
		yield name, path, lines.copy(), copies


def phase(step: int) -> str:
	for end, label in [(12, "Feet and tail"), (18, "Body and wings"), (30, "Head"),
		(38, "Eyes and snout"), (42, "Horns and final assembly")]:
		if step <= end:
			return label
	raise ValueError(step)


def head_attachment_preview(lines: list[str], instructions: lxml.etree._Element, index: int) -> list[str]:
	"""Show the head above its socket as in the booklet's penultimate illustration."""
	hint = instructions.find(f".//Slot/Step[@SerializedIndex='{index}']/BufferExchange/BufferExchangeItemData")
	offset = [float(value) for value in hint.find("Displacement").attrib["displacement"].split()]
	result = []
	for line in lines:
		if reference(line) == hint.attrib["targetPartName"].lower():
			fields = line.split(maxsplit=14)
			for axis, delta in enumerate(offset, start=2):
				fields[axis] = str(float(fields[axis]) + delta)
			line = " ".join(fields)
		result.append(line)
	return result


def render_frames(work: pathlib.Path) -> tuple[list[Image.Image], list[int]]:
	with zipfile.ZipFile(mascot.MODEL) as archive:
		model = work / "dragon.ldr"
		model.write_bytes(archive.read("model.ldr"))
		parser = lxml.etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
		instructions = lxml.etree.fromstring(archive.read("model.ins"), parser)
	root, parts = ldraw.mpd_parts(model)
	events = list(sequence(grouped_parts(parts), root))
	numbered = [int(step.attrib["SerializedIndex"]) for step in instructions.findall(".//Slot/Step")]
	# Studio stores an extra finished-model preview after the last numbered step.
	if numbered.pop() != len(events) or len(numbered) != 42:
		raise ValueError("The Studio sequence and the 42-step booklet no longer match.")
	mascot.use_curved_cheeks(parts)
	ldraw.part_path = mascot.part_path
	mascot.SIZE = 680
	placements = {}
	frames = []
	# Work backwards to fit each subassembly's camera to its completed dimensions.
	for index in reversed(range(len(events))):
		name, path, lines, copies = events[index]
		local = dict(parts)
		for parent, line in path:
			local[parent] = [line]
		local[name] = head_attachment_preview(lines, instructions, index) if index == numbered[-2] else lines
		triangles = collections.defaultdict(list)
		ldraw.expand(local[root], root, 16, (1, 0, 0, 0, 1, 0, 0, 0, 1), (0, 0, 0), triangles, set(), local)
		if name not in placements:
			axes = zip(*(v for faces in triangles.values() for face in faces for v in face))
			bounds = [(min(axis), max(axis)) for axis in axes]
			center = tuple(-(lo + hi) / 2 for lo, hi in bounds)
			scale = 255 / max(hi - lo for lo, hi in bounds)
			placements[name] = f"translate {ldraw.pov_vector(center)} scale {scale:.6f}"
		geometry = work / "frame.inc"
		scene = work / "frame.pov"
		png = work / "frame.png"
		mascot.write_geometry(geometry, triangles, placements[name])
		mascot.write_scene(scene, geometry, mascot.DEFAULT_ANGLE)
		mascot.render(scene, png)
		image = Image.open(png).convert("RGBA")
		box = image.getbbox()
		if not box or min(box[:2]) == 0 or max(box[2:]) == mascot.SIZE:
			raise ValueError(f"Check framing of event {index}: {box}")
		step = bisect.bisect_left(numbered, index) + 1
		label = f"Step {step} of 42"
		if index != numbered[step - 1]:
			label += "   /   Subassembly"
			if copies > 1:
				label += f"   /   {copies}\u00d7"
		card = Image.new("RGB", (600, 600), "#f6f3ec")
		art = image.resize((502, 502), Image.Resampling.LANCZOS)
		card.paste(art, (49, 0), art)
		draw = ImageDraw.Draw(card)
		draw.rectangle((0, 502, 600, 600), fill="#193449")
		font = ImageFont.truetype("Helvetica.ttc", 24)
		draw.text((24, 512), label, font=font, fill="#d4e6ef")
		draw.text((24, 546), phase(step), font=ImageFont.truetype("Helvetica.ttc", 32), fill="white")
		draw.rectangle((0, 595, round(600 * step / 42), 599), fill="#fbc14b")
		frames.append(card)
	return frames[::-1], numbered


def main() -> None:
	with tempfile.TemporaryDirectory() as directory:
		work = pathlib.Path(directory)
		frames, numbered = render_frames(work)
		# Hold assembly joins longer so both copies and their attachment points can be seen.
		times = [1500 if i in numbered and i - 1 not in numbered else 1000 for i in range(len(frames))]
		times[-1] = 3600
		destination = mascot.ROOT / "LOCAL_ONLY" / "matchstick" / "matchstick_build.webp"
		destination.parent.mkdir(parents=True, exist_ok=True)
		frames[0].save(destination, save_all=True, append_images=frames[1:], duration=times, loop=0, quality=90)
		# The page uses native video controls for pausing, seeking, and replaying.
		with subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo",
			"-pix_fmt", "rgb24", "-s", "600x600", "-r", "10", "-i", "-", "-an",
			"-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
			str(destination.with_suffix(".mp4"))], stdin=subprocess.PIPE) as encoder:
			for frame, duration in zip(frames, times):
				data = frame.tobytes()
				for _ in range(duration // 100):
					encoder.stdin.write(data)
			encoder.stdin.close()
			if encoder.wait():
				raise RuntimeError("Video encoding failed")


if __name__ == "__main__":
	main()
