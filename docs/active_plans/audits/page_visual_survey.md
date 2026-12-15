# Page visual survey: before snapshot

## Snapshot and scope

- Capture start: `2026-11-29T20:02:52.916819+00:00`.
- Capture finish: `2026-11-29T20:02:54.446594+00:00`.
- This is a frozen BEFORE inventory, not a final inventory after venue reconciliation or visual
  additions. The parent is checking addresses, including Joliet's branch and Schaumburg's main
  library. A map's presence here does not certify its address or pin.
- Enumerated all 179 Markdown files below `site_src`: 154 show pages and 25 other pages.
  All 179 have unique built routes and present HTML counterparts in the existing `dist`.
- [page_visual_survey.csv](page_visual_survey.csv) is the complete enumeration. It records exact
  source-to-route-to-built-file mappings, element counts, image/map evidence, word counts,
  classifications, recommendations, and source/built SHA-256 values.
- No content, assets, inputs, hooks, existing docs, tests, index, or build output changed in this
  audit. No build, server, commit, staging, deployment, or external-source mutation ran.

## Classification rules

- [mkdocs.yml](../../../mkdocs.yml) declares `docs_dir: site_src` and `site_dir: dist`.
  Root and nested `index.md` files map to their directory's `index.html`; other Markdown files
  map to `<stem>/index.html`. CSV routes include the public `/nilbc-web/` prefix.
- Read source image syntax and raw image tags, then parse each built page's one
  `article.md-content__inner`. Retain nested articles until the actual content root closes.
  This includes the home spotlight and all builder profiles, not just the first nested article.
- Count non-mascot `<img>` instances separately as photographs, linked video thumbnails, layout
  SVGs, or other explanatory graphics. Five castle-construction images are real photographs,
  not CAD drawings; direct image inspection resolved that distinction.
- Inline venue-pin and library-host SVG maps qualify as content visuals, even when marked
  `aria-hidden`. Their surrounding venue/directory text supplies their textual context.
- Count `aside.matchstick-note` separately. Matchstick comments are a user-authorized visual
  break, not documentary photographs. The home mascot figure is not a comment.
- Calendars do not count as images. A thumbnail linking to YouTube is a content image, not a
  playable embedded video. External photo, album, credit, channel, and video links are counted
  as anchor occurrences, not embedded visuals or unique external resources.
- Exclude header/footer/drawer logos, social SVGs, theme controls, head metadata, scripts,
  styles, hidden text, and SVG title/description text. The CSV's article word count includes
  headings, links, and table cells. The second word count also excludes calendar blocks;
  it is not a prose-only count. All words use ASCII alphanumeric tokens with internal
  apostrophes/hyphens. The display title containing a registered mark uses `&#174;` in the CSV.

## Baseline page status

These categories are mutually exclusive; an image page may also contain maps or calendars.

| Status | Show pages | Other pages | Total |
| --- | ---: | ---: | ---: |
| Non-mascot content image | 99 | 10 | 109 |
| Map only | 49 | 1 | 50 |
| Matchstick note only | 0 | 1 | 1 |
| Calendar only | 6 | 1 | 7 |
| Text only | 0 | 12 | 12 |
| Total | 154 | 25 | 179 |

- 159 pages have non-mascot imagery or a map; Join adds one valid Matchstick-only break.
- 19 pages have neither: 12 text-only and 7 calendar-only. These are the action candidates below.
- All 70 pages without a non-mascot `<img>` are explicitly classified in the CSV:
  50 map-only, 1 Matchstick-only, 7 calendar-only, and 12 text-only.
- 69 source files have no literal image; the source-only test is insufficient. The prior list
  of missing show lead images is a different, narrower measure, not this all-pages result.

## Element inventory totals

Counts below come from re-reading the saved CSV. Image counts are occurrences, not unique assets.

| Element | Instances | Pages |
| --- | ---: | ---: |
| Literal source images, including Matchstick | 201 | 110 |
| Rendered article images, including Matchstick | 202 | 110 |
| Rendered non-mascot images | 198 | 109 |
| Photographs, all kinds | 152 | 81 |
| Show/club/builder photographs | 82 | 15 |
| Venue photographs | 65 | 65 |
| Castle-construction photographs | 5 | 1 |
| Layout SVG images | 29 | 29 |
| Linked YouTube thumbnail images | 14 | 14 |
| Other explanatory graphics | 3 | 2 |
| Inline maps | 139 | 139 |
| Matchstick images | 4 | 4 |
| Matchstick comments | 3 | 3 |
| Calendar blocks | 86 | 67 |
| Playable video / video iframe | 0 | 0 |
| External photo/album/credit links | 271 | 102 |
| External video/channel links | 40 | 16 |

