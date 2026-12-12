# Plan: A better Builds ribbon and more ways to explore

## Goal and context

Let visitors switch themes from any Builds page and discover related photos, shows, and builders
without detouring through Worlds we build. The baseline had a ribbon on one of 14 Builds pages,
and two of 230 public content pages fell below three distinct in-content destinations.

## Design philosophy

Give visitors a clear sense of where they are and a reason to follow the next link. Use outward
folder curves for the current theme, size the curves and spacing from shared CSS values, put hit
areas inside the links, and let CSS balance rows and draw separators where supported.
[Folder tabs demo](https://codepen.io/diegohaz/pen/vEmPKzv) *
[Scaling the corner cut](https://bsky.app/profile/haz.dev/post/3n4bmjux6sk2s) *
[Clickable navigation gaps](https://bsky.app/profile/haz.dev/post/3n43va2emps2e) *
[Wrapping toolbar](https://bsky.app/profile/haz.dev/post/3n4dolhe2qc2x)

## Scope and contracts

- Use one ribbon across Builds. Keep all 11 labels and their order. Place it after the Worlds we
  build introduction, below the heading on themes and Builder profiles, and after the Brick table.
- Use the club's navy palette and a page-colored folder tab. Mark the current label with
  `aria-current="page"`. Keep the other themes visible as links with 44 px targets and visible
  focus. Keep ordinary flex wrapping as the baseline and enhance it with balancing and gap rules.
- Require three distinct internal page destinations per public article, including archive pages.
  Exclude site chrome, the shared ribbon, self-links, aliases, and media. Use direct contextual
  links to reduce backtracking. Keep show chronology and photo credits.

## File scope

| File or directory | Intended change | Canonical source for rendered output |
| --- | --- | --- |
| `overrides/`, `site_src/assets/build_theme_ribbon.css` | Render a single shared ribbon with URL and current-page resolution at build time. | Jinja partial and stylesheet |
| `site_src/` | Replace the old ribbon and edit contextual links in Builds, selected shows, and member guidance. | Editorial Markdown |
| `devel/`, `tests/playwright/`, `docs/CHANGELOG.md` | Add a rendered-link audit, extend browser coverage, and record the change. | Built HTML for verification |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Share and restyle the ribbon | Check all Build routes, color schemes, forced colors, narrow widths, enlarged text, and focus. | All themes remain reachable with JavaScript disabled. |
| 2 | Add direct paths | Give Brick table and What Will You Make? three destinations. Link the eight shows featured in two photo collections to both themes. Update indirect theme links in Builder profiles and member guidance. | Readers can change themes from a source show without returning to the hub. |
| 3 | Verify the built site | Build strictly, audit public articles and base-path URLs, and test the Cities -> Northbrook -> Halloween -> Cary journey and Brick table controls. | Every article meets the minimum, and the ribbon works at phone and desktop widths. |

*Plan created with `vosslab-skills:medium-plan-drafter`.*
