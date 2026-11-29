# Plan: Build show maps with Brick Track Planner assets

## Context

The 23 current show diagrams are hand-authored SVGs that simplify Roger Snow's selected drawings to
plain route strokes. Brick Track Planner already provides the measured S16, R104, and R120 geometry,
compact rail-and-tie artwork, connector placement, and 32-stud baseplate pattern required for a
consistent public map. This plan builds the show-specific assembly and intake workflow around those
existing assets.

## Objectives

- Replace the 23 display-plan SVGs with editable, recognizable map artwork.
- Use Brick Track Planner assets for track and baseplates, preserving Roger's route with traced spans
  when exact pieces are unclear.
- Show table footprints, documented bridges, and clear builder first names where source evidence permits.
- Make a future Roger drawing reproducible through documented data entry and generation.

## Design philosophy

Apply **Keep it simple** and **Fix the design, not the symptom** from
[REPO_STYLE.md](../REPO_STYLE.md). Brick Track Planner owns track geometry and surface artwork.
The website owns public show data, multiple-table composition, bridge layering, labels, and site embeds.

- Evidence strategy for uncertain methods: compare three contrasting pilot SVGs against their private
  source drawings and built phone and desktop pages before converting the remaining archive.

## Scope

- Export the planner's compact SVG definitions, connector transforms, and baseplate pattern.
- Add public-safe YAML inputs and a Python 3.12 renderer for show-specific composition.
- Generate matching static SVGs and show-page regions for all 23 selected drawings.
- Add focused tests, an intake guide, and a held-out workflow rehearsal.

## Non-goals

- Build a new track editor, physical-fit solver, inventory tool, or show-room planner.
- Publish PDFs, source filenames, timestamps, checksums, surnames, table IDs, contacts, or operating notes.
- Change the published `layout.svg` URLs or unrelated show prose.

## Current state summary

The private archive has 47 PDFs across 23 selected final revisions. The existing static site embeds
one `layout.svg` per affected show. The planner revision used for the initial bundle is
`b9df66225e17`; its `partDrawing()`, `partGeometry()`, `baseplatePattern()`,
`poseConnectingPorts()`, and `composePose()` were verified locally.

## Architecture boundaries and ownership

Brick Track Planner remains the source of the standard part artwork, ports, and baseplate pattern.
`data/show_layouts/` contains only public-safe placement data. `show_layouts/` validates that data,
assembles definitions and show-specific artwork, and never reads private sources. The content generator
writes the existing output paths and marked Markdown regions. `LOCAL_ONLY/` retains source selection,
calibration, overlays, and review notes.

### Mapping (milestones -> components)

| Milestone | Component | Review boundary |
| --- | --- | --- |
| M1 | Planner asset bundle | Upstream revision, SVG references, and port poses |
| M2-M3 | Source inventory and YAML model | Privacy, event identity, and validation |
| M4-M8 | Show SVG renderer | Track joins, tables, bridges, labels, and accessible SVG |
| M9 | Content generator | Generated assets and Markdown synchronization |
| M10-M14 | Pilot and archive data | Source silhouette and route fidelity |
| M15-M18 | Documentation and release | Reproducibility and integrated artifact |

### File scope

| File or directory | Intended change | Canonical source, for generated output |
| --- | --- | --- |
| `devel/export_planner_layout_assets.mjs` | Export planner definitions and poses | Local planner revision and catalog |
| `data/show_layouts/` | Planner bundle and one public-safe show YAML per map | Selected private drawing transcription |
| `show_layouts/` | Typed loader, route placement, and SVG composition | Layout YAML and planner bundle |
| `devel/generate_content.py` | Generate SVGs and marked show-layout regions | `show_layouts/` outputs |
| `site_src/shows/*/index.md` | Host generated layout region only | Generated layout metadata |
| `tests/` | Stable validation and generation coverage | Synthetic fixture layouts |
| `docs/SITE_MAINTENANCE.md` | Future intake procedure | Verified rehearsal |

## Milestone plan

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| M1 | Planner asset bundle | Export existing track and plate assets | Reuse planner artwork directly |
| M2 | Source inventory | Select and calibrate each drawing | Establish source evidence privately |
| M3 | Layout model | Define public YAML and validation | Give all map work one contract |
| M4 | Catalog placement | Place exported pieces by connector | Render S16, R104, and R120 accurately |
| M5 | Traced spans | Draw uncertain routes consistently | Preserve source topology |
| M6 | Table surfaces | Tile every table | Show baseplated display areas |
| M7 | Bridge layers | Render decks and crossing order | Make spans legible |
| M8 | SVG composition | Frame, label, and describe maps | Produce accessible editable assets |
| M9 | Site generation | Generate SVGs and embeds together | Keep metadata synchronized |
| M10 | Pilot transcription | Enter Northbrook, Downers, Brickworld | Exercise contrasting inputs |
| M11 | Pilot assessment | Review source and browser renders | Establish the visual standard |
| M12 | 2024 conversion | Convert nine maps | Replace 2024 artwork |
| M13 | 2025 conversion | Convert five nonpilot maps | Replace assigned 2025 artwork |
| M14 | 2026 conversion | Convert five nonpilot maps | Replace remaining 2026 artwork |
| M15 | Intake guide | Document full workflow | Support future drawings |
| M16 | Intake rehearsal | Convert held-out Oswego | Prove the documentation works |
| M17 | Release verification | Reproduce and test all maps | Produce a checked local artifact |
| M18 | Closeout | Record evidence and retire template | Leave maintainable ownership |

