"""The OG raygun as a real object. Not picked: a pistol this short reads as a
megaphone. Kept because sketches.py and longguns.py build with its castings.

    blender -b --factory-startup -P og_gun.py -- OUT --views hero,front,rear,side,lockup,flat [--samples 48] [--scale 1] [--save]

Coordinates are the current logo's own gun units (genlogos.py): x runs to the
muzzle, y runs down, 40 units to one Blender unit. So every landmark sits where
the current logo has it, and HEAVY and PHOTON land on the same spots."""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import concepts  # noqa: E402
import cyber  # noqa: E402
import kit  # noqa: E402
from kit import M, lathe, obj, plate  # noqa: E402

U = 40.0
NAME = "og-raygun"
AX = 107.0                                      # the muzzle's axis
X = lambda x: (x - 145) / U
Z = lambda y: (AX - y) / U
P = lambda pts: [(X(p[0]), Z(p[1])) for p in pts]


def inset(pts, d):
    """Move every edge of a closed outline inwards by d, mitred."""
    v = [Vector(p) for p in pts]
    n = len(v)
    area = sum(v[i].x * v[(i + 1) % n].y - v[(i + 1) % n].x * v[i].y for i in range(n))
    s = 1 if area > 0 else -1
    out = []
    for i in range(n):
        a, b = (v[i] - v[i - 1]).normalized(), (v[(i + 1) % n] - v[i]).normalized()
        na, nb = Vector((-a.y, a.x)) * s, Vector((-b.y, b.x)) * s
        m = na + nb
        out.append(tuple(v[i] + m * (d / max(.3, 1 + na.dot(nb)))))
    return out


def armour(name, pts, hw, ch, mat, id_="body", y=0.0, bevel=.028, ch2=None):
    """A thick casting: the outline at its waist, chamfered to a flat face on
    each side. hw and ch are in gun units; ch2 is how deep the chamfer runs."""
    o = P(pts)
    i = inset(o, ch / U)
    hw, dp = hw / U, (ch if ch2 is None else ch2) / U
    bm = bmesh.new()
    rings = [[bm.verts.new((x, yy, z)) for x, z in lp] for yy, lp in ((-hw, i), (-hw + dp, o), (hw - dp, o), (hw, i))]
    n = len(o)
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for r in (rings[0], rings[-1]):
        bm.faces.new(r)
    ob = obj(name, bm, mat, id_, 25)
    ob.location.y = y / U
    b = ob.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = bevel, 3, "ANGLE", math.radians(20)
    b.harden_normals = True
    return ob


def turn(name, prof, mat, id_="body", cy=AX, **k):
    """Lathe: prof is (x, radius[, fillet]) in gun units about y = cy."""
    return lathe(name, [(X(p[0]), p[1] / U) + ((p[2] / U,) if len(p) > 2 else ()) for p in prof], mat, id_, at=(0, 0, Z(cy)), **k)


def groove(ob, pts, hw=60):
    """Cut a channel right through ob."""
    kit.cut(ob, plate("cutter", P(pts), hw / U, None, "cutter", bevel=0))


def letters(word, face, h, mat, sides=(-1, 1), accent=None):
    """Raised letters standing h off a side face at y = face."""
    d = json.load(open(os.path.join(HERE, "og_letters.json")))[word]
    xs = [p[0] for g in d for p in g["out"]]
    mid = min(xs) + max(xs)
    for s in sides:
        f = (lambda q: q) if s < 0 else (lambda q: [(mid - x, y) for x, y in q])
        for g in d:
            a = accent and g["i"] == 2
            plate(word + g["c"], P(f(g["out"])), (h + 3) / 2 / U, accent if a else mat, "letter", bevel=.02, segs=3,
                  y=s * (face + (h - 3) / 2) / U, holes=[P(f(q)) for q in g["holes"]])


def bolt(x, y, face, r=2.6):
    for s in (-1, 1):
        cyber.at_side(lathe("bolt", [(-.05, r / U), (.035, r / U, .012), (.035, r * .5 / U), (-.02, r * .5 / U), (-.02, 0)], "raw", "body", segs=6 * 5, smooth=20), X(x), Z(y), face / U, s)


