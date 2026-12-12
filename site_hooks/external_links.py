"""Mark off-site web links in rendered pages, including theme and generated links."""

import html
import html.parser
import importlib.resources
import re
import urllib.parse

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page


DESCRIPTION_ID = "nilbc-external-link-description"
ICON_PATH = "assets/external-link.svg"


def on_files(files: Files, config: MkDocsConfig) -> Files:
	"""Publish the icon bundled with Material; stylesheet URLs keep the Pages base path."""
	icon = importlib.resources.files("material").joinpath(
		"templates", ".icons", "fontawesome", "solid", "up-right-from-square.svg",
	)
	files.append(File.generated(config, ICON_PATH, content=icon.read_bytes()))
	return files


class ExternalLinks(html.parser.HTMLParser):
	"""Add attributes to external anchors while preserving the rest of the HTML."""

	def __init__(self, output: str, page_url: str, site_url: str) -> None:
		super().__init__()
		self.output = output
		self.page_url = page_url
		self.site = urllib.parse.urlsplit(site_url)
		self.site_path = self.site.path.rstrip("/")
		self.line_starts = [0, *(newline.end() for newline in re.finditer("\n", output))]
		self.edits: list[tuple[int, int, str]] = []

	def source_offset(self) -> int:
		line, column = self.getpos()
		return self.line_starts[line - 1] + column

	def is_external(self, href: str) -> bool:
		"""Identify HTTP(S) destinations outside the site's host and mounted path."""
		try:
			target = urllib.parse.urlsplit(urllib.parse.urljoin(self.page_url, href))
		except ValueError:
			return False
		if target.scheme not in {"http", "https"} or not target.hostname:
			return False
		on_site = target.hostname == self.site.hostname and (
			target.path == self.site_path or target.path.startswith(f"{self.site_path}/")
		)
		return not on_site

	def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
		if tag != "a":
			return
		attributes = dict(attrs)
		href = attributes.get("href")
		if not href or not self.is_external(href):
			return

		descriptions = (attributes.get("aria-describedby") or "").split()
		if DESCRIPTION_ID not in descriptions:
			descriptions.append(DESCRIPTION_ID)
		attributes["aria-describedby"] = " ".join(descriptions)
		attributes["data-external-link"] = ""
		markup = "".join(
			f' {name}="{html.escape(value)}"' if value is not None else f" {name}"
			for name, value in attributes.items()
		)
		start = self.source_offset()
		self.edits.append((start, start + len(self.get_starttag_text()), f"<a{markup}>"))

	def handle_endtag(self, tag: str) -> None:
		if tag == "body" and self.edits:
			start = self.source_offset()
			description = f'<span id="{DESCRIPTION_ID}" hidden>External site</span>\n'
			self.edits.append((start, start, description))

	def result(self) -> str:
		chunks = []
		previous_end = 0
		for start, end, markup in self.edits:
			chunks.extend((self.output[previous_end:start], markup))
			previous_end = end
		chunks.append(self.output[previous_end:])
		return "".join(chunks)


def mark_links(output: str, path: str, site_url: str | None) -> str:
	"""Resolve each rendered href against its page before classifying it."""
	if not site_url:
		return output
	page_url = urllib.parse.urljoin(site_url, path)
	parser = ExternalLinks(output, page_url, site_url)
	parser.feed(output)
	parser.close()
	return parser.result()


def on_post_page(output: str, page: Page, config: MkDocsConfig) -> str:
	return mark_links(output, page.url, config.site_url)


def on_post_template(output: str, template_name: str, config: MkDocsConfig) -> str:
	"""Apply the same treatment to standalone HTML templates such as the error page."""
	if template_name.endswith(".html"):
		output = mark_links(output, template_name, config.site_url)
	return output
