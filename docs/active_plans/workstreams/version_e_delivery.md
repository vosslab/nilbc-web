# Version E delivery ledger

[Approved plan](../active/version_e.md). The initial release candidate contained 154 show pages
dating back to the club's first public event in March 2002. The catalog now has 153 shows
because both August 2003 Day Out with Thomas weekends share one page.

## Milestone evidence

| Milestone | Owner | Status and evidence |
| --- | --- | --- |
| M1 Static build | Build and Pages | Local build emits `dist/`. [mkdocs.yml](../../../mkdocs.yml), [build_github_pages.sh](../../../build_github_pages.sh) |
| M2 Show records | Catalog | The catalog supplies month-based IDs for 135 NILTC-era shows and 18 NILBC-era shows approved for publication. [shows.yml](../../../data/shows.yml) |
| M3 Venue facts | Catalog | Reused verified venue details and public schedule links. Unrecorded statistics stay blank. [shows.yml](../../../data/shows.yml) |
| M4 Homepage | Design, browser checks | Captured the first 1280 x 800 and 1440 x 900 desktop view and the 390 x 844 phone view. [Homepage source](../../../site_src/index.md) |
| M5 Calendar | Show core | Generates the current monthly chronology using America/Chicago dates, with exact-date calendars and members-only badges. Tests cover month boundaries and multi-day events. [test_show_hook.py](../../../tests/test_show_hook.py) |
| M6 Show details | Show core, content | All 153 catalog events have an editable show page, including both public weekends of Day Out with Thomas on one page. [show_media.yml](../../../data/show_media.yml), [shows.py](../../../site_hooks/shows.py) |
| M7 Archive | Show core, browser checks | Unified history and progressive table sorting. Browser tests cover keyboard sorting and browsing with JavaScript disabled. [smoke.spec.ts](../../../tests/playwright/smoke.spec.ts) |
| M8 Visitor content | Content, audience reviewers | Added [member resources](../../../site_src/members/index.md) and verified the five [release audience routes](../../SITE_AUDIENCES.md) on desktop and phone viewports. |
| M9 In the news | News catalog, maintenance | The build renders 40 published links and both social accounts from [news.yml](../../../data/news.yml) and [social.yml](../../../data/social.yml). [News page](../../../site_src/news/index.md) |
| M10 Booking | Content | The host page explains the exhibit, what to include, and how to email the club. [Booking page](../../../site_src/book-us.md) |
| M11 Drawing review | Layout review | Selected Roger's highest revision letter for each show, using the latest upload for repeated letters. The 47-PDF source inventory for 23 shows stays in `LOCAL_ONLY/`. |
| M12 Layout artwork | Layout review, show core | Added 23 editable SVG display plans to their show pages. Each plan includes an accessible description, revision credit, and a full-size link. [Example show page](../../../site_src/shows/2024-03-mount_prospect/index.md) |
| M13 Release candidate | Manager, reviewers | Built the site locally and documented editing and release checks. See the [release candidate standard](../active/version_e.md#release-candidate-review), the [walkthrough evidence](#release-candidate-walkthrough), and [SITE_MAINTENANCE.md](../../SITE_MAINTENANCE.md). |
| M14 Pages setup | Build and Pages | The installed workflow uses a minimal Pages build and daily Chicago-time schedule. The month-based show URLs are live. [Installed workflow](../../../.github/workflows/deploy-pages.yml) |

## Decisions and dependencies

- The show catalog supplies event IDs to the archive, detail pages, media, and future diagrams.
  Catalog reconciliation and media preparation ran independently before the assets were matched
  to those IDs.
- The site carries the full NILTC history into the 2027 NILBC name. The archive and press page
  both cover earlier club activity.
- The press page covers outside media. The build reads checked-in coverage and social links,
  and the local preview reloads after data edits. Independent checks preserved the coverage,
  verified the generated links and confirmed the strict build works offline.
- Early records use contemporary club or organizer evidence and link to it where available.
  The [first display](https://news.lugnet.com/trains/org/niltc/?n=20) was March 2-3, 2002.
  Bensenville uses the [library's calendar](https://bensenville.librarycalendar.com/event/northern-illinois-lego-train-club-display-6017).
- The highest version letter identifies Roger's final drawing. Use the latest upload when
  he posted that letter more than once. Keep source PDFs and the revision record private.
- The configured Pages workflow publishes after a push to main. Run the release checks locally.
  Domain cutover is a separate release.

## Local verification

- The strict and Pages builds passed. The Python suite passed 1,023 checks in a scratch
  snapshot with a fresh index because the workspace index still lists deleted draft pages.
  Four Chromium smoke tests passed, including archive sorting and browsing without JavaScript.
- The release build produced one detail route for every catalog record and kept draft drawings
  and data source files out of the public artifact. The review resolved project-relative links,
  assets, and fragments and confirmed the published image hierarchy.
- First-viewport captures are in the local QA directory `/tmp/nilbc-version-e-qa/`, including
  `final-home-1280x800.png`, `final-home-1440x900.png`, and `final-home-390x844.png`. The archive
  phone recheck is in `final-archive-390x844-fixed.png`.

### Release candidate walkthrough

The November 28, 2026 local preview check started at Home on a 1280 x 800 desktop and a
390 x 844 phone viewport. The same site-side outcomes were available on both.

| Audience | Observed outcome |
| --- | --- |
| General public | Found the December 12-13 Glenside Library show, address, available hours, host link, and the visitor guide linked from the show page. |
| Potential members | Reached shared display examples, found the 18+ eligibility rule and family show link above the membership inquiry, and verified the Board's original DOCX link. |
| Potential venues | Viewed a show photo, found the inquiry checklist, and verified the exhibit invitation draft link. |
| Current members | Found the club standards, Brick Track Planner, and the published Glenside show details. |
| Media | Found the club's founding history, the Glenside host's event link, the media contact, and coverage attributed to the Chicago Tribune. |

The first desktop view showed the club identity, all five audience links, the next public show,
and a wide photo of the Barrington display. The phone view showed the five audience links and the
next show's date and venue. Both views had a public calendar on Visit. The Morton Arboretum show
appeared in the month chronology with a members-only badge and the host's admission rules.
Upcoming Glenside and archived Northbrook shared the same event-page structure. Northbrook's
photos showed the display.

The closeout build passed strict MkDocs, generated-content verification, 2,249 Python tests,
and 14 Playwright tests. The five audience tasks passed at 1440 by 900 and 390 by 844. All 23
display plans decoded on their matching show pages. The Mount Prospect plan fit both widths
and opened as a standalone SVG. The current live Pages site serves the month-based URLs.

## Remaining content and source handoff

Use the exact show ID from [shows.yml](../../../data/shows.yml) when matching an album, report,
or drawing. The opening month and town help locate the event. Confirm the year, dates, and venue
inside the source before entering it. Inclusion in `events:` approves publication; use `month`
when only the month is known. Follow the [maintenance guide](../../SITE_MAINTENANCE.md) for the
catalog, photos, and authored show pages.

### Photos and show records

- The archive has 134 past shows as of November 28, 2026. Eight have local photography.
  Three have a documented exhibitor count, seven have a reported track length, 23 have a
  plan-derived main-track estimate, and 26 have a classified track layout. Track layout records
  the main-route shape, while scenery and other display details stay on the show page. Three
  estimates overlap a reported figure, so 27 archive rows have a track-length value. Village and region are
  recorded for 133 shows and venue type for 129.
  The newly corrected Mount Prospect show illustrates how to reconcile a date and a layout
  description against its host records. [March 2024 Mount Prospect](../../../site_src/shows/2024-03-mount_prospect/index.md)
- The local D&beta; archive already supplies the seven 2025&ndash;2026 photo sets, and the
  club's 2016 Brickworld photo is also in the media catalog. Search the other shows first.
  The legacy archive has exact-event external photo links for 37 shows. Look for the originals
  and uploader credit in the matching Discord archive thread or [NILTC Facebook page](https://www.facebook.com/NILTC).
  In the local legacy checkout, `design_d_revised/data/photo_shows.yml` and
  `ARTIFACTS/discord_archive_shows/provenance.json` index the prior import.
- Place an exhibit photo or video after the page H1, then use closer photos in the page gallery.
  Take the event ID, original filename, public source link when available,
  photographer credit, and evidence for reuse as a set. Put confirmed files under
  `site_src/assets/images/shows/<event-id>/photos/` and register them in
  [show_media.yml](../../../data/show_media.yml). Keep an attributed album link when the
  original stays with its publisher. Keep restricted threads and source notes in private storage.
- Search the same exact-event records for `members_exhibiting`, `track_feet`, and
  `layout_style`. Use an actual exhibitor count and total installed track length, with the
  existing approximate flag when the source gives an estimate. Show attendance, total club
  membership, exhibit dimensions, and module assignments are separate facts. Prefer an
  final drawing, installed description, or footage for a layout style. Record the basis beside the fact and
  leave unsupported fields empty.
- Keep reported installed totals in `track_feet`. A separate `planned_main_track_feet` may record
  a rounded route estimate from a selected drawing. Roger adds his own section directly to that
  drawing rather than the online request form. Trace the complete main route at the labeled
  scale, count bridge spans once per running route, leave out yards and sidings, and round to
  10 feet using two 40-inch legs for a standard quarter-turn. It describes the plan, never the
  installed display, and the archive gives reported totals priority.
- Add a credited exhibit image, any recovered facts, and the source links to that show's page.
  Run the local content generator and show-page pytest from the maintenance guide. Check that
  the archive row and generated media links resolve in the built site.

### Roger's display plans

The retained archive contains 47 PDFs across 23 shows. Compare the selected revision against
its date and venue in the catalog and transcribe its public display geometry into
`data/show_layouts/<event-id>.yml`. Generate `layout.svg` and the matching Markdown region with
the local content generator, then check its render at desktop and phone widths. For older archives,
use the highest letter for each show and the most recent copy of that revision.

Where a drawing has a labeled scale, trace each distinct main-route centerline, include track
over bridges once per route, and leave out secondary yards and sidings. Round the result before
adding `planned_main_track_feet` and state it beside the display plan as an estimate. Keep the
source PDF and measurement evidence in private storage.

### Booking minimum

The [booking page](../../../site_src/book-us.md) gives the documented 2003 setup as a scale
example and asks every host about usable floor space, circulation, truck access, and timing.
The club's published standards describe a modular layout planned around the venue. Add a
universal minimum only if a club record actually defines one, with usable dimensions and
clearance for visitors. [Club layout standards](../../../site_src/standards/index.md)
