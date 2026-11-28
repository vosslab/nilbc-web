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

## Scope

- Reconcile the club spreadsheet, legacy archive, live site, and reviewed D content.
- Implement the homepage, visit and archive views, show detail pages, builds, joining, member
  resources, press coverage, and the host inquiry page.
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
| 5 | Calendar | Generate the Chicago-local month and upcoming listing. | Show confirmed dates. |
| 6 | Detail pages | Generate a route per event. | Link available photos and layouts. |
| 7 | Archive | Add progressive sorting to the table. | Browse with a keyboard or no script. |
| 8 | Visitor content | Migrate shows, builds, and membership material. | Verify paths for the six documented audiences. |
| 9 | In the news | Generate outside coverage and social links from `data/`. | Preserve source attribution. |
| 10 | Booking | Explain the exhibit and inquiry details. | Give hosts a direct email path. |
| 11 | Revision review | Compare Roger's archived drawings with available evidence. | Use final drawings only. |
| 12 | Layout artwork | Prepare the template and draw eligible show diagrams. | Publish clean vectors. |
| 13 | Release candidate | Run integrated checks and record editing instructions. | Deliver a verified artifact. |
| 14 | Pages release setup | Keep the template in the repository root for manual setup. | Prepare the inactive workflow and setup instructions. |

Parallel-plan ready: yes. The catalog, brand, editorial content, and layout review can run
independently. Integrate media after agreeing on show IDs.

## Test and verification strategy

Check routes, asset placement, calendar boundaries, sorting, and private-source exclusion.
Review rendered desktop and phone layouts. Gate on behavior and meaningful visual defects.
Record unresolved final-drawing evidence privately. Eligible diagrams can ship independently.

## Rollout and release checklist

Keep the Pages workflow template at the repository root. The site owner sets up the workflow
and Pages manually. The local build and verification finish independently. Record live status
after deployment and successful public route checks. See
[SITE_MAINTENANCE.md](../../SITE_MAINTENANCE.md).
