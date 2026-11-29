## 2026-11-29

### Behavior or Interface Changes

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

- Label Adam once on the June 2025 Brickworld map and give both his areas the same color.
  Move his five-inch strip to the end of the island beyond Lisa and Michael.
- Count separate public credits when members share a first name in the private footage report.
  Remove an unused SVG symbol lookup and correct the installed Pages workflow's header comment.

### Developer Tests and Notes

- Remove tests that repeated current catalog contents or duplicated visitor journeys. Keep
  checks for photo attribution, archive dates, desktop and phone navigation, and the original
  photo links. Check R104 circle footage at report precision and builder labels against rails,
  bridge decks, and the map frame.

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
