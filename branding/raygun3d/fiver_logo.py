#!/usr/bin/env python3
"""Flat logos of fivera (scifi.py), simplified, as clean SVG shapes.

Drawn in the same photo pixels scifi.py's px() takes, so every outline is the
3D model's own profile with the small parts merged or dropped. The letters are
the current logo's (og_letters.json). The words sit in panels cut along the
body's lines, or straight on the body.

    python3 fiver_logo.py [out dir]      default ../ (branding/)

The three chosen cuts, raygun-v3-*.svg, each for its own occasion:

  cyan     the main one: black gun, off-white border and HEAVY, the lights cyan
  bold     fewest details and the biggest name, for small sizes
  color    the 3D model's colours, flat, for patches and stickers

and two spare one-colour cuts, out/logo/fiver-*.svg:

  outline  black gun, off-white border and letters; reads on any background
  solid    off-white gun with black panels, for dark backgrounds
"""
import json
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union as U

HERE = os.path.dirname(os.path.abspath(__file__))
INK, BONE, CYAN = "#0B0E14", "#F2F0E9", "#3EE0FF"
HULL, GRIP, EMBER = "#3A4358", "#1E2533", "#FF7A3D"
WOOD, GRAIN = "#A8643A", "#74401F"
P = lambda *p: Polygon(p)
AXIS, TOP = 357, 297                        # barrel centre line; the straight spine


def soft(g, r=3):
    """Round the corners a little, outside and in."""
    return g.buffer(-r).buffer(2 * r).buffer(-r)


def word(key, x0, y0, x1, y1):
    d = json.load(open(os.path.join(HERE, "og_letters.json")))[key]
    g = U([Polygon(q["out"], q["holes"]) for q in d])
    a, b, c, e = g.bounds
    return affinity.affine_transform(g, [(x1 - x0) / (c - a), 0, 0, (y1 - y0) / (e - b), x0 - a * (x1 - x0) / (c - a), y0 - b * (y1 - y0) / (e - b)])


def up(*p):
    """The stock's points on the photo, raised as the model's stock is."""
    return P(*[(x, y - 51) for x, y in p])


def parts():
    """The gun in pieces, so the color cut can paint them."""
    s = {}
    s["stock"] = up((90, 348), (600, 348), (600, 420), (400, 424), (150, 582), (112, 600), (90, 592)).difference(up((150, 408), (262, 408), (268, 420), (150, 502)))
    s["pad"] = up((78, 364), (92, 348), (126, 348), (130, 590), (106, 606), (84, 600))
    s["cheek"] = box(126, TOP, 588, TOP + 16)
    s["hinge"] = box(586, TOP, 630, 458)
    s["receiver"] = P((628, 418), (628, TOP), (1012, TOP), (1030, 312), (1030, 418))
    lower = P((632, 408), (1028, 408), (1028, 512), (912, 512), (868, 592), (782, 592), (745, 566), (680, 522), (636, 458))
    s["lower"] = lower.difference(soft(P((786, 518), (888, 518), (856, 576), (792, 576), (768, 548)), 5))
    s["grip"] = P((692, 508), (772, 526), (712, 690), (620, 656), (630, 630), (642, 634))
    s["mag"] = P((940, 480), (962, 560), (988, 632), (1022, 712), (1046, 774), (1106, 750), (1082, 680), (1052, 602), (1028, 512), (1014, 470))
    s["foot"] = P((1040, 782), (1118, 748), (1130, 780), (1056, 814))
    s["barrel"] = U([box(1010, TOP, 1226, 418), P((1010, 408), (1258, 408), (1240, 434), (1010, 434))])
    s["collar"] = P((1218, 292), (1252, 292), (1258, 300), (1258, 414), (1252, 422), (1218, 422))
    s["fore"] = U([box(1104, 424, 1168, 600), P((1100, 424), (1172, 424), (1166, 470), (1106, 470))])
    s["strip"] = P((768, 300), (784, 285), (992, 285), (1016, 300))
    s["sensor"] = P((644, 300), (658, 271), (690, 261), (726, 261), (742, 279), (748, 300))
    s["fin"] = P((1204, 300), (1224, 271), (1228, 242), (1246, 238), (1250, 271), (1262, 300))
    arms, claws = [box(1250, AXIS - 36, 1290, AXIS + 36), box(1285, AXIS - 7, 1372, AXIS + 7)], []
    for k in (-1, 1):
        arms.append(P(*[(x, AXIS + k * y) for x, y in ((1250, 42), (1352, 42), (1352, 18), (1250, 18))]))
        claws.append(P(*[(x, AXIS + k * y) for x, y in ((1366, 41), (1398, 36), (1428, 17), (1428, 9), (1366, 14))]))
    s["arms"] = U(arms)
    s["hoop"] = box(1346, AXIS - 47, 1370, AXIS + 47)
    s["claws"] = U(claws)
    return s


