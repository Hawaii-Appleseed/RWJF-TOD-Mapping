"""Build the map shapes for the plan tracker.

Usage: python scripts/build_tracker_map.py   (run from the repository root)

Reads
  waipahu_tod.json                              streets, stations and TOD Special Districts already on the map
  data/permits/new_buildings_2017_2025.csv      new buildings on Farrington Highway since the 2017 rezoning
  data/parcels/station_area_parcels.geojson     the former Don Quijote parcel
and fetches
  State GIS: Kapakahi Stream (DLNR Division of Aquatic Resources streams), Pouhala Marsh Wildlife Sanctuary
             (DLNR reserves), the Leeward Bikeway (2022 State bikeways)
  FEMA National Flood Hazard Layer: 1%-annual-chance flood zones and floodways near Pouhala station

Writes
  data/tracker/tracker_features.geojson

Each feature's "id" is a Goal ID from data/tracker/plan_goals.csv or an Action ID from
data/tracker/plan_actions.csv. The map joins the two, so statuses and text are edited in the CSVs,
not here. "role" is "plan" (where the plan put the commitment), "action" (what was done or
proposed) or "context". "overview" says whether the shape shows before a commitment is picked, "approx" marks
locations drawn from a description rather than a surveyed line, and "look" gives flood zones and
the marsh their own colors.
"""
import csv
import json
import math
import time
import urllib.parse
import urllib.request

from shapely.geometry import LineString, MultiLineString, Point, mapping, shape
from shapely.ops import linemerge, substring, unary_union

OUT = "data/tracker/tracker_features.geojson"
STATE = "https://geodata.hawaii.gov/arcgis/rest/services"
NFHL = "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer/28/query"
MILE_DEG_LAT = 1609.344 / 111320


def query(url, **params):
    params = {"outSR": "4326", "f": "geojson", "outFields": "*", "returnGeometry": "true", **params}
    q = url + "?" + urllib.parse.urlencode(params)
    for i in range(4):
        try:
            with urllib.request.urlopen(q, timeout=120) as r:
                d = json.load(r)
            if "error" in d:
                raise RuntimeError(d["error"])
            return d["features"]
        except Exception:
            if i == 3:
                raise
            time.sleep(2 * (i + 1))


def rounded(geom, nd=6):
    if geom.geom_type == "GeometryCollection":  # clipping can leave stray points next to the lines or areas
        top = max(g.dimension for g in geom.geoms)
        geom = unary_union([g for g in geom.geoms if g.dimension == top and not g.is_empty])

    def walk(c):
        return [walk(x) for x in c] if isinstance(c[0], (list, tuple)) else [round(c[0], nd), round(c[1], nd)]
    g = mapping(geom)
    return {"type": g["type"], "coordinates": walk(g["coordinates"])}


def circle(lon, lat, miles, n=96):
    dy = miles * MILE_DEG_LAT
    dx = dy / math.cos(math.radians(lat))
    return LineString([(lon + dx * math.cos(2 * math.pi * k / n), lat + dy * math.sin(2 * math.pi * k / n))
                       for k in range(n + 1)]).convex_hull


