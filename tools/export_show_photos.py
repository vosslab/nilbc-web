#!/usr/bin/env python3
"""Copy local Apple Photos originals into folders by show date."""

import re
import csv
import sys
import json
import shutil
import typing
import pathlib
import argparse
import datetime
import tempfile
import zoneinfo
import subprocess

import yaml


def read_csv_shows(handle: typing.TextIO) -> list[dict]:
	"""Read explicit dates or resolve a one-column CSV against the show calendar."""
	rows = csv.reader(handle)
	first = next(rows, [])
	if len(first) != 1:
		handle.seek(0)
		reader = csv.DictReader(handle)
		if set(reader.fieldnames or ()) != {"village", "year", "start-date", "end-date"}:
			return list(reader)
		records = []
		for row in reader:
			village = re.sub(r"[^a-z0-9]+", "_", (row["village"] or "").lower()).strip("_")
			if not village:
				raise ValueError(f"CSV line {reader.line_num}: enter a village name")
			year = (row["year"] or "").strip()
			start = f"{year}-{(row['start-date'] or '').strip()}"
			end = f"{year}-{(row['end-date'] or '').strip()}"
			records.append({"id": f"{start}-{village}", "start_date": start, "end_date": end})
		return records

	selected = [] if first[0].strip() == "id" else [first]
	selected.extend(row for row in rows if row)
	if any(len(row) != 1 for row in selected):
		raise ValueError("Use one show ID per row in a one-column CSV")
	show_ids = [row[0].strip().rstrip("/") for row in selected if row[0].strip()]
	if not show_ids:
		raise ValueError("Add at least one show ID")

	root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
	if root.returncode:
		raise ValueError("Run this command from the repository to look up show IDs in data/shows.yml")
	catalog = pathlib.Path(root.stdout.strip()) / "data" / "shows.yml"
	with catalog.open(encoding="utf-8") as source:
		shows = {record["id"]: record for record in yaml.safe_load(source)["events"]}
	unknown = sorted(set(show_ids) - shows.keys())
	if unknown:
		raise ValueError(f"Unknown show IDs in data/shows.yml: {', '.join(unknown)}")
	return [shows[show] for show in dict.fromkeys(show_ids)]