### M1: Planner asset bundle

- Depends on: none.
- Deliverables: a deterministic JSON bundle containing compact S16, R104, and R120 definitions,
  port poses, footprints, the 32-stud baseplate pattern, upstream revision, and attribution.
- Entry criteria: the local planner checkout and TypeScript runner are available.
- Exit criteria: definitions resolve locally, a straight-to-curve fixture matches planner connectors,
  and repeated exports are identical.
- Parallel-plan ready: yes. This has no website source-data dependency.

### M2: Source inventory

- Depends on: none.
- Deliverables: a private source-to-show mapping and calibration record for all 23 maps.
- Entry criteria: selected-revision ledger and private archive are available.
- Exit criteria: each show uses its highest revision letter and newest matching copy. Ambiguous scale
  becomes a schematic map with only source-supported silhouette and route.
- Parallel-plan ready: yes. Each show is independently reviewable.

### M3: Layout model

- Depends on: M1 for exported catalog identifiers.
- Deliverables: typed `Layout`, safe YAML loader, and route/table/bridge/label validation.
- Entry criteria: the M1 bundle schema is stable.
- Exit criteria: invalid geometry, unsafe fields, dangling route references, and private metadata fail
  with useful diagnostics.
- Parallel-plan ready: yes. Synthetic validation is independent of transcription.

### M4: Catalog placement

- Depends on: M1 and M3.
- Deliverables: resolver that stamps planner symbols through exported entry and exit poses.
- Entry criteria: part definitions and route data load successfully.
- Exit criteria: exact S16 chains, R104/R120 corners, and closed loops retain aligned connectors.
- Parallel-plan ready: yes. Table work can proceed separately.

### M5: Traced spans

- Depends on: M1 and M3.
- Deliverables: rail-and-tie rendering for source-supported arbitrary centerlines.
- Entry criteria: planner gauge and sleeper rhythm are available in the bundle.
- Exit criteria: a trace joins catalog pieces cleanly and uses matching rail/tie styles.
- Parallel-plan ready: yes. It uses isolated synthetic fixtures.

### M6: Table surfaces

- Depends on: M1 and M3.
- Deliverables: clipped planner baseplate pattern and seams on every table polygon.
- Entry criteria: table polygons validate.
- Exit criteria: stepped and detached tables have full patterned coverage and visible display gaps.
- Parallel-plan ready: yes. Surface work does not depend on routes.

### M7: Bridge layers

- Depends on: M3-M5.
- Deliverables: bridge decks, girders, abutments, and correct under/deck/over ordering.
- Entry criteria: bridge route references resolve.
- Exit criteria: fixtures cover a table-gap span, shared deck, and grade-separated crossing. Missing
  bridge evidence renders the continuous source route without an invented deck.
- Parallel-plan ready: yes. It uses synthetic routes.

### M8: SVG composition

- Depends on: M4-M7.
- Deliverables: padded view box, editable labels, title, description, table and track groups, and
  stable SVG IDs.
- Entry criteria: all artwork layers render independently.
- Exit criteria: XML parses, references resolve, names do not collide with tracks, and maps fit both
  full-size and typical embedded dimensions.
- Parallel-plan ready: no. This combines the shared layers.

### M9: Site generation

- Depends on: M8.
- Deliverables: generator support for existing SVG paths and marked show-layout regions.
- Entry criteria: renderer returns SVG, dimensions, alt text, and text equivalent.
- Exit criteria: stale SVG or embed is detected by `--check`, regeneration restores both, and pages
  without a layout YAML retain their existing authored display-plan content during staged migration.
- Parallel-plan ready: yes. It can use a synthetic show fixture.

### M10: Pilot transcription

- Depends on: M2 and M3.
- Deliverables: Northbrook bridge, Downers detached-area, and Brickworld stepped-layout YAML files.
- Entry criteria: selected source and schema are available.
- Exit criteria: independent source comparison accepts table silhouette, route topology, bridges, and
  only source-supported first names.
- Parallel-plan ready: yes. One owner per YAML file.

### M11: Pilot assessment

- Depends on: M9 and M10.
- Deliverables: built-page captures and independent source/visual reviews.
- Entry criteria: three pilots generate cleanly.
- Exit criteria: reviewers accept silhouette, recognizability of rails/ties/baseplates, bridge clarity,
  readable labels, and no clipping at phone and desktop widths. Corrections get fresh re-review.
- Parallel-plan ready: yes. Captures and reviews are per show.

### M12: 2024 conversion

