## 2026-12-02

### Additions and New Features

- Add 17 credited historical layout drawings to 16 galleries and defer unverified track SVGs.
- Add ten credited photos from Matt De Lanoy's NILTC Flickr album to eight past-show pages.
  Replace venue exteriors on the 2013 Geneva, Wizard World Chicago, and Addison pages.
- Add 299 verified photos to 94 Past Shows pages from the club's Facebook, Instagram, Discord,
  and Brickshelf archives. Eight shows receive their first hosted show photos, and 94 completed
  shows now have at least twelve photos.
- Add 24 photos from dated club Facebook posts to five 2026 show galleries. Add the first
  ten show photos for Brickworld Chicago and bring Aurora and Algonquin to ten each.
- Add 199 verified club archive photos to 28 show galleries from 2022 through 2025.
  Twenty-two shows in that period now have ten photos, including all seven 2022 shows.
- Add 11 onsite photos to three 2024 show galleries. Bring the 2024 Brick Days Omaha gallery
  to ten photos.
- Add a Midwest venue map to out-of-region show pages, including Brick Days Omaha in
  Council Bluffs and the National Train Shows in Cincinnati and Detroit.
- Add 407 credited Brickshelf photos across 51 past shows, bringing each to ten photos.
  Add the first stills to Cantigny's December 2010 page and recover club display photos for
  Day Out with Thomas, the 2004 Midwest LEGO Train Show, and the 2009 Geneva History Center show.

### Behavior or Interface Changes

- Feature eight Cantigny flyers and the 2006 Southland and 2007 Geneva History Center flyers.
- Exclude verified 2025 and later promotional graphics from the private photo collection.
- Link the 2016 DuPage show to the museum report and record the five 2016 Facebook album leads.
- Remove venue exterior photos and their credits from the nine show pages that have club photos.
- Shorten public photo source credits across the site. Remove repeated show names and dates
  from gallery captions and retain archive uploader details in the catalog comments.
- Require evidence for the exact event before adding a show photo. Exclude promotional images
  and off-site preparation from show galleries.
- Show branch and campus qualifiers on a second line in Past shows. Use the same series names
  on individual show pages and keep distinct historical edition names as subtitles there.
- Pin the May 2016 Chicago Choral Artists fundraiser to Grace Lutheran School as the likely
  venue. Cite the Wednesday Journal for the confirmed February 2018 venue.
- Move venue research notes from the public summaries to page source comments on four shows.
- Remove the dead Daily Herald link from the 2010 Scarecrow Fest page and retain the official
  Lincoln Park reference.
- Update the March 2026 Aurora show to the current Santori Library website.
- Link the April 2025 Brick Days Omaha show to Brickmania's event calendar after the retirement
  of the LEGO Ambassador Network site.
- Pin the retained 2003 What Will You Make? event to the Shops at North Bridge in Chicago.
- Pin the October 2010 St. Charles Scarecrow Fest to Lincoln Park at West Main and 4th streets.
- Add Forest View Educational Center's address and campus pin to the January 2007 FIRST LEGO
  League tournament page. Note the fieldhouse as the likely location within the center.
- Add the Pheasant Run Resort's historical address and site pin to the June 2002 convention page.
- Pin the August 2005 LEGO Day at Wonder Works to the museum building in Oak Park.
- Use the Lyons Township High School Fieldhouse address and map pin for the 2003 All American
  Railroad Show. Mark the venue as inferred from later editions.
- Use the McCormick Place campus pin for the October 2010 LEGO KidsFest show page.
- Add the Johnsburg Public Library street address, directions, and building pin to the
  April 2011 show page.
- Remove Facebook photo collection links from show pages and builder profiles. Keep the
  photos and credits hosted on the site.
- Remove links to the retired club gallery from seven show pages and direct members to the
  club site's track specifications for track planning.
- Credit Kerry by first name in public photo credits.
- Keep the 2003 What Will You Make? event page and photos at their existing address. Remove the
  event from Past shows and show navigation. Clarify that a show requires a club display.

### Developer Tests and Notes

- Verify checkpoints and keep provenance, duplicate records, and frame picks. Sort print flyers from social promotions.
- Archive the obsolete compact-video probe and its scratch helpers outside the test tree.
- Sort archive photos by source, account, year, and show, with monthly folders for unmatched
  photos. Flatten social downloads and file Brickshelf recovery records with the source.
- Reconnect 243 hosted photos to verified originals and record the remaining Jim Pirzyk album leads.
  Recover nine Cantigny 2015 photos and a crop. Feature the 2017 Warrenville flyer on its show page.
- Review Matt De Lanoy's Flickr album and identify candidate photos for eight empty galleries.
- Add a local-list Flickr downloader that files photos and JSON by album, capture year, and month.
- Add a local photo index by show year and document `LOCAL_ONLY` as working storage.
- Document Flickr pool and member leads and the separate reuse rules for press and hobby photos.
- Record the show photo requirements in [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md) and the
  evidence required for gallery admission in [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md).
- Add a private image date catalog for matching archived photos to show dates and source records.
- Add a Python checker for external links in the built site with verified Wayback suggestions.
- Prune duplicate and fixture-specific tests while keeping coverage for public show data,
  track geometry, photo navigation, and accessible map and site navigation.

## 2026-12-01

### Additions and New Features

- Recover three shows from the Brickshelf mirror for Past shows. Add What Will You Make? in
  Chicago in 2003, the 2005 All American Railroad Show in La Grange, and LEGO Day at Wonder Works
  in Oak Park in 2005.
- Add 105 credited Brickshelf photographs to 51 historical show pages, including the three
  recovered shows. Keep a private album-to-show index and link each export to its source file.
- Record the club's permission to reuse photographs from the three members in the Brickshelf
  mirror in [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md).

## 2026-11-30

The completed local implementation and archived required-completion plan below
supersede this day's earlier running/pending, paired-image, partial-Facebook and unfulfilled-Downers
projections. Earlier 202/25/705 and 396/564/37 counts, paused D10/import/review entries and failed
GETs remain dated history, not current blockers, retroactive passes or a deployment claim.

### Additions and New Features

- Add 20 member-channel videos to 20 existing show pages: 19 from Matt (@PepaQuin) and one
  Great Ball Contraption clip from Scott R. (@DHCP1121). Keep all prior content and players,
  with lower Member video sections, linked channel credits, native YouTube links and one local
  canonical poster each. Record the supplied member-channel identities in human guidance.
- Document Matchstick's speaking style and sample lines in
  [MATCHSTICK_SPEAKING_STYLE.md](MATCHSTICK_SPEAKING_STYLE.md).
- Recover 25 historical shows from the Brickshelf mirror and add credited album links or display
  details to 20 existing show pages. Record two members at the 2011 Johnsburg library show.
- Fill in five missing track layout types in Past shows from the published SVG plans.
- Add five layout-based main-track estimates to Past shows. Use the layout estimate when available
  and display lengths in feet with a compact approximation symbol.
- Add 11 dated shows from 2007 through 2009 to the past-show archive. Match ten to Kevin K.'s
  Brickshelf albums and record the club's August 2, 2001 formation announcement on About.
- Add 31 club Facebook photos to 11 historical show pages and eight club Instagram photos to
  Mount Prospect, Brickworld Chicago, and Geneva in 2024. Record club-account website reuse in
  [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md).
