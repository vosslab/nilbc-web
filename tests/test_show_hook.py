from datetime import date
from pathlib import Path
import re
from types import SimpleNamespace

import pytest
from shapely import LineString, Point, union_all

from site_hooks import library_map, show_record, shows, upcoming_cards


def make_show(
	show_id: str,
	name: str,
	venue_id: str,
	venue: dict,
	start: date,
	end: date,
	data: dict,
	date_ranges: tuple[tuple[date, date], ...] | None = None,
	visitor_periods: tuple[tuple[date, tuple[str, ...]], ...] = (),
) -> shows.Show:
	"""Build a show with one normalized public date range by default."""
	return shows.Show(
		show_id, name, venue_id, venue, date_ranges or ((start, end),), data,
		visitor_periods=visitor_periods,
	)


def test_show_schedule_displays_its_calendar_without_a_disclosure() -> None:
	calendar = '<div class="show-date-calendars"><section class="show-calendar">May 2027</section></div>'
	export = SimpleNamespace(asset_path="assets/calendars/show.ics", google_links=())

	html = show_record._schedule_html(calendar, export)

	assert '<div class="show-record__calendar">' in html
	assert calendar in html
	assert "<details" not in html
	assert "<summary" not in html


def test_standalone_event_page_stays_out_of_show_listings(monkeypatch: object, tmp_path: Path) -> None:
	catalog_path = tmp_path / "shows.yml"
	catalog_path.write_text(
		"venues: {venue: {name: Venue}}\n"
		"events:\n"
		"- {id: 2025-06-display, venue: venue, date_ranges: [[2025-06-14, 2025-06-14]]}\n"
		"- {id: 2025-06-event, venue: venue, date_ranges: [[2025-06-15, 2025-06-15]], listed_as_show: false}\n",
	)
	monkeypatch.setattr(shows, "CATALOG_PATH", catalog_path)
	monkeypatch.setattr(shows, "_today", lambda: date(2025, 6, 16))
	listed = shows.catalog()
	assert [entry.id for entry in listed] == ["2025-06-display"]
	assert [entry.id for entry in shows.catalog(include_unlisted=True)] == ["2025-06-event", "2025-06-display"]
	assert 'href="../2025-06-display/"' in shows._archive_html(listed)
	assert 'href="../2025-06-event/"' not in shows._archive_html(listed)


def test_catalog_rejects_an_explicit_null_series(monkeypatch: object, tmp_path: Path) -> None:
	catalog_path = tmp_path / "shows.yml"
	catalog_path.write_text(
		"venues: {venue: {name: Venue}}\n"
		"events:\n"
		"- {id: 2025-06-display, venue: venue, date_ranges: [[2025-06-14, 2025-06-14]], series: null}\n",
	)
	monkeypatch.setattr(shows, "CATALOG_PATH", catalog_path)

	with pytest.raises(ValueError, match="series must be a nonempty string"):
		shows.catalog()


def test_catalog_validates_visitor_period_days_and_normalizes_their_order(
	monkeypatch: object, tmp_path: Path,
) -> None:
	catalog_path = tmp_path / "shows.yml"
	catalog_path.write_text(
		"venues: {venue: {name: Venue}}\n"
		"events:\n"
		"- id: 2027-05-split\n"
		"  venue: venue\n"
		"  date_ranges: [[2027-05-01, 2027-05-02], [2027-05-15, 2027-05-16]]\n"
		"  visitor_periods:\n"
		"    '2027-05-16': [evening, morning, afternoon]\n"
		"    '2027-05-01': [afternoon]\n",
	)
	monkeypatch.setattr(shows, "CATALOG_PATH", catalog_path)

	show, = shows.catalog()

	assert show.visitor_periods == (
		(date(2027, 5, 1), ("afternoon",)),
		(date(2027, 5, 16), ("morning", "afternoon", "evening")),
	)
	assert show.visitor_periods_text() == (
		"Saturday, May 1: Afternoon · Sunday, May 16: Morning, afternoon and evening"
	)

	catalog_path.write_text(
		catalog_path.read_text().replace("'2027-05-16'", "'2027-05-08'"),
	)
	with pytest.raises(ValueError, match="unique scheduled date"):
		shows.catalog()