def gun(compact=False):
    # heat fins: three spun discs on a hot core
    for x, r in ((2, 52), (12, 46), (22, 40)):
        turn("fin", [(x, 0), (x, r, 1.2), (x + 7, r, 1.2), (x + 7, 0)], "ceramic", segs=128)
    turn("core", [(-1, 0), (-1, 17, 1), (34, 17), (34, 0)], "blued", "void")
    for x in (9.4, 19.4, 29.4):
        turn("heat", [(x, 17), (x, 24), (x + 2.2, 24), (x + 2.2, 17)], "plasma", "void")
    turn("tail", [(-2.5, 0), (-2.5, 12, 2), (2, 14), (2, 0)], "raw", "void")

    # one casting: body, shoulder and barrel, with a flat for HEAVY
    armour("shell", [(32, 64), (128, 64), (150, 76), (246, 76), (246, 140), (150, 140), (150, 150), (32, 150)], 29, 8, "ceramic", ch2=10)
    armour("cheek", [(38, 125), (126, 125), (138, 133), (138, 146), (38, 146)], 31.5, 3, "blued", "body", bevel=.02)
    for x in () if compact else (45, 131):
        bolt(x, 135.5, 31.5)
    if compact:
        letters("photon", 31.5, 2.2, "ceramic", accent="beam")
    for i in range(0 if compact else 5):        # louvres in the cheek
        x = 62 + i * 11
        for s in (-1, 1):
            plate("louvre", P([(x, 130), (x + 5, 130), (x + 2, 141), (x - 3, 141)]), .02, "poly", "body", bevel=.01, y=s * 31.6 / U)
    letters("HEAVY", 29, 3.2, "poly")

    # sight: a sloped block with a lit reticle slot down its front face
    si = armour("sight", [(40, 66), (50, 42), (86, 42), (122, 66)], 17, 5, "ceramic", ch2=6)
    groove(si, [(80, 30), (130, 30), (130, 70), (120, 70), (84, 46)], 5)
    plate("reticle", P([(70, 44.5), (84, 44.5), (117, 66.5), (70, 66.5)]), 4.6 / U, "plasma_hot", "void", bevel=.01)
    armour("spine", [(118, 70), (128, 62), (150, 73.5), (238, 73.5), (238, 80), (118, 80)], 9, 1.5, "blued", "void")

    # under the barrel: a shelf carrying one photon tube a side
    armour("shelf", [(146, 126), (236, 126), (236, 141), (226, 150), (146, 150)], 25, 4, "ceramic")
    for s in (-1, 1):
        o = turn("rail", [(155, 0), (155, 5), (229, 5), (229, 0)], "plasma_hot", "glow", cy=139, segs=40)
        o.location.y = s * 25 / U
        for x in (152, 226):
            c = turn("clip", [(x, 0), (x, 6.4, .8), (x + 5, 6.4, .8), (x + 5, 0)], "raw", "body", cy=139, segs=40)
            c.location.y = s * 25 / U

    # muzzle: three turned steps down to the emitter
    turn("collar", [(242, 26), (242, 41, 1.2), (262, 41, 1.2), (262, 20)], "ceramic")
    turn("band", [(249, 40), (249, 41.3, .2), (255, 41.3, .2), (255, 40)], "blued", closed=True)
    turn("step", [(260, 0), (260, 26, 1), (274, 26, 1.2), (274, 0)], "ceramic", cy=108)
    turn("tip", [(272, 0), (272, 13), (287, 13, 1), (287, 9, .5), (281, 7.5), (281, 0)], "raw")
    turn("lens", [(281.2, 7.4), (285, 5), (286, 0)], "plasma_hot", "glow", segs=48)

    # grip and trigger
    armour("grip", [(56, 146), (112, 146), (98, 202), (44, 202)], 17, 6, "ceramic", ch2=7)
    for s in (-1, 1):
        plate("rubber", P([(66, 156, 0), (101, 156), (91.5, 194), (56, 194)]), .035, "poly", "body", bevel=.02, y=s * 17 / U)
        for i in range(5):
            t = 161 + i * 6.6
            dx = -(t - 156) * .25
            plate("tread", P([(69 + dx, t), (98 + dx, t), (97.2 + dx, t + 3), (68.2 + dx, t + 3)]), .03, "blued", "body", bevel=.015, y=s * 18.4 / U)
    armour("butt", [(42.5, 207), (97, 207), (94, 218), (40, 218)], 19, 3, "ceramic")
    armour("magwell", [(52, 203), (90, 203), (88, 210), (50, 210)], 13, 1, "blued", "void")
    armour("trigger", [(118, 144), (130, 144), (128, 168), (120, 172)], 5, 1.5, "raw", bevel=.02)