The 201 literal source images comprise 59 Markdown images and 142 raw HTML images.
The 139 inline maps comprise 138 show-venue maps and one library-host map. No other article
inline SVG, iframe, object, embed, or canvas was found. All referenced local built image/map-base
assets exist; remote thumbnail availability was not fetched or browser-tested.

## No-visual general pages

These 13 other-page candidates include the calendar-only Visit listing. Word counts exclude
calendar blocks. Recommendations are proposals, not additions made by this audit.

| Markdown source | Status | Words | Simplest useful improvement |
| --- | --- | ---: | --- |
| [site_src/faq.md](../../../site_src/faq.md) | text only | 337 | Add a short Matchstick note beside the train-power answer. |
| [site_src/glossary/index.md](../../../site_src/glossary/index.md) | text only | 1161 | Reuse the credited Barrington yard thumbnail beside Yard. |
| [site_src/members/index.md](../../../site_src/members/index.md) | text only | 133 | Add a Matchstick reminder to confirm module dimensions and connections. |
| [site_src/news/index.md](../../../site_src/news/index.md) | text only | 642 | Reuse one credited club-display photo above the coverage lists. |
| [site_src/shows/index.md](../../../site_src/shows/index.md) | calendar only | 359 | Add a compact Matchstick note about checking host hours and admission. |
| [site_src/shows/past-shows.md](../../../site_src/shows/past-shows.md) | text only | 1939 | Reuse one dated, credited club-show photo above the archive table. |
| [site_src/standards/index.md](../../../site_src/standards/index.md) | text only | 286 | Add a Matchstick reminder to check assigned table size and connections. |
| [site_src/standards/plexiglas.md](../../../site_src/standards/plexiglas.md) | text only | 108 | Add a Matchstick installation reminder; a verified batten-edge photo is optional. |
| [site_src/standards/power-distribution-through-brick-built-roads.md](../../../site_src/standards/power-distribution-through-brick-built-roads.md) | text only | 492 | Add a Matchstick archive-context note; a rights-checked assembly slide is more useful. |
| [site_src/standards/skirting.md](../../../site_src/standards/skirting.md) | text only | 79 | Add a Matchstick reminder to peel the skirt back over itself. |
| [site_src/standards/tables.md](../../../site_src/standards/tables.md) | text only | 1198 | Add a Matchstick compare-before-cutting note; prefer a credited underside photo when available. |
| [site_src/standards/themes.md](../../../site_src/standards/themes.md) | text only | 23 | Optional small Matchstick invitation to Builds; 23 words are not a wall of text. |
| [site_src/standards/train-specifications.md](../../../site_src/standards/train-specifications.md) | text only | 149 | Add a Matchstick push-test reminder beside the wider-train section. |

## Calendar-only show candidates

Each page below has a calendar but no embedded image, inline map, video, or Matchstick note.
The rendered venue box says the Council Bluffs venue is outside the Chicagoland map. Its Google
Maps directions link is not an embedded map. The simplest improvement is a short Matchstick
note explaining the out-of-region trip and pointing readers to host travel details. Keep the
calendar. A genuinely local venue map is another option after venue verification; do not force
these pages onto the Chicagoland map or reuse a different year's layout as an event record.

| Markdown source | Words | Simplest useful improvement |
| --- | ---: | --- |
| [site_src/shows/2018-03-brick_days/index.md](../../../site_src/shows/2018-03-brick_days/index.md) | 56 | Add the short Matchstick out-of-region/travel note described below. |
| [site_src/shows/2019-03-brick_days/index.md](../../../site_src/shows/2019-03-brick_days/index.md) | 59 | Add the short Matchstick out-of-region/travel note described below. |
| [site_src/shows/2021-07-brick_days/index.md](../../../site_src/shows/2021-07-brick_days/index.md) | 48 | Add the short Matchstick out-of-region/travel note described below. |
| [site_src/shows/2022-04-brick_days/index.md](../../../site_src/shows/2022-04-brick_days/index.md) | 51 | Add the short Matchstick out-of-region/travel note described below. |
| [site_src/shows/2023-04-brick_days/index.md](../../../site_src/shows/2023-04-brick_days/index.md) | 48 | Add the short Matchstick out-of-region/travel note described below. |
| [site_src/shows/2027-05-brick_days/index.md](../../../site_src/shows/2027-05-brick_days/index.md) | 75 | Add the short Matchstick out-of-region/travel note described below. |

The 2019 page also links an archived Pirzyk.org album. That is a possible photo lead, not an
embedded image or verified reuse permission. The 2018 page links a host newsletter PDF;
2021 and 2023 have no external media link. None of these short records is a long prose wall.

## Useful existing visual breaks