- Add [SOCIAL_IMAGE_CATALOG.md](SOCIAL_IMAGE_CATALOG.md) to summarize the Facebook, Instagram,
  and Discord holdings and identify shows with candidate photos and remaining source gaps.
- Add five club archive photographs to the November 2026 Downers Grove show and one each to
  Arlington Heights 2025 and Wheaton 2026. Use a single canonical WebP per photo for all views.
- Catalog local image sources with file and show indexes, duplicate checks, and visual review
  sheets. Shortlist photographs for the first November 2026 Downers Grove gallery.
- Add ten supplied Beyond the Brick Brickworld Chicago tours below the existing show media on
  their exact 2013, 2014, 2017-2019 and 2022-2026 pages. Keep the 2023/2025 titles as tours, not
  invented complete tours; deduplicate the repeated 2014 URL. Each addition has one canonical
  poster, the existing click-to-embed behavior, linked creator credit and an independent native
  YouTube link. Preserve all prior page content and the four existing 2012 Cantigny clips.
- Add [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md): one cleanly named canonical WebP per
  photograph for grids, leads, and native image views, capped at 1600 pixels on the longest edge
  without upscaling. Require ordinary filenames without display-role or resolution-rendition
  suffixes, with no exception for a lone `_grid` file. This defines the required result, not
  completed asset consolidation.
- Complete the parent-accepted local seven-event recovery: 210 new photographs / 396 WebPs /
  111,249,826 bytes, bringing the catalog to 304 photos/27 stanzas with 94/20 inherited.
  Cantigny contributes 68 photos and Brickworld A34/B0; keep setup/ABC before fixed first still
  5295221 then 67, original-derived Brickworld lead5072718 and qualified 2011 source association.
  All 564 photo paths include 168 inherited; existing schema/generator/native media remain.
- Record the parent-accepted local four-album integration: 84 photographs and 144 exact WebPs
  (32,864,580 bytes) for TCA 2002, Midwest 2003, Geneva History Center 2011 and Crystal Lake 2011.
  Its frozen checkpoint has 202 photos/25 event stanzas and 705 isolated built files, preserving
  the 53,317-byte prior catalog prefix, 118 inherited photos/21 stanzas and all 37 video players.
  These are checkpoint counts, not a concurrent live-product census or deployment.
- Record accepted private admissions for Cantigny (68 photos/136 WebPs) and Brickworld 2011
  (34/68), together 102 photos/204 WebPs/62,994,698 bytes. Brickworld B contributes no public
  photos and three supported private alternatives; A retains its original-derived 1600-pixel lead.
  The separately owned combined import is running, not parent-accepted as integrated.

### Behavior or Interface Changes

- Calculate approximate main-track lengths from the routes drawn in each layout SVG and use the
  same estimate on the show page and in Past shows. Keep library estimates for shows without a
  layout SVG.
- Rewrite all 11 Matchstick speech bubbles from the voice guide and tighten the guide's sample lines.
- Default out-of-state show regions to full state names and keep Council Bluffs under Nebraska.
  Drop the redundant Elgin label from Gail Borden Public Library and use Central Library
  consistently for Schaumburg.
- Give all 11 Matchstick notes a playful, curious voice while keeping their practical advice.
- Apply the hybrid suburb and county regions to the show archive. Use Chicago for city venues,
  Northern Illinois for Rockford, and Michigan for Detroit.
- Replace Venue type with Event type in Past shows and classify displays by who organized the event.
  Classify the 2016 Abbey Resort weekend as a Community Event. Leave the 2013 and 2017 Abbey
  Resort entries and the 2014 Blackberry Farm entry open pending event-specific evidence.
- Split Year and Date in Past shows, with a distinct palette color for each year.
- Replace the Past shows photo with a Matchstick tip inviting visitors to open a show's page.
- Fill missing member counts in Past shows from the public layout credits, counting each
  builder once and including exhibit-only contributors.
- Use Wisconsin, Ohio, and Nebraska as Past shows region labels, with Council Bluffs grouped
  under Nebraska. Add state abbreviations to out-of-state entries in the Village column.
- Give recurring events consistent names in Past shows, including Cantigny Christmas Show.
  Keep library branch names and use the Village column for municipality details.

### Fixes and Maintenance

- Widen the Village column in Past shows so Schaumburg fits on one line.
- Credit Kevin K. as the photographer of the five reviewed ErasureMode show albums in the media
  catalog. Index the 35 supplied Brickshelf folders, record the separate KidsFest album lead, and
  correct the local Shedd Aquarium photo context.
- Point the visual survey's Barrington yard link at the canonical WebP.
- Complete and archive the same [legacy_show_media_recovery.md](archive/legacy_show_media_recovery.md)
  with the accepted trusted-source/native nine-GET CLI, independent SPEC/QUALITY, actual installed
  channel-metadata read and fresh integration ACCEPT. Record the two-page wiki update and complete
  H1-H4 local outcomes in the live private ledger; preserve decisive receipts outside prunable
  scratch. Keep the broader closure-fixture failure unpassed and R2's bounded nonblocking decision
  explicit. No resident activation, restart, deployment, staging or Native/task transition by this writer.
- Reconcile [legacy_show_media_recovery.md](archive/legacy_show_media_recovery.md)
  and its live private ledger with 304 canonical photos/27 events, 328 show images including 24
  posters, 47 players and completed private all-3468 Facebook analysis. Record the existing
  verified 32-image November Downers archive as a completed private pull, not a fresh GET or
  public admission. Preserve checkpoint_02/03/04 as history; current D1 follows
  [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md). Add required H1-H4 trusted-source/native-CLI,
  real-entrypoint regression, installed-launcher read and final integration tasks to this same
  implementation plan under manager R1. Hermes implementation/live acceptance remain pending;
  this documentation-only change runs no source/live read or global gate and closes no task.
- Complete the accepted local migration of 304 show photos across 27 events to one cleanly named
  canonical WebP per photo, capped at 1600 pixels on the longest edge without upscaling. Preserve
  native image links and video fallbacks; after ten tour additions, retain 24 single video posters.
  Independent SPEC, QUALITY and integration reviews pass for supported local product work.
- Exclude only the exact private Facebook source-inventory subtree from root TypeScript and
  both Prettier globs; preserve positive discovery and every check stage. Repair the historical
  Barrington audit link to the checksum-matched canonical image without restoring a thumbnail.
- Document the verified Codex workflow for read-only Discord access through Hermes on Aella.
- Download and verify 32 Downers Grove show photographs from Discord for the private local archive.
- Save 16 checksum-verified event photographs for four recent shows in private local storage.
  Include photos posted on or after each show's Saturday.
- Cap show-video figures and captions at the existing 23rem lead width, including activated
  players. Preserve intro-video sizing, image-only photos and grids, aspect ratios, and native links.
- Align [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md) with the single-file photo rule and actual
  pixel dimensions. Preserve the maintainer's no-pairs, clean-filename, and larger-cap preferences in
  [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md), without attributing the exact 1600 choice as a quotation.
- Shorten exactly 13 video action spans on eight pages. Preserve all 37 players, full titles,
  captions/credits/IDs/URLs/posters, independent native links and loader; runtime button/iframe
  names use the action spans. Parent closes QUALITY-001 through the different quality rereview;
  SPEC-001 remains closed through the earlier independent selector rereview.
