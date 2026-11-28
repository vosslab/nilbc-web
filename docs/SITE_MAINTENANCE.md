# Update the club website

This guide is for the people who keep the public club website current. Most routine work is a
small edit in `data/` followed by a local preview. The build creates pages from checked-in data,
so update the source record instead of editing generated pages.

## Choose the right file

| When you need to change | Edit | What the site updates |
| --- | --- | --- |
| A show, venue, hours, or show statistics | [shows.yml](../data/shows.yml) | Next show, schedule, archive, and that show's page |
| A show photo or its caption | [show_media.yml](../data/show_media.yml) and its show folder | That show's page |
| Photos featured in the gallery | [gallery.md](../site_src/shows/gallery.md) | Show gallery |
| A final display diagram | The show's `layout.svg` file | That show's display plan |
| Press coverage or social accounts | [news.yml](../data/news.yml) or [social.yml](../data/social.yml) | Press & coverage page and footer social links |
| A builder spotlight | [builder_spotlights.yml](../data/builder_spotlights.yml) | Builder of the Month archive |
| An AFOL word or definition | [glossary.yml](../data/glossary.yml) | AFOL glossary |
| A regular public page | The matching file in [site_src](../site_src/) | Its published page |
| A library map point or ZIP-search venue | The matching file in [data/locations](../data/locations/) | Map markers and nearby-show results |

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
visitor-facing detail. Add `members_exhibiting`, `mainline_feet`, and `layout_style` only when
they come from a club record. The archive table shows a dash for unrecorded statistics. `host_url`,
`photos_url`, and legacy `pictures` link readers to public sources.

The homepage treats a show as current through its final day in America/Chicago. Set
`status: cancelled` for a cancelled listing. Its existing detail URL stays available for reference.

Use `status: tentative` for a show the club is planning. It appears under Planned shows with a
detail page. Use `planned_month: '2028-11'` in place of `start_date` and `end_date` when you only
know the month. When the dates and venue are ready for visitors, enter the exact dates, remove
`planned_month`, and set `status: confirmed`. Confirmed dates feed the homepage and ZIP finder,
and the show joins the archive after its final day.

When a host limits a confirmed show to its own members, set `visitor_access: members_only`.
Use `visitor_access_note` for the host's eligibility and ticket details. Visit lists these events
in their own section, and the homepage, calendar, and ZIP search feature shows open to the public.

### Typical show update

When a host confirms new visitor hours, find the event ID in `shows.yml`, update `hours`, and
check the upcoming list and show page in the preview. For a new event, verify the venue entry and
add an item under `events:`. Then check that the date appears in the upcoming list and, when it is
the next show, on the homepage and its calendar.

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
optional `caption`. To feature a photo on Home or in the gallery, link to the same file from that
page's Markdown.

```yaml
2027-10-16-example_public_library:
  title: Example Public Library
  description: A short introduction to the display.
  images:
    - path: assets/images/shows/2027-10-16-example_public_library/photos/example_station.webp
      alt: A brick-built station beside a passenger train.
      caption: Station scene.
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

## Preview and check changes

Set up the local Python environment once, then use the repository preview script. It rebuilds the
same `dist/` artifact that GitHub Pages publishes.

```bash
source source_me.sh && python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r pip_requirements.txt
PORT=8123 ./run_web_server.sh
```

Open `http://localhost:8123/` while the server is running. Review the page affected by
your change and the home page for a show update. Stop the server with `Ctrl+C` when finished.
Use `python3 -m mkdocs serve` when a live rebuild while editing is more convenient.

Before publishing a larger content update, run the local checks that match the change.

```bash
source source_me.sh && source .venv/bin/activate
python3 -m pip install -r pip_requirements-dev.txt
python3 -m mkdocs build --strict
python3 -m pytest tests/
./check_codebase.sh
```

Run `./run_playwright_tests.sh --build` when a browser-facing feature or layout changes. Install
its dependencies with `npm install` and `npx playwright install chromium` when needed.

## Refresh the README screenshot

Refresh the README screenshot after a significant homepage update is live. Use Playwright with
Chromium installed and the `cwebp` command available.

```bash
npx playwright screenshot --color-scheme=light --viewport-size=1280,800 \
  --wait-for-selector '.home-photo img' \
  https://vosslab.github.io/nilbc-web/ /tmp/nilbc_homepage.png
cwebp -q 90 /tmp/nilbc_homepage.png -o /tmp/nilbc_homepage.webp
cp /tmp/nilbc_homepage.webp docs/screenshots/nilbc_homepage.webp
```

Review the resulting image before committing it. The README links to the captured live site.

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
