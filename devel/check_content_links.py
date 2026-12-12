#!/usr/bin/env python3
"""Check that each built content page links to three other pages."""

import argparse
import html.parser
import pathlib
import urllib.parse


class ContentLinks(html.parser.HTMLParser):
	"""Read canonical URLs and links in Material's article, outside the theme ribbon."""

	def __init__(self) -> None:
		super().__init__()
		self.canonical = ""
		self.has_content = False
		self.article_depth = 0
		self.ribbon_depth = 0
		self.hrefs: set[str] = set()

	def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
		attributes = dict(attrs)
		classes = (attributes.get("class") or "").split()
		href = attributes.get("href")
		if tag == "link" and attributes.get("rel") == "canonical" and href:
			self.canonical = href
		if tag == "article" and (self.article_depth or "md-content__inner" in classes):
			self.has_content = True
			self.article_depth += 1
		if not self.article_depth:
			return
		if tag == "nav" and (self.ribbon_depth or "build-theme-ribbon" in classes):
			self.ribbon_depth += 1
		if tag == "a" and href and not self.ribbon_depth:
			self.hrefs.add(href)

	def handle_endtag(self, tag: str) -> None:
		if tag == "article" and self.article_depth:
			self.article_depth -= 1
		if tag == "nav" and self.ribbon_depth:
			self.ribbon_depth -= 1


def read_page(path: pathlib.Path) -> ContentLinks:
	"""Read rendered content from a single HTML file."""
	page = ContentLinks()
	page.feed(path.read_text(encoding="utf-8"))
	page.close()
	return page


def page_route(relative_path: str) -> str:
	"""Canonicalize directory routes, including direct links to their index files."""
	route = relative_path.removesuffix("/index.html").rstrip("/")
	if route == "index.html":
		route = ""
	return route


def main() -> None:
	"""Report broken internal paths and pages below the content-link minimum."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--site-dir", type=pathlib.Path, default=pathlib.Path("dist"))
	args = parser.parse_args()

	homepage = read_page(args.site_dir / "index.html")
	site_url = homepage.canonical.rstrip("/") + "/"
	site = urllib.parse.urlsplit(site_url)
	if not site.netloc:
		raise SystemExit("The built homepage has no canonical site URL.")

	pages = {}
	for path in sorted(args.site_dir.rglob("*.html")):
		relative = path.relative_to(args.site_dir).as_posix()
		page = homepage if relative == "index.html" else read_page(path)
		if relative != "404.html" and page.has_content:
			pages[page_route(relative)] = (relative, page.hrefs)

	issues = []
	for source, (source_file, hrefs) in pages.items():
		source_url = urllib.parse.urljoin(site_url, source_file)
		targets = set()
		for href in sorted(hrefs):
			target = urllib.parse.urlsplit(urllib.parse.urljoin(source_url, href))
			if target.netloc != site.netloc:
				continue
			if target.path == site.path.rstrip("/"):
				relative = ""
			elif target.path.startswith(site.path):
				relative = urllib.parse.unquote(target.path.removeprefix(site.path))
			else:
				continue
			route = page_route(relative)
			if route in pages:
				if route != source:
					targets.add(route)
			elif not (args.site_dir / relative).is_file():
				issues.append(f"/{source}: broken internal link {href}")
		if len(targets) < 3:
			issues.append(f"/{source}: {len(targets)} distinct content destinations (minimum 3)")

	if issues:
		raise SystemExit("\n".join(issues))
	print(f"Checked {len(pages)} public content pages. All link to at least three other pages.")


if __name__ == "__main__":
	main()
