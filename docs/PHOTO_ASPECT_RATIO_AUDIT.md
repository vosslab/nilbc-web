# Photo aspect ratio audit

Audit date: 2026-12-17. This is a snapshot of the public source assets, not a live inventory.
The [photo policy](PHOTO_IMAGE_POLICY.md#dimensions-and-encoding) prefers ratios from 9:16
through 16:9, accepts 1:2 through 2:1, and allows individually selected panoramas beyond that.
Ratios below are width divided by height.

## Scope and result

The dimension scan covered 2,089 raster files under `site_src/assets/images/`, including
artwork and other non-photographic assets. The photo-candidate directories contain 1,970
show `photos/` raster files, 56 club, venue, and builder raster files, and nine standards
raster files. These directory totals include some non-photographic material; they are not
counts of distinct photographs or proof that every file is used by a page.

Among show `photos/` files, 1,897 fall in the preferred range, 63 are acceptable outside
it, and ten fall outside the acceptable range. One of those ten is a floor-plan drawing,
leaving nine photographs. None of the club, venue, or builder images fall outside the range.
Two standards photographs also fall outside it. Of the 34 photo outliers in the initial scan,
five are panorama exceptions, three are individually approved exceptions, 23 now have
compliant crops, and three still need follow-up.
Artwork, instructional illustrations, SVG layouts, and the floor-plan drawing are outside
this photo-ratio audit.

The preferred and acceptable counts are dimension checks, not editorial reviews of every
composition or privacy assessment. The follow-up crops use the archived source where it was
available; the local review record identifies the source and crop coordinates. The archive
originals remain intact. Three existing photos still exceed the limits and need a fuller source,
a suitable replacement, or removal from public presentation.

## Recommended panorama exceptions

These unusually wide compositions show a connected display or setup scene that would lose
important context in a tighter crop. Each show-media record already preserves its full aspect
ratio on the page. The 1600-pixel maximum and other photo rules still apply.

| Image | Dimensions | Ratio | Reason |
| --- | ---: | ---: | --- |
| [club_railway_and_brick_guitar_2012.webp](../site_src/assets/images/shows/2012-06-brickworld/photos/club_railway_and_brick_guitar_2012.webp) | 1600 × 380 | 4.21 | Connected railway display across the room. |
| [springfield_town_panorama_2014.webp](../site_src/assets/images/shows/2014-06-brickworld/photos/springfield_town_panorama_2014.webp) | 1600 × 446 | 3.59 | Springfield scene spans the full frame. |
| [battle_of_heartlake_2016.webp](../site_src/assets/images/shows/2016-06-brickworld/photos/battle_of_heartlake_2016.webp) | 1600 × 500 | 3.20 | Complete Battle of Heartlake display. |
| [layout_bridge_church_2019.webp](../site_src/assets/images/shows/2019-03-brick_days/photos/layout_bridge_church_2019.webp) | 1600 × 540 | 2.96 | Bridge, church, and city share the layout. |
| [unpacking_models_beside_rail_yard_2019.webp](../site_src/assets/images/shows/2019-03-brick_days/photos/unpacking_models_beside_rail_yard_2019.webp) | 1600 × 459 | 3.49 | Wide setup scene connects builders and rail yard. |

## Individually approved exceptions

The maintainer approved these existing frames. The Sears Tower photograph fits the new 9:23
limit for tall buildings. The lattice tower is narrower than that limit; the joined-module
photo retains the full construction without adding carpet around it. Both are individually
approved exceptions.

| Image | Dimensions | Ratio |
| --- | ---: | ---: |
| [roger_snow_sears_tower_2011.webp](../site_src/assets/images/shows/2011-12-cantigny/photos/roger_snow_sears_tower_2011.webp) | 661 × 1600 | 0.41 |
| [area_51_lattice_tower_2017.webp](../site_src/assets/images/shows/2017-06-brickworld/photos/area_51_lattice_tower_2017.webp) | 440 × 1600 | 0.28 |
| [castle_joined_module.webp](../site_src/assets/images/standards/castle_joined_module.webp) | 493 × 1100 | 0.45 |

## Follow-up on the other 29 photographs

The 23 photographs below now meet the acceptable range. Most use a fuller crop from the
archived source; where the source was already a narrow frame, a tighter crop preserves the
main subject. The Nebraska portrait now includes the kneeling member in the full original.
Updated source and crop details are in
`LOCAL_ONLY/catalog/aspect_ratio_review_2026-12-17.jsonl`.

| Image | Previous dimensions | New dimensions |
| --- | ---: | ---: |
| [yellow_union_pacific_train_2005.webp](../site_src/assets/images/shows/2005-07-national_train_show/photos/yellow_union_pacific_train_2005.webp) | 974 × 323 | 630 × 323 |
| [brown_railway_viaduct_over_water_2006.webp](../site_src/assets/images/shows/2006-03-high_wheeler/photos/brown_railway_viaduct_over_water_2006.webp) | 720 × 312 | 720 × 369 |
| [passenger_trains_in_rail_yard_2010.webp](../site_src/assets/images/shows/2010-10-lego_kidsfest/photos/passenger_trains_in_rail_yard_2010.webp) | 1600 × 674 | 1600 × 821 |
| [lamplit_station_platform_2011.webp](../site_src/assets/images/shows/2011-12-cantigny/photos/lamplit_station_platform_2011.webp) | 1600 × 784 | 1600 × 821 |
| [city_of_new_orleans_exhibit_card_2015.webp](../site_src/assets/images/shows/2015-06-brickworld/photos/city_of_new_orleans_exhibit_card_2015.webp) | 941 × 406 | 941 × 482 |
| [illinois_central_baggage_car_and_guitarist_2015.webp](../site_src/assets/images/shows/2015-06-brickworld/photos/illinois_central_baggage_car_and_guitarist_2015.webp) | 720 × 269 | 720 × 369 |
| [springfield_krusty_burger_and_kwik_e_mart_2015.webp](../site_src/assets/images/shows/2015-06-brickworld/photos/springfield_krusty_burger_and_kwik_e_mart_2015.webp) | 1600 × 753 | 1600 × 821 |
| [tracks_past_town_and_farm_2016.webp](../site_src/assets/images/shows/2016-03-geneva_history_center/photos/tracks_past_town_and_farm_2016.webp) | 1600 × 687 | 1600 × 820 |
| [tracks_beside_storefronts_2016.webp](../site_src/assets/images/shows/2016-04-oak_lawn/photos/tracks_beside_storefronts_2016.webp) | 1600 × 654 | 1600 × 821 |
| [gymnasium_city_layout_2016.webp](../site_src/assets/images/shows/2016-05-choral_fundraiser/photos/gymnasium_city_layout_2016.webp) | 1600 × 762 | 1600 × 821 |
| [cornfield_best_landscaping_2019.webp](../site_src/assets/images/shows/2019-03-brick_days/photos/cornfield_best_landscaping_2019.webp) | 1600 × 779 | 1600 × 820 |
| [tower_on_rocky_shore_2024.webp](../site_src/assets/images/shows/2024-01-nicholas_conservatory/photos/tower_on_rocky_shore_2024.webp) | 436 × 960 | 492 × 960 |
| [nebraska_brick_days_group_portrait_2024.webp](../site_src/assets/images/shows/2024-03-brick_days/photos/nebraska_brick_days_group_portrait_2024.webp) | 1600 × 650 | 1600 × 1370 |
| [station_and_crossing_2024.webp](../site_src/assets/images/shows/2024-04-huntley/photos/station_and_crossing_2024.webp) | 1036 × 392 | 1036 × 532 |
| [tower_with_spire_2024.webp](../site_src/assets/images/shows/2024-04-huntley/photos/tower_with_spire_2024.webp) | 334 × 824 | 422 × 824 |
| [domed_tower_with_gargoyles_2024.webp](../site_src/assets/images/shows/2024-05-palatine/photos/domed_tower_with_gargoyles_2024.webp) | 555 × 1600 | 820 × 1600 |
| [flor_hotel_2024.webp](../site_src/assets/images/shows/2024-05-palatine/photos/flor_hotel_2024.webp) | 1600 × 753 | 1600 × 820 |
| [palatine_multi_track_train_yard_2024.webp](../site_src/assets/images/shows/2024-05-palatine/photos/palatine_multi_track_train_yard_2024.webp) | 1600 × 763 | 1600 × 821 |
| [brickworld_castle_woodland_2025.webp](../site_src/assets/images/shows/2025-06-brickworld/photos/brickworld_castle_woodland_2025.webp) | 1600 × 733 | 1600 × 821 |
| [godzilla_by_the_tracks_2025.webp](../site_src/assets/images/shows/2025-11-tinley_park/photos/godzilla_by_the_tracks_2025.webp) | 1600 × 668 | 1600 × 820 |
| [white_colonnade_2025.webp](../site_src/assets/images/shows/2025-11-tinley_park/photos/white_colonnade_2025.webp) | 679 × 1600 | 821 × 1600 |
| [aurora_club_group_2026.webp](../site_src/assets/images/shows/2026-03-aurora/photos/aurora_club_group_2026.webp) | 1600 × 747 | 1600 × 821 |
| [castle_farm_2026.webp](../site_src/assets/images/shows/2026-11-downers_grove/photos/castle_farm_2026.webp) | 1600 × 672 | 1600 × 821 |

## Still needs follow-up

These three existing photos remain outside the acceptable range. They are not counted as
panorama exceptions. Find a fuller source or a suitable replacement, or remove the image
from public presentation. Their current frames remain on the site pending that work.

| Image | Dimensions | Finding |
| --- | ---: | --- |
| [red_jet_display_2014.webp](../site_src/assets/images/shows/2014-10-crystal_lake/photos/red_jet_display_2014.webp) | 1088 × 444 | The archived source is already narrow; a compliant crop cuts off the aircraft. |
| [three_lit_city_towers_2016.webp](../site_src/assets/images/shows/2016-12-cantigny/photos/three_lit_city_towers_2016.webp) | 847 × 251 | A tighter crop loses one of the three towers; the fuller source brings prominent people into the frame. |
| [castle_standard_wall.webp](../site_src/assets/images/standards/castle_standard_wall.webp) | 1600 × 418 | The full wall and its end connections are needed for the instructions; no fuller source was found. |

## Method

Run `source source_me.sh && python3 devel/audit_image_sizes.py --json` and compare the
recorded pixel width and height against the inclusive policy boundaries. Review every raster
outlier visually to distinguish photographs from artwork and diagrams, and inspect wide
photos for panorama value. The audit includes local public source assets whether or not they
are currently referenced by a page. It does not inspect external images or certify source
rights, visitor privacy, or collection-wide subject uniqueness.
