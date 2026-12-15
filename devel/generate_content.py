#!/usr/bin/env python3
"""Regenerate tracked collection content from the club's YAML catalogs."""

import argparse
import html
import pathlib
import re
import subprocess
import sys


SHOW_FACTS = re.compile(r'^<div class="show-intro__facts" markdown="1">\n\n(.*?)\n\n</div>$', re.M | re.S)
VISITOR_HOURS_LABEL = "**Visitor hours**<br>"


#============================================
def show_hours_markdown(markdown: str, hours: str | None) -> str:
	"""Sync just the visitor-hours paragraph in a show page's facts block."""
	facts = SHOW_FACTS.search(markdown)
	if facts is None:
		raise ValueError("Show page needs a show-intro__facts block")
	paragraphs = facts.group(1).split("\n\n")
	hours_text = html.escape(" ".join((hours or "").split()), quote=False)
	replacement = [f"{VISITOR_HOURS_LABEL}\n{hours_text}"] if hours_text else []
	for index, paragraph in enumerate(paragraphs):
		if paragraph.split("\n", 1)[0] == VISITOR_HOURS_LABEL:
			paragraphs[index:index + 1] = replacement
			break
	else:
		paragraphs.extend(replacement)
	start, end = facts.span(1)
	return markdown[:start] + "\n\n".join(paragraphs) + markdown[end:]


def replace_region(markdown: str, name: str, content: str) -> str:
	"""Replace one generated region while preserving the page's authored prose."""
	begin = f"<!-- BEGIN GENERATED: {name} -->"
	end = f"<!-- END GENERATED: {name} -->"
	if markdown.count(begin) != 1 or markdown.count(end) != 1:
		raise ValueError(f"Expected one begin/end pair for {name}")
	before, remainder = markdown.split(begin)
	_, after = remainder.split(end)
	result = before + begin + "\n\n" + content.strip() + "\n\n" + end + after
	return result


def show_layout_markdown(show_id: str, layout: object, rendered: object, main_track_feet: int | None) -> str:
	"""Return the public embed for one generated display plan."""
	labels = getattr(layout, "labels", ())
	exhibitors = getattr(layout, "exhibitors", ())
	credits = (*labels, *exhibitors)
	description = getattr(layout, "description")
	revision = html.escape(getattr(layout, "revision"), quote=False)
	width = getattr(rendered, "width")
	height = getattr(rendered, "height")
	path = f"../../assets/images/shows/{show_id}/layout.svg"
	image = f"[![{description}]({path}){{ width=\"{width}\" height=\"{height}\" loading=\"lazy\" }}]({path})"
	if main_track_feet is not None:
		image = f"The layout plan shows about {main_track_feet} feet of main track.\n\n{image}"
	note = f"Simplified from Roger Snow's drawing (revision {revision}). [Open full-size plan]({path})."
	if labels:
		names = ", ".join(label.first_name for label in labels)
		note += f" Builder areas: {names.removesuffix('.')}."
	if credits:
		import show_layouts.model
		members = show_layouts.model.member_roster(credits)
		image += f"\n\n### Members with a display {{#members-on-the-display-plan}}\n\n{members.removesuffix('.')}."
	return f"{image}\n\n<!-- {note} -->"