- Complete D10's two-file Prettier negative CLI arguments in `check_codebase.sh` and `package.json`
  `format:write`, with exact protected-tree TypeScript exclusion retained. Preserve positive
  coverage, stages and diagnostics; no broad LOCAL_ONLY exclusion. Parent accepts guarded
  canonical exit0/PASS, zero protected attempts/operations and zero executed network.
- Reconcile [legacy_show_media_recovery.md](archive/legacy_show_media_recovery.md) and
  live private ledger to the parent-accepted integration ACCEPT with no blocking/new product
  findings. Preserve original inventory units, checkpoint_02 and interrupted cutoff_03; add a
  distinct final-current projection and released ownership. No new human guidance or task closure.
- Remove only three private Geneva configs' line-2 import `.ts` suffixes to resolve TS5097.
  The accepted corrective packet archives exact originals and preserves the other 97 historical
  payloads and seal. This bookkeeping records the repair; it changes no config or old packet.
- Close SPEC-001 through the accepted exact accessible-name selector correction and independent
  current five-player render/full maintained-spec re-review. Preserve every other test contract;
  this is selector acceptance, not playback, search repair or whole-site acceptance.
- Add only `exclude: ["LOCAL_ONLY/facebook-gallery-dl/**"]` to root TypeScript discovery in the
  accepted scope-only repair. Preserve option bytes, four include patterns, effective package
  exclusions, diagnostics and all 10 authored/193 program/four lint targets, including Geneva configs.
  The TypeScript owner is finished; the separate D10 formatter repair remains running.
- Reconcile [legacy_show_media_recovery.md](archive/legacy_show_media_recovery.md)
  and the private ledger to these parent-verified checkpoints. Retain the implementation-plan
  role, dated history and open milestones. [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md) stays unchanged;
  manager D9/D10 decisions are not new human guidance. No task transition or overall closure.
- Complete the fixed Facebook retrieved-pair review: all 234 formerly pending pairs receive
  decisions (226 different, seven reviewed unresolved, one new confirmation). Across all 246
  retrieved pairs the result is 235 different/seven unresolved/four confirmed. The original
  reader is finished and its bounded D5 lease ended; no new retrieval/reader authority follows.

### Decisions and Failures

- Preserve `final_combined_verification_01/` as sealed RED: 16 maintained passes/one timeout and
  two isolated repeats are not retroactively green. Parent prospectively closes FINAL-MAINTAINED-001
  using newer `reviews/final_maintained_triage_01/`: remove one PRIVATE shared `--disk-cache-dir`
  override only (1505ms backend wait versus 0ms, confirmed by first-context-close intervention).
  No product/test/config/asset/assertion/deadline/load-semantics change or font/search-reliability fix.
- Keep failed enclosing video/caption-assumption runs distinct from completed validated
  subprocedures/final caption proof. D9 retains inline cover; Back is route/image-visible context,
  not automatic focus (zero restores). Root40 inherited shell overflow, PHOTO-N01..03 and contrastA01
  stay LOW/nonblocking/unrepaired; A01 AA4.5 passes at 4.647475913992478, house5.5 does not.
  Eight inherited poster appearances stay NOT_EXERCISED/empty204, separate from 15 saved stills.
  Actual November 14-15 Downers photos stay UNPASSED; no live-reader, rights or absence inference.
- D9 clarifies existing no-crop/no-upscale requirements for encoded assets/native full targets,
  retaining inherited 16:10 lead/4:3 grid cover CSS. Measurements show 54 new identities framed
  inline (108/168 observations, eight lead observations); do not claim no inline cropping.
  Parent phone/desktop inspection found no demonstrated material subject/caption loss or overflow.
  Propagate D9 to downstream reviewers; add no icon, CSS, control or redesign gate.
- The accepted TypeScript repair stops native discovery attempts, but guarded canonical npm
  still exits 2: Prettier attempts one protected directory scan, denied before syscall with zero
  actual forbidden operations. D10 separately authorizes only negative Prettier discovery
  arguments while preserving positive authored coverage and every gate stage. Its owner must
  prove actual canonical exit 0/PASS and zero attempted forbidden operations; no result accepted yet.
  Unguarded root checks remain paused. Earlier canonical GREEN is execution, not privacy proof.
- Preserve the TypeScript investigation's unexpected first npm registry-metadata request as a
  disclosed non-offline deviation. The final guarded reproduction executes zero network and
  forbidden operations; no media or dependency install occurred. No retroactive privacy certification.
- Facebook's unchanged 2529-path scope (2292 frozen + 237 delta) has four frame-confirmed,
  221 reviewed-negative, seven unresolved and 2297 unretrieved files, not an exhaustive crop search.
  The new crop is an already represented Arlington Heights 2025 photograph; all four frames are
  existing website subjects. The disjoint 60 public-context plus four frame associations span
  11 events across mixed snapshots, not 64 in 2529 or a latest-download census. No automatic
  publication/rights admission follows. Actual November 14-15 Downers photos remain UNPASSED;
  eight announcements remain promotion-only, and unavailable live Discord proves no absence.

### Developer Tests and Notes

- Member-video verification preserves all 47 prior players; 20 additions bring the total to 67.
  All 20 canonical posters decode, reproduce at quality 90 / method 6 and contain no EXIF or XMP.
  Independent SPEC and different QUALITY reviews pass; fresh integration accepts without changes.
  Strict build, full pytest (3303 passed, zero failures/errors/skips), npm and generator `--check`
  exit zero. Maintained browser checks pass 17 tests; 80 member-control cases cover 20 videos at
  phone/desktop widths with and without JavaScript: 40 single-iframe activations with focus,
  40 no-JS poster journeys, 80 independent watch-link journeys and 120 Back returns, with zero
  page/console errors. Provider/watch pages use inert controlled HTML, not actual playback or
  availability proof. Two npm network attempts and 22 unsupported bypass probes are denied;
  zero network operations execute. No deployment, staging or commit is claimed.
- Remove the identity-checked obsolete compact-video probe after verifying its exact private archive.
  Unchanged full pytest passes all 3025 tests, including real checkout disk usage; guarded canonical
  npm and generator `--check` pass with zero protected attempts/operations and zero executed network.
  Keep the earlier 3024-pass/one-failure receipt below as pre-cleanup history.
- Follow-up guarded npm passes with zero protected attempts/operations and zero executed network;
  two endpoint-free sendto attempts remain denied. Preserve 14 TypeScript roots/197 program files,
  four lint roots and 15 lint/formatter targets. Exact link test and full 228-test link module pass.
  Full pytest records 3024 passed/one lane-policy failure from the out-of-scope temporary
  `tests/_temp/compact_show_videos_probe.mjs`; retain assertions, discovery and real disk-budget check.
- Accepted current strict build and generator before/final PASS; current isolated site910 = 909
  MkDocs plus empty `.nojekyll`, prior909/rootdist424 preserved. Eight label-route HTMLs and search
  index differ; `.nojekyll` only added. Existing six lint warnings, absent lockfile/Node-test skip
  and Material advisory remain. Two network sends/22 unsupported probes were denied: zero executed
  network is not zero attempted network or retroactive assurance for old unguarded/notifier runs.
