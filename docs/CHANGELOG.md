## 2026-12-14

### Additions and New Features

- Color the Region column in Past Shows using the map palette and distinct fills for shows
  outside Chicagoland.
- Illustrate the Castle Collab road and axle connections with a render of an editable LDraw model.
- Open show photos in a full-browser viewer with looping photo navigation and a download link.
- Add calendar downloads to upcoming show cards and iCalendar and Google Calendar links to show details.
- Add matching five-button navigation rows above and below show pages for browsing by date or venue.
- Give each upcoming show an equal-size, region-tinted card with a compact calendar, venue map,
  linked address, and visitor hours. Use the library map palette on individual show maps.
- Give the ZIP-code show finder its own page and link to it from Home and Visit.
- Add a read-only Discord image downloader that takes a channel ID and saves original
  attachments from posts strictly after a Central calendar date.
- Add an hours-only mode to the content generator. Edit `data/shows.yml` to add, change,
  or remove visitor hours on individual show pages without regenerating other content.
- Catalog loose images in `LOCAL_ONLY/` by SHA-256 and preserve every archive path.
  Save both local model captions, OCR, and image details in a resumable SQLite cache
  and a searchable JSON Lines export.
- Let the image catalog runner caption a single archive folder and publish the full catalog.

### Fixes and Maintenance

- Keep Roger Snow's layout plan as the single diagram for the September 2025 Barrington show.
- Use the embedded preview of a damaged JPEG for both captions and OCR when available.
  Record the preview size and decoding error in the image catalog.
- Make sideways scrolling easier to discover in the Past Shows table and align the counts and
  track lengths for comparison.
- Improve keyboard, touch, and speech access with native navigation drawer dismissal, spoken
  show labels that include the visible text, larger breadcrumb links, and a text list for map pins.
- Move a placed brick without dragging and copy a membership inquiry for webmail without
  retyping the form. Restore readable dark-mode links on the Matchstick instructions page.
- Separate neighboring regions by hue in both map themes. Use violet for South Suburbs
  beside coral Near West Suburbs, and give Chicago a darker fill and a distinct city-limit outline.
- Remove the Naperville orientation label from the map.
- Follow I-294 and the Niles and Park Ridge boundaries in Cook County to place both towns
  in Northwest Suburbs on the Library Map and venue maps.
- Document northern municipalities' regional names and the map shading, and use Northwest
  Suburbs for Niles venues.
- Extend Northwest Suburbs to Wisconsin and use the US 45, Lake Cook Road, and I-294
  landmarks to divide the North and Northwest map fills.
- Draw suburban map regions from reference towns so the North and Northwest fills reflect local
  geography even where the club has few show records.
- Give Near West and Far West suburbs distinct colors on maps and show cards.
- Enlarge and shorten compact-map county labels and reduce the venue pin size on show pages.
- Keep the Explore shows ribbon available on the ZIP finder.
- Place full-proportion venue maps beside upcoming show details and link them to the show page.
- Show morning, afternoon, and evening visitor periods on show cards, details, and calendar exports.
- Clarify the opening prompt on the membership inquiry form.
- Reduce spacing above page content and add Font Awesome icons alongside the compact Explore
  shows links.
- Start the ZIP finder with an empty search and show matches in the same cards used on Visit.
- Tighten upcoming show cards with full-width linked addresses, larger region labels, and a red
  iCalendar icon with a tooltip. Shorten the Morton Arboretum admission note.
- Match compact venue maps to the library map's county frame. Enlarge the pins, add outer county
  labels, and move the Chicago label toward the lake.
- Show calendars directly on show pages and display destination names and months in both
  show navigation rows.
- Split the maintenance guide, library directory, and show archive styles into smaller files.
- Validate published Matchstick instruction images and regenerate press listings from the catalog.
- Clear codebase checks by writing PDF tool messages to the CLI streams, using an explicit archive
  date comparator in Playwright, and applying the configured formatter.
- Apply the repository code style to the archive caption runner.
- Add April 3-4, 2027 visitor hours for the Huntley Area Public Library show.
- Record that Hermes runs and verifies routine website maintenance.
- Add confirmed visitor hours for Bensenville, Elk Grove Village, Joliet, Streamwood,
  Arlington Heights, and Schaumburg to Visit and the individual show pages. Include Friday in
  the Schaumburg show and extend the 2028 Morton Arboretum exhibit to March 12.
  Leave unconfirmed hours blank.
- Consolidate the private photo archive into one browsable copy per photo. Sort confirmed
  matches by source, then by show. Group unresolved photos by source and known dates. Record
  original source identifiers and show evidence in the photo manifest. Recover 22 originals for the 2002 TCA
  Convention from the restored working snapshot.