- [site_src/join/index.md](../../../site_src/join/index.md) has a Matchstick note but no
  documentary image or map. Retain it; another image is not required to satisfy this request.
- [site_src/builds/index.md](../../../site_src/builds/index.md) and
  [site_src/shows/visiting.md](../../../site_src/shows/visiting.md) also have Matchstick notes,
  alongside five build photos and one rules-sign graphic respectively.
- All 154 show pages share the show-intro template. Of the 49 map-only show pages, 48 also
  have calendars. Those repetitive records already have a content visual; do not add generic
  photographs merely to pass an image test. The six calendar-only show pages are the exceptions.
- The long/dense no-image general pages are Glossary (1,161 words), Tables (1,198),
  Press & coverage (642), and Historic road-power project (492). Past shows has 1,939 words
  largely in a structured archive table, not an unformatted prose wall. The CSV flags these
  using a descriptive 400-word review threshold, not a pass/fail requirement.
- [site_src/builds/builder-profiles/index.md](../../../site_src/builds/builder-profiles/index.md)
  has four photos across twelve profile articles. Eight profiles have only text/photo links;
  the page is not globally text-only. This is an optional within-page improvement, not a
  missing-page-image finding.
- The glossary's existing Yard reference can use
  [Barrington yard photograph](../../../site_src/assets/images/shows/2025-09-barrington/photos/barrington_yard_2025.webp).
  [site_src/assets/images/shows/2025-09-barrington/photos/barrington_yard_2025.webp](../../../site_src/assets/images/shows/2025-09-barrington/photos/barrington_yard_2025.webp).
  A clearly dated archive example is
  [site_src/assets/images/shows/2016-06-brickworld/photos/paris_night_2016.webp](../../../site_src/assets/images/shows/2016-06-brickworld/photos/paris_night_2016.webp).
  Preserve their current credits, captions, and show attribution. No new external asset or
  publication permission was established in this inventory.

## Source and rendered reconciliation

- [site_hooks/library_map.py](../../../site_hooks/library_map.py) injects the maps.
  [site_src/shows/2002-03-high_wheeler/index.md](../../../site_src/shows/2002-03-high_wheeler/index.md)
  has no literal image but its built article has a venue-pin map.
  [site_src/shows/library-map.md](../../../site_src/shows/library-map.md) has only a map marker
  in source; the built article has the full inline SVG and directory.
- [site_hooks/shows.py](../../../site_hooks/shows.py) injects the home spotlight, upcoming
  listing, and archive. The built home article has an Algonquin animal-display photo nested
  inside its spotlight article although literal home source contains only Matchstick.
- MkDocs rewrites relative image paths for non-index Markdown routes. Comparing normalized
  source-asset paths against built-asset paths resolves those apparent discrepancies.
  No unexplained source/rendered image disagreement remains.
- Excluded chrome totals: 537 image instances and 2,327 inline SVG instances across 179 pages.
  For example, the Matchstick-head header/drawer/footer logos and YouTube/Flickr footer SVG
  icons do not make a text-only article count as illustrated. Head/OG images were not counted.

## Verification and handoff

Run from the repository root with the existing Python bootstrap. The helper is read-only and
prints JSON; it does not write the audit or rebuild the site.

```bash
source source_me.sh && python3 /home/vosslab/.hermes/cache/scratch/page_visual_inventory.py survey
source source_me.sh && python3 /home/vosslab/.hermes/cache/scratch/page_visual_inventory.py verify
source source_me.sh && python3 /home/vosslab/.hermes/cache/scratch/page_visual_inventory.py check
git diff --no-index --check /dev/null docs/active_plans/audits/page_visual_survey.csv
git diff --no-index --check /dev/null docs/active_plans/audits/page_visual_survey.md
```

- Capture: 179 rows, 179 unique original paths, 179 unique routes; 154 show and 25 other pages.
- Saved-CSV verification at the `2026-11-29T20:06:23Z` checkpoint: exit 0, no omitted/extra
  Markdown paths, missing built HTML, changed source hashes, or changed built HTML hashes.
- Artifact check: exit 0; both files pass ASCII, exactly one final newline, no CR characters,
  and no trailing whitespace. All 31 relative report links resolve inside the repository;
  no unreviewed gap recommendation remains.
- Both no-index patch-hygiene commands return exit 1 with empty diagnostic output. Exit 1 is
  expected for new files compared with `/dev/null`; no whitespace error was reported.
- No browser rendering, new build, full pytest suite, external link/permission validation, or
  deployment verification ran. This is a source plus existing-built-HTML baseline, not a live
  visual acceptance or venue-address correctness claim.
- Preserve the CSV as BEFORE evidence. The parent chooses content/venue changes; a fresh owner
  should capture and verify the AFTER inventory against the eventual rebuilt output.
