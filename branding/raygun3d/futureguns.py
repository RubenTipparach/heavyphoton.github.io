"""Futuristic long guns: one-piece shells, cut-through grips, open beams. No
scopes, rails or box magazines. HEAVY PHOTON runs the length of each.

    blender -b --factory-startup -P futureguns.py -- pulsar|wraith|leviathan|hexadrive OUT [the options in concepts.py]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import concepts  # noqa: E402
import logo_guns as lg  # noqa: E402
from cyber import *  # noqa: F401,F403,E402
from longguns import HERE, inlay, shrunk, wheel, word  # noqa: E402
from sketches import cast  # noqa: E402

ID = {"poly": "void", "ceramic": "body"}


def shell(name, pts, hw, mat, id_="body", holes=(), ch=.07, y=0):
    """A one-piece shell with see-through cutouts and crisp chamfers."""
    return plate(name, pts, hw, mat, id_, bevel=ch, segs=2, holes=holes, y=y)


def beam(x0, x1, z, r, tip=1.2):
    lathe("beam", [(x0, r), (x1 - tip, r, .2), (x1, .012), (x1, 0)], "plasma_hot", "glow", at=(0, 0, z), segs=48)


def ring8(x, z, r, w=.16, mat="raw", id_="body", t=.13):
    """An eight sided accelerator ring round the beam."""
    o = lathe("ring8", [(x, r - t), (x, r, .02), (x + w, r, .02), (x + w, r - t)], mat, id_, segs=8, closed=True, smooth=20)
    o.matrix_world = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(pi / 8, 4, "X")


def eye(x, z, r, y):
    """An eight sided sensor window, both sides."""
    for s in (-1, 1):
        at_side(lathe("rim", [(-.04, r), (.05, r, .015), (.07, r * .8), (0, r * .74)], "raw", "void", segs=8, smooth=20), x, z, y, s, pi / 8)
        at_side(lathe("eye", [(.0, r * .72), (.03, r * .6), (.035, 0)], "plasma", "glow", segs=8, smooth=20), x, z, y, s, pi / 8)


def glyph(i, cx, w, z0, z1, face, mat):
    """One letter of PHOTON, centred on cx."""
    d = [g for g in json.load(open(os.path.join(HERE, "og_letters.json")))["PHOTON"] if g["i"] == i]
    xs, ys = [p[0] for g in d for p in g["out"]], [p[1] for g in d for p in g["out"]]
    a, b, c, e = min(xs), max(xs), min(ys), max(ys)
    for s in (-1, 1):
        def f(q):
            return [(cx - s * ((x - a) / (b - a) - .5) * w, z1 - (y - c) / (e - c) * (z1 - z0)) for x, y in q]
        for g in d:
            plate("P%d" % i, f(g["out"]), .05, mat, ID.get(mat, "glow"), bevel=.012, segs=2, y=s * face, holes=[f(q) for q in g["holes"]])


def pulsar():
    """Pulse rifle: a swept shell, a lit chamber, rings floating on the beam."""
    cast("shell", [(-6.1, .95), (-5.2, 1.75), (1.5, 1.75), (2.45, 1.3), (2.45, .3), (-3.0, .3), (-3.7, .62), (-5.9, .62)], .46, .08, "ceramic", ch2=.13)
    word("HEAVY", -3.35, 1.75, .52, 1.48, .46)
    inlay([(-5.35, 1.12), (-3.75, 1.12), (-3.75, 1.0), (-5.45, 1.0)], .46)
    shell("frame", [(-6.2, .55), (-3.8, .55), (-3.1, .22), (2.6, .22), (2.6, -.35), (1.75, -1.0), (1.1, -1.5), (-.6, -1.62), (-1.0, -2.75), (-2.2, -2.6), (-1.75, -1.1), (-3.2, -.95), (-5.4, -1.75), (-6.2, -1.55)], .3, "blued", "dark",
          holes=[[(-2.0, -.2, .1), (-3.0, -.2, .1), (-3.75, .15, .1), (-5.7, .15, .1), (-5.7, -1.2, .12), (-3.2, -.55, .1), (-1.9, -.7, .1)],
                 [(1.35, -.2, .1), (-.35, -.2, .1), (-.5, -1.2, .12), (.85, -1.15, .12), (1.45, -.7, .1)]])
    cast("pad", [(-6.15, 1.0), (-6.4, .85), (-6.4, -1.5), (-6.15, -1.7)], .3, .05, "raw", "dark")
    lg.trig(.1, -.2, .6)
    cast("chamber", [(2.6, .36), (2.6, 1.3), (7.3, 1.3), (7.3, .36)], .33, .07, "beam", "glow")
    word("PHOTON", 2.95, 7.0, .47, 1.19, .33, accent="ceramic")
    cast("spar", [(1.9, 1.62), (2.5, 1.36), (7.5, 1.36), (9.9, 1.5), (9.2, 1.75), (2.2, 1.78)], .3, .05, "blued", "dark")
    cast("keel", [(2.5, .3), (7.5, .3), (9.3, .1), (8.4, -.12), (4.9, -.12), (4.2, -.6), (2.5, -.6)], .32, .06, "blued", "dark")
    inlay([(2.95, -.02), (4.2, -.02), (3.95, -.34), (2.95, -.34)], .32)
    beam(7.0, 11.4, .83, .16, 1.5)
    for x, r in ((7.45, .62), (8.05, .55), (8.65, .48), (9.25, .41)):
        ring8(x, .83, r, .22)


def wraith():
    """PDW: a closed wedge, HEAVY over a lit PHOTON, prongs for a nose."""
    cast("hood", [(-4.3, .95), (-3.4, 1.85), (4.4, 1.85), (6.5, .98), (6.5, .78), (-4.3, .78)], .5, .09, "ceramic", ch2=.15)
    word("HEAVY", -2.75, 3.6, .93, 1.68, .5)
    cast("belly", [(-4.3, .72), (6.4, .72), (5.3, -.12), (-3.7, -.12)], .42, .06, "blued", "dark")
    word("PHOTON", -2.35, 4.3, .02, .6, .42, "plasma_hot", accent="ceramic")
    shell("frame", [(-4.95, 1.25), (-4.4, 1.25), (-4.4, .72), (-3.75, -.1), (4.9, -.1), (4.2, -.6), (3.1, -.65), (2.5, -1.75), (1.6, -1.85), (1.15, -1.45), (-.4, -1.5), (-.8, -2.75), (-2.05, -2.65), (-1.6, -1.05), (-3.2, -.95), (-4.5, -1.55), (-5.1, -1.35)], .32, "poly", "dark",
          holes=[[(1.35, -.42, .08), (-.1, -.42, .08), (-.3, -1.12, .12), (1.2, -1.08, .12)], [(-1.85, -.42, .1), (-4.0, -.42, .1), (-4.55, .0, .1), (-4.55, -1.0, .1), (-3.2, -.62, .1), (-1.8, -.7, .1)]])
    lg.trig(.25, -.4, .5)
    cast("prongT", [(5.7, 1.12), (8.4, .82), (8.4, .74), (6.4, .74), (5.7, .8)], .3, .04, "raw")
    cast("prongB", [(5.2, .0), (8.4, .42), (8.4, .5), (6.2, .5), (5.6, .4)], .3, .04, "raw")
    beam(6.2, 8.9, .62, .1, 1.0)
    cast("crest", [(-2.9, 1.8), (-2.2, 2.2), (.9, 2.2), (2.6, 1.8)], .12, .04, "blued", "dark")
    inlay([(-2.0, 2.08), (.7, 2.08), (1.05, 1.98), (-2.15, 1.98)], .12)
    for i in range(3):
        inlay([(-4.05 + i * .28, .95 + i * .22), (-3.9 + i * .28, 1.12 + i * .22), (-3.2, 1.12 + i * .22), (-3.2, .95 + i * .22)], .5, "poly", "void", .02)
    inlay([(1.75, -.75), (2.55, -.75), (2.25, -1.35), (1.9, -1.42)], .32)


def leviathan():
    """Fork cannon: PHOTON hangs in the plasma between two long tines."""
    cast("body", [(-3.3, 1.35), (-2.5, 2.0), (1.9, 2.0), (2.7, 1.55), (2.7, -.45), (2.1, -.85), (-2.5, -.75), (-3.3, -.2)], .52, .1, "ceramic", ch2=.16)
    word("HEAVY", -2.75, 2.25, .38, 1.4, .52)
    inlay([(-2.2, 1.74), (1.6, 1.74), (1.75, 1.62), (-2.32, 1.62)], .52, "poly", "void")
    inlay([(-2.1, -.2), (.6, -.2), (.45, -.4), (-1.98, -.4)], .52)
    wheel("reactor", [(0, 1.3), (.3, 1.3, .05), (.46, 1.12, .05), (.46, .92), (.32, .88), (.32, 0)], "blued", "dark", -4.15, .55)
    wheel("rglow", [(.3, .9), (.4, .86), (.4, .62), (.3, .58)], "plasma_hot", "glow", -4.15, .55)
    wheel("rhub", [(.3, .56), (.48, .52, .04), (.48, .26), (.4, .22), (.4, 0)], "raw", "body", -4.15, .55)
    cast("tineT", [(2.4, 1.9), (8.6, 1.9), (11.0, 1.0), (10.9, .88), (9.0, 1.3), (2.4, 1.34)], .36, .07, "ceramic", ch2=.1)
    cast("tineB", [(2.4, -.2), (9.0, -.16), (10.9, .26), (11.0, .14), (8.8, -.75), (4.9, -.75), (4.2, -1.15), (2.0, -1.15)], .36, .07, "blued", "dark")
    cast("plasma", [(2.6, -.12), (2.6, 1.26), (8.7, 1.26), (10.3, .57), (8.7, -.12)], .17, .05, "beam", "glow")
    word("PHOTON", 3.05, 8.35, .14, 1.0, .17, accent="ceramic", h=.07)
    shell("frame", [(-3.0, -.6), (2.2, -.7), (1.7, -1.65), (-.2, -1.75), (-.6, -2.95), (-1.85, -2.85), (-1.4, -1.35), (-2.7, -1.2)], .3, "poly", "dark",
          holes=[[(1.45, -.98, .08), (.1, -.98, .08), (-.05, -1.42, .1), (1.2, -1.38, .1)]])
    lg.trig(.5, -.9, .42)
    shell("handle", [(-1.9, 1.95), (-1.2, 2.75), (2.4, 2.75), (3.7, 1.86)], .17, "blued", "dark", holes=[[(-1.2, 2.05, .06), (-.85, 2.45, .08), (2.25, 2.45, .08), (2.85, 2.05, .06)]], ch=.05)
    eye(2.35, .0, .17, .5)


def hexadrive():
    """Coil rifle: six floating blocks on the beam, one letter to each."""
    cast("shell", [(-4.7, .8), (-3.9, 1.72), (1.4, 1.72), (2.1, 1.3), (2.1, .3), (1.5, -.02), (-3.5, -.02), (-4.7, .4)], .47, .08, "ceramic", ch2=.14)
    word("HEAVY", -3.45, 1.6, .4, 1.36, .47)
    shell("frame", [(-4.4, 1.2), (-5.7, 1.35), (-6.2, 1.0), (-6.2, -1.45), (-5.6, -1.7), (-3.2, -.95), (-1.85, -1.1), (-2.3, -2.6), (-1.1, -2.75), (-.7, -1.6), (.95, -1.5), (1.6, -1.05), (2.2, -.35), (2.2, .05), (-3.4, .05), (-4.55, .5)], .31, "blued", "dark",
          holes=[[(-2.1, -.28, .1), (-3.7, -.28, .1), (-4.75, .15, .1), (-5.7, .3, .1), (-5.7, -1.15, .12), (-3.2, -.55, .1), (-2.0, -.7, .1)],
                 [(1.35, -.3, .1), (-.45, -.3, .1), (-.6, -1.2, .12), (.75, -1.12, .12), (1.3, -.75, .1)]])
    inlay([(-5.55, 1.02), (-4.85, .95), (-4.85, .82), (-5.55, .9)], .31)
    lg.trig(.05, -.28, .56)
    beam(1.9, 10.3, .86, .24, 1.6)
    for i in range(6):
        x, h, w = 2.4 + i * 1.02, .66 - i * .035, .42 - i * .018
        o = i == 2
        cast("block", [(x + .1, .86 + h), (x + .86, .86 + h), (x + .92, .86 + h - .12), (x + .82, .86 - h), (x + .06, .86 - h), (x, .86 - h + .12)], w, .07, "beam" if o else "ceramic", "glow" if o else "body", ch2=.1)
        glyph(i, x + .46, .56, .5, 1.22, w, "ceramic" if o else "poly")
        ring8(x + .9, .86, .4 - i * .02, .1, "raw", "void", .1)
    cast("spar", [(2.0, .12), (7.0, .2), (6.4, -.02), (4.6, -.12), (3.9, -.5), (2.0, -.5)], .28, .05, "blued", "dark")
    inlay([(2.4, -.06), (3.85, -.06), (3.6, -.32), (2.4, -.32)], .28)
    ring8(8.7, .86, .36, .3, "blued", "dark", .14)
    cast("fin", [(-2.6, 1.68), (-1.9, 2.1), (.2, 2.1), (1.5, 1.68)], .13, .04, "blued", "dark")
    eye(-4.15, .82, .16, .44)


concepts.GUNS = {"pulsar": (shrunk(pulsar), (1.5, 0, -.2), 11.2), "wraith": (shrunk(wraith), (1.15, 0, -.2), 9.4),
                 "leviathan": (shrunk(leviathan), (1.6, 0, 0), 10.8), "hexadrive": (shrunk(hexadrive), (1.25, 0, -.2), 10.8)}
if __name__ == "__main__":
    concepts.main()
