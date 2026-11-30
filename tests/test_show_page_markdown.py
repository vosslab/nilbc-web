"""Keep visitor facts in individually written show pages consistent with the catalog."""

import re
import runpy
import pathlib

import yaml
import markdown_it
import markdown_it.tree
import mkdocs.utils.meta
import pytest

import site_hooks.shows as shows


SHOWS_DIR = shows.ROOT / "site_src" / "shows"
CATALOG = shows.catalog()


def words(text: str) -> str:
	return " ".join(re.findall(r"\d+\.\d+|\w+", text.casefold()))


def prose(node: markdown_it.tree.SyntaxTreeNode) -> str:
	return words(" ".join(child.content for child in node.walk() if child.type == "text"))


def test_show_directories_match_the_catalog() -> None:
	pages = {page.parent.name for page in SHOWS_DIR.glob("*/index.md")}
	assert pages == {show.id for show in CATALOG}, "Keep one individual page per catalog entry"


def test_shared_photo_credit_preserves_uploader_without_claiming_photography() -> None:
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	credit = "NILTC archive; uploaded by Artemis3494"
	source_url = "https://example.org/club-photos"
	regions = photo_module["show_photo_regions"]({"show": {
		"source_url": source_url,
		"images": [
			{
				"path": f"photos/{name}.webp", "alt": "LEGO train display",
				"width": 800, "height": 600, "credit": credit,
			}
			for name in ("overview", "detail")
		],
	}})
	credit_region = regions["show"]["show-photo-credit"]
	assert credit in credit_region
	assert f"]({source_url})" in credit_region
	assert not re.search(r"\bphotos? by\b", credit_region, re.IGNORECASE)
	figures = regions["show"]["show-photos"] + regions["show"]["show-photo-gallery"]
	linked_images = re.findall(r'<a href="([^"]+)"><img src="([^"]+)"', figures)
	assert linked_images and all(target == source for target, source in linked_images)