def test_show_venue_uses_midwest_map_when_the_local_map_cannot_show_a_pin() -> None:
	show = make_show(
		"show", "Show", "venue", {"name": "Convention Center", "city": "Council Bluffs", "state": "IA"},
		date(2026, 5, 1), date(2026, 5, 2), {},
	)
	locations = {"venue": {"address": "1 Arena Way, Council Bluffs, IA", "coordinates": [41.24, -95.89]}}
	bounds = library_map._library_map_bounds(library_map._load_counties())
	card = library_map._show_venue_html(show, locations, {}, bounds)
	assert 'href="../../assets/maps/midwest.svg"' in card
	assert re.search(r'<svg\b[^>]*role="img"[^>]*aria-label="[^"]*Council Bluffs[^"]*"', card)


def test_library_map_draws_roads_without_shield_positions(monkeypatch: pytest.MonkeyPatch) -> None:
	monkeypatch.setattr(library_map, "ROAD_LABEL_LOCATIONS", {"I-94": (-87.724, 41.948)})
	context = {
		"lake": [],
		"roads": {
			"I-290": [[[-87.86, 41.87], [-87.63, 41.88]]],
			"I-94": [[[-87.76, 41.96], [-87.72, 41.94]]],
		},
	}

	bounds = library_map._library_map_bounds(library_map._load_counties())
	svg = library_map._context_svg(context, library_map._projection(bounds))

	assert svg.count("<title>I-290</title>") == 1
	assert svg.count("<title>I-94</title>") == 2


def test_library_map_closes_narrow_gaps_and_keeps_large_uncovered_pockets() -> None:
	projection = library_map._projection((0, 100, 0, 100))

	def rectangle(west: float, east: float, south: float, north: float) -> list[list[float]]:
		return [[west, south], [west, north], [east, north], [east, south], [west, south]]

	rings = [
		rectangle(0, 30, 0, 30),
		rectangle(30.5, 45, 0, 30),
		list(reversed(rectangle(4, 5, 4, 5))),
		list(reversed(rectangle(10, 24, 9, 23))),
	]

	shape, = library_map._generalized_district(rings, projection)

	assert shape.covers(Point(library_map._point(30.25, 15, projection)))
	assert shape.covers(Point(library_map._point(4.5, 4.5, projection)))
	assert not shape.covers(Point(library_map._point(16, 16, projection)))


def test_library_map_only_draws_route_53_between_i90_and_lake_cook_road() -> None:
	roads = library_map._load_context()["roads"]
	line, = roads["IL-53"]
	assert line[-1] == roads["I-290"][0][0]
	assert line[0] == [-88.02901, 42.15373]
	assert all(line[-1][1] <= latitude <= line[0][1] for _, latitude in line)


def test_library_map_splits_northern_suburbs_by_the_regional_divide() -> None:
	"""Keep northern suburban shading on the intended side of the divide."""
	counties = library_map._load_counties()
	municipalities = library_map._load_municipalities()
	projection = library_map._projection(library_map._library_map_bounds(counties))
	regions = library_map._regional_backgrounds(counties, municipalities, projection)

	for town, region in (
		("Des Plaines", "Northwest Suburbs"),
		("Niles", "Northwest Suburbs"),
		("Park Ridge", "Northwest Suburbs"),
		("Wheeling", "Northwest Suburbs"),
		("Vernon Hills", "Northwest Suburbs"),
		("Mundelein", "Northwest Suburbs"),
		("Round Lake", "Northwest Suburbs"),
		("Grayslake", "Northwest Suburbs"),
		("Gages Lake", "Northwest Suburbs"),
		("Deerfield", "North Suburbs"),
		("Morton Grove", "North Suburbs"),
		("Glenview", "North Suburbs"),
		("Gurnee", "North Suburbs"),
		("Lake Bluff", "North Suburbs"),
	):
		latitude, longitude = municipalities[town]
		point = Point(library_map._point(longitude, latitude, projection))
		assert regions[region].covers(point)

	# Northwest reaches the Wisconsin edge west of US 45.
	border_point = Point(library_map._point(-88.05, 42.49, projection))
	assert regions["Northwest Suburbs"].covers(border_point)

	lake_county = union_all([
		library_map._projected_polygon(ring, projection)
		for county in counties if county["name"] == "Lake" for ring in county["polygons"]
	])
	i94 = union_all([
		LineString([library_map._point(longitude, latitude, projection) for longitude, latitude in line])
		for line in library_map._load_context()["roads"]["I-94"]
	])
	lake_i94 = i94.intersection(lake_county)
	assert lake_i94.difference(regions["North Suburbs"]).length < 1e-9


