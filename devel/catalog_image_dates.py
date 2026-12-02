#!/usr/bin/env python3
"""Catalog embedded image dates in a private CSV using ExifTool."""

# Standard Library
import os
import re
import csv
import json
import shutil
import argparse
import datetime
import pathlib
import tempfile
import itertools
import subprocess

DEFAULT_ROOT = pathlib.Path("LOCAL_ONLY")
DEFAULT_OUTPUT = DEFAULT_ROOT / "niltc" / "catalog" / "image_dates.csv"
IMAGE_EXTENSIONS = frozenset("""
	3fr apng arw avif bmp bpg cr2 cr3 crw dcr dng erf exr fff flif gif gpr
	hdr heic heif hif ico iiq j2c j2k jfif jng jp2 jpe jpeg jpf jpg jpx jxl
	jxr k25 kdc mef mng mos mpo mrw nef nrw orf ori pbm pcx pef pfm pgm png
	pnm ppm psb psd raf raw rw2 rwl sr2 srf srw svg svgz tga tif tiff webp x3f xcf
""".split())
DOWNLOAD_EXTENSIONS = {"", "bin", "body"}
CAPTURE_TAGS = {
	"datetime_original": "ExifIFD:DateTimeOriginal",
	"offset_time_original": "ExifIFD:OffsetTimeOriginal",
	"subsec_time_original": "ExifIFD:SubSecTimeOriginal",
	"xmp_datetime_original": "XMP-exif:DateTimeOriginal",
	"xmp_date_created": "XMP-photoshop:DateCreated",
	"iptc_date_created": "IPTC:DateCreated",
	"iptc_time_created": "IPTC:TimeCreated",
}
CREATION_TAGS = (
	"ExifIFD:CreateDate", "XMP-exif:CreateDate", "XMP-xmp:CreateDate",
	"Keys:CreationDate", "QuickTime:CreateDate", "PNG:CreationTime",
)
CSV_FIELDS = (
	"path", "image_type", "captured_at", "capture_basis", *CAPTURE_TAGS,
	"embedded_created_at", "creation_basis", "creation_raw", "filename_date",
	"metadata_error", "metadata_warning",
)
OFFSET = r"Z|[+-](?:[01]\d|2[0-3]):?[0-5]\d"
TIMESTAMP = re.compile(
	r"(?P<date>\d{4}[:-]\d{2}[:-]\d{2})"
	r"(?:[ T](?P<time>\d{2}:\d{2}(?::\d{2})?)(?P<fraction>\.\d+)?"
	rf"\s*(?P<offset>{OFFSET})?)?",
	re.ASCII,
)
FILENAME_DATE = re.compile(
	r"(?<!\d)((?:19|20)\d{2})([-_]?)(\d{2})\2(\d{2})(?!\d)",
	re.ASCII,
)