@pytest.mark.parametrize("invalid", [
	{"full_path": "alternate.webp"}, {"width": 1601}, {"height": 1601},
])
def test_show_photo_catalog_rejects_extra_renditions_and_oversized_exports(
	tmp_path: pathlib.Path, invalid: dict,
) -> None:
	"""Fix rejected records by exporting one bounded WebP and recording its dimensions."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	show = CATALOG[0]
	folder = f"assets/images/shows/{show.id}/photos"
	photo = {"path": f"{folder}/display.webp", "alt": "LEGO display", "width": 1600, "height": 1200}
	photo.update(invalid)
	if "full_path" in photo:
		photo["full_path"] = f"{folder}/{photo['full_path']}"
	for name in ("display.webp", "alternate.webp"):
		asset = tmp_path / "site_src" / folder / name
		asset.parent.mkdir(parents=True, exist_ok=True)
		asset.touch()
	data = tmp_path / "data/show_media.yml"
	data.parent.mkdir()
	data.write_text(yaml.safe_dump({show.id: {"images": [photo]}}), encoding="utf-8")

	with pytest.raises(ValueError, match=r"one|1600"):
		photo_module["load_media"](tmp_path, [show])


def test_display_plan_credits_each_name_once_and_hides_drawing_notes() -> None:
	page = (SHOWS_DIR / "2026-11-downers_grove/index.md").read_text(encoding="utf-8")
	region = page.split("<!-- BEGIN GENERATED: show-layout -->")[1].split("<!-- END GENERATED: show-layout -->")[0]
	tree = markdown_it.tree.SyntaxTreeNode(markdown_it.MarkdownIt().parse(region))
	notes = [node.content for node in tree.children if node.type == "html_block" and node.content.startswith("<!--")]
	assert any("Roger Snow" in note and "Builder areas:" in note for note in notes)
	visible = prose(tree).split()
	assert "revision" not in visible and "areas" not in visible
	# Matt brought two displays. Each Scott brought one.
	credits = [node.content for node in tree.walk() if node.type == "text" and "Scott" in node.content]
	assert len(credits) == 1
	names = credits[0].removesuffix(".").split(", ")
	assert names.count("Matt") == 1
	assert [name for name in names if name.startswith("Scott")] == ["Scott H.", "Scott R."]


@pytest.mark.parametrize("show", CATALOG, ids=lambda show: show.id)
def test_individual_show_markdown(show: shows.Show) -> None:
	body, _ = mkdocs.utils.meta.get_data((SHOWS_DIR / show.id / "index.md").read_text(encoding="utf-8"))
	parser = markdown_it.MarkdownIt()
	tree = markdown_it.tree.SyntaxTreeNode(parser.parse(body))
	headings = [prose(node) for node in tree.children if node.tag == "h1"]
	assert len(headings) == 1 and words(show.name) in headings[0], f"Identify {show.name} in one main heading"
	facts = re.search(r'^<div class="show-intro__facts" markdown="1">\s*([\s\S]*?)^</div>', body, re.MULTILINE)
	assert facts is not None, "Open with a date and venue summary"
	intro = markdown_it.tree.SyntaxTreeNode(parser.parse(facts.group(1)))
	intro_text = " " + " ".join(headings + [prose(node) for node in intro.children]) + " "

	date = shows._label(show)
	assert f" {words(date)} " in re.sub(r"\b(to|through) ", "", intro_text), f"Check the public dates: {date}"
	intro_facts = (
		show.venue["name"], show.venue.get("city"), show.venue.get("address"), show.data.get("hours"),
	)
	for fact in intro_facts:
		if fact:
			assert f" {words(fact)} " in intro_text, f"Include the catalog detail in the summary: {fact}"
	if not shows.is_public(show):
		assert re.search(r"\bmembers? only\b", intro_text), "Explain the host's members-only admission"

	paragraphs = [prose(node) for node in tree.walk() if node.type in {"paragraph", "heading"}]
	layout_style = show.data.get("layout_style")
	if layout_style and "<!-- BEGIN GENERATED: show-layout -->" not in body:
		assert f" {words(layout_style)} " in " " + " ".join(paragraphs) + " "
	for field, unit in {
		"members_exhibiting": r"\b(members?|exhibitors?|builders?)\b",
		"track_feet": r"\b(feet|foot|ft)\b",
	}.items():
		value = show.data.get(field)
		if value is not None:
			assert any(str(value) in p.split() and re.search(unit, p) for p in paragraphs), f"Check {field}: {value}"
	planned_track = show.data.get("planned_main_track_feet")
	if planned_track is not None:
		assert planned_track > 0 and planned_track % 10 == 0, (
			"Round planned main-track estimates to a positive multiple of 10 feet"
		)
		layout_section = re.search(r"^## [^\n]+ \{#display-plan\}\n([\s\S]*?)(?=^## |\Z)", body, re.MULTILINE)
		assert layout_section is not None, "Keep the existing link to the show layout working"
		assert f"assets/images/shows/{show.id}/layout.svg" in layout_section.group(1)
		assert re.search(
			rf"\b(?:about|approximately)\s+{planned_track}\b[^\n]*(?:feet|foot|ft)\b",
			layout_section.group(1),
			re.IGNORECASE,
		), f"State the planned main-track estimate in feet: {planned_track}"

	resources = markdown_it.tree.SyntaxTreeNode(parser.parse(body.partition("\n## External links\n")[2]))
	links = {node.attrs["href"] for node in resources.walk() if node.type == "link"}
	host_urls = [link["url"] for link in show.data.get("host_links", [])]
	if show.data.get("host_url"):
		host_urls.append(show.data["host_url"])
	for url in host_urls:
		assert url in links, f"Link to the host listing in External links: {url}"
	for image in (node for node in tree.walk() if node.type == "image"):
		assert image.content.strip(), f"Describe the show image: {image.attrs['src']}"
