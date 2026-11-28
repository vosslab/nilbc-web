# Maintain the club website

## Build and preview

Use the same Python environment for the preview and the production build.

```bash
source source_me.sh && python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r pip_requirements.txt
./build_github_pages.sh
./run_web_server.sh
```

The build publishes `site_src/` and the show pages generated from the catalog.
GitHub Pages receives the complete `dist/` directory.
Use `python3 -m mkdocs serve` for a live preview that rebuilds when files in `data/` change.

## Update a show

Edit [shows.yml](../data/shows.yml) and reuse the appropriate venue entry.
Assign each new event a stable ID. Keep that ID after correcting the name or dates.
Use ISO calendar dates for the inclusive public exhibition dates. Enter visitor hours
from the host and use the host's public event URL where available. The homepage keeps
a running show through its last day in America/Chicago.

Venue regions come from verified club records. Use the local region labels already
in use, such as Northwest Suburbs, North Suburbs, or Lake County. Add exhibitor counts
when the count represents members who exhibited. Mainline length is the documented
length of the mainline tracks in feet. Leave missing values blank.

## Maintain the map and ZIP search

- For a new regional library, add its show venue ID and municipality to
  [library_towns.yml](../data/locations/library_towns.yml). Add the Census place point to
  [municipalities.yml](../data/locations/municipalities.yml) if the town is new. The map
  uses the show catalog and adds a library appearance once its last public day has passed.
- For ZIP search, look up the actual host address in the [Census Geocoder](https://geocoding.geo.census.gov/geocoder/)
  and add the venue ID, latitude, longitude, and official venue link to
  [show_venues.yml](../data/locations/show_venues.yml). The schedule still displays shows whose
  venue distance is unavailable.
- The checked-in [ZIP index](../data/locations/zip_centroids.csv) comes from Census Gazetteer
  ZCTAs. To refresh it, export `GEOID`, `INTPTLAT`, and `INTPTLONG` as `zip,lat,lon`, preserving
  the five-digit ZIP strings. The browser downloads this public index on the first search.
  [2026 Census Gazetteer files](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2026.html)
- The [county outlines](../data/locations/chicagoland_counties.json) are exterior rings from the
  Census cartographic boundary file. Keep Cook, DuPage, Kane, Kendall, Lake, McHenry, and Will.
  [2025 county boundaries](https://www2.census.gov/geo/tiger/GENZ2025/kml/cb_2025_us_county_500k.zip)

## Add press coverage

Add one entry per article, TV segment, or local guide in [news.yml](../data/news.yml).
Set `kind` to `article`, `television`, or `guide`. Give the outlet, title, and
direct URL in `outlet`, `title`, and `url`. Use a quoted `YYYY-MM-DD` publication
date when known and omit `date` otherwise.

```yaml
- kind: television
  outlet: KETV
  title: Building creativity with Legos
  url: https://www.ketv.com/article/building-creativity-with-legos/19399686
  date: '2018-03-11'
```

The site groups coverage by kind at build time and lists dated entries newest first.
Edit [social.yml](../data/social.yml) to update the display order, `name`, or `url` of the
club's social accounts shown on the news page.

## Update the AFOL glossary

Add or edit terms in [glossary.yml](../data/glossary.yml). Each section has an ordered `terms`
list with a `term` and a `definition`. Use a short example when it helps someone recognize
the part, technique, or track feature at a show. Keep published term headings stable so
existing links still open the right definition.

## Store images by show

```text
site_src/assets/
  fonts/atkinson/
  images/
    brand/                         logo and mascot
    club/                          club-wide photos
    shows/
      <catalog-event-id>/
        photos/                    show photographs and their web renditions
        layout.svg                 a schematic derived from the final drawing
```

Give each photo one canonical location. Reuse the file on the homepage, in the gallery,
and on its show page. Add ordered show photos and their alternative text to
[show_media.yml](../data/show_media.yml), keyed by catalog event ID.

Use [layout_template.svg](../devel/layout_template.svg) to start a new diagram. Establish
the final source revision from the available records and keep the source PDF and
revision evidence in ignored local storage. Describe the public-facing display
geometry and omit setup details or personal information. Use the planned-layout
label unless the installed layout is independently documented. The site identifies
the diagram from the event ID and gives it a larger standalone view.

## Release to GitHub Pages

Run the strict build and the local tests before publishing. Install the development
requirements for pytest, and use `npm install` and `npx playwright install chromium`
for the browser smoke test.

```bash
source source_me.sh && source .venv/bin/activate
python3 -m pip install -r pip_requirements-dev.txt
python3 -m mkdocs build --strict
python3 -m pytest tests/
./check_codebase.sh
./run_playwright_tests.sh --build
```

The root [deploy-pages.yml](../deploy-pages.yml) is the inactive workflow template.
During manual setup, install the template under `.github/workflows/` and select
GitHub Actions as the repository's Pages source. Once activated, a push to `main`
runs the build, upload, and deployment. The workflow also has a daily Chicago-time
schedule and a manual dispatch. Check the project URL after deployment.

Review the upstream migration path before Material for MkDocs maintenance ends on
May 5, 2027. The site keeps its public Markdown and show catalog independent of the theme.
[Material maintenance notice](https://squidfunk.github.io/mkdocs-material/)