def test_past_show_spotlight_rotates_one_gallery_show_each_monday(monkeypatch: object) -> None:
	past_shows = [
		make_show("recent", "Recent show", "library", {}, date(2026, 11, 15), date(2026, 11, 15), {}),
		make_show("older", "Older show", "library", {}, date(2026, 10, 18), date(2026, 10, 18), {}),
	]
	media = {
		show.id: {"images": [
			{"path": "unmarked.webp", "alt": "A photo from the show", "width": 480, "height": 360},
			{
				"path": f"{show.id}.webp", "alt": f"A display at {show.name}", "width": 480, "height": 360,
				"gallery": True,
			},
		]}
		for show in past_shows
	}
	monkeypatch.setattr(shows, "show_media", lambda root: media)

	first_week = shows._past_show_spotlight_html(past_shows, date(2026, 11, 30))
	midweek = shows._past_show_spotlight_html(past_shows, date(2026, 12, 2))
	next_week = shows._past_show_spotlight_html(past_shows, date(2026, 12, 7))

	featured = []
	for html in (first_week, midweek, next_week):
		linked_shows = [show.id for show in past_shows if f'href="shows/{show.id}/"' in html]
		assert len(linked_shows) == 1
		assert len(re.findall(r"<img\b", html)) == 1
		assert f'src="{linked_shows[0]}.webp"' in html
		featured.append(linked_shows[0])
	assert featured[0] == featured[1]
	assert featured[0] != featured[2]


def test_past_show_spotlight_uses_the_show_page_title(monkeypatch: object) -> None:
	show = make_show(
		"featured", "Brickworld Chicago", "venue", {}, date(2026, 11, 15), date(2026, 11, 15),
		{"archive_name": "Brickworld"},
	)
	media = {"featured": {"images": [{
		"path": "featured.webp", "alt": "A display", "width": 480, "height": 360, "gallery": True,
	}]}}
	monkeypatch.setattr(shows, "show_media", lambda root: media)

	html = shows._past_show_spotlight_html([show], date(2026, 11, 30))

	assert '<h2 id="past-show-spotlight-title"><a href="shows/featured/">Brickworld</a></h2>' in html


def test_past_show_spotlight_keeps_browse_links_when_no_show_qualifies(monkeypatch: object) -> None:
	entries = [
		make_show("future", "Future show", "library", {}, date(2026, 12, 10), date(2026, 12, 10), {}),
		make_show("closing", "Closing show", "library", {}, date(2026, 11, 29), date(2026, 11, 30), {}),
		make_show(
			"member-only", "Member-only show", "library", {}, date(2026, 11, 15), date(2026, 11, 15),
			{"visitor_access": "members_only"},
		),
		make_show("unmarked", "Unmarked show", "library", {}, date(2026, 11, 8), date(2026, 11, 8), {}),
	]
	media = {
		show.id: {"images": [{
			"path": f"{show.id}.webp", "alt": f"A display at {show.name}", "width": 480, "height": 360,
			"gallery": show.id != "unmarked",
		}]}
		for show in entries
	}
	monkeypatch.setattr(shows, "show_media", lambda root: media)

	html = shows._past_show_spotlight_html(entries, date(2026, 12, 2))

	assert 'href="shows/past-shows/"' in html
	assert 'href="builds/"' in html
	assert not re.search(r"<img\b", html)
	assert all(f'href="shows/{show.id}/"' not in html for show in entries)
	assert 'href="shows/closing/"' in shows._past_show_spotlight_html(entries, date(2026, 12, 7))


