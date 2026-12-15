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
Most suburban fills follow the nearest reference towns listed in
[region_anchors.yml](../data/locations/region_anchors.yml). Their coordinates come from the Census
place points in [municipalities.yml](../data/locations/municipalities.yml). Library show records
determine the pins and highlighted districts.
[Census place coordinates](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2025.html)

The Library Map, venue maps, and Past Shows table share region colors in
[region_palette.py](../site_hooks/region_palette.py). The archive uses the light fills in both
themes and adds colors for regions outside the map. When changing the palette, compare the visible
tints along shared borders in both themes. The current county and suburb fills that share a
border differ by about 60 degrees or more in OKLCH hue after blending with the map background.
Chicago uses a slate fill and a heavier city-limit outline.

The [North and Northwest divides](../data/locations/northern_suburbs_divide.json) use
separate lines for Lake and Cook counties. In Lake County, the line connects US 45 at the
Wisconsin line with Milwaukee Avenue at Lake Cook Road. I-94 in Lake County falls on the
North side. In northern Cook County, the line follows I-294 from Lake Cook Road toward
Milwaukee Avenue, then turns east around Niles and Park Ridge. The route approximates the
Illinois transit regions in that stretch. It applies to the North and Northwest fills
above the latitude of the O'Hare terminals.
[Lake County street centerlines](https://hub.arcgis.com/datasets/lakecountyil%3A%3Astreet-centerlines)
&middot; [Illinois Tollway system map](https://agency.illinoistollway.com/travel-information/maps)
&middot; [Illinois transit regions](https://ilga.gov/documents/legislation/ilcs/documents/007036150K3A.13.htm)
&middot; [Census road centerlines](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/6)
&middot; [Census municipal boundaries](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4)

## North and Northwest municipalities

Use **Northwest Suburbs** for Niles and Park Ridge venue records, following their municipal
descriptions. Venue labels and highlighted host districts use the catalog region. When a
municipality describes itself as North Shore, use **North Suburbs** for its venues in this
two-region area.

This inventory covers the municipalities on the Libertyville-to-Park Ridge reference map,
including Arlington Heights and Elk Grove Village at the cropped edges. Long Grove is
included as a nearby west-edge reference. Techny is covered under Northbrook.
[Northbrook comprehensive plan](https://www.northbrook.il.us/DocumentCenter/View/1390/Element-9B---Future-Land-Use-Classifications-PDF#page=21)

The wording column distinguishes municipal descriptions from tourism or council affiliations
and other local usage. The fill column records the result at each Census representative
point. Update the fill column when a divide changes.

| Municipality | Published regional wording | Map fill at town point | Source |
| --- | --- | --- | --- |
| Arlington Heights | Northwest suburb in a village recruiting notice. | Northwest | [Village recruiting notice](https://static1.squarespace.com/static/5786e26a29687f5ef7b06742/t/6440791f4b99f84c91574b02/1681946911788/Arlington%2BHeights_Intern.pdf#page=1) |
| Buffalo Grove | Northwest suburbs in the village overview. | Northwest | [Village overview](https://vbg.org/Archive/ViewFile/Item/125#page=26) |
| Deerfield | Northern suburb. | North | [Village profile](https://www.deerfield.il.us/DocumentCenter/View/3928/FOIA---Brief-Description-of-Village-of-Deerfieldpdf#page=1) |
| Des Plaines | Northwest suburb. | Northwest | [City downtown strategy, agenda copy](https://play.champds.com/ATT/desplainesil/2025-02/c67d12ae4e522de36d0c06dba5ca355dacdd15e9.pdf#page=10) |
| Elk Grove Village | Northwest suburb in village and park district materials. | Northwest | [Park district recruiting notice](https://jobs.ilipra.org/jobs/14344-parks-planning-administrative-assistant.pdf#page=1) |
| Glencoe | North Shore. | North | [Village budget profile](https://cms6.revize.com/revize/glencoe/Documents/%20Government/Transparency%20Portal/Financial%20Documents/Budgets/Calendar%20Year%202022%20Annual%20Budget%20V3.pdf#page=18) |
| Glenview | North Shore. | North | [Village welcome guide](https://www.glenview.il.us/622/New-to-Town) |
| Highland Park | North Shore in city and chamber materials. | North | [Chamber community profile](https://www.chamberhp.com/welcome/) |
| Lake Bluff | North Shore. | North | [Village community profile](https://www.lakebluff.org/businesses/why-lake-bluff) |
| Lake Forest | North Shore lakefront community. | North | [City Council packet](https://cityoflakeforest.com/Document_center/Agendas%20and%20Minutes/City%20Council/2019/Agendas/CC_2019_12_02.pdf#page=85) |
| Libertyville | Northern suburb. | Northwest | [Village social profile](https://linktr.ee/libertyville_il) |
| Lincolnshire | Northern suburb. | North | [Village news release](https://www.lincolnshireil.gov/sitemedia/documents/departments-services/Administration/Press_Releases/2021/2021_07_29_36-Year%20Career%20Comes%20to%20a%20Close%20for%20Lincolnshire%27s%20Treasurer%20Finance%20Director.pdf#page=2) |
| Long Grove | Northwest suburb in public television coverage. | Northwest | [PBS Wisconsin profile](https://pbswisconsin.org/watch/john-mcgiverns-main-streets/long-grove-illinois-b1zslp/) |
| Morton Grove | Western part of the North Shore. | North | [Village comprehensive plan](https://www.mortongroveil.org/wp-content/uploads/Pages_from_Village_of_Morton_Grove_Comprehensive_Plan_Update_P1.pdf#page=9) |
| Mount Prospect | Northwest suburb. | Northwest | [Village history](https://www.mountprospect.org/community/about_mount_prospect/history.php) |
| Niles | Northwest suburb. | Northwest | [Village annual report](https://vniles.com/DocumentCenter/View/17205/Niles-Annual-Report-2025-for-Web-PDF#page=2) |
| Northbrook | North Shore. | North | [Village visitor guide](https://www.northbrook.il.us/547/Enjoy-Northbrook) |
| Northfield | North Shore. | North | [Village community page](https://northfieldil.org/31/Community) |
| Park Ridge | Northwest suburb in a City Council resolution. North suburb in its county plan annex. | Northwest | [City Council resolution](https://parkridge.granicus.com/MetaViewer.php?clip_id=2586&meta_id=120188&view_id=1#page=1), [County plan annex](https://www.cookcountyemergencymanagement.org/sites/g/files/ywwepo281/files/document/file/2024-12/Park%20Ridge%20Volume%202%20%20Cook%20County%20MJ-HMP%20Annex.pdf#page=1) |
| Prospect Heights | Northwest suburbs. | Northwest | [City request for proposals](https://www.prospect-heights.il.us/DocumentCenter/View/225#page=4) |
| Riverwoods | The village emphasizes its woodland setting. A mirrored village profile uses North Shore area. | North | [Village community page](https://www.riverwoods.gov/1313/Residents-Community), [Mirrored village profile](https://www.govserv.org/US/Riverwoods/1199236553439212/Village-of-Riverwoods) |
| Skokie | North Shore and north suburban in the village's strategy. | North | [Village economic strategy](https://www.skokie.org/DocumentCenter/View/12321/Skokie-Economic-Vitality-Strategy-2025pdf#page=5) |
| Vernon Hills | Northern suburb in local business usage. The village budget locates it north-northwest of Chicago. | Northwest | [Mellody Farm visitor guide](https://www.mellodyfarm.com/visit/), [Village budget](https://www.vernonhills.org/DocumentCenter/View/10227/FY25-Budget-Book-FINAL#page=15) |
| Wheeling | Northwest suburb in village economic development material. North Shore tourism bureau member. | Northwest | [Village economic development](https://choosewheeling.com/why-choose-wheeling/location), [Tourism bureau listing](https://www.choosechicago.com/listing/chicagos-north-shore-convention-and-visitors-bureau/) |
| Wilmette | North Shore. | North | [Village community page](https://www.wilmette.gov/31/Community) |
| Winnetka | North Shore. | North | [Village overview](https://www.villageofwinnetka.org/307/About-Winnetka) |

The Des Plaines River runs along the west side of Park Ridge, with Niles farther east.
The Cook County divide passes east of both municipalities.
[Park Ridge land-use map](https://parkridge.granicus.com/MetaViewer.php?clip_id=1703&meta_id=76526&view_id=1#page=8)

## Regional geometry and coverage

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
