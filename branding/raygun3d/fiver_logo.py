#!/usr/bin/env python3
"""Flat logo of fivern (scifi.py), simplified, as clean SVG shapes.

Drawn in the same photo pixels scifi.py's px() takes, so every outline is the
3D model's own profile with the small parts merged or dropped. The letters are
the current logo's (og_letters.json).

    python3 fiver_logo.py [out dir]      default out/logo

Two cuts: wide, and compact for small sizes (short stock, PHOTON's plate as
wide as HEAVY's, fewer slots). Each comes as
  outline  black gun with an off-white border, reads on any background
  solid    off-white gun with black plaques, for dark backgrounds
"""
import json
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union as U

HERE = os.path.dirname(os.path.abspath(__file__))
INK, BONE, CYAN = "#0B0E14", "#F2F0E9", "#3EE0FF"
P = lambda *p: Polygon(p)
AXIS = 357                                  # the barrel's centre line


def oct_(x0, y0, x1, y1, c):
    return P((x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c))


def soft(g, r):
    """Round the corners a little, outside and in."""
    return g.buffer(-r).buffer(2 * r).buffer(-r)


def word(key, x0, y0, x1, y1):
    d = json.load(open(os.path.join(HERE, "og_letters.json")))[key]
    g = U([Polygon(q["out"], q["holes"]) for q in d])
    a, b, c, e = g.bounds
    return affinity.affine_transform(g, [(x1 - x0) / (c - a), 0, 0, (y1 - y0) / (e - b), x0 - a * (x1 - x0) / (c - a), y0 - b * (y1 - y0) / (e - b)])


def gun(compact=False):
    """(solid shape, trigger, light details, plaques, words)"""
    k = .52 if compact else 1.0
    st = lambda *p: P(*[(588 - (588 - x) * k, y) for x, y in p])
    stock = U([st((90, 358), (160, 348), (400, 348), (424, 362), (600, 362), (600, 420), (400, 424), (150, 582), (112, 600), (80, 596), (80, 372))])
    stock = stock.difference(st((150, 414), (262, 414), (150, 498)) if not compact else st((165, 416), (292, 416), (165, 488)))
    lower = P((632, 408), (1028, 408), (1028, 512), (912, 512), (868, 592), (782, 592), (745, 566), (680, 522), (636, 458))
    lower = lower.difference(soft(P((786, 518), (888, 518), (856, 576), (792, 576), (768, 548)), 5))
    trig = soft(P((818, 508), (846, 508), (838, 530), (842, 554), (832, 558), (824, 532)), 2)
    grip = P((692, 508), (772, 526), (712, 690), (620, 656), (630, 630), (642, 634))
    mag = P((940, 480), (962, 560), (988, 632), (1022, 712), (1046, 774), (1042, 786), (1058, 814), (1130, 780), (1118, 750), (1106, 750), (1082, 680), (1052, 602), (1028, 512), (1014, 470))
    receiver = P((588, 458), (588, 300), (650, 297), (1008, 297), (1030, 312), (1030, 418), (636, 458))
    barrel = U([box(1010, 300, 1226, 418), oct_(1212, 292, 1258, 420, 10), P((1010, 408), (1258, 408), (1240, 434), (1010, 434))])
    fore = U([box(1104, 424, 1168, 600), P((1100, 424), (1172, 424), (1166, 470), (1106, 470))])
    # Kilo's nozzle: collar, two arms round a bare core, a hoop, the claws.
    nose = [box(1250, AXIS - 36, 1290, AXIS + 36), oct_(1346, AXIS - 47, 1370, AXIS + 47, 6)]
    for s in (-1, 1):
        nose += [P(*[(x, AXIS + s * y) for x, y in ((1250, 42), (1352, 42), (1352, 18), (1250, 18))]),
                 P(*[(x, AXIS + s * y) for x, y in ((1366, 41), (1398, 36), (1428, 17), (1428, 9), (1366, 14))])]
    nose.append(box(1285, AXIS - 7, 1372, AXIS + 7) if compact else P((1285, AXIS - 7), (1392, AXIS - 7), (1410, AXIS), (1392, AXIS + 7), (1285, AXIS + 7)))
    sights = U([Point(692, 286).buffer(21), P((652, 302), (664, 284), (720, 284), (732, 302)),
                P((1212, 300), (1220, 268), (1248, 268), (1256, 300)), Point(1234, 258).buffer(21).difference(Point(1234, 258).buffer(9 if not compact else 0))])
    body = U([soft(U([stock, lower, grip, mag, receiver, barrel, fore]), 3), *[soft(n, 2) for n in nose], sights])

    # Light details, few and large
    cut = []
    n, w = (4, 20) if compact else (6, 14)
    for i in range(n):
        x = 1050 + i * (156 - w) / (n - 1)
        cut.append(P((x + 5, 316), (x + w + 5, 316), (x + w - 5, 402), (x - 5, 402)))
    if not compact:
        for t in range(5):
            a, b = .06 + t * .19, .06 + t * .19 + .14
            q = lambda s, m: ((976, 528)[m] + s * (1072 - 976, 762 - 528)[m] - (18 * s * (1 - s) if m == 0 else 0))
            cut.append(P((q(a, 0), q(a, 1)), (q(a, 0) + 32, q(a, 1) - 13), (q(b, 0) + 32, q(b, 1) - 13), (q(b, 0), q(b, 1))))
        cut += [P((150, 372), (396, 372), (388, 384), (150, 384))]
        cut += [P(*[(x + 452 + i * 24, y) for x, y in ((0, 382), (13, 382), (6, 402), (-7, 402))]) for i in range(4)]
    cut += [box(1100, y, 1172, y + (12 if compact else 9)) for y in ((548,) if compact else (540, 562))]
    # Plaques and names
    if compact:
        plaques = [oct_(608, 306, 1022, 408, 14), oct_(608, 418, 1022, 498, 14)]
        words = [word("HEAVY", 634, 324, 996, 390), word("PHOTON", 636, 435, 994, 481)]
    else:
        plaques = [oct_(618, 308, 1022, 406, 14), oct_(668, 420, 976, 492, 12)]
        words = [word("HEAVY", 644, 325, 996, 389), word("PHOTON", 692, 436, 952, 476)]
    if compact:                             # the wider plate needs metal behind it
        body = U([body, soft(P((588, 400), (1036, 400), (1036, 502), (1024, 514), (606, 514), (588, 496)), 3)])
    return body, trig, U(cut), plaques, words


