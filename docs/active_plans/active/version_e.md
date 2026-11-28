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
- Review the 23 show folders in Roger's current archive and publish each eligible final drawing.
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
| 5 | Calendar | Calculate the Chicago-local month and upcoming listing during the site build. | Show confirmed dates. |
| 6 | Detail pages | Keep one individually authored Markdown page for each confirmed or tentative show in the catalog. | Link available photos and layouts. |
| 7 | Archive | Add progressive sorting to the table. | Browse with a keyboard or no script. |
| 8 | Visitor content | Migrate shows, builds, and membership material; generate collection sections locally. | Verify the five audience paths. |
| 9 | In the news | Generate outside coverage and social links locally from `data/`, then commit the output. | Preserve source attribution. |
| 10 | Booking | Explain the exhibit and inquiry details. | Give hosts a direct email path. |
| 11 | Revision review | Compare Roger's archived drawings with available evidence. | Use final drawings only. |
| 12 | Layout artwork | Prepare the template and draw eligible show diagrams. | Publish clean vectors. |
| 13 | [Release candidate](#release-candidate-review) | Run integrated checks, the audience walkthrough, and a short visual review. | Verify real visitor tasks and record editing instructions. |
| 14 | Pages release setup | Keep the template in the repository root for manual setup. | Maintain the minimal workflow and setup instructions. |

Parallel-plan ready: yes. The catalog, brand, editorial content, and layout review can run
independently. Integrate media after agreeing on show IDs.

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
phone layouts. Gate on behavior and meaningful visual defects.
Record unresolved final-drawing evidence privately. Eligible diagrams can ship independently.

## Rollout and release checklist

Keep the Pages workflow template at the repository root. The site owner sets up the workflow
and Pages manually. Commit the locally generated collection output with its YAML source updates.
Run content checks and release verification locally, and use the minimal Pages workflow to build
and publish the reviewed static content with the date-sensitive views. Record live status
after deployment and successful public route checks. See
[SITE_MAINTENANCE.md](../../SITE_MAINTENANCE.md).