def test_visit_cards_keep_same_month_shows_separate_with_human_schedules() -> None:
	"""The Visit page is an event directory, rather than a calendar-month grouping."""
	entries = [
		make_show(
			"2027-05-brick-days", "Brick Days Omaha", "omaha",
			{"name": "Mid-America Center", "region": "Nebraska"},
			date(2027, 5, 1), date(2027, 5, 2), {},
		),
		make_show(
			"2027-05-elk-grove", "Elk Grove Village Public Library", "elk-grove",
			{"name": "Elk Grove Village Public Library", "region": "Northwest Suburbs"},
			date(2027, 5, 15), date(2027, 5, 16), {"source_hours": "9:00 a.m. to 5:00 p.m."},
			visitor_periods=(
				(date(2027, 5, 15), ("morning", "afternoon")),
				(date(2027, 5, 16), ("afternoon",)),
			),
		),
	]
	visited: list[str] = []

	def venue(show: shows.Show) -> upcoming_cards.UpcomingVenue:
		visited.append(show.id)
		return upcoming_cards.UpcomingVenue(
			attributes=f' data-region="{show.venue["region"]}" style="--show-region: var(--region-color)"',
			details_html='<p><a href="https://www.google.com/maps/dir/?api=1&amp;destination=1+Main+St">1 Main St</a></p>',
			map_html='<svg class="show-venue__map"></svg>',
		)

	html = upcoming_cards.render_upcoming_cards(entries, date(2027, 4, 30), venue, {})

	assert visited == ["2027-05-brick-days", "2027-05-elk-grove"]
	assert re.findall(r'<article class="upcoming-show" data-show-id="([^"]+)"', html) == [
		"2027-05-brick-days", "2027-05-elk-grove",
	]
	assert "Sat&ndash;Sun, May 1&ndash;2</time>, 2027" in html
	assert "Sat&ndash;Sun, May 15&ndash;16</time>, 2027" in html
	assert "Sat: Morning and afternoon · Sun: Afternoon" in html
	assert "9:00 a.m. to 5:00 p.m." not in html
	assert html.count('class="upcoming-show__calendar"') == 2
	assert 'data-region="Northwest Suburbs"' in html
	assert 'https://www.google.com/maps/dir/?api=1&amp;destination=1+Main+St' in html


def test_visit_card_hides_unpublished_periods_even_when_source_hours_exist() -> None:
	show = make_show(
		"2027-05-private-hours", "Private hours", "venue", {}, date(2027, 5, 1), date(2027, 5, 1),
		{"source_hours": "9 a.m. to 5 p.m."},
	)

	assert upcoming_cards._hours_html(show) == ""


def test_show_months_keeps_cross_month_show_through_its_last_day(monkeypatch: object) -> None:
	show = make_show(
		"weekend", "Weekend", "venue", {}, date(2026, 12, 31), date(2027, 1, 2), {},
	)
	assert shows._show_months(show, date(2026, 12, 30)) == [date(2026, 12, 1), date(2027, 1, 1)]
	assert shows._show_months(show, date(2027, 1, 2)) == [date(2027, 1, 1)]

	monkeypatch.setattr(shows, "_today", lambda: date(2027, 1, 3))
	assert shows._show_months(show, date(2027, 1, 3)) == []
	assert 'href="shows/past-shows/"' in shows._next_show_html([show])