- Full pytest actually reports 2887 passed/zero fail/error/skip; initial/corrected testcase multiset exact.
  Only REAL-checkout report/cleanup destinations privately confined; synthetic roots delegate
  unchanged helpers. Not ordinary real-root report-cleanup execution; no assertion/collection/
  fixer/budget-argv change. Initial four synthetic-root failures remain. Mandatory unchanged real
  `du -sk REPO_ROOT` passes: one verified du/3564 protected metadata operations/zero payload reads;
  four ordinary-operation and wrong-argv negative canaries denied.
- Newer unchanged focused run passes one; full has 17 expected, zero unexpected/skipped/flaky/retries.
  Actual full start `2026-11-30T10:06:17.497Z`, duration10818.375ms, same 17 identities/30000ms/four
  spec hashes; no CDP/NetLog in full run. Old RED/interrupted diagnostic skip1 stay intact. Triage
  has 112 payloads/5,415,579 bytes and integration46/1,494,359, parent-verified/accepted; seals in ledger.
- Reuse executed/current-joined UI: 28 photo contexts/840 joins/56 actual local native response-hash-
  decode-Back/56 gallery destinations; 148 video inventories/37 IDs/74 enhanced+78 native controlled
  HTML cases/five focus; 28 enlarged observations/436 nonspace glyphs/zero lost; eight complete
  Cantigny caption-order views. The exhaustive 252 video cases are separately rejoined, not rerun.
  All 27 new posters are exact; fixture HTML does not prove provider playback or availability.
- Documentation-only handoff is private at `bookkeeping_final_01/`. Its scoped Markdown/JSON checks
  and current-input projection distinguish exactly three intended doc changes from 1070 unchanged
  old inputs; all 861 public files,910current/909prior/424rootdist and prior sealed proofs preserved.
  No rebuild/global/browser gate is rerun for these non-MkDocs documents. All owners released;
  parent retains handoff verification and final supported-outcome transitions, not deployment.
- Parent verifies 157 small-album private artifacts, 150 public paths, 705 built files and all
  144 three-way WebP copies/full decodes/metadata; 16 photo cases prove 336 decodes and native
  response-hash/dimension/Back journeys, plus 16 supplementary Enter journeys and 296 controlled
  video cases. The frozen final maintained CURRENT built-site suite passes 17/17, no failures,
  skips, flaky results or retries; 169 focused tests/strict build and historical canonical logs
  remain separate. Parent freshly reran generator `--check`, exit 0. No global check is rerun here.
- Preserve Geneva's earlier 15/2 browser result and the later small-album 16/1 harness failure:
  the proxy wrongly denied exact local API CONNECT. A narrow harness correction precedes the
  unchanged full 17-pass rerun. Passing later suites does not diagnose/fix search intermittency.
  Parent literal comparisons preserve four complete calendars and all existing prose/links;
  moving two closing `div` tags on three routes is authorized structure, not authored prose.
- Accepted import repair has two historical canonical exit-0 runs with six inherited lint warnings,
  missing-lockfile warning and normal Node-test skip. Its 17/17/1 config listings are not browser
  runs. Selector re-review has 29 sealed artifacts, independent 5122-byte current fixture and
  full maintained spec 1 passed, zero skipped/flaky/retries. Parent independently re-rendered.
- Parent verifies 77 TypeScript artifacts/8,358,819 bytes plus exact root edit: native baseline
  one denied attempt, corrected config/typecheck zero attempts. Parent verifies Facebook's 93 new
  sealed files/31,446,294 bytes, 60 old files/seal, 51 decoded proofs/20,276,760 bytes and 440
  recorded reader operations. Bookkeeping reads completed metadata/proofs, not human originals.
- The earlier `bookkeeping_checkpoint_03/` attempt is INTERRUPTED/UNSEALED, not completed proof.
  Its pending import/D10/component/global/integration projections are historical and superseded by
  the final accepted local checkpoint above, never by manufactured missing receipts. Preserve
  adopted HEAD/index and the original UNPASSED_NOT_WAIVED Git assertion/unverified actor.
  No deployment, live playback, configuration change by this writer or Git write.

## 2026-11-29

### Additions and New Features

- Integrate 24 independently admitted March 2011 Geneva photographs as the local display lead
  and 23-photo grid, plus one gallery feature and 48 bounded WebPs. Preserve all 94 inherited
  photos across 20 event stanzas, the calendar, old prose, and native full-image links. Remove
  replaced venue-photo and credit markers. Omit raw-filename-only captions without inventing replacements.
- Add [legacy_show_media_recovery.md](archive/legacy_show_media_recovery.md)
  and private complete source-link inventories for the legacy Past shows and Pictures and Videos
  pages, keeping repeated links, source context, redirects, failures, and literal video IDs.
- Upgrade ten source-matched link-only legacy clips to click-to-load YouTube players and add four
  separately attributed prior-audit Brickworld clips for 2022-2025. Add 27 actual-thumbnail WebPs
  across nine show pages; retain all 23 prior players, reviewed leads, existing captions and prose,
  and native YouTube links. Credit each uploader without inferring a photographer or license.
- Integrate 26 independently admitted show photographs on eleven new gallery pages, with 41
  reviewed WebP renditions and native full-image links. Preserve the separate ten-photo Morton
  2026 gallery and publish the reviewed full-frame Morton February 2024 overview.
- Add nine source-matched Kevin video players and update ten existing player credits across
  nineteen pages. Preserve linked Kevin K. (@ErasureMode) credits and native YouTube fallbacks.
- Refresh current gap documents and the complete 179-route AFTER inventory for all follow-ons:
  31 diagrams, 20 exhibit-photo leads, 22 video leads, 52 venue-photo leads, and 60 no-image leads.
- Add dated, already-published archive photographs to FAQ, Glossary, Press & coverage, and
  Past shows, preserving their existing credits and native full-image links.
- Add the existing double-straight-track image to Display standards and a limited original
  tabletop cut-outline/support-centerline SVG to Tables. The latter is not a construction plan.
- Add the complete [page_visual_survey_after.md](active_plans/audits/page_visual_survey_after.md),
  preserving the frozen BEFORE audit: all 179 routes, 19 candidate dispositions, and two photo moves.
- Add six source-reviewed show diagrams: Brick Days in 2024, 2025, and 2026; St. Charles and
  Villa Park in 2025; and Schaumburg in 2026. This earlier checkpoint grew from 23 to 29;
  the later Morton/Ela follow-on brings the current inventory to 31.
- Recover Brick Days Omaha on April 25-26, 2026, at the Mid-America Center, with a catalog record,
  individual show page, exact-date calendar, and exhibit-footprint diagram.
- Add [SHOW_LAYOUT_GAPS.md](SHOW_LAYOUT_GAPS.md) for supported diagrams and specific exclusions.
  The earlier [VENUE_PHOTO_GAPS.md](VENUE_PHOTO_GAPS.md) checkpoint enumerated 67 pages without
  a lead image; the final combined inventory above supersedes that historical count.
- Add January 2026 Morton and September 2026 Ela exhibit-envelope schematics through the existing
  layout pipeline, plus ten Morton show photos with uploader-only credits and native full-image links.

### Behavior or Interface Changes

- Rotate complete subordinate photo-gallery figures once per page load. Keep each reviewed lead,
  caption, credit, full-image link, sizing, and loading priority unchanged; retain canonical order
  without JavaScript. No timers, extra controls, persisted choices, or random lead promotion.
- Give the admitted exhibit photographs the intro lead slot, retaining four displaced calendars
  intact farther down their pages. Move Holiday Joy's exact existing video figure under Show video
  and retain its direct Watch on YouTube link; remove only replaced venue-photo/credit regions.
