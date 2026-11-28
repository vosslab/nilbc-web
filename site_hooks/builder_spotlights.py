"""Render the Builder of the Month archive from reviewed club-history data."""

from __future__ import annotations

from datetime import date
from html import escape
from pathlib import Path
import re
from urllib.parse import urlparse

import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page


ROOT = Path(__file__).resolve().parent.parent
SPOTLIGHTS_PATH = ROOT / "data" / "builder_spotlights.yml"
MARKER = "<!-- builder-spotlights -->"
PAGE_PATH = "builds/builder-spotlights/index.md"
REQUIRED_FIELDS = {"id", "name", "published", "source_url", "summary"}
OPTIONAL_FIELDS = {"photo_urls"}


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
		raise ValueError(f"{source}: source_url must be an absolute HTTP or HTTPS link")
	parsed = urlparse(value)
	if parsed.scheme not in {"http", "https"} or not parsed.hostname:
		raise ValueError(f"{source}: source_url must be an absolute HTTP or HTTPS link")
	return value


def catalog() -> list[dict[str, object]]:
	"""Load the dated Builder of the Month records in publication order."""
	with SPOTLIGHTS_PATH.open(encoding="utf-8") as handle:
		entries = yaml.safe_load(handle)
	if not isinstance(entries, list) or not entries:
		raise ValueError("data/builder_spotlights.yml must contain a nonempty list")
	spotlights = []
	identifiers = set()
	for index, entry in enumerate(entries, start=1):
		source = f"data/builder_spotlights.yml entry {index}"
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
		spotlights.append({
			"id": identifier,
			"name": _text(entry["name"], f"{source}: name"),
			"published": _published(entry["published"], source),
			"source_url": _url(_text(entry["source_url"], f"{source}: source_url"), source),
			"summary": _text(entry["summary"], f"{source}: summary"),
			"photo_urls": [_url(url, source) for url in photo_urls],
		})
	return sorted(spotlights, key=lambda spotlight: spotlight["published"])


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


def _spotlights_markdown() -> str:
	"""Turn the checked-in archive into semantic, source-linked Markdown."""
	entries = []
	for spotlight in catalog():
		published = spotlight["published"]
		entries.extend((
			f"## {spotlight['name']} {{ #{spotlight['id']} }}",
			f"<time datetime=\"{published.isoformat()}\">{published.strftime('%B')} {published.day}, {published.year}</time>",
			str(spotlight["summary"]),
			f"[Read the original Facebook post]({spotlight['source_url']})",
		))
		photo_urls = spotlight["photo_urls"]
		if photo_urls:
			entries.append(_photo_links_markdown(photo_urls))
	return "\n\n".join(entries)


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Place the data-driven archive on its authored public page."""
	if page.file.src_uri != PAGE_PATH:
		return markdown
	if markdown.count(MARKER) != 1:
		raise ValueError(f"{PAGE_PATH} must contain one {MARKER} marker")
	return markdown.replace(MARKER, _spotlights_markdown())
