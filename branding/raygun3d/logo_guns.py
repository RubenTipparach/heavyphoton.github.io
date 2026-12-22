"""Logo cuts of the cyberpunk family: the same guns reduced to a few big
shapes, one trigger, nothing that disappears at badge size.

    blender -b --factory-startup -P logo_guns.py -- nightwatch|magistrate|switchblade|undertaker|sawbones OUT [...]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cyber  # noqa: E402
from cyber import *  # noqa: F401,F403,E402


def grip(p0, p1, resin, w=1.0):
    """One clean grip outline: a thumb hollow behind, a palm swell in front."""
    o, e = Vector(p0), Vector(p1)
    ln = (e - o).length
    u = (e - o).normalized()
    f = Vector((-u.y, u.x))

    def P(rows):
        return [((o + u * k + f * v * w).x, (o + u * k + f * v * w).y, r) for k, v, r in rows]
    plate("grip", P([(-.3, .56, 0), (.55, .5, 4), (ln * .52, .4, 5), (ln * .82, .45, 4), (ln, .6, .05), (ln, -.62, .05), (ln * .62, -.46, 5), (ln * .2, -.5, 4), (-.3, -.62, 0)]),
          .43, resin, "body", bevel=.2, segs=6)
    plate("butt", P([(ln - .04, .64, .05), (ln + .32, .72, .07), (ln + .32, -.76, .07), (ln - .04, -.67, .05)]), .48, "raw", "dark", bevel=.07)


def guard(pts):
    tube("guard", [(x, 0, z) for x, z in pts], .115, "raw", flat=1.5)


def trig(x, z, l=.72):
    loft("trigger", [(x, z, .17, .1, 3), (x + .08, z - l * .5, .14, .1, 3), (x + .3, z - l, .09, .09, 3)], "raw", "dark", dome=(0, .7))


def port(x, z, r, y, hub=0):
    for s in (-1, 1):
        at_side(lathe("ring", [(-.05, r), (.1, r, .04), (.15, r * .8, .03), (.04, r * .74)], "raw", "body", segs=96), x, z, y, s)
        at_side(lathe("glow", [(.02, r * .76), (.07, r * .7), (.08, 0)], "plasma", "glow", segs=72), x, z, y, s)
        if hub:
            at_side(lathe("hub", [(0, hub), (.14, hub, .04), (.14, 0)], "blued", "dark", segs=72), x, z, y, s)


def muzzle(x0, x1, r, z, glow=.62):
    lathe("muzzle", [(x0, r * .8), (x0, r, .05), (x1, r, .07), (x1, r * .7, .04), (x1 - .25, r * glow), (x1 - .25, 0)], "blued", "dark", at=(0, 0, z))
    lathe("mglow", [(x1 - .23, r * .58), (x1 - .18, r * .4), (x1 - .17, 0)], "plasma_hot", "glow", at=(0, 0, z), segs=48)


def nightwatch():
    """Slab barrel for HEAVY, photon tube under it for PHOTON."""
    plate("receiver", [(-2.1, 1.1, .1), (-1.78, 1.6, .06), (-1.7, 1.98, .06), (-1.42, 1.98, .06), (-.95, 1.6, .1), (.75, 1.6, .04), (.75, .54, .05), (1.2, -.12, .05), (1.2, -.86, .1), (-1.0, -.86, .1), (-1.6, -.98, .1), (-2.3, -.62, .12), (-1.95, .3, .3)],
          .52, "blued", "dark", bevel=.07)
    port(-.62, .4, .56, .52)
    plate("slab", [(.6, .56), (.6, 1.6), (4.55, 1.6), (4.75, 1.88, .05), (4.98, 1.88, .05), (5.05, 1.4, .1), (5.05, .56, .08)], .47, "raw", "body", bevel=.09)
    muzzle(5.07, 5.6, .46, 1.0)
    lathe("photon", [(.9, .23), (4.75, .23)], "plasma_hot", "glow", at=(0, 0, .19), segs=64)
    lathe("cap", [(4.65, .2), (4.65, .33, .05), (5.2, .33, .07), (5.2, .15), (5.1, 0)], "raw", "body", at=(0, 0, .19))
    plate("back", [(.8, -.2), (.8, .6), (4.8, .6), (4.8, -.2)], .06, "poly", "void", bevel=0)
    plate("rail", [(1.0, -.22), (5.3, -.22, .08), (5.3, -.46, .1), (4.8, -.86, .12), (1.0, -.86)], .42, "poly", "dark", bevel=.09)
    grip((-1.42, -.8), (-2.3, -3.0), "amber")
    guard([(.75, -.75), (.8, -1.2), (.55, -1.66), (.0, -1.85), (-.6, -1.82), (-1.5, -1.6)])
    trig(-.38, -.8)


def magistrate():
    """The long one: tube on top, hammer back, curved red grip."""
    plate("receiver", [(-1.9, 1.0, .1), (-2.3, 1.62, .1), (-2.72, 1.66, .06), (-2.68, 1.92, .06), (-2.1, 1.98, .15), (-1.45, 1.5, .1), (.85, 1.5, .08), (.85, -.45, .15), (.3, -.72, .15), (-1.0, -.82, .1), (-1.9, -.7, .15), (-2.05, -.1, .3)],
          .6, "blued", "dark", bevel=.08)
    for s in (-1, 1):
        plate("frame", [(-1.35, .98, .2), (.35, .98, .2), (.35, .02, .2), (-1.35, .02, .2)], .05, "raw", "body", bevel=.03, y=s * .6)
        plate("window", [(-1.17, .8, .12), (.17, .8, .12), (.17, .2, .12), (-1.17, .2, .12)], .06, "plasma", "glow", bevel=.02, y=s * .61)
    b = lathe("barrel", [(.7, .2), (.7, .56), (5.7, .56), (5.7, .2)], "raw", "body", segs=8, closed=True, smooth=20)
    b.matrix_world = Matrix.Translation((0, 0, .42)) @ Matrix.Rotation(pi / 8, 4, "X")
    bv = b.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = .03, 3, "ANGLE", math.radians(30)
    muzzle(5.72, 6.25, .64, .42, .6)
    lathe("photon", [(.95, .19), (4.9, .19)], "plasma_hot", "glow", at=(0, 0, 1.24), segs=64)
    lathe("capA", [(.7, 0), (.7, .24, .05), (1.15, .24, .06), (1.15, .1)], "blued", "dark", at=(0, 0, 1.24))
    lathe("capB", [(4.75, .1), (4.75, .28, .05), (5.25, .28, .07), (5.25, 0)], "blued", "dark", at=(0, 0, 1.24))
    plate("bed", [(1.0, .85), (1.0, 1.2), (4.9, 1.2), (4.9, .85)], .08, "poly", "void", bevel=0)
    loft("grip", [(-1.2, -.5, .62, .42, 2.6), (-1.4, -1.15, .54, .41, 2.6), (-1.8, -1.85, .52, .42, 2.5), (-2.38, -2.5, .56, .44, 2.5), (-2.9, -2.92, .54, .42, 2.4)],
         "ruby", "body", dome=(0, .45))
    guard([(.62, -.5), (.68, -1.05), (.4, -1.5), (-.15, -1.68), (-.8, -1.56), (-1.5, -1.3)])
    trig(-.35, -.66, .66)


def switchblade():
    """Two blades and a photon needle. The sharpest outline."""
    plate("receiver", [(-2.65, 1.2, .08), (-2.55, 1.5, .08), (1.0, 1.5, .06), (1.45, 1.05, .06), (1.45, .1, .06), (.9, -.8, .1), (-1.0, -.86, .1), (-1.65, -.98, .1), (-2.35, -.62, .12), (-1.95, .2, .25)], .47, "blued", "dark", bevel=.1)
    plate("bladeT", [(-.3, 1.36), (.05, 1.8, .08), (3.6, 1.8, .12), (6.2, 1.06, .02), (6.2, .98, .02), (1.1, .98), (.85, 1.36, .05)], .32, "raw", "body", bevel=.06)
    plate("bladeB", [(.2, -.86, .08), (3.0, -.86, .12), (5.5, .12, .02), (5.5, .2, .02), (1.1, .2), (.75, -.4, .05)], .32, "raw", "body", bevel=.06)
    lathe("housing", [(1.3, .36), (2.0, .36, .06), (2.0, 0)], "blued", "dark", at=(0, 0, .59))
    lathe("needle", [(1.95, .19), (3.6, .19, .4), (5.75, .015), (5.75, 0)], "plasma_hot", "glow", at=(0, 0, .59), segs=64)
    for s in (-1, 1):
        for i in range(3):
            x = -1.05 + .52 * i
            plate("bar", [(x, .95, .05), (x + .3, .95, .05), (x + .08, .1, .05), (x - .22, .1, .05)], .04, "plasma", "glow", bevel=.02, y=s * .48)
    grip((-1.42, -.8), (-2.35, -2.95), "ice")
    plate("guard", [(-1.3, -.7), (1.0, -.7), (1.05, -1.1, .1), (.4, -1.85, .12), (-1.75, -1.85)], .16, "raw", "dark", bevel=.05,
          holes=[[(-1.0, -.9), (.8, -.9), (.8, -1.05, .08), (.28, -1.63, .08), (-1.35, -1.63)]])
    trig(-.38, -.8, .68)


def undertaker():
    """A slab with three gashes of light and a blunt brake."""
    plate("receiver", [(-2.1, 1.2, .1), (-1.8, 1.62, .1), (.7, 1.62, .06), (.95, .6, .08), (.7, -.8, .1), (-1.0, -.86, .1), (-1.6, -.98, .1), (-2.3, -.62, .12), (-1.95, .3, .3)], .52, "blued", "dark", bevel=.07)
    sh = plate("shroud", [(.55, 1.5), (3.6, 1.5), (3.6, -.5), (.55, -.5)], .46, "raw", "body", bevel=.08)
    slots(sh, [1.12, 1.88, 2.64], -.08, 1.12, .4, .34)
    lathe("photon", [(.7, .42), (3.5, .42)], "plasma", "glow", at=(0, 0, .55), segs=72)
    plate("fill", [(.8, 1.3), (3.5, 1.3), (3.5, -.3), (.8, -.3)], .3, "plasma", "glow", bevel=0)
    plate("brake", [(3.45, 1.78, .1), (4.7, 1.78, .1), (5.15, 1.35, .1), (5.15, -.3, .1), (4.7, -.74, .1), (3.45, -.74, .1)], .58, "blued", "dark", bevel=.12)
    lathe("ring", [(5.17, .36), (5.17, .56, .03), (5.5, .56, .07), (5.5, .4, .04)], "raw", "body", at=(0, 0, .52), closed=True)
    lathe("lens", [(5.2, .42), (5.32, .25), (5.34, 0)], "plasma_hot", "glow", at=(0, 0, .52), segs=48)
    port(-.68, .4, .5, .52)
    grip((-1.42, -.8), (-2.3, -3.0), "amber")
    guard([(.5, -.7), (.58, -1.2), (.36, -1.66), (-.1, -1.85), (-.65, -1.82), (-1.5, -1.6)])
    trig(-.42, -.8)


def sawbones():
    """Snub: one big wheel, two fat barrels, light between them."""
    plate("receiver", [(-2.05, 1.1, .1), (-2.5, 1.55, .08), (-2.32, 1.88, .08), (-1.5, 1.66, .1), (.95, 1.66, .08), (.95, -.8, .1), (-1.0, -.86, .1), (-1.6, -.98, .1), (-2.3, -.62, .12), (-2.0, .2, .3)], .6, "blued", "dark", bevel=.08)
    port(-.55, .42, .86, .6, hub=.3)
    for z in (1.1, -.24):
        tube_r("tube", .8, 3.4, .48, z, "raw", "body", .13)
        lathe("bore", [(3.0, .36), (3.1, .2), (3.12, 0)], "plasma_hot", "glow", at=(0, 0, z), segs=64)
    plate("photon", [(.9, .26), (.9, .6), (3.02, .6, .05), (3.02, .26, .05)], .3, "plasma_hot", "glow", bevel=.04)
    grip((-1.4, -.8), (-2.15, -2.65), "amber")
    guard([(.62, -.75), (.68, -1.2), (.42, -1.64), (-.08, -1.82), (-.6, -1.78), (-1.45, -1.55)])
    trig(-.4, -.8, .68)


concepts.GUNS = {"nightwatch": (nightwatch, (1.55, 0, -.75), 9.6), "magistrate": (magistrate, (1.6, 0, -.65), 10.6), "switchblade": (switchblade, (1.7, 0, -.7), 10.4),
                 "undertaker": (undertaker, (1.45, 0, -.8), 9.4), "sawbones": (sawbones, (.45, 0, -.55), 8.0)}
if __name__ == "__main__":
    concepts.main()
