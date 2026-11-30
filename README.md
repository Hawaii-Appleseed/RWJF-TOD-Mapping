# RWJF TOD Mapping

Working maps for an overall assessment of the Waipahu TOD neighborhood around the Hōʻaeʻae (West Loch) and Pouhala (Waipahu Transit Center) rail stations on Oʻahu.

**Map:** https://hawaii-appleseed.github.io/RWJF-TOD-Mapping/

The map opens on the **Plan tracker**: what the 2014 Waipahu Neighborhood TOD Plan promised and what has happened since, drawn over parcels shaded by lot size. Each commitment opens with pictures: the plan's own illustrations of what it wanted, real places that have done the same thing, photos from 2014, and a 2022 aerial photo of the site today. The shading can be switched to zoning, the 2022 aerial photo, or turned off. Potential NOAH buildings are a layer you turn on. The **Neighborhood data** tab ([#data](https://hawaii-appleseed.github.io/RWJF-TOD-Mapping/#data)) holds the building permits, everyday services, station-area census profile and the NOAH building list.

This repository started as a copy of [Waipahu-TOD-NOAH](https://github.com/Hawaii-Appleseed/Waipahu-TOD-NOAH), which maps potential naturally occurring affordable housing (NOAH), older condo buildings, the TOD Special Districts, and ¼- and ½-mile station rings. It adds data from the Waipahu TOD report *Missed Connections*: building permits, everyday services, a station-area profile, zoning, and parcels shaded by lot size.

## Current contents

- `index.html`: the map page. It uses [Leaflet](https://leafletjs.com/) 1.9.4 and draws its own base layers, without map tiles.
- `waipahu_tod.json`: the map data. It holds no owner names.
- `data/permits/`: City building permits within ½ mile of the two stations, January 2014 to June 30, 2025. Four CSVs cover new buildings since the October 2017 rezoning, homes added, homes demolished and all permits. [The folder's README](data/permits/README.md) gives the source, method and counts. The map's permit layers read these same files.
- `data/services/`: 125 food stores, health care sites, schools, child care centers, parks and libraries, each with walking distances to the stations. It also has a table of what lies within a ½-mile walk of each station and a list of SNAP retailers that changed status since mid-2023.
- `data/station_area/`: the census profile of each station area (ACS 2020–2024), walkability and street reach, and zoned acres.
- `data/zoning/`: the City zoning districts in the map area (September 2023), colored by use group on the map, with acres of each district within ½ mile of each station and inside the TOD Special District.
- `data/parcels/`: the 2,024 land parcels in the station areas, with lot size and current zoning, as GeoJSON. GitHub draws the file as a map.
- `data/tracker/`: the **Plan tracker**, the map's opening view. It covers the 12 commitments of the 2014 Waipahu Neighborhood TOD Plan and related City decisions, such as housing targets, the Leoole Street main street, sidewalks, the Stream Walk and flood control. Each has its status as of November 2026 and a dated, sourced list of what has happened since. Statuses are edited in two CSVs; `scripts/build_tracker_map.py` builds the map shapes.
- `img/plan/`: illustrations from the 2014 plan used in the tracker's picture panels, rebuilt by `scripts/build_plan_images.py` from the City's own PDFs and web images.
- `img/elsewhere/`: openly licensed photos of places that have done what the plan promised, fetched with their credits from Wikimedia Commons by `scripts/build_example_photos.py`.

Each folder's README gives the sources and method. The map reads these same files.
- `scripts/`: the Python scripts that rebuild the NOAH data from City & County of Honolulu, State of Hawaiʻi, HART and HUD sources. The [Waipahu-TOD-NOAH README](https://github.com/Hawaii-Appleseed/Waipahu-TOD-NOAH#rebuilding-the-data) gives the run order and the NOAH definition.

Owner names and mailing addresses from the tax roll stay out of this repository.
