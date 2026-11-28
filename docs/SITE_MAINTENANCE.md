# Update the club website

This guide is for the people who keep the public club website current. Most routine work is a
small edit in `data/` followed by local generation and a preview. Collection pages have generated
regions in tracked Markdown. Individual show pages have their own editable Markdown, with room
for the details and photos available for that event.

## Choose the right file

| When you need to change | Edit | What the site updates |
| --- | --- | --- |
| A show, venue, hours, or show statistics | [shows.yml](../data/shows.yml) and the show's Markdown | Listings and the individual show page |
| An individual show's story or photos | `site_src/shows/<event-id>/index.md` and its show folder | That show's page |
| Photos featured in the gallery | [show_media.yml](../data/show_media.yml) | Show gallery |
| Public albums featured in the gallery | The event's `pictures` in [shows.yml](../data/shows.yml) | Show gallery |
| A final display diagram | The show's `layout.svg` file and Markdown | That show's display plan |
| Press coverage or social accounts | [news.yml](../data/news.yml) or [social.yml](../data/social.yml) | Press & coverage page and footer social links |
| A builder spotlight | [builder_spotlights.yml](../data/builder_spotlights.yml) | Builder of the Month archive |
| An AFOL word or definition | [glossary.yml](../data/glossary.yml) | AFOL glossary |
| A regular public page | The matching file in [site_src](../site_src/) | Its published page |
| A library host, town outline, or ZIP-search venue | The matching file in [data/locations](../data/locations/) | Library map, directory, and nearby-show results |

## Generate collection pages locally

After editing a collection's YAML, generate its Markdown locally before previewing or publishing.
Use the Python environment from the setup section below.

```bash
source source_me.sh
python3 devel/generate_content.py
python3 devel/generate_content.py --check
```

This updates the generated regions in the show gallery, Press & coverage, glossary, and Builder of
the Month pages. It also updates the tracked [mkdocs_social.yml](../mkdocs_social.yml) used for the
native Material social footer. Review those files together with the YAML changes, then commit and
push them. Keep authored introductions and closing paragraphs outside the generated regions.

The next-show summary, Visit listings and calendar, past-show archive, and library map use the
current Chicago date during the site build. The daily Pages rebuild keeps those views current.

## Update a show

Every public show has an event entry in [shows.yml](../data/shows.yml). Keep its `id` stable when
you correct a title or date. Use lowercase letters, numbers, underscores, and hyphens in an ID.
Use quoted ISO dates such as `'2027-02-06'` for the first and last days visitors can attend.
For the usual weekend display, put Saturday in `start_date` and Sunday in `end_date`. Use the
host's public dates for conventions.

Start by finding an event with a similar venue and length. Add or update the venue under
`venues:` before referring to it from `events:`. A venue normally includes its public name, city,
state, type, region, and verified public website or address when available. Use the existing
region labels, such as Northwest Suburbs, North Suburbs, and Lake County.

Create or edit `site_src/shows/<event-id>/index.md` for that event's public page. Use another show
page as a starting point and tailor its headings, photos, practical details, and story to the show.
When changing dates, hours, or venue facts, update both the catalog record and the event's page.
The collection generator preserves individual show pages.

### What every show page needs

- Give the page one main heading that identifies the catalog show. Put the public dates and
  venue where a visitor can find them. Include the town and street address when recorded.
  A venue named in the heading needs no second introduction.
- Use the same dates as the listing. A month-only listing such as **November 2028** stays
  month-only. Label a planned show clearly and update the wording once it is confirmed.
  For a members-only display, say whose members can attend.
- Include the published visitor hours and link to each event listing supplied by the host.
  Link to the [visitor guide](../site_src/shows/visiting.md) from the show page. Give each
  show photo or diagram alt text that describes what it shows.

A sparse archive entry can stop there. When there is more to tell, choose headings that fit the
show and include its story, credited albums, or sourced display statistics. Check the tracked
Markdown against the catalog from the repo root:

```bash
source source_me.sh
python3 -m pytest -q tests/test_show_page_markdown.py
```

Each failing case names the event ID and the missing or conflicting detail. Check the club
record or host listing, then correct the page, the catalog, or both.

This example uses the existing Bensenville venue. Use the same fields for a new event and enter the
dates and public event link from its host.

```yaml
- id: 2027-02-06-bensenville_community_public_library
  venue: bensenville_community_public_library
  start_date: '2027-02-06'
  end_date: '2027-02-07'
  status: confirmed
  host_url: https://bensenville.librarycalendar.com/event/northern-illinois-lego-train-club-display-6017
```

