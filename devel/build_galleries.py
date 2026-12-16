"""Render curated build-theme galleries from the central show-media catalog."""

from html import escape
import pathlib

import yaml

from site_hooks.photo_attribution import attribution_html, has_rich_attribution, validate_photo_attribution


def load_galleries(root: pathlib.Path, media: dict) -> dict[str, list[dict]]:
	"""Resolve each curated theme path to its one authoritative image record."""
	path = root / "data" / "build_galleries.yml"
	with path.open(encoding="utf-8") as stream:
		raw = yaml.safe_load(stream) or {}
	if not isinstance(raw, dict):
		raise ValueError("build galleries must be a mapping of page IDs")
	photos = {}
	for show_id, entry in media.items():
		for image in (*entry.get("images", []), *entry.get("archive_images", [])):
			image_path = image["path"]
			if image_path in photos:
				raise ValueError(f"build gallery image appears twice in show media: {image_path}")
			photos[image_path] = {**image, "show_id": show_id, "show_title": entry.get("title")}
	resolved = {}
	for page_id, gallery in raw.items():
		if not isinstance(page_id, str) or not isinstance(gallery, dict):
			raise ValueError("each build gallery needs a page ID and mapping")
		paths = gallery.get("images", [])
		club_images = gallery.get("club_images", [])
		if not isinstance(paths, list) or not isinstance(club_images, list) or not (paths or club_images):
			raise ValueError(f"{page_id}: build gallery needs at least one image")
		club_paths = []
		for image in club_images:
			if not isinstance(image, dict):
				raise ValueError(f"{page_id}: club build image needs a mapping")
			image_path = image.get("path")
			if not isinstance(image_path, str):
				raise ValueError(f"{page_id}: club build image needs an assets/images/club path")
			club_paths.append(image_path)
		if len([*paths, *club_paths]) != len(set([*paths, *club_paths])):
			raise ValueError(f"{page_id}: build gallery repeats an image")
		try:
			resolved_gallery = [photos[image_path] for image_path in paths]
		except KeyError as exc:
			raise ValueError(f"{page_id}: unknown build gallery image `{exc.args[0]}`") from exc
		for image in club_images:
			image_path = image.get("path")
			if not image_path.startswith("assets/images/club/"):
				raise ValueError(f"{page_id}: club build image needs an assets/images/club path")
			if not (root / "site_src" / image_path).is_file():
				raise ValueError(f"{page_id}: missing club build image `{image_path}`")
			for key in ("alt", "caption", "credit"):
				if not isinstance(image.get(key), str) or not image[key].strip():
					raise ValueError(f"{page_id}: club build image needs `{key}`")
			if not all(isinstance(image.get(key), int) and image[key] > 0 for key in ("width", "height")):
				raise ValueError(f"{page_id}: club build image needs positive dimensions")
			if image["width"] > 1600 or image["height"] > 1600:
				raise ValueError(f"{page_id}: club build image exceeds the 1600-pixel cap")
			validate_photo_attribution(image, f"{page_id}: club build image `{image_path}`")
			resolved_gallery.append(image)
		resolved[page_id] = resolved_gallery
	return resolved


def gallery_markdown(gallery: list[dict], shows_by_id: dict) -> str:
	"""Return the linked, credited figure grid for one curated build theme."""
	figures = []
	for index, image in enumerate(gallery):
		if "show_id" not in image:
			figures.append(_club_figure(image, index))
			continue
		show = shows_by_id.get(image["show_id"])
		if show is None:
			raise ValueError(f"build gallery image needs catalog show `{image['show_id']}`")
		show_path = f"../shows/{show.id}/index.md"
		show_title = image.get("show_title")
		if show_title is None:
			show_title = show.name
		title = f"{show_title}, {show.start.strftime('%B %Y')}"
		caption_parts = [f"From [{escape(title)}]({show_path}).", *_attribution_caption_parts(image)]
		figures.append(_photo_figure(image, index, caption_parts))
	return '<div class="show-gallery build-photo-gallery" markdown="1">\n\n' + "\n\n".join(figures) + "\n\n</div>\n"


def _club_figure(image: dict, index: int) -> str:
	"""Render a reviewed club build photo that belongs to the theme without a show link."""
	return _photo_figure(image, index, _attribution_caption_parts(image))


def _attribution_caption_parts(image: dict) -> list[str]:
	"""Return escaped caption and attribution markup for any reviewed gallery photo."""
	caption_parts = []
	if caption := image.get("caption"):
		caption_parts.append(escape(caption))
	if has_rich_attribution(image):
		caption_parts.append(attribution_html(image))
	elif credit := image.get("credit"):
		caption_parts.append(f"Credit: {escape(credit)}.")
	return caption_parts


def _photo_figure(image: dict, index: int, caption_parts: list[str]) -> str:
	"""Render one responsive, full-photo-link gallery figure with its supplied caption."""
	attributes = f'width="{image["width"]}" height="{image["height"]}"'
	if index:
		attributes += ' loading="lazy"'
	return (
		'<figure markdown="1">\n\n'
		f"[![{escape(image['alt'])}](../{escape(image['path'])}){{ {attributes} }}](../{escape(image['path'])})\n\n"
		f'<figcaption markdown="1"><em>{" ".join(caption_parts)}</em></figcaption>\n\n'
		"</figure>"
	)
