# Northern Illinois Brick Club

Find LEGO shows across northern Illinois and see the trains, cities, and castles our members
build together. Browse shows dating back to 2002, learn how to join, or invite us to your library
or event.

**[Visit the Northern Illinois Brick Club website](https://vosslab.github.io/nilbc-web/)**

## Screenshots

<!-- screenshots:begin (managed by screenshot-docs) -->
![Club homepage with Matchstick, the next public show, and a brick-built freight yard at Barrington Area Library.](docs/screenshots/nilbc_homepage.webp)
<!-- screenshots:end -->

See the full desktop and phone collection in [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md).

## Explore the club

- [Find a show](https://vosslab.github.io/nilbc-web/shows/) for dates and venue details. Enter a
  ZIP code to look for shows within 10 miles, or choose **Past shows** to browse the archive.
  First time? See [what to expect at a show](https://vosslab.github.io/nilbc-web/shows/visiting/).
- [Explore the library show map](https://vosslab.github.io/nilbc-web/shows/library-map/) to see
  where the club has exhibited.
- [See what members build](https://vosslab.github.io/nilbc-web/builds/), from shared rail layouts to
  castles, spacecraft, and city streets.
- [Join the club](https://vosslab.github.io/nilbc-web/join/) if you're an adult builder who wants to
  make and exhibit with others.
- [Bring a LEGO exhibit](https://vosslab.github.io/nilbc-web/book-us/) to a library, museum,
  convention, or community event.
- [Read about the club](https://vosslab.github.io/nilbc-web/about/) and how it got started, or browse
  [press coverage](https://vosslab.github.io/nilbc-web/news/).

## Preview and update the site

From the repository root in Bash, use Python 3.12 to install the site dependencies and start the
Pages preview.

```bash
source source_me.sh
python3 -m pip install -r pip_requirements.txt
PORT=8123 ./run_web_server.sh
```

Open [the local homepage](http://localhost:8123/) and choose **Find a show** to check the upcoming
list. See [docs/SITE_MAINTENANCE.md](docs/SITE_MAINTENANCE.md) to edit shows, photos, and other
content.

## License

Source code is licensed under the [GNU Affero General Public License 3.0](LICENSE.AGPL-3.0).

Documentation and other non-code materials are licensed under
[Creative Commons Attribution 4.0](LICENSE.CC-BY-4.0).

Third-party venue photographs use the license identified in each image caption.
