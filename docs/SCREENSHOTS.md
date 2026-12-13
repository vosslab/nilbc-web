# Club website screenshots

See how visitors find a show, explore the club's history, or ask about hosting. The screenshots
come from the local GitHub Pages preview. Upcoming dates change as the schedule is updated.
[Visit the live club website](https://vosslab.github.io/nilbc-web/).

- [Home](#home) and [Visit on a phone](#visit-on-a-phone)
- [Build themes on a phone](#build-themes-on-a-phone)
- [Past shows](#past-shows) and [A show page](#a-show-page)
- [Library show map](#library-show-map) and [Library show directory](#library-show-directory)
- [Press coverage](#press-coverage)
- [For libraries and venues](#for-libraries-and-venues)
- [Refresh the collection](#refresh-the-collection)

Select a screenshot to see it at full size.

## Home

Matchstick greets visitors alongside the next public show. **Find a show** opens the schedule,
and the homepage also has routes for joining, hosting, member resources, and press.
The homepage spotlights a past show with a photo from the archive.
[Open Home](https://vosslab.github.io/nilbc-web/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Club homepage with Matchstick, the next public show at Glenside Library, and a spotlight on Brickworld Chicago.](screenshots/nilbc_homepage.webp)
<!-- screenshots:end -->

## Visit on a phone

Visit groups upcoming shows by month. Open an individual show to check dates, hours, and
the venue, or use the ZIP finder to look within 10 miles.
[Open Visit](https://vosslab.github.io/nilbc-web/shows/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Phone view of Visit with the ZIP finder and the first upcoming show at Glenside Library.](screenshots/nilbc_visit_phone.webp)
<!-- screenshots:end -->

## Build themes on a phone

The theme ribbon appears on every Builds page. On a phone, its rows wrap so all of the themes
are available at once. A rounded pill marks the current theme.
[Open Trains](https://vosslab.github.io/nilbc-web/builds/trains/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Trains page on a phone with the Trains pill selected and the ten other theme links in wrapped rows.](screenshots/nilbc_build_themes_phone.webp)
<!-- screenshots:end -->

## Past shows

Sort the archive by date, village, region, or venue type. When club records include them,
the table also shows how many builders exhibited and details about the track and layout.
[Open Past shows](https://vosslab.github.io/nilbc-web/shows/past-shows/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Past shows sorted newest first, with columns for village, venue type, and track details.](screenshots/nilbc_past_shows.webp)
<!-- screenshots:end -->

## Library show map

Hover over or focus a pin to read the library name. Select it to open the Library show directory.
The map runs from the Wisconsin line to southern Kendall County and Joliet. Strong colors mark
districts represented by a library show record. Paler shades show the surrounding regions.
[Open the library map](https://vosslab.github.io/nilbc-web/shows/library-map/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Chicagoland library show map with stronger colors for host districts and paler shades across surrounding regions.](screenshots/nilbc_library_map.webp)
<!-- screenshots:end -->

## Library show directory

Swipe across the drawer or use Previous and Next to flip through the cards. Select a card to open
its branch. Open a stamped show date to see the event. Each manila card gives the library
address and a directions link. Cards with more than four show dates have an **Earlier dates** section.
[Open the library show directory](https://vosslab.github.io/nilbc-web/shows/library-directory/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Landscape catalog cards stacked front to back in a wooden drawer above the complete directory.](screenshots/nilbc_library_directory.webp)
<!-- screenshots:end -->

## Press coverage

Press cards summarize each story and link to the show or related club material. The separate
original-story link takes you to the publisher or video.
[Open Press & coverage](https://vosslab.github.io/nilbc-web/news/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Press coverage cards with an outlet, a summary, a related show link, and a separate original-story link.](screenshots/nilbc_press_coverage.webp)
<!-- screenshots:end -->

## A show page

The show infobox gathers dates, venue details, and a locator map where coordinates are available.
Open **Show calendar** to see recorded show days. On wide screens, the lead photograph and
display plan sit beside the infobox. On a phone, the photograph comes first.
[Open the September 2025 Barrington show](https://vosslab.github.io/nilbc-web/shows/2025-09-barrington/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Barrington show page with a riverside railway photo, a date and venue infobox, and the start of the show layout section.](screenshots/nilbc_show_detail.webp)
<!-- screenshots:end -->

## For libraries and venues

Event planners can see what the club brings and learn what to send in a booking inquiry,
from room dimensions and truck access to dates and budget.
[Open the booking page](https://vosslab.github.io/nilbc-web/book-us/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Booking page with an inquiry button, a brick-built harbor, and room and truck access requirements.](screenshots/nilbc_booking.webp)
<!-- screenshots:end -->

## Refresh the collection

Start the local preview in one terminal from the repository root. See
[SITE_MAINTENANCE.md](SITE_MAINTENANCE.md) for Python and Playwright setup.

```bash
source source_me.sh
PORT=8123 ./run_web_server.sh
```

In a second terminal, use the installed Playwright Chromium and `cwebp` to recapture the views.

```bash
(
  set -e
  capture_dir=$(mktemp -d /tmp/nilbc-screenshots.XXXXXX)
  trap 'rm -rf -- "$capture_dir"' EXIT

  capture() {
    local slug=$1 route=$2 selector=$3 viewport=${4:-1440,900}
    npx playwright screenshot --color-scheme=light --viewport-size="$viewport" \
      --wait-for-selector "$selector" "http://localhost:8123/$route" "$capture_dir/$slug.png"
    cwebp -q 90 "$capture_dir/$slug.png" -o "$capture_dir/$slug.webp"
    cp "$capture_dir/$slug.webp" "docs/screenshots/$slug.webp"
  }

  capture nilbc_homepage '' '.home-spotlight > img'
  capture nilbc_visit_phone shows/ '#upcoming-shows-title' 390,844
  capture nilbc_build_themes_phone builds/trains/ '.section-ribbon' 390,844
  capture nilbc_past_shows shows/past-shows/ '.show-archive tbody tr'
  capture nilbc_library_map shows/library-map/ '.library-map__graphic svg' 1440,1080
  capture nilbc_library_directory shows/library-directory/ '.library-carousel:not([hidden])'
  capture nilbc_press_coverage news/ '.press-card__links'
  capture nilbc_show_detail shows/2025-09-barrington/ 'img[src$="layout.svg"]' 1488,930
  capture nilbc_booking book-us/ '#room-and-loading-requirements'
)
```

Review each WebP at full size and update its alt text if the visible content changes.
The homepage image also appears in the README.