def test_nearby_listing_marks_only_public_days_for_disjoint_show_weekends(monkeypatch: object) -> None:
	show = make_show(
		"thomas", "Day Out with Thomas", "museum", {"name": "Museum"},
		date(2003, 8, 15), date(2003, 8, 24), {},
		((date(2003, 8, 15), date(2003, 8, 17)), (date(2003, 8, 23), date(2003, 8, 24))),
	)
	monkeypatch.setattr(shows, "_today", lambda: date(2003, 8, 19))

	calendar = shows._month_calendar_html(date(2003, 8, 1), [show], "august-2003", date(2003, 8, 19))

	assert "August 15-17 and 23-24, 2003" in shows._next_show_html([show])
	assert calendar.count("show-calendar__day--show") == 2
	assert 'show-calendar__day--show" datetime="2003-08-23"' in calendar
	assert 'show-calendar__day--show" datetime="2003-08-24"' in calendar

	monkeypatch.setattr(shows, "_today", lambda: date(2003, 8, 25))
	assert '<time datetime="2003-08-15">Aug 15-17 and 23-24</time>' in shows._archive_html([show])


def test_individual_show_calendar_marks_only_exact_disjoint_days_across_months() -> None:
	show = make_show(
		"split-weekends", "Split weekends", "venue", {"name": "Venue"},
		date(2026, 8, 30), date(2026, 9, 7), {},
		((date(2026, 8, 30), date(2026, 8, 31)), (date(2026, 9, 5), date(2026, 9, 7))),
	)

	calendar = shows.show_calendar_html(show)
	highlighted = set(re.findall(
		r'<time class="show-calendar__day show-calendar__day--show" datetime="([^"]+)">',
		calendar,
	))

	assert "August 2026" in calendar
	assert "September 2026" in calendar
	assert "<span>Sun</span><span>Mon</span>" in calendar
	assert 'show-calendar__key">Circled dates are show days.' in calendar
	assert highlighted == {"2026-08-30", "2026-08-31", "2026-09-05", "2026-09-06", "2026-09-07"}


