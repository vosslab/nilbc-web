# Club website screenshots

See how visitors find a show, explore the club's history, or ask about hosting. The screenshots
come from the local GitHub Pages preview. Upcoming dates change as the schedule is updated.
[Visit the live club website](https://vosslab.github.io/nilbc-web/).

- [Home](#home) and [Visit on a phone](#visit-on-a-phone)
- [Past shows](#past-shows), [Library show map](#library-show-map), and [A show page](#a-show-page)
- [For libraries and venues](#for-libraries-and-venues)
- [Refresh the collection](#refresh-the-collection)

Select a screenshot to see it at full size.

## Home

Matchstick greets visitors alongside the next public show. **Find a show** opens the schedule,
and the homepage also has routes for joining, hosting, member resources, and press.
The homepage spotlights a past show with a photo from the archive.
[Open Home](https://vosslab.github.io/nilbc-web/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Club homepage with Matchstick, the next public show, and brick-built animals from the Algonquin library show.](screenshots/nilbc_homepage.webp)
<!-- screenshots:end -->

## Visit on a phone

Visit groups upcoming shows by month. Open an individual show to check dates, hours, and
the venue, or use the ZIP finder to look within 10 miles.
[Open Visit](https://vosslab.github.io/nilbc-web/shows/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Phone view of Visit with the ZIP finder and the Glenside Library show dates, hours, and highlighted calendar days.](screenshots/nilbc_visit_phone.webp)
<!-- screenshots:end -->

## Past shows

Sort the archive by date, village, region, or venue type. When club records include them,
the table also shows how many builders exhibited and details about the track and layout.
[Open Past shows](https://vosslab.github.io/nilbc-web/shows/past-shows/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Past shows sorted newest first, with columns for village, venue type, and track details.](screenshots/nilbc_past_shows.webp)
<!-- screenshots:end -->

## Library show map

Select a town or library pin to open its entry in the Library show directory. Interstate shields,
colored host districts, and Lake Michigan help visitors get their bearings.
[Open the library map](https://vosslab.github.io/nilbc-web/shows/library-map/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Library show map with blue interstate lines, route shields, eight region colors, and a blue Lake Michigan gradient.](screenshots/nilbc_library_map.webp)
<!-- screenshots:end -->

## A show page

Every show has a page with its dates and venue. The venue box gives visitors an address,
directions, and a compact Chicagoland map where the club has location records. Archive pages
add photos, track plans, and exhibit details where available.
[Open the September 2025 Barrington show](https://vosslab.github.io/nilbc-web/shows/2025-09-barrington/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Barrington show page with a riverside railway photo, a library address and map pin, and a display plan.](screenshots/nilbc_show_detail.webp)
<!-- screenshots:end -->

## For libraries and venues

Event planners can see what the club brings and learn what to send in a booking inquiry,
from room dimensions and truck access to dates and budget.
[Open the booking page](https://vosslab.github.io/nilbc-web/book-us/).

<!-- screenshots:begin (managed by screenshot-docs) -->
![Booking page with room and truck access requirements, an inquiry checklist, and the booking email button.](screenshots/nilbc_booking.webp)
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
  capture nilbc_past_shows shows/past-shows/ '.show-archive tbody tr'
  capture nilbc_library_map shows/library-map/ '.library-map__graphic svg' 1440,1080
  capture nilbc_show_detail shows/2025-09-barrington/ 'img[src$="layout.svg"]' 1488,930
  capture nilbc_booking book-us/ '#room-and-loading-requirements'
)
```

Review each WebP at full size and update its alt text if the visible content changes.
The homepage image also appears in the README.
