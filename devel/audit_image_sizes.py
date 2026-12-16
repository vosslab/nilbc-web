#!/usr/bin/env python3
"""List the pixel dimensions of the site's image assets."""

import argparse
import csv
import json
import math
import pathlib
import re
import sys

import lxml.etree
import PIL.Image


IMAGE_ROOT = pathlib.Path(__file__).resolve().parents[1] / "site_src/assets/images"
FIELDS = (
	"path", "format", "width_px", "height_px", "longest_edge_px",
	"viewbox_width", "viewbox_height", "error",
)
PIXEL_LENGTH = re.compile(r"[+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?(?:px)?")


def pixel_length(value: str | None) -> int | float | None:
	"""Read an explicit SVG size in pixels, leaving responsive dimensions blank."""
	if value is None or not PIXEL_LENGTH.fullmatch(value.strip()):
		return None
	number = float(value.strip().removesuffix("px"))
	if not math.isfinite(number):
		raise ValueError("Non-finite SVG dimension")
	if number.is_integer():
		number = int(number)
	return number


def svg_sizes(path: pathlib.Path) -> tuple:
	"""Read pixels and viewBox units separately without rendering the SVG."""
	parser = lxml.etree.XMLParser(resolve_entities=False, no_network=True)
	root = lxml.etree.parse(str(path), parser).getroot()
	if lxml.etree.QName(root).localname != "svg":
		raise ValueError("Expected an SVG root element")
	width = pixel_length(root.get("width"))
	height = pixel_length(root.get("height"))
	viewbox_width = viewbox_height = None
	viewbox = root.get("viewBox")
	if viewbox is not None:
		x, y, viewbox_width, viewbox_height = map(float, re.split(r"[\s,]+", viewbox.strip()))
		if not all(math.isfinite(value) for value in (x, y, viewbox_width, viewbox_height)):
			raise ValueError("Non-finite SVG viewBox")
	return width, height, viewbox_width, viewbox_height


def read_sizes(path: pathlib.Path) -> tuple:
	"""Read a header without loading raster pixel data."""
	if path.suffix.lower() == ".svg":
		width, height, viewbox_width, viewbox_height = svg_sizes(path)
		return "SVG", width, height, viewbox_width, viewbox_height
	with PIL.Image.open(path) as image:
		return image.format, image.width, image.height, None, None


def image_sizes(path: pathlib.Path, image_root: pathlib.Path) -> dict:
	"""Measure one asset and retain its path if its header cannot be read."""
	row = dict.fromkeys(FIELDS)
	row["path"] = path.relative_to(image_root).as_posix()
	try:
		image_format, width, height, viewbox_width, viewbox_height = read_sizes(path)
	except (OSError, ValueError, lxml.etree.XMLSyntaxError, PIL.Image.DecompressionBombError) as error:
		row.update(format=path.suffix[1:].upper(), error=str(error))
		return row
	row.update(format=image_format, width_px=width, height_px=height,
		viewbox_width=viewbox_width, viewbox_height=viewbox_height)
	if width is not None and height is not None:
		row["longest_edge_px"] = max(width, height)
	return row


def walk_error(error: OSError) -> None:
	"""Surface an incomplete directory walk."""
	raise error


def audit(image_root: pathlib.Path) -> list[dict]:
	"""Scan every image asset in path order."""
	suffixes = PIL.Image.registered_extensions().keys() | {".svg"}
	paths = sorted(
		folder / name
		for folder, _, names in image_root.walk(on_error=walk_error)
		for name in names
		if pathlib.Path(name).suffix.lower() in suffixes
	)
	rows = [image_sizes(path, image_root) for path in paths]
	return rows


def main() -> int:
	"""Write the audit to stdout and report unreadable images via exit status."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--json", action="store_true", help="write JSON instead of a tab-separated table")
	args = parser.parse_args()
	rows = audit(IMAGE_ROOT)
	if args.json:
		print(json.dumps(rows, indent=2))
	else:
		writer = csv.DictWriter(sys.stdout, FIELDS, delimiter="\t", lineterminator="\n")
		writer.writeheader()
		writer.writerows(rows)
	return int(any(row["error"] is not None for row in rows))


if __name__ == "__main__":
	raise SystemExit(main())