def beam():
    """The beam as a cut crystal bar, on the current logo's outline."""
    b = [(287, 94.4), (338.5, 67.7), (800, 67.7), (800, 145.6), (338.5, 145.6), (287, 120)]
    armour("beam", b, 24, 9, "beam", "glow", ch2=14)
    letters("PHOTON", 24, 3.6, "poly", accent="ceramic")


def materials():
    kit.materials()
    m = bpy.data.materials.new("beam")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (.02, .42, .6, 1), .42
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (.03, .62, .95, 1), .55
    M["beam"] = m


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    out = os.path.abspath(a[0])
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    materials()
    gun(opt("--views", "") == "compact")
    n0 = set(sc.objects)
    beam()
    shot = set(sc.objects) - n0
    kit.studio(sc)
    r, c = sc.render, sc.cycles
    r.engine, c.device, c.use_denoising, c.samples, c.max_bounces = "CYCLES", "CPU", True, int(opt("--samples", 48)), 6
    c.caustics_refractive = c.caustics_reflective = False
    vs = sc.view_settings
    vs.view_transform, vs.look = "Khronos PBR Neutral", "None"
    vs.exposure = -.3
    k = float(opt("--scale", 1))
    g, lk = (0, 0, -.55), (6.35, 0, -.45)
    cams = {"hero": ((9.5, -14, 4.0), g, 72, (1600, 1100)), "front": ((15.5, -7.5, 1.6), (.3, 0, -.5), 72, (1600, 1100)),
            "rear": ((-11.5, -12.5, 5.0), g, 72, (1600, 1100)), "side": ((0, -40, g[2]), g, None, (1600, 1100)),
            "compact": ((3.6, -17, 2.6), g, 76, (1600, 1100)), "lockup": ((1.2, -29, 4.6), lk, 49, (2200, 760))}
    if "--save" in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, NAME + ".blend"), compress=True)
    for v in opt("--views", "hero,front,rear,side,lockup,flat").split(","):
        for o in shot:
            o.hide_render = v not in ("lockup", "flat")
        if v == "flat":
            kit.camera(sc, (X(410), -40, Z(130)), (X(410), 0, Z(130)), ortho=820 / U, res=(4100, 1200))
            for o in sc.objects:
                if o.get("id") == "letter":
                    o.hide_render = True        # the alphabet is set as vectors
            concepts.flat_pass(sc)
            c.samples, c.use_denoising = 8, False
        else:
            loc, tgt, lens, res = cams[v]
            kw = dict(ortho=8.2) if lens is None else {}
            kit.camera(sc, loc, tgt, lens or 70, res=(int(res[0] * k), int(res[1] * k)), **kw)
        for o in sc.objects:
            if o.name.startswith("sign") and v in ("lockup", "compact"):
                o.hide_render = True
        if v == "lockup":                       # light the whole bar evenly
            for o in [o for o in sc.objects if o.type == "LIGHT" and o.location.y < 0]:
                if o.location.x > 5:
                    o.location.x = 21
                elif o.location.x > -1:
                    o.location.x, o.data.size, o.data.energy = 6.5, 26, o.data.energy * 2
        r.filepath = os.path.join(out, "%s_%s.png" % (NAME, v))
        bpy.ops.render.render(write_still=True)
        print("OK", v, flush=True)


if __name__ == "__main__":
    main()
