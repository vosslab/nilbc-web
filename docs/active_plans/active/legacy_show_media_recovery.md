# Plan: Recover legacy show media

## Goal and evidence

Recover supported exhibit photographs and YouTube footage into their exact existing show pages.
The live Past shows page has 99 active href occurrences, including 38 event-media links; Pictures
and Videos supplies 16 YouTube embeds. Full-source inventories retain repeated links, shared
navigation, literal identifiers, redirects, access failures, and source context.[1][2]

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
  folder, with accurate dimensions, alt text, captions, source, and full-image targets.
- Preserve reviewed leads, existing event prose, no-JavaScript behavior, and once-per-load
  subordinate-gallery rotation. A new photograph is not permission to rewrite a reviewed lead.
- Preserve every existing video player and native link; add supported exact-event YouTube players
  for link-only clips as well as newly admitted IDs. Link presence alone does not satisfy embedding.
  Retain independent native fallbacks. Download no video, audio, or stream media, even privately
  for verification; process metadata and image posters only. Keep all hosted video out of the site.
- Exclude the active human Facebook download directory from enumeration, reads, hashing,
  processing, writes, and downloads. The unchanged mandatory checkout-budget test's metadata-only
  `du` remains permitted for all owners. D5 below grants one designated snapshot owner a bounded
  read-only exception; every other owner retains the exclusion. Access failures do not prove deletion.

## Non-goals

This implementation makes supported product-media changes through separately assigned writers.
It includes no staging, commits, deployment, service operations, credential access, social-platform
mutations, or edits to external archives or protected root `dist`. It adds no ingestion framework,
schema, player redesign, or AI-authored event narrative. Prior Discord audits remain separately
attributed inputs, not checked legacy-page links. Collectors remain private-only; reserve generator
writes and the global build for the later sole photo integrator.

## File scope and interfaces

| File or directory | Intended change | Canonical source |
| --- | --- | --- |
| [show_media.yml](../../../data/show_media.yml) | Add only admitted photo records | Reviewed source ledger and actual saved WebP dimensions |
| `site_src/assets/images/shows/<event-id>/photos/` | Local WebP renditions | Privately retained, source-matched originals |
| `site_src/shows/<event-id>/index.md` | Photo markers and supported native YouTube figures | Existing catalog occurrence and reviewed source evidence |
| [CHANGELOG.md](../../CHANGELOG.md) | Record the new plan/inventory and accepted video integration; later integrator records photos | Verified owned changes and their source receipts |

Use [SITE_MAINTENANCE.md](../../SITE_MAINTENANCE.md) and
[HUMAN_GUIDANCE.md](../../HUMAN_GUIDANCE.md). No `docs/ASSETS.md` exists. When actual exhibit photos
replace Geneva 2011's venue exterior, remove both its venue-photo and venue-photo-credit markers.

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Complete source inventory | Reconcile all live href occurrences and unique destinations; preserve source, index, tracked-file, and protected root-build evidence | Verified preflight and source-specific worklists |
| 2 | Admit bounded media batches | Separate owners collect original photos or audit YouTube metadata; resolve source conflicts with bounded evidence or exclude them | Exact event associations and per-item admission/exclusion records |
| 3 | Integrate admitted media | Separate writers use the existing catalog, generator, image anchors, and native players | Working local content without changing reviewed prose or unrelated media |
| 4 | Verify independent reviews | Fresh specification review, different quality review, then fresh integration review; run currentness, applicable tests, unchanged disk budget, strict isolated build, desktop/phone and no-JS checks | Evidence-backed acceptance without touching protected root `dist` |

## Boundaries and decisions

- The video integrator owns this plan, private `ledger.json`, changelog, admitted video-page
  insertions, and their new posters. New private integration proofs stay in `video_integration/`.
  The inventory/preservation receipts and completed `video/` audit remain unchanged inputs.
