# Plan tracker: the 2014 Waipahu TOD plan, promised and done

What the City's Waipahu Neighborhood TOD Plan (adopted in 2014) and related City decisions committed to for the Hōʻaeʻae (West Loch) and Pouhala (Waipahu Transit Center) station areas, and what had happened by November 2026. The files were prepared by Hawaiʻi Appleseed Center for Law and Economic Justice. The **Plan tracker** is the opening view of the [RWJF TOD Mapping](https://hawaii-appleseed.github.io/RWJF-TOD-Mapping/) map.

Link to one commitment with its Goal ID, for example `#tracker/S2` for sidewalks.

## Files

| File | Rows | What it lists |
|---|---:|---|
| `plan_goals.csv` | 12 | One row per commitment: its theme, the plan's own words and page, a status, and a summary of what has happened. `Plain title` is the everyday wording shown in the list and the tour; the plan's own words still appear in each card. `Why it matters` is a one- or two-sentence plain explanation drawn from the report. The two housing goals also have a `Progress` and `Progress target` (homes permitted against the plan's 2030 target). |
| `plan_actions.csv` | 24 | One row per dated step under a commitment: what was done, approved, proposed or built instead. Each has one source and a link to it. `Goal ID` ties it to `plan_goals.csv`. |
| `plan_visuals.csv` | 26 | The pictures in each commitment's picture panel. `Tab` is `The plan` (the plan's illustrations of what it wants) or `In 2014` (the plan's photos and drawings of conditions then). Each row has the image file in `img/plan/`, its size, the plan's own caption where it has one, and the page it comes from. Rows that share a `Sequence` play in order with a slider (the plan's phasing figures). Every commitment also gets a `Today` tab, a 2022 aerial photo of its shapes, plus a Street View link at the `Street View point` in `plan_goals.csv`. |
| `elsewhere.csv` | 12 | The "Done elsewhere" photos: real places that have done what a commitment promises (Orenco Station, Ballston, Clarendon, Fruitvale, Octavia Boulevard, Ocean Parkway, Cheonggyecheon, the Saw Mill River, the San Antonio River Walk, and a Biki dock in Honolulu). You edit `Goal ID`, `Commons file`, `Caption`, `About` and `About link`. `scripts/build_example_photos.py` fills in the image file in `img/elsewhere/` and the photographer, license and Commons page. |
| `tracker_features.geojson` | 31 | Map shapes. Each feature's `id` is a Goal ID or an Action ID. `role` is `plan` (where the plan put the commitment, drawn dashed), `action` (a step, drawn solid) or `context` (the marsh and the floodway). `overview` says whether the shape shows before a commitment is picked. `approx` marks shapes drawn from a written description. |

**Statuses for commitments:** Done · Partly done · In the pipeline (approved, designed or out to bid, not built) · Changed course (the goal was met another way) · Little or no progress.

**Statuses for steps:** Done (moves the commitment forward) · In the pipeline · Related work (happened, but is not what the plan called for) · At odds with the plan (works against it).

**Totals as of November 2026:** 1 commitment done (TOD zoning), 1 partly done (sidewalks), 1 in the pipeline (Keawalau), 1 changed course (the parking district, replaced by the 2020 end of parking minimums near stations) and 8 with little or no progress.

## Method

- **Commitments.** The list and statuses follow Table 3 of Hawaiʻi Appleseed's *Missed Connections* report. Quotes and page numbers come from the plan's [Executive Summary](https://www.honolulu.gov/tod/wp-content/uploads/sites/73/2025/02/Waipahu_TOD_Plan_Exec_Summary.pdf). The bikeshare docks are from the report's review of the plan and are not in the Executive Summary. Keawalau is a City-approved project, not part of the plan.
- **Steps.** Each step cites one source: the City, HART, the State, FEMA, the developer, or news coverage. The sidewalk commitment also lists City Complete Streets projects in the station areas that the plan does not name (Māhoe Street, Waipiʻo Point Access Road, and the Managers Drive roundabout). These are marked in their text.
- **Housing counts** come from `data/permits/homes_added_2014_2025.csv`, the same files behind the map's permit layers.
- **Shapes.** Streets come from the map's own street layer, cut between the cross streets each project names. Approximate shapes:
  - the urban transit boulevard ("about two blocks around the West Loch Station," drawn as Farrington Highway within 0.22 mile of the station);
  - the Pouhala makai entrance (drawn at Farrington Highway and Mokuola Street);
  - the two Keawalau corners (the developer names corners, not parcels);
  - Māhoe Street and Waipiʻo Point Access Road, which run off the map.
- **Kapakahi Stream** comes from the DLNR Division of Aquatic Resources streams layer. FEMA's surface-water layer also has a "Kapakahi Stream #1," but that is a different stream in east Honolulu.
- **Flood zones** are FEMA's National Flood Hazard Layer (current effective maps), clipped to ½ mile of Pouhala station. The floodway shown is the part along Kapakahi Stream.
- **Pouhala Marsh** is the DLNR Division of Forestry and Wildlife sanctuary boundary.

- **Pictures.** Plan illustrations are cut from the full [Waipahu Neighborhood TOD Plan](https://www.honolulu.gov/tod/wp-content/uploads/sites/73/2025/02/Waipahu_TOD_Plan_Adopted.pdf) (printed page = PDF page − 6) and its Executive Summary, or taken from the sharper copies the City posts on its TOD station pages. Figures 21 and 22 (phasing, pp. 84 and 86) are cut into their six panels. `scripts/build_plan_images.py` rebuilds every file in `img/plan/`.
- **Photos from elsewhere.** Only openly licensed files from Wikimedia Commons are used: CC BY, CC BY-SA, CC0 or public domain, never NC or ND. The script refuses anything else, and the map shows each photo's photographer and license with links. Every caption states only what the linked Wikipedia article says about the project, checked in November 2026.
- **Aerial photo.** Maxar Vivid 2022 imagery, licensed to the U.S. Department of Agriculture and served by the Hawaiʻi Statewide GIS Program (`SoH_Imagery/Vivid_2022`). The license allows public display by nonprofits and bars commercial use. The map can also show it as a background ("2022 aerial photo" under Map layers).

## Updating

Change a status or add a step by editing the two CSVs. The map reads them directly, so a new step with no map shape needs no other change. To draw a new shape, add it to `scripts/build_tracker_map.py` under the step's Action ID, then run from the repository root:

```
python scripts/build_tracker_map.py
```

It needs Python 3 and shapely, and fetches the stream, marsh, bikeway and flood layers from the State GIS Program and FEMA.
