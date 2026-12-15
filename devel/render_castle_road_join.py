#!/usr/bin/env python3
"""Render the Castle Collab road-submodule join from its editable LDraw model."""

import collections
import pathlib
import subprocess
import tempfile

import render_track_model


MODEL = pathlib.Path("site_src/assets/models/castle_road_join.ldr")
OUTPUT = pathlib.Path("site_src/assets/images/standards/castle_road_join.webp")
IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)


def main() -> None:
	"""Expand the model and use a wider camera for its exploded two-module view."""
	triangles: dict[int, list[tuple[tuple[float, float, float], ...]]] = collections.defaultdict(list)
	main_part, local_parts = render_track_model.mpd_parts(MODEL)
	render_track_model.expand(
		local_parts[main_part], main_part, 16, IDENTITY, (0.0, 0.0, 0.0), triangles, set(), local_parts,
	)
	with tempfile.TemporaryDirectory() as temporary:
		temporary_path = pathlib.Path(temporary)
		scene = temporary_path / "castle_road_join.pov"
		png = temporary_path / "castle_road_join.png"
		camera = (
			"camera { orthographic location <280, 665, -1740> right x*1100 up y*640 "
			"look_at <0, 66, 0> }"
		)
		render_track_model.write_scene(scene, triangles, camera)
		subprocess.run(
			[
				"povray", f"+I{scene}", f"+O{png}", "+W1600", "+H931", "+FN", "+UA",
				"+A0.2", "+R3", "+Q9", "-D",
			],
			check=True,
		)
		OUTPUT.parent.mkdir(parents=True, exist_ok=True)
		subprocess.run(["cwebp", "-quiet", "-q", "90", str(png), "-o", str(OUTPUT)], check=True)


if __name__ == "__main__":
	main()