- Depends on: M11.
- Deliverables: nine reviewed 2024 YAML files, generated SVGs, and embeds.
- Entry criteria: pilot style is accepted.
- Exit criteria: each output passes generation and source comparison.
- Parallel-plan ready: yes. Assign one show per worker.

### M13: 2025 conversion

- Depends on: M11.
- Deliverables: five nonpilot 2025 maps, excluding the held-out Oswego rehearsal.
- Entry criteria: pilot style is accepted.
- Exit criteria: each output passes generation and source comparison.
- Parallel-plan ready: yes. This batch is independent of M12 and M14.

### M14: 2026 conversion

- Depends on: M11.
- Deliverables: five nonpilot 2026 maps.
- Entry criteria: pilot style is accepted.
- Exit criteria: each output passes generation and source comparison.
- Parallel-plan ready: yes. This batch is independent of M12 and M13.

### M15: Intake guide

- Depends on: M9 and M11.
- Deliverables: documented selection, inspection, calibration, YAML, generation, and review process.
- Entry criteria: a verified pilot and working commands exist.
- Exit criteria: a fresh reviewer confirms every command and expected file is documented.
- Parallel-plan ready: yes. Documentation can proceed during conversions.

### M16: Intake rehearsal

- Depends on: M15.
- Deliverables: Oswego converted by a fresh subagent following only the guide.
- Entry criteria: Oswego remains held out from M13.
- Exit criteria: source comparison accepts the output. Any missing guide instruction is corrected and
  the affected step is repeated.
- Parallel-plan ready: yes. It owns one otherwise untouched map.

### M17: Release verification

- Depends on: M12-M16.
- Deliverables: reproduced outputs and integrated check records.
- Entry criteria: all maps and the rehearsal pass their focused reviews.
- Exit criteria: `generate_content.py --check`, pytest, strict MkDocs, production build, and
  Playwright pass. Independent review accepts pilot and dense-map page renders across themes.
- Parallel-plan ready: yes. Automated gates and integration review are isolated.

### M18: Closeout

- Depends on: M17.
- Deliverables: closed ledger, maintained documentation, changelog, and retired template references.
- Entry criteria: integrated verification is accepted.
- Exit criteria: temporary checks are promoted or removed and the final diff contains only scoped work.
- Parallel-plan ready: no. This records the integrated result.

## Test and verification strategy

Retain tests for planner-bundle validity, connector joins, traced joins, table coverage, bridge layer
order, public-field rejection, stable SVG output, and stale generated artifacts. Use temporary private
overlays for transcription evidence. Browser checks cover decoding, dimensions, overflow, full-size
links, and accessible alternatives. Independent visual review covers source fidelity and map clarity.

Run `source source_me.sh && python3 devel/generate_content.py --check`,
`source source_me.sh && python3 -m pytest tests/`,
`source source_me.sh && python3 -m mkdocs build --strict`, `./build_github_pages.sh`, and
`./run_playwright_tests.sh`. A failure is assigned to a correction worker, then reviewed afresh
before the integrated gates rerun.

## Migration and compatibility policy

Keep catalog IDs, public SVG URLs, full-size links, authored prose, and planned-track estimates.
The generator replaces only marked layout regions. A clean checkout uses the tracked planner bundle;
refreshing it is an explicit development action that records the planner revision.

## Risk register

| Risk | Impact | Trigger | Owner | Mitigation |
| --- | --- | --- | --- | --- |
| Planner bundle drifts | High | Definitions or port poses change | Asset reviewer | Pin revision, compare repeat exports, and review updates. |
| Transcription changes the silhouette | High | Source comparison finds a mismatch | Source reviewer | Correct YAML and use a traced span where catalog fit shifts a route. |
| Private content appears | High | Output contains source metadata or unsupported labels | Specification reviewer | Restrict schema, inspect output, and regenerate. |
| Phone map loses clarity | Medium | Capture shows merged rails or collisions | Image evaluator | Adjust shared style or anchors and recapture. |
| Future intake stalls | Medium | Rehearsal operator lacks an instruction | Manager | Improve guide and repeat the affected step. |

## Rollout and release checklist

- [ ] Verify the exported planner bundle matches its recorded revision.
- [ ] Obtain independent acceptance for all maps and the Oswego rehearsal.
- [ ] Reproduce outputs and record the verified local Pages artifact.

## Documentation close-out requirements

- Archived plan and ledger: this plan and
  [show_layout_vector_art.md](../active_plans/workstreams/show_layout_vector_art.md).
- `docs/CHANGELOG.md` entry: record renderer, generated maps, and intake guide at closure.
- Archive / closure notes: move this plan to `docs/archive/` after completion.
- Temporary verification closeout: promote stable behavior tests and remove implementation-only checks.

## Open questions and decisions needed

- Manager/subagent decision procedure:
  - Decision owner or dedicated class: manager, with source and visual reviewers supplying evidence.
  - Evidence and decision rule: preserve the selected drawing's silhouette and main route. Use exact
    planner pieces when their placement agrees with the drawing. Use a traced span for unsupported
    or ambiguous detail. Omit an unclear bridge or name.
- Non-blocking follow-up: none.
