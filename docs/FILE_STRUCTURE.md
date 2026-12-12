# File structure

## Top-level layout

| Path | Purpose |
| --- | --- |
| [mkdocs.yml](../mkdocs.yml) | MkDocs site settings, navigation, theme, hooks, and global assets. |
| [site_src/](../site_src/) | Authored public pages, static assets, and public media. |
| [data/](../data/) | Reviewed content catalogs, geographic data, and display-layout sources. |
| [site_hooks/](../site_hooks/) | Build-time Python hooks that combine catalog data with pages. |
| [overrides/](../overrides/) | Material template overrides and partials. |
| [show_layouts/](../show_layouts/) | Python models, rendering, and measurement support for show layouts. |
| [devel/](../devel/) | Maintainer scripts for generation, validation, setup, and repository care. |
| [tests/](../tests/) | Pytest checks, Playwright browser specifications, and test guidance. |
| [docs/](.) | Maintainer documentation, screenshots, decisions, plans, and archives. |
| [.github/workflows/](../.github/workflows/) | GitHub Actions workflows, including GitHub Pages. |
| [build_github_pages.sh](../build_github_pages.sh) | Builds the Pages artifact in `dist/`. |
| [run_playwright_tests.sh](../run_playwright_tests.sh) | Runs static-site browser tests. |

## Public site source

[site_src/](../site_src/) follows the public URL structure. `shows/` contains individual show pages,
the map, directory, listings, and gallery. `builds/`, `standards/`, `members/`, `about/`, `join/`,
`news/`, and `glossary/` contain their corresponding public sections. Root Markdown files provide
the home, booking, FAQ, and shared-project pages.

[site_src/assets/](../site_src/assets/) groups client assets by type:

- `images/` contains brand, club, venue, standards, builder, and show media.
- `fonts/` contains locally served typefaces and licenses.
- `locations.css` styles the library map, directory, and venue cards. `press_cards.css` styles
  coverage cards, `build_theme_ribbon.css` styles the Builds ribbon, and `site.css` provides shared
  presentation.
- JavaScript files add progressive enhancement for specific features. They are loaded by
  [mkdocs.yml](../mkdocs.yml) or the relevant [overrides/](../overrides/) template.

## Content and map data

[data/shows.yml](../data/shows.yml) is the primary event and venue catalog. Companion YAML catalogs
cover show media, venue photos, press coverage, social links, glossary entries, builder profiles,
and display palettes. [data/show_layouts/](../data/show_layouts/) stores individual layout inputs
and shared planner assets.

[data/locations/](../data/locations/) contains venue coordinates, town centers, ZIP centroids,
county and library-service-area geometry, and Chicagoland context. The library-map hook consumes
these files to draw regions and road orientation, locate venue pins, and assemble the library
directory. A marker in each source page indicates where the hook inserts the map or cards.

## Generated and build artifacts

The following output is tracked because it becomes part of the authored site. To update a
generated region, edit its source catalog and run [devel/generate_content.py](../devel/generate_content.py).

| Generated output | Source of truth |
| --- | --- |
| Generated regions in `site_src/shows/gallery.md` | Show catalog and media catalog |
| Press and social regions in `site_src/news/index.md` | `data/news.yml` and `data/social.yml` |
| Generated glossary and builder-profile regions | Their matching `data/*.yml` catalogs |
| Generated show-page regions | Show, media, venue, and layout catalogs |
| `site_src/assets/images/shows/<show-id>/layout.svg` | Matching `data/show_layouts/<show-id>.yml` |
| [mkdocs_social.yml](../mkdocs_social.yml) | `data/social.yml` through the content generator |

MkDocs produces other files only during the build:

- `dist/` is the ignored complete static site written by [build_github_pages.sh](../build_github_pages.sh).
- The library hook creates `assets/maps/chicagoland.svg` and `assets/maps/midwest.svg` inside the
  build from location data.
- The external-link hook places `assets/external-link.svg` in the build from the Material icon
  package.
- `graphify-out/`, `node_modules/`, `test-results/`, and temporary test directories are ignored
  local working artifacts. Their ignore rules are in [.gitignore](../.gitignore).

## Documentation map

- [README.md](../README.md) is the visitor and contributor entry point.
- [CODE_ARCHITECTURE.md](CODE_ARCHITECTURE.md) explains the build, data flow, and extension points.
- [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md) documents routine content updates.
- [GITHUB_PAGES_STYLE.md](GITHUB_PAGES_STYLE.md) defines the Pages build and deployment contract.
- [SCREENSHOTS.md](SCREENSHOTS.md) inventories reference captures in [screenshots/](screenshots/).
- [TESTS_README.md](../tests/TESTS_README.md) and [PYTEST_STYLE.md](PYTEST_STYLE.md) describe test
  lanes and test-writing conventions.

## Where to add work

- Add visitor-facing content to [site_src/](../site_src/) and include it in
  [mkdocs.yml](../mkdocs.yml) when it belongs in the primary navigation.
- Add facts to the narrowest matching catalog in [data/](../data/); regenerate marker-owned content
  after catalog changes.
- Add build transformations to [site_hooks/](../site_hooks/) and template structure to
  [overrides/](../overrides/). Keep CSS and browser JavaScript in [site_src/assets/](../site_src/assets/).
- Add Python behavior tests beside related `tests/test_*.py` files and browser journeys under
  [tests/playwright/](../tests/playwright/).
- Add operational guidance to [docs/](.) and record completed repository edits in
  [CHANGELOG.md](CHANGELOG.md).
