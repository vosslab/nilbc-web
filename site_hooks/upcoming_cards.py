"""Render the individual cards used for upcoming show listings."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from html import escape
import re

import site_hooks.shows
from site_hooks.calendar_exports import CalendarExport


VenueRenderer = Callable[[site_hooks.shows.Show], tuple[str, str]]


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
	"""Normalize conventional clock punctuation without changing the schedule's meaning."""
	hours = show.data.get("hours")
	if not hours:
		return ""
	label = str(hours)
	label = re.sub(r"(\d):00\s*a\.m\.", r"\1am", label)
	label = re.sub(r"(\d):00\s*p\.m\.", r"\1pm", label)
	label = re.sub(r"\s*a\.m\.", "am", label)
	label = re.sub(r"\s*p\.m\.", "pm", label)
	return f'<p class="upcoming-show__hours">{escape(label)}</p>'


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


def _calendar_action(show: site_hooks.shows.Show, export: CalendarExport | None) -> str:
	"""Add a compact calendar download without changing the card's title order."""
	icon = (
		'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
		'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
		'<rect x="3" y="5" width="18" height="16" rx="2"/> '
		'<path d="M3 10h18M8 3v4m8-4v4m-4 6v5m-2.5-2.5h5"/></svg>'
	)
	classes = 'class="upcoming-show__calendar-download"'
	name = escape(show.name)
	if export is None:
		return (
			f'<button {classes} type="button" disabled aria-label="Calendar dates to be announced for {name}" '
			f'title="Calendar dates to be announced">{icon}</button>'
		)
	return (
		f'<a {classes} href="../{escape(export.asset_path)}" download '
		f'aria-label="Download calendar file for {name} (.ics)" title="Download calendar file (.ics)">{icon}</a>'
	)


def _card_html(
	show: site_hooks.shows.Show, today: date, venue: VenueRenderer, export: CalendarExport | None,
) -> str:
	"""Render one show card with separate calendar and venue visuals."""
	attributes, venue_panel = venue(show)
	calendar_html = _calendar_html(show, today)
	region = show.venue.get("region") if show.venue.get("state") in (None, "", "IL") else None
	region_html = f'<p class="upcoming-show__region">{escape(region)}</p>' if region else ""
	html = (
		f'<article class="upcoming-show" data-show-id="{escape(show.id)}"{attributes}>'
		'<header class="upcoming-show__heading">'
		f"<h3>{site_hooks.shows._link(show)}</h3>"
		f"{_calendar_action(show, export)}"
		f'<p class="upcoming-show__dates">{_dates_html(show)}</p>'
		f"{_hours_html(show)}{_access_html(show)}{region_html}</header>"
		f'<div class="upcoming-show__visuals">{calendar_html}{venue_panel}</div>'
		"</article>"
	)
	return html


def render_upcoming_cards(
	shows: list[site_hooks.shows.Show], today: date, venue: VenueRenderer, exports: dict[str, CalendarExport],
) -> str:
	"""Render each current or future catalog event as an independent show card."""
	upcoming = [show for show in shows if site_hooks.shows._next_date(show, today) is not None]
	if not upcoming:
		return "<p>Check back for our next show.</p>"
	upcoming.sort(key=lambda show: (site_hooks.shows._next_date(show, today), show.id))
	cards = "".join(_card_html(show, today, venue, exports.get(show.id)) for show in upcoming)
	html = (
		'<section class="upcoming-shows" aria-labelledby="upcoming-shows-title">'
		'<h2 id="upcoming-shows-title">Upcoming shows</h2>'
		f'<div class="upcoming-shows__cards">{cards}</div></section>'
	)
	return html
