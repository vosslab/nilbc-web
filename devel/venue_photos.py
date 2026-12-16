"""Validate and render credited venue photographs for individual show pages."""

from html import escape
import pathlib
import re
from urllib.parse import urlparse

import yaml

from site_hooks.shows import Show


REQUIRED_FIELDS = (
	"path", "title", "alt", "year", "credit", "source_url", "license", "license_url", "width", "height",
)
LICENSE_PATTERN = re.compile(r"CC(?: BY(?:-SA)?|0) [0-9]+(?:\.[0-9]+)?(?: [A-Za-z]+)*")
VENUE_PHOTO_DIRECTORY = pathlib.PurePosixPath("assets/images/venues")


def load_venue_photos(root: pathlib.Path, shows: list[Show]) -> dict[str, dict]:
	"""Read venue-photo credits and validate their checked-in assets."""
	path = root / "data" / "venue_photos.yml"
	with path.open() as handle:
		photos = yaml.safe_load(handle) or {}
	if not isinstance(photos, dict):
		raise ValueError("data/venue_photos.yml needs a mapping keyed by venue id")
	venue_ids = {show.venue_id for show in shows}
	for venue_id, photo in photos.items():
		if venue_id not in venue_ids:
			raise ValueError(f"venue photo names unknown venue `{venue_id}`")
		if not isinstance(photo, dict):
			raise ValueError(f"venue photo for {venue_id} must be a mapping")
		missing = [field for field in REQUIRED_FIELDS if field not in photo]
		if missing:
			raise ValueError(f"{venue_id}: venue photo needs {', '.join(missing)}")
		for field in ("path", "title", "alt", "credit"):
			if not isinstance(photo[field], str) or not photo[field].strip():
				raise ValueError(f"{venue_id}: venue photo needs a non-empty `{field}`")
		if type(photo["year"]) is not int or not 1000 <= photo["year"] <= 9999:
			raise ValueError(f"{venue_id}: venue photo needs a four-digit integer `year`")
		for dimension in ("width", "height"):
			if type(photo[dimension]) is not int or photo[dimension] <= 0:
				raise ValueError(f"{venue_id}: venue photo needs a positive `{dimension}`")
		for field in ("source_url", "license_url"):
			value = photo[field]
			parsed_url = urlparse(value) if isinstance(value, str) else None
			if parsed_url is None or parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
				raise ValueError(f"{venue_id}: venue photo `{field}` needs an HTTP(S) URL")
		license_name = photo["license"]
		if not isinstance(license_name, str) or not LICENSE_PATTERN.fullmatch(license_name):
			raise ValueError(f"{venue_id}: venue photo license needs CC BY, CC BY-SA, or CC0 with a version")
		asset_path = pathlib.PurePosixPath(photo["path"])
		if asset_path.parent != VENUE_PHOTO_DIRECTORY or asset_path.suffix != ".webp":
			raise ValueError(f"{venue_id}: venue photo must be a WebP in `{VENUE_PHOTO_DIRECTORY}`")
		if not asset_path.stem.endswith(f"_{photo['year']}"):
			raise ValueError(f"{venue_id}: add the capture year {photo['year']} to `{asset_path.name}`")
		asset = root / "site_src" / asset_path
		if not asset.is_file():
			raise ValueError(f"{venue_id}: missing venue photo `{asset.relative_to(root / 'site_src')}`")
	return photos


def venue_photo_markdown(show: Show, photo: dict) -> str:
	"""Render the linked venue photo and identify the building in the caption."""
	path = escape(f"../../{photo['path']}")
	return (
		'<figure class="show-photo show-photo--lead show-photo--venue">\n'
		f'<a href="{path}"><img src="{path}" alt="{escape(photo["alt"])}" '
		f'width="{photo["width"]}" height="{photo["height"]}" fetchpriority="high"></a>\n'
		"<figcaption><strong>Venue photo.</strong> "
		f"{escape(show.venue.get('name', show.name))}, {photo['year']}.</figcaption>\n"
		"</figure>"
	)


def venue_photo_credit(photo: dict) -> str:
	"""Keep the original photograph, credit, license and changes together."""
	credit = (
		"### Photo credit\n\n<p>"
		f'<a href="{escape(photo["source_url"])}">{escape(photo["title"])}</a> '
		f"by {escape(photo['credit'])}. "
		f'<a href="{escape(photo["license_url"])}">{escape(photo["license"])}</a>. '
		"Cropped to 16:10 and converted to WebP.</p>"
	)
	return credit
