"""Natural Earth (public domain, naturalearthdata.com) -> news_card/assets/maps.json

    python tools/build_maps.py FOLDER_WITH_THE_GEOJSON_FILES
    python tools/build_maps.py FOLDER_WITH_THE_GEOJSON_FILES large      -> news_card/assets/large/maps.json: the same, much finer, for maps as large as the card

Needs ne_10m_admin_0_countries, ne_50m_admin_0_countries, ne_10m_admin_0_disputed_areas, ne_10m_admin_1_states_provinces and
ne_10m_populated_places_simple (.geojson) and the Python package shapely.
Every shape is kept in degrees, longitude and latitude; news_card/maps.py projects it.
Natural Earth draws who holds a piece of land today. Where the United Nations see it differently, the maps follow them: see main()."""
import json
import sys
from pathlib import Path

from shapely import make_valid
from shapely.geometry import MultiPolygon, Point, Polygon, box, shape
from shapely.ops import nearest_points, unary_union

SOURCE, LARGE = Path(sys.argv[1]), "large" in sys.argv[2:]
OUT = Path(__file__).resolve().parents[1]/"news_card"/"assets"/("large/maps.json" if LARGE else "maps.json")
FINER = 5 if LARGE else 1                                   # so many times finer than the small maps
MIDDLE_EAST = "TUR SYR LBN ISR PSX JOR IRQ IRN KWT SAU BHR QAT ARE OMN YEM EGY CYP CYN".split()

# the land around each region, for maps that show it among its neighbours: boxes (lon, lat, lon, lat) larger than those maps, detail, least island
AROUND = {"afghanistan": ([(35, 5, 105, 62)], .02, .01), "middle_east": ([(-20, -35, 118, 76)], .06, .06), "asia": ([(-15, -48, 180, 84), (-180, -48, -135, 84)], .18, .8),
          "europe": ([(-75, -32, 122, 84)], .12, .4), "africa": ([(-75, -72, 105, 72)], .18, .8), "america": ([(-180, -84, -12, 84), (160, 50, 180, 84)], .26, 2)}

# the provinces of Afghanistan by the place of their centre: Pashto, Persian, English
PROVINCES = [
    ("کابل", "کابل", "Kabul", 69.17, 34.53), ("کندهار", "قندهار", "Kandahar", 65.71, 31.61), ("هرات", "هرات", "Herat", 62.20, 34.35),
    ("بلخ", "بلخ", "Balkh", 67.11, 36.71), ("ننګرهار", "ننگرهار", "Nangarhar", 70.45, 34.43), ("کندز", "کندز", "Kunduz", 68.86, 36.73),
    ("بدخشان", "بدخشان", "Badakhshan", 70.58, 37.12), ("تخار", "تخار", "Takhar", 69.53, 36.74), ("بغلان", "بغلان", "Baghlan", 68.71, 35.94),
    ("سمنګان", "سمنگان", "Samangan", 68.02, 36.26), ("جوزجان", "جوزجان", "Jawzjan", 65.75, 36.67), ("فاریاب", "فاریاب", "Faryab", 64.78, 35.92),
    ("سرپل", "سرپل", "Sar-e Pol", 65.93, 36.22), ("بادغیس", "بادغیس", "Badghis", 63.13, 34.99), ("غور", "غور", "Ghor", 65.25, 34.52),
    ("بامیان", "بامیان", "Bamyan", 67.82, 34.82), ("دایکندي", "دایکندی", "Daykundi", 66.13, 33.72), ("ارزګان", "ارزگان", "Uruzgan", 65.87, 32.63),
    ("هلمند", "هلمند", "Helmand", 64.37, 31.58), ("نیمروز", "نیمروز", "Nimroz", 61.86, 30.96), ("فراه", "فراه", "Farah", 62.11, 32.37),
    ("زابل", "زابل", "Zabul", 66.90, 32.11), ("غزني", "غزنی", "Ghazni", 68.42, 33.55), ("پکتیکا", "پکتیکا", "Paktika", 68.79, 33.18),
    ("پکتیا", "پکتیا", "Paktia", 69.22, 33.60), ("خوست", "خوست", "Khost", 69.92, 33.34), ("لوګر", "لوگر", "Logar", 69.05, 34.01),
    ("میدان وردګ", "میدان وردک", "Maidan Wardak", 68.86, 34.40), ("پروان", "پروان", "Parwan", 69.17, 35.01), ("کاپیسا", "کاپیسا", "Kapisa", 69.66, 35.02),
    ("پنجشېر", "پنجشیر", "Panjshir", 69.52, 35.31), ("لغمان", "لغمان", "Laghman", 70.20, 34.67), ("کونړ", "کنر", "Kunar", 71.10, 34.87),
    ("نورستان", "نورستان", "Nuristan", 70.92, 35.42)]


