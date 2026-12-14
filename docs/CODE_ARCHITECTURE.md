# Code architecture

## Overview

This repository builds the Northern Illinois Brick Club public website as a static
[MkDocs](../mkdocs.yml) site. Authored pages and checked-in catalogs are combined by MkDocs hooks
and templates into `dist/`.

[build_github_pages.sh](../build_github_pages.sh) is the publish build entry point. The GitHub Pages
workflow builds `dist/`, uploads it as a Pages artifact, and has a separate deployment job. See
[GITHUB_PAGES_STYLE.md](GITHUB_PAGES_STYLE.md) for the build contract and hosting setup.

## Major components

- [site_src/](../site_src/) contains authored public Markdown, local media, CSS, and JavaScript.
  [mkdocs.yml](../mkdocs.yml) defines it as `docs_dir`, the navigation, theme, hooks, and globally
  loaded assets.
- [data/](../data/) holds the reviewed YAML and geographic source data. In particular,
  [data/shows.yml](../data/shows.yml) is the event and venue catalog; media, news, social, glossary,
  builder-profile, layout, and location catalogs supply specialized pages.
- [site_hooks/shows.py](../site_hooks/shows.py) validates the show catalog and renders changing
  listings, archive content, navigation metadata, and browser ZIP data.
- [site_hooks/library_map.py](../site_hooks/library_map.py) renders the library-show map, directory
  cards, and show venue cards. It reads location geometry and writes the shared map SVGs as MkDocs
  generated files during a build.
- [site_hooks/external_links.py](../site_hooks/external_links.py) decorates rendered off-site links
  with the bundled up-right-from-square icon and an accessible description.
- [overrides/](../overrides/) extends Material templates. It supplies the Builds, Shows, and Standards ribbons,
  show navigation, and page-specific templates such as the interactive brick table.
- [site_src/assets/](../site_src/assets/) contains presentation code. `site.css` provides the shared
  theme; `locations.css` styles maps, venue cards, and the card-catalog directory; `press_cards.css`
  styles generated coverage cards. Small JavaScript files enhance features such as the archive,
  search, theme controls, photos, and brick table after the static HTML loads.

## Content flow

1. A maintainer edits an authored page in [site_src/](../site_src/) or a source catalog in
   [data/](../data/).
2. [devel/generate_content.py](../devel/generate_content.py) refreshes tracked regions between
   `BEGIN GENERATED` and `END GENERATED` markers. It produces the gallery, press and social regions,
   glossary, builder profiles, eligible show-page regions and layout SVGs, plus
   [mkdocs_social.yml](../mkdocs_social.yml).
   It also syncs the Visitor hours paragraph on show pages from `data/shows.yml`.
3. MkDocs loads [site_hooks/](../site_hooks/) and [overrides/](../overrides/) while it renders the
   site. The show hook makes date-sensitive listings; the library hook injects the map, directory,
   and venue cards; the external-link hook marks rendered HTTP(S) destinations outside the site's
   configured host and path.
4. [build_github_pages.sh](../build_github_pages.sh) writes the complete, deployable site to
   ignored `dist/` and verifies `dist/index.html` exists. Browser JavaScript runs only in the
   visitor's browser against that static output.

## Maps, directory, and coverage

The library experience starts with the markers in
[site_src/shows/library-map.md](../site_src/shows/library-map.md) and
[site_src/shows/library-directory.md](../site_src/shows/library-directory.md). The map hook derives
coverage regions, generalized service-area boundaries, road context, pins, and the directory's
library-specific history from the show and location catalogs. The map and directory are build-time
HTML/SVG, not a browser mapping service.

The press page keeps its framing prose in [site_src/news/index.md](../site_src/news/index.md), while
[data/news.yml](../data/news.yml) supplies each story's source, summary, and connected show or
related page. Each generated press card leads with its internal link and offers a separate link to
the original coverage.

## Testing and verification

- Run the content generator in check mode before a release:
  `source source_me.sh && python3 devel/generate_content.py --check`.
- Run fast Python tests with `source source_me.sh && python3 -m pytest tests/`. The test suite covers
  catalog and hook behavior, generated content, Markdown links, and repository checks.
- Run browser tests through [run_playwright_tests.sh](../run_playwright_tests.sh). Its Playwright
  configuration serves `dist/` locally and exercises the static site.
- Run `source source_me.sh && ./build_github_pages.sh` to verify the publish artifact locally.

## Extension points

- Add or correct show, venue, media, news, social, glossary, and profile facts in their matching
  [data/](../data/) catalogs, then regenerate affected tracked content.
- Add public page prose and navigation targets in [site_src/](../site_src/) and
  [mkdocs.yml](../mkdocs.yml). Keep generator-owned regions in place.
- Add shared page behavior through a focused [site_hooks/](../site_hooks/) hook, an
  [overrides/](../overrides/) template, or an asset in [site_src/assets/](../site_src/assets/), then
  cover meaningful behavior in [tests/](../tests/).
- Add location geometry or road context under [data/locations/](../data/locations/) when a map
  change needs source data rather than a presentational adjustment.

## Known gaps

- Confirm the live Pages URL and deployment history in GitHub when a release decision requires that
  operational evidence.
