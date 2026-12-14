"""Validate and render the check-in-ready show photographs and photo gallery."""

from html import escape
import pathlib
import re
from urllib.parse import urlparse

from site_hooks.shows import Show, show_media


def load_media(root: pathlib.Path, shows: list[Show]) -> dict:
	"""Read the photo catalog and validate its public assets before generation."""
	media = show_media(root)
	image_root = root / "site_src" / "assets" / "images"
	valid_ids = {show.id for show in shows}
	venue_ids = {show.venue_id for show in shows}
	if image_root.exists():
		for asset in image_root.rglob("*"):
			if not asset.is_file():
				continue
			relative = asset.relative_to(image_root).parts
			valid_shared_image = len(relative) == 2 and relative[0] in {"brand", "builders", "club", "standards"}
			valid_layout = (
				len(relative) == 3
				and relative[0] == "shows"
				and relative[1] in valid_ids
				and relative[2] == "layout.svg"
			)
			valid_photo = len(relative) == 4 and relative[0] == "shows" and relative[1] in valid_ids and relative[2] == "photos"
			valid_venue_photo = (
				len(relative) == 2
				and relative[0] == "venues"
				and relative[1].endswith(".webp")
				and relative[1].removesuffix(".webp") in venue_ids
			)
			valid_matchstick_instruction = (
				len(relative) == 3
				and relative[:2] == ("matchstick", "instructions")
				and re.fullmatch(r"step-[0-9]{2}\.webp", relative[2]) is not None
			)
			if not (valid_shared_image or valid_layout or valid_photo or valid_venue_photo or valid_matchstick_instruction):
				raise ValueError(f"public image has an invalid location: assets/images/{asset.relative_to(image_root)}")
	for show_id, entry in media.items():
		if show_id not in valid_ids:
			raise ValueError(f"show media names unknown show `{show_id}`")
		if not isinstance(entry, dict):
			raise ValueError(f"show media for {show_id} must be a mapping")
		source_url = entry.get("source_url")
		if source_url and (not isinstance(source_url, str) or urlparse(source_url).scheme not in {"http", "https"}):
			raise ValueError(f"{show_id}: photo source needs an HTTP(S) URL")
		expected = f"assets/images/shows/{show_id}/photos"
		images = entry.get("images", [])
		if "flyer" in entry:
			images = [*images, entry["flyer"]]
		for image in images:
			if not isinstance(image, dict):
				raise ValueError(f"{show_id}: show image needs a mapping")
			if "full_path" in image:
				raise ValueError(f"{show_id}: use one WebP `path`, without `full_path`")
			path = image.get("path")
			if not isinstance(path, str) or pathlib.Path(path).parent.as_posix() != expected:
				raise ValueError(f"{show_id}: show image must be under `{expected}`")
			if not (root / "site_src" / path).is_file():
				raise ValueError(f"{show_id}: missing show image `{path}`")
			if not isinstance(image.get("alt"), str) or not image["alt"].strip():
				raise ValueError(f"{show_id}: describe what {image['path']} shows")
			for dimension in ("width", "height"):
				value = image.get(dimension)
				if not isinstance(value, int) or value <= 0:
					raise ValueError(f"{show_id}: show image needs a positive `{dimension}`")
				if value > 1600:
					raise ValueError(f"{show_id}: show image `{dimension}` exceeds the 1600-pixel cap")
	return media


def gallery_markdown(shows: list[Show], show_media: dict) -> str:
	"""Render selected show photos and credited albums for the checked-in gallery."""
	photos = []
	albums = []
	for show in shows:
		media = show_media.get(show.id, {})
		show_path = f"{show.id}/index.md"
		title = f"{media.get('title', show.name)}, {show.start.strftime('%B %Y')}"
		for image in media.get("images", []):
			if not image.get("gallery"):
				continue
			loading = ' loading="lazy"' if photos else ""
			attributes = f'width="{image["width"]}" height="{image["height"]}"{loading}'
			photos.append(
				'<section markdown="1">\n\n'
				f"## [{title}]({show_path})\n\n"
				f"[![{image['alt']}](../{image['path']}){{ {attributes} }}]({show_path})\n\n"
				"</section>"
			)
		for album in show.data.get("pictures", []):
			if not isinstance(album, dict) or not album.get("gallery"):
				continue
			url = album["url"]
			if not isinstance(url, str) or urlparse(url).scheme not in {"http", "https"}:
				raise ValueError(f"{show.id}: gallery album needs an HTTP(S) URL")
			description = f' {album["description"]}' if album.get("description") else ""
			albums.append(
				f"- [{show.name}, {show.start.year}]({show_path}) &middot; "
				f"[{album['title']}]({url}) by {album['credit']}.{description}"
			)
	parts = []
	if photos:
		parts.extend(('<div class="show-gallery" markdown="1">', *photos, "</div>"))
	if albums:
		parts.extend(("## Historic public albums", "\n".join(albums)))
	return "\n\n".join(parts) + "\n"


def show_photo_regions(show_media: dict) -> dict[str, dict[str, str]]:
	"""Generate the lead, gallery, and credit regions for each show with archive photos."""
	regions = {}
	for show_id, media in show_media.items():
		images = media.get("images", [])
		flyer = media.get("flyer")
		if not images and not flyer:
			continue
		credits = {image.get("credit") for image in images}
		common_credit = images[0].get("credit") if len(credits) == 1 else None
		if flyer:
			parts = {"show-photos": _show_photo(flyer, lead=True, common_credit=None, flyer=True)}
			gallery_images = images
		else:
			parts = {"show-photos": _show_photo(images[0], lead=True, common_credit=common_credit)}
			gallery_images = images[1:]
		if gallery_images:
			gallery = "\n".join(_show_photo(image, lead=False, common_credit=common_credit) for image in gallery_images)
			parts["show-photo-gallery"] = f'## Show photos\n\n<div class="show-photo-grid">\n{gallery}\n</div>'
		source = []
		if media.get("source_url"):
			source.append(f"[Original club photos]({media['source_url']})")
		if common_credit:
			source.append(f"{common_credit}.")
		if source:
			parts["show-photo-credit"] = "### Photo credit\n\n" + " &middot; ".join(source)
		regions[show_id] = parts
	return regions


def _show_photo(photo: dict, lead: bool, common_credit: str | None, flyer: bool = False) -> str:
	"""A linked photo with its actual dimensions and available attribution."""
	path = escape(f"../../{photo['path']}")
	classes = "show-photo"
	priority = 'loading="lazy"'
	if lead:
		classes += " show-photo--lead"
		priority = 'fetchpriority="high"'
	if flyer:
		classes += " show-photo--flyer"
	caption = photo.get("caption", "")
	if photo.get("credit") and photo["credit"] != common_credit:
		credit = f"Credit: {photo['credit']}."
		caption = f"{caption} {credit}".strip()
	caption_html = f"\n<figcaption>{escape(caption)}</figcaption>" if caption else ""
	figure = (
		f'<figure class="{classes}">\n<a href="{path}">'
		f'<img src="{path}" alt="{escape(photo["alt"])}" width="{photo["width"]}" '
		f'height="{photo["height"]}" {priority}></a>{caption_html}\n</figure>'
	)
	return figure
