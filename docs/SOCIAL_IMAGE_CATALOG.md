# Social image catalog

Use this inventory to find Facebook, Instagram, and Discord material for the NILBC website
and identify shows that still need photographs. The source inventories below describe the
November 30, 2026 snapshot. A saved image can be a photograph, announcement, diagram, or
screenshot. Some photographs appear on several platforms. The club authorizes website reuse
of photos from its own accounts. [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md).

## What we have

| Source | Saved images | Where to start |
| --- | ---: | --- |
| Facebook | 3,468 | Dated show albums and posts. 134 files also match photo IDs in the private builder-profile source notes. |
| Instagram | 828 | 818 files from the club account and 10 from a third-party account. The sample includes builds, show announcements, and visitor photos. Verify the event or build before choosing a photo. |
| Discord | 1,336 archived attachments | The main show archive includes display photos and other attachments. Later batches contain 32 Downers Grove photos and 16 files from four recent conventions. Some follow-up files overlap earlier holdings. |

On a checkout with the archive, browse `LOCAL_ONLY/photos/<source>/<year>/<show-id>/` for
show photos from that source. Browse `LOCAL_ONLY/photos/needs_sorting/` by source, account,
and known date when the show is unresolved. `LOCAL_ONLY/photos/manifest.jsonl` records the
canonical file, source paths, hashes, and assignment evidence. It lists all recorded sources
for cross-posted photos. Check a new download's SHA-256 against the manifest before adding it.
The private catalog under `LOCAL_ONLY/catalog/` holds the show index, source links, and content descriptions. Use the public catalogs for what visitors can see on the site.
[show_media.yml](../data/show_media.yml), [builder_profiles.yml](../data/builder_profiles.yml).

## Download new Discord images

Hermes runs this from the repository root using an authorized channel ID and its existing
read-only Discord access:

```bash
source source_me.sh && python3 tools/download_discord_images.py \
  --channel-id "$CHANNEL_ID" --after "$SHOW_END_DATE" --output "temp/discord-$CHANNEL_ID"
```

Use the last show date for a multi-day event. `--after YYYY-MM-DD` skips the whole date and
earlier posts in Central time. The tool saves directly attached AVIF, BMP, GIF, JPEG, PNG,
TIFF, and WebP images up to 32 MiB, not videos, threads, or linked albums. Reuse the same
private destination to skip previously verified downloads. Its `manifest.json` records post
times, attachment IDs, and SHA-256 hashes without signed download links. Review the images
and check for duplicates in the private archive before filing; downloading does not change
the archive or website.

## Search image contents

`LOCAL_ONLY/catalog/image_catalog.jsonl` has one record per unique image, with every matching path
relative to `LOCAL_ONLY/`. Search the Moondream description, ViT-GPT2 caption, and Tesseract
OCR fields. For event dates and credits, use the archive's source records. Treat model captions
as search leads and check the image before reusing them.

Run the catalog tool on Apple Silicon with the Screenshot AI Renamer checkout at
`~/nsh/screenshot-ai-renamer-macos`, its cached models, Tesseract, and `rsvg-convert` for SVGs.

```bash
source source_me.sh && python3 tools/catalog_local_images.py
```

The tool runs Moondream and ViT-GPT2 in separate processes so each has its own Metal runtime.
It saves each model result by image hash in `LOCAL_ONLY/catalog/image_catalog.sqlite3` and refreshes
the JSON Lines file every 100 attempts and on exit. Rerun it to process new images and retry partial
records. Pass `--folder photos/SOURCE/YYYY/SHOW-ID` to run inference on one show folder and still
publish the full catalog. Use `--inventory-only` to scan paths and hashes without inference or
`--export-only` to refresh the JSON Lines file from saved progress.

