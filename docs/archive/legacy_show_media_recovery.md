# Plan: Recover legacy show media

## Goal and evidence

Recover supported exhibit photographs and YouTube footage into their exact existing show pages.
The authorized local implementation is complete, including the native read-only Discord
entrypoint, real installed-launcher proof and accepted [H1-H4](#required-hermes-implementation).
Status: `complete_for_authorized_local_scope`. This is the same completed implementation plan,
archived after focused documentation checks; parent alone records Native/task transitions.
That workflow authority is not another implementation, human-approval or restart gate.
The saved November 29, 2026 captures (November 30 UTC) reconcile 99 active Past shows hrefs,
including 38 event-media links for 33 occurrences, and 62 Pictures and Videos hrefs plus 16 YouTube
embeds. Together: 162 full-source hrefs, 161 active hrefs, one commented href, 97 unique active
HTTP href targets, and 136 first-level HTTP destinations including embeds and decoded targets.
All 136 have saved dispositions from 173 attempts; none is missing. Repeated links, navigation,
literal IDs, redirects, and failures remain distinct. This completes M1 for those dated captures,
not current live access or complete descendant/original availability.[1][2]

## Design philosophy

**Keep it simple (KISS):** use the existing media catalog, generator, native image anchors, and
click-to-load player. Keep unsupported sources as explicit exclusions, not invented associations
or human-approval dependencies.

## Scope and contracts

- Complete the private source ledger before importing each bounded batch. Treat archived snapshots
  as dated evidence, never as proof of current live-host coverage.
- Recover linked NILTC exhibit photographs under the user's source-reuse authorization. Preserve
  collection/uploader credits and original source links; invent neither photographers nor licenses.
- Save reviewed originals privately and publish WebP renditions in each catalog event's `photos/`
  folder under [PHOTO_IMAGE_POLICY.md](../PHOTO_IMAGE_POLICY.md): one ordinary canonical WebP,
  maximum longest edge 1600, no upscale, quality 90/method 6. Inline and native image targets use
  that same file, with accurate dimensions, alt text, captions and supported source credits.
- Preserve reviewed leads, existing event prose, no-JavaScript behavior, and once-per-load
  subordinate-gallery rotation. A new photograph is not permission to rewrite a reviewed lead.
- Preserve every existing video player and native link; add supported exact-event YouTube players
  for link-only clips as well as newly admitted IDs. Link presence alone does not satisfy embedding.
  Retain independent native fallbacks. Download no video, audio, or stream media, even privately
  for verification; process metadata and image posters only. Keep all hosted video out of the site.
- Exclude the active human Facebook download directory from enumeration, reads, hashing,
  processing, writes, and downloads. The unchanged mandatory checkout-budget test's metadata-only
  `du` remains permitted for all owners. D5's completed fixed-list reader lease has ended;
  owners use completed metadata only. Access failures do not prove deletion.
- Reuse the completed all-3468 Facebook private analysis and Downers archive closeout below.
  This plan's documentation lane receives no new original-reader lease or publication admission.

## Non-goals

This implementation makes supported product-media changes through separately assigned writers.
It includes no staging, commits, deployment, service operations, credential extraction, social-platform
mutations, or edits to external archives or protected root `dist`. It adds no ingestion framework,
schema, player redesign, or AI-authored event narrative. Prior Discord audits remain separately
attributed inputs, not checked legacy-page links. Collectors remain private-only. The parent has
accepted the integrated local implementation and independent integration review. H1-H4 use existing
managed secret bootstrap without exposing secrets; the documentation lane uses completed receipts
and bounded read-only hashes, not production imports, CLI/live reads or credential access.
Resident gateway deployment/restart, bot changes, a new guild/history
sweep and public source admission are outside this completion. Source unknowns are final supported
dispositions, not promises to invent URLs. Parent retains overall-plan/native-task closure.

## File scope and interfaces

| File or directory | Intended change | Canonical source |
| --- | --- | --- |
| [show_media.yml](../../data/show_media.yml) | Add only admitted photo records | Reviewed source ledger and actual saved WebP dimensions |
| `site_src/assets/images/shows/<event-id>/photos/` | Local WebP renditions | Privately retained, source-matched originals |
| `site_src/shows/<event-id>/index.md` | Photo markers and supported native YouTube figures | Existing catalog occurrence and reviewed source evidence |
| [CHANGELOG.md](../CHANGELOG.md) | Record parent-accepted local implementation and qualified checks | Parent-verified changes and completed source receipts |
| This plan and private `legacy_media_recovery/ledger.json` | Completed local state and H1-H4 outcomes | Completed receipts and accepted R1/R2 decisions |
| Separately assigned Hermes source/test/CLI paths | H1-H2 source propagation and native reader | Parent-routed Hermes writer; no edits by this documentation owner |

Use [SITE_MAINTENANCE.md](../SITE_MAINTENANCE.md) and
[HUMAN_GUIDANCE.md](../HUMAN_GUIDANCE.md). No `docs/ASSETS.md` exists. When actual exhibit photos
replace Geneva 2011's venue exterior, remove both its venue-photo and venue-photo-credit markers.

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Complete source inventory | Reconcile all live href occurrences and unique destinations; preserve source, index, tracked-file, and protected root-build evidence | Verified preflight and source-specific worklists |
| 2 | Admit bounded media batches | Separate owners collect original photos or audit YouTube metadata; resolve source conflicts with bounded evidence or exclude them | Exact event associations and per-item admission/exclusion records |
| 3 | Integrate admitted media | Separate writers use the existing catalog, generator, image anchors, and native players | Working local content without changing reviewed prose or unrelated media |
| 4 | Verify independent reviews | Fresh specification review, different quality review, then fresh integration review; run currentness, applicable tests, unchanged disk budget, strict isolated build, desktop/phone and no-JS checks | Evidence-backed acceptance without touching protected root `dist` |
| 5 | Finish the native reader | Implement H1-H2, accept source SPEC and different QUALITY, execute H3 through the installed normal launcher, then integrate actual results under H4 | Working read-only CLI and truthful current-plan closure without resident gateway changes |

### Current required completion

November 30, 2026: `required_completion_05` in the live private ledger is authoritative for current
status. It supersedes checkpoint_02, cutoff_03 and accepted_local_checkpoint_04 **only as current
projections**. Their counts, failed executions, ended leases and sealed artifacts remain history.
The same implementation plan is complete for authorized local scope, including H1-H4; it is not
converted to a report or replaced by an optional future plan. Archive location is
`docs/archive/legacy_show_media_recovery.md` under [REPO_STYLE.md](../REPO_STYLE.md#active-plans-folder-organization).
The authorized filesystem rename preserves the Git index: no staging, commit or `git mv` is run.
Private receipt locations in this section are relative to `LOCAL_ONLY/show_content_recovery/`.
The decisive native/live/review/wiki/limit receipts are copied with exact source/hash mapping to
`required_completion_final_20261130_01/`; they do not depend solely on prunable scratch paths.

- [x] **Website accepted locally:** 304 ordinary canonical WebP photos across 27 events; maximum
  longest edge 1600, no upscale, quality 90/method 6, same inline/native file and no paired
  `full_path`. There are 328 show images: 304 photos plus 24 single video posters.
- [x] **Video composition accepted:** 47 players = 37 preserved plus ten Beyond the Brick Chicago
  tours for 2013, 2014, 2017-2019 and 2022-2026. They sit after prior media immediately before
  External links. Keep 2023/2025 as Tour, not invented Complete Tour. Later video figures/captions,
  including activated players, cap at 23rem; first-intro geometry remains unchanged. Native
  fallbacks, existing prose, credits, no-JS behavior and once-per-load photo rotation survive.
- [x] **Required website reviews accepted:** `acceptance_spec_20261130_01/result.json` reports
  SPEC_PASS for both scopes; different `acceptance_quality_20261130_01/result.json` reports
  QUALITY_PASS; `acceptance_integration_20261130_01/result.json` reports ACCEPT, no product fixes.
  Reuse its actual 17 maintained browser passes and 56 scoped control cases (40 tour, 16 Cantigny;
  28 enhanced, 28 no-JS). These are controlled provider fixtures, not playback/availability proof.
- [x] **Cleanup and final website gates accepted:** `site_closeout_20261130_01/HANDOFF.md` and
  `final_verification_20261130_01/{HANDOFF.md,final.json}` record exact archived cleanup; all
  `tests/_temp` is absent. Final Python is 3025 actual/declared passed, zero failures/errors/skips;
  canonical npm and generator exit 0. Real complete-checkout `du` is 17887764 KiB, below unchanged
  20971520 KiB. This documentation task does not rerun those gates, build, browser or du.
  Preserve accepted guard/real-root diagnostic confinement, unchanged synthetic-root helpers,
  six lint warnings, missing-lockfile/normal Node-stage skip and prior Material advisory. Npm's
  two sends and 22 bypass probes were denied: zero executed network, not zero attempted network.
- [x] **Facebook private analysis complete:**
  `facebook_complete_show_matching_01/final_matching_01/{HANDOFF.md,final.json,seal.json}` records
  all 3468 ordered reviewed rows / 181 sheets. Final outcomes: 107 confirmed (95 direct scenes,
  12 announcement insets), three probable (one alias scene, two conference slides), 2751 reviewed
  unresolved, 215 promotion-only and 392 nonshow. All 52 event dispositions include all 37
  reference events. Unknowns are final evidence limits, not an unreviewed queue or human gate.
  Parent verified 57 payloads / 26901150 bytes; no public admission. D5 fixed2529 and older cohort
  totals remain distinct dated history, not the current denominator or new access authority.
- [x] **Downers private pull complete:** `downers_2026_closeout_01/{HANDOFF.md,final.json}` accepts
  the existing `LOCAL_ONLY/niltc_archive_shows/2026-11-14-downers-grove/` capture: 32 JPEGs /
  23612653 bytes, all decoded and visually reviewed. Actual show: November 14-15, 2026; four saved
  posts are from November 15, with uploader credit, not photographer/camera-time proof. Of 34
  candidate identities, 32 are retained and two excluded; absent excluded payloads were not
  reinspected. No redundant download, live sweep, public selection or promotion substitute is
  required. October's missing-photo snapshot and the local caller's denied GET remain history;
  that closeout performed zero target GETs. H3 separately proves the repaired native entrypoint.
- [x] **Bounded source dispositions retained:** M1 covers the saved 136 first-level destinations,
  not descendants/current live access. Pirzyk's 340 camera-original availabilities remain
  UNCHECKED because no camera-original URL was established. Cary self-hosting remains excluded;
  the optional embed was declined. Neither is an invented URL task or new approval gate.
- [x] **H1/H2 implemented and reviewed:** trusted frozen `policy.source` reaches the actual
  runner/session binding and source-sensitive schema/dispatch. Genuine `hermes discord read`
  reuses the existing nine-GET handler, configured allowlist and normal managed bootstrap,
  without LLM, gateway ensure or session creation. Native pre-import/update/dependency/wrapper
  recovery fails closed; ordinary recovery remains separate. Corrected 18-entry source map
  supersedes the old 17-entry map. Final source SPEC_PASS and different QUALITY_PASS are accepted.
  Retained seven-suite execution is 242 passed / zero failed / 11 skipped, plus 22 pinned checks
  OK. Nine mocked GET actions and 29 usage refusals (zero native lookup/HTTP for refusals), five
  owned-copy wrapper fault refusals (zero audited forbidden attempts) and the real policy/runner
  seam are distinct evidence; do not sum the overlapping older 210/131-pass packets.
- [x] **H3 actual installed read accepted:** parent ran the normal installed launcher on November
  30, 2026, 20:37:27.850641-20:37:28.885114 UTC: exit 0, reported elapsed 1.034 seconds. Exact
  authorized channel ID, expected name and known guild match the saved private metadata.
  Recorded stdout is 267 bytes, SHA-256
  `9a9e171a73f3cef11e23efec781bbe7f58244f67f4c044f3ffe02571b8214ac6`;
  35 stderr bytes were discarded/unattributed. Overall HTTP count was not instrumented.
  This is fresh authenticated channel metadata, not photos/messages, bot identity, a census,
  re-download, public admission or resident activation. Both repositories' HEAD/index, config
  metadata and packaged pointer were equal before/after; no service lifecycle change occurred.
- [x] **H4 composition and documentation complete locally:** fresh
  `required_completion_integration_20261130_01/` reports ACCEPT with no changes/blockers. The two
  existing wiki pages carry the native recipe and nine action/flag rows, with zero scoped
  findings and unchanged human Codex guide. The earlier 36 checker tests are reused, not rerun or
  a whole-wiki green claim. Final plan/ledger/changelog, archive/link checks, bounded preservation
  and durable receipt mapping are recorded in `required_completion_final_20261130_01/`.
  Source/product/private-analysis/wiki owners released; parent retains only its exact handoff
  verification and transition authority, not a new implementation milestone.

### Required Hermes implementation

**R1 - Real entrypoint, unchanged resident gateway.** Prior direct-dispatch evidence (131 focused
passes / six skips, 300 denials before any credential lookup/HTTP, nine mocked GETs) is accepted
only for that scope. Parent investigation `deleg_88c66f7e` found that
`gateway.run.GatewayRunner._set_session_env` omits frozen `policy.source`, while
`set_session_vars(source='')` masks inherited source; native local/empty calls reject. Bind trusted
launch provenance rather than spoofing a platform/source or relaxing admission. The installed
source-native CLI avoids restarting/replacing the resident packaged gateway, a distinct release.
Do not invoke ordinary chat: its gateway ensure can replace the current owner.

| Task | Owner and dependency | Real implementation and acceptance | Completed outcome |
| --- | --- | --- | --- |
| H1 | Completed Hermes writer; R1 | Frozen launch source bound at the actual runner/session boundary; real policy/admission -> runner -> schema/dispatch regressions cover CLI/oneshot versus GUI/unknown/native Discord without platform/source spoofing. | COMPLETE: source SPEC_PASS, different QUALITY_PASS and fresh integration ACCEPT; corrected source map and owner diff retained durably. |
| H2 | Completed Hermes writer; R1 and H1 | Genuine nine-GET native parser/entrypoint, existing handler/config/managed bootstrap; pre-import, update, dependency and wrapper faults refuse before repair. No LLM, session creation, gateway ensure or service lifecycle. | COMPLETE: 242/0/11 seven-suite result, 22 checks OK, nine mocked GETs/29 usage refusals and five wrapper fault refusals; source reviews accepted. R2 remains an explicit separate unpassed limit. |
| H3 | Parent executor; accepted H1/H2 reviews | Normal installed launcher `hermes discord read channel_info` with the already known literal authorized channel ID; exact ID/name/guild verified in private receipt. | COMPLETE: actual exit 0 at 20:37:27-28 UTC; sanitized tool envelope and projection copied durably, preserved state verified. No new media or resident activation. |
| H4 | Completed fresh integration reviewer and final documentation writer; H1-H3 | Composition, scope, owned-helper cleanup, unchanged resident, current plan/ledger/changelog, durable evidence and focused documentation checks. | COMPLETE_FOR_AUTHORIZED_LOCAL_SCOPE: integration ACCEPT without changes/blockers; completed documentation packet and same-plan archive. Parent alone performs Native/task transitions after exact readback. |

R1 is decided, applied and accepted. The source owner's interpretation, corrective application,
independent source reviews, parent's actual installed read and fresh integration close its
propagation for H1-H4. The private ledger names the exact receipts; historical `native_closed=false`
review snapshots stay immutable. The packaged resident remains separate and unchanged: no source
activation, restart/human-approval gate, bot change, public admission or extra review tier follows.
This documentation owner edits no external source repository or wiki.

**R2 - Broader closure fixture, not a native-reader gate.** Parent decided, and fresh integration
accepted, that repairing the broader fixture/environment is outside this bounded outcome. The
actual canonical attempt exited 1 in 57.817 seconds: 14 collected, zero passed, one failed, zero
skipped, 13 UNRUN after `-x`, not a new timeout or a green run. Its unchanged missing-bootstrap
fixture resolves the live editable-installed module even under `-I`, escapes the inert copied main
and attempts fixture-owned PM preparation; fetching `packaging==26.3` fails in the isolated network.
The saved import-spec diagnosis is not a full HEAD-baseline run or proven regression classification.
No concrete blocking native-reader or ordinary-recovery regression was established. Relevant
242-pass/five-fault/live-read evidence satisfies the required outcome without waiving the actual
failure or certifying whole Hermes. Earlier 150-second timeout and two harness faults remain
history. Linux-only execution, 11 skips and two older API-server documentation gaps remain limits.

### Historical accepted checkpoint_04

The following checkpoint and verification limits are the earlier accepted local state, not the
current asset census, image policy, source-analysis denominator or remaining-work list. Current
status is [required_completion_05](#current-required-completion); all old failures remain intact.

November 30, 2026: the parent independently VERIFIED/ACCEPTED the fresh different integration
review in `reviews/final_integration_review_01/` and authorizes this local-product record.
All private paths in this plan are relative to
`LOCAL_ONLY/show_content_recovery/legacy_media_recovery/` unless stated otherwise.
This supersedes only current-status projections of checkpoint_02 and cutoff_03, not their dated
counts or failures. `bookkeeping_checkpoint_03/` is **INTERRUPTED/UNSEALED**, not completed
bookkeeping or pass evidence; no missing receipts are supplied or old packet rewritten.

- **M1 complete for saved scope:** 162 full hrefs / 161 active / 97 HTTP targets / 136 first-level
  destinations / 173 attempts / 130 received bodies / 43 null outcomes. These are dated two-page
  captures, not all descendants, live originals, or current-platform coverage.
- **M2 complete for admitted batches and specific exclusions:** original/source/encoding judgments
  are REUSED, including the accepted 1788 originals / 9,845,886,907 bytes. No originals are reopened
  for bookkeeping. Pirzyk's 340 camera-original availabilities remain UNCHECKED; Cary All Rights
  Reserved self-hosting is excluded and its optional embed declined, not a human gate.
- **M3 accepted locally:** 304 catalog photos / 27 stanzas = inherited 94/20 plus 210 new photos.
  New assets are 396 WebPs / 111,249,826 bytes; all photo paths total 564, including 168 inherited.
  Exact event totals are `2011-03-geneva` 24, `2002-06-tca_convention` 15,
  `2003-12-midwest_lego_train` 23, `2011-04-geneva_history_center` 28,
  `2011-09-crystal_lake` 18, `2011-12-cantigny` 68 and `2011-06-brickworld` 34.
  Existing schema, YAML/generator/MkDocs/media architecture and native anchors remain unchanged.
- D8 omits Geneva's raw-filename captions and removes both obsolete venue markers. Cantigny keeps
  setup/ABC before fixed first still `5295221` / `img_0043`, then 67 subordinates. Brickworld is
  A34/B0 with original-derived A175 lead `5072718`; preserve its qualified 2011 association.
  D9 retains 16:10 lead / 4:3 grid cover: full/native-frame proof is not no-inline-crop proof.
  Reviewed leads, prose, calendars, credits, full targets, no-JS and once-on-load subordinate
  rotation remain; no timed carousel, new AI narrative or invented attribution/license.
- Video is 14 additions / 27 local posters / nine pages plus 23 inherited = 37 players. Exactly
  13 action spans on eight pages were shortened; full titles/captions/credits/IDs/URLs/posters,
  independent native links and loader remain. Runtime derives button names/iframe titles from
  those spans. **SPEC-001 and QUALITY-001 are CLOSED BY PARENT** through independent reviews.
- **M4 supported outcomes accepted locally:** photo SPEC/quality packets have 72/253 payloads;
  video original SPEC/selector rereview have 32/29; label correction/different quality have 561/148.
  Fresh integration has 46. These are reused sealed proofs, not executions by this document owner.
  Integration has 46 payloads / 1,494,359 bytes, manifest SHA-256
  `169059e3f7cc9c56607e258e6f055f7d970da8d2b83efdb67697a9659d32355d`, ACCEPT with no blocking/new
  product findings. No extra source, review, perfection or reliability gate is added.

### Historical verification and limits

- `final_combined_verification_01/` has 466 payloads / 54,711,198 bytes, manifest SHA-256
  `6b6ae5143d03bdac00a6d32cbd8ce248895d7ff6b367fbaacf08d1a1a22bec31`. Its maintained 16-pass /
  one-timeout result and two focused repeats remain **RED IN THAT IMMUTABLE PACKET**.
  Current build `/home/vosslab/.hermes/cache/scratch/nilbc_legacy_media_final_checkpoint_01/site`
  has 910 files = 909 MkDocs files plus empty `.nojekyll`; prior909 and root `dist`424 stay untouched.
  Only eight approved label-route HTMLs and search index differ; `.nojekyll` is the sole addition.
- Strict isolated build and generator before/final PASS; canonical `npm run check` exits 0/PASS
  under unchanged accepted x86-64 guard SHA-256
  `a2efa968f3025b2234d0c27504898206a7fa44f56859447080bea5fd03179d7c`: zero protected attempts /
  executed operations and zero executed network. Two network sends / 22 unsupported probes were
  denied, not zero attempted network. D10 is accepted: only two-file negative Prettier CLI
  arguments; root TypeScript excludes only the exact protected tree. Positive scope/stages and
  diagnostics remain; no broad LOCAL_ONLY exclusion. Earlier notifier registry access remains a
  disclosed non-offline deviation; old unguarded privacy is not retroactively certified.
- Full pytest ACTUALLY reports **2887 passed / zero failures/errors/skips**, with identical initial
  and corrected testcase multisets. Only real-checkout `report_path`/`clear_stale_reports`
  destinations are privately confined; synthetic roots delegate unchanged helpers. No collection,
  assertion, fixer or budget-argv change. This is **not ordinary real-root report-cleanup
  execution**. Initial hook's four synthetic-root failures remain historical.
- Mandatory unchanged real `du -sk REPO_ROOT` passed under the reviewed metadata-only guard
  variant: one verified du / 3564 allowed protected metadata operations / zero payload reads.
  Four ordinary-operation canaries and a wrong-argv canary were denied. Six inherited lint
  warnings, missing lockfile, normal absent-Node-test skip and Material advisory remain qualified.
- Executed UI evidence is REUSED/current-source-joined: 28 photo contexts / 840 rendered joins /
  56 actual local native response-hash-decode-Back journeys / 56 gallery destinations; 148 video
  inventories / 37 IDs / 74 enhanced + 78 native controlled-HTML cases / five focus checks;
  28 enlarged observations / 436 nonspace glyphs / zero lost; eight complete Cantigny caption-order
  views. The separately rejoined 252 exhaustive video cases were **not rerun**. The failed normal
  video runner's overbroad root-width assertion and later supplement's caption assumptions stay
  failed; validated completed subprocedures and final caption supplement are distinct proof.
- All 27 new posters are exact; distinguish 15 inherited saved stills from eight
  NOT_EXERCISED/empty204 appearances. No provider playback/availability/media-download proof.
  Back proves exact route/image-visible context, not automatic anchor focus (zero restores).
  Old Geneva Enter remains historically unexercised despite four later fresh cases. Inherited
  root40 enlarged-shell overflow is observed; no global no-overflow pass. Thirteen decorative crossings
  lose no text. PHOTO-N01..03 and inherited QUALITY-A01 remain LOW/nonblocking/unrepaired;
  A01 = 4.647475913992478, AA4.5 PASS / house5.5 NOT passed.
- Newer `reviews/final_maintained_triage_01/` has 112 payloads / 5,415,579 bytes, manifest SHA-256
  `3d5329c66adefa24a42d6ca35eadf4078bb0114b437f64a9db00cf33931cda10`. Removal of one PRIVATE
  `--disk-cache-dir` override resolves the observed shared-cache backend wait (1505ms versus 0ms,
  corroborated by first-context-close intervention), not a font or product bug. No product/test/
  config/asset/assertion/deadline/load-semantics edit. Actual unchanged focused run: one pass; full:
  17 expected / zero unexpected/skipped/flaky, retries0, start `2026-11-30T10:06:17.497Z`,
  duration10818.375ms. Same 17 source/file/line/title identities, 30000ms deadlines and four hashes;
  full run has
  no CDP/NetLog. **FINAL-MAINTAINED-001 is CLOSED BY PARENT prospectively** through this newer proof.
  Old RED and interrupted diagnostic skip1 remain; historical search reliability is not repaired.
- The accepted integration currentness checked 1073 inputs, 1043 reused artifacts, 861 public
  files, 910 current/909 prior/424 root-dist, 304 catalog joins, 564 photo pairs, 396 triples, 27 posters
  and 165 decoded proof images. This documentation reconciliation intentionally changes only the
  three named documents among those 1073 inputs; its new current-input projection preserves the
  other 1070 and all product/build/proof populations. Old manifests remain untouched.
- D5's reader lease stays ended: fixed2529 = 2292 frozen + 237 delta / 2522 payloads has four
  already-used same-camera subjects, 221 negatives, seven reviewed unresolved and 2297 no-candidate
  inputs not exhaustively searched. The separate mixed-cut 60+4 / 11events is not 64 in2529, a latest
  census, new subjects, rights or admission. No authorized live Discord reader exists here;
  actual November 14-15, 2026 Downers photos remain **UNPASSED**, not absent or replaced by promotions.
- Adopted HEAD/index stay preserved; original unchanged-Git remains UNPASSED_NOT_WAIVED with
  unknown actor. No deployment, publication, commit, service, authorization or model/config change.
  Parent alone performs final supported-outcome/native-task transitions; this plan is not moved,
  archived or closed by the child. No new human dependency or missing-source fulfillment follows.

### Historical cutoff_03

The following November30 cutoff is history, superseded by the
[current required completion](#current-required-completion), including every running/pending
projection. Its bookkeeping packet is INTERRUPTED/UNSEALED.

November 30, 2026 bookkeeping only. Preserve the implementation milestones above; this is not
final acceptance or a release plan. Named frozen counts do not adopt concurrent unaccepted imports.

- **M1 complete:** saved full-page/REST sequences and first-level dispositions reconcile in code;
  both primary captures have no pagination. Partial archive descendants remain qualified.
- **M2 partial:** all 1788 enumerated Brickshelf image originals are recovered: 1786 JPEGs and two
  context BMPs. Nine JPEGs are mixed-parent context, not extra show photographs. All original IDs
  reconcile with the saved worklist: 9,845,886,907 original bytes. Geneva's 24 photos and the
  84-photo/144-WebP small-album integration are parent-accepted local checkpoints. Cantigny
  68/136 and Brickworld 34/68 admissions are both parent-accepted: combined 102 photos,
  204 WebPs, 62,994,698 bytes, admitted but not yet accepted as integrated.
- **M3 partial:** 14 new players on nine pages, 24 Geneva photos/48 WebPs, and four small-album
  galleries are implemented locally. The frozen small-album checkpoint has 202 photos/25 stanzas,
  preserving the exact 53,317-byte prior prefix and 118 photos/21 stanzas, with all 37 players.
  Its 705-file isolated build is a named checkpoint, not a live or final combined count.
- **M4 open:** the accepted selector-only re-review closes SPEC-001. The small-album maintained
  CURRENT built-site suite finishes 17 passed / 0 failed / 0 skipped / 0 flaky, retries 0.
  Preserve the earlier Geneva 15/2 result and the later local-proxy harness failure/correction;
  neither this pass nor sequential search passes diagnose or fix search intermittency. Different
  video quality, combined photo specification/quality, final full pytest, complete combined
  browser/build checks, and fresh integration acceptance remain pending. No deployment is claimed.
- **Canonical checks paused:** TypeScript discovery repair is parent-accepted and its owner finished.
  Guarded canonical npm still exits 2 on one denied Prettier directory-discovery attempt, with
  zero actual forbidden operations. D10's separate formatter owner is running, with no result accepted.
- **Facebook bounded review complete:** all 234 formerly pending retrieved pairs are reviewed;
  seven assignments remain conservatively unresolved, not unreviewed. The original reader is
  finished and its D5 lease ended. No publication, exhaustive crop search, or population recall follows.

## Boundaries and decisions

- Completed website and private-source analysis/pull owners have released ownership.
  The prior documentation-only lane released this plan, live private ledger and
  [CHANGELOG.md](../CHANGELOG.md) at the historical
  `bookkeeping_final_01/` handoff. The initial required-completion projection remains immutable in
  `required_completion_20261130_01/`. Final documentation/evidence uses only the new
  `LOCAL_ONLY/show_content_recovery/required_completion_final_20261130_01/` and releases the same
  three logical paths, including this plan's archive destination, on handoff. H1-H4 implementation,
  reviews, live read and wiki work are accepted locally; parent retains transitions.
  [HUMAN_GUIDANCE.md](../HUMAN_GUIDANCE.md) remains unchanged/read-only.

### Historical ownership cutoff_03

The following assignments describe only the interrupted cutoff, not active leases or pending
product/reviewer work. Current released ownership and accepted outcomes above supersede them.

- The new sole shared-document/ledger writer owns only this plan, private `ledger.json`, and
  [CHANGELOG.md](../CHANGELOG.md), plus new private `bookkeeping_checkpoint_03/`.
  [HUMAN_GUIDANCE.md](../HUMAN_GUIDANCE.md) stays read-only: no new human preference was supplied.
  Manager decisions are not human guidance. Completed checkpoint_02 and all source, admission,
  implementation, build, and review packets stay immutable. No product or native-task writes.
- `sa-0-90ef79ea` / `deleg_ac2d4be2` is **RUNNING**, not accepted: sole next Cantigny/Brickworld
  importer and global generator/isolated-build owner. Scope is the catalog, two show pages,
  gallery, 204 admitted WebPs, and new `cantigny_brickworld_integration/` only.
- `sa-0-4477dc39` / `deleg_ae26e6ae` is **RUNNING**, not accepted: D10's Prettier negative
  discovery arguments in `check_codebase.sh` and `package.json` `format:write`, plus new private
  `reviews/formatter_discovery_privacy/` only. Preserve positive glob coverage and every gate stage.
- `sa-0-00699663` / `deleg_4866a8c2` owns the required **different video-quality review** in
  `reviews/video_quality_01/`; result pending at cutoff. Do not consume or poll any live namespace.
  Preservation comparisons exclude these legitimate assigned live paths, not unrelated files.
- Completed disjoint private-only collections: `small_albums` (`sa-0-02e92d8b`) covers roots
  `483816`, `471573`,
  `65252`, `20798`, and parent context `63029`; `brickworldA` (`sa-0-db8c12dc`) owns `476166`/`7`/`8`;
  `brickworldB` (`sa-0-a7983ed8`) owns `476169`/`70`/`71` and the root BMP; `Cantigny`
  (`sa-0-dc9f25ef`) owns `491126`/`491127`/`491186` and the date investigation; `otherarchives`
  (`sa-0-61eab5b0`) owns Pirzyk/Flickr; `sa-0-4941b2c0` owns Geneva admission/source-inventory
  verification. None owns concurrent product or ledger writes. Remaining integration/review work
  has separate owners; this checkpoint consumes only completed accepted evidence.
- Use at most 256 MiB for inventory/HTML, at most 512 MiB per later original-download batch,
  and preserve at least 10 GiB free. Remeasure actual usage and the unchanged 20 GiB checkout
  budget before substantial downloads; never delete the human's ongoing Facebook downloads.
- Cantigny's child albums `491127` and `491186` literally say 2010, while their parent and
  directory say 2011. Completed collector evidence supports a qualified 2011 association using
  consistent EXIF, parent/club context, and a dated newspaper report. Independent admission and
  the parent accept that qualified association; preserve both child strings without authenticated
  camera-time or timezone claims. Admission alone did not accept the then-separate gallery import;
  the current accepted checkpoint now records its completed integration.
- The archived 2003 parent `63029` is context, not the later enclosing Discord event. Its actual
  NILTC child is `65252`; exclude the `Displays-By-Others` child `65256` from NILTC imports.
- Generic Flickr pools and unsupported whole-convention exhibits need exact item-level association;
  an album's show date alone does not establish that every photograph depicts the club.
- The inherited delegate model is `gpt-6.1-sol-900k`; the manager reports its live listing confirmed
  this and the exposed delegation schema lacks a smaller-model override. Record the exception;
  change no configuration.

### Manager media decisions

- **D1 - Current retention and image policy:** retain original Brickshelf bytes privately and use
  [PHOTO_IMAGE_POLICY.md](../PHOTO_IMAGE_POLICY.md): one ordinary canonical public WebP per
  photograph, longest edge at most 1600, no upscale, quality 90/method 6. Inline/native views use
  the same `path`; no paired `full_path` or rendition suffix. Preserve supported framing,
  provenance and credits. The earlier 2048/640/lead-pair policy survives only in historical
  checkpoints and frozen admission packets; it is not the current export instruction.
- **D2 - Gallery selection:** curate coherent overview, distinct scene, and detail coverage.
  Keep repeated-angle/action alternatives privately as `available-unpublished`. There is no
  arbitrary count target or requirement to publish every frame. Keep authored pages below 1000
  lines and preserve the current schema, once-per-load rotation, and native image anchors.
- **D3 - Link-only video correction:** the original audit's ten link-only dispositions are an
  inventory, not a completed embedding outcome. Inspect actual saved metadata and exact original
  source-page sections per clip, then add the maintained click-to-load player where supported.
  Keep all six legacy players and every other existing player, lead, native link, and caption.
- **D4 - Cantigny dates:** use a bounded original EXIF/source review for the child albums' 2010
  text versus parent 2011. Unresolved dates remain privately archived and public-excluded, without
  a human-review dependency. The completed review now accepts the qualified 2011 association,
  preserving the unexplained child strings, not certifying camera clocks.
- **D5 - Facebook snapshot:** preserve the completed fixed 2292-file snapshot and its separate
  237-name delta unchanged. The completed public-context matcher used a separate later 2844-file
  hash-indexed cut; do not merge these denominators or substitute human progress reports.
  The completed original-reader transfer covered only the designated offline frame matcher and
  exact original 2292 plus delta 237 paths. All current owners are metadata-only/excluded. Preserve
  originals, partials, downloader configuration/state, and cookies; no retrieval, retry, login,
  credential access, or authorization expansion follows from this transfer. The unchanged mandatory
  metadata-only budget test remains the sole generic `du` exception. The complete retrieved-pair
  review is now parent-accepted; its designated original reader finished and the D5 lease ended.
  This grants no continuing or new reader/retrieval authority.
  These are historical snapshot/lease terms, not the current census: the separately authorized
  all-3468 private analysis is complete as recorded above, without public admission or a new
  original-reader lease for this owner.
- **D6 - No video downloads:** the user's exact constraint is: "I do not want to download any
  videos, we can link to videos and embed youtube videos, but no downloads". Use metadata-only
  `--skip-download`, image-poster processing, native links, and the existing click-to-load YouTube
  player. Do not download video/audio/streams privately, fetch archived video bytes, or attempt
  real media playback for proof. Fixture DOM behavior plus honest metadata/playback limits suffice.
  The earlier checkpoint preserved this instruction, including private archival/verification
  copies, in [HUMAN_GUIDANCE.md](../HUMAN_GUIDANCE.md); this checkpoint leaves it unchanged.
- **D8 - Geneva captions:** omit the 24 raw-filename-only captions. Retain pixel-grounded alt,
  collection credit, source links, and native image targets; invent no replacement titles or prose.
- **D9 - Asset versus inline framing:** clarify existing D1, not a waiver or human choice.
  No-crop/no-upscale applies to encoded assets and native full-image targets. Retain inherited
  16:10 lead / 4:3 grid `object-fit: cover` CSS. Small-album measurements show 54 new identities
  cover-framed inline: 108/168 observations, including eight lead observations. Parent phone/desktop
  pixel inspection found no demonstrated material subject/caption loss or overflow. Do not claim
  literal no-inline-crop. No new icon, CSS, control, or redesign gate is added. Subsequent accepted
  photo specification, different quality and integration reviews explicitly incorporate D9.
- **D10 - Formatter discovery:** separate explicit manager authority permits only negative
  discovery-argument additions to the two Prettier invocations above, preventing the demonstrated
  protected scan while preserving positive glob/eligible authored coverage, compiler diagnostics,
  and all gate stages. No broad exclusion or gate/config weakening. Require actual canonical
  exit 0 / PASS and **zero attempted forbidden operations** under an independent guard. The parent
  has accepted the exact correction and guarded canonical proof; formatter ownership is released.
  No unguarded rerun or retroactive assurance for earlier unguarded checks is implied.

### Historical video checkpoint

This November29 product/selector history is superseded for current quality/integration gates by
the accepted checkpoint above; its original failures and Git qualification remain intact.

- Input verification checks actual audit artifacts and current page bytes rather than replaying
  stale whole-page proposals. Supplementary `gVlzjeFpC18`, `xtEIftUlR78`, `UwC5JZBkxX4`, and
  `z7pFnNJmp58` remain separately attributed prior-audit additions for Brickworld 2022-2025.
- `m4gw5hsrzes` retains its original player/link despite the 2013 club-section/2012-description
  conflict; no new assignment is made. `YV_KSkDLD9w` is assessed separately: its exact iframe is
  directly inside the original April 27-28, 2013 Lombard section and its title matches the venue.
  Its empty description supplies no conflicting date. That primary club context, not its upload
  date or the neighboring clip, supports its existing event association and player upgrade.
- The video source checkpoint adds ten link-only upgrades and four supplementary players across
  nine pages with 27 actual-thumbnail WebPs. All 23 inherited players, original native links,
  protected figures, and page bytes outside the recorded insertions are preserved.
- Owned verification passes 168 focused show-page/hook tests, the maintained player browser test
  against unchanged prior output, and 112 controlled actual-source cases at 360/1440 pixels.
  Those cases cover no JS, click, Enter, Space, local-poster decode, native fallback navigation,
  zero provider iframes before activation, one privacy-enhanced iframe afterward, title/focus,
  and no overflow or errors. Provider HTML is a fixture, not live playback proof.
- Read-only generator `--check` reports current; the unchanged checkout disk-budget test passes.
  All 424 root-build files are preserved. Archive the one-off browser probe out of
  the active test lane. Exact commands, hashes, public changed paths, source receipts, screenshots,
  and the handoff report remain private in `video_integration/`.
- The video checkpoint detected external Git advancement: HEAD is now
  `364d8b33b7779fd13c66a5fbe17fbecb78842fa2`, a direct child of the original HEAD, with 676 tracked
  files and index SHA-256 `7c98ec53f19c7640d09386e3a7aa3679b2fee1bcb628ecca01bd0a76549e54d6`.
  That commit includes the 38 owned public paths. The actor is unverified; this writer did no
  staging, commit, push, reset, or restore. Retain the original baseline and its failed unchanged-Git
  assertion and verify preserved content separately. G1 now adopts this checkpoint for continuation;
  authorized bookkeeping supersedes only the two old document hashes, not the 36 video product hashes.
  The original assertion remains **UNPASSED, NOT WAIVED**; the actor is unverified. Restore no old staging.
- The November 29 video specification review passed the 14-player product scope but required
  SPEC-001 because Addison has five valid `a.show-video` links. Parent now accepts the exact
  inherited accessible-name selector correction and independent `reviews/video_selector_rereview/`
  acceptance: 29 sealed artifacts, an independently rendered current five-player 5122-byte fixture,
  and the actual full maintained spec 1 passed / 0 failed/skipped/flaky, retries 0. All other spec
  bytes/contracts remain intact; parent independently re-rendered it. This closes SPEC-001 only,
  not live playback, search repair, different quality, or combined integration acceptance.

### Historical Geneva checkpoint

The following build/page counts describe the sealed November 29 Geneva checkpoint, not live totals.

- `2011-03-geneva` now uses the admitted display lead and 23-photo subordinate grid, with 48
  full-frame, non-upscaled quality-90/method-6 WebPs. Public larger targets cap the long edge at
  2048 pixels; the lead is 1600 by 1067. Both obsolete venue-photo/credit markers are removed.
  Calendar, existing prose, source links, and all 94 inherited photos in 20 event stanzas remain intact.
- That checkpoint's strict isolated build contains 561 files. Four desktop/phone, JS/no-JS photo
  cases each decode 24 images and prove 24 native click/response-byte/Back journeys: 96 total.
  Two gallery cases and 112 new-video fixture cases also pass, with zero errors, overflow, or
  provider-media fetches. Controlled provider HTML is not live playback evidence.
- At that checkpoint Geneva and gallery Markdown are 116 and 201 lines. The actual gate covers these
  Markdown paths, not the 940-line media YAML: `SOURCE_EXTENSIONS` excludes `.yml` and `.yaml`.
  This supersedes the old private advisory, not repository policy. Keep readable field-per-line
  YAML; no compression, catalog split, schema change, or gallery reduction is required.
- This November 29 Geneva checkpoint is actual integration, not final acceptance. Its maintained
  15/2 run reproduced the selector failure and `smoke.spec.ts:255` search intermittency pre-Geneva;
  sequential search later passed. The subsequent accepted selector re-review supersedes only
  SPEC-001's pending status; search is still not diagnosed or fixed.

### Historical small-album checkpoint

- Parent accepts `small_albums_integration/`: 84 photos, 144 exact WebPs, 32,864,580 bytes;
  TCA 2002 = 15, Midwest 2003 = 23, Geneva History Center 2011 = 28, Crystal Lake 2011 = 18.
  Parent rehashed 157 private artifacts, 150 public paths and all 705 isolated built files, and
  checked three-way private/public/built copies, full decodes, dimensions and metadata for all WebPs.
  The owner released catalog/generator/build ownership; this is not final whole-plan acceptance.
- Parent rederived 16 photo cases, 336 image decodes and 336 native response-hash/dimension/Back
  journeys, 16 supplementary Enter journeys and 296 controlled video cases. The saved final
  maintained suite is 17/17 with zero skips, flaky results or retries; 169 focused tests, strict
  build, and historical canonical execution remain in their own logs. Parent freshly reran
  generator `--check`, exit 0; this documentation owner runs no generator or build.
- Preserve the initial proxy error: the harness incorrectly denied the exact local API CONNECT.
  A narrow loopback-only harness correction preceded the unchanged full 17-pass rerun. Preserve
  earlier search failures too; passing this suite does not fix intermittency or prove live playback.
- Parent literal outside-region comparison preserves four complete calendars and all pre-existing
  prose/links. Three routes relocate two closing `div` tags before the intact calendar when adding
  media; that is authorized structure, not authored prose rewriting. CSS/native full files remain
  complete; inherited inline cover framing is governed by D9.

### Historical compiler/discovery checkpoints

The earlier canonical exit2 and then-open D10 below remain history, not current blockers. The
accepted D10 and current guarded canonical PASS above supersede only their current-status meaning.

- Parent accepts `reviews/geneva_config_import_fix/`: 72 corrective artifacts = 69 new files plus
  three corrected live private Geneva configs. Only their three line-2 import `.ts` suffixes were
  removed. Exact originals are archived; the other 97 old payloads and historical seal are unchanged.
  Both historical canonical GREEN runs exit 0 with six inherited lint warnings, missing-lockfile
  warning and normal Node-test skip. These are execution results, **not D5 privacy proof**.
  Installed config-load listings of 17/17/1 tests are list-only, not browser runs.
- Parent accepts `reviews/typescript_discovery_privacy/`; callback `deleg_4bfb6493` is finished.
  The sole root change adds `exclude: ["LOCAL_ONLY/facebook-gallery-dl/**"]` to `tsconfig.json`,
  SHA-256 `3fba41aea9f7b8e272a675dfe2a9840471b18530183b6987d87d1e42fec5ea22`.
  Parent rehashed 77 private artifacts / 8,358,819 bytes and the exact root edit. Original option
  bytes, four include patterns, effective package-default exclusions, diagnostics and all
  10 authored / 193 program / four lint targets remain, including the three Geneva configs.
- The actual native baseline attempted one protected directory operation, denied before syscall;
  corrected native config and typecheck make zero attempts. Full guarded canonical npm still
  exits 2: Prettier attempts one protected `scandir`; zero actual forbidden operations execute.
  The final offline reproduction executes zero network operations. The first npm invocation's
  unexpected ancillary registry-metadata request remains a disclosed non-offline deviation, not
  media retrieval or dependency installation. Do not certify earlier unguarded access retroactively.
  This accepted TypeScript checkpoint does not finish D10 or release unguarded canonical checks.

### Separate source work

The source states below are checkpoint_04 history. The
[current required completion](#current-required-completion) supersedes Downers-unfulfilled and
partial-Facebook projections only; it does not turn a historical failed GET into a pass.

- Parent verifies and accepts small-album admission and its separate implementation checkpoint.
  Use the corrected mapping and three narrowed descriptions, not old concatenated proposals.
  Its required YAML-compaction advice is superseded by the actual gate; leave the packet immutable.
- Cantigny admission and integration are parent-verified/accepted: 68 photos/136 files. Both video
  players, intro/setup/ABC lead and authored prose remain; the fixed first still follows Show video,
  then 67 subordinate photos and credit. Players `561rFrU10Fo` and `ORXohdnQA_g` remain intact.
- Combined Brickworld admission is parent-verified/accepted: A supplies 34 photos/68 WebPs with a
  new original-derived 1600-pixel lead; B supplies zero public photos and three private alternatives.
  Use only `collections/{cantigny_admission,brickworld_2011_admission}/accepted_show_media.yml`
  and their `copy_manifest.json` / `artifact_hashes.json`. B's empty proposal never erases A/media.
  The combined 102-photo import is now parent-accepted as integrated and its owner released;
  the historical cutoff above preserves the earlier running/not-yet-accepted state.
- Facebook context/frame associations remain separate from visual/rights publication admission.
  Albums stay partial; actual November 14-15, 2026 Downers Grove photographs remain **UNPASSED**.
  Eight pre-show announcements remain promotion-only, not substitute actual-show photographs.
- The separately accepted preserved Discord source audit uses 93 joins among 94 frozen photos, not
  the Geneva checkpoint's 118. It is neither legacy-link discovery nor current guild history.
  Live Discord reading and the actual Downers Grove pull remain excluded/unfulfilled, not proven absent.

### Complete Facebook pair review

This is the historical fixed2529 pair-review scope, not the later all-3468 final private analysis.

- Parent accepts `facebook_frame_review_02/`; callback `deleg_194612a9` is finished and the bounded
  D5 original-reader lease ended. Parent rehashed 93 new sealed files / 31,446,294 bytes, preserved
  all 60 old files and their old seal, and fully decoded 51 private proof WebPs / 20,276,760 bytes.
  Bookkeeping opens no human originals and creates no continuing reader or retrieval authority.
- Same 2529 ordered paths/hashes: 2292 frozen + 237 validated delta; 2522 unique payloads and seven
  alias groups. All 234 formerly pending pairs are reviewed: 226 different / seven reviewed
  unresolved / one new confirmation. All 246 pairs, including 12 preserved controls, now total
  235 different / seven unresolved / four confirmed. No unreviewed candidate-pair verdicts remain.
- Fixed-input file states are four frame-confirmed, 221 reviewed-negative, seven unresolved and
  2297 unretrieved, not exhaustively searched. The 2525 files without a FRAME assignment may still
  have separate public context. This is bounded pair-review completion, not population/crop recall.
- New positive `fb01_2061` / `pair_0194` / `ref_059` is a crop of the already represented
  `2025-12-arlington_heights` winter-market photograph. Parent inspected full-boundary source triplet
  and distributed diagnostics and joined frozen source/event/variant hashes. All four confirmed
  frames already appear on the website: no new unique subject. Facebook public IDs/URLs/post dates
  remain null; inherit photograph/event authority only, not photographer, rights or publication.
- The disjoint mixed-snapshot union is 60 nonpromotion public-context associations plus four frame
  associations = 64 supported photograph/event associations across 11 events. It mixes the 2844-path
  context cut with the fixed 2529-frame scope: **not 64 in 2529**, not a latest-download census,
  and neither input automatically populates publication.
- Parent validated 440 recorded reader operations, including 231 Facebook operations on 220 exact
  Facebook paths and 339 unique paths overall: stable fingerprints and
  `O_RDONLY|O_NOFOLLOW|O_NOATIME`. Parent opened zero human originals. Live Discord remains unavailable;
  no current absence, complete album, or actual Downers Grove photo-recovery claim is made.

### Other-archives source closeout

- The collector's `collections/other_archives/` handoff closes acquisition/exclusions for the
  discovered partial-listing scope. Parent independently verifies all 1699 listed artifact hashes.
  Its 739 HTTP receipts cover 340 viewer rows across 17 partial listings, all viewer/thumbnail attempts,
  16 received metadata viewers, and 32 actual display/full endpoint attempts; no Pirzyk image bytes
  were recovered. No camera-original URL was established. Keep HTTP 404 and transport failures
  separate; all 340 camera-original availabilities remain UNCHECKED, not failed/deleted or complete albums.
- Two Flickr source renditions represent one Cary 2012 photograph, with four private WebPs and
  All Rights Reserved status. Publish no self-hosted import. The manager declines the optional
  remote embed for its foreground-child emphasis and limited additional exhibit value. Retain
  the proposal privately as an editorial alternative, not an approval gate or live-site absence claim.

## Sources

[1] https://niltc.org/past-shows
[2] https://niltc.org/pictures-and-videos

*Plan created with `vosslab-skills:medium-plan-drafter`.*
