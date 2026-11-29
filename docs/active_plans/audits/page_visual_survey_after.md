# Page visual survey: after snapshot

## Result and scope

The rebuilt site has the same 179 unique source paths and routes as the frozen
[page_visual_survey.csv](page_visual_survey.csv): 154 show pages and 25 other pages.
[page_visual_survey_after.csv](page_visual_survey_after.csv) is the complete AFTER enumeration,
including source/built hashes, normalized asset paths, counts, word counts, and dispositions.
The saved CSV was read back and aggregated in code; no source, route, built counterpart, or local
image/map-base asset is missing. The BEFORE CSV and [page_visual_survey.md](page_visual_survey.md)
remain byte-identical to the inherited snapshot.

This is a local build and browser inspection, not a deployment or blanket certification of event-era
venue bookings. Calendars, directions links, and external albums are not embedded photographs.
Matchstick notes are intentional visual breaks, not documentary imagery. Header/footer assets and
hidden text remain excluded. Counting rules otherwise match the BEFORE report; the runtime survey's
illustration allowlist adds only the new limited tabletop SVG.

## Saved inventory totals

Categories are mutually exclusive. Pages with photographs may also have maps or calendars.

| Status | BEFORE | AFTER |
| --- | ---: | ---: |
| Non-mascot content imagery | 109 | 115 |
| Map only | 50 | 50 |
| Matchstick note only | 1 | 8 |
| Calendar only | 7 | 6 |
| Text only | 12 | 0 |
| Total | 179 | 179 |

| Rendered element | Instances | Pages |
| --- | ---: | ---: |
| Article images, including Matchstick | 215 | 123 |
| Non-mascot images | 204 | 115 |
| Photographs, all kinds | 156 | 85 |
| Show, club, and builder photographs | 86 | 19 |
| Venue photographs | 65 | 65 |
| Instructional castle photographs | 5 | 1 |
| Layout SVG images | 29 | 29 |
| Linked video thumbnails | 14 | 14 |
| Other explanatory graphics | 5 | 4 |
| Inline maps | 139 | 139 |
| Matchstick images | 11 | 11 |
| Matchstick notes | 10 | 10 |
| Calendar blocks | 86 | 67 |
| Playable videos or video iframes | 0 | 0 |
| External photo, album, and credit links | 271 | 102 |
| External video and channel links | 40 | 16 |

The source has 214 literal images: 72 Markdown and 142 raw HTML images. The extra rendered image
is the existing hook-injected home spotlight. The 139 maps comprise 138 show-venue maps and the
library-host map. The survey excludes 537 chrome images and 2,327 chrome SVG instances.

## All baseline candidate dispositions

These are the original 19 candidates, not the separate list of 67 show pages without lead images.
All 13 general-page candidates now have an appropriate visual break. Six short show records are
intentionally retained without filler or a misleading Chicagoland map.

