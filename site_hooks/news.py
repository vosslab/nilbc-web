"""Render the news page from the checked-in press and social listings."""

# Standard Library
import re
import html
import datetime
import itertools
import pathlib
import urllib.parse
import collections.abc

# PIP3 modules
import yaml
from mkdocs.structure.pages import Page
from mkdocs.structure.files import Files
from mkdocs.config.defaults import MkDocsConfig


DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"
PRESS_MARKER = "<!-- press-coverage -->"
SOCIAL_MARKER = "<!-- social-links -->"
SECTIONS = {"television": "Television", "article": "Articles", "guide": "Local guides"}
SOCIAL_ICONS = {
	"facebook": "fontawesome/brands/facebook-f",
	"instagram": "fontawesome/brands/instagram",
}


class _NewsLoader(yaml.SafeLoader):
	"""Read safe YAML values and reject fields that would overwrite another value."""

	def construct_mapping(self, node: yaml.nodes.MappingNode, deep: bool = False) -> dict:
		"""Report the duplicate key at its source location."""
		mapping = super().construct_mapping(node, deep=deep)
		if len(mapping) != len(node.value):
			seen = set()
			for key_node, _ in node.value:
				key = self.construct_object(key_node, deep=deep)
				if key in seen:
					raise yaml.constructor.ConstructorError(
						None, None, f"duplicate field {key!r}", key_node.start_mark
					)
				seen.add(key)
		return mapping


def _read_date(value: object, source: str) -> datetime.date:
	"""Read a YAML date or the equivalent YYYY-MM-DD string."""
	if type(value) is datetime.date:
		return value
	if isinstance(value, str):
		try:
			day = datetime.date.fromisoformat(value)
		except ValueError:
			pass
		else:
			if day.isoformat() == value:
				return day
	raise ValueError(f"{source}: date must use YYYY-MM-DD")


def _validate_url(url: str, source: str) -> None:
	"""Require a well-formed HTTP or HTTPS link with a host."""
	if not re.search(r"[\s\x00-\x1f\x7f\\]", url):
		try:
			link = urllib.parse.urlsplit(url)
			_ = link.port
		except ValueError:
			pass
		else:
			if link.scheme in {"http", "https"} and link.hostname:
				return
	raise ValueError(f"{source}: url must be an absolute HTTP or HTTPS link")


def _read_entries(filename: str, required: tuple[str, ...], optional: tuple[str, ...] = ()) -> list[dict]:
	"""Read the shared list format and validate its text and link fields."""
	with (DATA_DIR / filename).open(encoding="utf-8") as handle:
		loader = _NewsLoader(handle)
		try:
			entries = loader.get_single_data()
		finally:
			loader.dispose()
	if not isinstance(entries, list):
		raise ValueError(f"data/{filename} must contain a list of entries")

	for index, entry in enumerate(entries, start=1):
		source = f"data/{filename} entry {index}"
		if not isinstance(entry, dict):
			raise ValueError(f"{source} must be a mapping")
		for key in required:
			if not isinstance(entry.get(key), str) or not entry[key].strip():
				raise ValueError(f"{source}: {key} must be a nonempty string")
		unexpected = entry.keys() - {*required, *optional}
		if unexpected:
			fields = ", ".join(sorted(map(repr, unexpected)))
			raise ValueError(f"{source}: unexpected fields {fields}")
		_validate_url(entry["url"], source)
	return entries


def _load_catalog() -> list[dict]:
	"""Load validated press entries in reverse chronological order."""
	entries = _read_entries("news.yml", ("kind", "outlet", "title", "url"), ("date",))
	catalog = []
	for index, entry in enumerate(entries, start=1):
		source = f"data/news.yml entry {index}"
		if entry["kind"] not in SECTIONS:
			raise ValueError(f"{source}: kind must be television, article, or guide")
		day = _read_date(entry["date"], source) if "date" in entry else None
		catalog.append({**entry, "date": day})

	return sorted(
		catalog, key=lambda entry: entry["date"].toordinal() if entry["date"] else 0, reverse=True
	)


def _social_sentence() -> str:
	links = [
		f'<a href="{html.escape(entry["url"])}">{html.escape(entry["name"])}</a>'
		for entry in _read_entries("social.yml", ("name", "url"))
	]
	if not links:
		return ""
	if len(links) == 1:
		accounts = links[0]
	else:
		separator = " and " if len(links) == 2 else ", and "
		accounts = ", ".join(links[:-1]) + separator + links[-1]
	return f"<p>Follow us on {accounts} for club updates and show photos.</p>"


def _footer_social() -> list[dict[str, str]]:
	"""Turn the public social catalog into Material's footer link format."""
	entries = _read_entries("social.yml", ("name", "url"))
	social = []
	for entry in entries:
		name = entry["name"]
		social.append({
			"icon": SOCIAL_ICONS.get(name.casefold(), "material/share-variant"),
			"link": entry["url"],
			"name": name,
		})
	return social


def on_config(config: MkDocsConfig) -> MkDocsConfig:
	"""Supply Material's social footer from the public social catalog."""
	config["extra"]["social"] = _footer_social()
	return config


def _entry_list(entries: collections.abc.Iterable[dict]) -> str:
	items = []
	for entry in entries:
		day = entry["date"]
		date_text = ""
		if day:
			date_text = f'<time datetime="{day.isoformat()}">{day:%B} {day.day}, {day:%Y}</time> &middot; '
		items.append(
			f'<li>{date_text}{html.escape(entry["outlet"])} &mdash; '
			f'<a href="{html.escape(entry["url"])}">{html.escape(entry["title"])}</a></li>'
		)
	return "\n".join(["<ul>", *items, "</ul>"])


def _decade(entry: dict) -> str:
	day = entry["date"]
	return f"{day.year // 10 * 10}s" if day else "Undated"


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Insert the social links and press catalog on the authored news page."""
	if page.file.src_uri != "news/index.md":
		return markdown
	for marker in (SOCIAL_MARKER, PRESS_MARKER):
		if markdown.count(marker) != 1:
			raise ValueError(f"news/index.md must contain one {marker} marker")

	entries = _load_catalog()
	sections = []
	for kind, heading in SECTIONS.items():
		matching = [entry for entry in entries if entry["kind"] == kind]
		if not matching:
			continue
		sections.append(f"## {heading}")
		if kind == "article":
			for decade, articles in itertools.groupby(matching, key=_decade):
				sections.extend([f"### {decade}", _entry_list(articles)])
		else:
			sections.append(_entry_list(matching))
	return markdown.replace(SOCIAL_MARKER, _social_sentence()).replace(
		PRESS_MARKER, "\n\n".join(sections)
	)
