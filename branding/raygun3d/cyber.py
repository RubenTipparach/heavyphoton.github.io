"""Second round: cyberpunk sidearms. Same command line as concepts.py.

    blender -b --factory-startup -P cyber.py -- nightwatch|ghostline|kingpin OUT [...]

Worn blued steel, resin and polymer instead of enamel, lit with neon."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import concepts  # noqa: E402
import kit  # noqa: E402
from kit import *  # noqa: F401,F403,E402

pi = math.pi


# ---- materials -------------------------------------------------------------

def worn(name, dark, light, rough, wear, scratch=0.5, metal=1.0, checker=0):
    """Handled metal: patchy finish, rubbed edges, fine scratches."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, K = m.node_tree.nodes, m.node_tree.links
    p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord").outputs["Object"]

    def mt(op, a, b=0.0, cl=False):
        n = N.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, cl
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                K.new(v, n.inputs[i])
        return n.outputs[0]

    def noise(s, d=6, stretch=None):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = s, d
        src = tc
        if stretch:
            mp = N.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = stretch
            mp.inputs["Rotation"].default_value = (0, 0.12, 0)
            K.new(tc, mp.inputs["Vector"])
            src = mp.outputs[0]
        K.new(src, n.inputs["Vector"])
        return n.outputs["Fac"]
    bev, geo, dot = N.new("ShaderNodeBevel"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath")
    bev.samples, dot.operation = 6, "DOT_PRODUCT"
    bev.inputs["Radius"].default_value = 0.05
    K.new(bev.outputs[0], dot.inputs[0])
    K.new(geo.outputs["Normal"], dot.inputs[1])
    edge = mt("MULTIPLY", mt("SUBTRACT", 1.0, dot.outputs["Value"]), 10.0, True)
    edge = mt("MULTIPLY", mt("SUBTRACT", mt("MULTIPLY", edge, mt("ADD", noise(4.0), .25)), 1 - wear), 6.0, True)
    patch = mt("MULTIPLY", mt("SUBTRACT", noise(1.3, 8), .56), 3.0, True)
    scr = mt("MULTIPLY", mt("SUBTRACT", noise(9, 3, (.35, 3, 9)), .66), 9.0, True)
    f = mt("MAXIMUM", edge, mt("MAXIMUM", mt("MULTIPLY", patch, .3), mt("MULTIPLY", scr, scratch)))
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value, mix.inputs["B"].default_value = (*dark, 1), (*light, 1)
    K.new(f, mix.inputs["Factor"])
    K.new(mix.outputs["Result"], p.inputs["Base Color"])
    K.new(mt("MAXIMUM", edge, metal), p.inputs["Metallic"])
    K.new(mt("ADD", mt("MULTIPLY", noise(3.0, 8), .4), rough - .2, True), p.inputs["Roughness"])
    bm = N.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = .12, .02
    h = noise(38, 4)
    if checker:
        w = []
        for a in (.7, -.7):
            t = N.new("ShaderNodeTexWave")
            t.inputs["Scale"].default_value = checker
            mp = N.new("ShaderNodeMapping")
            mp.inputs["Rotation"].default_value = (0, a, 0)
            K.new(tc, mp.inputs["Vector"])
            K.new(mp.outputs[0], t.inputs["Vector"])
            w.append(t.outputs["Fac"])
        h = mt("MULTIPLY", w[0], w[1])
        bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = .9, .04
    K.new(h, bm.inputs["Height"])
    K.new(bm.outputs[0], p.inputs["Normal"])
    M[name] = m
    return p


_base_materials = kit.materials


def materials():
    _base_materials()
    worn("blued", (.055, .064, .082), (.42, .43, .45), .36, .72, .5)
    worn("raw", (.20, .20, .205), (.55, .54, .52), .36, .7, .6)
    worn("poly", (.012, .013, .016), (.10, .10, .11), .52, .45, .12, metal=0.0)
    worn("polycheck", (.012, .013, .016), (.05, .05, .055), .6, .2, .0, metal=0.0, checker=9)
    worn("ceramic", (.70, .68, .62), (.10, .10, .11), .36, .74, .25, metal=0.0)
    for n, chk in (("amber", 0), ("ambercheck", 9)):
        p = worn(n, (1, .33, .025) if not chk else (.62, .13, .01), (1, .4, .05), .17 if not chk else .4, .0, .0, metal=0.0, checker=chk)
        p.inputs["Transmission Weight"].default_value = .93 if not chk else .3
        p.inputs["IOR"].default_value = 1.45
        p.inputs["Coat Weight"].default_value = .6 if not chk else 0
        p.inputs["Emission Color"].default_value = (1, .16, .0, 1)
        p.inputs["Emission Strength"].default_value = .02
    for n, c, s in (("led", (1, .01, .01), 1.3), ("orange", (1, .2, .01), .9)):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*c, 1)
        p.inputs["Emission Color"].default_value = (*c, 1)
        p.inputs["Emission Strength"].default_value = s
        M[n] = m
    m = bpy.data.materials.new("wire")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (.75, .16, .01, 1)
    p.inputs["Roughness"].default_value = .45
    M["wire"] = m
    for n, c, s in (("sign_c", (.02, .55, 1), .55), ("sign_o", (1, .22, .03), .5)):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        tc, g, mp = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "TexGradient", "Mapping")]
        g.gradient_type = "SPHERICAL"
        em, tr, mx, o = [nt.nodes.new("ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader", "OutputMaterial")]
        em.inputs[0].default_value, em.inputs[1].default_value = (*c, 1), s
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = 2.2
        for a, b in ((tc.outputs["Object"], mp.inputs[0]), (mp.outputs[0], g.inputs[0]), (g.outputs["Fac"], pw.inputs[0]), (pw.outputs[0], mx.inputs[0]),
                     (tr.outputs[0], mx.inputs[1]), (em.outputs[0], mx.inputs[2]), (mx.outputs[0], o.inputs[0])):
            nt.links.new(a, b)
        M[n] = m


