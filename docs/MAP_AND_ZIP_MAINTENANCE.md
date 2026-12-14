# Maintain map and ZIP data

The venue record in [shows.yml](../data/shows.yml) identifies the host and its city. Add a Census
place point to [municipalities.yml](../data/locations/municipalities.yml) when the town is new.
The map draws a library appearance after its final public day. Set `include_on_library_map: true`
on a public library show to list it in the map and directory before the show ends.

Put a verified venue address, coordinates, and source in
[venue_locations.yml](../data/locations/venue_locations.yml). Coordinates are `[latitude,
longitude]`. Show pages use the same venue record for the mini map and Google Maps directions.
The ZIP finder measures distances to those points, and the library map uses them for building pins.
When the show venue is known only by town, set its `city` and `state` in the catalog.
The box labels the pin as a town center when the town is on the map. Keep the
historic address for an older show if a venue has moved, and use a town pin when the branch is
uncertain.

Show venue cards use the Chicagoland map for nearby venues and the Midwest map for points
outside that frame. The Midwest map uses the same longitude/latitude projection for the state
outlines and venue pins. [midwest_states.json](../data/locations/midwest_states.json) retains
the 12 Midwest states' rings from the Census 2025 1:20,000,000 KML, rounded to four decimal
places, with separate points for the state labels. The build serves both map assets locally.
[Census cartographic boundary files](https://www.census.gov/geographies/mapping-files/time-series/geo/carto-boundary.2025.html)

In [library_service_areas.json](../data/locations/library_service_areas.json), each service
area lists matching catalog venue IDs in `venues`. Match the library operator rather than
the town name. The map colors districts with listed shows by the venue's archive region.
Pins link to town or branch entries in the separate Library show directory. The boundary snapshot
is a simplified rendering of the [Illinois Broadband Office and Connected Nation's Library Districts layer](https://www.arcgis.com/home/item.html?id=675906ae06b5460296154760b7fb1367),
which requires attribution and disclosure of the derived change. The Nov. 28, 2026 snapshot
keeps shapes intersecting the original map frame, simplified at 0.001 degrees in WGS84.
The coverage map draws districts represented by library show records over paler regional fills.
McHenry, Kane, and Kendall follow the county outlines. Chicago follows the city outline.
The suburban fills follow the nearest reference towns listed in
[region_anchors.yml](../data/locations/region_anchors.yml). Their coordinates come from the Census
place points in [municipalities.yml](../data/locations/municipalities.yml). Library show records
determine the pins and highlighted districts.
[Census place coordinates](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2025.html)

For the northern suburbs, use Wheeling, Palatine, and Arlington Heights as Northwest examples.
Deerfield, Northbrook, Vernon Hills, and Libertyville are North examples. Use the town groups
to guide the approximate shading around the Des Plaines River and Milwaukee Avenue.
[North and Northwest reference map](https://www.spudart.org/blog/images/2005/chicago_suburb_map.jpg)

Use I-355 as a guide when assigning western venues in Cook and DuPage counties to a region.
Near West covers locations east of the tollway, including Oak Park, Villa Park, and Lombard.
Far West covers locations west of it, including Glen Ellyn, Wheaton, and Warrenville.
The same palette appears on map fills, library districts, and show cards.
[Illinois Tollway system map](https://agency.illinoistollway.com/travel-information/maps)

The renderer grows and shrinks each host shape in SVG viewBox units to close narrow gaps, fills
small enclosed pockets, and simplifies the remaining outlines. On refresh, keep the ring winding
and reviewed `venues` joins. The Johnsburg Public Library District was added from the same source
for the expanded northern frame. The rectangular map reaches the Wisconsin line on the north,
the westernmost boundary of Kane and Kendall counties on the west, Cook County on the east,
and just below Joliet and southern Kendall County on the south.
[Boundary source layer](https://services.arcgis.com/R0IGaIgf2sox9aCY/ArcGIS/rest/services/IL_Boundary_Layers/FeatureServer/11)
[Joliet city boundary source](https://services2.arcgis.com/RMSabPClYIvVQ6Si/arcgis/rest/services/PlanningPublic/FeatureServer)

The directory uses the same library show records as the map. Each card shows up to four recent
dates. Earlier dates open in a native disclosure. Geneva's shared pin opens
the town entry with separate cards for the James Street and Seventh Street buildings.

For ZIP search, use the host's official map or look up the host address in the
[Census Geocoder](https://geocoding.geo.census.gov/geocoder/). Add the verified point to
[venue_locations.yml](../data/locations/venue_locations.yml). The full schedule includes shows
whose distances are unavailable.

The checked-in [zip_centroids.csv](../data/locations/zip_centroids.csv) comes from Census
Gazetteer ZCTAs. To refresh it, export `GEOID`, `INTPTLAT`, and `INTPTLONG` as `zip,lat,lon` while
preserving five-digit ZIP strings. The [chicagoland_counties.json](../data/locations/chicagoland_counties.json)
file contains the exterior rings for Cook, DuPage, Kane, Kendall, Lake, McHenry, and Will counties.
[Census ZIP data](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2026.html) &middot;
[Census county outlines](https://www2.census.gov/geo/tiger/GENZ2025/kml/cb_2025_us_county_500k.zip)

The [local map geometry](../data/locations/chicagoland_context.json) supplies
Lake Michigan, the highway lines, and the Chicago label position. Boundary geometry uses
longitude, latitude pairs. Town and branch points use latitude, longitude.
Keep the simplified geometry in the repository so previews and Pages builds can draw
the map offline. The lake follows the western and southern shore of Lake Michigan from the
Natural Earth 1:10 million lakes layer. [Census incorporated places](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4) &middot;
[Natural Earth lakes](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/) &middot;
[Census interstates](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/0)

I-290 and I-355 use simplified Census interstate geometry. The map uses simplified CMAP
geometry for the Illinois Route 53 freeway from I-90 near Schaumburg to Lake Cook Road.
[CMAP major roads](https://services5.arcgis.com/LcMXE3TFhi1BSaCY/arcgis/rest/services/IRIS_Major_Roads/FeatureServer)
[IDOT Route 53 location map](https://apps.dot.illinois.gov/eplan/DESENV/042426/013-62Y34/PLANS/PL-62Y34-013.pdf#page=10)
