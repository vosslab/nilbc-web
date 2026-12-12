# Northern Illinois Brick Club

The Northern Illinois Brick Club website helps visitors find LEGO shows, explore an archive dating
to 2002, and see what members build together. Libraries and venues can learn how to host a display.

**[Visit the Northern Illinois Brick Club website](https://vosslab.github.io/nilbc-web/)**

## A look at the club website

<!-- screenshots:begin (managed by screenshot-docs) -->
![Club homepage with Matchstick, the next public show at Glenside Library, and a spotlight on Brickworld Chicago.](docs/screenshots/nilbc_homepage.webp)
<!-- screenshots:end -->

See the coverage map, library catalog cards, and more in [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md).
The screenshots show the local build.

## Explore the club

- [Find a show](https://vosslab.github.io/nilbc-web/shows/) for dates and venue details. Enter a
  ZIP code to look for shows within 10 miles, or choose **Past shows** to browse the archive.
  First time? See [what to expect at a show](https://vosslab.github.io/nilbc-web/shows/visiting/).
- [Explore the library show map](https://vosslab.github.io/nilbc-web/shows/library-map/) to see
  where the club has exhibited. Select a pin to find that library's show dates and directions.
- [See what members build](https://vosslab.github.io/nilbc-web/builds/), from shared rail layouts to
  castles, spacecraft, and city streets.
- [Join the club](https://vosslab.github.io/nilbc-web/join/) if you're an adult builder who wants to
  make and exhibit with others.
- [Bring a LEGO exhibit](https://vosslab.github.io/nilbc-web/book-us/) to a library, museum,
  convention, or community event.
- [Read about the club](https://vosslab.github.io/nilbc-web/about/) and how it got started, or browse
  [press coverage](https://vosslab.github.io/nilbc-web/news/) of its shows and builders.

## Quick start

From the repository root in Bash, use Python 3.12 to install the site dependencies and start the
Pages preview.

```bash
source source_me.sh
python3 -m pip install -r pip_requirements.txt
PORT=8123 ./run_web_server.sh
```

Open [the local homepage](http://localhost:8123/), choose **Find a show**, and select an event to see
its dates and venue. The preview serves the same site files that GitHub Pages publishes. Stop it
with `Ctrl+C`.

## Documentation

- Follow setup and preview instructions in [docs/INSTALL.md](docs/INSTALL.md).
- Find show, archive, and build browsing examples in [docs/USAGE.md](docs/USAGE.md).
- Update shows, photos, and other content with [docs/SITE_MAINTENANCE.md](docs/SITE_MAINTENANCE.md).
- See how MkDocs combines catalogs and page sources in [docs/CODE_ARCHITECTURE.md](docs/CODE_ARCHITECTURE.md).
- Find the file or directory that owns a feature in [docs/FILE_STRUCTURE.md](docs/FILE_STRUCTURE.md).
- Look up catalog, location, and output formats in [docs/FILE_FORMATS.md](docs/FILE_FORMATS.md).
- Diagnose a failed build or a stale preview with [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

Find nearby LEGO groups and events in [docs/RELATED_PROJECTS.md](docs/RELATED_PROJECTS.md).

## License

Source code is licensed under the [GNU Affero General Public License 3.0](LICENSE.AGPL-3.0).

Documentation and other non-code materials are licensed under
[Creative Commons Attribution 4.0](LICENSE.CC-BY-4.0).

Third-party venue photographs use the license identified in each image caption.
