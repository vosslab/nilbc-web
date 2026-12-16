"""Keep visitor facts in individually written show pages consistent with the catalog."""

import re
import runpy
import pathlib
import subprocess

import yaml
import markdown_it
import markdown_it.tree
import mkdocs.utils.meta
import pytest

import file_utils
import site_hooks.shows as shows


SHOWS_DIR = shows.ROOT / "site_src" / "shows"
CATALOG = shows.catalog(include_unlisted=True)


def words(text: str) -> str:
	return " ".join(re.findall(r"\d+\.\d+|\w+", text.casefold()))


def prose(node: markdown_it.tree.SyntaxTreeNode) -> str:
	return words(" ".join(child.content for child in node.walk() if child.type == "text"))


def test_show_directories_match_the_catalog() -> None:
	pages = {page.parent.name for page in SHOWS_DIR.glob("*/index.md")}
	assert pages == {show.id for show in CATALOG}, "Keep one individual page per catalog entry"


def test_tracked_webp_filenames_describe_the_image_subject() -> None:
	"""Keep public image URLs understandable for maintainers and source review."""
	repo_root = pathlib.Path(file_utils.get_repo_root())
	is_opaque = runpy.run_path(str(repo_root / "devel" / "show_photos.py"))["has_opaque_webp_name"]
	tracked = subprocess.check_output(
		["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", "*.webp"], cwd=repo_root,
	).decode().split("\0")
	violations = [
		relative for relative in sorted(set(tracked))
		if is_opaque(pathlib.PurePosixPath(relative)) and (repo_root / relative).is_file()
	]
	assert not violations, "Rename these WebPs for their visible subjects and update their references\n" + (
		"\n".join(violations)
	)


@pytest.mark.parametrize(("filename", "opaque"), [
	("img_0098.webp", True),
	("geneva_2011_img_0169.webp", True),
	("brickshelf_20798_203688.webp", True),
	("graveyard_9a188ce6c357_1.webp", True),
	("green_steam_locomotive.webp", False),
	("r2_d2_model.webp", False),
	("ela_2017_table_plan.webp", False),
])
def test_opaque_webp_name_detection(filename: str, opaque: bool) -> None:
	"""Accept meaningful model numbers and event years alongside words."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	assert photo_module["has_opaque_webp_name"](pathlib.PurePosixPath(filename)) is opaque


@pytest.mark.parametrize(("old_text", "visitor_text"), [
	(None, "Sat: Morning and afternoon"), ("Sun: Afternoon", "Sat: Morning and afternoon"),
	("Sun: Afternoon", None), (None, None),
])
def test_sync_visitor_periods_preserves_unrelated_show_content(
	old_text: str | None, visitor_text: str | None,
) -> None:
	root = pathlib.Path(file_utils.get_repo_root())
	generator = runpy.run_path(str(root / "devel" / "generate_content.py"))
	sync = generator["show_hours_markdown"]
	page = (
		'<div class="show-intro__facts" markdown="1">\n\n'
		'**April 3, 2027**\n\nAddress\n\n**Admission**<br>\nFree.{hours}\n\n</div>\n\n'
		'## Story\n\nPhotos and visitor information from the host.\n'
	)
	label = "\n\n**Visitor hours**<br>\n"
	before = page.format(hours=label + old_text if old_text else "")
	expected = page.format(hours=label + visitor_text if visitor_text else "")
	after = sync(before, visitor_text)
	assert after == expected
	assert sync(after, visitor_text) == after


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


def test_linked_photo_attribution_stays_with_each_show_figure() -> None:
	"""Keep reusable licensed photos credited without a duplicate gallery footer."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	photo = {
		"path": "photos/display.webp", "alt": "LEGO display", "width": 800, "height": 600,
		"caption": "Display overview.", "credit": "Example photographer",
		"source_url": "https://example.org/photo", "license": "CC BY-SA 2.0",
		"license_url": "https://creativecommons.org/licenses/by-sa/2.0/",
		"changes": "Resized and converted to WebP.",
	}
	regions = photo_module["show_photo_regions"]({"show": {"images": [photo]}})["show"]
	figure = regions["show-photos"]
	assert 'Photo by <a href="https://example.org/photo">Example photographer</a>' in figure
	assert '(<a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>).' in figure
	assert "Resized and converted to WebP." in figure
	assert "show-photo-credit" not in regions


