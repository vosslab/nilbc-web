#!/usr/bin/env python3
"""Regenerate tracked collection content from the club's YAML catalogs."""

import argparse
import pathlib
import subprocess
import sys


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


def generated_outputs(root: pathlib.Path) -> dict[pathlib.Path, str]:
	"""Render and validate every output before writing any file."""
	import site_hooks.builder_profiles
	import site_hooks.glossary
	import site_hooks.news
	import site_hooks.shows
	import show_photos

	shows = site_hooks.shows.catalog()
	media = show_photos.load_media(root, shows)
	regions = (
		("site_src/shows/gallery.md", "show-gallery", show_photos.gallery_markdown(shows, media)),
		("site_src/news/index.md", "press-coverage", site_hooks.news.press_markdown()),
		("site_src/news/index.md", "social-links", site_hooks.news.social_markdown()),
		("site_src/glossary/index.md", "glossary", site_hooks.glossary.glossary_markdown()),
		(
			"site_src/builds/builder-profiles/index.md", "builder-profiles",
			site_hooks.builder_profiles.profiles_markdown(),
		),
	)
	outputs = {}
	for relative_path, name, content in regions:
		path = root / relative_path
		markdown = outputs[path] if path in outputs else path.read_text(encoding="utf-8")
		outputs[path] = replace_region(markdown, name, content)
	photo_regions = show_photos.show_photo_regions(media)
	photo_marker = "<!-- BEGIN GENERATED: show-photos -->"
	for path in (root / "site_src" / "shows").glob("*/index.md"):
		markdown = path.read_text(encoding="utf-8")
		show_id = path.parent.name
		if show_id in photo_regions or photo_marker in markdown:
			outputs[path] = replace_region(markdown, "show-photos", photo_regions.get(show_id, ""))
	outputs[root / "mkdocs_social.yml"] = site_hooks.news.footer_config()
	return outputs


def main() -> None:
	"""Update tracked content, or report stale outputs during local review."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--check", action="store_true", help="Report stale files without writing")
	args = parser.parse_args()
	result = subprocess.run(
		["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True,
	)
	root = pathlib.Path(result.stdout.strip())
	sys.path.insert(0, str(root))
	outputs = generated_outputs(root)
	changed = [
		path for path, content in outputs.items()
		if not path.exists() or path.read_text(encoding="utf-8") != content
	]
	if args.check and changed:
		stale = ", ".join(str(path.relative_to(root)) for path in changed)
		raise ValueError(f"Regenerate local content with devel/generate_content.py: {stale}")
	for path in changed:
		path.write_text(outputs[path], encoding="utf-8")
		print(f"Updated {path.relative_to(root)}")
	if not changed:
		print("Generated collection content is current.")


if __name__ == "__main__":
	main()