Add `name` only when the event needs a title different from its venue. Use `notes` for a short
visitor-facing detail and a link to the source for any statistics. Add `members_exhibiting`,
`track_feet` (the total installed track length in feet), and `layout_style` when a club record,
host report, or first-hand coverage documents them. Add `track_feet_approximate: true` for an
estimate from the source. Past shows displays a dash for unrecorded statistics. Use `host_url`
for one event page, or `host_links` with `label` and `url` for separate
listings by day. Use `photos_url` and legacy `pictures` to link to public albums.

The catalog contains confirmed and tentative shows. Keep its entries and individual show pages in
step. The homepage treats a show as current through its final day in America/Chicago.

Use `status: tentative` for a show the club is planning. It appears under Planned shows and links
to its Markdown page. Use `planned_month: '2028-11'` in place of `start_date` and `end_date` when you only
know the month. When the dates and venue are ready for visitors, enter the exact dates, remove
`planned_month`, and set `status: confirmed`. Confirmed dates feed the homepage and ZIP finder,
and the show joins the archive after its final day.

When a host limits a confirmed show to its own members, set `visitor_access: members_only`.
Use `visitor_access_note` for the host's eligibility and ticket details. Visit lists these events
in their own section, and the homepage, calendar, and ZIP search feature shows open to the public.

The [show gallery](../site_src/shows/gallery.md) uses the show and media catalogs. To feature an
external album, add `gallery: true`, a `title`, and a `credit` to its `pictures` entry in
`shows.yml`. Add an optional
`description` when the album shows a particular build rather than the whole event.
Run the local collection generator to update the gallery, and add the album to the individual
show's Markdown when it belongs there too.

### Typical show update

When a host confirms new visitor hours, find the event ID in `shows.yml`, update `hours`, and
update its Markdown page, and check the upcoming list and show page in the preview. For a new
event, verify the venue entry, add an item under `events:`, and create its Markdown page. Then
check the upcoming list on Visit. When this is the next confirmed public show, check the summary
on Home and the highlighted dates on the Visit calendar.

## Add photos and diagrams

Put every public image in its owner-specific folder. This keeps the image collection navigable as
the show history grows.

```text
site_src/assets/
  fonts/atkinson/
  images/
    brand/                         logo and mascot
    club/                          club-wide images
    shows/
      <catalog-event-id>/
        photos/                    show photographs and web renditions
        layout.svg                 final display diagram
```

Give each photo one canonical location. Add ordered photos to [show_media.yml](../data/show_media.yml),
keyed by the catalog event ID. Provide a `path` relative to `site_src/`, concise `alt` text, and an
optional `caption`. Set `gallery: true` on a photo to feature it in the gallery, and provide its
actual pixel `width` and `height`. The gallery links each photo to its show's page. Home
uses the same image file through its own Markdown.
Link the same image in the individual show's Markdown to include it on that page.

```yaml
2027-10-16-example_public_library:
  title: Example Public Library
  description: A short introduction to the display.
  images:
    - path: assets/images/shows/2027-10-16-example_public_library/photos/example_station.webp
      alt: A brick-built station beside a passenger train.
      caption: Station scene.
      gallery: true
      width: 640
      height: 480
```

Use [layout_template.svg](../devel/layout_template.svg) to begin a display plan. Create a diagram
only from the final drawing for that event. Keep Roger's source PDF and revision evidence in
ignored local storage. The public SVG should explain the display geometry without setup details or
personal information. Use a planned-layout label unless an installed layout is independently
documented.

## Update coverage and terms

Add one entry per article, television segment, or local guide to [news.yml](../data/news.yml).
Use `article`, `television`, or `guide` for `kind`. Provide an outlet, title, and direct public
URL. Include a quoted publication date when known. The site groups entries by type and lists dated
coverage newest first.

```yaml
- kind: television
  outlet: Example News
  title: A visit to the club's LEGO train display
  url: https://example.org/local-news/lego-trains
  date: '2027-10-18'
```

Update [social.yml](../data/social.yml) to change the display order, `name`, or `url` of a club
account. Update [glossary.yml](../data/glossary.yml) to add a term under its existing section.
Each term has a `term` and a plain-language `definition`. Use a short show-related example when it
helps a new visitor understand the word. Keep published term names stable so links still work.

For the [Builder of the Month archive](../site_src/builds/builder-spotlights/index.md), update
[builder_spotlights.yml](../data/builder_spotlights.yml). Keep the original credited name and date,
write a short summary in your own words, and link to the original post and photos. Store source
transcriptions and editorial notes in ignored local storage.

## Edit public prose

Public pages live under [site_src](../site_src/). Open the page that matches the route in the site
navigation, change the Markdown or front matter, and preview it. Write for a visitor who is new to
the club. Keep dates, prices, accessibility details, and contact information tied to a verified
source. Link to the show record or host page when information is specific to one event.

