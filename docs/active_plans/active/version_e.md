# Plan: Northern Illinois Brick Club website, Version E

## Context

Version E rebuilds the club site with Material for MkDocs and GitHub Pages. The NILBC name starts
in 2027 and carries forward the same club's full NILTC history.

## Objectives

- Fit the homepage overview and primary visitor routes into the first ordinary 16:10 desktop view.
- Publish a dedicated page per documented show, a next-show calendar, and a sortable archive.
- Publish sanitized diagrams from verified final drawings and help prospective hosts book a display.

## Design philosophy

Pair Dalpha's density with Dbeta's photography. Build from a shared show catalog and standard HTML.
Keep one copy of each asset under its club-wide or show-specific folder.
Generate collection sections locally from YAML, then review and commit their Markdown output.
Write each show's page as its own Markdown document so its story, photos, and diagrams can vary.

## Scope

- Reconcile the club spreadsheet, legacy archive, live site, and reviewed D content.
- Implement the homepage, visit and archive views, show detail pages, builds, joining, member
  resources, press coverage, and the host inquiry page.
- Generate the gallery, press and social links, builder index, glossary, and social footer config
  locally with `source source_me.sh && python3 devel/generate_content.py`, including
  `mkdocs_social.yml` for Material's footer.
- Migrate existing show pages into tracked Markdown once, then edit their content individually.
- Recover exact-event photos and factual show metadata from reviewed public club sources.
- Review the 23 show folders in Roger's current archive and use the selected final revisions
  to publish diagrams of their tables and main track.
- Produce a tested Pages artifact with a Chicago-time rebuild schedule.

## Non-goals

- Treat the live domain cutover and older drawing acquisition as separate releases.