| Baseline candidate | Final disposition | AFTER status |
| --- | --- | --- |
| [site_src/faq.md](../../../site_src/faq.md) | Existing Canadian Pacific 7309 photograph, dated Ela library caption and preserved credit; native full-image link. | Content imagery |
| [site_src/glossary/index.md](../../../site_src/glossary/index.md) | Existing Barrington freight-yard photograph and dated credit above glossary jump links. | Content imagery |
| [site_src/members/index.md](../../../site_src/members/index.md) | Existing coordinator reminder promoted into one Matchstick note. | Note only |
| [site_src/news/index.md](../../../site_src/news/index.md) | Existing Cantigny group photograph, explicitly dated December 2016, before coverage lists. | Content imagery |
| [site_src/shows/index.md](../../../site_src/shows/index.md) | Existing host-check reminder promoted into one Matchstick note; ZIP controls retained. | Note only |
| [site_src/shows/past-shows.md](../../../site_src/shows/past-shows.md) | Existing Paris photograph, explicitly Brickworld 2016, before the unchanged archive table. | Content imagery |
| [site_src/standards/index.md](../../../site_src/standards/index.md) | Existing double-straight-track standard image and explanatory link. | Content imagery |
| [site_src/standards/plexiglas.md](../../../site_src/standards/plexiglas.md) | Installed-height reminder promoted into one Matchstick note; panel and installed heights remain distinct. | Note only |
| [site_src/standards/power-distribution-through-brick-built-roads.md](../../../site_src/standards/power-distribution-through-brick-built-roads.md) | Matchstick archive context distinguishes the 2017 lighting project from current battery-powered trains. | Note only |
| [site_src/standards/skirting.md](../../../site_src/standards/skirting.md) | Matchstick peel-back and assigned-tote cue; complete numbered instructions preserved. | Note only |
| [site_src/standards/tables.md](../../../site_src/standards/tables.md) | Original limited cut-outline/support-centerline SVG, caption, and full-size native link; no invented construction details. | Content imagery |
| [site_src/standards/themes.md](../../../site_src/standards/themes.md) | Small playful Matchstick note; original family-audience rule preserved. | Note only |
| [site_src/standards/train-specifications.md](../../../site_src/standards/train-specifications.md) | Wider-train push-test reminder promoted into one note; dimensions and obstacle-owner rule retained. | Note only |
| [site_src/shows/2018-03-brick_days/index.md](../../../site_src/shows/2018-03-brick_days/index.md) | Retain useful calendar and explicit outside-map venue text; 56 non-calendar words. | Calendar only |
| [site_src/shows/2019-03-brick_days/index.md](../../../site_src/shows/2019-03-brick_days/index.md) | Retain useful calendar and explicit outside-map venue text; 59 non-calendar words. | Calendar only |
| [site_src/shows/2021-07-brick_days/index.md](../../../site_src/shows/2021-07-brick_days/index.md) | Retain useful calendar and explicit outside-map venue text; 48 non-calendar words. | Calendar only |
| [site_src/shows/2022-04-brick_days/index.md](../../../site_src/shows/2022-04-brick_days/index.md) | Retain useful calendar and explicit outside-map venue text; 51 non-calendar words. | Calendar only |
| [site_src/shows/2023-04-brick_days/index.md](../../../site_src/shows/2023-04-brick_days/index.md) | Retain useful calendar and explicit outside-map venue text; 48 non-calendar words. | Calendar only |
| [site_src/shows/2027-05-brick_days/index.md](../../../site_src/shows/2027-05-brick_days/index.md) | Retain useful calendar and explicit outside-map venue text; 75 non-calendar words. | Calendar only |

Two additional placements improve pages that already had imagery:

- [site_src/about/index.md](../../../site_src/about/index.md): move the complete existing Cantigny
  group-photo/caption pair immediately after the opening paragraph.
- [site_src/book-us.md](../../../site_src/book-us.md): move the existing Barrington harbor image before
  room/loading requirements; use its existing full rendition and a dated caption with preserved credit.

No canonical photograph, media-catalog field, attribution, CSS, framework, or dependency changed.
Same-website reuse does not establish an open license or permission for outside reuse. No presentation
photograph or third-party image was imported. The table diagram shows only the supported
60 3/8 by 40 1/4-inch cut outline and two centerlines 20 inches from the nearest short ends; unresolved
slot, bevel, cutoff, hardware, and leg geometry remains unresolved.

## Built and browser verification

The final strict MkDocs build completed successfully with stable input hashes before and after
execution. It produced 424 files; the additional built file is the new tabletop SVG. Ordinary
collection generation refreshed exactly nine expected marked outputs and then passed `--check`.
No layout region, layout YAML/SVG, authored visual preface, calendar date/highlight, photo, or credit
was changed by that refresh.

The prefixed local preview was served under `/nilbc-web/`. Saved browser cases were read back:

- 47 routes at both 1440 x 900 and 390 x 844: 94 unique route/viewport cases.
- All 15 changed visual pages, address-affected pages, the library map, gallery, pending venues,
  six intentional calendar retentions, and a wide-plan spot check are included.
