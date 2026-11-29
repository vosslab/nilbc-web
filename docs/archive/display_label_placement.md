# Plan: Place names on display maps

## Goal and context

Visitors should be able to tell whose display they are looking at and follow the trains around
it. At Arlington Heights, hand-positioned names push the map edges past the tables. The reviewed
YAML already describes the space each member used, including the detached island.

## Design philosophy

Record whose space it was in the YAML and let Python decide where the name fits on the map.

## Scope

- Connect every mapped name to its reviewed display space. Preserve first names, separate builds,
  confirmed collaboration credits, and the distinction between mapped exhibits and page credits.
- Place upright names on their own tables after landscape rotation. Use an overlapping table
  edge or a nearby aisle when space is tight. Keep the track, bridges and other names readable.
- Frame the artwork from the physical layout and legend so moving a name cannot enlarge the map.
- Apply the same placement to all three color schemes and to future reviewed drawings.

## File scope

| File or directory | Intended change | Canonical source, for generated output |
| --- | --- | --- |
| `data/show_layouts/*.yml` | Associate names with their module or island. | Reviewed final plans |
| `show_layouts/model.py`, `show_layouts/svg.py`, `show_layouts/labels.py` | Resolve names, place text, and frame the SVG. | Layout data and planner geometry |
| `tests/test_show_layouts.py` | Check placement and preserve public credits. | Renderer behavior |
| `site_src/assets/images/shows/`, `site_src/shows/` | Regenerate maps and their embedded dimensions. | Layout YAML and generator |
| `docs/SITE_MAINTENANCE.md`, `docs/CHANGELOG.md` | Document how to credit and label new shows. | Implemented authoring format |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Identify the display | Resolve names to existing member footprints and distinguish repeated modules. | Each name follows the right space when geometry changes. |
| 2 | Migrate the maps | Replace coordinates and leader endpoints across the archive. Check Castle Collab locations against the drawings. | Preserve the credits and label only confirmed locations. |
| 3 | Place the names | Fit text on supported display areas, then consider edges and nearby aisles. | Keep names upright, distinct, and clear of tracks and bridges. |
| 4 | Fix the crop | Use oriented physical bounds and reserve space for the legend. | The same show has the same frame with or without names. |
| 5 | Verify the results | Regenerate every map. Check credits, text bounds and collisions, and inspect rendered Arlington Heights, Castle Collab and dense layouts. | Deliver readable maps and repeatable checks for future shows. |

*Plan created with `vosslab-skills:medium-plan-drafter`.*