def main():
    base = json.load(open("waipahu_tod.json", encoding="utf-8"))
    x0, y0, x1, y1 = base["extent"]
    extent = LineString([(x0, y0), (x1, y1)]).envelope
    stations = {s["name"].split(" ")[0]: s for s in base["stations"]}
    west, tc = stations["Hōʻaeʻae"], stations["Pouhala"]
    districts = {f["properties"]["name"].split(" ")[0]: shape(f["geometry"]) for f in base["districts"]["features"]}
    districts = {k: v.simplify(0.00001) for k, v in districts.items()}
    both = unary_union(list(districts.values()))

    def street(name):
        g = unary_union([shape(f["geometry"]) for f in base["streets"]["features"]
                         if (f["properties"]["name"] or "").strip() == name])
        return linemerge(g) if isinstance(g, MultiLineString) else g

    def corner(a, b):
        i = street(a).intersection(street(b))
        if i.is_empty:
            raise ValueError(f"{a} and {b} do not meet")
        return i if isinstance(i, Point) else i.centroid

    def part_near(line, *pts):
        if isinstance(line, LineString):
            return line
        return min(line.geoms, key=lambda g: sum(g.distance(p) for p in pts))

    def between(name, a, b):
        """The stretch of a street between two points (cross-street corners or line ends)."""
        line = part_near(street(name), a, b)
        return substring(line, line.project(a), line.project(b))

    def end_toward(name, start, key):
        line = part_near(street(name), start)
        ends = [Point(line.coords[0]), Point(line.coords[-1])]
        return min(ends, key=key)

    feats = []

    def add(fid, role, geom, label, overview=True, approx=False, **extra):
        feats.append({"type": "Feature", "properties": {"id": fid, "role": role, "label": label,
                                                         "overview": overview, "approx": approx, **extra},
                      "geometry": rounded(geom)})

    # Homes and land use
    add("H1", "plan", districts["Hōʻaeʻae"], "Hōʻaeʻae (West Loch) TOD Special District", overview=False)
    add("H2", "plan", districts["Pouhala"], "Pouhala (Waipahu Transit Center) TOD Special District", overview=False)
    add("H3", "plan", both, "TOD Special Districts adopted in 2017", overview=False)
    add("H4", "plan", street("LEOOLE ST"), "Leoole Street, the planned main street")
    farrington = street("FARRINGTON HWY")
    add("H5", "plan", farrington.intersection(both), "Farrington Highway inside the TOD Special Districts", overview=False)
    for r in csv.DictReader(open("data/permits/new_buildings_2017_2025.csv", encoding="utf-8-sig")):
        if r["On Farrington Highway"] != "Yes":
            continue
        aid = {"813615": "H5-1", "817601": "H5-2", "827202": "H5-3", "669": "H5-4"}.get(r["Permit number"])
        if aid:
            add(aid, "action", Point(float(r["Longitude"]), float(r["Latitude"])), r["Address"].title())
    parcels = json.load(open("data/parcels/station_area_parcels.geojson", encoding="utf-8"))
    donq = next(shape(f["geometry"]) for f in parcels["features"] if f["properties"]["tmk"] == "94047041")
    add("H4-2", "action", donq, "Former Don Quijote site, 94-144 Farrington Highway")

    # Keawalau: the developer names corners, not parcels, so mark each corner, nudged into its quadrant
    nudge = 25 / 111320
    kah, dep = corner("KAHUAILANI ST", "HIKIMOE ST"), corner("WAIPAHU DEPOT ST", "HIKIMOE ST")
    add("H6", "plan", Point(kah.x + nudge, kah.y + nudge), "Keawalau Phase I (133 homes for seniors): northeast corner of Kahuailani and Hikimoe streets", approx=True)
    add("H6", "plan", Point(dep.x + nudge, dep.y - nudge), "Keawalau Phases II and III (404 homes): southeast corner of Waipahu Depot and Hikimoe streets", approx=True)

    # Streets and walking
    wl = Point(west["lon"], west["lat"])
    add("S1", "plan", farrington.intersection(circle(west["lon"], west["lat"], 0.22)),
        "Farrington Highway about two blocks either side of Hōʻaeʻae station", approx=True)
    add("S1-1", "action", wl, "Hōʻaeʻae station kiss-and-ride", approx=True)
    add("S1-2", "action", corner("LEOKU ST", "LEOLUA ST"), "Leoku Street at Leolua Street")
    add("S2-1", "action", street("HIKIMOE ST"), "Hikimoe Street")
    add("S2-2", "action", corner("FARRINGTON HWY", "MOKUOLA ST"), "Farrington Highway at Mokuola Street, makai side", approx=True)
    hik = corner("WAIPAHU DEPOT ST", "HIKIMOE ST")
    add("S2-3", "action", between("WAIPAHU DEPOT ST", hik, end_toward("WAIPAHU DEPOT ST", hik, key=lambda p: p.y)),
        "Waipahu Depot Street, Hikimoe Street to the Pearl Harbor Bike Path")
    add("S2-4", "action", between("WAIPAHU ST", corner("WAIPAHU ST", "LEOWAHINE ST"), corner("WAIPAHU ST", "POUHALA RD")),
        "Waipahu Street, Leowahine Street to Pouhala Road")
    add("S2-5", "action", between("HONOWAI ST", corner("HONOWAI ST", "WAIPAHU ST"), corner("HONOWAI ST", "HOAEAE ST")),
        "Honowai Street, Waipahu Street to Hōʻaeʻae Street")
    mw = corner("MAHOE ST", "WAIPAHU ST")
    add("S2-6", "action", between("MAHOE ST", mw, end_toward("MAHOE ST", mw, key=lambda p: -p.y)),
        "Māhoe Street from Waipahu Street (Hina Street is off the map)", approx=True)
    wf = corner("WAIPIO POINT ACC RD", "FARRINGTON HWY")
    add("S2-7", "action", between("WAIPIO POINT ACC RD", wf, end_toward("WAIPIO POINT ACC RD", wf, key=lambda p: p.y)),
        "Waipiʻo Point Access Road from Farrington Highway", approx=True)
    add("S2-8", "action", corner("MANAGERS DR", "HIAPO ST"), "Managers Drive at Hiapo Street")

    # Biking
    station_pts = unary_union([wl, Point(tc["lon"], tc["lat"])])
    add("B1", "plan", station_pts, "Hōʻaeʻae and Pouhala stations", overview=False)
    add("B1-1", "action", station_pts, "Bicycle parking at both stations")
    bike = query(f"{STATE}/Transportation/MapServer/24/query", where="route_name LIKE 'LEEWARD BIKEWAY%'")
    add("B1-2", "action", unary_union([shape(f["geometry"]) for f in bike]).intersection(extent), "Leeward Bikeway (West Loch section)")

    # Stream and flooding
    # DAR streams, not FEMA's surface-water lines: FEMA's "Kapakahi Stream #1" is a different stream in east Honolulu
    stream = query(f"{STATE}/FreshWater/MapServer/1/query", where="stream_nam = 'Kapakahi' AND quadrangle = 'Waipahu'")
    kapakahi = linemerge(unary_union([shape(f["geometry"]) for f in stream])).intersection(extent)
    add("W1", "plan", kapakahi.simplify(0.00001), "Kapakahi Stream")
    marsh = query(f"{STATE}/Terrestrial/MapServer/1/query", where="name = 'POUHALA MARSH WILDLIFE SANCTUARY'")
    add("W1", "context", unary_union([shape(f["geometry"]) for f in marsh]).simplify(0.00002),
        "Pouhala Marsh Wildlife Sanctuary", look="marsh", source="Hawaiʻi DLNR Division of Forestry and Wildlife, via the State GIS Program",
        source_link="https://dlnr.hawaii.gov/wildlife/sanctuaries/pouhala/")
    ring = circle(tc["lon"], tc["lat"], 0.5)
    bx0, by0, bx1, by1 = ring.bounds
    flood = query(NFHL, where="SFHA_TF = 'T'", geometry=f"{bx0},{by0},{bx1},{by1}", geometryType="esriGeometryEnvelope",
                  inSR="4326", spatialRel="esriSpatialRelIntersects", outFields="FLD_ZONE,ZONE_SUBTY,DFIRM_ID")
    nfhl = "https://msc.fema.gov/portal/search?AddressQuery=Waipahu%2C%20HI"
    sfha = unary_union([shape(f["geometry"]) for f in flood]).intersection(ring).simplify(0.00002)
    near_kapakahi = kapakahi.buffer(0.0003)  # about 30 m; Waikele Stream's floodway is nearby too
    floodway = unary_union([shape(f["geometry"]) for f in flood if "FLOODWAY" in (f["properties"].get("ZONE_SUBTY") or "")
                            and shape(f["geometry"]).intersects(near_kapakahi)])
    add("W2", "plan", sfha, "FEMA 1%-annual-chance flood zone within ½ mile of Pouhala station", overview=False, look="flood",
        source="FEMA National Flood Hazard Layer", source_link=nfhl)
    if not floodway.is_empty:
        add("W2", "context", floodway.intersection(ring).simplify(0.00002), "FEMA floodway along Kapakahi Stream", look="floodway", source="FEMA National Flood Hazard Layer", source_link=nfhl)

    # Parking
    add("P1", "plan", both, "TOD Special Districts", overview=False)

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"type": "FeatureCollection", "features": feats}, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"{OUT}: {len(feats)} features, {sum(len(json.dumps(f['geometry'])) for f in feats) / 1000:.0f} KB of geometry")
    print(f"  flood zones: {len(flood)} FEMA polygons, floodway {'found' if not floodway.is_empty else 'none'}")


if __name__ == "__main__":
    main()
