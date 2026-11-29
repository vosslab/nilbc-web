#!/usr/bin/env python3
"""Write the private final-plan member footage reports."""

import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from show_layouts.report import write_reports


def main() -> None:
	"""Write reports from the repository's private final-plan inputs."""
	member_path, total_path = write_reports(ROOT)
	print(f"Wrote {member_path} and {total_path}")


if __name__ == "__main__":
	main()