def test_archive_uses_the_listed_name_and_recorded_statistics(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	planned_show = make_show(
		"2026-05-algonquin", "Planned show", "library",
		{"name": "Library", "city": "Exampleville", "state": "IL", "type": "library", "region": "Kane County"},
		date(2018, 11, 30), date(2018, 12, 2),
		{"archive_name": "Annual Show", "track_feet": 200},
	)
	reported_show = make_show(
		"reported-show", "Library - West Branch", "library",
		{
			"name": "Library - West Branch", "city": "Council Bluffs", "state": "IA", "region": "Nebraska",
			"type": "library",
		},
		date(2018, 11, 30), date(2018, 12, 2),
		{"track_feet": 185, "event_type": "Community Event"},
	)

	archive = shows._archive_html([planned_show, reported_show])

	assert (
		'<th scope="col" data-sort="year" data-sort-type="number" '
		'aria-sort="descending">Year</th>'
	) in archive
	assert '<time datetime="2018-11-30">Nov 30\N{EN DASH}Dec 02</time>' in archive
	assert '<th scope="row"><a href="../2026-05-algonquin/">Annual Show</a></th>' in archive
	assert (
		'<th scope="row" data-sort-value="Library - West Branch"><a href="../reported-show/">'
		'<span class="show-archive__title">Library</span> '
		'<span class="show-archive__subtitle">West Branch</span></a></th>'
	) in archive
	assert "<td>Exampleville</td>" in archive
	kane_color = library_map.REGION_COLORS["Kane County"][0]
	assert f'style="--archive-region-color: {kane_color}">Kane County</td>' in archive
	assert '<td>Council Bluffs, IA</td><td class="show-archive__region"' in archive
	assert '>Nebraska</td><td>Community Event</td>' in archive
	assert "Event type" in archive
	assert "Track length" in archive
	planned_row = archive.partition("Annual Show")[2].partition("</tr>")[0]
	assert (
		'<td class="show-archive__number" data-sort-value="140">&asymp;140&nbsp;ft</td>'
		in planned_row
	)
	assert '<td class="show-archive__number" data-sort-value="185">&asymp;185&nbsp;ft</td>' in archive


def test_archive_counts_unique_layout_credits_including_exhibit_only_builders(
	tmp_path: Path, monkeypatch: object,
) -> None:
	monkeypatch.setattr(shows, "LAYOUTS", tmp_path)
	(tmp_path / "layout-show.yml").write_text(
		"title: Layout show\ndescription: A public plan\nrevision: A\n"
		"tables: [[0, 0, 64, 64]]\nroutes: []\n"
		"displays: [{member: alex, areas: [[0, 0, 64, 64]]}]\n"
		"labels: [Alex]\n"
		"exhibitors: [{first_name: Alex, exhibit: Castle}, {first_name: Sam, exhibit: Space}]\n",
		encoding="utf-8",
	)
	show_day = date(2024, 4, 20)
	show = make_show("layout-show", "Layout show", "library", {"type": "library"}, show_day, show_day, {})

	archive = shows._archive_html([show])
	assert '<td>Library Show</td><td class="show-archive__number">2</td>' in archive


def test_member_only_show_has_explicit_access_and_stays_out_of_next_public_show(monkeypatch: object) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	member_only = make_show(
		"member-display", "Member display", "garden",
		{"name": "Garden", "city": "Lisle", "type": "garden"},
		date(2026, 12, 5), date(2026, 12, 6),
		{
			"visitor_access": "members_only",
			"visitor_access_note": "Open only to host members with timed tickets.",
		},
	)
	public_show = make_show(
		"public-show", "Public show", "library",
		{"name": "Library", "city": "Lisle", "type": "library"},
		date(2026, 12, 12), date(2026, 12, 13), {},
	)

	assert not shows.is_public(member_only)
	assert 'href="shows/public-show/"' in shows._next_show_html([member_only, public_show])
	assert upcoming_cards._access_html(member_only) == (
		'<p class="upcoming-show__access"><strong>Open only to host members with timed tickets.</strong></p>'
	)
	assert upcoming_cards._access_html(public_show) == ""


def test_nearby_listing_keeps_unknown_month_only_dates_out_of_day_based_views(
	monkeypatch: object,
) -> None:
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 11, 28))
	show = make_show(
		"tinley-park", "Tinley Park", "tinley-park-library",
		{"name": "Tinley Park Library", "city": "Tinley Park", "type": "library"},
		date(2028, 11, 1), date(2028, 11, 30),
		{"month": "2028-11"},
	)

	venue = lambda _: upcoming_cards.UpcomingVenue("", "", "")
	html = upcoming_cards.render_upcoming_cards([show], date(2026, 11, 28), venue, {}, zip_locations={})

	assert html == '<template data-nearby-shows-cards></template>'
	assert "Tinley Park" not in shows._next_show_html([show])
	assert shows.show_calendar_html(show) == ""

	after_show_month = date(2028, 12, 1)
	monkeypatch.setattr(shows, "_today", lambda: after_show_month)
	assert "Tinley Park" not in shows._archive_html([show])
	assert library_map._library_towns([show], after_show_month, {"Tinley Park": (42.0, -88.0)}) == {}

def test_show_source_remains_editable_while_breadcrumb_follows_the_date(monkeypatch: object) -> None:
	show = make_show(
		"weekend", "Weekend", "library", {"name": "Library"},
		date(2026, 12, 12), date(2026, 12, 13), {},
	)
	monkeypatch.setattr(shows, "catalog", lambda: [show])
	page = SimpleNamespace(file=SimpleNamespace(src_uri="shows/weekend/index.md"), meta={})
	markdown = "# My edited show page\n\nA member added this description.\n"
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 12))

	assert shows.on_page_markdown(markdown, page, None, None) == markdown
	assert page.meta["breadcrumb_parent"] == "shows/index.md"
	assert 'href="../weekend/"' not in shows._archive_html([show])

	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 14))
	assert shows.on_page_markdown(markdown, page, None, None) == markdown
	assert page.meta["breadcrumb_parent"] == "shows/past-shows.md"
	assert 'href="../weekend/"' in shows._archive_html([show])