def neon(sc):
    """Dark street light: a cool key, an orange kicker and a cyan rim."""
    n0 = set(sc.objects)
    _studio(sc)
    for o in set(sc.objects) - n0:
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    M["cyc"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.022, .026, .036, 1)
    area((1.0, -7, 7.5), (0, 0, 0), (8, 2.2), 1500, (.90, .95, 1.0))
    area((0, -9, 1.0), (0, 0, 0), (9, 1.4), 520, (.85, .92, 1.0))
    area((9, -3, 1.0), (1.5, 0, 0), (1.5, 7), 700, (.55, .85, 1.0))
    area((-8, 3, 2.5), (-1, 0, -.5), (1.5, 7), 1500, (1.0, .42, .12))
    area((3, 6, 5), (.5, 0, .5), (8, 1), 1300, (.25, .75, 1.0))
    area((-3, -5, -4.6), (-1, 0, -1), (7, 1.5), 220, (1.0, .5, .2))


_studio, _camera = kit.studio, kit.camera


def camera(sc, loc, tgt, lens=70, ortho=None, res=(1600, 1000)):
    """The stock camera, plus out of focus signs behind the beauty shots."""
    cam = _camera(sc, loc, tgt, lens, ortho, res)
    for o in [o for o in sc.objects if o.name.startswith("sign")]:
        bpy.data.objects.remove(o)
    if not ortho:
        d = (Vector(tgt) - Vector(loc)).normalized()
        rt = d.cross(Vector((0, 0, 1))).normalized()
        for off, h, w, t, k in ((-5.9, .9, .45, 3.3, "sign_o"), (-4.9, 1.3, .22, 2.6, "sign_c"), (5.0, 1.5, .28, 2.9, "sign_c"), (6.0, 1.0, .5, 3.4, "sign_o")):
            bpy.ops.mesh.primitive_plane_add(size=2)
            o = bpy.context.object
            o.name, o["id"] = "sign", "stage"
            o.data.materials.append(M[k])
            o.location = Vector(tgt) + d * 6 + rt * off + Vector((0, 0, h))
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            o.scale = (w, t, 1)
            for v in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
                setattr(o, v, False)
    return cam


kit.materials, kit.studio, kit.camera = materials, neon, camera


# ---- shared parts ----------------------------------------------------------

