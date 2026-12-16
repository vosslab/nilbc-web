"""Validate and render reusable public photo attributions."""

from html import escape
import re
from urllib.parse import urlparse


RICH_ATTRIBUTION_FIELDS = frozenset({"source_url", "source_title", "license", "license_url", "changes"})


def has_rich_attribution(photo: dict) -> bool:
	"""Return whether a photo needs attribution beside every rendered figure."""
	return any(field in photo for field in RICH_ATTRIBUTION_FIELDS)


def validate_photo_attribution(photo: dict, source: str) -> None:
	"""Check optional linked attribution fields before public-page generation."""
	fields = set(photo) & RICH_ATTRIBUTION_FIELDS
	if not fields:
		return
	if not isinstance(photo.get("credit"), str) or not photo["credit"].strip():
		raise ValueError(f"{source}: linked attribution needs a non-empty credit")
	if ("license" in photo) != ("license_url" in photo):
		raise ValueError(f"{source}: license and license_url must be supplied together")
	if "source_url" not in fields:
		raise ValueError(f"{source}: linked attribution needs a source_url")
	for field in fields:
		value = photo[field]
		if not isinstance(value, str) or not value.strip():
			raise ValueError(f"{source}: {field} must be a non-empty string")
		if field.endswith("_url"):
			if re.search(r"[\s\x00-\x1f\x7f\\\\]", value):
				raise ValueError(f"{source}: {field} needs an HTTP(S) URL")
			parsed = urlparse(value)
			if parsed.scheme not in {"http", "https"} or not parsed.hostname:
				raise ValueError(f"{source}: {field} needs an HTTP(S) URL")


def attribution_html(photo: dict) -> str:
	"""Return a compact visible source, license, and edit note for a photo."""
	credit = escape(photo["credit"])
	source_url = escape(photo["source_url"], quote=True)
	if source_title := photo.get("source_title"):
		line = f'Photo by {credit}, <a href="{source_url}">{escape(source_title)}</a>'
	else:
		line = f'Photo by <a href="{source_url}">{credit}</a>'
	if "license" in photo:
		line += (
			f' (<a href="{escape(photo["license_url"], quote=True)}">'
			f'{escape(photo["license"])}</a>)'
		)
	line += "."
	if changes := photo.get("changes"):
		line += f" {escape(changes)}"
	return line
