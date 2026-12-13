# Site file formats

The site reads event catalogs, location files, and Markdown to build the public archive.
Use these conventions to keep IDs, links, and coordinates consistent across them.
For a complete editing example, see [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md).

## Catalogs and page sources

- A show ID connects an event in `data/shows.yml` to its folder under `site_src/shows/`.
  Keep the ID stable when editing the venue or correcting the dates within the same month.
  Use quoted ISO dates and `date_ranges` for a show that opens on separate weekends.
- The `venue` key on a show points to a record under `venues` in the same catalog.
  Keep distinct IDs for former and current library buildings so show records retain the
  address used at the time.
- Press entries include the outlet, title, and original URL. A short summary is optional
  when source text can be verified. Point a story
  about a documented event to its `show` ID. For broader coverage, use a `related` site path
  and a link label. [news.yml](../data/news.yml)
- Edit the catalog behind a generated Markdown block and rerun the content generator. Write
  introductions, credits, and editorial text outside the block. [generate_content.py](../devel/generate_content.py)

## Location data

- Venue locations and municipality points use latitude, longitude order. Keep the verified
  address and source with each building point. [venue_locations.yml](../data/locations/venue_locations.yml)
- The map's JSON polygons and road lines use longitude, latitude order. A district's
  `venues` field joins its geometry to catalog venue IDs. [library_service_areas.json](../data/locations/library_service_areas.json)
- The local ZIP lookup reads `zip,lat,lon` from CSV. Preserve the five-digit ZIP string,
  including any leading zero. [zip_centroids.csv](../data/locations/zip_centroids.csv)

## Output

- The generator writes selected Markdown regions and layout SVGs back to the repository.
  Review these along with the catalog changes.
- MkDocs builds the publishable HTML, CSS, JavaScript, and images into `dist/`. The preview
  and GitHub Pages workflow both serve that output. [INSTALL.md](INSTALL.md)
