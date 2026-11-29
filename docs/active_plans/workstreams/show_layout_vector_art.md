# Show layout vector art execution ledger

Archived plan: [show_layout_vector_art.md](../../archive/show_layout_vector_art.md)

Development and visual review took place in an isolated workspace. The generator, public source
data, and reviewed diagrams are now in the main `nilbc-web` working tree.

| Task | Owner | Status | Dependencies | Evidence | Next action |
| --- | --- | --- | --- | --- | --- |
| M1 planner asset bundle | layout_export | complete | Planner checkout | Exported S16, R104, R120, and the 32-stud plate bundle from planner revision `b9df66225e17`; specification review accepted it. | Final bundle-invariant regression check |
| M2 source inventory | source reviewers | complete | Private layout archive | Selected revisions checked against each map. Review corrections covered rounded 2024 turns, Brickworld paired routes, Holiday Joy linkage, and Arlington's detached column. | Keep private comparison artifacts ignored |
| M3-M5 model and routes | layout_model | complete | M1 contract | Strict public-safe YAML, planner symbols, S16 fitting, and traced routes implemented across 23 layouts. | Confirm closed-route invariant after final correction |
| M6-M8 SVG renderer | layout_svg | complete | M1-M5 API | Planner compact rails and ties, baseplates, bridges, labels, and legend render in standalone SVG. | Final visual re-review after regeneration |
| M9 generator integration | layout_integration | complete | Renderer API | All 23 Markdown embeds use marked regions and generated SVGs. Existing generated regions are preserved. | Run stale-output gate after final correction |
| M10-M11 pilots | layouts_pilot_data and reviewers | complete | M3 schema, M9 | Northbrook uses exact R120/R104/S16 loops. Downers and Brickworld preserve their reviewed shapes. Mobile light and dark browser smoke passed. | Include in final browser capture sweep |
| M12-M14 archive conversion | source transcribers and reviewers | complete | M11 | 23 public YAML sources and generated maps cover 2024-2026. Source review corrections were applied. | Reproduce all maps and check output freshness |
| M15-M16 intake guide and rehearsal | layout_intake_guide and oswego_rehearsal | complete | M9, M11 | Maintenance guide documents intake and held-out Oswego completed the workflow with source-safe traced routes. | Preserve schematic treatment note |
| M17 release verification | manager | complete | M12-M16 | Full pytest, codebase, planner-export, generated-content, strict MkDocs, production artifact, and served-page checks passed. | Handoff evidence retained below |
| M18 closeout | layout_closeout | complete | M17 | The integrated review accepted the rebuilt assemblies and archived the approved plan. | Hand off the isolated patch and generated SVGs |

## Decisions

| ID | Decision | Evidence | Affected tasks |
| --- | --- | --- | --- |
| D1 | Reuse planner-exported rail, tie, connector, and baseplate artwork. | Planner probe at `b9df66225e17` exercised existing SVG helpers. | M1, M4-M8 |
| D2 | Use catalog S16/R104/R120 geometry where it preserves Roger's route. | User direction and source-first plan. | M3-M5, M10-M16 |
| D3 | Use a traced span for an uncertain exact part or route fit. | Overall show shape has priority. | M5, M10-M16 |
| D4 | Keep only public-safe revisions and supported first names in tracked input. | Private archive policy. | M2-M3, M8-M18 |

## Integration rule

Fresh specification review precedes fresh quality review for each completed task. Corrections use a
new worker and re-review. The manager keeps source overlays and browser captures under ignored
temporary output until the final release evidence is recorded.

## Initial conversion evidence

- M1 exported a compact planner-derived bundle twice with stable output. It retains schematic
  rails, ties, connector poses, and the 32-stud baseplate pattern while omitting detailed LDraw
  model artwork.
- M2, M10-M14 used the selected Roger revisions only as private source evidence. Public YAML holds
  revision letters, shapes, route geometry, bridges, and first names.
- M10-M11 calibrated Northbrook against the final module/table overlay: each exact loop uses 36
  S16 pieces per side and eight R120/R104 pieces per quarter across 11 table surfaces. Independent
  PDF review corrected Downers and Brickworld label coverage.
- M12 corrected rounded source turns, Brickworld Chicago's paired routes, Holiday Joy's joined
  bridge corridor, and Arlington Heights' detached display column.
- M15-M16 documented and rehearsed the next-map procedure with held-out Oswego. The PDF did not
  establish a piece schedule, so that map remains a source-faithful traced mainline.
- The initial conversion contained 23 SVGs, 51 mainline routes, 226 table surfaces, and three
  bridge overlays. All table surfaces were covered by baseplates. The support correction below
  supersedes these counts.
- Northbrook uses planner-derived S16 straights and exact R104/R120 double-loop geometry. Where a
  Roger source did not establish an exact piece schedule, the SVG uses a visually source-faithful
  traced mainline with planner-style rails and ties; the uncertainty is intentional and recorded
  rather than presented as a verified parts list.

## Initial conversion verification

- `pytest`: 2496 passed.
- `./check_codebase.sh`: passed.
- `node devel/export_planner_layout_assets.mjs --planner /Users/vosslab/nsh/LEGO/brick-track-planner --check`:
  passed.
- `source source_me.sh && python3 devel/generate_content.py --check`: current.
- Strict MkDocs and the production artifact build passed.
- The regular Playwright suite passed 14 checks.
- Served-page verification passed 54 map checks: every one of the 23 maps at mobile width in both
  themes, plus desktop pilot and densest-map checks in both themes. All 23 standalone SVGs also
  passed label-bound checks.
- The final independent integration review accepted the result after stale generated assemblies
  were rebuilt: 23 YAML inputs, pages, and SVGs map one-to-one; writer regions, XML, references,
  and public-path boundaries are valid.

## Track support correction

- Register Roger Snow's Modules and Tables views to the same scale and position. Use one view to
  trace the main routes and the other to identify tabletop edges and openings. Draw bridge decks
  where the source shows a crossing over an opening.
- Validate the complete track footprint in stud coordinates before rendering, including planner
  pieces and the full width of traced rails and ties. For each route, the footprint must lie on
  the tabletop union or a named bridge deck with supported approaches on both sides of the gap.
- The corrected catalog has 23 SVGs, 70 modeled routes, 667 tabletop polygons, and 38 modeled
  bridge decks. These counts supersede the initial conversion inventory above.
- An independent Chromium mask comparison at two pixels per stud found uncovered track in 15
  initial SVGs and zero uncovered solid track pixels in the 23 corrected SVGs.
- The final browser pass checked 46 responsive embeds and all 23 standalone SVGs. All 244 labels
  fit within their SVGs and passed the label overlap check.
- The corrected checkout passed 2,525 pytest checks, `./check_codebase.sh`, and all 14 Playwright
  checks. The planner export, generated content, and strict MkDocs checks passed.
- The past-show catalog lists estimates of 140 feet for Tinley Park and 150 feet for Arlington
  Heights. The traced double mainlines measure about 204 and 207 feet, respectively, using 32 studs
  per nominal 10 inches. The correction covers the drawings and modeled track support.

## Repository integration

- All 23 show pages use their existing `layout.svg` URL. The corresponding YAML in
  `data/show_layouts/` is the editable source for each map.
- Follow the [layout diagram workflow](../../SITE_MAINTENANCE.md#layout-diagrams) to update a map
  or add a drawing from a later show.