- 84 article-image instances decoded successfully, including the actual remote thumbnails in scope.
  No image had a clipping ancestor; no case had page-level horizontal overflow or a page exception.
- Final quality-90 WebP captures were inspected as pixels, including focused lower-page views and
  original-pixel address-card sheets. No retained PNG intermediates were created.
- All six new native full-image/diagram link placements were exercised by click and keyboard at both
  widths: 24 activations, correct response bytes/routes, and working Back navigation. The existing
  wide-layout native link was also keyboard-exercised at both widths.
- Eight branch-directory keyboard journeys verified focus, grouping, directions targets, and show
  navigation. Old/new Geneva groups contain five/two events, and historic Helen Plum contains two.
  Both Joliet show-card directions targets were inspected without opening external navigation.
- The existing 16 Playwright contracts pass against current `dist`, without `--build`. ZIP behavior
  includes controlled fixture coverage; this is not a claim that every page control was exercised.
  External directions/media, booking mail, and geolocation were not activated.

Visual limits: tabletop fine print and wide-plan member labels are small on phones; full-size native
links work. The library map's dense small markers/labels are supplemented by the keyboard-reachable
text directory. Long pages require scrolling; focused screenshots do not imply viewport-edge text
is clipped by a container. The two console resource errors were isolated-preview `/favicon.ico`
404s after opening standalone images, not missing content assets. No source/CSS workaround was added.

## Checks and remaining failure

Executed from the repository root:

```bash
source source_me.sh && python3 devel/generate_content.py
source source_me.sh && python3 devel/generate_content.py --check
source source_me.sh && python3 -m mkdocs build --strict
npm run check
source source_me.sh && python3 -m pytest tests/
./run_playwright_tests.sh
```

- Generation/currentness, strict build, code checks, and 16 Playwright contracts pass.
- Pytest: **2,763 passed, 1 failed**. The mandatory checkout disk-budget test passed.
- The remaining failure is the existing Markdown-link check on
  [site_src/standards/tables.md](../../../site_src/standards/tables.md), line 65: its parser treats the
  linked image's fraction-bearing alt text as path-like link text. The SVG exists and renders; real
  click/keyboard tests return its exact built bytes. The inherited Tables source is preserved because
  authoring changes there are outside this integration owner's scope. The failure is not waived.
- An initial attempt to disable automatic hygiene fixes with `--no-ascii-fix` exited 4 because this
  checkout does not expose that option. The actual prescribed full suite above was then executed.
- Code-check warnings: five existing `html_to_pdf` console warnings, one existing Playwright sort
  comparator warning, and a missing package-lock warning. No matching Node unit-test lane exists.
  The build also emits the Material project's MkDocs 2 advisory.
- Direct working-tree checks include untracked AFTER files and the inherited new SVG, rather than
  relying only on index-discovered files. The Tables link-parser finding remains explicit.

## Address evidence boundary

All 154 built venue cards agree with their actual source projection, including street, directions
or town-search destination, pin kind, and projected coordinates. That is a rendering check, not
certification of all historical or future bookings. The joined audit retains 32 unresolved library
and 13 unresolved nonlibrary occurrences, plus five qualified historic-building inferences.

The follow-on distinguishes Joliet's Ottawa and Black Road branches, old/new Geneva buildings,
Helen Plum's historical Maple Street location without a guessed ZIP, and supported River Forest,
Warrenville, and Southland addresses. The 2016 fundraiser remains unresolved. Future Aurora and
Tinley Park venue cards retain town-center labels rather than inheriting old branches. Aurora's
existing April 15-16, 2028 dates are preserved; Tinley Park remains month-only. No show dates change.

No staging, commit, push, deployment, live-site/service operation, private-source publication, or
external-source mutation was performed. Local evidence and exact source/build preservation receipts
remain outside public site content.
