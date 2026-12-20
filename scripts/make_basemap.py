"""Basemap and place names for the dashboard, built once from Natural Earth (public domain, via the
world-atlas package): the land outline in the Equal Earth projection as an SVG path, and the country at the
centre of every mascon, with the state for places in the United States (US Census Bureau boundaries, via the
us-atlas package). Usage: python scripts/make_basemap.py <world-atlas folder> [<us-atlas folder>]"""
import json, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))

A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = np.sqrt(3) / 2


def equal_earth(lon, lat):
    p = np.arcsin(M * np.sin(np.radians(lat)))
    p2 = p * p; p6 = p2 * p2 * p2
    x = np.radians(lon) * np.cos(p) / (M * (A1 + 3 * A2 * p2 + p6 * (7 * A3 + 9 * A4 * p2)))
    y = p * (A1 + A2 * p2 + p6 * (A3 + A4 * p2))
    return x, y


# names set by ISO 3166 numeric code; code 376 is part of Palestine
BY_CODE = {"376": "Palestine", "275": "Palestine"}


def decode(topo, name):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    sc, tr = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)

    def ring(ids):
        out = []
        for i in ids:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += a[1:] if out else a
        return out

    feats = []
    for g in topo["objects"][name]["geometries"]:
        polys = [g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", [])
        shapes = []
        for p in polys:
            rings = [ring(r) for r in p]
            if len(rings[0]) >= 4:
                shapes.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]).buffer(0))
        if shapes:
            name = BY_CODE.get(str(g.get("id")), (g.get("properties") or {}).get("name", ""))
            feats.append((name, unary_union(shapes)))
    return feats


def svg_path(geom, scale=1000.0):
    from shapely.geometry import MultiPolygon
    parts = []
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            lon, lat = np.array(r.coords).T
            x, y = equal_earth(lon, lat)
            xy = np.round(np.c_[x * scale, -y * scale]).astype(int)
            keep = np.r_[True, np.any(np.diff(xy, axis=0) != 0, axis=1)]
            xy = xy[keep]
            if len(xy) < 3: continue
            parts.append("M" + "L".join(f"{a},{b}" for a, b in xy) + "Z")
    return "".join(parts)


def main(src, us=None):
    from shapely.geometry import Point, MultiPolygon
    import null_model as nm
    # the land parts are drawn as they come, not merged: merging joins the two halves of Chukotka across the
    # date line into one ring that spans the whole map
    parts = []
    for _, g in decode(json.load(open(f"{src}/land-50m.json")), "land"):
        parts += list(getattr(g, "geoms", [g]))
    land = MultiPolygon([p.simplify(0.08, preserve_topology=True) for p in parts])
    land = MultiPolygon([p for p in getattr(land, "geoms", [land]) if p.area > 0.4 and p.bounds[3] > -58])   # Antarctica left out
    here = os.path.dirname(__file__)
    open(f"{here}/basemap_land.txt", "w").write(svg_path(land))

    countries = decode(json.load(open(f"{src}/countries-50m.json")), "countries")
    rename = {"W. Sahara": "Western Sahara", "Dem. Rep. Congo": "DR Congo",
              "Central African Rep.": "Central African Republic", "Bosnia and Herz.": "Bosnia and Herzegovina",
              "S. Sudan": "South Sudan", "Dominican Rep.": "Dominican Republic", "Eq. Guinea": "Equatorial Guinea",
              "Solomon Is.": "Solomon Islands", "Falkland Is.": "Falkland Islands", "Fr. S. Antarctic Lands": "",
              "United States of America": "United States", "Côte d'Ivoire": "Côte d'Ivoire"}
    countries = [(rename.get(n, n), g) for n, g in countries]
    U = pd.read_parquet(f"{nm.D}/units.parquet")
    rows = []
    for u, r in U.iterrows():
        pt = Point(r.lon, r.lat)
        hit = [n for n, g in countries if g.contains(pt)]
        if not hit:
            d = sorted((g.distance(pt), n) for n, g in countries)
            hit = [d[0][1]] if d[0][0] < 3 else [""]
        rows.append((int(u), hit[0]))
    out = pd.DataFrame(rows, columns=["mascon", "country"])
    out["state"] = ""
    if us:
        states = decode(json.load(open(f"{us}/states-10m.json")), "states")
        for i, r in out[out.country == "United States"].iterrows():
            pt = Point(U.loc[r.mascon, "lon"], U.loc[r.mascon, "lat"])
            d = sorted((g.distance(pt), n) for n, g in states)
            out.loc[i, "state"] = d[0][1] if d[0][0] < 3 else ""
    out.to_csv(f"{here}/place_names.csv", index=False)
    print("basemap:", os.path.getsize(f"{here}/basemap_land.txt"), "bytes;", len(rows), "places named")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