def show_layout_outputs(
	root: pathlib.Path, show_ids: set[str] | None, prior_outputs: dict[pathlib.Path, str] | None = None,
	preview_dir: pathlib.Path | None = None,
) -> dict[pathlib.Path, str]:
	"""Render checked-in layout sources without changing pages that lack one."""
	data_dir = root / "data" / "show_layouts"
	assets_path = data_dir / "planner_assets.json"
	sources = sorted(data_dir.glob("*.yml")) if data_dir.exists() else []
	if not sources:
		return {}
	if not assets_path.exists():
		raise ValueError("Layout YAML sources require data/show_layouts/planner_assets.json")
	available_ids = {source.stem for source in sources}
	if show_ids is not None:
		unknown_ids = show_ids - available_ids
		if unknown_ids:
			unknown = ", ".join(sorted(unknown_ids))
			raise ValueError(f"No layout YAML for: {unknown}")
	import show_layouts.footage
	import show_layouts.model
	import show_layouts.palette
	import show_layouts.svg
	import show_layouts.track

	assets = show_layouts.track.load_planner_assets(assets_path)
	palette_path = root / "data/show_layout_palettes.yml"
	schemes = show_layouts.palette.SCHEMES if preview_dir is not None else (None,)
	palettes = [show_layouts.palette.load_palette(palette_path, name) for name in schemes]
	outputs = {}
	prior_outputs = prior_outputs or {}
	for source in sources:
		show_id = source.stem
		if show_ids is not None and show_id not in show_ids:
			continue
		layout = show_layouts.model.load_layout(source)
		if preview_dir is not None:
			for palette in palettes:
				rendered = show_layouts.svg.render_svg(layout, assets, palette)
				outputs[preview_dir / f"{show_id}-{palette.name}.svg"] = rendered.svg
			continue
		rendered = show_layouts.svg.render_svg(layout, assets, palettes[0])
		page = root / "site_src" / "shows" / show_id / "index.md"
		if not page.exists():
			raise ValueError(f"{source.relative_to(root)} has no matching show page")
		markdown = outputs.get(page, prior_outputs.get(page, page.read_text(encoding="utf-8")))
		main_track_feet = show_layouts.footage.rounded_main_track_feet(layout, assets)
		embed = show_layout_markdown(show_id, layout, rendered, main_track_feet)
		outputs[page] = replace_region(markdown, "show-layout", embed)
		outputs[root / "site_src" / "assets" / "images" / "shows" / show_id / "layout.svg"] = rendered.svg
	return outputs


def generated_outputs(
	root: pathlib.Path, show_ids: set[str] | None = None, *, hours_only: bool = False,
) -> dict[pathlib.Path, str]:
	"""Render and validate every output before writing any file."""
	import site_hooks.shows

	shows = site_hooks.shows.catalog(include_unlisted=True)
	outputs = {}
	for show in shows:
		path = root / "site_src" / "shows" / show.id / "index.md"
		markdown = path.read_text(encoding="utf-8")
		hours = show.visitor_periods_text(short_days=True) or show.data.get("archived_hours")
		try:
			updated = show_hours_markdown(markdown, hours)
		except ValueError as exc:
			raise ValueError(f"{path.relative_to(root)}: {exc}") from exc
		if updated != markdown:
			outputs[path] = updated
	if hours_only:
		return outputs

	import site_hooks.builder_profiles
	import site_hooks.glossary
	import site_hooks.news
	import build_galleries
	import show_photos
	import venue_photos

	media = show_photos.load_media(root, shows)
	build_galleries_data = build_galleries.load_galleries(root, media)
	venue_media = venue_photos.load_venue_photos(root, shows)
	listed_shows = site_hooks.shows.catalog()
	regions = (
		("site_src/shows/gallery.md", "show-gallery", show_photos.gallery_markdown(listed_shows, media)),
		("site_src/news/index.md", "press-coverage", site_hooks.news.press_markdown()),
		("site_src/news/index.md", "social-links", site_hooks.news.social_markdown()),
		("site_src/glossary/index.md", "glossary", site_hooks.glossary.glossary_markdown()),
		(
			"site_src/builds/builder-profiles/index.md", "builder-profiles",
			site_hooks.builder_profiles.profiles_markdown(),
		),
	)
	for relative_path, name, content in regions:
		path = root / relative_path
		markdown = outputs[path] if path in outputs else path.read_text(encoding="utf-8")
		outputs[path] = replace_region(markdown, name, content)
	shows_by_id = {show.id: show for show in shows}
	for page_id, gallery in build_galleries_data.items():
		path = root / "site_src" / "builds" / f"{page_id}.md"
		if not path.exists():
			raise ValueError(f"build gallery needs page `site_src/builds/{page_id}.md`")
		markdown = outputs[path] if path in outputs else path.read_text(encoding="utf-8")
		outputs[path] = replace_region(markdown, "build-gallery", build_galleries.gallery_markdown(gallery, shows_by_id))
	photo_regions = show_photos.show_photo_regions(media)
	for path in (root / "site_src" / "shows").glob("*/index.md"):
		markdown = outputs[path] if path in outputs else path.read_text(encoding="utf-8")
		show_id = path.parent.name
		show_regions = photo_regions.get(show_id, {}).copy()
		for name in ("show-photos", "show-photo-gallery", "show-photo-credit"):
			if f"<!-- BEGIN GENERATED: {name} -->" in markdown:
				show_regions.setdefault(name, "")
		has_calendar = "<!-- BEGIN GENERATED: show-calendar -->" in markdown
		has_venue_photo = any(
			f"<!-- BEGIN GENERATED: {name} -->" in markdown for name in ("venue-photo", "venue-photo-credit")
		)
		if has_calendar or has_venue_photo:
			show = shows_by_id.get(show_id)
			if show is None:
				raise ValueError(f"generated show region needs catalog show `{show_id}`")
		if has_calendar:
			show_regions["show-calendar"] = site_hooks.shows.show_calendar_html(show)
		if has_venue_photo:
			photo = venue_media.get(show.venue_id)
			if photo is None:
				raise ValueError(f"{show_id}: venue-photo region needs data for `{show.venue_id}`")
			show_regions["venue-photo"] = venue_photos.venue_photo_markdown(show, photo)
			show_regions["venue-photo-credit"] = venue_photos.venue_photo_credit(photo)
		for name, content in show_regions.items():
			markdown = replace_region(markdown, name, content)
		if show_regions:
			outputs[path] = markdown
	outputs.update(show_layout_outputs(root, show_ids, outputs))
	outputs[root / "mkdocs_social.yml"] = site_hooks.news.footer_config()
	return outputs


