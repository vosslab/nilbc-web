import pytest

from devel import generate_content


def test_generated_region_preserves_authored_content_and_rejects_broken_markers() -> None:
	"""Keep local regeneration confined to a complete, uniquely marked region."""
	begin = "<!-- BEGIN GENERATED: gallery -->"
	end = "<!-- END GENERATED: gallery -->"
	page = f"# Title\n\nIntroduction.\n\n{begin}\nOld content\n{end}\n\nClosing paragraph.\n"
	updated = generate_content.replace_region(page, "gallery", "New content\n")
	assert updated == (
		f"# Title\n\nIntroduction.\n\n{begin}\n\nNew content\n\n{end}\n\nClosing paragraph.\n"
	)
	for broken in (page.replace(end, ""), page + begin, f"{end}\n{begin}"):
		with pytest.raises(ValueError):
			generate_content.replace_region(broken, "gallery", "New content")