def path(g):
    ring = lambda r: "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in list(r.simplify(.25).coords)[:-1]) + "Z"
    ps = [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > 4]
    return "".join(ring(p.exterior) + "".join(ring(i) for i in p.interiors) for p in ps)


def svg(name, layers, bounds, out):
    a, b, c, d = bounds
    a, b, c, d = a - 6, b - 6, c + 6, d + 6
    body = "\n".join(f'  <path id="{i}" fill="{col}" fill-rule="evenodd" d="{path(g)}"/>' for i, col, g in layers)
    open(os.path.join(out, name + ".svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a:.0f} {b:.0f} {c - a:.0f} {d - b:.0f}" role="img" aria-label="Heavy Photon">\n{body}\n</svg>\n')


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "logo")
    os.makedirs(out, exist_ok=True)
    for compact in (False, True):
        n = "fiver-compact" if compact else "fiver-wide"
        body, trig, cut, plaques, words = gun(compact)
        t = 7 if compact else 5             # border weight
        rim = U([p.difference(p.buffer(-t, join_style=2)) for p in plaques])
        # Closed up, so the border leaves no slivers between the claws.
        edge = U([body.buffer(t + 4), trig.buffer(4)]).buffer(4).buffer(-4)
        body = U([body, trig])
        svg(n + "-outline", [("border", BONE, edge), ("gun", INK, body.difference(cut)), ("plaque-border", BONE, rim), ("name", BONE, U(words))], edge.bounds, out)
        # Solid: the gun turns light, and each plaque keeps its white border
        # by sitting in a dark well.
        well = U([p.buffer(t, join_style=2) for p in plaques])
        light = body.difference(cut).difference(well)
        svg(n + "-solid", [("gun", BONE, light), ("plaque", INK, well), ("plaque-border", BONE, rim), ("name", BONE, U(words))], body.bounds, out)


if __name__ == "__main__":
    main()