def show_days(path: pathlib.Path) -> dict[datetime.date, set[str]]:
	"""Index the calendar days covered by shows with exact dates."""
	with path.open(encoding="utf-8-sig", newline="") as handle:
		match path.suffix.lower():
			case ".csv":
				records = read_csv_shows(handle)
			case ".json":
				records = json.load(handle)
			case ".yaml" | ".yml":
				records = yaml.safe_load(handle)
			case _:
				raise ValueError("Use a CSV, JSON, or YAML show list")
	if isinstance(records, dict):
		records = records.get("events")
	if not isinstance(records, list) or not records:
		raise ValueError("Expected show rows, a list of shows, or an events list")

	days: dict[datetime.date, set[str]] = {}
	for record in records:
		if not isinstance(record, dict):
			raise ValueError("Each show must be a mapping with an id and dates")
		show = record.get("id")
		if not isinstance(show, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", show):
			raise ValueError(f"Invalid show id {show!r}. Use lowercase letters, digits, hyphens, or underscores.")
		if record.get("month"):
			print(f"{show}: skipped (exact dates unavailable)")
			continue
		date_ranges = record.get("date_ranges")
		if date_ranges is None:
			start = record.get("start_date") or record.get("date")
			date_ranges = [[start, record.get("end_date") or start]]
		if not isinstance(date_ranges, list) or not date_ranges:
			raise ValueError(f"{show}: expected one or more date ranges")
		for pair in date_ranges:
			if not isinstance(pair, list) or len(pair) != 2:
				raise ValueError(f"{show}: each date range needs a start and end")
			if not all(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", str(value)) for value in pair):
				raise ValueError(f"{show}: use YYYY-MM-DD dates")
			start, end = (datetime.date.fromisoformat(str(value)) for value in pair)
			if end < start:
				raise ValueError(f"{show}: end date is before start date")
			for ordinal in range(start.toordinal(), end.toordinal() + 1):
				days.setdefault(datetime.date.fromordinal(ordinal), set()).add(show)
	return days


def copy_original(source: pathlib.Path, destination: pathlib.Path) -> None:
	"""Finish copying before making the file visible under its final name."""
	destination.parent.mkdir(parents=True, exist_ok=True)
	with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
		staged = pathlib.Path(temporary) / destination.name
		shutil.copy2(source, staged)
		staged.replace(destination)


def parse_args() -> argparse.Namespace:
	"""Read arguments for a local export or a count-only preview."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("shows", type=pathlib.Path, help="CSV of show IDs, or a dated CSV, YAML, or JSON show list")
	parser.add_argument("output", type=pathlib.Path, help="Folder to receive one subfolder per matching show")
	parser.add_argument(
		"-l", "--library", dest="library", type=pathlib.Path,
		default=pathlib.Path.home() / "Pictures" / "Photos Library.photoslibrary",
		help="Path to the local .photoslibrary package (default: ~/Pictures/Photos Library.photoslibrary)",
	)
	mode = parser.add_mutually_exclusive_group()
	mode.add_argument("-n", "--dry-run", dest="dry_run", action="store_true", help="Count matches without copying")
	mode.add_argument("-e", "--export", dest="dry_run", action="store_false", help="Copy matching photos (default)")
	parser.set_defaults(dry_run=False)
	return parser.parse_args()


def main() -> int:
	"""Read the Photos library once and copy each match to its show folder."""
	args = parse_args()
	try:
		days = show_days(args.shows)
	except (ValueError, OSError, yaml.YAMLError, csv.Error) as error:
		raise SystemExit(f"{args.shows}: {error}") from None
	if not days:
		return 0

	library = args.library.expanduser()
	output = args.output.expanduser().resolve()
	if sys.platform != "darwin":
		raise SystemExit("Run this tool on the Mac that holds the downloaded Photos library.")
	if not library.is_dir() or library.suffix.lower() != ".photoslibrary":
		raise SystemExit(f"Photos library not found at {library}. Pass its path with --library.")
	if output.is_relative_to(library.resolve()):
		raise SystemExit("Choose an output folder outside the Photos library.")
	try:
		import osxphotos
	except ImportError as error:
		raise SystemExit(f"Install osxphotos in this Python environment ({error}).") from None

	photos = osxphotos.PhotosDB(str(library)).photos(movies=False)
	chicago = zoneinfo.ZoneInfo("America/Chicago")
	counts = {show: dict(matched=0, copied=0, existing=0, missing=0) for shows in days.values() for show in shows}
	for photo in photos:
		if photo.date is None:
			continue
		shows = days.get(photo.date.astimezone(chicago).date())
		if not shows:
			continue
		original = photo.path
		source = pathlib.Path(original) if original else None
		for show in sorted(shows):
			count = counts[show]
			count["matched"] += 1
			if source is None:
				count["missing"] += 1
				if not args.dry_run:
					print(
						f"{show}: original unavailable for {photo.original_filename} ({photo.uuid})",
						file=sys.stderr,
					)
			elif not args.dry_run:
				stem = pathlib.Path(photo.original_filename).stem.replace(":", "_")
				stem = stem.encode("utf-8")[:180].decode("utf-8", errors="ignore")
				destination = output / show / f"{stem}_{photo.uuid}{source.suffix}"
				if destination.is_file():
					count["existing"] += 1
				else:
					copy_original(source, destination)
					count["copied"] += 1

	for show, count in sorted(counts.items()):
		status = f"{show}: {count['matched']} matched, {count['missing']} originals unavailable"
		if not args.dry_run:
			status += f", {count['copied']} copied, {count['existing']} already exported"
		print(status)
	return int(not args.dry_run and any(count["missing"] for count in counts.values()))


if __name__ == "__main__":
	raise SystemExit(main())