Use the [Board's bylaws (DOCX)](https://niltc.org/wp-content/uploads/2024/10/NILTC-BYLAWS-v2.0.docx)
for eligibility and the application process. Link directly to Board-published DOCX files on
NILTC.org. Check the [published membership page](https://niltc.org/membership) when updating dues.

## Maintain map and ZIP data

For a new regional library, add its show venue ID and municipality to
[library_towns.yml](../data/locations/library_towns.yml). Add a Census place point to
[municipalities.yml](../data/locations/municipalities.yml) when the town is new. The map draws a
library appearance after its final public day.

For ZIP search, look up the host address in the
[Census Geocoder](https://geocoding.geo.census.gov/geocoder/) and add the venue ID, latitude,
longitude, and official venue link to [show_venues.yml](../data/locations/show_venues.yml). The
schedule still displays a show when its distance is unavailable.

The checked-in [zip_centroids.csv](../data/locations/zip_centroids.csv) comes from Census
Gazetteer ZCTAs. To refresh it, export `GEOID`, `INTPTLAT`, and `INTPTLONG` as `zip,lat,lon` while
preserving five-digit ZIP strings. The [chicagoland_counties.json](../data/locations/chicagoland_counties.json)
file contains the exterior rings for Cook, DuPage, Kane, Kendall, Lake, McHenry, and Will counties.
[Census ZIP data](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2026.html) ·
[Census county outlines](https://www2.census.gov/geo/tiger/GENZ2025/kml/cb_2025_us_county_500k.zip)

The [local map geometry](../data/locations/chicagoland_context.json) supplies approximate town
outlines, Lake Michigan, and the interstate lines. Match town names to `municipalities.yml`.
The geometry uses longitude, latitude pairs. A town's representative point uses latitude,
longitude. Keep the simplified geometry in the repository so previews and Pages builds can draw
the map offline. The lake follows the western and southern shore of Lake Michigan from the
Natural Earth 1:10 million lakes layer. [Census incorporated places](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4) ·
[Natural Earth lakes](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/) ·
[Census interstates](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/0)

## Preview and check changes

With MkDocs and Material installed for the local Python, use the repository preview script. It
rebuilds the same `dist/` artifact that GitHub Pages publishes.

```bash
source source_me.sh
PORT=8123 ./run_web_server.sh
```

Open `http://localhost:8123/` while the server is running. Review the page affected by
your change and the home page for a show update. Stop the server with `Ctrl+C` when finished.
Use `python3 -m mkdocs serve` when a live rebuild while editing is more convenient.

For a fresh environment, install `pip_requirements.txt` and `pip_requirements-dev.txt` with
`python3 -m pip install -r pip_requirements.txt -r pip_requirements-dev.txt`. Before publishing
a larger content update, run the local checks that match the change.

```bash
source source_me.sh
python3 -m mkdocs build --strict
python3 -m pytest tests/
./check_codebase.sh
```

Run `./run_playwright_tests.sh --build` when a browser-facing feature or layout changes. Install
its dependencies with `npm install` and `npx playwright install chromium` when needed.

## Refresh the README screenshot

Refresh the README screenshot when the homepage changes. Capture the local Pages preview started
by `PORT=8123 ./run_web_server.sh` or use the live site URL after deployment. Use Playwright with
Chromium installed and the `cwebp` command available.

```bash
npx playwright screenshot --color-scheme=light --viewport-size=1280,800 \
  --wait-for-selector '.home-builds__photo img' \
  http://localhost:8123/ /tmp/nilbc_homepage.png
cwebp -q 90 /tmp/nilbc_homepage.png -o /tmp/nilbc_homepage.webp
cp /tmp/nilbc_homepage.webp docs/screenshots/nilbc_homepage.webp
```

Review the image and its alt text together. Keep the public site link prominent in the README.

## Publish to GitHub Pages

The root [deploy-pages.yml](../deploy-pages.yml) is an inactive workflow template kept in the
repository root for manual setup. To activate deployment, copy it to `.github/workflows/` and
select GitHub Actions as the repository's Pages source. Once active, a push to `main` builds,
uploads, and deploys the site. The workflow stays intentionally small because local checks provide
the detailed quality gate.

After deployment, open [the live site](https://vosslab.github.io/nilbc-web/) and confirm the
changed public page. The workflow also runs on a daily Chicago-time schedule and supports manual
dispatch. Review the upstream migration path before Material for MkDocs maintenance ends on
May 5, 2027. [Material maintenance notice](https://squidfunk.github.io/mkdocs-material/)