def at_side(o, x, z, y, s, roll=0):
    """Stand a lathed part (built along +X) on the gun's side, facing out."""
    o.matrix_world = Matrix.Translation((x, s * y, z)) @ Matrix.Rotation(s * pi / 2, 4, "Z") @ Matrix.Rotation(roll, 4, "X")
    return o


def screws(spots, r, y, mat="raw"):
    """Slotless hex-socket screws on both sides."""
    for s in (-1, 1):
        for x, z in spots:
            at_side(lathe("screw", [(-.02, r), (r * .45, r, r * .2), (r * .45, r * .5), (0, r * .5), (0, 0)], mat, "dark", segs=24, smooth=20), x, z, y, s)


def leds(spots, y, mat="led", r=.07):
    for s in (-1, 1):
        for x, z in spots:
            at_side(lathe("bez", [(-.02, r * 1.7), (.05, r * 1.7, .02), (.05, r)], "raw", "dark", segs=32), x, z, y, s)
            at_side(lathe("led", [(0, r), (.05, r * .8, .03), (.07, 0)], mat, "dark", segs=24), x, z, y, s)


def handle(p0, p1, d0, d1, w, mat, check, n=2.8, fingers=.075, bow=.12, ns=22):
    """A pistol grip with finger grooves and a chequered panel each side."""
    a, b = Vector((p0[0], p0[1])), Vector((p1[0], p1[1]))
    t = (b - a).normalized()
    f = Vector((-t.y, t.x))
    rows, pan = [], []
    for i in range(ns + 1):
        k = i / ns
        d = d0 + (d1 - d0) * k + .06 * math.cos(2 * pi * k)
        g = fingers * math.cos(2 * pi * 3.2 * k - .5) * min(1, 4 * k) * min(1, 5 * (1 - k))
        c = a + (b - a) * k - f * bow * math.sin(pi * k) + f * g / 2
        ww = w * (1 - .12 * math.sin(pi * k))
        rows.append((c.x, c.y, d + g / 2, ww, n))
        if .2 < k < .86:
            u = (k - .53) / .33
            c2 = a + (b - a) * k - f * (bow * math.sin(pi * k) + .07)
            pan.append((c2.x, c2.y, (d - .15) * (1 - .35 * u ** 4), ww * 1.05, 3.2))
    loft("grip", rows, mat, "body", sub=2, dome=(0, 0))
    if check:
        loft("check", pan, check, "body", sub=2, dome=(.0, .0))


def trigger(x, z, l=.62, mat="raw"):
    loft("trigger", [(x, z, .12, .08, 3), (x + .07, z - l * .45, .1, .08, 3), (x + .27, z - l, .06, .07, 3)], mat, "dark", dome=(0, .7))


def ribs(x0, x1, n, z, h, hw, mat="blued", lean=.0, duty=.55):
    st = (x1 - x0) / n
    for i in range(n):
        x = x0 + st * i
        plate("rib", [(x, z), (x + lean, z + h, .02), (x + lean + st * duty, z + h, .02), (x + st * duty, z)], hw, mat, "dark", bevel=.012, segs=2)


def slots(ob, xs, z0, z1, w, lean, hw=2):
    for x in xs:
        cut(ob, plate("slot", [(x, z0, .04), (x + w, z0, .04), (x + w + lean, z1, .04), (x + lean, z1, .04)], hw, None, "cutter", bevel=0))


# ---- the guns --------------------------------------------------------------

