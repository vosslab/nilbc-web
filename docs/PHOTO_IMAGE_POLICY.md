# Photo image policy

This is the authoritative export and storage policy for public photographs. Keep one canonical
WebP per photograph, with **1600 pixels as the maximum longest edge**, and reuse that file wherever
the photograph appears. The site presents medium-sized photos, not a full-resolution archive.

The 1600-pixel target implements the maintainer's preference for a cap in the 1280-1600-pixel
range rather than 1024 pixels. It leaves room for clear display photos without publishing an
original-resolution collection; visitors who want the fine details can come to the shows.

## Scope and boundaries

- Apply this policy to photographs in public source, including show, venue, builder, and club
  photographs. SVG layouts, technical diagrams, icons, logos, and fonts are outside its scope.
- Locally hosted video poster stills follow the same single-image and maximum-size principle
  where applicable. This does not claim that existing posters have been audited or migrated,
  and it does not change player behavior.
- A semantic `_poster` suffix is allowed for a video still; keep one file, not `1x`/`2x` duplicates.
- Keep videos linked or YouTube-embedded. Do not download or host video, audio, or streams,
  including private archival or verification copies. A poster still is not permission to acquire
  the underlying video.

## One file per photograph

- Store one canonical public WebP and reference it from the grid, show-page or lead presentation,
  and any native direct-image link. Reuse the same path when another page needs that photograph.
- Do not create separate `_thumb`, `_grid`, `_lead`, `_full`, or responsive-resolution copies
  of the same photograph. Different display sizes or a `srcset` do not justify extra files.
- Direct-image viewing opens the same bounded WebP. Store source originals in the local archive.
  Fit the existing page design with CSS display sizing rather than additional encoded renditions.
- Link a gallery or editorial photograph to its own image. Use its caption for show and source
  links. The fullscreen viewer enhances the image link when JavaScript is available.
- Use one ordinary canonical filename, such as `station_scene.webp`, without display-role or
  known resolution-rendition suffixes such as `_thumb`, `_grid`, `_lead`, or `_full`. A lone
  `_grid` file is not exempt. Grid is a display layout, not an asset type.
- Give every public WebP a concise name that describes the visible subject, such as
  `green_steam_locomotive.webp`. Camera sequence names, opaque source identifiers, and hash
  suffixes do not identify the image's subject. When the filename check reports one, inspect the
  image, rename it, update its references and catalog records, then regenerate the affected page.
- Add the capture year after the subject when the source establishes it, as in
  `green_steam_locomotive_2019.webp`. Use the event year for photos verified at a show held
  within one calendar year. Use a subject-only name when the capture year is unknown.
- Record `capture_year` on the show-media entry when the source establishes a different year
  for on-site setup or identifies the capture year for a show that spans two calendar years.

## Dimensions and encoding

- For the final photo crop, prefer width-to-height ratios from **9:16 through 16:9**.
  Ratios from **1:2 through 2:1**, inclusive, are acceptable when they suit the subject.
  Reject photos outside that acceptable range unless they qualify for an exception below.
- Make an exception for an intentionally panoramic photograph when its unusually wide or tall
  frame conveys a scene that a tighter crop would diminish, such as a wide view of the empty
  Brickworld room. Select these individually for their content; an extreme crop alone does not
  make a photo a useful panorama. Preserve the full panoramic composition in presentation.
- Also allow a portrait as narrow as **9:23** for a very tall building or tower when the
  photograph is intended to convey its height. Include enough lateral context to show the
  model in its surroundings. Review the composition individually and preserve the full frame
  in presentation.
- Crop thoughtfully around the subject and consider visitor privacy. Do not crop away important
  context or identifiable details merely to reach the preferred range. Keep the source original
  intact in the archive.
- Measure the final encoded image: `max(width, height)` must be at most 1600 pixels. Resize a
  larger source proportionally so its longest edge is 1600 pixels.
- Preserve aspect ratio, correct orientation, and the existing intended crop. Do not stretch,
  rotate a portrait into landscape, or impose a new crop merely to meet the pixel-size limit.
- Keep smaller originals at their available dimensions. Neither 1280 nor 1600 pixels is a minimum
  for every photo. Do not upscale, synthesize detail, or use AI enhancement to reach the target.
- Export from the best available authorized source-quality image rather than repeatedly applying
  lossy WebP re-encoding. Preserve compliant image bytes when only the filename needs to change.
- Retain the existing WebP encoding default of **quality 90, method 6**. Inspect the result at its
  intended display size. This policy adds no arbitrary hard file-byte gate.
- Apply orientation and handle color correctly before stripping private EXIF, GPS/location, and
  camera metadata from the public file. Preserve needed color information for accurate display;
  keep provenance and rights records separately rather than relying on embedded private metadata.

Audit the assets in `site_src/assets/images/` from the checkout.

```bash
source source_me.sh && python3 devel/audit_image_sizes.py
```

The tab-separated report gives each image's dimensions and longest edge in pixels. Use
`--json` for JSON output. SVG view box dimensions appear in their own columns because they
describe drawing coordinates. An unreadable image gets an error row and a nonzero exit status.

## Catalog and accessible presentation