The scan covers loose images and links to files within the archive. When `LOCAL_ONLY/photos/`
links to a separate photo library, the catalog follows that directory and keeps the same
`photos/...` paths. It renders SVGs and describes the first frame of animated images.
If a JPEG fails to decode, both models and OCR can use its embedded camera preview.
These records carry `analysis_source: exif_thumbnail`,
the preview dimensions, and the original decode error. The archive keeps the original file.
Images packed in ZIP or TAR files and
images embedded in documents are outside the scan.

## Select photos for the website

Confirm the photo's event, its photographer or source, and the basis for website reuse.
For Brickworld, Brick Days, and other shared exhibitions, verify the featured model or
display against a builder's own description, an identifiable club exhibit, or another dated
source that identifies the club's work. Record that evidence in the private
`photo_publication_decisions.jsonl`. Use a descriptive WebP filename and include the year
when the capture date or exact event is known, as in `green_steam_locomotive_2024.webp`.
Reuse the published file wherever the original appears on more than one page.

## Show photo coverage

See [SHOW_PHOTO_GAPS.md](SHOW_PHOTO_GAPS.md) for verified shortfalls against the
24-original archive target. Find the website's photo selections in
[show_media.yml](../data/show_media.yml).

Each of the 22 What We Build galleries has 36 photos. The build galleries can also draw from
reviewed show photographs held outside the twelve-photo selections.
[Build gallery selections](../data/build_galleries.yml).

On December 2, 2026, the catalog had **1,403 hosted show photographs across 128 of 173
completed public shows**. **94 shows had at least 12 photographs**, and **45 had no hosted
show photographs**. Some of those pages have a venue image, display diagram, video, or external
album. [shows.yml](../data/shows.yml), [show_media.yml](../data/show_media.yml).

The December 2 refresh added 299 photos to 94 shows, including eight first galleries. It
used the new downloads of 3,470 Facebook photos and 820 club Instagram photos, along with
verified Discord and Brickshelf originals. The private catalog keeps the evidence for each
selected photo and a coverage count for each show.

Ten credited photographs from club member Matt De Lanoy's NILTC Flickr album give eight shows
their first hosted show photos. His permission covers those ten photographs on the Past Shows
pages. The show pages link directly to other verified Flickr originals.