def nightwatch():
    """Stacked barrels, a resin grip and two triggers: a detective's gun."""
    # receiver, with slide serrations at the back
    r = plate("receiver", [(-2.0, 1.12, .12), (-1.72, 1.46, .1), (.7, 1.46), (.7, -.62, .1), (-.2, -.86, .2), (-1.45, -.86, .3), (-2.05, -.35, .35), (-1.86, .35, .3)],
              .47, "blued", "dark", bevel=.09)
    slots(r, [-1.72 + .17 * i for i in range(5)], .86, 1.62, .075, .1)
    # top barrel: faceted shroud over a round tube
    lathe("bore", [(.4, .47), (4.55, .47, .06), (4.55, .33, .03), (4.25, .28), (4.25, 0)], "raw", "body", at=(0, 0, .96))
    lathe("muzzleglow", [(4.27, .25), (4.31, .2), (4.32, 0)], "plasma_hot", "glow", at=(0, 0, .96), segs=48)
    sh = plate("shroud", [(.55, .98), (.55, 1.55, .05), (3.65, 1.55, .08), (4.0, 1.3, .08), (4.0, .98)], .53, "blued", "body", bevel=.1)
    slots(sh, [1.55 + .42 * i for i in range(5)], 1.08, 1.3, .24, .08)
    plate("void", [(1.4, 1.02), (1.4, 1.38), (3.6, 1.38), (3.6, 1.02)], .495, "poly", "void", bevel=0)
    plate("rib", [(-1.5, 1.42), (-1.5, 1.66, .03), (3.75, 1.66, .06), (3.95, 1.42)], .15, "blued", "dark", bevel=.03)
    ribs(-.1, 3.5, 22, 1.64, .06, .13)
    plate("rear", [(-1.62, 1.44), (-1.62, 1.86, .05), (-1.42, 1.9, .03), (-1.05, 1.62, .1), (-1.0, 1.44)], .24, "raw", "body", bevel=.03)
    plate("front", [(3.35, 1.62), (3.62, 1.9, .03), (3.76, 1.9, .03), (3.76, 1.62)], .06, "raw", "body", bevel=.02)
    # lower tube: the photon line
    lathe("core", [(.6, .17), (3.95, .17)], "plasma_hot", "glow", at=(0, 0, .2), segs=40)
    for x in [.82 + .52 * i for i in range(6)]:
        lathe("ring", [(x, .15), (x, .27, .03), (x + .13, .27, .03), (x + .13, .15)], "raw", "body", at=(0, 0, .2), segs=64)
    lathe("cap", [(3.85, .1), (3.85, .3, .04), (4.3, .3, .05), (4.3, .16, .02), (4.1, .13), (4.1, 0)], "raw", "body", at=(0, 0, .2))
    plate("back", [(.6, -.1), (.6, .5), (4.0, .5), (4.0, -.1)], .08, "poly", "void", bevel=0)
    plate("web", [(.6, .4), (.6, .62), (4.1, .62), (4.1, .4)], .3, "blued", "dark", bevel=.03)
    # electronics under the barrel
    u = plate("module", [(.6, -.06), (3.55, -.06, .04), (3.7, -.12, .04), (4.5, -.12, .1), (4.5, -.48, .1), (4.02, -.55, .1), (3.8, -.86, .1), (1.5, -.86, .15), (1.15, -.62, .15), (.6, -.62)],
              .42, "poly", "dark", bevel=.07, holes=[[(4.13, -.21, .07), (4.36, -.21, .07), (4.36, -.4, .07), (4.13, -.4, .07)]])
    for s in (-1, 1):
        plate("panel", [(1.55, -.2, .06), (3.45, -.2, .06), (3.3, -.7, .06), (1.7, -.7, .06)], .03, "blued", "dark", bevel=.02, y=s * .42)
        plate("switch", [(2.35, -.38, .03), (2.75, -.38, .03), (2.75, -.52, .03), (2.35, -.52, .03)], .05, "raw", "dark", bevel=.015, y=s * .45)
    leds([(2.05, -.45), (3.02, -.45)], .45)
    # clamp that ties barrel, receiver and module together
    plate("clamp", [(.18, 1.56, .08), (.62, 1.56, .08), (.62, .5, .1), (.95, .1, .1), (.95, -.7, .1), (.5, -.7, .1), (.5, -.1, .1), (.18, .28, .1)], .57, "raw", "body", bevel=.06)
    screws([(.4, 1.3), (.72, -.45), (-1.62, -.1), (-.15, -.55), (3.75, 1.15)], .085, .55)
    for x, z in ((-1.62, -.1), (-.15, -.55)):
        for s in (-1, 1):
            at_side(lathe("boss", [(-.1, .14), (.06, .14, .02), (.06, 0)], "blued", "dark", segs=32), x, z, .47, s)
    # capacitor port
    for s in (-1, 1):
        at_side(lathe("pbez", [(-.05, .47), (.1, .47, .04), (.14, .36, .03), (.05, .32)], "raw", "body", segs=72), -.72, .32, .47, s)
        at_side(lathe("pglow", [(.02, .33), (.06, .3), (.06, 0)], "plasma", "glow", segs=48), -.72, .32, .47, s)
        at_side(lathe("phub", [(.0, .2), (.12, .2, .03), (.12, 0)], "blued", "dark", segs=6), -.72, .32, .47, s)
        for k in range(3):
            a = pi / 6 + k * 2 * pi / 3
            tube("pspoke", [(-.72 + q * math.cos(a), s * .56, .32 + q * math.sin(a)) for q in (.12, .24, .38)], .04, "raw")
    # bolt handle and tail
    lathe("bolt", [(-2.52, 0), (-2.52, .2, .05), (-2.3, .2, .03), (-2.3, .12), (-2.15, .12), (-2.15, .27, .05), (-1.8, .27)], "raw", "body", at=(0, 0, .86))
    # grip
    plate("tang", [(-2.1, -.4, .1), (-1.0, -.7), (-.72, -.95, .1), (-1.2, -1.2), (-2.05, -1.0), (-2.45, -.62, .12)], .4, "blued", "dark", bevel=.08)
    handle((-1.42, -.98), (-2.28, -3.2), .5, .54, .42, "amber", "ambercheck")
    loft("butt", [(-2.27, -3.17, .62, .47, 3.4), (-2.35, -3.38, .66, .49, 3.4)], "raw", "dark", dome=(.05, .08))
    tube("guard", [(.72, 0, -.6), (.78, 0, -1.05), (.6, 0, -1.5), (.1, 0, -1.72), (-.55, 0, -1.7), (-1.05, 0, -1.5)], .075, "raw", flat=1.9)
    trigger(-.55, -.8)
    trigger(-.02, -.8)


