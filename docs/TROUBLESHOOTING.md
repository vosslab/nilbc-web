# Troubleshoot the site build

Use this guide when the local preview, generated collections, or GitHub Pages build disagree.
Run the commands from the repository root with the site dependencies installed.
[INSTALL.md](INSTALL.md)

## The library map fails on a route name

- Check the revision Pages builds. An older map renderer raises `KeyError: 'I-290'` if the
  route geometry reaches the branch before its shield coordinates. The current renderer
  draws the road even if its shield has no position.
  [chicagoland_context.json](../data/locations/chicagoland_context.json) and
  [library_map.py](../site_hooks/library_map.py)
- Run the same build command as Pages and open the map in the local preview. Check that
  the expected roads, shields, and library pins appear.

```bash
source source_me.sh
./build_github_pages.sh
python3 devel/check_content_links.py
```

## A generated collection is stale

- Run `python3 devel/generate_content.py --check` to identify files that differ from their
  catalogs.
- Update the catalog for changes to generated wording or links. Regenerate and review the
  diff. Keep introductions and other editorial text outside the generated markers.
  [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md#generate-collection-pages-locally)

## A show is in the wrong date list

- Restart the local preview to rebuild the output. Visit, the homepage's next show, and
  Past shows use the Chicago date at build time.
- Compare the show's public dates and access fields with the host's listing. On Pages,
  check the deployed revision and the latest scheduled build.
  [shows.yml](../data/shows.yml) and [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md#update-a-show)
