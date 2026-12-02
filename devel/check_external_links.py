#!/usr/bin/env python3

"""Check outbound links in built MkDocs pages and look up Wayback replacements."""

import argparse
import collections
import concurrent.futures
import html
import html.parser
import http.client
import json
import pathlib
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import mkdocs.config


ROOT = pathlib.Path(__file__).resolve().parents[1]
WAYBACK_API = "https://archive.org/wayback/available"
WAYBACK_CAPTURE = re.compile(r"^/web/[0-9]{14}[a-z_]*?/(https?://.+)$")
HEADINGS = re.compile(r"<(title|h1)\b[^>]*>(.*?)</\1\s*>", re.IGNORECASE | re.DOTALL)
MISSING_PAGE = re.compile(
	r"\b404\b(?:\s*[-:|]\s*|\s+)(?:error|not found|page not found)|"
	r"\b(?:page not found|page can(?:not|'t) be found|page does not exist)\b",
	re.IGNORECASE,
)
HEADINGS_BLOCKED = re.compile(r"^(?:just a moment|access denied|attention required)\b", re.IGNORECASE)


class PageLinks(html.parser.HTMLParser):
	"""Collect links that visitors can follow from a rendered page."""

	def __init__(self) -> None:
		super().__init__()
		self.hrefs: list[str] = []

	def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
		"""Collect hrefs from links and image-map areas."""
		if tag in {"a", "area"}:
			self.hrefs.extend(value for name, value in attrs if name == "href" and value)


def is_web_url(url: str) -> bool:
	"""Return whether a URL has an HTTP(S) scheme and hostname."""
	try:
		parts = urllib.parse.urlsplit(url)
		return parts.scheme in {"http", "https"} and bool(parts.hostname)
	except ValueError:
		return False


def external_links(site_dir: pathlib.Path, site_url: str) -> dict[str, set[tuple[str, str]]]:
	"""Map each distinct outbound URL to its referring pages and link fragments."""
	links: dict[str, set[tuple[str, str]]] = {}
	canonical = urllib.parse.urlsplit(site_url)
	base_path = canonical.path.rstrip("/")
	for page in sorted(site_dir.rglob("*.html")):
		path = page.relative_to(site_dir).as_posix()
		public_path = path.removesuffix("index.html") if page.name == "index.html" else path
		page_url = urllib.parse.urljoin(site_url, public_path)
		parser = PageLinks()
		parser.feed(page.read_text(encoding="utf-8"))
		parser.close()
		for href in parser.hrefs:
			try:
				url, fragment = urllib.parse.urldefrag(urllib.parse.urljoin(page_url, href.strip()))
			except ValueError:
				continue
			if not is_web_url(url):
				continue
			parts = urllib.parse.urlsplit(url)
			on_site = parts.hostname == canonical.hostname and (
				parts.path == base_path or parts.path.startswith(f"{base_path}/")
			)
			if not on_site:
				links.setdefault(url, set()).add((path, fragment))
	return links


class WebRedirects(urllib.request.HTTPRedirectHandler):
	"""Follow redirects only to HTTP(S) destinations."""

	def redirect_request(
		self, req: urllib.request.Request, fp: http.client.HTTPResponse, code: int,
		msg: str, headers: http.client.HTTPMessage, newurl: str,
	) -> urllib.request.Request | None:
		if not is_web_url(newurl):
			raise ValueError(f"Redirect to a non-HTTP(S) URL: {newurl}")
		return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_url(url: str) -> http.client.HTTPResponse:
	"""Make a bounded GET, retrying once after a connection failure."""
	if not is_web_url(url):
		raise ValueError(f"Expected an HTTP(S) URL: {url}")
	request = urllib.request.Request(url, headers={"User-Agent": "NILBC-Link-Checker/1.0 (vosslab)"})
	opener = urllib.request.build_opener(WebRedirects())
	time.sleep(random.random())
	try:
		return opener.open(request, timeout=10)
	except urllib.error.HTTPError:
		raise
	except (urllib.error.URLError, TimeoutError):
		time.sleep(1 + random.random())
	return opener.open(request, timeout=10)


def html_error(response: http.client.HTTPResponse) -> tuple[str, str]:
	"""Recognize a missing page or an access challenge sent with a success response."""
	if response.headers.get_content_type() not in {"text/html", "application/xhtml+xml"}:
		return "", ""
	# shortcut: inspect early HTML headings, add host-specific checks for errors beyond this prefix.
	encoding = response.headers.get_content_charset() or "utf-8"
	body = response.read(98304).decode(encoding, errors="replace")
	for _, heading in HEADINGS.findall(body):
		title = html.unescape(re.sub(r"<[^>]*>", "", heading)).replace("\u2019", "'")
		title = " ".join(title.split())
		if MISSING_PAGE.search(title) or title == "404":
			return "broken", title
		if HEADINGS_BLOCKED.search(title):
			return "unverified", title
	return "", ""