TRIG = soft(P((818, 508), (846, 508), (838, 530), (842, 554), (832, 558), (824, 532)), 2)
CORE = P((1366, AXIS - 10), (1392, AXIS - 10), (1412, AXIS), (1392, AXIS + 10), (1366, AXIS + 10))
# The panels: the receiver's outline and the frame's, stepped in.
PANELS = [P((642, 406), (642, 309), (1006, 309), (1018, 318), (1018, 406)), P((650, 420), (968, 420), (968, 492), (694, 492), (664, 450), (650, 440))]
NAMES = [word("HEAVY", 660, 324, 1000, 391), word("PHOTON", 706, 435, 952, 477)]
BIG = [word("HEAVY", 640, 314, 1012, 400), word("PHOTON", 692, 424, 1002, 484)]


def lights():
    cells = []
    for t in range(5):
        a, b = .06 + t * .19, .20 + t * .19
        q = lambda s: (976 + s * 91 - 18 * s * (1 - s), 528 + s * 234)
        (ax, ay), (bx, by) = q(a), q(b)
        cells.append(P((ax, ay), (ax + 32, ay - 13), (bx + 32, by - 13), (bx, by)))
    coil = [P((x + 5, 316), (x + 19, 316), (x + 9, 402), (x - 5, 402)) for x in (1050 + i * 28.4 for i in range(6))]
    return {"cells": U(cells), "coil": U(coil),
            "arm": U([up((156, 379), (396, 379), (388, 391), (156, 391))] + [up(*[(x + 452 + i * 24, y) for x, y in ((0, 384), (13, 384), (6, 404), (-7, 404))]) for i in range(4)]),
            "brace": up((386, 420), (402, 420), (164, 572), (148, 574)),
            "fore": U([box(1104, y, 1168, y + 9) for y in (540, 562)]),
            "lamp": P((984, 436), (1010, 436), (1008, 474), (984, 478)),
            "sensor": P((672, 279), (684, 271), (716, 271), (724, 279)),
            "vents": U([P((x + 6, 289), (x + 20, 289), (x + 14, 297), (x, 297)) for x in range(806, 980, 34)])}


# The gap between the claws, dark and open at the front, so the bolt in it shows.
THROAT = P((1370, AXIS - 13), (1428, AXIS - 8), (1460, AXIS - 7), (1460, AXIS + 7), (1428, AXIS + 8), (1370, AXIS + 13))


def path(g):
    ring = lambda r: "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in list(r.simplify(.25).coords)[:-1]) + "Z"
    ps = [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > 4]
    return "".join(ring(p.exterior) + "".join(ring(i) for i in p.interiors) for p in ps)