- Remove the old build and review checkpoint archive from the active local photo workspace.
- Document the scope of the NILTC photo collection, source-first filing, and checks for duplicate
  downloads within a source and across sources.
- File 97 existing Discord photos under their shows using the saved batch associations and exact hashes.
- Preserve Facebook and Instagram post dates as hash-linked source records. File five Instagram
  show flyers using the dates and venues printed on the artwork.
- Consolidate verified Discord download copies into the photo archive and keep their receipts together.
- Check new download folders against the canonical photo archive and against other files in the pull.
- Run archive caption models in separate processes and keep progress for each model by image hash.
- Retry archive caption writes when file sync replaces the SQLite progress database mid-run.
- Use direct private catalog, layout, and reference folders. Keep audits and temporary reviews
  in the repository scratch area. Link published website photos to source hashes in the photo manifest.

## 2026-12-13

### Behavior or Interface Changes

- Add a tightly cropped Matchstick animation to the homepage with a stop button and a static
  default for reduced-motion visitors.
- Double the Matchstick idle loop to 12 seconds and give the wings a wider, quicker flap.

## 2026-12-12

### Behavior or Interface Changes

- Add a six-second Matchstick idle loop. The head, horns, wings, and arms move at their
  attachment points as the body turns gently from side to side.

- Follow the flat Studio model's 60 authored steps in the falling-brick animation. Show all
  151 bricks in 38.75 seconds, with two full turns to reveal the rear placements. Render the
  MP4 at 60 fps and the WebP at 24 fps. Link the illustrated instructions to the falling-brick player.
- Retire the earlier booklet animation from the site and direct its renderer to local preview storage.
- Relight Matchstick's rotating model with broad area lights and a shadowless fill.
  Use denser cheek geometry, smooth curved highlights, and tone-map the 16-bit frames
  before scaling the animation for the web.
- Add a chest-up "WE WANT YOU" Matchstick poster to the dedicated membership inquiry form page.
- Split the club's 4x PNG exports into 42 individually linkable Matchstick building steps.
  Group the guide into five named assemblies with jump links and step ranges.
  Add a POV-Ray turntable with a stop control and a nine-second rotation.
  Mirror the original Matchstick artwork in the speech bubbles so he faces the text.
  Show the ninth pose from the original turntable on the mascot page until a visitor starts rotation.
  Keep the editable Studio source local.
- Add a Matchstick mascot page with building instructions, parts inventory, printable artwork,
  and club logos. Link his speech bubbles to the page and outline them in both color schemes.

- Animate the library drawer so the front card tips forward on Next and rises back on Previous.
  Reduced-motion navigation changes cards immediately.

- Give individual shows a responsive facts and venue infobox, an expandable calendar for dated
  events, and a wider column for photos and layout plans. Restyle venue locator maps to match
  the library atlas.

- Move the membership email form to its own page at `/join/inquiry/`, linked from Join and FAQ.

- Add wrapped navigation ribbons throughout Shows and Display standards, including individual shows
  and Castle Collab. Use a rounded current-page pill across those sections and Builds.

- Replace the low-resolution double-track image with a tightly framed, near-overhead 2352 x 2301 render
  of a downloadable LDraw model. Softer shadows and brighter ambient light reveal the ballast studs.
  Explain the shared
  train-layout track responsibility, first-show support, and typical remaining display depth.
- Remove unverified promises about membership invitations, meeting locations, and current dues.
  The Join and FAQ pages now limit their process claims to the published bylaws and direct visitors
  to contact the club for current procedures and amounts.
- Add a membership inquiry form that prepares a complete email for the published club mailbox.
- Include northwestern Indiana in the club's public member area and explain the shared-layout track expectation.
- Add the set-draft listing and credited 2004 meeting photograph to About.
- Add a swipeable 3D card drawer above the complete library show directory. Each preview
  opens its branch record with directions and show dates.
- Feature ten visitor destinations on the homepage in four groups, with a separate FAQ link.
- Add contextual routes to the library directory, Brick table, press coverage, and other
  featured pages from public content.
- Lay out the Builds overview as a responsive photo grid and feature seasonal displays.
- Crop the library show map from the Wisconsin line to southern Kendall County and Joliet,
  with the Kane and Kendall western county lines and Cook County's eastern edge. Tint land without a recorded
  show and smooth host district gaps and outlines.
- Size road shields, place labels, and library dots for the tighter crop.
- Show Illinois Route 53 only along its freeway segment from I-90 to Lake Cook Road.
- Tint the areas around recorded districts with paler versions of their archive region colors
  and add the Johnsburg district from the boundary source.
