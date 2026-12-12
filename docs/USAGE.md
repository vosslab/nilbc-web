# Usage

Visitors use the published club website to find exhibits and explore member builds. Maintainers use
the same generated Pages site locally before sharing a content or design change.

## Visit the club website

- [Find a show](https://vosslab.github.io/nilbc-web/shows/) for upcoming dates, venue details, and
  the ZIP finder.
- [Browse Past shows](https://vosslab.github.io/nilbc-web/shows/past-shows/) to sort the club's
  display history.
- [Explore the Library show map](https://vosslab.github.io/nilbc-web/shows/library-map/) and open
  the linked library directory cards.
- [See what members build](https://vosslab.github.io/nilbc-web/builds/) or
  [ask about hosting](https://vosslab.github.io/nilbc-web/book-us/) a display.

The image tour in [SCREENSHOTS.md](SCREENSHOTS.md) shows these routes at desktop and phone sizes.

## Preview locally

After completing [INSTALL.md](INSTALL.md), start the local server from the repository root.

```bash
source source_me.sh
PORT=8123 ./run_web_server.sh
```

The script builds `dist/`, the same artifact published by GitHub Pages, and serves it at
`http://localhost:8123/`. Stop the preview with `Ctrl+C`.

## Check a change

Choose the check that matches the work. The content workflow, including which data file to edit,
is in [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md).

```bash
source source_me.sh
python3 -m pytest tests/test_show_page_markdown.py
```

For an interface or responsive-layout change, install the optional browser dependencies and use
the repository runner:

```bash
./run_playwright_tests.sh --build
```

The runner builds missing site output when needed, starts the configured browser test flow, and
reports a single pass or fail result. See [PLAYWRIGHT_USAGE.md](PLAYWRIGHT_USAGE.md) for its setup
and troubleshooting details.

## Refresh screenshots

Use the repeatable capture commands in [SCREENSHOTS.md](SCREENSHOTS.md) after a visible route
changes. They capture the local preview and update the documented WebP examples for review.

## Known gaps

- Verify and document which catalog and asset changes MkDocs detects during live preview.