def svg(name, layers, bounds, out):
    a, b, c, d = bounds[0] - 6, bounds[1] - 6, bounds[2] + 6, bounds[3] + 6
    body = "\n".join(f'  <path id="{i}" fill="{col}" fill-rule="evenodd" d="{path(g)}"/>' for i, col, g in layers)
    open(os.path.join(out, name + ".svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a:.0f} {b:.0f} {c - a:.0f} {d - b:.0f}" role="img" aria-label="Heavy Photon">\n{body}\n</svg>\n')


def grain(pad):
    """Wood grain down the butt pad: long lines that bow round a knot."""
    x0, y0, x1, y1 = pad.bounds
    lines = []
    for i, (f, a, b, w) in enumerate(((.20, .05, .62, 2.6), (.20, .70, .97, 2.6), (.42, .02, .90, 3.0), (.64, .10, .97, 3.0), (.84, .03, .40, 2.6), (.84, .52, .93, 2.6))):
        pts = []
        for k in range(41):
            v = a + (b - a) * k / 40
            bow = math.exp(-((v - .46) / .10) ** 2) * (-7 if f < .5 else 7) * (1 - abs(f - .53))
            pts.append((x0 + 2 + v * 6 + f * (x1 - x0 - 8) + bow + 1.2 * math.sin(9 * v + 2 * f), y0 + v * (y1 - y0)))
        lines.append(LineString(pts).buffer(w / 2))
    knot = affinity.scale(LineString([(x0 + 28.5, y0 + .46 * (y1 - y0) - 1), (x0 + 28.5, y0 + .46 * (y1 - y0) + 1)]).buffer(3), 1, 2.2)
    return U(lines + [knot]).intersection(pad)


def border(body, t):
    """The off-white edge, t wide. Closed up, so it leaves no slivers between the
    claws, but thin inside the trigger guard so the trigger stands clear."""
    guard = box(740, 505, 900, 600).intersection(U([Polygon(i) for g in getattr(body, "geoms", [body]) for i in g.interiors]))
    return U([body.buffer(t).buffer(4).buffer(-4).difference(guard.buffer(-6)), TRIG.buffer(4)])


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
    spare = os.path.join(sys.argv[1] if len(sys.argv) > 1 else HERE, "out", "logo")
    os.makedirs(spare, exist_ok=True)
    s, l = parts(), lights()
    small = ("arms", "hoop", "claws", "strip", "sensor", "fin")
    # Closed by 7 where the big parts meet, so no notch is left for the border to trace.
    main_ = soft(U([g for k, g in s.items() if k not in small]).buffer(7).buffer(-7))
    body = U([main_] + [soft(s[k], 1.5) for k in small]).buffer(2.5).buffer(-2.5)
    # Fill the two nicks left where the grip meets the frame and the front sight the collar.
    body = U([body, body.buffer(16).buffer(-16).intersection(U([box(655, 480, 725, 560), box(1240, 285, 1275, 325)]))])
    gun = U([body, TRIG])
    lit = U([l[k] for k in ("cells", "coil", "arm", "fore")])
    rims = U([p.difference(p.buffer(-5, join_style=2)) for p in PANELS])
    edge, thick = border(body, 9), border(body, 14)
    claws = soft(s["claws"], 1.5)
    # Cut flush with the muzzle, whose front differs with the border's width.
    muzzle = lambda e: e.intersection(box(1365, AXIS - 60, 1500, AXIS + 60)).convex_hull
    throat, wide = THROAT.intersection(muzzle(edge)), THROAT.intersection(muzzle(thick))
    tip = [("throat", INK, throat)]
    dark_gun = gun.difference(claws.buffer(.5))      # the border shows through as solid claws

    svg("raygun-v3-cyan", [("border", BONE, edge), ("gun", INK, dark_gun)] + tip + [("lights", CYAN, U([lit, CORE])), ("heavy", BONE, BIG[0]), ("photon", CYAN, word("PHOTON", 692, 430, 968, 484))], edge.bounds, out)
    svg("raygun-v3-bold", [("border", BONE, thick), ("gun", INK, dark_gun), ("throat", INK, wide), ("name", BONE, U(BIG)), ("coil", BONE, U([P((x + 6, 318), (x + 26, 318), (x + 14, 400), (x - 6, 400)) for x in (1064, 1110, 1156)]))], thick.bounds, out)
    white = U([s[k] for k in ("cheek", "collar", "claws", "foot", "strip")])
    dark = U([s["grip"], s["fore"]])
    inner = gun.buffer(-3)
    pad = s["pad"].buffer(-2).intersection(inner)
    white = white.difference(s["pad"].buffer(3))
    svg("raygun-v3-color", [("border", BONE, edge), ("back", INK, gun), ("hull", HULL, inner.difference(U([white, dark, s["pad"]]).buffer(3))), ("grips", GRIP, dark.intersection(inner)),
                            ("white", BONE, white.buffer(-2).intersection(inner)), ("wood", WOOD, pad), ("grain", GRAIN, grain(pad)), ("panels", INK, U(PANELS + [l["coil"].convex_hull.buffer(6), l["cells"].buffer(5).intersection(gun)])), ("throat", INK, throat.buffer(2.5).intersection(muzzle(edge))),
                            ("lights", CYAN, U([lit, l["sensor"], CORE])), ("embers", EMBER, U([l["brace"], l["lamp"]]).intersection(inner)), ("heavy", BONE, NAMES[0]), ("photon", CYAN, NAMES[1])], edge.bounds, out)
    svg("fiver-outline", [("border", BONE, edge), ("gun", INK, dark_gun.difference(lit))] + tip + [("panels", BONE, rims), ("name", BONE, U(NAMES))], edge.bounds, spare)
    svg("fiver-solid", [("gun", BONE, gun.difference(U([lit, l["vents"]] + PANELS))), ("panels", INK, U(PANELS)), ("name", BONE, U(NAMES))], body.bounds, spare)


if __name__ == "__main__":
    main()