def main() -> None:
	"""Update tracked content, or report stale outputs during local review."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--check", action="store_true", help="Report stale files without writing")
	parser.add_argument("--show-hours", action="store_true", help="Sync only show page visitor hours")
	parser.add_argument(
		"--show-layout", nargs="*", metavar="SHOW_ID",
		help="Regenerate one or more display plans, or every checked-in layout source",
	)
	parser.add_argument(
		"--preview-palettes", type=pathlib.Path, metavar="DIRECTORY",
		help="Write one standalone SVG per color scheme to this directory",
	)
	args = parser.parse_args()
	if args.show_hours and (args.show_layout is not None or args.preview_palettes is not None):
		parser.error("--show-hours cannot be combined with layout options")
	result = subprocess.run(
		["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True,
	)
	root = pathlib.Path(result.stdout.strip())
	sys.path.insert(0, str(root))
	show_ids = None if not args.show_layout else set(args.show_layout)
	if args.preview_palettes is not None:
		outputs = show_layout_outputs(root, show_ids, preview_dir=args.preview_palettes)
	elif args.show_layout is None:
		outputs = generated_outputs(root, hours_only=args.show_hours)
	else:
		outputs = show_layout_outputs(root, show_ids)
	changed = [
		path for path, content in outputs.items()
		if not path.exists() or path.read_text(encoding="utf-8") != content
	]
	if args.check and changed:
		stale = ", ".join(str(path.relative_to(root) if path.is_relative_to(root) else path) for path in changed)
		command = "devel/generate_content.py --show-hours" if args.show_hours else "devel/generate_content.py"
		raise ValueError(f"Regenerate local content with {command}: {stale}")
	for path in changed:
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_text(outputs[path], encoding="utf-8")
		print(f"Updated {path.relative_to(root) if path.is_relative_to(root) else path}")
	if not changed:
		print("Show page visitor hours are current." if args.show_hours else "Generated collection content is current.")


if __name__ == "__main__":
	main()
