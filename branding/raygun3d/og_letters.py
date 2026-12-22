#!/usr/bin/env python3
"""Write og_letters.json: HEAVY and PHOTON as clean polygons, in the current
logo's own gun coordinates (genlogos.py), for og_gun.py to build in 3D."""
import json
import os
import re

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import lettering_alphabet as la

G = la.load()
K = 1.95                                    # the gun's scale in the wide lockup


def glyph(c):
    g = G.GLYPHS2[c]
    add = [Polygon(p) for p in g.get("polys", [])] + [box(x, y, x + w, y + h) for x, y, w, h in g.get("rects", [])]
    for d in g.get("paths", []):
        subs = [[tuple(map(float, q.split(","))) for q in re.findall(r"-?[\d.]+,-?[\d.]+", s)] for s in d.split("Z") if s.strip()]
        shape = Polygon(subs[0])
        for h in subs[1:]:
            shape = shape.symmetric_difference(Polygon(h))
        add.append(shape)
    return unary_union([a.buffer(.01, join_style=2) for a in add])


def word(text, sp, kern, fx, fy):
    x, out = 0.0, []
    for i, c in enumerate(text):
        s = glyph(c)
        for p in (s.geoms if s.geom_type == "MultiPolygon" else [s]):
            ring = lambda r: [(round(fx(x + a), 3), round(fy(b), 3)) for a, b in list(r.simplify(.05).coords)[:-1]]
            out.append({"c": c, "i": i, "out": ring(p.exterior), "holes": [ring(h) for h in p.interiors]})
        x += G.GLYPHS2[c]["w"] + sp + kern.get(i, 0)
    return out


B = G.BR
json.dump({"HEAVY": word("HEAVY", 5.9, {}, lambda x: 45 + .58 * x, lambda y: 89 + .4 * y),     # on the barrel's flat
           "photon": word("PHOTON", 29.6, {}, lambda x: 44 + .16 * x, lambda y: 128.5 + .175 * y),  # compact: on the side plate
           "PHOTON": word("PHOTON", B["wsp"], B["kern"], lambda x: (B["wtx"] + B["ws"] * x - 40) / K, lambda y: (B["wty"] + B["ws"] * y - 20) / K)},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "og_letters.json"), "w"))
print("OK")