def ghostline():
    """Broomhandle layout: cell in front of the trigger, open coil barrel."""
    up = plate("shell", [(-2.45, .42, .1), (-2.2, 1.0, .12), (-1.2, 1.32, .15), (1.9, 1.32, .1), (2.75, 1.02, .1), (2.75, .72, .05), (1.55, .72, .1), (1.2, .38, .1)],
               .46, "ceramic", "body", bevel=.11)
    slots(up, [-.35 + .3 * i for i in range(5)], .82, 1.12, .13, .12)
    plate("inner", [(-1.9, .3), (-1.8, 1.1), (1.8, 1.15), (2.6, .9), (2.6, .3)], .34, "blued", "dark", bevel=.02)
    plate("void", [(-.5, .78), (-.5, 1.16), (1.2, 1.16), (1.2, .78)], .38, "poly", "void", bevel=0)
    plate("chassis", [(-2.3, .42), (2.5, .42, .05), (2.5, .1, .08), (2.1, -.2, .1), (-.2, -.2, .1), (-.5, -.42, .1), (-1.7, -.42, .2), (-2.45, .15, .1)], .4, "poly", "dark", bevel=.07)
    screws([(-1.9, .1), (.35, .1), (2.2, .24)], .08, .4)
    # rails and coils
    a = plate("railtop", [(2.55, .92), (2.55, 1.16, .03), (4.6, 1.16, .1), (5.35, .96, .04), (5.35, .84, .03), (4.7, .92, .05)], .2, "raw", "body", bevel=.03)
    b = plate("railbot", [(2.3, .1), (2.3, .34), (4.7, .34, .05), (5.35, .42, .03), (5.35, .3, .04), (4.6, .1, .1)], .2, "raw", "body", bevel=.03)
    lathe("core", [(1.4, .09), (4.75, .09), (4.95, .04), (4.97, 0)], "plasma_hot", "glow", at=(0, 0, .63), segs=32)
    for i in range(8):
        x = 2.9 + i * .235
        torus("coil", x, .2, .075, "raw" if i % 2 else "blued", "dark").location.z = .63
    for x in (2.75, 4.72):
        plate("yoke", [(x - .06, .05, .03), (x - .06, 1.2, .03), (x + .12, 1.2, .03), (x + .12, .05, .03)], .27, "blued", "dark", bevel=.03)
    # cell
    plate("well", [(.55, -.1), (2.2, -.1), (2.05, -.62, .08), (.5, -.62, .08)], .46, "blued", "dark", bevel=.06)
    plate("cell", [(.68, -.5), (1.95, -.5), (1.68, -2.15, .06), (.42, -2.15, .06)], .36, "ceramic", "body", bevel=.07)
    plate("cellcap", [(.4, -2.05), (1.74, -2.05), (1.7, -2.42, .1), (.3, -2.42, .1)], .42, "blued", "dark", bevel=.06)
    for s in (-1, 1):
        for i in range(5):
            z = -.85 - .22 * i
            x = .84 + (z + .5) * .155
            plate("bar", [(x, z, .03), (x + .82, z, .03), (x + .80, z - .12, .03), (x - .02, z - .12, .03)], .025, "plasma" if i else "orange", "glow", bevel=.01, y=s * .36)
    # grip, guard
    handle((-1.32, -.36), (-1.98, -2.55), .44, .46, .36, "poly", "polycheck", n=3.6, fingers=.05, bow=.06)
    loft("butt", [(-1.98, -2.52, .52, .41, 4), (-2.06, -2.78, .55, .42, 4)], "ceramic", "dark", dome=(.04, .08))
    plate("guard", [(-1.45, -1.12), (.62, -1.12, .05), (.6, -1.3, .05), (-.9, -1.42, .1), (-1.5, -1.36)], .13, "raw", "body", bevel=.03)
    trigger(-.42, -.3, .66)
    # sight
    plate("base", [(-1.0, 1.28), (-.95, 1.48, .03), (.75, 1.48, .03), (.85, 1.28)], .2, "blued", "dark", bevel=.02)
    plate("hood", [(-.75, 1.44), (-.65, 2.05, .08), (.42, 2.05, .16), (.7, 1.44)], .3, "blued", "body", bevel=.05,
          holes=[[(-.42, 1.56, .04), (-.38, 1.9, .06), (.28, 1.9, .1), (.44, 1.56, .04)]])
    plate("lens", [(.2, 1.52), (.05, 1.95), (.1, 1.95), (.25, 1.52)], .22, "plasma", "glow", bevel=0)
    # loose wiring, back to cell
    for i, (m, y) in enumerate((("wire", .43), ("poly", .47), ("wire", .41))):
        for s in (-1, 1):
            tube("w", [(-2.0 + .1 * i, s * .36, .3), (-1.75 + .1 * i, s * (y + .1), .02 - .06 * i), (-1.0, s * (y + .06), -.12 - .07 * i), (-.1, s * (y + .06), -.06 - .07 * i), (.55, s * (y + .08), -.18 - .07 * i), (.8, s * .4, -.35 - .05 * i)], .042, m)
    lathe("tail", [(-2.72, 0), (-2.72, .13, .03), (-2.5, .13), (-2.5, .2, .03), (-2.25, .2)], "raw", "dark", at=(0, 0, .62))