- Move the existing About group photo and booking-page harbor photo near their opening text.
  Promote existing reminders into seven topic-specific Matchstick notes without changing shared CSS.
- Move the unchanged primary booking link immediately after the opening paragraph, before the
  harbor photo. Verify first-viewport visibility and keyboard focus at desktop and phone widths.
- Render explicit `routes: []` through the existing layout pipeline for exhibit-only drawings.
  Preserve table/display surfaces and credits; omit the Main track legend when no routes exist.
- Remove unconditional final-drawing wording from generated layout source credits while preserving
  Roger Snow's drawing credit and revision. A selected drawing does not certify an installed layout.
- Darken the half-pixel baseplate grid so individual plates are visible on white displays.
- Link the Castle Collab page to its show layouts at Morton Arboretum and Brickworld Holiday Joy.
- Show the YouTube and Flickr logos on their club links in the site footer.
- Use Rebrickable's Green (`#237841`) and White (`#FFFFFF`) for member baseplates on the public
  show diagrams.
- Credit Kevin K. on the 2024 and 2025 Brickworld Chicago diagrams and member lists where the
  final drawings say "Kevin 2.0." File those assignments under Kevin Koehler in the private tally.
- Credit Scott H. and Scott R. separately on show pages and diagrams where Roger's final
  drawing identifies them. Keep the unqualified Scott credit at Holiday Joy.
- Place builders' names on their display areas or in a nearby aisle. The maps crop to the
  tables and bridges. Map the detached Castle Collab island at Holiday Joy and credit the five
  full-depth member sections on Morton's January 2025 castle island.
- Rebuild Scott's Aurora turnaround with the R120 corner return from Brick Track Planner.
  Connect its two lanes to the long display and include only the track symbols each show uses.
- Credit builders under "Members with a display" on show pages. Describe the tracks, bridges,
  and exhibits in visitor language and distinguish main-track estimates from whole-show lengths.
- Color member display areas on all show diagrams. The public LEGO scheme separates
  neighboring builds by blue, green, or neutral family. The generator also supports the
  site rainbow and Roger's CAD colors.
- Correct the boundaries between Roger and Mark at Barrington and Steve and Kerry at
  Northbrook. Color the named detached displays from the final plans.
- Restore the full tabletop footprint of Scott's June 2025 Brickworld module. Document how
  to include member-supplied tables when transcribing Roger's drawings.

### Fixes and Maintenance

- Reconcile the legacy-media plan and private ledger to the verified current checkpoint, not
  final acceptance. Separate completed acquisition, Geneva implementation, Facebook context joins,
  and pending admissions/reviews. Extend [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md)'s existing video
  instruction to exclude private archival/verification, audio, and stream downloads too.
- Refresh the 179-route AFTER inventory against the final combined isolated build, including the
  conditional photo script. All article content, 31 diagrams, 154 venue cards, and 19 upcoming
  addresses/date fields retain the accepted composition. The protected publication output is unchanged.
- Preserve the user's event-prose, YouTube-only video, and once-on-load photo-variety preferences
  in [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md). This merge adds no event recap, awards narrative,
  source material beyond the accepted inputs, or hosted MP4/MOV.
- Remove the misleading Photos by prefix from generated collection/uploader credits without
  changing their metadata or source links, protected by one inline role regression. Preserve
  per-figure credits for mixed-uploader galleries.
- Repair Tables' fraction-bearing linked-image Markdown with one native image anchor, retaining
  alt text, 960-by-860 dimensions, lazy loading, caption, and correct built-relative asset URLs.
- Update the existing Tinley Park browser assertion for its confirmed full address and precise
  venue pin while retaining November-only timing, no date highlights, and native directions.
- Rebuild January 2024 Nicholas Conservatory from the selected version-A drawing: separate the
  conference-room and lobby loops, restore all 13 builders and Neil's three labeled areas, and
  preserve Roger's full irregular allocation, both bridge openings, and Joel's sole mainline offset.
  Correct the schematic main-track estimate to about 250 feet and add a visible full-size-plan link.
- Assign April 2028 Aurora to Santori and November 2028 Tinley Park to their returning libraries.
  Complete the May 2027 Brick Days address; verify full addresses and native directions on all 19
  upcoming pages in an isolated strict build, with 168 focused tests and desktop/phone checks.
  Preserve all dates, including Tinley Park's unconfirmed November days.
- Correct the February 2018 choral fundraiser to Grace Lutheran School gymnasium, 7300 Division
  Street, River Forest, IL 60305, retaining its unique venue key and fundraiser identity.
- Identify Warrenville's December 2017 venue as the Park District Recreation Center, 3S260 Warren
  Avenue, IL 60555, not Cantigny or the neighboring Community Building. Preserve video and credits.
- Complete Southland's catalog fields for Richards High School, 10601 S Central Avenue, Oak Lawn,
  IL 60453; retain its existing map point. Add supported Grace/Warrenville points and repair only
  Mid-America Center's dead map-source URL, preserving that venue's address, point, and assignments.
- Separate Geneva's five pre-2020 James Street shows from its two Seventh Street shows. Restore
  historic Helen Plum's Maple Street address without guessing a ZIP; retain five building-era
  inference qualifications. Add S to the shared Oak Lawn address without moving its point or
  resolving the 2012 booking alias. Repair four supported library location-source links.
- Keep Joliet's May 2025 show at the Ottawa Street Branch, 150 N. Ottawa St., and assign
  September 2027 to the Black Road Branch, 3395 Black Road. Add separate verified map points
  and directions for the two branches.
- Assign January 2028 in Schaumburg to the Central Library, 130 S. Roselle Road, without
  renaming earlier Schaumburg shows or changing any show dates or display plans.
- Replace the Holiday Joy 2024 and Joliet 2025 diagrams with the latest locally established
  sources. Preserve source-backed support, bridge openings, and exhibits; keep dense yard and
  turnout details schematic or omitted. Correct Joliet's approximate planned-main-track estimate
  from 150 to 240 feet, separately from installed track statistics.
- Correct display boundaries at Oswego, Algonquin, Mount Prospect 2026, and Downers Grove without
  changing their physical tables, routes, or bridge decks. Preserve the selected-source caveats.
- Apply the March 2024 Mount Prospect yard-credit correction to Roger and leave the unsupported
  return attribution neutral, retaining its full physical footprint, tracks, and deck.
- Apply the confirmed 40-by-40-inch substitution to Neil's smaller Brickworld 2024 table and
  display boundary without changing the running tracks.
- Clarify [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md): PDF or image sources, necessary complementary
  views or a complete dimensioned footprint, requests as secondary evidence, and support envelopes
  that do not invent table seams or imply a manufactured-table inventory.

- Label Adam once on the June 2025 Brickworld map and give both his areas the same color.
  Move his five-inch strip to the end of the island beyond Lisa and Michael.
- Count separate public credits when members share a first name in the private footage report.
  Remove an unused SVG symbol lookup and correct the installed Pages workflow's header comment.

### Decisions and Failures

- Correct the legacy audit's link-only interpretation: an existing watch link does not satisfy
  requested embedding. Preserve the conflicted `m4gw5hsrzes` player unchanged; independently use
  the original dated club section for `YV_KSkDLD9w`, whose metadata supplies no contradictory date.
