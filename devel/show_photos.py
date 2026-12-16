"""Validate and render the check-in-ready show photographs and photo gallery."""

from html import escape
import hashlib
import pathlib
import re
from urllib.parse import urlparse

from site_hooks.shows import Show, show_media
from site_hooks.photo_attribution import attribution_html, has_rich_attribution, validate_photo_attribution


OPAQUE_WEBP_STEM = re.compile(
	r"(?:^|[_-])(?:img|dsc[fn]?|dcp|pict|pxl|mvimg|received|snap|untitled)[_-]?\d+(?=[_-]|$)"
	r"|^(?:(?:brickshelf|bricklink|facebook|fb|discord|flickr|instagram|image|photo|picture|screenshot|step)[_-]?)?"
	r"\d+(?:[_-]\d+)*$"
	r"|(?:^|[_-])[0-9a-f]{12,}(?=[_-]|$)",
	re.IGNORECASE,
)


def has_opaque_webp_name(path: pathlib.PurePath) -> bool:
	"""Recognize camera numbers, source IDs, and hashes in a public WebP filename."""
	return path.suffix.casefold() == ".webp" and OPAQUE_WEBP_STEM.search(path.stem) is not None


def _check_capture_year(path: pathlib.PurePath, image: dict, event_year: int | None) -> None:
	"""Check the filename against the source year or the gallery's single event year."""
	year = image.get("capture_year", event_year)
	if "capture_year" in image and (type(year) is not int or not 1000 <= year <= 9999):
		raise ValueError(f"Use a four-digit integer capture year for {path}")
	if year is not None and not path.stem.endswith(f"_{year}"):
		raise ValueError(f"Add the capture year {year} to the filename for {path}")


def load_media(root: pathlib.Path, shows: list[Show]) -> dict:
	"""Read the photo catalog and validate its public assets before generation."""
	media = show_media(root)
	image_root = root / "site_src" / "assets" / "images"
	shows_by_id = {show.id: show for show in shows}
	registered_paths: set[str] = set()
	registered_hashes: dict[str, str] = {}
	if image_root.exists():
		for asset in image_root.rglob("*"):
			if not asset.is_file():
				continue
			if has_opaque_webp_name(asset):
				raise ValueError(f"Use a subject-based WebP name for assets/images/{asset.relative_to(image_root)}")
			relative = asset.relative_to(image_root).parts
			valid_shared_image = len(relative) == 2 and relative[0] in {"brand", "builders", "club", "standards"}
			valid_layout = (
				len(relative) == 3
				and relative[0] == "shows"
				and relative[1] in shows_by_id
				and relative[2] == "layout.svg"
			)
			valid_photo = (
				len(relative) == 4 and relative[0] == "shows"
				and relative[1] in shows_by_id and relative[2] == "photos"
			)
			valid_venue_photo = (
				len(relative) == 2
				and relative[0] == "venues"
				and relative[1].endswith(".webp")
			)
			valid_matchstick_instruction = (
				len(relative) == 3
				and relative[:2] == ("matchstick", "instructions")
				and re.fullmatch(r"step_[0-9]{2}_[a-z][a-z0-9]*(?:_[a-z0-9]+)*\.webp", relative[2]) is not None
			)
			if not (valid_shared_image or valid_layout or valid_photo or valid_venue_photo or valid_matchstick_instruction):
				raise ValueError(f"public image has an invalid location: assets/images/{asset.relative_to(image_root)}")
	for show_id, entry in media.items():
		if show_id not in shows_by_id:
			raise ValueError(f"show media names unknown show `{show_id}`")
		if not isinstance(entry, dict):
			raise ValueError(f"show media for {show_id} must be a mapping")
		source_url = entry.get("source_url")
		if source_url and (not isinstance(source_url, str) or urlparse(source_url).scheme not in {"http", "https"}):
			raise ValueError(f"{show_id}: photo source needs an HTTP(S) URL")
		expected = f"assets/images/shows/{show_id}/photos"
		show = shows_by_id[show_id]
		event_year = show.start.year if show.start.year == show.end.year else None
		images = entry.get("images", [])
		flyers = [entry["flyer"]] if "flyer" in entry else []
		for index, image in enumerate([*images, *flyers, *entry.get("archive_images", [])]):
			if not isinstance(image, dict):
				raise ValueError(f"{show_id}: show image needs a mapping")
			if "full_path" in image:
				raise ValueError(f"{show_id}: use one WebP `path`, without `full_path`")
			path = image.get("path")
			if not isinstance(path, str) or pathlib.Path(path).parent.as_posix() != expected:
				raise ValueError(f"{show_id}: show image must be under `{expected}`")
			asset = root / "site_src" / path
			if not asset.is_file():
				raise ValueError(f"{show_id}: missing show image `{path}`")
			if path in registered_paths:
				raise ValueError(f"{show_id}: repeats the registered public photo path `{path}`")
			registered_paths.add(path)
			with asset.open("rb") as stream:
				digest = hashlib.file_digest(stream, "sha256").hexdigest()
			if prior_path := registered_hashes.get(digest):
				raise ValueError(f"{show_id}: `{path}` duplicates the public photo bytes in `{prior_path}`")
			registered_hashes[digest] = path
			if not isinstance(image.get("alt"), str) or not image["alt"].strip():
				raise ValueError(f"{show_id}: describe what {image['path']} shows")
			validate_photo_attribution(image, f"{show_id}: show image {path}")
			if not isinstance(image.get("preserve_aspect_ratio", False), bool):
				raise ValueError(f"{show_id}: preserve_aspect_ratio must be true or false")
			for dimension in ("width", "height"):
				value = image.get(dimension)
				if not isinstance(value, int) or value <= 0:
					raise ValueError(f"{show_id}: show image needs a positive `{dimension}`")
				if value > 1600:
					raise ValueError(f"{show_id}: show image `{dimension}` exceeds the 1600-pixel cap")
			_check_capture_year(pathlib.PurePosixPath(path), image, event_year if index < len(images) else None)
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
			image_path = f"../{escape(image['path'])}"
			caption = f"[{escape(title)}]({show_path})"
			if has_rich_attribution(image):
				caption += f". {attribution_html(image)}"
			photos.append(
				'<figure markdown="1">\n\n'
				f"[![{escape(image['alt'])}]({image_path}){{ {attributes} }}]({image_path})\n\n"
				'<figcaption markdown="1">\n'
				f"{caption}\n"
				'</figcaption>\n\n'
				"</figure>"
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
		parts.extend(('<div class="show-gallery show-photo-gallery" markdown="1">', *photos, "</div>"))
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
		if any(has_rich_attribution(image) for image in images):
			common_credit = None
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
	if photo.get("preserve_aspect_ratio"):
		classes += " show-photo--preserve-aspect"
	caption = escape(photo.get("caption", ""))
	if has_rich_attribution(photo):
		caption = f"{caption} {attribution_html(photo)}".strip()
	elif photo.get("credit") and photo["credit"] != common_credit:
		caption = f"{caption} Credit: {escape(photo['credit'])}.".strip()
	caption_html = f"\n<figcaption>{caption}</figcaption>" if caption else ""
	figure = (
		f'<figure class="{classes}">\n<a href="{path}">'
		f'<img src="{path}" alt="{escape(photo["alt"])}" width="{photo["width"]}" '
		f'height="{photo["height"]}" {priority}></a>{caption_html}\n</figure>'
	)
	return figure