## Milestone plan

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Foundation | Configure the static build and Pages artifact. | Serve a clean build. |
| 2 | Show records | Reconcile the source lists and stable IDs. | Account for each event. |
| 3 | Venue facts | Add verified venues, regions, and statistics. | Preserve unknown values. |
| 4 | Homepage | Apply branding and reuse curated images. | Reach the primary tasks from Home. |
| 5 | Calendar | Calculate the Chicago-local month and upcoming listing during the site build. | Show one month-grouped chronology with exact-date calendars and members-only badges. |
| 6 | Detail pages | Keep one individually authored Markdown page for every approved catalog show. | Lead with a show photo or video, venue exterior, or exact-date calendar; keep display plans secondary. |
| 7 | Archive | Add progressive sorting to the table. | Browse with a keyboard or no script. |
| 8 | Visitor content | Migrate shows, builds, and membership material; generate collection sections locally. | Verify the five audience paths. |
| 9 | In the news | Generate outside coverage and social links locally from `data/`, then commit the output. | Preserve source attribution. |
| 10 | Booking | Explain the exhibit and inquiry details. | Give hosts a direct email path. |
| 11 | Revision review | Compare Roger's archived drawings with available evidence. | Use final drawings only. |
| 12 | Layout artwork | Prepare the template and draw eligible show diagrams. | Publish clean vectors. |
| 13 | [Release candidate](#release-candidate-review) | Run integrated checks, the audience walkthrough, and a short visual review. | Verify real visitor tasks and record editing instructions. |
| 14 | Pages release setup | Keep the root template and the installed Pages workflow to build and publish steps. | Publish the reviewed static artifact. |
| 15 | Photo recovery | Add exact-event club photography with verified source and credit. | Give more show pages a useful view of the display. |
| 16 | Archive facts | Recover documented venue facts and display statistics with provenance. | Make the archive more informative without inventing values. |
| 17 | Final-layout evidence | Corroborate final drawing revisions against independent show evidence. | Identify a safe first diagram or record why none qualifies. |
| 18 | Display diagrams | Draw an eligible final layout as a compact, editable SVG. | Help visitors and hosts understand a real exhibit. |
| 19 | Booking facts | Publish documented room and loading guidance. | Help venues assess a practical fit before inquiring. |
| 20 | Release verification | Review the built artifact through the five audience paths on desktop and phone. | Confirm the published site supports real visitor tasks. |

Parallel-plan ready: yes. Photo recovery, archive facts, layout corroboration, and booking-source
research use separate evidence. Diagram work depends on an eligible drawing. The final review uses
the built artifact after the evidence changes are integrated.

## Closeout milestones

### M15 Photo recovery

Depends on M6 because catalog IDs identify the matching show page and image folder.

Use the existing media schema for photos that match an exact show date and have a documented
club-owned or permitted source. Preserve the source URL, credit, dimensions, and alt text.
Generate the photo regions and gallery locally. Keep an external album as a linked source when
reuse terms are unknown.

Complete this milestone when every recoverable exact-event source has either become a credited
local gallery or remains a source link with its reuse evidence recorded. The content generator,
show-page tests, and built image links establish completion. A source without an exact event match,
credit, or reuse evidence stays out of the local image collection.

### M16 Archive facts

Depends on M2 and M3 because facts attach to stable show and venue records.

Search the reviewed club archive, organizer listings, and public coverage for village, venue type,
region, members exhibiting, track feet, and layout style. Add a value only when the source
supports that exact show. Store its citation with the record or detail page and leave unverified
fields empty.

Keep a reported installed total in `track_feet`. When a selected drawing has a labeled scale,
store its rounded main-route estimate separately as `planned_main_track_feet`. It measures each
distinct centerline, includes bridge track once, and leaves out secondary yards and sidings. The
archive labels the estimate as plan-based and gives a reported total priority. Keep the drawing
and measurement evidence private.

Complete this milestone when all facts supported by the available source inventory are applied.
The sortable archive and its individual show pages must render the same sourced values. The catalog
checks and archive browser test provide the regression path. Unverified fields remain empty.

### M17 Final-layout evidence

Depends on M2 because a drawing must map to one canonical show ID.

Match each retained Roger PDF to the exact show date and venue. Select the highest version
letter. For repeated letters, select Roger's most recent upload. Record the chosen source
privately. Treat the resulting diagram as the display plan. Use dated installation evidence
for any statement about how the show was set up.

Record the chosen drawing and explain any conflict in its internal date or venue. Continue
independent content and release checks while resolving a conflict. Use the
[source handoff](../workstreams/version_e_delivery.md#remaining-content-and-source-handoff) for
the inventory and follow-up leads.

### M18 Display diagrams

Depends on M17 because SVG geometry represents a corroborated final drawing.

Transcribe the eligible layout as public-safe YAML and generate its concise SVG with the
Brick Track Planner-backed renderer and show image hierarchy. Show the table footprints, main
track, bridge decks when supported, and builder first names when public. Keep source PDFs private.
Render the SVG in the site at desktop and phone widths, and compare it against the retained drawing
before publishing.

Where the drawing has a labeled scale, derive a rounded planned main-track length from the same
main routes shown in the SVG. State the estimate as plan-based beside the display plan and retain
its private measurement record with the selected drawing.

Complete a diagram when it loads on the matching show page and matches the selected drawing.
Record any geometry the source leaves unclear. The diagrams can ship independently.

### M19 Booking facts

Depends on M10 because the host page supplies the booking route.

Use club records to publish a full-show room minimum only when the record identifies it as a
requirement. Publish documented examples, dimensions, loading needs, and room-planning questions
now. Keep the page clear that each venue receives a fit assessment when no general minimum exists.

Complete this milestone when the booking page lets a venue provide usable dimensions, circulation,
loading route, schedule, attendance, and budget, with every published numeric claim traceable to a
club or host record. Missing universal dimensions remain an explicit fact instead of an invented
threshold.

### M20 Release verification

Depends on M15, M16, M18, and M19 because it verifies the integrated visitor experience.

Build the static artifact locally, run the content generator check, Python suite, and browser
checks. Walk the five audience paths from Home at an ordinary desktop view and phone width. Check
the current Pages artifact and public routes against the revision it reports.

Complete this milestone when each audience can perform its task from the built artifact and the
current Pages route serves its identified artifact. A failed path becomes a specific
implementation task and the affected path is repeated. The workflow is already configured; local
release verification does not wait for a person to remain available.

### Release candidate review

**Complete.** An independent reviewer starts at Home and completes the
[five audience paths](../../SITE_AUDIENCES.md#five-release-paths) on desktop and phone. Record
what demonstrates each outcome in the [delivery ledger](../workstreams/version_e_delivery.md).

**Awesome.** Review the first ordinary 16:10 desktop view from the top of Home. Visitors can
tell who NILBC is, see a real show photo, and spot the next confirmed public show and all five
audience links. Use one compact header with a Home link, hamburger menu, search, and theme toggle
at desktop and phone widths. On a phone, look for the audience links near the top and in the menu.
At 1,180 and 1,440 pixels, verify the same menu behavior. Visit begins with `Home > Visit`, its
heading, and show information, with contextual links to the archive, library map, and show photos.
Use Visit for the calendar and practical show details. Compare a representative upcoming show
with an archived show for consistent layout, clear photos, and verified final diagrams where
available.

Report the first unmet outcome in visitor terms, with the audience, device, and page. For
example, "A host can't tell what to include in the booking email." The manager routes fixes
and repeats the affected paths or views before closing the review.

## Test and verification strategy

Check routes, asset placement, calendar boundaries, sorting, and private-source exclusion.
Run the local content generator after collection-data edits and review the tracked Markdown and
social footer config. Check that it preserves authored introductions and individual show pages.
Keep next-show selection, upcoming listings, archive membership, and map membership current during
the normal Pages build using the show catalog and Chicago-local date.
Use the [release candidate review](#release-candidate-review) for the rendered desktop and
phone layouts. Keep full-width reflow without a right-side table of contents. Gate on behavior and
meaningful visual defects. Check public facts against their sources before they enter the catalog.
Record unresolved final-drawing evidence privately.
Eligible diagrams can ship independently.

## Rollout and release checklist

Keep the Pages template at the repository root and the installed workflow under
`.github/workflows/`. Keep the locally generated collection output with its YAML source updates.
Run content checks and release verification locally. The existing workflow builds and publishes
the reviewed static content with the date-sensitive views. Record live status after deployment
and successful public route checks. See [SITE_MAINTENANCE.md](../../SITE_MAINTENANCE.md).
