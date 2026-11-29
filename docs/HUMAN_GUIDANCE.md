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
- Phrase agent instructions as actions to take. Omit tools and actions outside
  the task so the guidance stays focused.
- Keep site records such as shows, press coverage, and social accounts in `data/`.
- Generate static lists from YAML to Markdown locally, then commit and push the generated files.
- Keep date-dependent content such as the next show in the GitHub Actions build.
- Keep individual show pages editable so their content can vary from show to show.
- Use an LLM to supervise the conversion from Roger's PDF to the site SVG. The tools help the
  LLM parse and interpret each drawing. The renderer reproduces the reviewed layout.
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