For show photographs, use one `path` relative to `site_src/` in
[show_media.yml](../data/show_media.yml), with the actual encoded pixel `width` and `height`.
Set `preserve_aspect_ratio: true` when the show page should display the entire frame at its
native proportions, as with the surviving early club thumbnails.
Do not add a paired `full_path` asset. Existing legacy `full_path` records are migration inputs,
not a recommendation to keep two files.

This hypothetical record describes one canonical image exported from a larger source:

```yaml
- path: assets/images/shows/2027-10-exampleville/photos/station_scene_2027.webp
  alt: A brick-built station beside a passenger train.
  width: 1600
  height: 1200
```

- Use concise, descriptive alt text and captions. On a show page, describe the scene and leave
  the show name and dates in the page heading and introductory details.
- Use month and year in captions when the day is irrelevant. When the exact day matters,
  use a compact date such as `Dec 15, 2023`.
- On [Group photos](../site_src/about/group-photos.md), present dated, posed photographs in
  chronological order. Select frames with at least six recognizable faces and documented
  club membership. Keep members' name tags visible in these posed photos. File candid
  photographs of on-site setup under [Setting up a show](../site_src/about/show-setup.md).
- Use short, accurate public source credits such as "NILTC Facebook post" or "NILTC archive."
  Link Brickshelf and Flickr credits for group portraits to the original photo when available.
  Preserve required photographer and license credits. Record archive uploaders in the photo
  catalog's source comments. Keep original post links and private identifiers in local media records.
- For a show photograph with a public attribution, record its `credit` and `source_url` in
  `show_media.yml`. If the photographer supplies a title, record it as `source_title`.
  Add both `license` and `license_url` when a license applies, and use
  `changes` to describe edits such as cropping or conversion. The linked credit follows the
  photograph into What We Build and the photo viewer.
- Keep the existing once-on-page-load photo-variety preference, not timed autoplay. This policy
  does not change gallery selection, the weekly homepage spotlight, or the presentation framework.
- Preserve the prohibition on AI-authored event prose, show recaps, and awards narratives in
  [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md). Photo preparation does not authorize new event prose.

See [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md#add-photos-and-diagrams) for catalog editing and the
existing generated photo regions.

## Sources, rights, and privacy

- Complete source-admission, privacy, and reuse-rights checks independently of dimensions.
  Resizing supplies neither permission nor privacy masking; a smaller image can still expose
  private information.
- Preserve available provenance, supported rights, and uploader-versus-photographer distinctions
  in the catalog or private source records as appropriate. Retain required public attribution.
  Do not invent a license, photographer, permission, or source association.
- Exclude promotional images from show galleries, including photos cropped out of flyers and
  social announcements. The club uses earlier show photos in its promotions. Find the original
  photograph and verify the show where it was taken before adding it to a gallery.
- A dated historical club flyer may lead its matching show page. Identify the image as a flyer,
  preserve the full artwork, and keep it separate from the on-site photographs.
- Use show galleries for photos taken at the exact event, including documented on-site setup.
  Confirm the occurrence through a named on-site post, a dated event album, or a distinctive
  venue or layout match backed by capture-date evidence. Keep off-site preparation photos in
  the local archive.
- Aim to collect 24 distinct photographs per show in `LOCAL_ONLY/photos/`. Keep the
  best available source file for each photograph. Prefer the highest-quality complete
  frame with useful original metadata. Preserve every download's provenance and
  alternate file hashes in the manifest.
- Count photographs that document the show or its on-site setup. Keep plans, promotions,
  and reference images as supporting material.
- Choose the best twelve eligible photographs for each website gallery. Publish a smaller gallery
  when fewer photographs meet the evidence and publication criteria. Keep the other originals
  in the archive. Use [SHOW_PHOTO_GAPS.md](SHOW_PHOTO_GAPS.md) for event photo needs.
- At conventions with multiple exhibitors, center show galleries on the club's display. Label
  wide photos of the convention floor as event context when they help document the club's visit.
- Verify the club's connection to each convention photo, including photos from members'
  albums. Use a club marker in the frame, a source that credits the specific display, or
  a distinctive model or layout section matched to a documented club photo.
- Use convention photos in What We Build when a member identifies the model as their work, the
  model is part of a documented club display, or an exhibit record credits the club or a member.
  Record that evidence alongside the original. A club photographer or club social post establishes
  the photo's source. Use a builder or display record to establish whose work it shows.
- Publish only appropriate public source links and approved public credits. Keep private source
  identifiers, discussions, member requests, original private filenames, and local source URLs
  out of public documentation, metadata, and pages.
- Store the retained source file for each photograph in ignored `LOCAL_ONLY/` storage or an
  existing read-only archive, outside Git and deployment. Preserve its source record when
  exporting a public WebP.

## Legacy migration status

This policy defines the required result for new exports and a separately authorized consolidation
of existing public photographs. Writing it does **not** remove legacy thumbnail/larger pairs,
update catalog references or generated pages, or establish current collection-wide compliance.
Existing video-poster inventory is likewise not certified by this document.

During an authorized consolidation, update all public references and actual dimensions to the
single canonical WebP before retiring redundant public renditions. Keep source admission and
provenance intact. This policy does not authorize deletion or alteration of originals, local
source archives, historical proof packets, or existing builds; those remain protected.
