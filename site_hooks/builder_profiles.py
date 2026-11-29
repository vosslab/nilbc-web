"""Render the Builder profiles archive from reviewed club-history data."""

from __future__ import annotations

from datetime import date
from html import escape
from pathlib import Path
import re
from urllib.parse import urlparse

import yaml


ROOT = Path(__file__).resolve().parent.parent
PROFILES_PATH = ROOT / "data" / "builder_profiles.yml"
REQUIRED_FIELDS = {"id", "name", "published", "source_url", "summary"}
OPTIONAL_FIELDS = {"photo", "photo_urls"}
PHOTO_TEXT_FIELDS = {"path", "alt", "caption", "credit"}
PHOTO_DIMENSIONS = {"width", "height"}
PHOTO_OPTIONAL_FIELDS = {"source_url", "license", "license_url"}


def _text(value: object, source: str) -> str:
	"""Require a nonempty plain-text field from the reviewed catalog."""
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"{source} must be a nonempty string")
	return value.strip()


def _published(value: object, source: str) -> date:
	"""Read a YAML date or its YYYY-MM-DD string equivalent."""
	if isinstance(value, date):
		return value
	if isinstance(value, str):
		try:
			published = date.fromisoformat(value)
		except ValueError:
			pass
		else:
			if published.isoformat() == value:
				return published
	raise ValueError(f"{source}: published must use YYYY-MM-DD")


def _url(value: str, source: str) -> str:
	"""Require an absolute public HTTP or HTTPS source link."""
	if re.search(r"[\s\x00-\x1f\x7f\\]", value):
		raise ValueError(f"{source} must be an absolute HTTP or HTTPS link")
	parsed = urlparse(value)
	if parsed.scheme not in {"http", "https"} or not parsed.hostname:
		raise ValueError(f"{source} must be an absolute HTTP or HTTPS link")
	return value


def _photo(value: object, source: str) -> dict:
	"""Validate a local photograph and its public attribution."""
	if not isinstance(value, dict):
		raise ValueError(f"{source} must be a mapping")
	required = PHOTO_TEXT_FIELDS | PHOTO_DIMENSIONS
	if required - value.keys() or value.keys() - (required | PHOTO_OPTIONAL_FIELDS):
		raise ValueError(f"{source} requires {', '.join(sorted(required))} and accepts only known fields")
	if ("license" in value) != ("license_url" in value):
		raise ValueError(f"{source}: license and license_url must be supplied together")

	photo = {field: _text(value[field], f"{source}: {field}") for field in PHOTO_TEXT_FIELDS}
	path = photo["path"]
	if not re.fullmatch(r"assets/images/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.(?:avif|gif|jpe?g|png|webp)", path):
		raise ValueError(f"{source}: path must name a local raster image under assets/images/")
	site_root = ROOT / "site_src"
	asset = site_root / path
	if not asset.resolve().is_relative_to(site_root / "assets" / "images") or not asset.is_file():
		raise ValueError(f"{source}: missing local image {path!r}")

	for dimension in PHOTO_DIMENSIONS:
		length = value[dimension]
		if type(length) is not int or length <= 0:
			raise ValueError(f"{source}: {dimension} must be a positive integer")
		photo[dimension] = length
	for field in value.keys() & PHOTO_OPTIONAL_FIELDS:
		field_source = f"{source}: {field}"
		field_value = _text(value[field], field_source)
		photo[field] = _url(field_value, field_source) if field.endswith("_url") else field_value
	return photo