- Record manager decisions for private-original retention, capped full-frame WebP display
  renditions, curated distinct-scene galleries, bounded Cantigny date investigation, and the
  dedicated read-only Facebook snapshot exception. Other owners retain the Facebook exclusion;
  human-reported progress is not a verified source count. The user's no-video-download constraint
  also excludes private video/audio/stream downloads or playback probes; metadata and image
  posters suffice. Photo integration remains separate.
- The prior/gallery checkpoint below predates photo-variety acceptance. The combined local
  composition is now verified; the requested November 2026 Downers Grove live-source pull remains
  unpassed because authorized current history is unavailable. Bounded local sources supplied no
  supported photographs of that occurrence. A referenced older-occurrence image and a pre-show
  drawing are not substitutes; no new photo, event prose, or hosted video was added.
- An earlier current-build compact-search run failed after keyboard typing: the search toggle closes
  and results remain hidden. The same test fails on the unchanged prior build and in three focused
  current-build repeats. The final full run passes all 17 contracts without code changes; it does
  not resolve that observed search issue. Preserve the failures, not a claim of a repaired search.
  Runtime and maintained tests remain unchanged by this closeout.
- External Git progress supersedes the original HEAD/index boundary during verification; the
  actor is unverified. Preserve the explicitly coordinated descendant without staging or restoring
  old bytes. The original nineteen image blobs remain identical in HEAD and the working tree.
- Record the historical first-pass Morton/Ela schematic exclusions for uncertain support/context.
  The supported envelope schematics added later supersede them; the 2017 Tables drawing still
  supplies no 2026 Ela geometry.
- Supersede the historical St. Charles, Morton, and Schaumburg blanket photo-rights/photographer
  holds with the established website-reuse grant and neutral uploader attribution. The assessed
  Villa Park image remains excluded because it depicts a prior occurrence, not April 2025.
- Close two bounded gallery exclusions without clearing existing media: eleven unsupported-club
  exhibit views and one posed portrait at Brick Days 2024; two unsupported convention exhibits and
  five nonexhibit images at Brickworld 2024. The grant is not a new CC license or photographer claim.
- Keep unresolved source choices and unmapped field changes qualified. The combined local build
  and browser checks below now verify integration, not complete booking/source coverage.
  Selected-source cleanup remains outside this follow-on; nothing is deployed.
- Retain six short Brick Days calendar records without filler photographs/notes or false local maps.
  The earlier visual-only checkpoint imported no photos and preserved its media catalogs; the
  later admitted galleries are separate changes. The limited tabletop figure leaves unsupported
  construction details open.
- Preserve qualified historical-building inferences and unresolved historic bookings. The earlier
  address audit counted 32 library and 13 nonlibrary unresolved occurrences; that is historical,
  not the final upcoming-address result. All 19 upcoming pages now have full addresses, with
  Aurora, Schaumburg, and Tinley Park assigned to their accepted libraries and all dates preserved.
- Supersede only the Morton/Ela schematic exclusions with supported exhibit envelopes, not physical
  table inventories or as-built plans. Each plan estimates about 170 feet of main track; neither is
  installed footage. The selected Morton club photos have reuse permission, without inferred photographers.

### Developer Tests and Notes

- Geneva checkpoint: strict isolated build has 561 files; four desktop/phone JS/no-JS cases prove
  96 image decodes and 96 native click/response-byte/Back journeys. Two gallery cases and 112
  new-video fixture cases pass; 169 focused tests, generator currentness, local code checks, and
  the unchanged checkout budget pass. Provider fixtures do not prove playback. The maintained
  browser gate remains 15 passed / 2 failed: SPEC-001's video selector and existing search
  intermittency both reproduce pre-Geneva. A later sequential search pass is not a fix or waiver.
  The separately owned selector correction/re-review, photo specification/quality review, final
  full pytest, combined browser/build checks, and integration review remain pending; nothing is deployed.
- Correct the stale private YAML line-budget advisory using the actual gate: `.yml`/`.yaml` are
  outside `SOURCE_EXTENSIONS`; Geneva/gallery Markdown have 116/201 lines. Readable media YAML
  needs no compression, split, schema change, or photo-count reduction. This is not a policy waiver.
- Legacy video integration: 168 focused show-page/hook tests, the existing player browser test,
  and 112 controlled current-source cases at 360/1440 pixels pass. Check no-JS fallbacks, mouse,
  Enter/Space activation, decoded local posters, zero pre-click provider iframes, one correct
  privacy-enhanced iframe after activation, accessible title/focus, and no overflow or errors.
  Generator `--check` reports current; the unchanged checkout disk-budget test passes. All 424
  protected root-build files remain unchanged. A later external commit advanced HEAD/index and
  included the 38 owned paths; its actor is unverified and the original unchanged-Git boundary is
  not passed. This writer performed no Git writes or restoration. Controlled provider responses
  do not prove live playback; no global build, deployment, or photo integration is claimed.
- The earlier combined-site verification bullets below predate this legacy video/Geneva checkpoint;
  they do not pass its still-open combined tests, browser, build, or review gates.
- Final combined verification: generator `--check`, planner asset `--check`, strict isolated build
  (486 files), `npm run check`, and all 2,856 pytest checks pass after temporary-proof cleanup,
  including the mandatory checkout disk budget. The final maintained Playwright run passes all 17
  contracts in 10.3 seconds. Retain the preceding 16-pass/one-search-failure run and focused failures
  as separate evidence; no retry option, test waiver, or source correction was applied.
- Compare all 179 built page DOMs with the accepted prior build: only the conditional deferred
  gallery-script include differs. Recheck all 20 photo pages, 94 photo identities/full targets,
  and 14 script-bearing galleries; six single-photo pages retain no script. Reuse unchanged
  full-gallery browser evidence explicitly, including its separate no-JavaScript checks.
- New combined desktop/phone probes pass eight route/viewport cases, 12 native image activations
  with exact bytes and Back, and Tab-order walks over all 24 rendered gallery anchors. Inspect six
  quality-90 WebPs. The video poster is an explicitly labeled local fixture, not live playback.
- Prior/gallery checkpoint verification: global generation writes exactly eighteen inspected outputs
  and then passes `--check`; planner artwork check, member CSV regeneration, strict isolated build
  (485 files), `npm run check`, all 2,850 pytest checks, and all sixteen maintained Playwright
  contracts pass. The mandatory checkout disk-budget test passes; no gate is skipped or waived.
- Re-read the complete current 179-route inventory and all 154 built venue cards; preserve all
  nineteen frozen upcoming full addresses/date fields. Fresh desktop/phone verification covers
  60 distinct routes, 120 unique cases, 244 decoded image instances, 180 native image/diagram
  activations with exact bytes and Back, and 24 correct gallery-to-show clicks, without overflow,
  clipping, page exceptions, or resource errors. Holiday Joy's two iframe cases are controlled
  fixtures, not actual live playback. External maps, email, and geolocation activation remain unrun.
- Preserve the coordinated descendant index, all nineteen original image blobs, accepted layout YAML/SVGs,
  protected root output, frozen BEFORE/baseline, and historical source/proof records. Final evidence
  remains private. This writer ran no staging, commit, push, deployment, service operation, or
  source-archive write. Archive and remove all nine original one-time verification helpers, then
  rerun the full suite; temporary Playwright imports outside the browser tier caused the first
  post-commit rerun to fail, and cleanup resolves it without a policy change or waiver.