def test_show_page_sets_chronological_and_venue_navigation(monkeypatch: object) -> None:
	newest = make_show(
		"2027-01-newest", "Newest", "library", {"name": "Library", "city": "Elmwood", "type": "library"},
		date(2027, 1, 10), date(2027, 1, 11), {},
	)
	middle = make_show(
		"2026-12-middle", "Middle", "library", {"name": "Library", "city": "Elmwood", "type": "library"},
		date(2026, 12, 12), date(2026, 12, 13), {},
	)
	oldest = make_show(
		"2026-11-oldest", "Oldest", "library", {"name": "Library", "city": "Elmwood", "type": "library"},
		date(2026, 11, 1), date(2026, 11, 30), {"month": "2026-11"},
	)
	monkeypatch.setattr(shows, "catalog", lambda: [newest, middle, oldest])
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 14))

	def page_for(show: shows.Show) -> SimpleNamespace:
		return SimpleNamespace(file=SimpleNamespace(src_uri=f"shows/{show.id}/index.md"), meta={})

	middle_page = page_for(middle)
	assert shows.on_page_markdown("# Middle", middle_page, None, None) == "# Middle"
	assert middle_page.meta["show_sequence"] == {
		"previous_at_venue": {
			"url": "shows/2026-11-oldest/", "label": "Previous at Elmwood: November 2026",
			"action": "Previous at this venue:",
			"destination": "Elmwood", "date": "November 2026", "short_date": "Nov 2026", "month": "2026-11",
			"brief_date": "Nov '26",
		},
		"previous": {
			"url": "shows/2026-11-oldest/", "label": "Previous show: Elmwood, November 2026",
			"action": "Previous show:",
			"destination": "Elmwood", "date": "November 2026", "short_date": "Nov 2026", "month": "2026-11",
			"brief_date": "Nov '26",
		},
		"next": {
			"url": "shows/2027-01-newest/", "label": "Next show: Elmwood, January 2027",
			"action": "Next show:",
			"destination": "Elmwood", "date": "January 2027", "short_date": "Jan 2027", "month": "2027-01",
			"brief_date": "Jan '27",
		},
		"next_at_venue": {
			"url": "shows/2027-01-newest/", "label": "Next at Elmwood: January 2027",
			"action": "Next at this venue:",
			"destination": "Elmwood", "date": "January 2027", "short_date": "Jan 2027", "month": "2027-01",
			"brief_date": "Jan '27",
		},
	}
	assert "show_previous" not in middle_page.meta
	assert "show_next" not in middle_page.meta

	newest_page = page_for(newest)
	shows.on_page_markdown("# Newest", newest_page, None, None)
	assert newest_page.meta["show_sequence"]["previous"]["label"] == "Previous show: Elmwood, December 2026"
	assert newest_page.meta["show_sequence"]["next"] is None
	assert newest_page.meta["show_sequence"]["next_at_venue"] is None

	oldest_page = page_for(oldest)
	shows.on_page_markdown("# Oldest", oldest_page, None, None)
	assert oldest_page.meta["show_sequence"]["previous"] is None
	assert oldest_page.meta["show_sequence"]["next"]["label"] == "Next show: Elmwood, December 2026"


def test_show_sequence_uses_venue_ids_and_includes_restricted_shows() -> None:
	older = make_show(
		"2022-09-elk", "Elk Grove Village Public Library", "elk-grove", {
			"name": "Elk Grove Village Public Library", "city": "Elk Grove Village", "type": "library",
		}, date(2022, 9, 17), date(2022, 9, 18), {},
	)
	private = make_show(
		"2022-10-private", "Private exhibit", "nearby", {"name": "Nearby Library", "city": "Cary", "type": "library"},
		date(2022, 10, 1), date(2022, 10, 2), {"visitor_access": "members_only"},
	)
	current = make_show(
		"2022-10-elk", "Elk Grove Village Public Library", "elk-grove", {
			"name": "Elk Grove Village Public Library", "city": "Elk Grove Village", "type": "library",
		}, date(2022, 10, 22), date(2022, 10, 23), {},
	)
	later = make_show(
		"2027-05-elk", "Elk Grove Village Public Library", "elk-grove", {
			"name": "Elk Grove Village Public Library", "city": "Elk Grove Village", "type": "library",
		}, date(2027, 5, 15), date(2027, 5, 16), {},
	)
	sequence = shows._show_sequence(current, [later, current, private, older])
	assert {step: target["url"] for step, target in sequence.items() if target is not None} == {
		"previous_at_venue": "shows/2022-09-elk/",
		"previous": "shows/2022-10-private/",
		"next": "shows/2027-05-elk/",
		"next_at_venue": "shows/2027-05-elk/",
	}


