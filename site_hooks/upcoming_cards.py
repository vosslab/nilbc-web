"""Render the individual cards used for upcoming show listings."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from html import escape

import site_hooks.shows
from site_hooks.calendar_exports import CalendarExport


@dataclass(frozen=True)
class UpcomingVenue:
	"""Provide the venue details, basemap and fallback for an upcoming card."""

	attributes: str
	details_html: str
	map_html: str
	midwest_town: str | None = None
	map_note: str = "Venue map to be announced."


VenueRenderer = Callable[[site_hooks.shows.Show], UpcomingVenue]


def _time_html(day: date, label: str) -> str:
	"""Mark an already-human date label with its catalog date."""
	return f'<time datetime="{day.isoformat()}">{label}</time>'


def _range_html(start: date, end: date, *, include_year: bool) -> str:
	"""Render one compact date range while keeping both dates machine readable."""
	if start == end:
		label = start.strftime("%a, %b %-d")
		if include_year:
			label += start.strftime(", %Y")
		return _time_html(start, label)
	if start.year == end.year and start.month == end.month:
		weekday = f"{start:%a}&ndash;{end:%a}"
		month_days = f"{start:%b} {start.day}&ndash;{end.day}"
		label = f"{weekday}, {month_days}"
		if include_year:
			label += start.strftime(", %Y")
		return _time_html(start, label)
	start_label = start.strftime("%a, %b %-d")
	end_label = end.strftime("%a, %b %-d")
	if include_year:
		end_label += end.strftime(", %Y")
	return f"{_time_html(start, start_label)}&ndash;{_time_html(end, end_label)}"


def _dates_html(show: site_hooks.shows.Show) -> str:
	"""Render a concise, fully specified schedule for an upcoming card."""
	if not show.has_exact_dates:
		month = f'<time datetime="{show.start:%Y-%m}">{show.start:%b %Y}</time>'
		return f"{month} &middot; dates to be announced"
	date_ranges = show.date_ranges
	shared_year = date_ranges[0][0].year
	include_year = any(end.year != shared_year for _, end in date_ranges)
	labels = [
		_range_html(start, end, include_year=include_year)
		for start, end in date_ranges
	]
	if not include_year:
		labels[-1] += f", {shared_year}"
	return " and ".join(labels)


def _hours_html(show: site_hooks.shows.Show) -> str:
	"""Show the published visitor periods in a compact line."""
	hours = show.visitor_periods_text(short_days=True)
	if not hours:
		return ""
	return f'<p class="upcoming-show__hours">{escape(hours)}</p>'


def _access_html(show: site_hooks.shows.Show) -> str:
	"""Explain access restrictions when a venue has them."""
	if site_hooks.shows.is_public(show):
		return ""
	note = show.data.get("visitor_access_note", "Open to members of the host venue only.")
	return f'<p class="upcoming-show__access"><strong>{escape(str(note))}</strong></p>'


def _calendar_html(show: site_hooks.shows.Show, today: date) -> str:
	"""Render one fixed-size month view for a card's next scheduled month."""
	month = site_hooks.shows._show_months(show, today)[0]
	calendar_shows = [show] if show.has_exact_dates else []
	calendar = site_hooks.shows._month_calendar_html(month, calendar_shows, "", upcoming_from=today)
	html = (
		'<div class="upcoming-show__calendar" aria-hidden="true">'
		f'<div class="upcoming-show__calendar-month">{month:%b %Y}</div>{calendar}</div>'
	)
	return html


def _calendar_action(show: site_hooks.shows.Show, export: CalendarExport | None, asset_prefix: str) -> str:
	"""Add a compact calendar download without changing the card's title order."""
	icon = f'<img src="{asset_prefix}assets/calendar-download.svg" width="24" height="24" alt="">'
	classes = 'class="upcoming-show__calendar-download"'
	name = escape(show.name)
	if export is None:
		label = "Calendar dates to be announced"
		control = (
			f'<button {classes} type="button" disabled aria-label="{label} for {name}">{icon}</button>'
		)
	else:
		label = "Download iCalendar file (.ics)"
		control = (
			f'<a {classes} href="{asset_prefix}{escape(export.asset_path)}" download '
			f'aria-label="Download iCalendar file for {name} (.ics)">{icon}</a>'
		)
	return (
		f'<div class="upcoming-show__calendar-action" data-show-tooltip>{control}'
		f'<span class="upcoming-show__calendar-tooltip" aria-hidden="true">{label}</span></div>'
	)