def test_cross_show_gallery_keeps_linked_photo_attribution() -> None:
	"""The archive gallery keeps the license record when it reuses a marked photo."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	show = type("Show", (), {
		"id": "sample", "name": "Sample Library", "start": __import__("datetime").date(2026, 1, 1), "data": {},
	})
	image = {
		"path": "assets/images/shows/sample/photos/display.webp", "alt": "LEGO display",
		"width": 800, "height": 600, "gallery": True, "credit": "A & B <Photos>",
		"source_url": "https://example.org/photo?a=1&b=2", "license": "CC BY-SA 2.0",
		"source_title": "Display <overview>",
		"license_url": "https://creativecommons.org/licenses/by-sa/2.0/",
		"changes": "Resized and converted to WebP.",
	}
	markdown = photo_module["gallery_markdown"]([show], {"sample": {"images": [image]}})
	assert 'href="https://example.org/photo?a=1&amp;b=2"' in markdown
	assert "A &amp; B &lt;Photos&gt;" in markdown
	assert ">Display &lt;overview&gt;</a>" in markdown
	assert "CC BY-SA 2.0" in markdown and "Resized and converted to WebP." in markdown


@pytest.mark.parametrize(("attribution", "message"), [
	({"credit": "Example photographer", "source_url": "file:///tmp/photo"}, "HTTP\\(S\\) URL"),
	({"credit": "Example photographer", "license": "CC BY-SA 2.0"}, "license and license_url"),
	({"credit": "Example photographer", "changes": "Resized."}, "linked attribution needs a source_url"),
	({"changes": "<em>resized</em>"}, "linked attribution needs a non-empty credit"),
])
def test_show_photo_linked_attribution_requires_safe_complete_fields(
	tmp_path: pathlib.Path, attribution: dict[str, str], message: str,
) -> None:
	"""Reject unsafe links and incomplete public photo license records."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	show = CATALOG[0]
	path = f"assets/images/shows/{show.id}/photos/display_{show.start.year}.webp"
	asset = tmp_path / "site_src" / path
	asset.parent.mkdir(parents=True)
	asset.touch()
	data = tmp_path / "data" / "show_media.yml"
	data.parent.mkdir()
	photo = {"path": path, "alt": "LEGO display", "width": 800, "height": 600, **attribution}
	data.write_text(yaml.safe_dump({show.id: {"images": [photo]}}), encoding="utf-8")

	with pytest.raises(ValueError, match=message):
		photo_module["load_media"](tmp_path, [show])


def test_flyer_leads_while_first_show_photo_remains_in_gallery() -> None:
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	image = {"path": "display.webp", "alt": "LEGO display", "width": 800, "height": 600}
	flyer = {**image, "path": "flyer.webp", "alt": "Original show flyer", "caption": "Show flyer.", "credit": "NILTC"}
	regions = photo_module["show_photo_regions"]({"show": {"flyer": flyer, "images": [image]}})["show"]
	lead = regions["show-photos"]
	gallery = regions["show-photo-gallery"]
	assert 'show-photo--flyer' in lead and 'Credit: NILTC.' in lead
	assert 'display.webp' in gallery and 'flyer.webp' not in gallery


@pytest.mark.parametrize(("invalid", "message"), [
	({"full_path": "alternate.webp"}, "one WebP"),
	({"width": 1601}, "1600"),
	({"height": 1601}, "1600"),
	({"path": "display.webp"}, "capture year"),
	({"capture_year": "2019"}, "integer capture year"),
])
def test_show_photo_catalog_enforces_export_contract(
	tmp_path: pathlib.Path, invalid: dict, message: str,
) -> None:
	"""Require a single bounded WebP with the verified capture year in its filename."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	show = CATALOG[0]
	folder = f"assets/images/shows/{show.id}/photos"
	photo = {"path": f"display_{show.start.year}.webp", "alt": "LEGO display", "width": 1600, "height": 1200}
	photo.update(invalid)
	photo["path"] = f"{folder}/{photo['path']}"
	if "full_path" in photo:
		photo["full_path"] = f"{folder}/{photo['full_path']}"
	asset = tmp_path / "site_src" / photo["path"]
	asset.parent.mkdir(parents=True)
	asset.touch()
	data = tmp_path / "data/show_media.yml"
	data.parent.mkdir()
	data.write_text(yaml.safe_dump({show.id: {"images": [photo]}}), encoding="utf-8")

	with pytest.raises(ValueError, match=message):
		photo_module["load_media"](tmp_path, [show])


@pytest.mark.parametrize(("stems", "message"), [
	(("first", "first"), "repeats the registered public photo path"),
	(("first", "second"), "duplicates the public photo bytes"),
])
def test_show_photo_catalog_rejects_duplicate_public_photos(
	tmp_path: pathlib.Path, stems: tuple[str, str], message: str,
) -> None:
	"""Register each public show photograph once, including retained archive photos."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	show = CATALOG[0]
	folder = f"assets/images/shows/{show.id}/photos"
	photos = []
	filenames = tuple(f"{stem}_{show.start.year}.webp" for stem in stems)
	for filename in filenames:
		path = f"{folder}/{filename}"
		photos.append({"path": path, "alt": "LEGO display", "width": 1600, "height": 1200})
		asset = tmp_path / "site_src" / path
		asset.parent.mkdir(parents=True, exist_ok=True)
		asset.write_bytes(b"same public photo")
	data = tmp_path / "data/show_media.yml"
	data.parent.mkdir()
	data.write_text(yaml.safe_dump({show.id: {"images": [photos[0]], "archive_images": [photos[1]]}}), encoding="utf-8")

	with pytest.raises(ValueError, match=message) as error:
		photo_module["load_media"](tmp_path, [show])
	assert all(filename in str(error.value) for filename in filenames)