- The following address/visual-only and source-specific test bullets are historical checkpoints,
  superseded for combined currentness by the final verification above.
- Nicholas-only verification passes 201 existing focused tests and 17 temporary source-registered
  checks, event-scoped generation/currentness, and an isolated strict MkDocs build with stable input
  hashes. Desktop and phone checks prove both plan links by pointer and keyboard, exact SVG-byte
  readback, and Back navigation. Preserve private source/proof records; no permanent tests or deployment.
- Close the address/visual and Booking work as a verified local checkpoint. Separate later
  Nicholas Conservatory, Morton, and possible Ela diagram/photo follow-ons are not included in
  this checkpoint's hashes or test claims; their source owners retain the incoming changes.
- Inspect all nine proposed generated-region refreshes before writing; `--check` then passes.
  Strict MkDocs build passes with identical start/end input hashes and 424 built files.
- Verify all 154 built venue cards against their source address/directions/pin projection and
  re-read all 179 AFTER inventory rows. Inspect 47 routes at desktop and phone widths: 94 cases,
  84 decoded article-image instances, no page exceptions or page-level horizontal overflow.
  Exercise 24 new native full-image/diagram activations and branch-specific keyboard journeys.
- At the earlier address/visual checkpoint, `npm run check` and sixteen Playwright contracts passed;
  pytest reported 2,778 passed and one Tables linked-image parser failure. The later native-anchor
  repair fixes that failure without a waiver. The final full-suite result is recorded above.
- Retain existing warnings: five `html_to_pdf` console warnings, one Playwright sort-comparator
  warning, missing package-lock, and the Material MkDocs 2 advisory; no Node unit-test files match.
  Two isolated-preview favicon 404s after direct-image navigation do not affect content assets.
- Preserve all 29 layout YAML/SVG pairs, canonical assets, generator/hooks/tests/configuration,
  and frozen BEFORE audit. An externally observed commit changed HEAD, the index, and staged state
  during final readback; the original captures remain available and no reset was attempted.
  No permanent test or dependency is added. Browser evidence is local quality-90 WebP;
  deployment and external navigation are unrun.
- Add one stable table-only load/render regression while retaining required routes-list, nonempty
  table, privacy, railway-support, and bridge validation. Add no permanent per-event inventory tests.
- Remove tests that repeated current catalog contents or duplicated visitor journeys. Keep
  checks for photo attribution, archive dates, desktop and phone navigation, and the original
  photo links. Check R104 circle footage at report precision and builder labels against rails,
  bridge decks, and the map frame.
- Morton/Ela source integration passed 210 focused existing tests, event-scoped layout currentness,
  exact renderer/helper readback, and nineteen Morton WebP decodes. The separate final combined
  generation, suites, strict build, and desktop/phone acceptance are now complete above.

## 2026-11-28

### Additions and New Features

- Add private, per-show mainline footage records derived from Roger Snow's final module assignments.
  Restore first names omitted from the public plans, credit exhibits such as Castle Collab,
  and record shared bridge spans separately from member footage.
- Add venue boxes to show pages with a compact Chicagoland map and Google Maps directions
  where the show location is known.
- Add [SCREENSHOTS.md](SCREENSHOTS.md) with desktop and phone views of the club website.
  Refresh the README preview and document how to recapture the collection.
- Migrate the public WordPress content, display standards, club downloads, and archive
  references to the MkDocs site. Link club pages and files to their local replacements.
- Document LLM-supervised interpretation and independent visual review of Roger's PDFs.
  The Brick Track Planner-backed generator renders the reviewed YAML into public show diagrams.
- Add the club's show rules sign to the visitor guide alongside the written rules.
- Add 23 SVG display plans to their show pages using Roger Snow's final drawing revisions.
- Add reusable, credited venue exterior photos for matching future and sparse show pages. Crop
  lead photos to a shared 16:10 frame with a link to the uncropped photo.
- Expand venue photo coverage with openly licensed exteriors. Add venue photos to matching
  pages that have display plans and need a lead photo.
- Build the Version E club site with NILBC branding, a next-show calendar, a unified show archive
  and individual show pages, news, member builds, and a host inquiry page.
- Add the confirmed 2027 Brickworld Chicago weekend and the 2027&ndash;2028 planned shows, with
  individual pages and month-only dates where needed.
- Organize public images by brand, club, and show. Add support for public SVG diagrams from
  verified final show drawings.
- Add public Member resources and a media contact, document audience routes, and link to the
  correct show examples for hosts.
- Recover 15 early show records dating to the club's public debut in 2002. Add the
  library-confirmed Bensenville show and verify venue information for the winter schedule.
- Add [RELATED_PROJECTS.md](RELATED_PROJECTS.md) with nearby LEGO user groups, specialty shops,
  and attractions in Chicagoland, southeastern Wisconsin, and northwest Indiana.
- Generate a public AFOL glossary from `data/glossary.yml`, with examples from building and
  exhibiting. Link it from Builds and the show visitor guide.
- Expand the Bricks & Minifigs listing to include Algonquin and other verified regional stores.
- Map Chicagoland communities that hosted library shows and link to the show history by town.
- Let visitors filter upcoming shows to 10 miles from a U.S. ZIP code in their browser.
- Add compact on-page speech bubble notes from Matchstick to the visitor guide, Builds, and Join.
- Archive 12 Builder of the Month interviews with dated summaries, original posts, and
  134 original photo links.

### Behavior or Interface Changes

- Remove optional member curves from the display plans and show both tracks at Wheaton's compact
  return. Update Wheaton's planned track estimate to 190 feet. Double the size of the linked SVG
  while preserving the show-page preview dimensions.
- Draw the 32-stud baseplate edges with a translucent light gray hairline.
- Turn portrait display plans clockwise for landscape viewing. Crop each SVG around the layout,
  upright builder names, and legend.
- List members named on each display plan alphabetically, once per first name. Keep the drawing
  revision and original area list in a page comment and the drawing credit in SVG metadata.
- Put credited build photos first on Builder profiles and keep the original posts and photo links.
- Replace the fixed homepage photo with a weekly spotlight from the public show archive.
- Include the Morton Arboretum in ZIP search and show membership requirements in nearby results.
- Add previous and next links to show pages in chronological order across the full catalog.
- Archive the 2017 brick-built road-power guide and clarify that the club now runs
  battery-powered trains and has retired its 9-volt track.
- List ZIP search matches below the form, nearest first, with show links, dates, towns,
  and estimated distances.
- Simplify public show editing: catalog inclusion approves publication, month-only dates use
  `month`, and the schedule uses one month-grouped chronology with exact-date calendars and
  members-only badges. Refresh the photo, calendar, and attribution guidance for show pages.
- Use compact 16:10 lead media or an exact-date calendar after the show heading; put external links
  and photo credits at the bottom, keep drawing provenance in Markdown comments, and use a
  full-width layout without a right-side table of contents or oversized media.
- Keep the visitor guide on Visit and remove its repeated link from individual show pages. State
  that visitors do not touch models or trains, keep clear of the display barrier, and may take
  photos.
- Use venue names as show-page link text and add compact date calendars to sparse exact-date
  show pages.
- Simplify display plans to the table footprints and main track.
- Register the Modules and Tables views for each show plan and verify track support and bridge
  placement against the drawings before publishing.
