"""Direction sketches: long, slim, layered pistols that carry HEAVY on a slab
and fire the PHOTON beam. Rough on purpose; one gets refined once picked.

    blender -b --factory-startup -P sketches.py -- blaster|hammerhead|sixgun|splitrail OUT [the options in concepts.py]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import concepts  # noqa: E402
import cyber  # noqa: E402
import logo_guns as lg  # noqa: E402
import og_gun  # noqa: E402
from cyber import *  # noqa: F401,F403,E402

HERE = os.path.dirname(os.path.abspath(__file__))


def cast(name, pts, hw, ch, mat, id_="body", ch2=None, y=0):
    """og_gun's chamfered casting, in Blender units."""
    return og_gun.armour(name, [(x * 40 + 145, 107 - z * 40) for x, z in pts], hw * 40, ch * 40, mat, id_, y * 40, ch2=ch2 and ch2 * 40, bevel=.02)


def heavy(x0, x1, z0, z1, face, mat="poly", h=.05):
    """HEAVY, raised off both faces, filling a box."""
    d = json.load(open(os.path.join(HERE, "og_letters.json")))["HEAVY"]
    xs, ys = [p[0] for g in d for p in g["out"]], [p[1] for g in d for p in g["out"]]
    a, b, c, e = min(xs), max(xs), min(ys), max(ys)
    for s in (-1, 1):
        def f(q):
            return [((x0 + (x - a) / (b - a) * (x1 - x0)) if s < 0 else (x1 - (x - a) / (b - a) * (x1 - x0)), z1 - (y - c) / (e - c) * (z1 - z0)) for x, y in q]
        for g in d:
            plate("H" + g["c"], f(g["out"]), h, mat, "letter", bevel=.012, segs=2, y=s * face, holes=[f(q) for q in g["holes"]])


def rings(x0, x1, n, z, r, w=.1):
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        lathe("ring", [(x, r - .1), (x, r, .02), (x + w, r, .02), (x + w, r - .1)], "raw", "body", at=(0, 0, z), segs=64)


def blaster():
    """The detailed Nightwatch, with a bone slab over the barrel for HEAVY."""
    cyber.nightwatch(1.0)
    cast("slab", [(.98, .74), (.98, 1.62), (4.75, 1.62), (5.02, 1.36), (5.02, .74)], .6, .05, "ceramic")
    heavy(1.2, 4.72, .87, 1.47, .6)


def hammerhead():
    """All the mass up front: a big bone head with a slit muzzle, so the beam
    leaves the gun already at its own height."""
    plate("receiver", [(-2.0, .95, .1), (-1.7, 1.3, .1), (1.2, 1.3), (1.2, -.45), (.2, -.62, .1), (-1.4, -.7, .1), (-2.1, -.2, .2)], .4, "blued", "dark", bevel=.07)
    cast("spur", [(-1.5, 1.2), (-2.75, 1.62), (-2.85, 1.42), (-1.9, .85)], .2, .04, "raw")
    ribs(-1.35, .35, 9, 1.26, .12, .26)
    cast("head", [(.55, .98), (1.25, 1.8), (4.55, 1.8), (4.95, 1.5), (4.95, -.3), (4.55, -.62), (2.35, -.62), (1.75, -.05), (.55, .12)], .52, .1, "ceramic", ch2=.16)
    heavy(1.55, 4.7, .42, 1.42, .52)
    for z0, z1 in ((1.62, 1.3), (-.42, -.1)):
        cast("jaw", [(4.6, z0), (5.55, z0 - (.1 if z0 > 0 else -.1)), (5.7, z1), (4.6, z1)], .44, .06, "blued", "dark")
    plate("slit", [(4.9, 1.26), (5.12, 1.2), (5.12, 0), (4.9, -.06)], .16, "plasma_hot", "glow", bevel=.02)
    for z in (1.0, .6, .2):
        plate("fin", [(4.9, z + .03), (5.35, z + .03), (5.35, z - .03), (4.9, z - .03)], .4, "raw", "dark", bevel=.008)
    lathe("cell", [(.55, .2), (2.3, .2)], "plasma_hot", "glow", at=(0, 0, -.3), segs=48)
    rings(.7, 1.9, 4, -.3, .28)
    lg.port(-.75, .38, .4, .4)
    screws([(-1.6, .1), (.1, -.3), (.35, .95)], .08, .42)
    screws([(4.4, -.38), (2.5, -.38)], .08, .54)
    lg.grip((-1.35, -.6), (-2.55, -2.85), "amber")
    lg.guard([(.85, -.5), (.9, -1.0), (.6, -1.45), (.05, -1.62), (-.6, -1.55), (-1.6, -1.45)])
    lg.trig(-.35, -.6, .66)


