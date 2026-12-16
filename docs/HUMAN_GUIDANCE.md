# Human guidance

<!-- VENDORED HEADER: START -->
Record the durable guidance Neil Voss states, or approves for preservation here, in his own words:
first person or close paraphrase, one to three lines per bullet. Material he supplies as a source
may inform [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) once it is settled, and an entry of uncertain
origin belongs there too. Rules: [REPO_STYLE.md](REPO_STYLE.md).
[PROPAGATED HEADER - ENTRIES BELOW ARE YOURS]
<!-- VENDORED HEADER: END -->

- Keep the Pages template at the repository root for my manual setup. Give it the
  build, artifact upload, and deployment steps. Run the release gates locally.
- Hermes maintains this website. Run the maintenance commands and verify the results; do not
  hand the routine work back to me.
- Phrase agent instructions as actions to take. Omit tools and actions outside
  the task so the guidance stays focused.
- Keep site records such as shows, press coverage, and social accounts in `data/`.
- Treat this website as the canonical source for club content. Link to local pages for club
  information and leave `niltc.org` and other `vosslab.github.io` sites out of public links.
- Generate static lists from YAML to Markdown locally, then commit and push the generated files.
- Keep date-dependent content such as the next show in the GitHub Actions build.
- Keep individual show pages editable so their content can vary from show to show.
- April 2028 in Aurora returns to Santori, and November 2028 in Tinley Park returns to its library.
  Give every future show its full address; only Tinley Park still needs exact dates.
- Use an LLM to supervise the conversion from Roger's PDF or image drawing to the site SVG.
  Tools help the LLM interpret each drawing. The renderer reproduces the reviewed layout.
- Roger's PNG and image drawings are also authoritative sources, not only his PDFs.
- For historical shows, defer the layout SVG when the surviving drawing does not establish a
  buildable track plan. Use the credited archive drawing in the show gallery.
- Use the selected whole Morton drawing as the base. Later diagram details supplement it;
  retain whole-drawing geometry outside each detail crop.
- Use photographs from our Facebook, Instagram, and Discord accounts on the club website.
  Keep privacy screening and accurate attribution. Verify reuse separately for third-party photos.
- Use `LOCAL_ONLY/` for working files and surplus source material. Select the images that
  belong on the club website. Keep Facebook album links and photo collection records local.
- Exclude all promotion images from show galleries. Mark uses photos from previous shows
  to promote upcoming ones.
- Use the exact Facebook post dates to find candidates and raise the confidence bar for
  matching photos to a show.
- Aim for 24 distinct photo originals per show in the local archive and select the best twelve
  for the website when the source material supports it.
- The Brickshelf photo mirror contains photographs from three club members. We can use those
  photographs on the club website without reuse restrictions.
- Include an event in Past shows when we set up a club display. Use classes for activities
  where members teach or guide the public.
- I do not want AI-authored event prose, show recaps, or awards narratives.
- Matt (@PepaQuin) and Scott R. (@DHCP1121) are club members; I supplied their YouTube
  channels as sources for member videos.
- I do not want to download any videos, including private archival or verification copies.
  We can link to videos and embed YouTube videos; use metadata and poster stills only, not audio
  or stream downloads. Keep hosted MP4 and MOV files out of this site.
- I want more photo variety, preferably chosen or rotated once when a page loads, not timed autoplay.
- I want one medium-sized WebP per photo, without thumbnail/regular pairs; visitors who want
  details should come to the shows. A 1024-pixel cap is too small; choose a cap of at least 1280.
  Keep the export rule in [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md).
- I want one clean filename per photo, without `_thumb`, `_grid`, `_lead`, `_full`, or
  resolution-rendition suffixes, even when the suffixed file is the only copy.
- Finish show-content recovery through agent-owned milestones, independent agent assessments,
  and automated checks, without human review or approval dependencies.
- Exclude unsupported or unauthorized sources with a recorded reason. Missing evidence, access,
  or rights is not a request to pause for me, and does not permit fabrication or an authorization bypass.
- Nebraska Brick Days uses show-provided tables; we bring neither tables nor track.
  Represent these shows with exhibit footprints, not an invented running route.
- Use explicit `routes: []` for footprint-only layouts in the existing YAML/SVG/page pipeline.
  Omit the Main track legend when there are no routes.
- Name layout documentation files for their subject rather than naming Roger.
- Keep only the latest layout for each show. Roger's Modules and numbered Tables packing views
  are complementary parts of one layout; retain both, whether side by side or separate.
- Space requests are only requests; Roger's diagrams are the final implementation.
  Castle Collab does not submit space requests. Take its assigned geometry and credits from Roger.
- Use private space requests as a secondary cross-check. Anonymous sizes and aggregate summaries
  do not identify builders.
- A red X means the member is bringing that table, so Roger can skip packing it. Show the
  table like any other on the public plan.
- Start the public plans with LEGO baseplate colors. Alternate blue, green, and neutral
  families wherever displays touch. Keep Roger's colors and the site rainbow available.
- The club has two Scotts (Scott H. and Scott R.), two Kevins, and two builders named Chris.
  Roger gives each Scott a distinct CAD color. Credit "Kevin 2.0" as Kevin K. on the public plans.
- Derek and DT (Derrick) are separate builders. Of the two Marks, only Mark Anderson does
  shows. His Drive and Horse displays count toward the same member tally.
- Use the hamburger menu for site navigation and breadcrumbs for orientation. Keep the header
  compact and let each audience choose its path from links on Home.