- Use a small, track-focused vocabulary for layout styles, led by `Double-track rectangular loop`.
- Add rounded main-track estimates from final Roger Snow drawings, including bridge track once,
  while retaining reported installed totals as the archive's preferred figure.
- Correct the March 2024 Mount Prospect dates and add documented venues and layout styles to
  the past-show archive, including styles from the final display plans.
- Use shorter month-based IDs for show pages and photos, and list both 2003 Day Out with
  Thomas weekends under one show with its exact public dates.
- Use one verified location catalog for library pins and ZIP search, and take library towns
  from the show catalog. Require each show to declare its status.
- Remove unreferenced images, unused photo descriptions, and unused JavaScript build dependencies.
  Load archive sorting, ZIP search, and video controls on the pages that use them.
- Show Illinois library service areas on the static map and link verified library buildings
  to their show history and directions. Keep the A-Z directory and approximate town markers.
- Give prospective hosts a booking checklist for usable room dimensions, truck access,
  setup and public hours, expected attendance, and budget.
- Replace the tall page-navigation footer with a compact row for the club, email, and social links.
- Put the Matchstick Home link and menu before the club name, emphasize NILBC, and place the
  light/dark switch beside Search. Follow the device's theme by default.
- Give the public README an evergreen opening, a working route to Past shows, and an updated
  homepage screenshot.
- Label members-only events "Member-only Shows" and use "show" for events throughout the site.
- Add credited photo previews, playable show footage, and sourced exhibit details to older
  show pages.
- Rename the former monthly spotlight collection to Builder profiles and retain the 12
  original profiles and source links.
- Use a transparent head crop from the brick-built Matchstick image for the browser tab and
  the Home button.
- Add lead photos and credited galleries to individual past-show pages, using the club's
  date-matched D-beta photo archive. Generate only the photo regions in local Markdown.
- Validate photo paths and dimensions in the local content generator. The Pages build uses
  the checked-in photo regions. Use `/shows/past-shows/` as the sole archive route.
- Give Past shows its own URL and a full-width table in IBM Plex Sans Condensed. Sort by village,
  read dates year first, and see each show's documented display statistics alongside its title and
  location.
- Bring breadcrumbs, page titles, and opening content closer to the header on desktop and phone.
- Align the menu title and close button at the top of the drawer and give navigation rows
  consistent spacing and click targets.
- Build the In the news directory from `data/news.yml` and group articles, television segments,
  and local guides with the newest coverage first. Load links to club updates from `data/social.yml`
  and refresh the local preview when files in `data/` change.
- Report duplicate press or social YAML fields with the file and line so they can be corrected.
- Build a static Material for MkDocs site for GitHub Pages and refresh the schedule using
  Chicago calendar dates after manual activation of the root workflow template.
- Document manual Pages setup and keep release verification local.
- Use the full town names Mount Prospect and Elk Grove Village in the show catalog.
- Test the ZIP finder with the same JavaScript asset served by the site.
- Remove the legacy guitar-display photo from the Join page and public assets.
- Improve keyboard access, link cues, and contrast across the public pages. Clarify ZIP entry,
  enlarge archive sort buttons, and mark calendar show days by shape as well as color.
- Reserve space for show photos in Builds, Book Us, and the gallery, and defer offscreen photos.
- Prioritize the measured desktop homepage image and make the narrow-screen search trigger
  operable by keyboard.
- Invite potential members to ask about quarterly meetings in the Schaumburg area or meet the
  club at a public show.
- Redraw Matchstick's favicon with a bolder face and outline for small light and dark browser tabs.
- Make the compact navigation and its sections operable by keyboard. Keep focus out of the closed
  navigation and search panels and return it to the menu button when the drawer closes.
- Serve a smaller homepage train photo when it fits the card and defer the hidden mascot image on
  phones.
- Link from the Builds page to membership information.
- Give Matchstick a round red head and a transparent background in the browser tab icon.
- Put the five audience routes and a compact next-show summary on Home. Move the full calendar
  to Visit and feature one wide show photo on Home.
- Restore the 18-and-older membership requirement, inquiry steps, dues, and Board approval details.
  Link to the Board's original downloadable bylaws DOCX.
- Confirm the March 2027 Morton Arboretum show with advance timed tickets for Arboretum members.
  List it separately from upcoming public shows.
- Adopt the Biology Problems website's Material navigation style. Add breadcrumbs, collapsible
  Visit and Builds menus, and a club footer with page navigation and social links. Make the
  Matchstick icon a Home link in the upper-left header.
- Edit public copy for clearer visitor directions, membership steps, and show descriptions.
- Put the club's main routes in one desktop header. Link Visit to the schedule, archive, map,
  gallery, and visitor guide.
- Link Glenside's daily event pages, add the Nicholas Conservatory show hours, and send Brickworld
  visitors to the public schedule.
- Recover 17 unavailable Pirzyk photo albums through date-matched Wayback snapshots and identify
  them clearly as archived albums on their historical show pages.
- Label the June 2002 Train Collectors Association album consistently with the other historical
  show pages.
- Add sourced show statistics and venue classifications. Merge duplicate Cary and Schaumburg
  library records while preserving event links.
- Add advertised track lengths from the Palatine, Poplar Creek, Algonquin, and Schaumburg
  libraries. Record the number of Gail Borden builders and the 2018 and 2019 Cantigny layouts
  described in Brick Model Railroader's onsite reports.
- Generate the gallery from `data/show_media.yml` and show album records. Link featured photos
  to their show pages and publish credited public album links.
- Generate static collection regions locally into tracked Markdown, including the gallery,
  press coverage, social links, glossary, and builder profiles. Keep individual show pages
  independently editable and calculate date-sensitive listings during the site build.
- Use one compact header with a hamburger menu at desktop and phone widths. Place breadcrumbs
  above page headings, keep audience links on Home, and add useful show links within Visit.
- Label the venue route For libraries & venues in the menu. Explain the offer on Home and the
  booking page with Bring a LEGO exhibit to your library or event and a booking inquiry button.
- Align the 2027 club name change and the Past shows and Show gallery labels across public
  pages. Remove repeated venue names on show pages, distinguish album links by source, and put
  Morton's location before its admission details. Refresh the README homepage screenshot.
- Draw the towns that have hosted library shows as colored municipal shapes. Add the Lake
  Michigan shoreline, Chicago, interstate routes, and a direct link to the town directory.
- Keep the compact menu reachable by keyboard with JavaScript disabled. Show recorded archive
  statistics in an optional section above the past-show table.
- Add Nicholas Conservatory and Brickworld ticket details, the Algonquin animal display on
  Builds, and the 2012 Cantigny builder interview. Identify documented venues and regions in
  the archive and the working cog railway at the June 2002 St. Charles show.

### Developer Tests and Notes

- Record venue press kits and official exterior photo leads in
  [VENUE_PHOTO_GAPS.md](VENUE_PHOTO_GAPS.md).
- Point delivery and maintenance documentation at the installed Pages workflow.
- Record the remaining photo and archive facts, the source material to look for, and the
  checks agents can run independently to finish each recovered show.
- Define the five release audience paths and the desktop and phone review standard for Version E.
- Make the README a public guide to the live club site, add a live homepage screenshot, and
  document how to update the site's content.
- Check each individual show's Markdown against the catalog with local pytest. Document the
  visitor facts that belong on every show page and the details editors can add for each event.