def sixgun():
    """A photon revolver: six lit cells in a drum, a slab barrel over a tube."""
    plate("frame", [(-2.05, 1.15, .1), (-1.65, 1.62, .1), (1.05, 1.62, .04), (1.05, -.5, .1), (.3, -.74, .1), (-1.3, -.76, .1), (-2.05, -.25, .25)], .36, "blued", "dark", bevel=.07,
          holes=[[(-.85, 1.33, .06), (.68, 1.33, .06), (.68, -.33, .06), (-.85, -.33, .06)]])
    lathe("drum", [(-.8, 0), (-.8, .66, .05), (-.62, .78, .04), (.42, .78, .06), (.62, .6, .04), (.62, 0)], "raw", "body", at=(0, 0, .5), segs=96)
    for k in range(6):
        a = pi / 3 * k + pi / 6
        for n, r0, r, m, i in (("cell", .74, .135, "plasma_hot", "glow"), ("cup", .72, .18, "blued", "dark")):
            q = [(-.42, 0), (-.42, r), (.26, r), (.26, 0)] if n == "cell" else [(-.5, 0), (-.5, r, .02), (-.38, r, .02), (-.38, 0)]
            lathe(n, q, m, i, at=(0, -r0 * math.cos(a), .5 + r0 * math.sin(a)), segs=32)
            if n == "cup":
                lathe(n, [(.22, 0), (.22, r, .02), (.34, r, .02), (.34, 0)], m, i, at=(0, -r0 * math.cos(a), .5 + r0 * math.sin(a)), segs=32)
    cast("slab", [(1.0, .62), (1.0, 1.62), (5.05, 1.62), (5.3, 1.38), (5.3, .62)], .36, .06, "ceramic", ch2=.09)
    heavy(1.22, 5.0, .78, 1.45, .36)
    ribs(1.1, 5.0, 20, 1.6, .1, .12)
    cast("front", [(4.55, 1.62), (4.9, 1.98), (5.08, 1.98), (5.08, 1.6)], .06, .01, "raw")
    cast("rear", [(-1.6, 1.58), (-1.55, 1.92), (-1.35, 1.92), (-.9, 1.58)], .2, .03, "raw")
    cast("hammer", [(-1.85, 1.2), (-2.45, 1.75), (-2.62, 1.68), (-2.55, 1.5), (-2.1, .85)], .12, .02, "raw")
    lg.muzzle(5.28, 5.8, .42, 1.12)
    lathe("photon", [(1.05, .17), (4.7, .17)], "plasma_hot", "glow", at=(0, 0, .3), segs=48)
    rings(1.35, 4.2, 6, .3, .25)
    lathe("cap", [(4.6, .1), (4.6, .28, .04), (5.1, .28, .06), (5.1, 0)], "raw", "body", at=(0, 0, .3))
    cast("lug", [(1.0, .02), (4.9, .02), (4.9, -.12), (4.45, -.42), (1.0, -.42)], .28, .05, "poly", "dark")
    screws([(-1.65, .15), (.85, -.2), (-.2, -.55)], .08, .38)
    loft("grip", [(-1.3, -.45, .58, .4, 2.6), (-1.5, -1.1, .5, .39, 2.6), (-1.95, -1.85, .5, .4, 2.5), (-2.5, -2.5, .55, .42, 2.5), (-2.95, -2.9, .54, .4, 2.4)], "amber", "body", dome=(0, .4))
    lg.guard([(.72, -.55), (.76, -1.05), (.5, -1.5), (-.05, -1.68), (-.7, -1.58), (-1.55, -1.3)])
    lg.trig(-.35, -.66, .68)


def splitrail():
    """A slim railgun: the beam starts in the breech ring and runs the whole
    length of the gun between two rails."""
    plate("receiver", [(-2.15, .85, .1), (-1.8, 1.3, .1), (.3, 1.3), (.3, -.5), (-1.3, -.66, .1), (-2.1, -.3, .2)], .38, "blued", "dark", bevel=.07)
    cast("top", [(.1, .82), (.1, 1.3), (.45, 1.62), (5.7, 1.62), (6.3, 1.12), (6.3, .98), (5.9, .82)], .36, .06, "ceramic", ch2=.1)
    heavy(.75, 5.2, .95, 1.5, .36)
    cast("low", [(.1, .2), (5.3, .2), (5.75, .04), (5.3, -.22), (2.7, -.22), (2.1, -.6), (.1, -.6)], .32, .06, "blued", "dark")
    lathe("beam", [(-.2, .15), (5.9, .15, .3), (6.9, .01), (6.9, 0)], "plasma_hot", "glow", at=(0, 0, .51), segs=48)
    for x in (.0, .22):
        lathe("ring", [(x, .5), (x, .86, .03), (x + .13, .86, .03), (x + .13, .5)], "raw", "body", at=(0, 0, .5), closed=True)
    lathe("hot", [(.1, .3), (.1, .8), (.24, .8), (.24, .3)], "plasma_hot", "glow", at=(0, 0, .5), closed=True)
    for x in (1.9, 3.5, 5.0):
        cast("yoke", [(x, .9), (x + .24, .9), (x + .14, .1), (x - .1, .1)], .42, .03, "raw")
    ribs(-1.5, -.1, 8, 1.27, .12, .24)
    lg.port(-1.0, .42, .36, .38)
    screws([(-1.75, .1), (.45, -.4), (1.75, -.4)], .08, .38)
    lg.grip((-1.35, -.58), (-2.3, -2.85), "amber")
    lg.guard([(.6, -.52), (.65, -1.0), (.4, -1.45), (-.1, -1.62), (-.7, -1.55), (-1.55, -1.45)])
    lg.trig(-.4, -.6, .66)


concepts.GUNS = {"blaster": (blaster, (1.4, 0, -.7), 9.8), "hammerhead": (hammerhead, (1.4, 0, -.45), 9.8),
                 "sixgun": (sixgun, (1.45, 0, -.45), 9.8), "splitrail": (splitrail, (2.1, 0, -.45), 10.6)}
if __name__ == "__main__":
    concepts.main()
