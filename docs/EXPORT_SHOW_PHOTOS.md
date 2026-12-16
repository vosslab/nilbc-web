# Export show photos

Run the exporter on the Mac with the downloaded Photos library. It uses the
OSXPhotos Python API to find images by their creation dates in Photos, using Chicago
time for the show calendar. It copies the original still-image files from disk into
one folder per show. The output is a standalone batch of candidates. A photo taken
on a show date can have an unrelated subject.

If `osxphotos` is already installed in this Python environment, use that
installation. On a fresh Mac, install the optional dependency with
`source source_me.sh && python3 -m pip install -r pip_extras.txt`. The repository
already uses PyYAML for YAML input.

List the shows you attended in `LOCAL_ONLY/attended_shows.csv`, one per line.
Use `MM-DD` for both dates within the given year. Include setup and teardown days
in the range when you want those photos. Both dates are included.

```csv
village,year,start-date,end-date
Schaumburg,2026,02-06,02-08
```

This row writes matches from February 6 through February 8 to `2026-02-06-schaumburg/`.
The four-column CSV supplies all dates for the export.

Preview matches from your list.

```bash
source source_me.sh && python3 tools/export_show_photos.py \
  LOCAL_ONLY/attended_shows.csv LOCAL_ONLY/apple_photos_by_show --dry-run
```

Remove `--dry-run` to copy the files. Pass `--library "/path/to/My Library.photoslibrary"`
for a library outside the default `~/Pictures/Photos Library.photoslibrary`. If macOS
denies access to the library, grant your terminal app Full Disk Access in System
Settings under Privacy & Security, then relaunch it.

The exporter keeps one still image per Photos record, including the still from a
Live Photo. It preserves the original file format and adds the asset ID to the
camera filename so repeated camera names can coexist. Reruns skip files already
copied. Missing originals appear in the per-show summary and cause an export run
to exit with a nonzero status.

## Show list formats

A one-column CSV of show IDs looks up dates in [data/shows.yml](../data/shows.yml).
The `id` header and trailing directory slashes are optional.

To control folder names, use a dated CSV with an `id` and either a single `date`
or an inclusive `start_date` and `end_date` range. Repeat the same ID for a show
with multiple separate date ranges.

```csv
id,start_date,end_date
2026-02-schaumburg,2026-02-07,2026-02-08
```

YAML and JSON accept a list of records or a top-level `events` list, as in
[data/shows.yml](../data/shows.yml). They also accept `date_ranges` as a list of
`[start, end]` pairs for a show with breaks between its dates. The exporter
skips records with only a month and copies a photo into both folders if two shows
share its date.
