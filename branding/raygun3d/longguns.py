"""Long guns: rifles and an SMG with the whole name along the body. HEAVY sits
on the receiver and PHOTON on the barrel section, as the current logo splits
gun and beam.

    blender -b --factory-startup -P longguns.py -- longhaul|buzzsaw|mantis|lancer OUT [the options in concepts.py]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import concepts  # noqa: E402
import cyber  # noqa: E402
import logo_guns as lg  # noqa: E402
from cyber import *  # noqa: F401,F403,E402
from sketches import HERE, cast, rings  # noqa: E402

K = .6                                          # modelled large, shot at pistol size


def word(key, x0, x1, z0, z1, face, mat="poly", accent=None, h=.05):
    """HEAVY or PHOTON, raised off both faces, filling a box."""
    d = json.load(open(os.path.join(HERE, "og_letters.json")))[key]
    xs, ys = [p[0] for g in d for p in g["out"]], [p[1] for g in d for p in g["out"]]
    a, b, c, e = min(xs), max(xs), min(ys), max(ys)
    for s in (-1, 1):
        def f(q):
            t = [((x - a) / (b - a), (y - c) / (e - c)) for x, y in q]
            return [(x0 + u * (x1 - x0) if s < 0 else x1 - u * (x1 - x0), z1 - v * (z1 - z0)) for u, v in t]
        for g in d:
            m = accent if accent and g["i"] == 2 else mat
            plate(key + g["c"], f(g["out"]), h, m, {"poly": "void", "ceramic": "body"}.get(m, "glow"), bevel=.012, segs=2, y=s * face, holes=[f(q) for q in g["holes"]])


def wheel(name, prof, mat, id_, x, z, segs=96):
    """A part turned about the Y axis, the same on both sides."""
    for s in (-1, 1):
        at_side(lathe(name, prof, mat, id_, segs=segs), x, z, 0, s)


def inlay(pts, face, mat="plasma_hot", id_="glow", d=.03):
    for s in (-1, 1):
        plate("inlay", pts, d, mat, id_, bevel=.01, segs=2, y=s * face)


def brake(x0, x1, z, r, n=3):
    o = lathe("brake", [(x0, r * .6), (x0, r * .85, .04), (x0 + .15, r, .04), (x1 - .1, r, .04), (x1, r * .88, .02), (x1, r * .55, .03), (x1 - .3, r * .5), (x1 - .3, 0)], "blued", "dark", at=(0, 0, z))
    st = (x1 - x0 - .55) / n
    for i in range(n):
        x = x0 + .3 + st * i
        c = plate("slot", [(x, z - r * .42), (x + st * .5, z - r * .42), (x + st * .7, z + r * .42), (x + st * .2, z + r * .42)], 2, None, "cutter", bevel=0)
        cut(o, c)
    lathe("throat", [(x0 + .2, r * .42), (x1 - .28, r * .42), (x1 - .27, 0)], "plasma_hot", "glow", at=(0, 0, z), segs=48)


def optic(x, z, l=2.0, r=.27):
    """A stubby scope on two mounts."""
    lathe("scope", [(x, r * .6), (x, r * 1.12, .03), (x + .35, r * 1.12, .04), (x + .55, r * .8, .05), (x + l - .75, r * .8, .05), (x + l - .5, r * 1.3, .05), (x + l, r * 1.3, .04), (x + l, r)], "blued", "dark", at=(0, 0, z))
    lathe("lens", [(x + l - .06, r * 1.05), (x + l - .04, 0)], "plasma", "glow", at=(0, 0, z), segs=48)
    lathe("eye", [(x + .04, 0), (x + .05, r * .8)], "orange", "glow", at=(0, 0, z), segs=48)
    for a in (.62, l - 1.0):
        cast("mount", [(x + a, z), (x + a + .3, z), (x + a + .36, z - r - .3), (x + a - .06, z - r - .3)], .2, .03, "raw", "dark")
    cast("turret", [(x + l * .42, z + r * .6), (x + l * .42 + .26, z + r * .6), (x + l * .42 + .26, z + r * 1.5), (x + l * .42, z + r * 1.5)], .13, .02, "raw", "dark")


def longhaul():
    """Assault rifle: the handguard is the photon chamber itself."""
    cast("upper", [(-2.9, .35), (-2.9, 1.1), (-2.5, 1.5), (2.3, 1.5), (2.3, .35)], .42, .06, "ceramic", ch2=.1)
    word("HEAVY", -2.5, 2.05, .53, 1.33, .42)
    plate("lower", [(-2.9, .3), (2.35, .3), (2.35, -.2, .06), (2.05, -.5, .06), (-.2, -.5, .1), (-.55, -.34, .1), (-2.5, -.34, .1), (-2.9, 0, .08)], .36, "blued", "dark", bevel=.05)
    cast("well", [(.3, -.3), (1.95, -.3), (2.05, -1.0), (.42, -1.0)], .34, .05, "raw", "dark")
    cast("mag", [(.52, -.85), (1.85, -.85), (2.0, -1.7), (2.42, -2.75), (1.2, -3.05), (.72, -1.85)], .25, .05, "poly", "dark")
    inlay([(1.0, -1.25), (1.22, -1.25), (1.36, -1.85), (1.72, -2.68), (1.5, -2.74), (1.14, -1.9)], .25)
    bar = [(2.45, .42), (2.45, 1.3), (7.65, 1.3), (7.65, .42)]
    cast("chamber", bar, .33, .06, "beam", "glow")
    word("PHOTON", 2.8, 7.3, .52, 1.2, .33, accent="ceramic")
    cast("toprail", [(2.25, 1.28), (2.25, 1.62), (7.7, 1.62), (8.05, 1.4), (8.05, 1.28)], .3, .05, "blued", "dark")
    ribs(-2.4, 7.4, 44, 1.5, .24, .16)
    cast("underrail", [(2.25, .44), (8.05, .44), (8.05, .24), (7.45, -.2), (4.9, -.2), (4.5, -.42), (2.25, -.42)], .38, .06, "blued", "dark")
    for i in range(5):
        inlay([(5.2 + i * .42, .14), (5.45 + i * .42, .14), (5.35 + i * .42, -.04), (5.1 + i * .42, -.04)], .38, "poly", "void")
    cast("clamp", [(7.62, 1.72), (8.02, 1.72), (8.12, 1.5), (8.12, .1), (7.9, -.2), (7.62, -.2)], .45, .06, "raw")
    cast("clampR", [(2.2, 1.6), (2.5, 1.6), (2.5, .3), (2.2, .3)], .45, .04, "raw")
    lathe("barrel", [(8.0, .24), (9.3, .2), (9.3, 0)], "raw", "body", at=(0, 0, .86))
    brake(9.15, 10.5, .86, .36)
    cast("foregrip", [(3.3, -.36), (4.2, -.36), (3.75, -1.35), (3.3, -1.45), (3.05, -1.2)], .2, .06, "poly", "dark")
    plate("stock", [(-2.85, 1.25), (-5.7, 1.38, .05), (-5.7, -1.15, .1), (-5.3, -1.2, .1), (-4.4, -.25, .15), (-2.85, -.1)], .22, "blued", "dark", bevel=.05,
          holes=[[(-3.3, .78, .08), (-5.2, .84, .08), (-5.2, -.45, .1), (-4.65, .12, .1), (-3.3, .3, .08)]])
    cast("cheek", [(-3.15, 1.2), (-3.0, 1.5), (-5.4, 1.62), (-5.55, 1.3)], .32, .06, "ceramic")
    cast("pad", [(-5.65, 1.55), (-5.95, 1.45), (-5.95, -1.2), (-5.65, -1.35)], .3, .05, "raw", "dark")
    optic(-1.9, 2.12, 2.4)
    screws([(-2.5, .08), (-.9, .02), (2.05, .05), (7.0, .12)], .08, .4)
    lg.port(-1.75, -.02, .16, .36)
    lg.grip((-1.3, -.4), (-2.05, -2.35), "amber")
    lg.guard([(.35, -.45), (.38, -.9), (.12, -1.18), (-.45, -1.26), (-1.45, -1.15)])
    lg.trig(-.4, -.42, .56)


def buzzsaw():
    """SMG: a fat dark shroud with PHOTON burning through it."""
    cast("upper", [(-2.35, .2), (-2.35, 1.0), (-1.9, 1.5), (2.15, 1.5), (2.55, 1.1), (2.55, .2)], .44, .06, "ceramic", ch2=.1)
    word("HEAVY", -1.95, 2.2, .42, 1.2, .44)
    plate("lower", [(-2.35, .15), (2.55, .15), (2.4, -.55, .06), (-.3, -.55, .1), (-.6, -.4, .1), (-2.0, -.4, .1), (-2.35, -.1, .1)], .37, "blued", "dark", bevel=.05)
    cast("shroud", [(2.7, -.05), (2.7, 1.32), (2.95, 1.55), (7.6, 1.55), (8.0, 1.2), (8.0, .25), (7.6, -.15), (2.95, -.15)], .56, .1, "blued", "dark", ch2=.2)
    word("PHOTON", 3.2, 7.5, .32, 1.1, .56, "plasma_hot", accent="ceramic")
    for i in range(9):
        x = 3.3 + i * .48
        plate("vent", [(x, 1.52), (x + .26, 1.52), (x + .34, 1.62), (x + .08, 1.62)], .3, "raw", "dark", bevel=.015)
        for s in (-1, 1):
            plate("glow", [(x + .28, 1.5), (x + .44, 1.5), (x + .44, 1.575), (x + .28, 1.575)], .26, "plasma", "void", bevel=0)
    lathe("collar", [(2.4, .3), (2.4, .62, .05), (2.75, .62, .05), (2.75, .3)], "raw", "body", at=(0, 0, .7), closed=True)
    lathe("muzzle", [(7.9, .2), (7.9, .5, .04), (8.35, .5, .06), (8.35, .32, .04), (8.15, .26), (8.15, 0)], "raw", "body", at=(0, 0, .7))
    lathe("mouth", [(8.17, .25), (8.24, .16), (8.25, 0)], "plasma_hot", "glow", at=(0, 0, .7), segs=48)
    cast("well", [(.75, -.4), (2.15, -.4), (2.25, -1.05), (.85, -1.05)], .34, .05, "raw", "dark")
    cast("mag", [(.98, -.9), (2.0, -.9), (2.42, -3.35), (1.38, -3.35)], .24, .05, "poly", "dark")
    for i in range(5):
        z = -1.35 - i * .38
        dx = (-.9 - z) * .17
        inlay([(1.22 + dx, z), (1.8 + dx, z), (1.83 + dx, z - .17), (1.25 + dx, z - .17)], .24)
    cast("handstop", [(3.1, -.1), (5.7, -.1), (5.4, -.42), (4.2, -.42), (3.75, -.95), (3.4, -.95)], .3, .07, "poly", "dark")
    for y in (-.24, .24):
        tube("wire", [(-2.2, y, .85), (-3.6, y, .85), (-4.6, y, .85)], .085, "raw")
        tube("wire2", [(-2.1, y, .0), (-3.3, y, -.05), (-4.6, y, -.55)], .085, "raw")
    cast("butt", [(-4.5, 1.3), (-4.85, 1.15), (-4.85, -1.0), (-4.5, -1.1), (-4.38, -.8), (-4.38, 1.1)], .34, .06, "blued", "dark")
    cast("rail", [(-1.7, 1.45), (-1.7, 1.62), (2.0, 1.62), (2.2, 1.45)], .2, .03, "blued", "dark")
    ribs(-1.6, 1.9, 15, 1.58, .12, .17)
    cast("hood", [(-.95, 1.66), (-.8, 2.3), (.5, 2.3), (.85, 2.05), (.85, 1.66)], .25, .05, "blued", "dark")
    plate("glass", [(.78, 1.78), (.9, 1.78), (.9, 2.05), (.78, 2.16)], .17, "plasma", "glow", bevel=.01)
    inlay([(-.6, 2.12), (.1, 2.12), (.05, 2.02), (-.57, 2.02)], .25, "led", "dark", .02)
    cast("bolt", [(.9, 1.27), (1.6, 1.27), (1.6, 1.42), (.9, 1.42)], .47, .03, "raw", "dark")
    screws([(-2.0, -.1), (.4, -.15), (2.2, -.1), (3.0, .1), (7.65, .1)], .08, .38)
    lg.grip((-1.15, -.45), (-1.9, -2.5), "amber")
    lg.guard([(.72, -.5), (.72, -1.0), (.42, -1.28), (-.2, -1.34), (-1.3, -1.2)])
    lg.trig(-.2, -.48, .58)


def mantis():
    """Bullpup: one swept shell, the magazine behind the grip, jaws up front."""
    cast("shell", [(-5.3, .85), (-4.85, 1.42), (-.35, 1.42), (.5, 1.05), (2.5, 1.05), (2.5, .2), (1.5, -.3), (-1.7, -.3), (-2.2, -.95), (-4.7, -1.1), (-5.3, -.75)], .46, .09, "ceramic", ch2=.14)
    word("HEAVY", -4.85, -.4, .28, 1.1, .46)
    cast("butt", [(-5.25, .95), (-5.6, .8), (-5.6, -.95), (-5.25, -1.0)], .36, .05, "raw", "dark")
    cast("under", [(-1.9, -.2), (2.6, .28), (2.6, -.1), (1.9, -.5), (-1.55, -.5)], .38, .05, "blued", "dark")
    cast("mag", [(-4.1, -.95), (-2.9, -.85), (-2.65, -2.3), (-3.95, -2.55)], .27, .05, "poly", "dark")
    inlay([(-3.75, -1.35), (-3.1, -1.3), (-3.0, -1.95), (-3.7, -2.1)], .27)
    lathe("cell", [(2.3, .28), (7.9, .28)], "plasma_hot", "void", at=(0, 0, .68), segs=48)
    cast("chamber", [(2.65, .3), (2.65, 1.06), (7.2, 1.06), (7.2, .3)], .33, .06, "beam", "glow")
    word("PHOTON", 2.9, 6.95, .38, .98, .33, accent="ceramic")
    cast("jawT", [(2.4, 1.04), (2.0, 1.4), (7.2, 1.4), (9.3, 1.02), (9.3, .92), (7.9, .92), (7.5, 1.04)], .32, .06, "blued", "dark")
    cast("jawB", [(2.4, .32), (7.5, .32), (7.9, .44), (9.3, .44), (9.3, .34), (7.3, -.12), (3.6, -.12), (3.1, -.5), (2.0, -.5)], .32, .06, "blued", "dark")
    lathe("spike", [(7.1, .3), (7.6, .2, .1), (9.0, .1), (9.7, 0)], "plasma_hot", "glow", at=(0, 0, .68), segs=48)
    for x in (7.25, 7.75):
        lathe("ring", [(x, .28), (x, .42, .03), (x + .16, .42, .03), (x + .16, .28)], "raw", "body", at=(0, 0, .68), closed=True)
    plate("carry", [(-2.7, 1.35), (-2.2, 2.12, .08), (2.3, 2.12, .08), (3.4, 1.36)], .2, "blued", "dark", bevel=.05,
          holes=[[(-1.95, 1.5, .05), (-1.7, 1.82, .05), (2.05, 1.82, .05), (2.55, 1.5, .05)]])
    ribs(-1.9, 2.1, 18, 2.1, .12, .15)
    lathe("sight", [(-1.5, .1), (-1.5, .2, .03), (1.6, .2, .03), (1.6, .1)], "raw", "body", at=(0, 0, 1.66), closed=True)
    lathe("sightlens", [(1.55, .17), (1.57, 0)], "plasma", "glow", at=(0, 0, 1.66), segs=32)
    inlay([(-1.7, -.02), (-.2, -.02), (-.35, -.16), (-1.6, -.16)], .46, "poly", "void")
    screws([(-4.95, -.75), (-2.4, -.55), (1.0, .7), (2.1, .55), (6.6, .1)], .08, .47)
    lg.port(1.55, .62, .2, .46)
    lg.grip((-.6, -.45), (-1.2, -2.3), "amber")
    lg.guard([(1.85, -.45), (1.75, -1.1), (1.3, -1.5), (.4, -1.62), (-.8, -1.5)])
    lg.trig(.25, -.46, .6)


def lancer():
    """Rail rifle: both words on one long blade, the beam running beneath."""
    cast("blade", [(-2.7, .5), (-2.7, 1.15), (-2.3, 1.58), (8.3, 1.58), (10.2, .84), (10.2, .74), (9.4, .5)], .38, .07, "ceramic", ch2=.11)
    word("HEAVY", -2.3, 1.95, .69, 1.41, .38)
    word("PHOTON", 2.6, 7.95, .69, 1.41, .38, accent="beam")
    plate("lower", [(-2.7, .45), (2.2, .45), (2.2, -.55, .08), (-.4, -.55, .1), (-.7, -.4, .1), (-2.3, -.4, .1), (-2.7, 0, .1)], .34, "blued", "dark", bevel=.05)
    lathe("beam", [(2.0, .17), (9.6, .17, .2), (11.0, .01), (11.0, 0)], "plasma_hot", "glow", at=(0, 0, .22), segs=48)
    rings(2.45, 8.9, 7, .22, .28, .14)
    cast("keel", [(2.1, -.02), (8.8, -.02), (9.6, -.12), (8.9, -.42), (5.0, -.42), (4.4, -.85), (2.1, -.85)], .3, .06, "blued", "dark")
    for i in range(6):
        inlay([(5.4 + i * .5, -.14), (5.65 + i * .5, -.14), (5.55 + i * .5, -.3), (5.3 + i * .5, -.3)], .3, "poly", "void")
    wheel("drum", [(0, 1.0), (.3, 1.0, .05), (.42, .86, .04), (.42, .62), (.34, .6), (.34, 0)], "blued", "dark", 1.35, -1.25)
    wheel("dring", [(.3, .62), (.38, .6), (.38, .46), (.3, .44)], "plasma_hot", "glow", 1.35, -1.25)
    wheel("dhub", [(.3, .4), (.46, .36, .03), (.46, .16), (.38, .14), (.38, 0)], "raw", "body", 1.35, -1.25)
    plate("stock", [(-2.6, 1.2), (-3.6, 1.2, .08), (-4.1, 1.45, .05), (-6.0, 1.45, .05), (-6.0, -.9, .06), (-5.55, -.95, .06), (-4.7, .1, .1), (-2.6, -.2)], .22, "blued", "dark", bevel=.05,
          holes=[[(-3.2, .8, .06), (-3.75, .85, .06), (-4.2, 1.08, .06), (-5.55, 1.08, .06), (-5.55, -.2, .08), (-4.95, .5, .08), (-3.2, .25, .06)]])
    cast("pad", [(-5.95, 1.6), (-6.25, 1.5), (-6.25, -.95), (-5.95, -1.05)], .3, .05, "raw", "dark")
    cast("riser", [(-1.9, 1.5), (-1.7, 1.75), (1.9, 1.75), (2.1, 1.5)], .18, .03, "blued", "dark")
    optic(-1.9, 2.22, 3.6, .3)
    screws([(-2.4, .1), (-.2, -.15), (1.9, .1), (4.2, -.6)], .08, .36)
    lg.port(-1.4, .02, .2, .34)
    lg.grip((-1.35, -.45), (-2.1, -2.4), "amber")
    lg.guard([(.3, -.5), (.3, -.95), (.05, -1.22), (-.5, -1.28), (-1.5, -1.15)])
    lg.trig(-.45, -.48, .56)


def shrunk(fn):
    def go():
        fn()
        bpy.context.view_layer.update()
        for o in list(bpy.data.objects):
            o.matrix_world = Matrix.Scale(K, 4) @ o.matrix_world
    return go


_mats, _cam = kit.materials, kit.camera


def materials():
    _mats()
    m = bpy.data.materials.new("beam")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (.01, .4, .6, 1), .3
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (.0, .5, .9, 1), .8
    M["beam"] = m
    cyber.worn("graphite", (.10, .115, .14), (.45, .46, .48), .4, .62, .45)


def camera(sc, loc, tgt, lens=70, ortho=None, res=(1600, 1000)):
    """A long gun wants a wide frame, seen a little more square on."""
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Khronos PBR Neutral", "None", -.25
    if not ortho:
        d = (Vector(loc) - Vector(tgt)).length
        loc = (tgt[0] + d * .4, tgt[1] - d * .88, tgt[2] + d * .2)
    return _cam(sc, loc, tgt, lens, ortho, (res[0], int(res[0] * .5)))


kit.materials, kit.camera = materials, camera
concepts.GUNS = {"longhaul": (shrunk(longhaul), (1.35, 0, -.1), 10.6), "buzzsaw": (shrunk(buzzsaw), (1.05, 0, -.25), 9.2),
                 "mantis": (shrunk(mantis), (1.2, 0, 0), 10.0), "lancer": (shrunk(lancer), (1.4, 0, 0), 11.0)}
if __name__ == "__main__":
    concepts.main()
