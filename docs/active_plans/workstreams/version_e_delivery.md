# Version E delivery ledger

[Approved plan](../active/version_e.md). The initial release candidate contained 154 show pages
dating back to the club's first public event in March 2002. The catalog now has 153 shows
because both August 2003 Day Out with Thomas weekends share one page.

## Milestone evidence

| Milestone | Owner | Status and evidence |
| --- | --- | --- |
| M1 Static build | Build and Pages | Local build emits `dist/`. [mkdocs.yml](../../../mkdocs.yml), [build_github_pages.sh](../../../build_github_pages.sh) |
| M2 Show records | Catalog | The catalog supplies stable IDs for 136 NILTC-era shows and 18 confirmed or planned NILBC-era shows. [shows.yml](../../../data/shows.yml) |
| M3 Venue facts | Catalog | Reused verified venue details and public schedule links. Unrecorded statistics stay blank. [shows.yml](../../../data/shows.yml) |
| M4 Homepage | Design, browser checks | Captured the first 1280 x 800 and 1440 x 900 desktop view and the 390 x 844 phone view. [Homepage source](../../../site_src/index.md) |
| M5 Calendar | Show core | Generates confirmed shows using America/Chicago dates. Tests cover month boundaries and multi-day events. [test_show_hook.py](../../../tests/test_show_hook.py) |
| M6 Show details | Show core, content | Built all 154 detail pages from the catalog and connected available media by show ID. [show_media.yml](../../../data/show_media.yml), [shows.py](../../../site_hooks/shows.py) |
| M7 Archive | Show core, browser checks | Unified history and progressive table sorting. Browser tests cover keyboard sorting and browsing with JavaScript disabled. [smoke.spec.ts](../../../tests/playwright/smoke.spec.ts) |
| M8 Visitor content | Content, audience reviewers | Added [member resources](../../../site_src/members/index.md) and verified the five [release audience routes](../../SITE_AUDIENCES.md) on desktop and phone viewports. |
| M9 In the news | News catalog, maintenance | The build renders 40 published links and both social accounts from [news.yml](../../../data/news.yml) and [social.yml](../../../data/social.yml). [News page](../../../site_src/news/index.md) |
| M10 Booking | Content | The host page explains the exhibit, what to include, and how to email the club. [Booking page](../../../site_src/book-us.md) |
| M11 Drawing review | Layout review | Reviewed 47 private PDFs from 23 show folders. Final revision remains unverified for every show. The audit stays in `LOCAL_ONLY/version_e_layout_review.md`. |
| M12 Layout artwork | Layout review, show core | Generic SVG template and optional show diagram support are ready. No drawings qualified for publication. [layout_template.svg](../../../devel/layout_template.svg) |
| M13 Release candidate | Manager, reviewers | Built the site locally and documented editing and release checks. See the [release candidate standard](../active/version_e.md#release-candidate-review), the [walkthrough evidence](#release-candidate-walkthrough), and [SITE_MAINTENANCE.md](../../SITE_MAINTENANCE.md). |
| M14 Pages setup | Build and Pages | Prepared the inactive root template with a daily Chicago-time schedule for manual setup. [deploy-pages.yml](../../../deploy-pages.yml) |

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
- A final-drawing marker or independent confirmation is required for a public diagram. Keep
  source PDFs and revision notes private. Draw eligible diagrams as final revisions are verified.
- The local release check precedes the site owner's manual Pages setup. Domain cutover is a
  separate release.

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

The first desktop view showed the club identity, all five audience links, the next confirmed
public show, and a wide photo of the Barrington display. The phone view showed the five audience
links and the next show's date and venue. Both views had a public calendar on Visit. The Morton
Arboretum show appeared in the confirmed member-only section with the host's admission rules.
Upcoming Glenside and archived Northbrook shared the same event-page structure. Northbrook's
photos showed the display. Diagram review is pending a verified final drawing.