The [NILTC Flickr group pool](https://www.flickr.com/groups/niltc/pool/) is a separate
members-only collection. An authorized export with photo credits and album dates could help
identify originals for the remaining shows.

The private Facebook album index records dated club albums for shows such as Cantigny
2014 and 2015, the 2015 library shows, and Brickworld 2015 and 2016. Use the club
account to export available photos from these albums and retain the album and photo
IDs with the files. The archived Jim Pirzyk Cantigny albums and Adam Stasiek's
2018 Nebraska Brick Days album need the photographer's reuse permission before their
photos can go on the site.

## Facebook show albums in the November snapshot

These 84 visually screened files have dated album or post evidence for 11 shows. The site used
31 of them at the time. Check the exact occurrence when the same builds appear in several albums.

| Show | Matched files | On the show page |
| --- | ---: | ---: |
| [Chicago Choral Artists fundraiser, February 2018](../site_src/shows/2018-02-choral_fundraiser/index.md) | 8 | 3 |
| [Palatine, March 2018](../site_src/shows/2018-03-palatine/index.md) | 8 | 3 |
| [Oak Lawn, April 2018](../site_src/shows/2018-04-oak_lawn/index.md) | 8 | 3 |
| [Brickworld Chicago, June 2018](../site_src/shows/2018-06-brickworld/index.md) | 8 | 3 |
| [Tinley Park, October 2018](../site_src/shows/2018-10-tinley_park/index.md) | 8 | 3 |
| [Elgin, November 2018](../site_src/shows/2018-11-elgin/index.md) | 8 | 3 |
| [Cantigny, December 2018](../site_src/shows/2018-12-cantigny/index.md) | 9 | 3 |
| [Bloomingdale, February 2019](../site_src/shows/2019-02-bloomingdale/index.md) | 8 | 3 |
| [Schaumburg, September 2019](../site_src/shows/2019-09-schaumburg/index.md) | 8 | 3 |
| [Cantigny, December 2019](../site_src/shows/2019-12-cantigny/index.md) | 10 | 3 |
| [Cantigny, December 2021](../site_src/shows/2021-12-cantigny/index.md) | 1 | 1 |

## Instagram show photos in the November snapshot

| Show | On the show page |
| --- | ---: |
| [Mount Prospect, March 2024](../site_src/shows/2024-03-mount_prospect/index.md) | 2 |
| [Brickworld Chicago, June 2024](../site_src/shows/2024-06-brickworld/index.md) | 1 |
| [Geneva, September 2024](../site_src/shows/2024-09-geneva/index.md) | 5 |

The Geneva carousel includes the brick-built library with its exhibit sign. The Brickworld
night photo shows the green towers from the club layout. The club's remaining Instagram files
include advance announcements and reposts. Use the best archived copy of each selected frame.

## Discord leads in the November snapshot

The show index also has manifest-backed Discord attachments for the events below. The counts
combine copies with identical bytes per show. Screen the actual frames for finished displays,
the exact event, and privacy. Start with the library shows.

| Show with no catalog photo at the time | Archived attachments |
| --- | ---: |
| [Nicholas Conservatory, January 2024](../site_src/shows/2024-01-nicholas_conservatory/index.md) | 4 |
| [Brick Days Omaha, March 2024](../site_src/shows/2024-03-brick_days/index.md) | 21 |
| [Huntley, April 2024](../site_src/shows/2024-04-huntley/index.md) | 9 |
| [Palatine, May 2024](../site_src/shows/2024-05-palatine/index.md) | 16 |
| [Brick Days Omaha, April 2025](../site_src/shows/2025-04-brick_days/index.md) | 45 |
| [Villa Park, April 2025](../site_src/shows/2025-04-villa_park/index.md) | 30 |
| [Joliet, May 2025](../site_src/shows/2025-05-joliet/index.md) | 27 |
| [Brickworld Chicago, June 2026](../site_src/shows/2026-06-brickworld/index.md) | 39 |

Prior reviews record specific exclusions for Brick Days 2024 and Villa Park 2025. Exact-event
photo evidence is needed before using those frames. [SHOW_PHOTO_GAPS.md](SHOW_PHOTO_GAPS.md).

## Brickshelf show archive

Kevin K.'s ErasureMode collection supplies 172 show photos from five 2011 events. The local
reviews identify 472 additional views, mainly at Cantigny, Brickworld, and both Geneva shows.
The 149-page Brickshelf mirror also documents earlier shows in the ErasureMode, PepaQuin, and
Kenn collections. The show catalog now links to those albums alongside the existing media.

Event descriptions, contemporary announcements, and the dates captured by the camera establish
the recovered show dates. The 2007 Cantigny and 2008 Geneva and Glen Ellyn albums have dated
photographs from both show days. An exhibitor's notice confirms March 12 for the
[2005 La Grange show](../site_src/shows/2005-03-all_american_railroad/index.md).
The March 2010 Brickworld Indy folders remain leads for confirming the club's display.
[Contemporary La Grange notice](https://chicagoswitching.com/news/2005LagrangeShow/).

## Add a photo to the site

1. Match the original to an exact show or builder. Record the source, reuse basis, and credit in
   the private catalog. Keep publicity images with the promotion record.
2. Compare the frame against existing site photos and screen the full-size image for privacy.
3. Export a single, cleanly named WebP no larger than 1600 pixels on its longest edge. For a show
   photo, add it to the exact event in [show_media.yml](../data/show_media.yml), with dimensions,
   alt text, caption, and supported credit.

[HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md), [PHOTO_IMAGE_POLICY.md](PHOTO_IMAGE_POLICY.md),
[SITE_MAINTENANCE.md](SITE_MAINTENANCE.md#add-photos-and-diagrams).