def kingpin():
    """Big bore, exposed cell drum, light leaking from the vents."""
    ax = .62
    R8 = Matrix.Translation((0, 0, ax)) @ Matrix.Rotation(pi / 8, 4, "X")
    b = lathe("barrel", [(1.25, .5), (1.25, .86), (3.55, .86), (3.55, .5)], "blued", "body", segs=8, closed=True, smooth=20)
    b.matrix_world = R8
    bv = b.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = .05, 3, "ANGLE", math.radians(30)
    slots(b, [1.65 + .42 * i for i in range(4)], ax - .2, ax + .2, .17, .16)
    lathe("liner", [(1.2, .47), (3.6, .47)], "plasma", "glow", at=(0, 0, ax))
    m = lathe("brake", [(3.45, .5), (3.45, .98, .03), (3.64, .98, .03), (3.64, .84), (3.74, .84), (3.74, .98, .03), (3.9, .98, .03), (3.9, .84), (4.0, .84), (4.0, .98, .03), (4.22, .98, .05), (4.34, .86, .04), (4.34, .6, .04), (3.95, .5)], "raw", "body", segs=8, closed=True, smooth=20)
    m.matrix_world = R8
    lathe("throat", [(4.0, .56), (3.75, .48), (3.7, .4)], "blued", "dark", at=(0, 0, ax))
    lathe("lens", [(3.78, .47), (3.86, .3), (3.9, 0)], "plasma_hot", "glow", at=(0, 0, ax))
    # drum
    d = .5
    lathe("drum", [(-.7, 0), (-.7, .92, .08), (-.5, 1.0, .05), (.95, 1.0, .05), (1.12, .9, .06), (1.12, 0)], "ceramic", "body", at=(0, 0, d))
    for k in range(8):
        a = 2 * pi * k / 8 + pi / 8 - pi / 8
        p = (0, .93 * math.cos(a), d + .93 * math.sin(a))
        lathe("cell", [(-.32, .15), (.72, .15)], "plasma", "glow", at=p, segs=32)
        for x0, x1 in ((-.52, -.28), (.68, .92)):
            lathe("cap", [(x0, 0), (x0, .19, .04), (x1, .19, .04), (x1, 0)], "raw", "dark", at=p, segs=32)
        lathe("clip", [(.14, .17, .01), (.14, .2, .02), (.26, .2, .02), (.26, .17)], "blued", "dark", at=p, segs=32)
    # frame
    plate("top", [(-1.75, 1.35), (-1.5, 1.86, .12), (3.2, 1.86, .1), (3.5, 1.6, .05), (3.5, 1.42), (1.35, 1.42), (1.2, 1.6), (-.7, 1.6), (-.8, 1.35)], .3, "blued", "dark", bevel=.06)
    ribs(-.9, 2.9, 15, 1.84, .13, .2, "raw", 0, .5)
    plate("rear", [(-1.95, 1.0, .15), (-1.6, 1.62, .12), (-.78, 1.62), (-.78, -.7), (-1.55, -.75, .2), (-2.05, -.1, .25)], .52, "blued", "dark", bevel=.1)
    plate("lower", [(-1.4, -.6), (1.25, -.6), (1.32, -.3), (3.4, -.3, .05), (3.4, -.62, .12), (3.0, -.95, .12), (-1.0, -.95, .2), (-1.5, -.9)], .34, "poly", "dark", bevel=.07)
    for s in (-1, 1):
        plate("arm", [(-1.3, .72, .1), (-.55, .72, .1), (-.38, .5, .1), (-.55, .28, .1), (-1.3, .28, .1)], .05, "raw", "body", bevel=.03, y=s * .56)
    screws([(-1.08, .5), (-1.55, .95), (-1.2, -.5), (-1.1, 1.32)], .09, .53)
    screws([(1.55, -.6), (2.95, -.6)], .08, .34)
    leds([(1.95, -.6), (2.25, -.6), (2.55, -.6)], .35, r=.055)
    plate("hammer", [(-1.7, .95), (-2.35, 1.5, .08), (-2.2, 1.72, .08), (-1.55, 1.5)], .14, "raw", "body", bevel=.03)
    # grip and guard
    plate("tang", [(-2.35, -.2, .1), (-1.7, -.3), (-.75, -.85), (-1.0, -1.15), (-2.05, -1.0), (-2.2, -.6, .1)], .42, "blued", "dark", bevel=.08)
    handle((-1.5, -.95), (-2.2, -3.05), .5, .52, .42, "poly", "polycheck", n=3.6, fingers=.06, bow=.1)
    loft("butt", [(-2.19, -3.02, .6, .47, 4), (-2.27, -3.3, .64, .49, 4)], "raw", "dark", dome=(.05, .1))
    plate("guard", [(-1.4, -.85), (.95, -.85), (.8, -1.55, .2), (.4, -1.92, .15), (-1.35, -1.92)], .14, "blued", "body", bevel=.035,
          holes=[[(-1.02, -1.02, .1), (.74, -1.02, .1), (.62, -1.5, .15), (.32, -1.76, .1), (-1.1, -1.76, .1)]])
    trigger(-.45, -.9, .66)


concepts.GUNS = {"nightwatch": (nightwatch, (.95, 0, -.75), 8.9), "ghostline": (ghostline, (1.3, 0, -.35), 9.3), "kingpin": (kingpin, (.95, 0, -.65), 8.6)}
concepts.main()
