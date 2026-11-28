## 2026-11-28

### Additions and New Features

- Build the Version E club site with NILBC branding, a next-show calendar, a unified show archive
  and individual show pages, news, member builds, and a host inquiry page.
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

### Behavior or Interface Changes

- Build the In the news directory from `data/news.yml` and group articles, television segments,
  and local guides with the newest coverage first. Load links to club updates from `data/social.yml`
  and refresh the local preview when files in `data/` change.
- Report duplicate press or social YAML fields with the file and line so they can be corrected.
- Build a static Material for MkDocs site for GitHub Pages and refresh the schedule using
  Chicago calendar dates after manual activation of the root workflow template.
- Document manual Pages setup and keep release verification local.
- Use the full town names Mount Prospect and Elk Grove Village in the show catalog.
- Test the ZIP finder with the same JavaScript asset served by the site.
