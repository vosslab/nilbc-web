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

# Local modules
import site_hooks.shows


DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"
SECTIONS = {"television": "Television", "article": "Articles", "guide": "Local guides"}
SOCIAL_ICONS = {
	"facebook": "fontawesome/brands/facebook-f",
	"flickr": "fontawesome/brands/flickr",
	"instagram": "fontawesome/brands/instagram",
	"youtube": "fontawesome/brands/youtube",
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
	entries = _read_entries("news.yml", ("kind", "outlet", "title", "url"), ("date", "show", "related", "summary"))
	shows = {show.id: show for show in site_hooks.shows.catalog(include_unlisted=True)}
	catalog = []
	for index, entry in enumerate(entries, start=1):
		source = f"data/news.yml entry {index}"
		if entry["kind"] not in SECTIONS:
			raise ValueError(f"{source}: kind must be television, article, or guide")
		day = _read_date(entry["date"], source) if "date" in entry else None
		local_url, local_label, club_summary = _local_destination(entry, shows, source)
		catalog.append({
			**entry,
			"date": day,
			"local_url": local_url,
			"local_label": local_label,
			"summary": entry.get("summary", club_summary),
		})

	return sorted(
		catalog, key=lambda entry: entry["date"].toordinal() if entry["date"] else 0, reverse=True
	)


def _local_destination(
	entry: dict, shows: dict[str, site_hooks.shows.Show], source: str,
) -> tuple[str, str, str]:
	"""Use a catalog show for exact coverage, or a labeled related page for broader stories."""
	if "show" in entry:
		show_id = entry["show"]
		if "related" in entry or not isinstance(show_id, str) or show_id not in shows:
			raise ValueError(f"{source}: show must be a catalog show ID and stand on its own")
		show = shows[show_id]
		path = f"shows/{show.id}/index.md"
		label = f"Explore {show.archive_name} ({show.start:%B %Y})"
		venue = show.venue["name"]
		city = show.venue["city"]
		club_summary = f"Club show listing: {venue}, {city} · {site_hooks.shows._label(show)}."
	else:
		related = entry.get("related")
		if not isinstance(related, dict) or related.keys() != {"path", "label"}:
			raise ValueError(f"{source}: add a show or a related page with a path and label")
		path = related["path"]
		label = related["label"]
		if not isinstance(label, str) or not label.strip():
			raise ValueError(f"{source}: related label must be a nonempty string")
		club_summary = ""

	if not isinstance(path, str) or not re.fullmatch(r"[a-z0-9_-]+(?:/[a-z0-9_-]+)*\.md(?:#[a-z0-9_-]+)?", path):
		raise ValueError(f"{source}: local destination must be a supported site Markdown path")
	page, separator, anchor = path.partition("#")
	if not (DATA_DIR.parent / "site_src" / page).is_file():
		raise ValueError(f"{source}: local destination {page} does not exist")
	route = page.removesuffix(".md").removesuffix("/index")
	url = f"../{route}/{separator}{anchor}" if route != "index" else f"../{separator}{anchor}"
	return url, label, club_summary


def social_markdown() -> str:
	"""Render the public club accounts for the committed news page."""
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


def footer_config() -> str:
	"""Render Material's social links as a committed configuration fragment."""
	return yaml.safe_dump({"extra": {"social": _footer_social()}}, sort_keys=False)


def _entry_cards(entries: collections.abc.Iterable[dict], heading: str) -> str:
	"""Render source records with their related, dated club record."""
	cards = []
	for entry in entries:
		day = entry["date"]
		date_text = ""
		if day:
			date_text = f' &middot; <time datetime="{day.isoformat()}">{day:%B} {day.day}, {day:%Y}</time>'
		title = html.escape(entry["title"])
		local_url = html.escape(entry["local_url"])
		local_label = html.escape(entry["local_label"])
		summary = f'<p>{html.escape(entry["summary"])}</p>\n' if entry["summary"] else ""
		cards.append(
			f'<article class="press-card">\n'
			f'<{heading}>{title}</{heading}>\n'
			f'<p class="press-card__byline">{html.escape(entry["outlet"])}{date_text}</p>\n'
			f'{summary}'
			'<footer class="press-card__links">\n'
			f'<a href="{local_url}">{local_label}</a>\n'
			f'<a href="{html.escape(entry["url"])}" aria-label="Open the original: {title}">Open the original</a>\n'
			'</footer>\n</article>'
		)
	return "\n".join(['<div class="press-grid">', *cards, "</div>"])


def _decade(entry: dict) -> str:
	day = entry["date"]
	return f"{day.year // 10 * 10}s" if day else "Undated"


def press_markdown() -> str:
	"""Render attributed press coverage for the committed news page."""
	entries = _load_catalog()
	sections = []
	for kind, heading in SECTIONS.items():
		matching = [entry for entry in entries if entry["kind"] == kind]
		if not matching:
			continue
		sections.append(f"## {heading}")
		if kind == "article":
			for decade, articles in itertools.groupby(matching, key=_decade):
				sections.extend([f"### {decade}", _entry_cards(articles, "h4")])
		else:
			sections.append(_entry_cards(matching, "h3"))
	return "\n\n".join(sections)
