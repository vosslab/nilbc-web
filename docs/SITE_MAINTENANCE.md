# Update the club website

This guide is for the people who keep the public club website current. Most routine work is a
small edit in `data/` followed by local generation and a preview. Collection pages have generated
regions in tracked Markdown. Individual show pages have their own editable Markdown, with room
for the details and photos available for that event.

For Matchstick's speech bubbles, see [MATCHSTICK_SPEAKING_STYLE.md](MATCHSTICK_SPEAKING_STYLE.md).
For source formats and build recovery, see [FILE_FORMATS.md](FILE_FORMATS.md) and
[TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Choose the right file

| When you need to change | Edit | What the site updates |
| --- | --- | --- |
| A show, venue, or show statistics | [shows.yml](../data/shows.yml) and the show's Markdown | Listings and the individual show page |
| Visitor hours | The event's `hours` in [shows.yml](../data/shows.yml), then `generate_content.py --show-hours` | Listings and the individual show page |
| An individual show's story or photos | `site_src/shows/<event-id>/index.md` and its show folder | That show's page |
| Photos featured in the gallery | [show_media.yml](../data/show_media.yml) | Show gallery and homepage spotlight |
| A reusable venue exterior photo | [venue_photos.yml](../data/venue_photos.yml) and `site_src/assets/images/venues/` | Matching future or sparse show pages |
| Public albums featured in the gallery | The event's `pictures` in [shows.yml](../data/shows.yml) | Show gallery |
| A final display diagram | `data/show_layouts/<event-id>.yml` | Generated SVG and show-page display plan |
| Press coverage or social accounts | [news.yml](../data/news.yml) or [social.yml](../data/social.yml) | Press & coverage page and footer social links |
| A builder profile | [builder_profiles.yml](../data/builder_profiles.yml) | Builder profiles |
| An AFOL word or definition | [glossary.yml](../data/glossary.yml) | AFOL glossary |
| A regular public page | The matching file in [site_src](../site_src/) | Its published page |
| A venue address or location, library boundary, or town point | The matching file in [data/locations](../data/locations/) | Show venue boxes, library map, and nearby-show results |

## Generate collection pages locally

After editing a collection's YAML, generate its Markdown locally before previewing or publishing.
Use the Python environment from the setup section below.

```bash
source source_me.sh
python3 devel/generate_content.py
python3 devel/generate_content.py --check
```

This updates generated regions in the show gallery, Press & coverage, glossary, builder profiles,
and marked individual show photo, calendar, and venue-photo regions. It also syncs show page
visitor hours and updates [mkdocs_social.yml](../mkdocs_social.yml) for the Material social footer.
Review the generated files together with the YAML changes, then commit and push them. Keep authored
introductions and closing paragraphs outside the generated regions.

The next-show summary, Visit listings and calendar, past-show archive, and library map use the
current Chicago date during the site build. The daily Pages rebuild keeps those views current.

## Update a show

Give each show one entry in [shows.yml](../data/shows.yml) and one folder named
`YYYY-MM-short_name`, such as `2025-12-arlington_heights` or `2028-06-brickworld`. Use the
month the show opens to visitors. Use lowercase words separated by underscores in the short
name. For a library show, spell out the town, as in `mount_prospect`. For a named event or
landmark, use its familiar short name, as in `cantigny` or `morton_arboretum`. Add a branch
or event qualifier only when two separate shows would otherwise get the same ID.

Use quoted ISO dates such as `'2027-02-06'` for the first and last public days. For a typical
weekend, put Saturday in `start_date` and Sunday in `end_date`. When one show opens on two
or more separate weekends, keep one entry and use `date_ranges` in place of those fields.
List each public interval in order as a pair of dates, for example
`[['2003-08-15', '2003-08-17'], ['2003-08-23', '2003-08-24']]`. Use the host's public
dates for conventions.

Start by finding an event with a similar venue and length. Add or update the venue under
`venues:` before referring to it from `events:`. A venue normally includes its public name, city,
state, type, region, and verified public website or address when available. Match the region used
by other venues in the same municipality. These informal labels combine directional suburbs with
McHenry, Kane, and Kendall counties. Use Chicago for city venues, Northern Illinois for Rockford,
and Northwest Suburbs for Wheeling. For a venue outside Illinois, set `state` to its postal
abbreviation and default `region` to its full state name. Keep documented exceptions for border
towns. Use Nebraska for Council Bluffs and record its state as `IA`. Past shows appends the
state abbreviation in the Village column.

Create or edit `site_src/shows/<event-id>/index.md` for that event's public page. Use another show
page as a starting point and tailor its headings, photos, practical details, and story to the show.
When changing dates or venue facts, update both the catalog record and the event's page.
If the opening month changes, update the ID, page and image folders, media data, and links
together. The catalog keeps the official show, venue, and branch names.
The collection generator preserves authored prose on individual show pages.

Use `archive_name` on an event when its series has a stable Past shows label. Keep the
edition's original name in `name` and in the page's Markdown heading. The site uses the
archive label as the rendered heading and shows a distinct edition name below it. In both
places, use a spaced hyphen before a branch, campus, or place qualifier to give it its own line.

Use `series` only when a show belongs to a documented recurring run whose public navigation
identity differs from its `archive_name`, such as an annual event that temporarily changed venue
or title. Otherwise, show discovery uses `archive_name`. Use `holiday_builds: true` only when the
event has an evidenced seasonal display or build. It offers visitors the Holiday builds route and
does not follow automatically from a December date.

When linking to a venue from a show page, use the venue's official catalog name as the link text.

### What every show page needs

- Give the page one main heading that identifies the catalog show. Put the public dates and
  venue where a visitor can find them. Include the town and street address when recorded.
  A venue named in the heading needs no second introduction.
  Keep the evidence and reasoning for inferred venues in HTML comments in the page source.
- Use the same dates as the listing. A month-only listing such as **November 2028** stays
  month-only. For a members-only show, say whose members can attend.
- Generate published visitor hours from the catalog. Put host event pages and other external
  links in the bottom `External links` section.
  Give each show photo or diagram alt text that describes what it shows.

A sparse archive entry can stop there. When there is more to tell, choose headings that fit the
show and include its story, credited albums, or sourced display statistics. Check the tracked
Markdown against the catalog from the repo root:

```bash
source source_me.sh
python3 -m pytest -q tests/test_show_page_markdown.py
```

Each failing case names the event ID and the missing or conflicting detail. Check the club
record or host listing, then correct the page, the catalog, or both.

This example uses the existing Bensenville venue. Inclusion in `events:` means the show is approved
for publication. Use `month` when only the month is known; use exact date fields when the host has
published the days.

```yaml
- id: 2027-02-bensenville
  venue: bensenville_community_public_library
  start_date: '2027-02-06'
  end_date: '2027-02-07'
  host_url: https://bensenville.librarycalendar.com/event/northern-illinois-lego-train-club-display-6017
```

Every entry in `data/shows.yml` is approved for publication and the catalog has no status field.
Use `month: '2028-11'` when the days are unknown, or exact dates when the host has published them.
The public schedule uses one chronology grouped by month, with compact calendars for exact dates
and a members-only badge where applicable. Home features exact-date public shows; the ZIP finder
includes nearby shows with exact dates and shows membership requirements on each result. A month-only
entry has no calendar. The homepage treats a show as current through its final day in
America/Chicago. For members-only events, set
`visitor_access: members_only` and use `visitor_access_note` for eligibility and ticket details.

Add `name` only when the event needs a title different from its venue. Use `archive_name` when
Past shows needs a shorter name or a shared name for a recurring event. Include library branch,
campus, or building qualifiers in the show name when they identify the venue. Put a separate
municipality label in the venue record for the Village column.

Past shows uses these values for Event type:

- **Library Show** for a club display organized with a public library.
- **Club Show** for a standalone club display organized with another host venue.
- **Convention** for a LEGO, model railroad, or other hobby show run by another group.
- **Community Event** for a festival, fundraiser, or other outside event featuring a club display.

Library venues default to `Library Show`. Set `default_event_type` on a venue when its cataloged
shows share a recurring format. Set `event_type` on an individual event to classify it or override
the venue default. Leave the event type unset when the organizer or program is unclear.

Use `notes` for a short visitor-facing detail and a link to the source for any statistics.
Add `members_exhibiting` and `layout_style` when a club record, host report, or first-hand coverage
documents them. For a show without a layout SVG, use `track_feet` for a documented estimate and
attribute it on the show page. Past shows marks every length as approximate and displays a dash for
unrecorded statistics. Use `host_url`
for one event page, or `host_links` with `label` and `url` for separate
listings by day. Use `photos_url` and legacy `pictures` for albums that visitors can open
without signing in. Keep Facebook photo and album URLs in the private media records.

When `members_exhibiting` is absent, Past shows counts distinct names from the public layout's
`labels` and `exhibitors`. Add or correct names in the layout so the show page and archive use
the same credits.

Use `layout_style` for the track arrangement. The usual layout is `Double-track rectangular loop`.
Use `Linear with end loops` for a Wheaton-style linear exhibit, `Loop with a linear extension` for
an Aurora-style layout, and `Dual loops` for two distinct circuits. Two parallel tracks following
one route remain a double-track loop. Draw layout names from the exact show's drawing, photos, or
club recollection. Put scenery, yards, and room details in the individually authored show page.

The show-page generator and Past shows measure the closed running-track centerlines that draw
the layout SVG. This includes curves and each track's trip across a bridge. It leaves out open
yard tracks, sidings, and crossovers. The calculation uses 32 studs per 10-inch baseplate and
normally rounds to the nearest 10 feet. Keep private measurement evidence with the drawings.

The [show gallery](../site_src/shows/gallery.md) uses the show and media catalogs. To feature an
external album, add `gallery: true`, a `title`, and a `credit` to its `pictures` entry in
`shows.yml`. Add an optional
`description` when the album shows a particular build rather than the whole event.
Run the local collection generator to update the gallery, and add the album to the individual
show's Markdown when it belongs there too.

### Typical show update

When a host confirms visitor hours, edit the event's `hours` in [shows.yml](../data/shows.yml).
Use plain text for the public schedule. Run this to update just the hours on show pages:

```bash
source source_me.sh && python3 devel/generate_content.py --show-hours
```

Add `--check` to list stale pages without writing. If you remove `hours` from the catalog, the
next sync removes that page's Visitor hours paragraph. Preview the monthly chronology and the
individual show page. For a new event, verify the venue entry, add an approved item under
`events:`, and create its Markdown page. Check exact dates in the calendar, Home, and ZIP finder
when applicable.

Include events with a club display in the show listings. Set `listed_as_show: false` to keep a
standalone event page and its photos at the same address while omitting it from show listings and
show-to-show navigation.

Keep public contextual links in an individual show's authored Markdown outside generated marker
regions. The shared show navigation supplies dated, same-venue, documented-series, library-map,
and Holiday builds routes from catalog data. Link to another public page only when the show record,
its credited photos, or a named build supports that connection.

## Add photos and diagrams

Keep permanent local material outside Git in `LOCAL_ONLY/`. Use `temp/` or `_temp/` at the
repository root for review previews, browser captures, and other transient outputs.

For modeled track illustrations, follow [Render a LEGO baseplate](RENDER_LDRAW_MODELS.md).

Use [SOCIAL_IMAGE_CATALOG.md](SOCIAL_IMAGE_CATALOG.md) to find archived show photos,
see coverage gaps, and check which collections need source or reuse review.

Put every public image in its owner-specific folder. This keeps the image collection navigable as
the show history grows.

```text
site_src/assets/
  fonts/atkinson/
  images/
    brand/                         logo and mascot
    builders/                      photos sourced specifically for builder profiles
    club/                          club-wide images
    shows/
      <catalog-event-id>/
        photos/                    canonical WebP photographs
        layout.svg                 final display diagram
    venues/
      <venue-id>.webp              reusable exterior view of that exact venue
    standards/                     display standards photos and technical diagrams
```

Follow [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md): keep one canonical WebP per photograph,
at most 1600 pixels on its longest edge, without upscaling smaller originals. Reuse that file
for the grid, show-page or lead image, and native direct-image viewing; do not add a paired
`full_path` rendition. Existing legacy pairs require a separate consolidation, not a documentation edit.

Add ordered photos to [show_media.yml](../data/show_media.yml), keyed by the catalog event ID.
Put a wide photo of the actual display first. Include one `path` relative to `site_src/`, concise
`alt` text, and that WebP's actual pixel `width` and `height`. Add a scene-specific `caption` and
a short, verified `credit`. Record uploader details in YAML comments. Add an accessible public
gallery as `source_url` when available and keep Facebook links in the private media records.
Set `gallery: true` on one photo per show to feature it in the Show gallery.
The homepage spotlight rotates among those photos from completed public shows. A new selection
takes effect each Monday through the existing GitHub Pages builds.

For a photo shared through Flickr's Embed feature, use the provided image and link back to the
original Flickr photo or album. Give it a caption, photo credit, descriptive alt text, and
dimensions. Keep these figures in the individual show's Markdown.

For footage that identifies an exact show, add a `show-video` link around the YouTube preview
image and a visible play label. Credit the uploader in the caption and include a direct
YouTube link. Use [the Addison page](../site_src/shows/2016-10-addison/index.md)
as an example.
Apply [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md) to locally hosted poster stills where applicable.
Keep videos linked or YouTube-embedded, never downloaded or hosted, including private copies.

Keep show facts and lead media together in the intro. Put the show photo or video first; if neither
exists, use the matching venue exterior when available.

```markdown
# Example Public Library

<div class="show-intro" markdown="1">
<div class="show-intro__facts" markdown="1">

**October 10 - 11, 2027**

Exampleville

</div>
<div class="show-intro__media">

<!-- BEGIN GENERATED: show-photos -->
<!-- END GENERATED: show-photos -->

</div>
</div>
```

The calendar highlights exact dates in each recorded range. Keep editorial story text in Markdown.
After the intro and authored information, put the generated photo gallery before `## External
links`; include its region whenever the show has multiple photos. Put applicable photo-credit
regions under `## External links` at the page bottom. Run the local collection generator to check
image paths and metadata. Commit the Markdown, catalog, and images together.

The show template puts dates, visitor hours, the venue locator, and directions in a shared
infobox. Exact dates from the catalog also supply the expandable calendar. A month-only listing
keeps its recorded date wording. Leave the media wrapper empty when there is no suitable image.
On wide screens a lead image sits beside the infobox. Records without lead media use that space
for dates and venue details. Keep layout plans, member lists, galleries, and source links in
the article when records exist.

Run `source source_me.sh && python3 devel/generate_content.py` to fill generated regions.

Add the gallery region after the intro and authored information when a show has multiple photos.
The generator creates its content from the remaining images. Under `## External links`, include
the photo-credit region when the generator provides a credit or source link.

```markdown
<!-- BEGIN GENERATED: show-photo-gallery -->
<!-- END GENERATED: show-photo-gallery -->

## External links

<!-- BEGIN GENERATED: show-photo-credit -->
<!-- END GENERATED: show-photo-credit -->
```

```yaml
2027-10-exampleville:
  title: Example Public Library
  images:
    - path: assets/images/shows/2027-10-exampleville/photos/example_station.webp
      alt: A brick-built station beside a passenger train.
      caption: Station scene.
      gallery: true
      width: 640
      height: 480
```

### Match archived photos to shows

With ExifTool installed, run the date cataloger from the repository root.

```bash
source source_me.sh
python3 devel/catalog_image_dates.py
```

The default scan reads images under `LOCAL_ONLY/` and writes
`LOCAL_ONLY/catalog/image_dates.csv`.
Use `--root` and `--output` for a different source or report. The CSV records the capture
timestamp and its metadata tag when available, with separate creation dates and filename
hints. Keep the CSV with the private archives.

For social media downloads, use year and month folders with the post date in the filename.
Compare the post date with the show schedule to find candidates, then verify the photo's
association with the specific event. Look for a named on-site post, dated album membership, or
a distinctive scene independently matched to the event. Keep the post date, any capture-date
evidence, and the basis for the match in the private source notes. Label on-site setup in the
caption when included. Follow the [photo policy](PHOTO_IMAGE_POLICY.md#sources-rights-and-privacy)
for promotions, then screen for privacy and duplicates before export.

### Venue exterior photos

Use a venue exterior as a fallback on show pages that have no club photograph of the event.
When adding a club show photo, remove the `venue-photo` and `venue-photo-credit` regions
from that page.

Use a clear exterior of the building hosting the show. Check branch names, addresses, and
relocation dates before reusing a photo across years. Source photos can have any aspect ratio.
Crop the saved WebP to 16:10 while keeping the building visible. Store it as
`site_src/assets/images/venues/<venue-id>.webp` and add the matching venue ID to
[venue_photos.yml](../data/venue_photos.yml).

Search [Wikimedia Commons](https://commons.wikimedia.org/wiki/Special:MediaSearch) first, then
try [Openverse](https://openverse.org/) and [Flickr](https://www.flickr.com/creativecommons/).
Verify the photographer, date, and exact CC BY, CC BY-SA, or CC0 license on the original photo
page before downloading. See [VENUE_PHOTO_GAPS.md](VENUE_PHOTO_GAPS.md) for venues still missing
photos and leads from earlier searches.

```yaml
example_public_library:
  title: Example Public Library exterior
  alt: The brick-and-glass front entrance of Example Public Library in Exampleville, Illinois.
  year: 2026
  credit: Example Photographer
  source_url: https://example.org/photo
  license: CC BY 4.0
  license_url: https://creativecommons.org/licenses/by/4.0/
  width: 1600
  height: 1000
```

Use descriptive `alt` text and record the pixel dimensions of the saved WebP. The generated
caption identifies the building and year. Put the photographer credit, original photo source,
exact license, and crop or conversion details in the generated attribution under `## External
links`. Keep source and license URLs with every photo, including contributor-submitted photos.

```markdown
<!-- BEGIN GENERATED: venue-photo -->
<!-- END GENERATED: venue-photo -->
```

Place reusable venue-photo attribution in `## External links` at the page bottom:

```markdown
<!-- BEGIN GENERATED: venue-photo-credit -->
<!-- END GENERATED: venue-photo-credit -->
```

Keep private layout provenance in ignored local storage. Display plans stay secondary to visitor
information. Let the page reflow at full width without a right-side table of contents, and use
responsive image sizes that fit the content column.

### Layout diagrams

Use an LLM to read and interpret Roger Snow's verified latest layout, supplied as a PDF or image.
The LLM records that interpretation in `data/show_layouts/<event-id>.yml`. The renderer consumes
reviewed YAML, not source PDFs or images; no new format parser is needed. Rendering that YAML
with the same Brick Track Planner asset bundle produces the same site SVG.
The planner supplies track geometry, rails, ties, and the baseplate pattern. Refresh the
bundle when the planner changes. The export command uses the sibling `../brick-track-planner`
checkout by default.

```sh
node devel/export_planner_layout_assets.mjs
# Use this from an isolated or temporary checkout, or whenever it lives elsewhere.
node devel/export_planner_layout_assets.mjs --planner /path/to/brick-track-planner
```

For a new drawing, establish the latest supported source for the exact event from its actual
revision and surrounding context. Check explicit acceptance and conditional wording rather than
choosing by upload order or revision letter alone. A conditional proposal is not an adopted update.
When the operative choice is unresolved, retain the supported selected drawing with that limitation
rather than calling it final. Use the most recent
upload of the same established revision. Resolve unlettered updates from the source context and
use `revision: unlettered` only for a verified unlettered source. A later detail crop or unrelated
image does not replace the latest complete layout. Lack of a PDF is not lack of a layout.
A later regional correction can still change that layout: reconcile it with the whole view before
tracing, rather than ignoring the correction or treating its crop as the complete show.

See [SHOW_LAYOUT_GAPS.md](SHOW_LAYOUT_GAPS.md) for reviewed recovery limits and the evidence needed
for excluded shows. Photo coverage is tracked separately in
[VENUE_PHOTO_GAPS.md](VENUE_PHOTO_GAPS.md); a lead image does not supply a missing diagram.

Keep one latest logical layout per show. Its Modules and numbered Tables packing views can sit
side by side on one sheet or in separate attachments. Retain both necessary views of that same
layout; the packing view is not an earlier draft. Keep source filenames, upload metadata,
calibration images, source links, and uncertain interpretations in ignored local storage.
Keep raw drawings, Discord context, and member requests private. Publish reviewed geometry and
approved public names, without table identifiers, trailer inventory, contacts, or private logistics.

For PDFs, use Poppler to inspect text and the rendered drawing. `pdftotext -layout "$pdf" -` locates
names and dimensions. `pdftoppm -f 1 -l 1 -singlefile -r 200 -png "$pdf" "$work/page-1"`
renders page one for visual inspection. Set `pdf` to the selected file and `work` to a private
scratch directory. Inspect image sources at their original resolution. Inspect every sheet and
panel, zooming in on rotated captions, colored marks, and detached displays. Keep any retained
review images in WebP format.

Register each Modules and Tables panel separately to the same scale, origin, and orientation.
Do not trace a side-by-side source sheet as one enormous layout or count its panels as two exhibits.
Use a full baseplate or printed 10-inch grid for scale and match shared corners or dimensions to
check the alignment. Store coordinates in studs, with 32 studs for each nominal 10-inch baseplate.
Use Modules for builder/display boundaries and routes, and Tables for physical tabletop edges.
Numbered packing labels do not identify exhibitors. Record panel alignment in private
calibration notes.

A complete dimensioned footprint drawing can establish support and assignments together; it does
not need a separately titled Tables panel. If only the complete support perimeter is established,
use a continuous support envelope rather than inventing internal table seams. A YAML `tables`
entry is then a support footprint, not necessarily one manufactured table. Host-table use does
not establish the provider or subdivision of every individual support.

A red X on a table tells Roger that the exhibitor will bring it, so he can leave that table off
his packing list. Draw the entire tabletop with the usual baseplates. Keep its routes and member
credit, and omit the packing mark from the public SVG and show page.

Add a bridge only where the evidence shows a real opening in the tabletops and a deck that spans
it. Trace the supported deck extent and list the routes it carries. The full width of each main
route, including the ties, must lie on tabletops or on a deck assigned to that route. Use Brick
Track Planner S16 straights and 11.25-degree R104 or R120 sections where they fit the drawing.
Check the planner templates for known member modules before tracing a return by hand. For
example, Aurora uses the mirrored `r120-corner-return.ldr` on Scott's tables. Match both track
connections and keep the table outlines from Roger's drawing.
Trace the centerline where an exact part sequence would distort the source. Resolve any unclear
table or bridge geometry against the source before publishing the plan.

Roger sometimes draws optional curves inside a member's module to record what that builder can
bring. Follow each running line through the neighboring modules before tracing it. Include a
yard or siding where its track joins the layout. Leave unused curve options out of the SVG.
If the layout tests flag a detached route, check its endpoints against the drawing. Trace the
missing junction if the drawing shows one.

The two tables in this example leave a 32-stud gap. The bridge overlaps each table by 8 studs
and carries both routes.

```yaml
title: Example Library show layout
description: Two main routes join two display tables across a short bridge.
revision: A
tables:
  - [0, 0, 192, 128]
  - [224, 0, 192, 128]
routes:
  - id: north
    start: [24, 48, 0]
    segments:
      - {part: lego:rc-s16, count: 10, entry: a}
      - {trace: [[392, 48]]}
  - id: south
    points: [[24, 80], [392, 80]]
bridges:
  - routes: [north, south]
    deck: [184, 32, 48, 64]
displays:
  - {member: neil, areas: [[0, 0, 192, 128]]}
labels:
  - Neil
```

`tables` accepts either `[x, y, width, height]` rectangles or a polygon of `[x, y]` points.
Each route has an `id` and uses either a `start` plus `segments`, or a `points` centerline. A
catalog segment names its `part`, optional repeat `count`, and optional entry port. A `trace`
lists the centerline points that follow the preceding segment. A bridge names the route IDs
it carries and a rectangle or polygon `deck`.

Trace each builder's display boundary from the final Modules panel. A module can span several
tables, end halfway across one, or sit on a detached island. This example shows Mark's two
Northbrook displays in stud coordinates.

```yaml
displays:
  - {member: mark, areas: [[0, 0, 192, 192]]}
  - {member: mark, variant: 2, areas: [[192, 0, 192, 128]]}
labels:
  - Mark
  - {first_name: Mark, display: mark/2}
```

Use the same member key for both builds and a separate variant for each documented display.
Keep common infrastructure and areas with unknown ownership neutral. Color fills clip to actual
table surfaces. Compare any uncolored strip with the source drawing's module dimensions.
A transposed width and depth can leave a strip even when the label sits in the right place.
When correcting a measured boundary, also update the matching private footage assignment.

Use the builder's public name in `labels`. When the final drawing gives a distinguishing
initial, keep it. For example, `Scott H.` selects the display key `scott-h` and `Scott R.`
selects `scott-r`. A drawing that says only `Scott` can keep that credit. Use `Kevin K.` for
Roger's `Kevin 2.0` caption and `Kevin` for a caption that gives only his first name.
Python places the name on that member's table space, allowing it to straddle an edge
or use a nearby aisle on crowded maps.
The tables and bridges determine the crop. When a member also has a detached exhibit, select
the relevant entries in that display's `areas` list, counting from 1. For instance, Arlington's
main display uses `{first_name: Roger, areas: [1, 2], exhibit: White Castle}` and his island
uses `{first_name: Roger, areas: [3]}`.

For a confirmed Castle Collab island, trace each member's section all the way across its
60-inch depth. Read the names on both sides of Roger's drawing in order along the island.
A member can bring several modules. Use their total assigned space for the name and credit
each builder on that island with `exhibit: Castle Collab`. See the
[castle module standard](../site_src/castle.md).

#### Cross-check space requests

Space requests are only requests; Roger's selected diagrams govern the interpretation. Neither
certifies the installed arrangement. Use the private space-request companion as secondary
interpretation evidence, not as final assignments, physical table boundaries, or installed track
length.

- [ ] Match the exact event and year to the latest selected Modules and Tables views. A companion
  link to a draft does not make that draft the source to interpret.
- [ ] Compare requested widths and depths with printed module dimensions and YAML `displays` areas.
  Account for units, scale, rotation, flexible sizes, and allowed shrinking. Use audience-facing
  handedness rather than screenshot directions. Keep display areas separate from physical tables:
  one display can span several tables, and several displays can share one.
- [ ] Check required versus optional curves, curve handedness, bridge-side restrictions, front
  setbacks, and permitted standalone placement. Optional curves do not establish a running route.
- [ ] Keep rolling-stock-only, yard-space, and track-supply requests separate from display area
  and exhibitor counts. Roger adds his own section directly to the drawing; its absence from a
  request summary is not an omitted module. Do not derive track footage from requested areas.
- [ ] Expect Castle Collab to be absent from requests: it does not submit space requests. This is
  not a missing-module or request defect. Draw its final assigned geometry and credits from Roger's
  diagram, not from forms.
- [ ] Use anonymous summaries only for show-level plausibility checks. Identifying a person's
  request requires an explicit, authorized underlying record. Do not infer identities from unique
  dimensions, counts, or entry order.
- [ ] Record meaningful comparisons privately with the request evidence, latest source panel or
  YAML field, finding, and action. Classify each as consistent, a documented planning change,
  an interpretation corrected, or unresolved; do not invent a reason for a difference.
- [ ] Correct demonstrated drawing-to-YAML errors and regenerate. When the drawing differs from
  a request, preserve the drawing and note the difference privately. Investigate unclear geometry
  rather than making the map agree with a form. Missing or inaccessible requests do not block an
  otherwise well-supported interpretation.

#### Retain latest layout sources

After selection and [independent visual review](#render-and-review-diagrams), complete this
selected-source cleanup checkpoint:

- [ ] Verify each selected source opens, has its correct source record, and supplies the necessary
  views. Resolve any newer-source conflict before removing its predecessor.
- [ ] Make an exact allowlist of superseded working sources under
  `LOCAL_ONLY/layouts/Roger-Snow/`. Remove only confirmed superseded copies. Retain one latest
  logical layout per show, including both necessary views; do not make another draft backup or
  retain a draft chronology.
- [ ] Update the retained source index, review notes, and obsolete companion source links. Preserve
  useful request summaries, their requested values, and their original precision. Keep private
  member assignments and rosters linked to their selected PDF sources.
- [ ] Leave unrelated photo originals and independent external PDF/image archives untouched.

The private member-footage report still accepts PDF assignment sources only. Image-derived public
layouts can be published without new private assignments and remain `not reviewed` in that report.
Keep this separate from the PDF-or-image public drawing workflow; do not rename an image to PDF
or wrap it in a PDF to bypass the report's source requirement.

### Resolve layout source gaps

| Finding | Next action |
| --- | --- |
| Physical support or a bridge perimeter is unclear | Establish the affected tabletop, bank, and deck boundaries before publishing. A complete dimensioned footprint can suffice without a Tables heading; module grids and requested footprints are not physical table edges. |
| A Tables drawing is from another year | Find the current event's view; a recent repost or the same room does not make the older drawing current. |
| A drawing shows an exhibit-only arrangement, such as Nebraska Brick Days | Use source-backed table/display footprints with explicit `routes: []` in the existing layout YAML. Generate the SVG and page through the same pipeline; omit the Main track legend and any unsupported planned-track estimate. Keep unknown support subdivisions/providers unclaimed. This is agent-owned work, not a missing-rail or human-approval gate. |

Keep unresolved assignments neutral and retain diagram-supported detached exhibits. Record only
public event IDs, review status, and next steps in the gap list; keep source records private.
For show-content recovery, independent agent assessment and automated checks decide admission.
Exclude a source with a concrete reason when evidence, access, or rights is insufficient; finish
the batch with that exclusion rather than adding a human-interaction dependency. Do not invent
geometry, presume reuse rights, or bypass authorization to fill a gap.

### Change the baseplate palette

Set `default` in [show_layout_palettes.yml](../data/show_layout_palettes.yml), then run
`source source_me.sh && python3 devel/generate_content.py --show-layout` to update every show.

- `lego` uses the RGB values for Blue, Dark Blue, Green, Bright Green, White, and Light Bluish
  Gray from the [Rebrickable color guide](https://rebrickable.com/colors/). Each show alternates
  blue, green, and neutral across touching displays. The generator tries corner contacts as well
  as shared edges. If a map needs a fourth color, it can use the second shade of a family.
- `rainbow` uses the Light column of [COLOR_PALETTE.md](COLOR_PALETTE.md) and separates
  touching displays that prefer the same swatch.
- `roger` uses the member grid colors from Roger's final drawings. For a drawing-specific
  exception, set `roger_color` on the display to a quoted six-digit hex or `uncolored`.

Add new member and variant keys to the palette file. This command writes a standalone SVG
for each scheme so you can compare them locally.

```sh
source source_me.sh && python3 devel/generate_content.py --show-layout 2026-10-northbrook \
  --preview-palettes temp/palette_previews
```

### Render and review diagrams

The generator rotates a taller plan clockwise so its longest dimension is horizontal. Write the
public description without screen directions such as left, right, upper, or lower.

Run the Python 3.12 generator after adding or changing a source:

```sh
source source_me.sh && python3 devel/generate_content.py --show-layout <event-id>
source source_me.sh && python3 devel/generate_content.py --check
```

The first command writes the SVG and the marked `show-layout` region in the matching show page.
The diagram links to a 1,440-pixel-wide SVG for closer inspection. Under "Members with a display,"
the page lists builders alphabetically and credits each once, including exhibit-only contributors.
Describe what visitors could see in the "Show layout" section. The Markdown comment preserves the drawing credit,
revision, and original area labels. The SVG also carries the credit in its metadata.
The second reports every stale generated layout and collection file. Add the marker pair to a new
show page before generation:

```markdown
<!-- BEGIN GENERATED: show-layout -->
<!-- END GENERATED: show-layout -->
```

After the generator passes its track support check, have a second LLM independently read the
selected PDF or image source, using both Modules/Tables views when needed or the complete
dimensioned footprint, and compare it with the full-size SVG and show-page credits. Follow each
loop through its turns and bridges, check full
tabletops including red-X tables, and match each named module or detached exhibit to its credit.
Recheck corrections or unexplained request differences against the latest drawing. Request
agreement alone does not prove that the drawing was read correctly. A supported route can
still be the wrong route, and an omitted island can pass every geometry check. Resolve
discrepancies against the drawing, correct the YAML, regenerate, and compare again. Keep any
attribution the source leaves unclear in the private review notes.
Open the built page at phone and desktop widths and check that the tables, routes, deck, baseplates,
and labels remain legible. Omit doubtful builder labels. Use the selected drawing for the planned
arrangement. The generator adds its rounded main-track estimate beside the map. Use show photos
or reports for installed details.

Keep source acceptance separate from integrated site verification. A source-to-render review
accepts the supported interpretation; global generation, tests/build, built-page desktop/phone
checks, and output privacy checks establish the integrated local result. Record each executed
result and any unpassed scope without treating missing current-source coverage as an approval wait.

### Measure each member's mainline

For the club's footage records, use the final drawing as the displayed arrangement. Read the
**Modules** panel for every assignment, including detached islands and collaborations. A name on
the **Tables** panel can identify the table's owner. Keep the spelling and initials that distinguish
members. Record a joint assignment together when the drawing gives no individual split.

Keep one private file at `LOCAL_ONLY/layouts/members/assignments/<event-id>.yml`. Record the
`revision`, the PDF `source` relative to `LOCAL_ONLY/layouts/Roger-Snow/`, and a `members`
mapping. Each entry has `areas` in the same stud coordinates as the layout YAML. For example,
`Alex: {areas: [[128, 0, 192, 128]]}` describes a 60-by-40-inch module. Polygons work for angled
tables. Follow printed module boundaries even where they bisect a table. When someone builds
two distinct displays, keep one member entry and use a `displays` mapping from each display's
name to its list of areas. A shared show can select the club's closed `routes` by ID.

Credit each exhibitor, including people on detached islands. Set `exhibit: Castle Collab`
when the collaboration credit is confirmed. The report prints the exhibit beside any mainline
footage and leaves footage blank for exhibit-only entries. A labeled island footprint alone
establishes an island display. Use a specific build title when the drawing or a participant
identifies it. Mark an unclear track assignment `status: unresolved` and explain it in `note`.
For a household identified only by surname, record the group privately with `public_name: null`
and an explanatory note. An ordinary verified first name belongs on the public diagram whether
that member contributed track or an exhibit. Public label entries can include a confirmed
`exhibit` to credit the collaboration on the show page. When a separate exhibit sits outside
the diagram, list its contributors in the public layout's `exhibitors` section using
`{first_name: Alex, exhibit: Castle Collab}`. This adds a page credit without a map pin.

Have the reviewing LLM transcribe the final PDF roster, including freestanding displays and text outside
the table outlines. Save the selected PDF's relative `source` path and independent `members` list in
`LOCAL_ONLY/layouts/members/pdf_rosters.yml`. Record original captions, shared identities, and
exclusions there when they need explanation. The report compares this list with the assignments.
Set `public_name: Scott H.`, for example, to require that exact public credit. For namesakes,
match each credit to its own display wherever the final drawing identifies the builder.

Run `source source_me.sh && python3 devel/member_track.py` to regenerate `member_footage.csv`
and `show_totals.csv` under `LOCAL_ONLY/layouts/members/`. The report measures each closed running
line through each member's area, including the actual path around a curve. A double-track
straight contributes twice its length. The show total includes shared bridge gaps and unassigned
track. Yards and sidings are outside this tally. The drawing scale is 32 studs per 10 inches.
Footage is an estimate, rounded to tenths of a foot for the report.
Keep the assignment files with the club's PDF archive when backing up the ledger.

## Update coverage and terms

Add one entry per article, television segment, or local guide to [news.yml](../data/news.yml).
Use `article`, `television`, or `guide` for `kind`. Provide an outlet, title, and direct public
URL. Add a brief summary when the original report supports it. If the article text is unavailable,
the card can use the linked show record's venue and dates. Include a quoted publication date when known. Use `show`
with the catalog ID for a story about a specific event. For a guide, a builder profile, or a story
without a confirmed event, use `related` with a `path` relative to `site_src/` and a link
`label` that describes the connection. The path can include a heading anchor. The site groups
cards by type and lists dated coverage newest first.

```yaml
- kind: television
  outlet: Example News
  title: A visit to the club's LEGO train display
  url: https://example.org/local-news/lego-trains
  date: '2025-03-24'
  summary: A news team visits the club's March display at St. Charles Public Library.
  show: 2025-03-st_charles
```

Update [social.yml](../data/social.yml) to change the display order, `name`, or `url` of a club
account. Update [glossary.yml](../data/glossary.yml) to add a term under its existing section.
Each term has a `term` and a plain-language `definition`. Use a short show-related example when it
helps a new visitor understand the word. Definitions support ordinary relative Markdown links when
an exact public example or planning guide helps a reader continue. Keep published term names stable
so links still work.

For [Builder profiles](../site_src/builds/builder-profiles/index.md), update
[builder_profiles.yml](../data/builder_profiles.yml). Keep the original credited name and date,
write a short summary in your own words, and link to the original post. Summaries support ordinary
relative Markdown links when the builder's account or credited image supports a specific route to a
public build, show, historical record, or display guide. For an image
you can attribute and reuse, add a `photo` with its `path` relative to `site_src/`, actual `width`
and `height`, `alt`, `caption`, and `credit`. Include the original photo's `source_url` and its
`license` and `license_url` when applicable. Reuse a photo's existing site path or put a new
photo in `assets/images/builders/`, named for the profile ID. Profiles with photos appear first.
Run the collection generator to update the page. Store source transcriptions and editorial notes
in ignored local storage.

## Edit public prose

Public pages live under [site_src](../site_src/). Open the page that matches the route in the site
navigation, change the Markdown or front matter, and preview it. Write for a visitor who is new to
the club. Keep dates, prices, accessibility details, and contact information tied to a verified
source. Link to the show record or host page when information is specific to one event.

Theme pages under [site_src/builds](../site_src/builds/) are compact photo collections. Reuse a
credited local show image at its existing path, link its image and show heading to the source show,
keep accurate alt text and public credit, and use `breadcrumb_parent: builds/index.md` to return
readers to Worlds we build.

Keep club content and downloads on this site. Use the Board's published
[niltc-bylaws-v2.0.docx](../site_src/members/downloads/niltc-bylaws-v2.0.docx) for eligibility and
the application process. When the Board publishes a revision, keep its DOCX format and update
the download links from [Join](../site_src/join/index.md) and
[Member resources](../site_src/members/index.md). Confirm any changes to dues with the Board.
Edit the public [display standards](../site_src/standards/index.md) as club practices change.

## Maintain map and ZIP data

The venue record in [shows.yml](../data/shows.yml) identifies the host and its city. Add a Census
place point to [municipalities.yml](../data/locations/municipalities.yml) when the town is new.
The map draws a library appearance after its final public day. Set `include_on_library_map: true`
on a public library show to list it in the map and directory before the show ends.

Put a verified venue address, coordinates, and source in
[venue_locations.yml](../data/locations/venue_locations.yml). Coordinates are `[latitude,
longitude]`. Show pages use the same venue record for the mini map and Google Maps directions.
The ZIP finder measures distances to those points, and the library map uses them for building pins.
When the show venue is known only by town, set its `city` and `state` in the catalog.
The box labels the pin as a town center when the town is on the map. Keep the
historic address for an older show if a venue has moved, and use a town pin when the branch is
uncertain.

Show venue cards use the Chicagoland map for nearby venues and the Midwest map for points
outside that frame. The Midwest map uses the same longitude/latitude projection for the state
outlines and venue pins. [midwest_states.json](../data/locations/midwest_states.json) retains
the 12 Midwest states' rings from the Census 2025 1:20,000,000 KML, rounded to four decimal
places, with separate points for the state labels. The build serves both map assets locally.
[Census cartographic boundary files](https://www.census.gov/geographies/mapping-files/time-series/geo/carto-boundary.2025.html)

In [library_service_areas.json](../data/locations/library_service_areas.json), each service
area lists matching catalog venue IDs in `venues`. Match the library operator rather than
the town name. The map colors districts with listed shows by the venue's archive region.
Pins link to town or branch entries in the separate Library show directory. The boundary snapshot
is a simplified rendering of the [Illinois Broadband Office and Connected Nation's Library Districts layer](https://www.arcgis.com/home/item.html?id=675906ae06b5460296154760b7fb1367),
which requires attribution and disclosure of the derived change. The Nov. 28, 2026 snapshot
keeps shapes intersecting the original map frame, simplified at 0.001 degrees in WGS84.
The coverage map draws districts represented by library show records over paler regional fills. McHenry, Kane, and
Kendall follow the county outlines. The suburban regions approximate the territories nearest
the archive's venue points. The map uses the city outline for Chicago.

The renderer grows and shrinks each host shape in SVG viewBox units to close narrow gaps, fills
small enclosed pockets, and simplifies the remaining outlines. On refresh, keep the ring winding
and reviewed `venues` joins. The Johnsburg Public Library District was added from the same source
for the expanded northern frame. The rectangular map reaches the Wisconsin line on the north,
the westernmost boundary of Kane and Kendall counties on the west, Cook County on the east,
and just below Joliet and southern Kendall County on the south.
[Boundary source layer](https://services.arcgis.com/R0IGaIgf2sox9aCY/ArcGIS/rest/services/IL_Boundary_Layers/FeatureServer/11)
[Joliet city boundary source](https://services2.arcgis.com/RMSabPClYIvVQ6Si/arcgis/rest/services/PlanningPublic/FeatureServer)

The directory uses the same library show records as the map. Each card shows up to four recent
dates. Earlier dates open in a native disclosure. Geneva's shared pin opens
the town entry with separate cards for the James Street and Seventh Street buildings.

For ZIP search, use the host's official map or look up the host address in the
[Census Geocoder](https://geocoding.geo.census.gov/geocoder/). Add the verified point to
[venue_locations.yml](../data/locations/venue_locations.yml). The full schedule includes shows
whose distances are unavailable.

The checked-in [zip_centroids.csv](../data/locations/zip_centroids.csv) comes from Census
Gazetteer ZCTAs. To refresh it, export `GEOID`, `INTPTLAT`, and `INTPTLONG` as `zip,lat,lon` while
preserving five-digit ZIP strings. The [chicagoland_counties.json](../data/locations/chicagoland_counties.json)
file contains the exterior rings for Cook, DuPage, Kane, Kendall, Lake, McHenry, and Will counties.
[Census ZIP data](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2026.html) &middot;
[Census county outlines](https://www2.census.gov/geo/tiger/GENZ2025/kml/cb_2025_us_county_500k.zip)

The [local map geometry](../data/locations/chicagoland_context.json) supplies
Lake Michigan, the highway lines, and the Chicago label position. Boundary geometry uses
longitude, latitude pairs. Town and branch points use latitude, longitude.
Keep the simplified geometry in the repository so previews and Pages builds can draw
the map offline. The lake follows the western and southern shore of Lake Michigan from the
Natural Earth 1:10 million lakes layer. [Census incorporated places](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4) &middot;
[Natural Earth lakes](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/) &middot;
[Census interstates](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/0)

I-290 and I-355 use simplified Census interstate geometry. The map uses simplified CMAP
geometry for the Illinois Route 53 freeway from I-90 near Schaumburg to Lake Cook Road.
[CMAP major roads](https://services5.arcgis.com/LcMXE3TFhi1BSaCY/arcgis/rest/services/IRIS_Major_Roads/FeatureServer)
[IDOT Route 53 location map](https://apps.dot.illinois.gov/eplan/DESENV/042426/013-62Y34/PLANS/PL-62Y34-013.pdf#page=10)

## Preview and check changes

With MkDocs and Material installed for the local Python, use the repository preview script. It
rebuilds the same `dist/` artifact that GitHub Pages publishes.

```bash
source source_me.sh
PORT=8123 ./run_web_server.sh
```

Open `http://localhost:8123/` while the server is running. Review the page affected by
your change and the home page for a show update. Stop the server with `Ctrl+C` when finished.
Use `python3 -m mkdocs serve` when a live rebuild while editing is more convenient.

For a fresh environment, install `pip_requirements.txt` and `pip_requirements-dev.txt` with
`python3 -m pip install -r pip_requirements.txt -r pip_requirements-dev.txt`. Before publishing
a larger content update, run the local checks that match the change.

```bash
source source_me.sh
python3 -m mkdocs build --strict
python3 -m pytest tests/
./check_codebase.sh
```

Run `./run_playwright_tests.sh --build` when a browser-facing feature or layout changes. Install
its dependencies with `npm install` and `npx playwright install chromium` when needed.

Before editing browser-facing HTML, CSS, or JavaScript, search Modern Web Guidance for the
interaction and retrieve the guide that matches. Recent examples are semantic press and
library cards, the directory's native date disclosure, and keyboard navigation from map
pins. Verify the rendered behavior with Playwright.
[WEB_STYLE.md](WEB_STYLE.md) and [PLAYWRIGHT_USAGE.md](PLAYWRIGHT_USAGE.md)

### Check external links

Build the site, then run the Python checker against its rendered pages.

```bash
source source_me.sh
python3 -m mkdocs build --strict
python3 devel/check_external_links.py
```

The checker groups outbound HTTP and HTTPS links by URL and lists the pages that use any link
it could not verify. It checks missing-page headings as well as HTTP status codes. For broken
links, it looks up a Wayback Machine capture and tries to open the replay before suggesting it.
Review the captured content and update the link in its Markdown, data file, or template.
The checker exits with status 1 if any links are broken or unverified. Hosts that block or
throttle the checker may need a browser check. URL fragments are preserved in suggested links.

To check one or more URLs directly, run `python3 devel/check_external_links.py --url URL` and
repeat `--url` for each additional link.

## Refresh the website screenshots

Follow [SCREENSHOTS.md](SCREENSHOTS.md) to refresh the affected views after a design change.
The README and screenshot collection share the homepage image.

## Publish to GitHub Pages

The installed [Pages workflow](../.github/workflows/deploy-pages.yml) builds, uploads, and deploys
the site on pushes to `main` when GitHub Actions is the repository's Pages source. Run the
detailed quality checks locally. See [GitHub Pages setup](GITHUB_PAGES_STYLE.md) for the manual
setup steps.

After deployment, open [the live site](https://vosslab.github.io/nilbc-web/) and confirm the
changed public page. The workflow also runs on a daily Chicago-time schedule and supports manual
dispatch. Review the upstream migration path before Material for MkDocs maintenance ends on
May 5, 2027. [Material maintenance notice](https://squidfunk.github.io/mkdocs-material/)