def check_url(url: str) -> tuple[str, str, str]:
	"""Return the link status, reason, and final URL after redirects."""
	try:
		with open_url(url) as response:
			final_url = response.geturl()
			status, heading = html_error(response)
			if status:
				return status, f"HTTP {response.status}: {heading}", final_url
	except urllib.error.HTTPError as error:
		error.close()
		status = "broken" if error.code in {404, 410} else "unverified"
		return status, f"HTTP {error.code}", error.geturl()
	except (OSError, ValueError, LookupError, http.client.HTTPException) as error:
		return "unverified", str(error), url
	if urllib.parse.urlsplit(url).path not in {"", "/"} and urllib.parse.urlsplit(final_url).path in {"", "/"}:
		return "unverified", "redirected to a homepage", final_url
	return "reachable", "", final_url


def archive_original(url: str) -> str:
	"""Unwrap an existing dated Wayback link to avoid archiving the replay URL."""
	parts = urllib.parse.urlsplit(url)
	if parts.hostname == "web.archive.org":
		capture = WAYBACK_CAPTURE.fullmatch(parts.path)
		if capture:
			return capture[1] + (f"?{parts.query}" if parts.query else "")
	return url


def find_archive(url: str) -> tuple[str, str]:
	"""Return a verified Wayback replay URL or explain why none could be verified."""
	original = archive_original(url)
	if urllib.parse.urlsplit(original).hostname == "web.archive.org":
		return "", "Wayback replay does not identify a dated original URL"
	query = urllib.parse.urlencode({"url": original})
	try:
		with open_url(f"{WAYBACK_API}?{query}") as response:
			payload = json.load(response)
	except urllib.error.HTTPError as error:
		error.close()
		return "", f"Wayback lookup failed: HTTP {error.code}"
	except (OSError, ValueError, http.client.HTTPException) as error:
		return "", f"Wayback lookup failed: {error}"
	if not isinstance(payload, dict) or not isinstance(payload.get("archived_snapshots"), dict):
		return "", "Wayback returned an unexpected availability response"
	snapshot = payload["archived_snapshots"].get("closest", {})
	if not snapshot and payload.get("error"):
		return "", f"Wayback lookup failed: {payload['error']}"
	if not snapshot.get("available"):
		return "", "Wayback has no snapshot for this URL"
	snapshot_url = snapshot["url"]
	if snapshot_url.startswith("http://"):
		snapshot_url = "https://" + snapshot_url.removeprefix("http://")
	if not is_web_url(snapshot_url) or urllib.parse.urlsplit(snapshot_url).hostname != "web.archive.org":
		return "", "Wayback returned an invalid replay URL"
	status, reason, final_url = check_url(snapshot_url)
	parts = urllib.parse.urlsplit(final_url)
	if status == "reachable" and parts.hostname == "web.archive.org" and WAYBACK_CAPTURE.fullmatch(parts.path):
		return final_url, ""
	return "", f"Wayback snapshot could not be verified: {reason or final_url}"


def main() -> int:
	"""Run a site-wide audit or check specific URLs and print the results."""
	parser = argparse.ArgumentParser(description=__doc__)
	mode = parser.add_mutually_exclusive_group()
	mode.add_argument("--site-dir", type=pathlib.Path, help="Built HTML directory (default: from mkdocs.yml).")
	mode.add_argument("--url", action="append", help="Check this URL instead of built pages. Repeat as needed.")
	args = parser.parse_args()
	links: dict[str, set[tuple[str, str]]] = {}
	if args.url:
		for url in args.url:
			if not is_web_url(url):
				parser.error(f"Expected an HTTP(S) URL: {url}")
			target, fragment = urllib.parse.urldefrag(url)
			links.setdefault(target, set()).add(("", fragment))
	else:
		config = mkdocs.config.load_config(config_file=str(ROOT / "mkdocs.yml"))
		site_dir = args.site_dir or pathlib.Path(config.site_dir)
		if not (site_dir / "index.html").is_file():
			parser.error(f"No built site at {site_dir}. Run mkdocs build first.")
		links = external_links(site_dir, config.site_url)

	urls = sorted(links)
	print(f"Checking {len(urls)} distinct external URLs.", flush=True)
	with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
		results = dict(zip(urls, pool.map(check_url, urls)))
	broken = [url for url, result in results.items() if result[0] == "broken"]
	with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
		archives = dict(zip(broken, pool.map(find_archive, broken)))

	for url, (status, reason, final_url) in results.items():
		if status == "reachable":
			continue
		print(f"\n{status.upper()} {url}\n  {reason}")
		if final_url != url:
			print(f"  Final URL: {final_url}")
		for page in sorted({page for page, _ in links[url]}):
			if page:
				print(f"  From: {page}")
		if status == "broken":
			snapshot, archive_note = archives[url]
			if snapshot:
				fragments = {fragment for _, fragment in links[url]}
				for fragment in sorted(fragments):
					target = f"{snapshot}#{fragment}" if fragment else snapshot
					print(f"  Wayback replacement: {target}")
			else:
				print(f"  {archive_note}")

	counts = collections.Counter(result[0] for result in results.values())
	recovered = sum(bool(snapshot) for snapshot, _ in archives.values())
	print(
		f"\n{len(urls)} checked: {counts['reachable']} reachable, {counts['broken']} broken "
		f"({recovered} Wayback replacements), {counts['unverified']} unverified."
	)
	return int(bool(counts["broken"] or counts["unverified"]))


if __name__ == "__main__":
	raise SystemExit(main())