- Disjoint private-only collectors: `small_albums` (`sa-0-02e92d8b`) owns roots `483816`, `471573`,
  `65252`, `20798`, and parent context `63029`; `brickworldA` (`sa-0-db8c12dc`) owns `476166`/`7`/`8`;
  `brickworldB` (`sa-0-a7983ed8`) owns `476169`/`70`/`71` and the root BMP; `Cantigny`
  (`sa-0-dc9f25ef`) owns `491126`/`491127`/`491186` and the date investigation; `otherarchives`
  (`sa-0-61eab5b0`) owns Pirzyk/Flickr; `sa-0-4941b2c0` owns Geneva admission/source-inventory
  verification. None owns product writes or concurrent ledger edits.
- Use at most 256 MiB for inventory/HTML, at most 512 MiB per later original-download batch,
  and preserve at least 10 GiB free. Remeasure actual usage and the unchanged 20 GiB checkout
  budget before substantial downloads; never delete the human's ongoing Facebook downloads.
- Cantigny's child albums `491127` and `491186` literally say 2010, while their parent and
  directory say 2011. Retain the conflict and exclude those images from current import unless a
  bounded independent metadata/context review resolves it. Do not silently repair the year.
- The archived 2003 parent `63029` is context, not the later enclosing Discord event. Its actual
  NILTC child is `65252`; exclude the `Displays-By-Others` child `65256` from NILTC imports.
- Generic Flickr pools and unsupported whole-convention exhibits need exact item-level association;
  an album's show date alone does not establish that every photograph depicts the club.
- The inherited delegate model is `gpt-6.1-sol-900k`; the manager reports its live listing confirmed
  this and the exposed delegation schema lacks a smaller-model override. Record the exception;
  change no configuration.

### Manager media decisions

- **D1 - Retention and renditions:** retain all original Brickshelf bytes privately. Public larger
  WebPs cap the long edge at 2048 pixels; use 640-pixel grids and 1600-pixel leads where useful.
  Encode quality 90/method 6 without cropping or upscaling. `full_path` means a larger display
  rendition, not the original camera file; native-camera 4K copies need not be public.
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
  a human-review dependency.
- **D5 - Facebook snapshot:** only the designated `facebook_snapshot_01` owner may freeze and read
  completed downloaded files, hash/decode them, and inspect whitelisted public sidecars. Ignore
  partials, collector configuration/state, and cookies. Preserve all original bytes and the human
  downloader; perform no Facebook retrieval or retry. Keep a frozen first snapshot unchanged and
  record later arrivals as a separate batch instead of chasing a moving denominator. All other
  owners, including the video integrator, retain the exclusion apart from mandatory metadata-only
  disk-budget `du`. The human first reported 1809 photos, then 2292 reaching 2019, with more pending;
  these are user-provided progress reports, not verified counts or date coverage. The snapshot task
  is pending evidence and separate from niltc.org link completeness and Discord denominators.
  Pending human downloads do not block independent Brickshelf or video work.
- **D6 - No video downloads:** the user's exact constraint is: "I do not want to download any
  videos, we can link to videos and embed youtube videos, but no downloads". Use metadata-only
  `--skip-download`, image-poster processing, native links, and the existing click-to-load YouTube
  player. Do not download video/audio/streams privately, fetch archived video bytes, or attempt
  real media playback for proof. Fixture DOM behavior plus honest metadata/playback limits suffice.
  The video integrator leaves a proposed durable guidance note in its private handoff because
  [HUMAN_GUIDANCE.md](../../HUMAN_GUIDANCE.md) is outside this writer's permitted edit scope.

### Video implementation status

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
  Preserve all 424 root-build files and the binary index. Archive the one-off browser probe out of
  the active test lane. Exact commands, hashes, public changed paths, source receipts, screenshots,
  and the handoff report remain private in `video_integration/`.
- Photo integration, fresh specification and different quality reviews, final combined integration
  review, the sole integrator's strict isolated build, and deployment are not completed here.

## Sources

[1] https://niltc.org/past-shows
[2] https://niltc.org/pictures-and-videos

*Plan created with `vosslab-skills:medium-plan-drafter`.*