@pytest.mark.parametrize(("filename", "valid"), [
	("step_01_tail_base.webp", True),
	("step-01.webp", False),
	("step-1.webp", False),
	("overview.webp", False),
])
def test_public_matchstick_instruction_image_paths_are_explicitly_validated(
	tmp_path: pathlib.Path, filename: str, valid: bool,
) -> None:
	"""Keep the published Matchstick instructions in their dedicated image namespace."""
	photo_module = runpy.run_path(str(shows.ROOT / "devel" / "show_photos.py"))
	asset = tmp_path / "site_src" / "assets" / "images" / "matchstick" / "instructions" / filename
	asset.parent.mkdir(parents=True)
	asset.touch()
	media_path = tmp_path / "data" / "show_media.yml"
	media_path.parent.mkdir()
	media_path.write_text("{}\n", encoding="utf-8")

	if valid:
		assert photo_module["load_media"](tmp_path, [CATALOG[0]]) == {}
	else:
		with pytest.raises(ValueError, match="subject-based|invalid location"):
			photo_module["load_media"](tmp_path, [CATALOG[0]])


def test_venue_photo_uses_configured_subject_filename(tmp_path: pathlib.Path) -> None:
	"""Use the configured photo even when its filename differs from the venue identifier."""
	venue_photos = runpy.run_path(str(shows.ROOT / "devel" / "venue_photos.py"))
	show = next(show for show in CATALOG if show.venue_id == "ahml")
	path = "assets/images/venues/arlington_heights_memorial_library_2020.webp"
	photo = {
		"path": path, "title": "Arlington Heights Memorial Library", "alt": "Library exterior",
		"year": 2020, "credit": "Example photographer", "source_url": "https://example.org/photo",
		"license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/",
		"width": 1600, "height": 1000,
	}
	asset = tmp_path / "site_src" / path
	asset.parent.mkdir(parents=True)
	asset.touch()
	catalog_path = tmp_path / "data" / "venue_photos.yml"
	catalog_path.parent.mkdir()
	catalog_path.write_text(yaml.safe_dump({show.venue_id: photo}), encoding="utf-8")
	selected = venue_photos["load_venue_photos"](tmp_path, [show])[show.venue_id]
	markup = venue_photos["venue_photo_markdown"](show, selected)
	assert f'href="../../{path}"' in markup and f'src="../../{path}"' in markup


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
	visitor_text = show.visitor_periods_text(short_days=True) or show.data.get("archived_hours")
	intro_facts = (show.venue["name"], show.venue.get("city"), show.venue.get("address"), visitor_text)
	for fact in intro_facts:
		if fact:
			assert f" {words(fact)} " in intro_text, f"Include the catalog detail in the summary: {fact}"
	if source_hours := show.data.get("source_hours"):
		assert f" {words(str(source_hours))} " not in intro_text, "Publish broad visitor periods"
	if not shows.is_public(show):
		assert re.search(r"\bmembers? only\b", intro_text), "Explain the host's members-only admission"

	paragraphs = [prose(node) for node in tree.walk() if node.type in {"paragraph", "heading"}]
	layout_style = show.data.get("layout_style")
	if layout_style and "<!-- BEGIN GENERATED: show-layout -->" not in body:
		assert f" {words(layout_style)} " in " " + " ".join(paragraphs) + " "
	for field, unit in {
		"members_exhibiting": r"\b(members?|exhibitors?|builders?)\b",
		"track_feet": r"\babout \d+ feet\b",
	}.items():
		value = show.data.get(field)
		if value is not None:
			assert any(str(value) in p.split() and re.search(unit, p) for p in paragraphs), f"Check {field}: {value}"
	if "<!-- BEGIN GENERATED: show-layout -->" in body:
		assert "track_feet" not in show.data, "Use the generated plan instead of a reported length"
		layout_region = body.partition("<!-- BEGIN GENERATED: show-layout -->")[2]
		layout_region = layout_region.partition("<!-- END GENERATED: show-layout -->")[0]
		assert f"assets/images/shows/{show.id}/layout.svg" in layout_region

	resources = markdown_it.tree.SyntaxTreeNode(parser.parse(body.partition("\n## External links\n")[2]))
	links = {node.attrs["href"] for node in resources.walk() if node.type == "link"}
	host_urls = [link["url"] for link in show.data.get("host_links", [])]
	if show.data.get("host_url"):
		host_urls.append(show.data["host_url"])
	for url in host_urls:
		assert url in links, f"Link to the host listing in External links: {url}"
	for image in (node for node in tree.walk() if node.type == "image"):
		assert image.content.strip(), f"Describe the show image: {image.attrs['src']}"