def read(name, keep=lambda p: True):
    return [(f["properties"], make_valid(shape(f["geometry"]))) for f in json.loads((SOURCE/f"{name}.geojson").read_text(encoding="utf-8"))["features"] if keep(f["properties"])]


def rings(geometry, detail, least=0):
    """[[lon, lat, lon, lat, ...], ...]: outer and inner rings, simplified; islands smaller than `least` square degrees are left out"""
    detail, least = detail/FINER, least/FINER
    geometry = geometry.simplify(detail)
    parts = [p for p in getattr(geometry, "geoms", [geometry]) if p.geom_type == "Polygon"]
    biggest = max(p.area for p in parts)
    out = []
    for p in parts:
        if p.area < least and p.area < biggest:
            continue
        for r in (p.exterior, *(i for i in p.interiors if abs(MultiPolygon([[i.coords, []]]).area) > max(least, detail*detail*9))):
            out.append([round(v, 3) for x, y in list(r.coords)[:-1] for v in (x, y)])
    return out


def main():
    fine = read("ne_10m_admin_0_countries", lambda p: p["CONTINENT"] in ("Asia", "Europe", "Africa"))
    facts = {p["ADM0_A3"]: (p, g) for p, g in read("ne_50m_admin_0_countries", lambda p: p["ADM0_A3"] != "ATA")}
    if LARGE:                                               # Afghanistan and its neighbours in full detail, so that no border is drawn twice
        facts.update({p["ADM0_A3"]: (p, g.simplify(.002)) for p, g in fine if p["ADM0_A3"] in ("AFG", "IRN", "PAK", "TKM", "UZB", "TJK")})
    argued = read("ne_10m_admin_0_disputed_areas")
    for held_by, owner, names, inside in (("RUS", "UKR", ["Crimea"], (34.1, 45.2)), ("ISR", "SYR", ["Golan Heights", "UNDOF Zone"], (35.78, 33.0)),
                                          ("MAR", "SAH", ["Morocco"], (-13, 27.1)), ("SOL", "SOM", None, (44.06, 9.56)), ("CYN", "CYP", ["Cyprus U.N. Buffer Zone"], (33.3, 35.3))):
        piece = unary_union([g.buffer(.02) for p, g in argued if p["NAME"] in (names or [])]+([] if held_by in ("RUS", "ISR", "MAR") else [facts[held_by][1].buffer(.02)]))
        facts[owner] = facts[owner][0], facts[owner][1].union(piece).buffer(.03).buffer(-.03)
        if held_by in ("RUS", "ISR", "MAR"):
            facts[held_by] = facts[held_by][0], facts[held_by][1].difference(facts[owner][1])
        else:
            del facts[held_by]
        if not facts[owner][1].contains(Point(inside)):
            raise SystemExit(f"{owner}: {inside} is missing")
    by = {code: g for code, (p, g) in facts.items()}
    land = lambda test: unary_union([g.buffer(.02) for p, g in facts.values() if test(p)]).buffer(-.02)
    of = lambda *names: lambda p: p["CONTINENT"] in names

    afghanistan = next(g for p, g in fine if p["ADM0_A3"] == "AFG")
    states = read("ne_10m_admin_1_states_provinces", lambda p: p["adm0_a3"] in ("AFG", "RUS"))
    parts = [g for p, g in states if p["adm0_a3"] == "AFG"]
    west = unary_union([g.buffer(.05) for p, g in states if p["adm0_a3"] == "RUS" and 0 < g.representative_point().x < 60])     # Russia up to the Urals
    provinces = []
    for ps, fa, en, x, y in PROVINCES:
        home = [g for g in parts if g.contains(Point(x, y))]
        if len(home) != 1:
            raise SystemExit(f"{en}: {len(home)} provinces at its place")
        provinces.append({"ps": ps, "fa": fa, "en": en, "at": [x, y], "shape": rings(home[0], .012)})
    if len(parts) != 34 or len({str(p["shape"][0][:6]) for p in provinces}) != 34:
        raise SystemExit("the provinces do not match")

    europe = land(lambda p: p["CONTINENT"] == "Europe" and p["ADM0_A3"] != "RUS").union(by["RUS"].intersection(west)).buffer(.03).buffer(-.03)
    europe = unary_union([g for g in europe.geoms if box(-25, 34, 70, 71.3).contains(g.centroid)])
    regions = {
        "afghanistan": rings(afghanistan, .01),
        "middle_east": rings(land(lambda p: p["ADM0_A3"] in MIDDLE_EAST), .05, .12),
        "asia": rings(unary_union([land(of("Asia")), by["RUS"].difference(west).intersection(box(50, 40, 180, 82).union(box(-180, 60, -165, 82)))]).buffer(.03).buffer(-.03), .16, 1.5),
        "europe": rings(europe, .1, .8),
        "africa": rings(land(of("Africa")), .14, 1.2),
        "america": rings(land(lambda p: p["CONTINENT"] in ("North America", "South America") and p["ADM0_A3"] != "GRL").intersection(box(-170, -57, -30, 84)), .22, 4),
        "world": rings(land(lambda p: p["CONTINENT"] != "Antarctica").intersection(box(-180, -57, 180, 84)), .5, 9)}
    around = {}                                             # beside every region: the outline of all land that is seen there, and the countries it belongs to
    for region, (boxes, detail, least) in AROUND.items():
        window = unary_union([box(*b) for b in boxes])
        near = {c: g for c, g in by.items() if g.intersects(window) and (region != "america" or facts[c][0]["CONTINENT"] not in ("Africa", "Europe") or c in ("ISL", "RUS"))}
        shapes = [g for p, g in fine if g.intersects(window)] if region == "afghanistan" else near.values()
        around[region] = {"shape": rings(unary_union([g.buffer(.01) for g in shapes]).buffer(-.01).intersection(window), detail, least), "countries": sorted(near)}
    capitals = {p["adm0_a3"]: [round(g.x, 2), round(g.y, 2)] for p, g in read("ne_10m_populated_places_simple") if p["adm0cap"] == 1}
    capitals["PSX"] = [35.20, 31.90]
    countries = {}
    for code, (p, g) in facts.items():
        middle, r = g.representative_point(), rings(g, .05, .02)
        at, drawn = capitals.get(code, [round(middle.x, 2), round(middle.y, 2)]), unary_union([make_valid(Polygon(list(zip(r[i][::2], r[i][1::2])))) for i in range(len(r))])
        if not drawn.contains(Point(at)):                   # a capital on the coast: the pin has to stand on the land of its own country as it is drawn
            inner = next(v for v in (drawn.buffer(-d) for d in (.06, .02, .005, 0)) if not v.is_empty)
            at = [round(v, 3) for v in nearest_points(inner, Point(at))[0].coords[0]]
        countries[code] = {"name": [p["NAME_EN"], p["NAME_FA"]], "at": at, "shape": r}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"regions": regions, "around": around, "provinces": provinces, "countries": countries}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(OUT.stat().st_size//1024, "KB", {k: sum(map(len, v))//2 for k, v in regions.items()}, sum(sum(map(len, c["shape"]))//2 for c in countries.values()))


main()
