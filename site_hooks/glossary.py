"""Render the club glossary from its checked-in data file."""

# Standard Library
import pathlib

# PIP3 modules
import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page


GLOSSARY_PATH = pathlib.Path(__file__).resolve().parent.parent / "data" / "glossary.yml"
MARKER = "<!-- glossary -->"


def _text(value: object, source: str) -> str:
	"""Require an authored text value for a visible glossary field."""
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"{source} must be a nonempty string")
	return value.strip()


def _glossary_markdown() -> str:
	"""Read ordered glossary sections and turn them into ordinary Markdown."""
	with GLOSSARY_PATH.open(encoding="utf-8") as handle:
		sections = yaml.safe_load(handle)
	if not isinstance(sections, list):
		raise ValueError("data/glossary.yml must contain a list of sections")

	output = []
	for section_index, section in enumerate(sections, start=1):
		source = f"data/glossary.yml section {section_index}"
		if not isinstance(section, dict):
			raise ValueError(f"{source} must be a mapping")
		heading = _text(section.get("section"), f"{source} section")
		terms = section.get("terms")
		if not isinstance(terms, list) or not terms:
			raise ValueError(f"{source} terms must be a nonempty list")
		output.append(f"## {heading}")
		for term_index, term in enumerate(terms, start=1):
			term_source = f"{source} term {term_index}"
			if not isinstance(term, dict):
				raise ValueError(f"{term_source} must be a mapping")
			name = _text(term.get("term"), f"{term_source} term")
			definition = _text(term.get("definition"), f"{term_source} definition")
			output.extend((f"### {name}", definition))
	return "\n\n".join(output)


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
	"""Place the authored glossary data on its public page."""
	if page.file.src_uri != "glossary/index.md":
		return markdown
	if markdown.count(MARKER) != 1:
		raise ValueError(f"glossary/index.md must contain one {MARKER} marker")
	return markdown.replace(MARKER, _glossary_markdown())