def test_show_page_sets_distinct_venue_and_series_connections(monkeypatch: object) -> None:
	older_venue = make_show(
		"2025-12-venue", "Earlier at the library", "library", {"name": "Library"},
		date(2025, 12, 10), date(2025, 12, 11), {"series": "Winter tour"},
	)
	older_series = make_show(
		"2025-12-series", "Earlier tour stop", "other-library", {"name": "Other Library"},
		date(2025, 12, 14), date(2025, 12, 15), {"series": "Winter tour"},
	)
	current = make_show(
		"2026-12-current", "Current show", "library", {"name": "Library", "type": "library"},
		date(2026, 12, 10), date(2026, 12, 11), {"series": "Winter tour", "holiday_builds": True},
	)
	private_series = make_show(
		"2026-12-private", "Private tour stop", "other-library", {"name": "Other Library"},
		date(2026, 12, 12), date(2026, 12, 13),
		{"series": "Winter tour", "visitor_access": "members_only"},
	)
	newer_series = make_show(
		"2027-12-series", "Later tour stop", "other-library", {"name": "Other Library"},
		date(2027, 12, 10), date(2027, 12, 11), {"series": "Winter tour"},
	)
	newer_venue = make_show(
		"2027-01-venue", "Later at the library", "library", {"name": "Library"},
		date(2027, 1, 10), date(2027, 1, 11), {"series": "Winter tour"},
	)
	entries = [newer_venue, newer_series, private_series, current, older_series, older_venue]
	monkeypatch.setattr(shows, "catalog", lambda: entries)
	page = SimpleNamespace(file=SimpleNamespace(src_uri="shows/2026-12-current/index.md"), meta={})

	shows.on_page_markdown("# Current show", page, None, None)

	discovery = page.meta["show_discovery"]
	assert [link["name"] for link in discovery["venue"]] == [
		"Earlier at the library", "Later at the library",
	]
	assert [link["name"] for link in discovery["series"]] == [
		"Earlier tour stop",
	]
	assert discovery["holiday"] is True
	assert discovery["is_library"] is True

	private_discovery = shows._show_discovery(private_series, entries)
	assert [link["name"] for link in private_discovery["venue"]] == [
		"Earlier tour stop", "Later tour stop",
	]
	assert "Private tour stop" not in str(private_discovery)


def test_show_archive_and_page_use_the_series_title_and_keep_edition_details(
	monkeypatch: object,
) -> None:
	shows_by_id = {show.id: show for show in shows.catalog()}
	cantigny = shows_by_id["2004-12-midwest_lego_train"]
	monkeypatch.setattr(shows, "catalog", lambda: [cantigny])
	monkeypatch.setattr(shows, "_today", lambda: date(2026, 12, 2))
	assert (
		'<a href="../2004-12-midwest_lego_train/">Cantigny Christmas Show</a></th>'
		in shows._archive_html([cantigny])
	)

	page = SimpleNamespace(file=SimpleNamespace(src_uri=f"shows/{cantigny.id}/index.md"), meta={})
	shows.on_page_markdown(f"# {cantigny.name}\n", page, None, None)
	content = shows.on_page_content(
		f'<h1 id="2nd-annual-midwest-lego-train-show">{cantigny.name}</h1>', page, None, None,
	)
	assert '<h1 id="2nd-annual-midwest-lego-train-show">Cantigny Christmas Show</h1>' in content
	assert '<p class="show-page__subtitle">2nd Annual Midwest LEGO Train Show</p>' in content