def parse_args() -> argparse.Namespace:
	"""Parse paths for the private archive and its catalog."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("-r", "--root", dest="root", type=pathlib.Path, default=DEFAULT_ROOT,
		help="image directory to scan recursively (default: LOCAL_ONLY)")
	parser.add_argument("-o", "--output", dest="output", type=pathlib.Path,
		default=DEFAULT_OUTPUT, help=f"CSV path (default: {DEFAULT_OUTPUT})")
	return parser.parse_args()


def scan_error(error: OSError) -> None:
	"""Abort an incomplete directory walk before replacing the old catalog."""
	raise error


def candidate_paths(root: pathlib.Path) -> list[str]:
	"""Find named image formats and generic downloads without following symlinks."""
	paths = []
	for directory, _, names in root.walk(on_error=scan_error):
		for name in names:
			path = directory / name
			extension = path.suffix.lower().removeprefix(".")
			if extension in IMAGE_EXTENSIONS or extension in DOWNLOAD_EXTENSIONS:
				if not path.is_symlink() and path.is_file():
					paths.append(path.relative_to(root).as_posix())
	paths.sort()
	return paths


def read_metadata(exiftool: str, root: pathlib.Path, paths: tuple[str, ...]) -> dict[str, dict]:
	"""Read only file type, date fields, and diagnostics from one bounded batch."""
	command = [
		exiftool, "-config", "", "-q", "-j", "-G1", "-charset", "filename=UTF8",
		"-File:FileType", "-File:MIMEType", "-Warning", "-Error", "-DateTimeOriginal",
		*(f"-{tag}" for tag in CAPTURE_TAGS.values() if not tag.endswith(":DateTimeOriginal")),
		*(f"-{tag}" for tag in CREATION_TAGS),
		"--", *(f"./{path}" for path in paths),
	]
	result = subprocess.run(command, cwd=root, capture_output=True, encoding="utf-8")
	# ExifTool returns 1 when a batch contains unreadable files.
	if result.returncode not in (0, 1):
		raise RuntimeError(f"ExifTool failed ({result.returncode}): {result.stderr.strip()}")
	records = json.loads(result.stdout) if result.stdout else []
	by_path = {record["SourceFile"].removeprefix("./"): record for record in records}
	return by_path


def timestamp(value: str, offset: str = "", subsec: str = "") -> str:
	"""Normalize an image date while preserving its precision and explicit offset."""
	match = TIMESTAMP.fullmatch(value.strip())
	if match is None:
		return ""
	normalized = match["date"].replace(":", "-")
	if match["time"]:
		fraction = match["fraction"] or (f".{subsec}" if subsec else "")
		zone = match["offset"] or offset
		if len(zone) == 5:
			zone = f"{zone[:3]}:{zone[3:]}"
		normalized += f"T{match['time']}{fraction}{zone}"
	try:
		datetime.datetime.fromisoformat(normalized)
	except ValueError:
		return ""
	return normalized


def filename_date(path: str) -> str:
	"""Return an unambiguous calendar date visible in the basename, if any."""
	dates = set()
	for match in FILENAME_DATE.finditer(pathlib.Path(path).stem):
		candidate = timestamp(f"{match[1]}-{match[3]}-{match[4]}")
		if candidate:
			dates.add(candidate)
	if len(dates) == 1:
		return dates.pop()
	return ""


def image_row(path: str, metadata: dict) -> dict[str, str]:
	"""Keep capture timestamps and weaker date evidence in separate columns."""
	row = dict.fromkeys(CSV_FIELDS, "")
	row["path"] = path
	row["image_type"] = str(metadata.get("File:FileType", ""))
	row["filename_date"] = filename_date(path)
	row["metadata_error"] = str(metadata.get("ExifTool:Error", ""))
	if not metadata:
		row["metadata_error"] = "ExifTool returned no record for this file"
	elif not row["metadata_error"] and not str(metadata.get("File:MIMEType", "")).startswith("image/"):
		row["metadata_error"] = "ExifTool did not recognize this file as an image"
	warning = str(metadata.get("ExifTool:Warning", ""))
	warnings = [warning] if warning else []

	for field, tag in CAPTURE_TAGS.items():
		row[field] = str(metadata.get(tag, ""))
	offset = row["offset_time_original"].strip()
	if offset and re.fullmatch(OFFSET, offset, re.ASCII) is None:
		warnings.append("Invalid ExifIFD:OffsetTimeOriginal")
		offset = ""
	subsec = row["subsec_time_original"].strip()
	if subsec and re.fullmatch(r"[0-9]+", subsec) is None:
		warnings.append("Invalid ExifIFD:SubSecTimeOriginal")
		subsec = ""
	iptc_date_time = f"{row['iptc_date_created']} {row['iptc_time_created']}".strip()
	candidates = (
		(CAPTURE_TAGS["datetime_original"], row["datetime_original"], offset, subsec),
		(CAPTURE_TAGS["xmp_datetime_original"], row["xmp_datetime_original"], "", ""),
		(CAPTURE_TAGS["xmp_date_created"], row["xmp_date_created"], "", ""),
		(CAPTURE_TAGS["iptc_date_created"], iptc_date_time, "", ""),
	)
	for tag, value, tag_offset, tag_subsec in candidates:
		if not value:
			continue
		normalized = timestamp(value, tag_offset, tag_subsec)
		if not normalized:
			warnings.append(f"Unrecognized date in {tag}")
		elif not row["captured_at"]:
			row["captured_at"] = normalized
			row["capture_basis"] = tag

	for tag in CREATION_TAGS:
		value = str(metadata.get(tag, ""))
		if value:
			row["creation_raw"] = value
			row["creation_basis"] = tag
			row["embedded_created_at"] = timestamp(value)
			if not row["embedded_created_at"]:
				warnings.append(f"Unrecognized date in {tag}")
			break

	row["metadata_warning"] = " | ".join(warnings)
	return row


def main() -> None:
	"""Scan the archive and replace the CSV only after a complete write."""
	args = parse_args()
	exiftool = shutil.which("exiftool")
	if exiftool is None:
		raise SystemExit("This script needs ExifTool (exiftool on PATH).")
	root = args.root.resolve()
	if not root.is_dir():
		raise SystemExit(f"Image directory does not exist: {root}")
	output = args.output.absolute()
	if output.suffix.lower() != ".csv":
		raise SystemExit("Use a .csv extension for the catalog output.")
	paths = candidate_paths(root)
	output.parent.mkdir(parents=True, exist_ok=True)
	total = captured = creation_only = filename_only = errors = warnings = 0
	with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
		temporary_output = pathlib.Path(temporary) / "catalog.csv"
		with temporary_output.open("w", encoding="utf-8", newline="") as catalog:
			os.chmod(temporary_output, 0o600)
			writer = csv.DictWriter(catalog, fieldnames=CSV_FIELDS)
			writer.writeheader()
			for batch in itertools.batched(paths, 128):
				metadata = read_metadata(exiftool, root, batch)
				for path in batch:
					file_metadata = metadata.get(path, {})
					extension = pathlib.PurePath(path).suffix.lower().removeprefix(".")
					if extension in DOWNLOAD_EXTENSIONS:
						if not str(file_metadata.get("File:MIMEType", "")).startswith("image/"):
							continue
					row = image_row(path, file_metadata)
					writer.writerow(row)
					total += 1
					if row["captured_at"]:
						captured += 1
					elif row["creation_raw"]:
						creation_only += 1
					elif row["filename_date"]:
						filename_only += 1
					errors += bool(row["metadata_error"])
					warnings += bool(row["metadata_warning"])
		temporary_output.replace(output)

	undated = total - captured - creation_only - filename_only
	print(f"Wrote {total:,} image rows to {output}")
	print(f"Capture date {captured:,}, creation only {creation_only:,}, "
		f"filename only {filename_only:,}, undated {undated:,}")
	print(f"Metadata errors {errors:,}, metadata warnings {warnings:,}")


if __name__ == "__main__":
	main()
