"""Three raygun concepts, modelled in 3D before any logo is drawn.

    blender -b --factory-startup -P concepts.py -- bulldog|comet|breacher OUT \
        [--views hero,side,front,flat] [--samples 96] [--scale 1.0] [--save]

hero and front are beauty renders, side is the same model square on, and flat
is the side view as pure tones (bone / slate / cyan on alpha), which
silhouette.py traces into the vector silhouette."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: F401,F403,E402
import kit  # noqa: E402


def bulldog():
    """A fat snub: all reactor and muzzle, hardly any grip."""
    lathe("body", catmull([(-2.12, .55), (-1.85, .84), (-1.3, 1.17), (-.55, 1.38), (.15, 1.32), (.75, 1.06), (1.12, .9)], 8), "bone")
    lathe("belt", [(-.66, 1.2), (-.66, 1.46, .05), (-.34, 1.46, .05), (-.34, 1.2)], "gun", "dark")
    lathe("tail", [(-2.95, 0), (-2.95, .2, .06), (-2.62, .26, .04), (-2.62, .5, .06), (-2.46, .5, .06), (-2.46, .4), (-2.36, .4),
                   (-2.36, .72, .07), (-2.16, .72, .07), (-2.16, .55), (-2.0, .55)], "gun", "dark")
    torus("tailglow", -2.41, .42, .06, "plasma", "glow")
    lathe("neck", [(1.0, .84), (1.18, .98, .06), (1.36, .98, .06), (1.36, .6), (3.0, .6), (3.0, 0)], "gun", "dark")
    for i, x in enumerate((1.6, 1.99, 2.38, 2.77)):
        torus("rib%d" % i, x, .76 - .01 * i, .16, "bone", "body", squash=.8)
        if i < 3:
            torus("coil%d" % i, x + .195, .66, .07, "plasma", "glow")
    bell = catmull([(2.92, .74), (3.1, .84), (3.36, 1.1), (3.66, 1.42)], 8)
    lathe("bell", bell + [(3.74, 1.5), (3.84, 1.54), (3.95, 1.5), (3.98, 1.42), (3.94, 1.34)], "bone")
    lathe("throat", [(3.94, 1.35)] + catmull([(3.86, 1.3), (3.55, 1.05), (3.25, .72), (3.05, .5)], 6) + [(3.05, 0)], "gun", "dark")
    for i, (x, r) in enumerate(((3.72, 1.17), (3.5, .97), (3.32, .78))):
        torus("step%d" % i, x, r, .035, "steel", "dark")
    lathe("emitter", [(3.02, .34), (3.2, .34, .05), (3.2, .22), (3.42, .2)] + [(3.62 + .26 * -math.cos(a), .26 * math.sin(a))
          for a in [.7 + (math.pi - .7) * i / 12 for i in range(13)]], "plasma_hot", "glow")
    for s in (-1, 1):
        y = s * 1.09
        b = lathe("bezel", [(-.1, .56), (.16, .56, .06), (.2, .44, .04), (.12, .4), (.0, .38)], "steel", "dark", segs=72)
        b.matrix_world = Matrix.Translation((-1.24, y, .02)) @ Matrix.Rotation(s * (math.pi / 2 + .52), 4, "Z")
        g = lathe("port", [(.04, .4), (.12, .36), (.2, .22), (.22, 0)], "plasma", "glow", segs=48)
        g.matrix_world = b.matrix_world
    loft("grip", [(-.42, -.95, .62, .5, 2.3), (-.68, -1.55, .48, .38, 2.5), (-.98, -2.15, .47, .37, 2.6), (-1.28, -2.68, .56, .4, 2.6)],
         "grip", "dark", dome=(0, .35))
    loft("butt", [(-1.235, -2.62, .6, .44, 2.6), (-1.32, -2.76, .62, .46, 2.6)], "bone", dome=(.12, .5))
    for i in range(5):
        t = i / 4
        x, z = -.62 - .5 * t, -1.5 - .88 * t
        loft("rib", [(x, z, .48, .4, 2.5), (x - .025, z - .05, .48, .4, 2.5)], "grip", "dark", dome=(.1, .1))
    tube("guard", [(.62, 0, -1.05), (.78, 0, -1.45), (.6, 0, -1.92), (.1, 0, -2.12), (-.45, 0, -2.02), (-.8, 0, -1.85)], .085, "gun", flat=1.7)
    loft("trigger", [(-.02, -1.2, .13, .09, 2.4), (.08, -1.5, .1, .09, 2.4), (.26, -1.78, .07, .08, 2.4)], "steel", "dark", dome=(0, .8))
    plate("fin", [(.42, 1.12), (-.62, 2.28, .5), (-1.72, 2.42, .1), (-1.36, 1.85, .5), (-1.42, .95)], .1, "bone", bevel=.07)
    plate("finroot", [(.55, 1.1), (.3, 1.42, .06), (-1.3, 1.42, .08), (-1.55, .95)], .2, "gun", "dark", bevel=.05)
    bolts("b", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((.35, 1.12, .62), (.35, 1.12, -.6), (.1, 1.3, 0))], .07)


def comet():
    """One S-curve from butt to tip, like a duelling pistol."""
    secs = [(-3.72, -2.3, .4, .3, 2.2), (-3.4, -1.75, .31, .27, 2.2), (-2.88, -1.08, .36, .31, 2.2), (-2.1, -.42, .56, .45, 2.2),
            (-1.15, -.06, .84, .66, 2.2), (-.15, .02, .86, .7, 2.2), (.75, 0, .62, .56, 2.1), (1.45, 0, .4, .4, 2)]
    rows = catmull(secs, 10)
    loft("grip", rows[:24], "grip", "dark", sub=1, dome=(0, 0))
    loft("body", rows[25:], "bone", sub=1, dome=(0, 0))
    loft("band", [tuple(v * (1.09 if i in (2, 3) else 1) for i, v in enumerate(r)) for r in rows[22:27]], "steel", "dark", sub=1, dome=(0, 0))
    loft("pommel", [(-3.68, -2.23, .43, .33, 2.2), (-3.82, -2.42, .47, .36, 2.2)], "bone", dome=(.12, .45))
    lathe("nose", [(1.3, .4), (1.42, .5, .05), (1.62, .5, .05), (1.62, .3), (2.2, .27), (4.45, .17), (4.45, 0)], "gun", "dark")
    for i, (x, r) in enumerate(((1.95, 1.08), (2.5, .84), (3.0, .63), (3.44, .45))):
        lathe("disc%d" % i, [(x - .12, .2), (x - .13, r * .5, .1), (x - .055, r, .03), (x + .055, r, .03), (x + .13, r * .5, .1), (x + .12, .2)], "bone")
        torus("rim%d" % i, x, r, .07, "steel", "body")
        torus("dg%d" % i, x + .2, .25, .05, "plasma", "glow")
    lathe("collar", [(4.2, .18), (4.25, .3, .04), (4.42, .3, .04), (4.5, .2)], "steel", "dark")
    bolts("cb", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((1.0, .47, 0),)], .065)
    lathe("ball", [(4.78 - .33 * math.cos(a), .33 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]], "plasma_hot", "glow")
    torus("halo", 4.42, .62, .075, "bone")
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        tube("strut", [(4.3, .25 * math.cos(a), .25 * math.sin(a)), (4.36, .44 * math.cos(a), .44 * math.sin(a)),
                       (4.42, .62 * math.cos(a), .62 * math.sin(a))], .045, "steel")
    z = 1.2
    lathe("glass", [(-1.35, 0), (-1.35, .3, .2), (.28, .3, .2), (.28, 0)], "glass", "glow", at=(0, 0, z))
    lathe("arc", [(-1.4, .1), (.35, .1)], "plasma_hot", "glow", at=(0, 0, z), segs=24)
    for a, b in ((-1.62, 1), (.55, -1)):
        lathe("cap", [(a - b * .14, 0), (a - b * .14, .14, .05), (a, .37, .1), (a + b * .3, .37, .05), (a + b * .3, 0)], "gun", "dark", at=(0, 0, z))
    for x in (-1.2, -.53, .13):
        torus("clip", x, .33, .04, "steel", "dark").location.z = z
    plate("saddle", [(-1.55, .55), (-1.4, .98, .1), (.3, .98, .1), (.62, .5)], .14, "gun", "dark", bevel=.04)
    for s in (-1, 1):
        f = plate("tail", [(-1.55, .3), (-2.2, 1.05, .6), (-3.75, 1.72, .06), (-3.1, .75, .7), (-2.62, -.5)], .07, "bone", bevel=.05)
        f.location, f.rotation_euler = (0, s * .3, 0), (-s * math.radians(20), 0, 0)
        e = lathe("slit", [(-.92 * math.cos(a), .115 * math.sin(a)) for a in [math.pi * i / 20 for i in range(21)]], "plasma", "glow", segs=32)
        e.location, e.rotation_euler = (-.42, s * .705, .02), (0, math.radians(-2), 0)
        e2 = lathe("slitrim", [(-1.07 * math.cos(a), .2 * math.sin(a)) for a in [math.pi * i / 20 for i in range(21)]], "gun", "dark", segs=32)
        e2.location, e2.rotation_euler, e2.scale = (-.42, s * .60, .02), e.rotation_euler, (1, .55, 1)
    tube("guard", [(.62, 0, -.5), (.72, 0, -.95), (.4, 0, -1.4), (-.25, 0, -1.55), (-.95, 0, -1.42), (-1.6, 0, -1.2), (-2.15, 0, -1.22), (-2.72, 0, -1.4)],
         .07, "steel", flat=1.6)
    loft("trigger", [(-.55, -.72, .12, .08, 2.4), (-.4, -1.0, .09, .08, 2.4), (-.12, -1.24, .06, .07, 2.4)], "steel", "dark", dome=(0, .8))


def breacher():
    """A hand cannon with an open jaw and a reactor wheel."""
    up = plate("upper", [(-.42, .36), (-.42, 1.36), (.35, 1.36, .25), (.95, 1.04, .25), (3.1, 1.04, .3), (4.35, .7, .12), (4.35, .46, .04),
                         (3.35, .46, .12), (3.05, .33, .1)], .54, "bone", bevel=.15, segs=5)
    lo = plate("lower", [(-.42, -.33), (2.75, -.33, .1), (3.0, -.46, .1), (4.0, -.46, .04), (4.0, -.68, .1), (3.0, -1.1, .3), (1.0, -1.1, .3),
                         (.45, -.84, .2), (-.42, -.84)], .46, "bone", bevel=.13, segs=5)
    for i in range(5):
        x = 1.25 + i * .36
        cut(up, plate("slot%d" % i, [(x, .56, .05), (x + .17, .56, .05), (x + .3, .86, .05), (x + .13, .86, .05)], 1, None, "cutter", bevel=0))
    plate("innerup", [(1.0, .45), (1.0, .95), (3.2, .95), (3.2, .5)], .36, "gun", "dark", bevel=0)
    lathe("tubecore", [(-.6, .13), (3.0, .13)], "plasma_hot", "glow", segs=32)
    lathe("tubeglass", [(-.5, .325), (2.95, .325)], "glass", "glow")
    for x in (-.1, .62, 1.34, 2.06, 2.78):
        torus("clamp", x, .30, .055, "steel", "dark")
    lathe("nozzle", [(2.72, .2), (2.8, .42, .05), (3.02, .42, .05), (3.14, .26, .03), (3.3, .2), (3.3, .1), (3.1, .08), (3.1, 0)], "gun", "dark")
    lathe("charge", [(3.86 - .3 * math.cos(a), .3 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]], "plasma_hot", "glow")
    for z, s in ((.47, -1), (-.47, 1)):
        lathe("tooth", [(-.06, .17, .03), (.06, .17, .03), (.13, .05), (.13, 0)], "steel", "dark", at=(3.86, 0, z), segs=32).matrix_world = \
            Matrix.Translation((3.86, 0, z)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Y")
    c = (-1.5, 0, .1)
    lathe("wheel", [(-.62, 1.0), (-.62, 1.38, .1), (-.5, 1.5, .1), (.5, 1.5, .1), (.62, 1.38, .1), (.62, 1.0)], "bone", at=c, axis="Y", closed=True)
    lathe("dish", [(-.5, 0), (-.5, .5, .05), (-.36, .62, .05), (-.36, 1.05), (.36, 1.05), (.36, .62, .05), (.5, .5, .05), (.5, 0)], "gun", "dark", at=c, axis="Y")
    for s in (-1, 1):
        o = torus("wheelglow", s * .4, .82, .085, "plasma", "glow")
        o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
        h = lathe("hub", [(0, .36), (.62, .36, .05), (.7, .24, .04), (.7, 0)], "steel", "dark", segs=6 * 12)
        h.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(s * math.pi / 2, 4, "Z")
        for k in range(6):
            a = math.radians(30 + 60 * k)
            tube("spoke", [(c[0] + r * math.cos(a), s * y, c[2] + r * math.sin(a)) for r, y in ((.3, .5), (.7, .55), (1.12, .52))], .075, "steel")
    bolts("wb", [(c[0] + 1.24 * math.cos(math.radians(a)), s * .6, c[2] + 1.24 * math.sin(math.radians(a))) for s in (-1, 1) for a in range(0, 360, 60)], .065)
    plate("yoke", [(-1.5, .62), (-1.35, 1.72, .15), (-.35, 1.72, .15), (.1, 1.3, .1), (.1, .5)], .3, "gun", "dark", bevel=.05)
    for i in range(4):
        plate("sink%d" % i, [(-1.18 + .24 * i, 1.6), (-1.18 + .24 * i, 1.92, .04), (-1.05 + .24 * i, 1.92, .04), (-1.05 + .24 * i, 1.6)], .24, "steel", "dark", bevel=.02)
    loft("grip", [(-.78, -.95, .5, .38, 4), (-1.08, -1.75, .45, .35, 4), (-1.45, -2.65, .5, .36, 4)], "grip", "dark", dome=(0, .1))
    loft("shoe", [(-1.42, -2.58, .56, .41, 4), (-1.53, -2.85, .6, .43, 4)], "bone", dome=(.08, .12))
    plate("frame", [(-1.7, -.6), (-1.35, -1.25, .3), (.55, -1.15, .1), (.9, -.8)], .4, "gun", "dark", bevel=.07)
    plate("guard", [(-1.0, -1.0), (.95, -1.0), (.9, -1.45, .25), (.5, -1.98, .2), (-1.0, -1.98)], .13, "gun", "dark", bevel=.04,
          holes=[[(-.62, -1.2, .1), (.7, -1.2, .1), (.66, -1.42, .15), (.4, -1.8, .14), (-.62, -1.8, .1)]])
    loft("trigger", [(-.2, -1.15, .13, .09, 3), (-.12, -1.42, .1, .09, 3), (.06, -1.68, .07, .08, 3)], "steel", "dark", dome=(0, .6))
    for s in (-1, 1):
        tube("hose", [(-.25, s * .35, -.42), (.05, s * .6, -.5), (.5, s * .62, -.62), (.85, s * .56, -.78), (1.0, s * .3, -.86)], .085, "gun")
        plate("cheek", [(1.25, -.52, .06), (2.7, -.52, .1), (2.55, -.86, .1), (1.35, -.86, .1)], .05, "gun", "dark", bevel=.03, y=s * .47)
    bolts("ub", [(x, s * .54, z) for s in (-1, 1) for x, z in ((.0, 1.05), (.75, .62), (3.5, .7))], .07)


GUNS = {"bulldog": (bulldog, (.5, 0, -.38), 9.2), "comet": (comet, (.6, 0, -.3), 10.2), "breacher": (breacher, (.65, 0, -.4), 8.6)}


def flat_pass(sc):
    """Every part as its tone, on alpha, no light: the silhouette's source."""
    tone = {"body": (1, 1, 1), "dark": (1, 0, 0), "glow": (0, 0, 1), "void": (0, 0, 0)}
    fm = {}
    for k, c in tone.items():
        m = bpy.data.materials.new("flat_" + k)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value = (*c, 1)
        nt.links.new(e.outputs[0], o.inputs[0])
        fm[k] = m
    for ob in list(sc.objects):
        if ob.type == "LIGHT" or ob.get("id") == "stage":
            ob.hide_render = True
        elif ob.get("id") in fm:
            for s in ob.material_slots:
                s.material = fm[ob["id"]]
    sc.render.film_transparent = True
    sc.render.filter_size = .5
    sc.view_settings.view_transform, sc.view_settings.look = "Raw", "None"


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    name, out = a[0], a[1]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    kit.materials()
    fn, tgt, span = GUNS[name]
    fn()
    kit.studio(sc)
    r, c = sc.render, sc.cycles
    r.engine, c.device, c.use_denoising = "CYCLES", "CPU", True
    c.samples, c.max_bounces, c.caustics_refractive, c.caustics_reflective = int(opt("--samples", 96)), 8, False, False
    k = float(opt("--scale", 1))
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    res = (int(1600 * k), int(1000 * k))
    d = span * 2.35
    for v in opt("--views", "hero,side,front,flat").split(","):
        if v == "hero":
            kit.camera(sc, (tgt[0] + d * .56, -d * .80, tgt[2] + d * .2), tgt, 75, res=res)
        elif v == "front":
            kit.camera(sc, (tgt[0] + d * .86, -d * .46, tgt[2] - d * .06), tgt, 75, res=res)
        else:
            kit.camera(sc, (tgt[0], -40, tgt[2]), tgt, ortho=span * 1.06, res=res)
        if v == "flat":
            if "--save" in a:
                bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(out), name + ".blend"), compress=True)
            flat_pass(sc)
            c.samples, c.use_denoising = 12, False
            r.resolution_x, r.resolution_y = 3200, 2000
        r.filepath = os.path.join(out, "%s_%s.png" % (name, v))
        bpy.ops.render.render(write_still=True)
        print("OK", name, v, flush=True)


if __name__ == "__main__":
    main()