def _map_panel(show: site_hooks.shows.Show, venue: UpcomingVenue, prefix: str) -> str:
	"""Link the map to the show, using a text panel when coordinates are unavailable."""
	classes = "show-venue show-venue--upcoming"
	if venue.midwest_town:
		classes += " show-venue--midwest"
	if venue.map_html:
		link_label = f"View show details for {show.name}"
		if venue.midwest_town:
			link_label += f" in {venue.midwest_town}"
		content = (
			f'<a class="upcoming-show__map-link" href="{escape(prefix + show.id)}/" '
			f'aria-label="{escape(link_label)}">{venue.map_html}</a>'
		)
	else:
		content = f'<div class="show-venue__map show-venue__map--unavailable">{escape(venue.map_note)}</div>'
	return f'<aside class="{classes}" aria-label="Show venue map">{content}</aside>'


def _card_html(
	show: site_hooks.shows.Show, today: date, venue: VenueRenderer, export: CalendarExport | None,
	*, prefix: str, location: dict | None,
) -> str:
	"""Render one show card with separate calendar and venue visuals."""
	show_venue = venue(show)
	calendar_html = _calendar_html(show, today)
	region = show.venue.get("region") if show.venue.get("state") in (None, "", "IL") else None
	region_html = f'<p class="upcoming-show__region">{escape(region)}</p>' if region else ""
	coordinates = ""
	if location is not None:
		latitude, longitude = location["coordinates"]
		coordinates = f' data-show-lat="{latitude}" data-show-lon="{longitude}"'
	html = (
		f'<article class="upcoming-show" data-show-id="{escape(show.id)}" {show_venue.attributes}{coordinates}>'
		'<header class="upcoming-show__heading">'
		f"<h3>{site_hooks.shows._link(show, prefix)}</h3>"
		f"{_calendar_action(show, export, prefix + '../')}</header>"
		'<div class="upcoming-show__body"><div class="upcoming-show__details">'
		f'<div class="upcoming-show__when"><p class="upcoming-show__dates">{_dates_html(show)}</p>{region_html}</div>'
		f"{_hours_html(show)}{_access_html(show)}{show_venue.details_html}</div>"
		f"{_map_panel(show, show_venue, prefix)}{calendar_html}</div>"
		"</article>"
	)
	return html


def render_upcoming_cards(
	shows: list[site_hooks.shows.Show], today: date, venue: VenueRenderer, exports: dict[str, CalendarExport],
	*, zip_locations: dict[str, dict] | None = None,
) -> str:
	"""Build the Visit listing or keep dated cards in the ZIP finder's inert template."""
	upcoming = [show for show in shows if site_hooks.shows._next_date(show, today) is not None]
	upcoming.sort(key=lambda show: (site_hooks.shows._next_date(show, today), show.id))
	if zip_locations is not None:
		cards = "".join(
			_card_html(show, today, venue, exports.get(show.id), prefix="../", location=zip_locations.get(show.venue_id))
			for show in upcoming if show.has_exact_dates
		)
		return f'<template data-nearby-shows-cards>{cards}</template>'
	if not upcoming:
		return "<p>Check back for our next show.</p>"
	cards = "".join(
		_card_html(show, today, venue, exports.get(show.id), prefix="", location=None) for show in upcoming
	)
	html = (
		'<section class="upcoming-shows" aria-labelledby="upcoming-shows-title">'
		'<h2 id="upcoming-shows-title">Upcoming shows</h2>'
		f'<div class="upcoming-shows__cards">{cards}</div></section>'
	)
	return html