- Give library pins a styled name label on hover or keyboard focus. Place major city labels
  clear of the pins and road shields, and stack Lake Michigan on two lines.

### Fixes and Maintenance

- Document how to reproduce the double-straight baseplate render and use its camera and lighting
  for other LDraw assemblies in [Render a LEGO baseplate](RENDER_LDRAW_MODELS.md).

- [Review the last 24 hours of public copy](SHOW_PROSE_REVIEW.md#december-12-public-page-audit).
  Remove unsupported connections between exhibits. Keep verified reporting on press cards and
  use club-catalog dates and venues where the article text could not be confirmed.
- Describe the library map as show records, so the featured scheduled library show is not presented as a past host.
  Say which directory cards have an address or directions link, since older records do not always identify a branch.
- Record the [club feedback review](CLUB_FEEDBACK_REVIEW.md) and [show prose review](SHOW_PROSE_REVIEW.md). Remove repeated display copy from four show pages and the redundant Member Resources aside.
- Review the newly added build-theme prose against its linked show records. Remove the unsupported
  Warrenville continuity claim and restore the front-edge wording for shared track.
- Match the builder profile catalog to the published theme links so regeneration preserves them.
- Remove the members-only Flickr group from the show gallery, press page, and site footer.

## 2026-12-11

### Additions and New Features

- Add an experimental brick table under Builds. Stack twenty green 2x4 bricks across
  twenty-one positions with one-stud spacing. Drag placed bricks to move them, and undo a move
  to restore the build. The numbered placement controls work without JavaScript.
- Add evidence-backed paths among Builder profiles, glossary terms, collaborative standards,
  visitor guidance, club history, and photographed builds.
- Add a Holiday builds collection that follows winter scenes and seasonal displays through the
  show archive.
- Add a public Castle builds route for visitors. Keep the Castle Collab page focused on member
  module requirements and show planning.
- Add a shared theme ribbon to every Builds page, with a folder tab for the current theme and
  links to all the other themes. The Brick table puts the ribbon below the play area.
- Add compact themed photo collections that reuse credited show images and return readers to
  their source shows.

### Behavior or Interface Changes

- Style the library directory as matching manila catalog cards with punched holes and
  stamped show dates. Open Earlier dates on a card to see the rest of its show history.
- Add I-290, I-355, and Illinois Route 53 to the library show map, and make the interstate
  shields smaller.
- Widen the library show map to show more of Chicagoland, simplify district lines at display
  scale, and add a shoreline and ripples to Lake Michigan. Shade districts without a recorded
  show in gray so the gaps in coverage are easier to see.
- Put Glenside Library on the map for its December show and use a single Geneva Public
  Library pin for the James Street and Seventh Street buildings.
- Give each press story a summary card with a link to the show or related club material and a
  separate link to the original coverage.
- Link the club name in the site header to the homepage.
- Give the library show map an atlas-style interstate layer, quieter boundaries, and a Lake
  Michigan gradient. Color host districts by archive region and link pins to the standalone
  Library show directory, where each branch has a card with directions and show history.
- Mark links to external websites with the Font Awesome external-link icon and an accessible
  description. Video posters show the marker when they link out to YouTube.
- Add generated show-page routes for the nearest earlier and later events at the same venue and
  in the same documented series. Keep the existing date sequence alongside those choices.
- Add named next steps from a build, a builder, or a display requirement into the related public
  example or planning guidance.
- Link eight shows directly to the two build themes they feature. Give the Brick table and
  What Will You Make? three destinations in their content and link member guidance to theme pages.

### Fixes and Maintenance

- Refresh the README and site handbooks, document the library map build failure, and recapture
  the public site, including the library catalog, press cards, and mobile build themes.
- Keep the library map build working when a road has geometry but no shield position yet.
- Rotate the changelog and preserve complete day blocks in [CHANGELOG-2026-12a.md](CHANGELOG-2026-12a.md).

### Removals and Deprecations

- None.

### Decisions and Failures

- Model cross-venue series and seasonal displays explicitly in the catalog. Do not infer them
  from a show month or a similar title.

### Developer Tests and Notes

- Check drag placement and cancellation, plus stacking, keyboard controls and reset with
  JavaScript disabled.
- Check generated relationship metadata, local links, and the rendered site after catalog edits.
- Check the three-destination minimum with `devel/check_content_links.py` after building the site.
- Check library and press cards and map pin navigation against Modern Web Guidance. At a
  390-pixel viewport, the pin hit areas fall below 24 CSS pixels and several are closely spaced.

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
