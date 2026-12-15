"""Render the linked directory that accompanies the library-show map."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import date
from html import escape
import re
from urllib.parse import quote_plus

from site_hooks.shows import Show, _ranges_label, venue_address


RECENT_SHOWS = 4


def render_map_pin_list(destinations: Iterable[tuple[str, str]]) -> str:
	"""Offer the map's exact directory destinations as standard-sized text links."""
	list_items = "".join(
		f'<li><a href="../library-directory/#{anchor}">{escape(label)}</a></li>'
		for anchor, label in sorted(destinations, key=lambda destination: destination[1].casefold())
	)
	return (
		'<details class="library-map__pin-list"><summary>Browse map pins as a list</summary>'
		f'<ul aria-label="Library map pins">{list_items}</ul></details>'
	)


def render_library_directory(
	towns: dict[str, dict[str, list[Show]]],
	locations: dict[str, dict],
	today: date,
	region_for_show: Callable[[Show], str],
) -> str:
	"""Render one card per venue in town and branch order."""
	if not towns:
		return "<p>Library shows will appear here as the catalog is mapped.</p>"
	entries = []
	for town, venues in towns.items():
		town_target = town_anchor(town)
		branches = sorted(venues.values(), key=lambda shows: venue_name(shows[0]).casefold())
		for shows in branches:
			entries.append(
				_library_card(town, shows, locations.get(shows[0].venue_id), town_target, today, region_for_show)
			)
			# A shared pin starts at that town's first card in reading order.
			town_target = ""
	carousel = (
		'<section class="library-carousel" hidden aria-label="Browse library cards" aria-roledescription="carousel">'
		'<div class="library-carousel__scene"><div class="library-carousel__ring" aria-hidden="true"></div>'
		'<a class="library-carousel__open"></a></div>'
		'<div class="library-carousel__controls"><button type="button" data-step="-1">Previous</button>'
		'<output aria-live="polite" aria-atomic="true"></output><button type="button" data-step="1">Next</button>'
		'<a href="#library-cards">All library cards</a></div></section>'
	)
	return (
		f'{carousel}<div class="library-directory" id="library-cards" tabindex="-1">{"".join(entries)}</div>'
		'<script src="../../assets/library_carousel.js" defer></script>'
	)


def _library_card(
	town: str,
	shows: list[Show],
	location: dict | None,
	town_target: str,
	today: date,
	region_for_show: Callable[[Show], str],
) -> str:
	"""Keep the town and venue fragment targets with the corresponding card content."""
	show = shows[0]
	venue_target = venue_anchor(show.venue_id)
	heading_id = f"{venue_target}-heading"
	town_attributes = f' id="{town_target}" tabindex="-1"' if town_target else ""
	address = venue_address(show.venue, location)
	directions = ""
	if address:
		url = f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(address)}"
		address_html = escape(address)
		directions = (
			f'<p class="library-directory__address">{address_html}<br />'
			f'<a href="{escape(url)}" aria-label="Directions to {address_html}">Directions</a></p>'
		)
	recent_links = "".join(_show_link(item) for item in shows[:RECENT_SHOWS])
	earlier_shows = shows[RECENT_SHOWS:]
	earlier_dates = ""
	if earlier_shows:
		earlier_links = "".join(_show_link(item) for item in earlier_shows)
		earlier_dates = (
			'<details class="library-directory__earlier">'
			f'<summary>Earlier dates ({len(earlier_shows)})</summary>'
			f'<ul class="library-directory__shows" role="list">{earlier_links}</ul></details>'
		)
	list_heading = "Past shows" if show.is_past(today) else "Show dates"
	return (
		f'<article class="library-directory__card" id="{venue_target}" '
		f'tabindex="-1" aria-labelledby="{heading_id}">'
		f'<h2 id="{heading_id}">{escape(venue_name(show))}</h2>'
		f'<p class="library-directory__location"{town_attributes}>'
		f"{escape(town)} &middot; {escape(region_for_show(show))}</p>"
		f'{directions}<div class="library-directory__ledger"><h3>{list_heading}</h3>'
		f'<ul class="library-directory__shows" role="list">{recent_links}</ul>{earlier_dates}</div>'
		"</article>"
	)


def _show_link(show: Show) -> str:
	"""Link a show by date, omitting a venue-name duplicate in its own listing."""
	date_html = f'<time datetime="{show.start.isoformat()}">{escape(date_label(show))}</time>'
	name = venue_name(show)
	if show.name == name:
		link_text = date_html
	else:
		link_text = f'{date_html} <span class="library-directory__show-name">{escape(show.name)}</span>'
	return f'<li><a href="../{escape(show.id)}/">{link_text}</a></li>'


def venue_name(show: Show) -> str:
	"""Return the catalog venue name, which is required for a linked library listing."""
	name = show.venue["name"]
	if not isinstance(name, str):
		raise ValueError(f"{show.venue_id}: venue name needs text")
	return name


def date_label(show: Show) -> str:
	"""Format a show date range in a compact, scan-friendly form."""
	if len(show.date_ranges) > 1:
		return _ranges_label(show.date_ranges, "%b %-d")
	if show.start == show.end:
		return show.start.strftime("%b %-d, %Y")
	if show.start.year == show.end.year and show.start.month == show.end.month:
		return f"{show.start.strftime('%b %-d')}-{show.end.strftime('%-d, %Y')}"
	return f"{show.start.strftime('%b %-d, %Y')}-{show.end.strftime('%b %-d, %Y')}"


def town_anchor(town: str) -> str:
	"""Generate stable unique section identifiers from municipality names."""
	return f"library-town-{re.sub(r'[^a-z0-9]+', '-', town.casefold()).strip('-')}"


def venue_anchor(venue_id: str) -> str:
	"""Use the catalog key for a stable library directory destination."""
	return f"library-venue-{escape(venue_id)}"
