# Show prose review

## December 12 public-page audit

The rolling 24-hour review covered the 13 commits after `3e68fd4` through `df266b2` and
the local edits present that evening. The net diff touched 56 public Markdown pages. The
review also included text supplied by catalogs, templates, and build hooks. Git identifies
the committer, so the review used changed text as its scope regardless of who drafted it.

| Pages | Evidence and disposition |
| --- | --- |
| Join and FAQ | The old club membership page, dated June 21, 2022, listed $50 individual and $75 joint dues and invited prospective members to a meeting. Article IV of the [bylaws](../site_src/members/downloads/niltc-bylaws-v2.0.docx) requires an application process and Board approval. It calls for an annual dues recommendation. The public pages now refer current rates and meeting arrangements to the club. |
| About and Member resources | The set draft is dated by the January 2023 club post. The group photograph is credited to a January 2004 meeting. The two records stay separate. |
| Build galleries, builder profiles, glossary, Castle Collab and standards | Checked gallery links against their source shows and the club's own builder identifications. Kept Kenn and Susan's Harry Potter credits. Corrected the glossary's claim about turnout spacing and identified the front edge of the shared-track display. |
| Dated shows and archive navigation | Removed the suggestion that the same clock tower returned at Warrenville. Separate gallery captions identify what appears in each show. The holiday page uses the original Warrenville flyer for the 16th annual show's name and venue. Other show-to-theme links use the destination's name when the archive cannot establish a connection. |
| Press & coverage | Reviewed 42 cards. Fourteen carry story details checked against the publisher, including ABC7's live report at the 12th Cantigny show. Corrected press dates against publisher bylines, including June 1, 2015 for the Roger Snow profile. Other cards give the club's own event listing or a labeled related link. Gallery photos do not establish what a reporter saw. |
| Home, booking and visiting | The home edits link to documented themes and visitor destinations. Booking now points directly to Barrington's floor plan and photographs. The visitor guide no longer promises directions for every historical library. |
| Library map and directory | The map includes the featured scheduled show as well as past shows. Its count and legend now refer to show records. The directory supplies directions when a street address is known. |

The club still needs to confirm current dues, the formal application sequence, and how show
points affect full membership. See the [club feedback review](CLUB_FEEDBACK_REVIEW.md).
The show-page inventory below is a separate, older structural scan.

## Purpose

Review published show text against a club or host source before retaining, revising, or removing
it. This inventory follows the instruction in [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md) that public
pages do not receive AI-authored event prose, recaps, or awards narratives.

## Completed scan

- Reviewed all 193 `site_src/shows/*/index.md` pages structurally on 2026-12-12.
- Excluded generated calendars, gallery markup, layout sections, photo credits, and external-link
  lists. Those have separate catalog, media, and layout review paths.
- Found 49 authored sentences under `Display`, `The display`, or `Show layout` across 30 pages.
  Most describe a reviewed drawing and are supported by the source note in that page's generated
  layout block. They are diagram captions, rather than event recaps.

Removed the repeated sentence "Cityscapes and running trains filled the display." from the
four Palatine and Streamwood pages below. The counts above describe the scan before removal.

## Review queue

| Priority | Pages | What to check | Disposition after review |
| --- | --- | --- | --- |
| Verified | `2002-03-high_wheeler` and About | The club's original history records five exhibitors and a 17-by-22-foot layout. | Keep the facts on the current site and retain the [original NILTC club history](https://niltc.org/about) as a maintainer reference. |
| High | `2018-03-palatine`, `2022-03-streamwood`, `2024-05-palatine`, `2024-10-streamwood` | "Cityscapes and running trains filled the display." has no named source in the page. | Removed the generic sentence. |
| Verified | `2018-03-palatine` | The host advertised approximately 200 feet of track. | Retained the attribution to the library and linked directly to [page 4 of its newsletter](https://www.palatinelibrary.org/sites/default/files/2018-02/PalatineNewsletterMarch-May-2018.pdf#page=4). |
| Verified | `2011-12-cantigny` | The Herald counted 18 club exhibitors. | The show page links to [the original report](https://www.dailyherald.com/20111210/news/record-crowd-expected-for-annual-lego-train-show/). |
| Verified | `2002-06-tca_convention` | Tim Courtney's convention report identifies the club's second show and credits three new members' modules. | Attribute the details on [About](../site_src/about/index.md) to [the original report](https://news.lugnet.com/announce/?n=1675). |
| Verified | `2003-03-all_american_railroad` | The club's show report records four exhibitors and the use of monorail. The period show notice identifies the North Campus fieldhouse. | Link both sources from the [show page](../site_src/shows/2003-03-all_american_railroad/index.md). |
| Verified | `2018-11-elgin` | The library reported 180 feet of track and 112 buildings by 13 builders. | Give the library's counts on the [show page](../site_src/shows/2018-11-elgin/index.md) and link its [annual report](https://www.gailborden.info/pdf/2018-2019_annual_report.pdf#page=17). |
| Verified | `2016-02-dupage_history_museum` | The museum's annual report counts 773 visitors at the February show and credits Ron Szymczak's photograph. | Link the [report and photograph](https://wheatonparkdistrict.com/wp-content/uploads/DCHM-2016-Final-Annual-Report.pdf#page=9) from the show page and Show gallery. |
| Verified | `2017-02-arlington_heights` | The library reported 6,325 visitors on Feb 11 and 12. | Attribute the count to the [library report](https://www.ahml.info/sites/default/files/2018-08/February%202017%20Board%20Packet.pdf#page=138). |
| Verified | `2013-08-wizard_world` | The organizer's Aug 6 release lists NILTC on the Sunday Kids Day passport at the Donald E. Stephens Convention Center. | Link the [organizer's release](https://www.1888pressrelease.com/sunday-is-kids-day-at-wizard-world-chicago-comic-con-pr-484406.html) from the show page. |
| Medium | Layout-description pages named below | Confirm the selected source revision remains the public interpretation. | Keep source-backed geometry wording compact. Remove personal, visitor, or outcome claims that the drawing cannot establish. |

## Layout-description pages

`2024-01-nicholas_conservatory`, `2024-02-morton_arboretum`,
`2024-03-mount_prospect`, `2024-04-huntley`, `2024-06-brickworld`,
`2024-09-geneva`, `2024-12-brickworld_holiday_joy`, `2025-01-morton_arboretum`,
`2025-04-villa_park`, `2025-05-joliet`, `2025-06-brickworld`,
`2025-09-barrington`, `2025-10-oswego`, `2025-11-tinley_park`,
`2025-12-arlington_heights`, `2026-02-schaumburg`, `2026-03-aurora`,
`2026-04-wheaton`, `2026-05-algonquin`, `2026-06-brickworld`,
`2026-08-mount_prospect`, `2026-09-lake_zurich`, `2026-10-northbrook`, and
`2026-11-downers_grove`.

The current layout review record is [SHOW_LAYOUT_GAPS.md](SHOW_LAYOUT_GAPS.md). It establishes
which selected drawing supports each published interpretation and records known uncertainty.

For other club feedback and open dependencies, see the [club feedback review](CLUB_FEEDBACK_REVIEW.md).

## Repeatable review

1. Read a candidate paragraph beside its show record, source comment, and external links.
2. Preserve directly supported facts and source-backed layout captions.
3. Ask a member to supply a source or replacement wording for narrative, attendance, visitor, or
   outcome claims.
4. Record the evidence in the show record or page comment, then run
   `source source_me.sh && python3 -m pytest -q tests/test_show_page_markdown.py`.