def catalog() -> list[dict[str, object]]:
	"""Load the dated Builder profiles in publication order."""
	with PROFILES_PATH.open(encoding="utf-8") as handle:
		entries = yaml.safe_load(handle)
	if not isinstance(entries, list) or not entries:
		raise ValueError("data/builder_profiles.yml must contain a nonempty list")
	profiles = []
	identifiers = set()
	for index, entry in enumerate(entries, start=1):
		source = f"data/builder_profiles.yml entry {index}"
		if not isinstance(entry, dict):
			raise ValueError(f"{source} must be a mapping")
		if not REQUIRED_FIELDS <= entry.keys() or entry.keys() - (REQUIRED_FIELDS | OPTIONAL_FIELDS):
			unexpected = ", ".join(sorted(entry.keys() - REQUIRED_FIELDS - OPTIONAL_FIELDS))
			missing = ", ".join(sorted(REQUIRED_FIELDS - entry.keys()))
			parts = []
			if unexpected:
				parts.append(f"unexpected fields {unexpected}")
			if missing:
				parts.append(f"missing fields {missing}")
			details = ", ".join(parts)
			raise ValueError(f"{source}: {details}")
		identifier = _text(entry["id"], f"{source}: id")
		if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier):
			raise ValueError(f"{source}: id must use lowercase kebab-case")
		if identifier in identifiers:
			raise ValueError(f"{source}: duplicate id {identifier!r}")
		identifiers.add(identifier)
		photo_urls = entry.get("photo_urls", [])
		if not isinstance(photo_urls, list) or not all(isinstance(url, str) for url in photo_urls):
			raise ValueError(f"{source}: photo_urls must be a list of links")
		profile = {
			"id": identifier,
			"name": _text(entry["name"], f"{source}: name"),
			"published": _published(entry["published"], source),
			"source_url": _url(_text(entry["source_url"], f"{source}: source_url"), f"{source}: source_url"),
			"summary": _text(entry["summary"], f"{source}: summary"),
			"photo_urls": [_url(url, f"{source}: photo_urls") for url in photo_urls],
		}
		if "photo" in entry:
			profile["photo"] = _photo(entry["photo"], f"{source}: photo")
		profiles.append(profile)
	return sorted(profiles, key=lambda profile: profile["published"])


def _photo_links_markdown(photo_urls: list[str]) -> str:
	"""Render a compact native disclosure containing outbound photo source links."""
	links = "".join(
		f'<li><a href="{escape(url, quote=True)}">Photo {index}</a></li>'
		for index, url in enumerate(photo_urls, start=1)
	)
	return (
		"<details>\n"
		f"<summary>{len(photo_urls)} original Facebook photo links</summary>\n"
		f"<ul>{links}</ul>\n"
		"</details>"
	)


def _photo_html(photo: dict, index: int) -> str:
	"""Render a lead or supporting archive image with its visible attribution."""
	credit = escape(photo["credit"])
	if "source_url" in photo:
		credit = f'<a href="{escape(photo["source_url"])}">{credit}</a>'
	if "license" in photo:
		credit += f' &middot; <a href="{escape(photo["license_url"])}">{escape(photo["license"])}</a>'
	priority = ""
	if index == 0:
		priority = ' fetchpriority="high"'
	elif index >= 2:
		priority = ' loading="lazy"'
	figure = (
		'<figure class="builder-profile__photo">\n'
		f'<img src="../../{escape(photo["path"])}" width="{photo["width"]}" height="{photo["height"]}" '
		f'alt="{escape(photo["alt"])}"{priority}>\n'
		f'<figcaption>{escape(photo["caption"])} '
		f'<span class="builder-profile__credit">Photo credit &middot; {credit}</span></figcaption>\n'
		'</figure>'
	)
	return figure


def profiles_markdown() -> str:
	"""Turn the checked-in archive into semantic, source-linked Markdown."""
	entries = ['<div class="builder-profiles" markdown="1">']
	profiles = sorted(catalog(), key=lambda profile: "photo" not in profile)
	for index, profile in enumerate(profiles):
		published = profile["published"]
		entries.append('<article class="builder-profile" markdown="1">')
		if "photo" in profile:
			entries.append(_photo_html(profile["photo"], index))
		post_url = escape(profile["source_url"])
		entries.extend((
			f"## {profile['name']} {{ #{profile['id']} }}",
			f"<time datetime=\"{published.isoformat()}\">{published.strftime('%B')} {published.day}, {published.year}</time>",
			str(profile["summary"]),
			f'<a href="{post_url}">Read the original Facebook post</a>',
		))
		photo_urls = profile["photo_urls"]
		if photo_urls:
			entries.append(_photo_links_markdown(photo_urls))
		entries.append("</article>")
	entries.append("</div>")
	markdown = "\n\n".join(entries)
	return markdown
