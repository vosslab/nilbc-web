"""Keep reused venue photos attributable on every matching show page."""

import yaml

from site_hooks import shows


def test_venue_photo_reuses_one_credited_asset_for_each_nicholas_show() -> None:
	"""A sparse past page and a future page need the same useful venue context."""
	photos = yaml.safe_load((shows.ROOT / "data" / "venue_photos.yml").read_text(encoding="utf-8"))
	photo = photos["nicholas_conservatory_gardens"]
	asset = "../../assets/images/venues/nicholas_conservatory_gardens.webp"
	assert (shows.ROOT / "site_src" / asset.removeprefix("../../")).is_file()

	for show_id in ("2023-01-nicholas_conservatory", "2027-01-nicholas_conservatory"):
		page = (shows.ROOT / "site_src" / "shows" / show_id / "index.md").read_text(encoding="utf-8")
		region = page.split("<!-- BEGIN GENERATED: venue-photo -->", 1)[1]
		figure = region.split("<!-- END GENERATED: venue-photo -->", 1)[0]
		assert f'<a href="{asset}"><img src="{asset}"' in figure
		assert "Venue photo." in figure
		credit = page.split("## External links", 1)[1]
		assert photo["credit"] in credit
		assert photo["source_url"] in credit
		assert photo["license"] in credit
		assert photo["license_url"] in credit
