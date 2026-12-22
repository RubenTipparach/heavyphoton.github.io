"""The classics again, built for depth: round barrels round a live plasma
cell, armour in layers, chrome HEAVY sunk in a dark bay, PHOTON in neon.

    blender -b --factory-startup -P scifi.py -- fiver|fiverk|fiverp|fivern|fivera|leviathan|pulsar|kilo|ninety|apex|clairon OUT [--views hero,front,side] [--samples N] [--scale S] [--save]

bloom.py adds the glow round the lit parts afterwards.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cyber  # noqa: E402
import logo_guns as lg  # noqa: E402
from cyber import *  # noqa: F401,F403,E402
from futureguns import shell  # noqa: E402
from longguns import inlay, shrunk  # noqa: E402
from sketches import HERE, cast  # noqa: E402
import json  # noqa: E402

D = "hull"


# ---- materials ---------------------------------------------------------------

def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    M[name] = m
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], lambda k: nt.nodes.new("ShaderNode" + k), nt.links.new


def grooves(name, scale, bw, rh, depth):
    """Panel lines pressed into a finish, with each panel a shade apart."""
    nt = M[name].node_tree
    p = nt.nodes["Principled BSDF"]
    tc, mp, br, bm, mx = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexBrick", "Bump", "Mix")]
    mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    mp.inputs["Location"].default_value = (.13, .21, 0)
    br.offset, br.squash = .37, .7
    for k, v in (("Scale", scale), ("Mortar Size", .007), ("Mortar Smooth", .25), ("Brick Width", bw), ("Row Height", rh)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (1, 1, 1, 1), (.80, .82, .86, 1), (.25, .25, .27, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], br.inputs["Vector"])
    bm.invert = True
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = .8, depth
    nt.links.new(br.outputs["Fac"], bm.inputs["Height"])
    old = p.inputs["Normal"].links[0].from_socket
    nt.links.new(old, bm.inputs["Normal"])
    nt.links.new(bm.outputs[0], p.inputs["Normal"])
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1
    nt.links.new(p.inputs["Base Color"].links[0].from_socket, mx.inputs["A"])
    nt.links.new(br.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])


_mats = kit.materials


def materials():
    _mats()
    worn("hull", (.050, .058, .074), (.50, .53, .58), .34, .66, .35)
    grooves("hull", 1.0, 2.3, 1.05, .02)
    worn("plating", (.105, .12, .15), (.62, .65, .7), .3, .66, .4)
    grooves("plating", 1.0, 1.7, .83, .02)
    worn("white", (.72, .73, .74), (.10, .10, .11), .3, .74, .2, metal=0.0)
    grooves("white", 1.0, 1.9, .9, .02)
    nt, p, new, ln = nodes("chrome")
    p.inputs["Base Color"].default_value, p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = (.93, .94, .96, 1), 1, .09
    # Polished silver for the name: bright at the top, a dark horizon across the
    # middle of each letter, bright again below it.
    nt, p, new, ln = nodes("silver")
    tc, sp, rp = new("TexCoord"), new("SeparateXYZ"), new("ValToRGB")
    el = rp.color_ramp.elements
    for _ in range(3):
        el.new(.5)
    for e_, (q, v) in zip(el, ((0, .66), (.36, 1.0), (.44, .56), (.60, .82), (1, 1.0))):
        e_.position, e_.color = q, (v * .96, v * .98, v, 1)
    ln(tc.outputs["Generated"], sp.inputs[0])
    ln(sp.outputs["Z"], rp.inputs[0])
    ln(rp.outputs[0], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = 1, .16
    nt, p, new, ln = nodes("pit")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (.006, .008, .012, 1), .32
    # Plasma with filaments running down the barrel.
    nt, p, new, ln = nodes("arc")
    tc, mp, n, r = new("TexCoord"), new("Mapping"), new("TexNoise"), new("ValToRGB")
    mp.inputs["Scale"].default_value = (.55, 2.6, 2.6)
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 1.5, 5, 1.4
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .36, (0, .055, .30, 1), .66, (.75, .98, 1, 1)
    a = e.new(.5)
    a.color = (0, .50, 1, 1)
    ln(tc.outputs["Object"], mp.inputs[0])
    ln(mp.outputs[0], n.inputs["Vector"])
    ln(n.outputs["Fac"], r.inputs[0])
    ln(r.outputs[0], p.inputs["Emission Color"])
    p.inputs["Base Color"].default_value, p.inputs["Emission Strength"].default_value = (0, .02, .04, 1), 2.4
    # The same plasma as a calm field, bright enough to read black letters on.
    nt, p, new, ln = nodes("field")
    tc, mp, n, r = new("TexCoord"), new("Mapping"), new("TexNoise"), new("ValToRGB")
    mp.inputs["Scale"].default_value = (.35, 1, 2.2)
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 1.3, 4, 1.2
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .34, (0, .17, .62, 1), .68, (.10, .78, 1, 1)
    ln(tc.outputs["Object"], mp.inputs[0])
    ln(mp.outputs[0], n.inputs["Vector"])
    ln(n.outputs["Fac"], r.inputs[0])
    ln(r.outputs[0], p.inputs["Emission Color"])
    p.inputs["Base Color"].default_value, p.inputs["Emission Strength"].default_value = (0, .02, .04, 1), 1.25
    nt, p, new, ln = nodes("jet")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = (.004, .005, .008, 1), .38, 0
    # A cheap clear sleeve: see through face on, mirror at the rim.
    nt, p, new, ln = nodes("sleeve")
    tr, gl, fr, mx = new("BsdfTransparent"), new("BsdfGlossy"), new("Fresnel"), new("MixShader")
    tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, fr.inputs[0].default_value = (.80, .94, 1, 1), .04, 1.5
    ln(fr.outputs[0], mx.inputs[0])
    ln(tr.outputs[0], mx.inputs[1])
    ln(gl.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    for k, c, s in (("neon", (.0, .50, 1), 2.1), ("strip", (.0, .42, 1), 2.2), ("ember", (1, .16, .01), 2.2), ("spark", (.45, .88, 1), 5), ("bar_c", (.0, .30, .8), .8), ("bar_o", (1, .16, .02), .7)):
        nt, p, new, ln = nodes(k)
        p.inputs["Base Color"].default_value, p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0, 0, 0, 1), (*c, 1), s


# ---- stage -------------------------------------------------------------------

def card(loc, tgt, size, stops, power):
    """A reflection card: seen only in the metal, graded top to bottom."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    o["id"], o.location = "stage", loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
    o.scale = (*size, 1)
    m = bpy.data.materials.new("card")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, sp, r, e, out = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB", "Emission", "OutputMaterial")]
    el = r.color_ramp.elements
    while len(el) < len(stops):
        el.new(.5)
    for x, (p, c) in zip(el, stops):
        x.position, x.color = p, (*c, 1)
    e.inputs[1].default_value = power
    for a, b in ((tc.outputs["Generated"], sp.inputs[0]), (sp.outputs["Y"], r.inputs[0]), (r.outputs[0], e.inputs[0]), (e.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    o.data.materials.append(m)
    for v in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission"):
        setattr(o, v, False)


def stage(sc, floor):
    sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.006, .009, .016, 1)
    # Chrome sky: dark floor, a hard bright horizon, then blue up to white.
    card((-9, -15, 3), (0, 0, 0), (26, 15), [(.0, (.01, .015, .03)), (.36, (.05, .07, .11)), (.43, (.02, .03, .05)), (.46, (1, 1, 1)), (.62, (.35, .48, .66)), (1, (.9, .95, 1))], 1.5)
    card((-4.3, -7.6, -.9), (0, 0, 0), (13, 3.4), [(0, (.55, .60, .70)), (.5, (1, 1, 1)), (1, (.70, .78, .92))], 1.15)
    area((1.0, -5.5, 8.5), (.5, 0, 0), (10, 1.6), 1900, (.92, .96, 1.0))
    area((-9, 4, 3.5), (-1, 0, 0), (1.2, 7), 2000, (1.0, .36, .10))
    area((4, 6.5, 4.5), (1, 0, .3), (11, .8), 1900, (.22, .68, 1.0))
    area((10, -4, .5), (2, 0, 0), (1.2, 6), 380, (.45, .76, 1.0))
    area((-2, -7, -1.4), (0, 0, 0), (9, .6), 160, (.5, .75, 1.0))
    # The lamps light the gun and leave the floor to mirror it.
    col = bpy.data.collections.new("gun")
    for o in sc.objects:
        if o.type in ("MESH", "CURVE") and o.get("id") != "stage":
            col.objects.link(o)
    for o in sc.objects:
        if o.type == "LIGHT":
            o.light_linking.receiver_collection = col
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, floor))
    o = bpy.context.object
    o["id"] = "stage"
    nt, p, new, ln = nodes("floor")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (.012, .015, .022, 1), .2
    n, b = new("TexNoise"), new("MapRange")
    n.inputs["Scale"].default_value = 40
    n.inputs["Detail"].default_value = 6
    b.inputs["To Min"].default_value, b.inputs["To Max"].default_value = .12, .34
    ln(n.outputs["Fac"], b.inputs[0])
    ln(b.outputs[0], p.inputs["Roughness"])
    o.data.materials.append(M["floor"])
    # Light bars far behind, soft in the lens and drawn out on the floor.
    for x, y, h, k in ((-24.5, 12, 7, "bar_o"), (-23.5, 16, 10, "bar_c"), (1.5, 25, 10, "bar_c"), (5.0, 24, 7, "bar_o")):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, floor + h / 2 + .5))
        c = bpy.context.object
        c["id"], c.scale = "stage", (.16, .16, h)
        c.data.materials.append(M[k])


# ---- parts -------------------------------------------------------------------

def pipe(x0, x1, z, y, r, mat="chrome", n=0):
    """A rod or pod alongside, both sides when y is not 0."""
    for s in ((-1, 1) if y else (0,)):
        lathe("pipe", [(x0, 0), (x0, r, r * .3), (x1, r, r * .3), (x1, 0)], mat, "body", at=(0, s * y, z), segs=48)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            lathe("band", [(x - .05, r * .8), (x - .05, r * 1.25, .02), (x + .05, r * 1.25, .02), (x + .05, r * .8)], "raw", "dark", at=(0, s * y, z), segs=48, closed=True)


def cable(pts, r=.07, mat="poly"):
    for s in (-1, 1):
        tube("cable", [(x, s * y, z) for x, y, z in pts], r, mat)


def fins(n, pts, hw, mat, z, turn=0.0):
    """Plates standing round the barrel. pts are (x, distance from its axis)."""
    for i in range(n):
        o = plate("fin", pts, hw, mat, "body", bevel=.03, segs=2)
        o.matrix_world = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(2 * pi * i / n + turn, 4, "X")


def letters(key, x0, x1, z0, z1, y, mat, accent=None, h=.09, bevel=.035):
    """A word standing off both sides; h is its half thickness."""
    d = json.load(open(os.path.join(HERE, "og_letters.json")))[key]
    xs, ys = [p[0] for g in d for p in g["out"]], [p[1] for g in d for p in g["out"]]
    a, b, c, e = min(xs), max(xs), min(ys), max(ys)
    for s in (-1, 1):
        def f(q):
            t = [((x - a) / (b - a), (v - c) / (e - c)) for x, v in q]
            return [(x0 + u * (x1 - x0) if s < 0 else x1 - u * (x1 - x0), z1 - v * (z1 - z0)) for u, v in t]
        for g in d:
            m = accent if accent and g["i"] == 2 else mat
            # Thin neon, or its lit sides fill the counters from an angle.
            plate(key + g["c"], f(g["out"]), .03 if m == "neon" else h, m, "letter", bevel=bevel, segs=2, y=s * y, holes=[f(q) for q in g["holes"]])


def oct_(x0, x1, z0, z1, c):
    return [(x0, z0 + c), (x0, z1 - c), (x0 + c, z1), (x1 - c, z1), (x1, z1 - c), (x1, z0 + c), (x1 - c, z0), (x0 + c, z0)]


def bay(key, x0, x1, z0, z1, y, mat="silver", accent=None, frame="plating", rim=.13, led="strip", deep=.13):
    """A word in a dark recess: raised frame, black floor, light along its lip."""
    for s in (-1, 1):
        plate("floor", oct_(x0 - .04, x1 + .04, z0 - .04, z1 + .04, .1), .02, "pit", "void", bevel=0, y=s * y)
        plate("frame", oct_(x0 - rim, x1 + rim, z0 - rim, z1 + rim, .2), deep, frame, "body", bevel=.035, segs=2, y=s * y, holes=[oct_(x0, x1, z0, z1, .12)])
        if led:
            for z in (z0 + .035, z1 - .035):
                plate("lip", [(x0 + .16, z - .018), (x1 - .16, z - .018), (x1 - .16, z + .018), (x0 + .16, z + .018)], .03, led, "glow", bevel=.005, segs=1, y=s * (y + .03))
    m = .15 * (z1 - z0)
    letters(key, x0 + m * 1.3, x1 - m * 1.3, z0 + m, z1 - m, y + deep * .75, mat, accent)


def cell(x0, x1, z, r, n):
    """The photon chamber: a live core in a clear sleeve, wound with coils."""
    lathe("core", [(x0, r * .62), (x1, r * .62)], "arc", "glow", at=(0, 0, z), segs=64)
    lathe("sleeve", [(x0, r), (x1, r)], "sleeve", "none", at=(0, 0, z), segs=96)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        torus("coil", x, r * 1.05, .055, "chrome", "body", squash=1.7, at=(0, 0, z), segs=96)


def collar(x0, x1, z, r, mat="plating", lit=True):
    """A turned collar with bolts round its face and a lit groove."""
    m = (x0 + x1) / 2
    lathe("collar", [(x0, r * .6), (x0, r * .9, .03), (x0 + .08, r, .04), (m - .07, r, .02), (m - .05, r * .9), (m + .05, r * .9), (m + .07, r, .02), (x1 - .08, r, .04), (x1, r * .9, .03), (x1, r * .6)], mat, "body", at=(0, 0, z), segs=96, smooth=25)
    if lit:
        lathe("groove", [(m - .045, r * .925), (m + .045, r * .925)], "strip", "glow", at=(0, 0, z), segs=96)
    for i in range(8):
        a = pi / 8 + i * pi / 4
        lathe("bolt", [(x1 - .02, .05), (x1 + .05, .05, .01), (x1 + .05, 0)], "chrome", "dark", at=(0, r * .74 * math.cos(a), z + r * .74 * math.sin(a)), segs=12)


def emitter(x, z, r, l=2.6, n=4, mat="hull", tip="white", hoop="chrome"):
    """The business end: prongs held round a naked core, and a lit throat."""
    lathe("neck", [(x, r * .9), (x + .25, r * .9, .04), (x + .4, r * .66, .05), (x + l * .45, r * .6, .03), (x + l * .45, 0)], "raw", "dark", at=(0, 0, z), segs=96)
    for i in range(4):
        torus("nr", x + .55 + i * .16, r * .66, .04, "chrome", "body", at=(0, 0, z))
    lathe("core", [(x + l * .4, r * .3), (x + l * .97, r * .2), (x + l * 1.04, 0)], "neon", "glow", at=(0, 0, z), segs=48)
    fins(n, [(x + .15, r * .62), (x + .3, r * 1.12), (x + l * .55, r * 1.12), (x + l * .8, r * .92), (x + l * .8, r * .55), (x + l * .5, r * .55)], r * .17, mat, z, pi / n)
    fins(n, [(x + l * .78, r * .5), (x + l * .78, r * .94), (x + l, r * .74), (x + l * 1.08, r * .42)], r * .21, tip, z, pi / n)
    fins(n, [(x + .5, r * 1.1), (x + l * .5, r * 1.1), (x + l * .5, r * 1.15), (x + .5, r * 1.15)], r * .06, "strip", z, pi / n)
    lathe("hoop", [(x + l * .66, r * .84), (x + l * .66, r * 1.2, .03), (x + l * .74, r * 1.2, .03), (x + l * .74, r * .84)], hoop, "dark" if hoop == "raw" else "body", at=(0, 0, z), segs=96, closed=True)


def guard(x0, x1, z, r, n=11, key="PHOTON", half=.44, pad=.4):
    """A word's shroud: side shields over the cell, open above and below."""
    cell(x0, x1, z, r, n)
    for s in (-1, 1):
        cast("shield", oct_(x0 + .12, x1 - .12, z - half - .16, z + half + .16, .18), .13, .07, D, y=s * r * .98)
    bay(key, x0 + pad, x1 - pad, z - half, z + half, r * .98 + .13, *(("silver", None) if key == "HEAVY" else ("neon", "silver")), rim=.1, led="strip" if key == "HEAVY" else None, deep=.07)


def magazine(pts, core, hw=.25):
    """A dark casing with lit cells behind a window. core is the window."""
    shell("mag", pts, hw, D, "dark", ch=.05, holes=[core])
    plate("charge", core, hw * .55, "arc", "glow", bevel=0)
    (ax, az), (bx, bz), (cx, cz), (dx, dz) = [p[:2] for p in core]
    for i in range(1, 6):
        t = i / 6
        l, q = (ax + (dx - ax) * t, az + (dz - az) * t), (bx + (cx - bx) * t, bz + (cz - bz) * t)
        plate("bar", [(l[0] - .04, l[1] + .035), (q[0] + .04, q[1] + .035), (q[0] + .04, q[1] - .035), (l[0] - .04, l[1] - .035)], hw * .8, "chrome", "body", bevel=.02, segs=2)


def grip(a, b, w=.95):
    handle(a, b, .56, .5, .34, "poly", "polycheck")
    u = (Vector(b) - Vector(a)).normalized()
    f = Vector((-u.y, u.x))
    p, q = Vector(b) - u * .05, Vector(b) + u * .22
    plate("butt", [tuple(p + f * .62) + (.05,), tuple(q + f * .66) + (.06,), tuple(q - f * .66) + (.06,), tuple(p - f * .62) + (.05,)], .4, "raw", "dark", bevel=.06)


def spine(x0, x1, z, n, hw=.2):
    """A toothed top rail with a light line under the teeth."""
    cast("spine", [(x0, z), (x0 + .12, z + .2), (x1 - .2, z + .2), (x1, z)], hw, .03, D, "dark")
    ribs(x0 + .2, x1 - .25, n, z + .18, .1, hw * .9, "raw")
    inlay([(x0 + .3, z + .12), (x1 - .4, z + .12), (x1 - .36, z + .07), (x0 + .26, z + .07)], hw, "strip", d=.02)


def holo(x, z):
    """A holographic sight: an armoured hood round a sheet of light."""
    shell("hood", [(x, z), (x, z + .62), (x + .2, z + .82), (x + .85, z + .82), (x + 1.05, z + .55), (x + 1.05, z)], .27, "plating", "dark", ch=.04, holes=[[(x + .18, z + .16), (x + .18, z + .56), (x + .28, z + .66), (x + .78, z + .66), (x + .88, z + .5), (x + .88, z + .16)]])
    plate("pane", [(x + .5, z + .18), (x + .54, z + .18), (x + .54, z + .64), (x + .5, z + .64)], .22, "strip", "glow", bevel=0)


# ---- the guns ----------------------------------------------------------------

def kilo():
    """M4."""
    z = .95
    cast("receiver", [(-3.0, .1), (-3.0, 1.45), (-2.55, 1.95), (2.35, 1.95), (2.75, 1.55), (2.75, .1)], .56, .16, D, ch2=.2)
    bay("HEAVY", -2.62, 2.42, .42, 1.62, .55)
    shell("lower", [(-2.95, .2), (2.7, .2), (2.7, -.2), (2.4, -1.15), (.75, -1.15), (.55, -.95), (-.55, -1.05), (-1.0, -.85), (-1.9, -.7), (-2.95, -.2)], .4, "plating", "dark", ch=.08, holes=[[(.45, -.2, .08), (-.7, -.2, .08), (-.85, -.72, .12), (.35, -.68, .12)]])
    cast("well", [(.75, -.25), (2.5, -.25), (2.3, -1.3), (.8, -1.3)], .48, .08, D, "dark")
    inlay([(1.05, -.55), (2.05, -.55), (1.98, -.68), (1.05, -.68)], .48, "ember")
    grip((-1.4, -.6), (-2.1, -2.6))
    lg.trig(-.28, -.2, .5)
    magazine([(.95, -1.1), (2.18, -1.1), (2.4, -2.0), (2.85, -3.1), (1.6, -3.45), (1.16, -2.2)], [(1.2, -1.45), (1.98, -1.45), (2.45, -2.85), (1.72, -3.05)])
    guard(3.0, 7.7, z, .72)
    collar(2.65, 3.1, z, .9)
    collar(7.6, 8.15, z, .92, "white")
    cast("top", [(2.4, 1.82), (2.6, 2.05), (7.9, 2.05), (8.2, 1.75), (8.0, 1.62), (2.8, 1.62)], .22, .05, "plating", "dark")
    cast("keel", [(2.5, .22), (8.0, .22), (7.7, -.1), (6.2, -.3), (5.8, -.62), (3.2, -.62), (2.5, -.45)], .34, .08, D, "dark")
    inlay([(3.3, -.2), (5.6, -.2), (5.45, -.36), (3.3, -.36)], .34, "strip")
    pipe(2.9, 7.7, .12, .52, .1, n=3)
    shell("carry", [(-2.4, 1.85), (-2.1, 2.7), (-1.6, 2.98), (1.5, 2.98), (2.3, 2.65), (2.55, 1.85)], .2, D, "dark", ch=.06, holes=[[(-1.75, 2.05, .06), (-1.5, 2.55, .1), (1.45, 2.55, .1), (1.75, 2.05, .06)]])
    spine(-1.6, 1.6, 2.92, 14)
    inlay([(-1.35, 2.82), (1.3, 2.82), (1.3, 2.72), (-1.35, 2.72)], .2, "strip")
    fins(1, [(7.55, .8), (7.75, 1.75), (8.0, 1.75), (8.2, .8)], .11, D, z)
    pipe(-5.6, -2.8, 1.12, 0, .3, "raw", 4)
    pipe(-5.4, -2.9, .62, .2, .11)
    cast("stock", [(-6.7, 1.6), (-4.6, 1.6), (-4.1, 1.3), (-4.1, .85), (-4.9, .5), (-5.4, -.9), (-6.7, -1.25)], .36, .12, D, "dark", ch2=.16)
    cast("cheek", [(-6.4, 1.52), (-6.2, 1.84), (-4.6, 1.84), (-4.2, 1.5)], .3, .08, "white")
    inlay([(-6.3, 1.1), (-4.7, 1.1), (-4.85, .95), (-6.3, .95)], .36, "strip")
    inlay([(-6.3, .35), (-5.45, .35), (-5.75, -.5), (-6.3, -.62)], .36, "pit", "void", .02)
    cast("pad", [(-6.65, 1.65), (-6.95, 1.5), (-6.95, -1.15), (-6.65, -1.3)], .4, .08, "poly", "dark")
    cable([(-2.7, .5, .1), (-3.3, .55, -.2), (-4.2, .42, .1), (-4.6, .3, .6)], .06)
    cable([(2.3, .5, -.3), (2.9, .62, -.5), (3.7, .5, -.45)], .06, "wire")
    emitter(8.1, z, .62, 3.0)


def ninety():
    """P90."""
    shell("loops", [(-3.6, .3), (5.0, .3), (5.0, -.15), (4.4, -.5), (3.9, -1.8), (3.3, -2.15), (1.5, -2.15), (1.1, -2.6), (-.3, -2.6), (-1.1, -1.85), (-3.6, -1.6)], .42, "plating", "dark", ch=.12,
          holes=[[(3.55, -.45, .15), (1.75, -.45, .12), (1.5, -.95, .12), (1.5, -1.65, .12), (3.1, -1.65, .2)],
                 [(.35, -.45, .12), (-1.9, -.45, .2), (-2.1, -.8, .2), (-1.4, -1.2, .2), (-.4, -1.85, .12), (.1, -1.8, .12)]])
    grip((.98, -.45), (.62, -2.1))
    cast("shell", [(-5.4, .7), (-5.0, 1.2), (4.1, 1.2), (5.0, .75), (5.0, .0), (4.5, -.3), (-2.7, -.3), (-3.2, -.7), (-3.5, -1.8), (-5.1, -1.95), (-5.4, -1.6)], .66, .16, D, ch2=.24)
    bay("PHOTON", -4.4, 2.7, .02, .92, .65, "neon", "silver", led=None)
    cast("heel", [(-5.75, .9), (-5.3, 1.3), (-4.75, 1.3), (-4.75, .55), (-4.45, .1), (-4.45, -1.3), (-4.8, -2.05), (-5.45, -2.1), (-5.75, -1.7)], .56, .14, "white", ch2=.2)
    inlay([(-5.45, -.3), (-4.75, -.3), (-4.75, -.5), (-5.45, -.5)], .56, "strip")
    inlay([(-5.45, -.75), (-4.85, -.75), (-4.85, -.95), (-5.45, -.95)], .56, "strip")
    inlay([(3.05, .72), (3.95, .72), (4.2, .5), (3.05, .5)], .66, "ember")
    inlay([(3.05, .3), (4.35, .3), (4.35, .1), (3.05, .1)], .66, "strip")
    lg.trig(2.35, -.42, .55)
    z = 1.92
    guard(-4.4, 2.6, z, .7, 15, "HEAVY", .46)
    collar(-4.95, -4.3, z, .86, "white")
    collar(2.5, 2.95, z, .86)
    cast("bridge", [(-4.6, 1.2), (3.0, 1.2), (2.8, 1.45), (-4.4, 1.45)], .42, .05, "plating", "dark")
    cast("riser", [(2.7, 1.1), (2.9, 2.75), (4.3, 2.75), (4.9, 1.1)], .4, .1, D, "dark")
    inlay([(3.15, 2.2), (4.2, 2.2), (4.45, 1.55), (3.15, 1.55)], .4, "pit", "void", .02)
    inlay([(3.25, 2.05), (4.1, 2.05), (4.14, 1.95), (3.25, 1.95)], .42, "strip")
    holo(3.0, 2.7)
    pipe(-3.4, 2.4, 1.22, .62, .09, n=4)
    cable([(-4.6, .5, 1.3), (-4.0, .75, 1.1), (-3.4, .62, 1.22)], .06)
    pipe(2.9, 5.6, -.02, .42, .1, n=2)
    collar(4.8, 5.3, .38, .56)
    emitter(5.2, .38, .46, 2.6, 3)


def apex():
    """APC9."""
    z = .95
    cast("receiver", [(-2.9, .1), (-2.9, 1.6), (-2.6, 1.95), (2.4, 1.95), (2.75, 1.65), (2.75, .1)], .56, .14, D, ch2=.2)
    bay("HEAVY", -2.5, 2.4, .4, 1.62, .55)
    shell("lower", [(-2.85, .2), (2.7, .2), (2.7, -.35), (2.5, -1.2), (.95, -1.2), (.75, -1.0), (-.5, -1.1), (-.9, -.95), (-1.7, -.75), (-2.85, -.25)], .4, "plating", "dark", ch=.08, holes=[[(.7, -.24, .08), (-.55, -.24, .08), (-.7, -.8, .12), (.6, -.72, .12)]])
    grip((-1.28, -.65), (-1.75, -2.65))
    lg.trig(-.1, -.24, .5)
    cast("well", [(1.0, -.4), (2.6, -.4), (2.5, -1.4), (1.1, -1.4)], .46, .08, D, "dark")
    inlay([(1.25, -.65), (2.3, -.65), (2.28, -.78), (1.25, -.78)], .46, "ember")
    magazine([(1.18, -1.2), (2.38, -1.2), (2.85, -3.75), (1.6, -3.75)], [(1.42, -1.55), (2.2, -1.55), (2.55, -3.5), (1.78, -3.5)])
    spine(-2.5, 3.9, 1.92, 34)
    holo(-1.9, 2.18)
    shell("front", [(2.9, 2.1), (3.05, 2.65), (3.4, 2.65), (3.75, 2.1)], .16, D, "dark", ch=.03)
    cast("vents", [(2.7, .0), (2.7, 1.75), (4.05, 1.75), (4.3, 1.45), (4.3, .3), (3.9, -.05)], .6, .14, "white", ch2=.2)
    for i in range(4):
        q = 1.36 - i * .3
        inlay([(3.0, q), (3.95, q), (3.85, q - .16), (2.9, q - .16)], .6, "pit", "void", .02)
        inlay([(3.05, q - .05), (3.86, q - .05), (3.82, q - .11), (3.01, q - .11)], .615, "strip")
    lathe("neck", [(4.2, .5), (4.9, .5)], "raw", "dark", at=(0, 0, z), segs=96)
    for i in range(3):
        torus("nr", 4.42 + i * .14, .52, .055, "chrome", at=(0, 0, z))
    guard(5.0, 9.9, z, .86, 10, half=.5)
    for x0, x1, m in ((4.65, 5.15, "plating"), (9.8, 10.45, "white")):
        lathe("cap", [(x0, .5), (x0, 1.0, .05), (x0 + .14, 1.14, .04), (x1 - .14, 1.14, .04), (x1, 1.0, .05), (x1, .5)], m, at=(0, 0, z), segs=8, smooth=15).matrix_world = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(pi / 8, 4, "X")
    for a in (45, 135, 225, 315):
        o = lathe("tie", [(4.9, 0), (4.9, .1), (10.1, .1), (10.1, 0)], "chrome", segs=32)
        o.location = (0, .98 * math.cos(math.radians(a)), z + .98 * math.sin(math.radians(a)))
    emitter(10.3, z, .5, 1.7, 6)
    shell("stock", [(-2.8, 1.7), (-5.6, 1.7), (-6.1, 1.35), (-6.1, -1.1), (-5.6, -1.3), (-5.2, -.05), (-4.7, .5), (-2.8, .6)], .3, D, "dark", ch=.09, holes=[[(-3.4, 1.35, .08), (-5.1, 1.35, .08), (-4.65, .88, .08), (-3.4, .95, .08)]])
    cast("cheek", [(-5.6, 1.62), (-5.4, 1.95), (-3.5, 1.95), (-3.2, 1.62)], .3, .08, "white")
    cast("hinge", [(-3.15, 1.8), (-2.7, 1.8), (-2.7, .3), (-3.15, .3)], .42, .06, "raw")
    inlay([(-5.85, 1.1), (-5.6, 1.1), (-5.6, -.4), (-5.85, -.7)], .3, "strip")
    cable([(-2.6, .5, .1), (-3.2, .5, -.1), (-4.0, .34, .2), (-4.6, .26, .7)], .06)
    cable([(2.6, .5, -.2), (3.4, .66, -.4), (4.3, .6, -.25), (4.8, .5, .2)], .07, "wire")


def clairon():
    """FAMAS."""
    cast("shell", [(-5.9, .9), (-5.4, 1.5), (3.2, 1.5), (3.9, 1.1), (3.9, .25), (3.4, -.1), (-1.4, -.1), (-1.95, -.85), (-2.6, -1.1), (-5.2, -1.4), (-5.9, -1.0)], .62, .16, D, ch2=.24)
    bay("PHOTON", -4.9, 2.7, .2, 1.18, .61, "neon", "silver", led=None)
    cast("butt", [(-6.35, 1.0), (-5.8, 1.6), (-5.15, 1.6), (-5.15, -1.5), (-5.6, -1.55), (-6.35, -1.15)], .54, .13, "white", ch2=.2)
    inlay([(-6.0, .5), (-5.4, .5), (-5.4, .32), (-6.0, .32)], .54, "strip")
    inlay([(-4.8, -.35), (-2.6, -.35), (-2.85, -.6), (-4.8, -.6)], .62, "pit", "void", .02)
    inlay([(-4.65, -.42), (-2.95, -.42), (-3.02, -.52), (-4.65, -.52)], .635, "ember")
    magazine([(-4.6, -1.1), (-3.3, -.95), (-3.0, -3.0), (-4.35, -3.2)], [(-4.32, -1.5), (-3.5, -1.42), (-3.3, -2.75), (-4.15, -2.9)])
    shell("frame", [(-1.7, .2), (3.9, .3), (4.5, .05), (3.4, -.5), (2.5, -1.6), (.1, -1.75), (-.35, -1.4), (-1.3, -.9), (-1.7, -.5)], .42, "plating", "dark", ch=.1, holes=[[(2.6, -.35, .12), (.45, -.35, .12), (.25, -1.25, .15), (2.0, -1.18, .15)]])
    grip((-.55, -.75), (-1.1, -2.75))
    lg.trig(.85, -.32, .55)
    shell("arch", [(-3.5, 1.4), (-3.0, 3.0), (-2.7, 3.2), (3.9, 3.2), (4.5, 2.75), (5.3, 1.5), (5.3, 1.1), (3.4, 1.1), (3.1, 1.4)], .3, D, "dark", ch=.1)
    bay("HEAVY", -2.4, 3.35, 1.82, 2.86, .33, deep=.12)
    inlay([(3.75, 2.7), (4.15, 2.7), (4.75, 1.72), (3.75, 1.72)], .3, "pit", "void", .02)
    for i in range(4):
        q = 2.55 - i * .22
        inlay([(3.82, q), (4.2 + i * .13, q), (4.26 + i * .13, q - .1), (3.82, q - .1)], .315, "strip")
    spine(-2.3, 3.5, 3.16, 30)
    pipe(-3.3, 4.6, 1.6, .5, .1, n=5)
    cell(3.8, 5.9, .72, .5, 6)
    collar(3.6, 4.05, .72, .74)
    collar(5.75, 6.25, .72, .7, "white")
    cast("chin", [(3.7, .15), (6.1, .15), (5.8, -.15), (4.2, -.35), (3.4, -.35)], .34, .07, "plating", "dark")
    cable([(3.2, .55, .0), (4.0, .7, -.1), (4.9, .6, .05), (5.6, .5, .4)], .06, "wire")
    emitter(6.15, .72, .52, 3.1)


def px(*pts):
    """Points off the MP5K reference photo (1400 x 1000), into gun units."""
    return [((p[0] - 935) / 80, (415 - p[1]) / 80) + tuple(p[2:]) for p in pts]


def stub(x, z, r, l):
    """A short muzzle: hoop, three stub prongs and the bare core."""
    lathe("neck", [(x, r * 1.1), (x + .12, r * 1.1, .03), (x + .2, r * .72, .03), (x + l * .55, r * .72, .02), (x + l * .55, 0)], "raw", "dark", at=(0, 0, z), segs=96)
    for i in range(2):
        torus("nr", x + .3 + i * .14, r * .76, .035, "chrome", "body", at=(0, 0, z))
    lathe("core", [(x + l * .5, r * .42), (x + l * .96, r * .3), (x + l, 0)], "neon", "glow", at=(0, 0, z), segs=48)
    lathe("hoop", [(x + l * .58, r * .8), (x + l * .58, r * 1.05, .03), (x + l * .74, r * 1.05, .03), (x + l * .74, r * .8)], "chrome", "body", at=(0, 0, z), segs=96, closed=True)
    fins(3, [(x + l * .5, r * .56), (x + l * .5, r * .98), (x + l * .9, r * .9), (x + l * 1.05, r * .62), (x + l * .98, r * .52)], r * .2, "white", z, pi / 3)


def spike(x, z):
    """Pulsar's nose cut down for Fiver: a short bare beam and three small
    rings floating on it, with nothing round them."""
    lathe("beam", [(x - .1, .14), (x + 1.0, .085), (x + 1.85, 0)], "neon", "glow", at=(0, 0, z), segs=64)
    turn8 = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(pi / 8, 4, "X")
    for d, q in ((.27, .45), (.66, .385), (1.02, .32)):
        lathe("ring", [(x + d, q - .11), (x + d, q, .025), (x + d + .15, q, .025), (x + d + .15, q - .11)], "white", "body", segs=8, closed=True, smooth=15).matrix_world = turn8
        lathe("ringl", [(x + d + .03, q - .115), (x + d + .12, q - .115)], "strip", "glow", segs=8, smooth=15).matrix_world = turn8


def recess(key, pts, hole, y, at, mat):
    """A word sunk in a panel cut along the gun's own lines, no frame."""
    for s in (-1, 1):
        plate("floor", hole, .02, "pit" if mat != "neon" else "jet", "void", bevel=0, y=s * y)
        plate("skin", pts, .11, D, "body", bevel=.035, segs=2, y=s * y, holes=[hole])
    letters(key, *at, y + .08, mat, "silver" if mat == "neon" else None)


def fiver(stocked=True, nose="stub", stacked=False, text="plaque", tuned=False):
    """MP5K, drawn over a photo of one so the proportions are the real
    gun's. Stacked puts PHOTON under HEAVY and leaves the barrel bare."""
    z = .73
    e = 82 if stacked else 0
    cast("receiver", px((628, 418), (628, 318), (650, 297), (930 + e, 297), (948 + e, 312), (948 + e, 418)), .56, .1, D, ch2=.2)
    if text == "contour":
        # The recess is the receiver's own outline, stepped in.
        recess("HEAVY", px((629, 417), (629, 319), (651, 298), (1011, 298), (1029, 313), (1029, 417)),
               px((644, 403), (644, 326), (658, 311), (1005, 311), (1015, 319), (1015, 403)), .54, (-3.42, .78, .27, 1.18), "silver")
        cast("housing", px((634, 412), (980, 412), (980, 500), (690, 500), (658, 456), (634, 446)), .42, .06, D, ch2=.12)
        recess("PHOTON", px((636, 419), (978, 419), (978, 499), (691, 499), (660, 455), (636, 444)),
               px((652, 429), (966, 429), (966, 488), (698, 488), (670, 447), (652, 439)), .42, (-2.86, .24, -.82, -.26), "neon")
    else:
        bay("HEAVY", -3.70, .90 if stacked else -.13, .20, 1.27, .55, rim=.11)
    if stacked and text == "plaque":
        cast("housing", px((676, 412), (970, 412), (970, 478), (956, 492), (690, 492), (676, 478)), .50, .06, D, ch2=.14)
        bay("PHOTON", -3.0, .2, -.83, -.22, .49, "neon", "silver", rim=.08, led=None, deep=.1)
    shell("lower", px((632, 408), (1018, 408), (1018, 474), (930, 508), (912, 512), (868, 592), (782, 592), (745, 566), (690, 520), (655, 466), (632, 446)), .4, "plating", "dark", ch=.07,
          holes=[px((786, 516, .1), (888, 516, .1), (856, 578, .12), (790, 578, .15), (768, 548, .12))])
    if not stacked:
        inlay(px((735, 428), (866, 428), (866, 436), (735, 436)), .4, "ember")
        for s in (-1, 1):
            x, q = px((768, 462))[0]
            at_side(lathe("dial", [(0, .24), (.08, .24, .03), (.1, .17, .02), (.05, .15), (.05, 0)], "raw", "dark", segs=48), x, q, .4, s)
            at_side(lathe("dot", [(.03, .13), (.08, .1, .02), (.08, 0)], "ember", "glow", segs=32), x, q, .4, s)
        inlay(px((800, 455), (905, 455), (905, 464), (800, 464)), .4, "strip")
        inlay(px((800, 474), (880, 474), (880, 492), (800, 492)), .4, "pit", "void", .02)
    grip(px((722, 512))[0], px((654, 662))[0])
    lg.trig(*px((797, 510))[0], .74)
    cast("well", px((922, 410), (1020, 410), (1016, 480), (944, 508)), .46, .06, D, "dark")
    if stacked:
        inlay(px((984, 440), (1008, 440), (1005, 470), (984, 474)), .46, "ember")
    else:
        inlay(px((946, 440), (1000, 440), (998, 452), (948, 452)), .46, "ember")
    L = [(947, 496), (962, 560), (988, 632), (1022, 712), (1060, 796)]
    R = [(1014, 474), (1026, 530), (1050, 602), (1082, 680), (1116, 768)]
    shell("mag", px(*L, *R[::-1]), .27, D, "dark", ch=.05, holes=[px((966, 520), (980, 572), (1005, 640), (1036, 712), (1064, 768), (1093, 754), (1064, 684), (1034, 612), (1012, 546), (1003, 508))])
    plate("charge", px((966, 520), (980, 572), (1005, 640), (1036, 712), (1064, 768), (1093, 754), (1064, 684), (1034, 612), (1012, 546), (1003, 508)), .15, "arc", "glow", bevel=0)
    for a, b in (((970, 541), (1012, 526)), ((982, 580), (1024, 564)), ((997, 620), (1040, 602)), ((1013, 660), (1057, 641)), ((1031, 700), (1074, 680)), ((1048, 738), (1088, 718))):
        plate("bar", px((a[0] - 4, a[1] - 3), (b[0] + 4, b[1] - 3), (b[0] + 4, b[1] + 3), (a[0] - 4, a[1] + 3)), .22, "chrome", "body", bevel=.02, segs=2)
    cast("foot", px((1050, 782), (1112, 752), (1121, 774), (1062, 804)), .32, .04, "white")
    # PHOTON's cell stands where the handguard does and is no longer than it.
    if stacked:
        cell(1.35, 3.72, z, .58, 7)
        collar(1.08, 1.46, z, .74)
        for y in (-.5, .5):
            lathe("tie", [(1.3, 0), (1.3, .05), (3.7, .05), (3.7, 0)], "chrome", at=(0, y, z - .42), segs=24)
    else:
        guard(.22, 3.72, z, .60, 9, half=.42, pad=.26)
        collar(-.02, .34, z, .74)
    collar(3.60, 4.0, z, .75, "white")
    t = 1.0 if stacked else -.1
    lathe("tube", [(t, 0), (t, .13, .04), (3.75, .13, .04), (3.75, 0)], "hull", at=(0, 0, 1.44), segs=48)
    for x in ((1.6, 2.95) if stacked else (.5, 1.75, 2.95)):
        lathe("clip", [(x, .1), (x, .18, .02), (x + .16, .18, .02), (x + .16, .1)], "chrome", at=(0, 0, 1.44), segs=48, closed=True)
    lathe("lit", [(2.05, .134), (2.8, .134)], "strip", "glow", at=(0, 0, 1.44), segs=48)
    hook = [(1255, 408), (1258, 470), (1232, 470), (1226, 428)] if nose == "stub" else [(1240, 408), (1240, 428)]
    cast("belly", px((1010, 408), *hook, (1010, 430)), .34, .05, "plating", "dark")
    pipe(1.3 if stacked else .4, 3.6, .1, .44, .07, n=2)
    x, q = px((1136, 424))[0]
    lathe("fore", [(0, 0), (0, .40, .04), (-.35, .40, .1), (-.9, .33, .3), (-1.35, .39, .05), (-1.42, .34), (-1.5, .34), (-1.54, .41, .02), (-1.66, .41, .02), (-1.7, .34), (-1.78, .34), (-1.82, .41, .02), (-1.94, .41, .02), (-1.98, .36), (-2.0, .42, .03), (-2.17, .42, .05), (-2.17, 0)], "poly", "dark", at=(x, 0, q), axis="Z", segs=8 if tuned else 64, smooth=20)
    for d in (-1.46, -1.74):
        lathe("fl", [(d - .035, .352), (d + .035, .352)], "strip", "glow", at=(x, 0, q), axis="Z", segs=64)
    if tuned:
        # In the sights' places, at their heights: a sensor block and a split tower.
        cast("sensor", [(-3.62, 1.46), (-3.46, 1.80), (-3.05, 1.92), (-2.62, 1.92), (-2.42, 1.70), (-2.36, 1.46)], .20, .05, D, "dark", ch2=.08)
        inlay([(-3.30, 1.79), (-2.70, 1.83), (-2.62, 1.72), (-3.36, 1.66)], .20, "strip", d=.02)
        for y in (-.09, .09):
            cast("tower", [(3.44, 1.42), (3.62, 1.80), (3.66, 2.16), (3.86, 2.20), (3.90, 1.80), (4.02, 1.42)], .045, .015, D, "dark", y=y)
        cast("spark", [(3.70, 1.78), (3.70, 2.10), (3.82, 2.12), (3.84, 1.78)], .035, .005, "ember", "glow")
        # A low armoured strip along the receiver's top edge.
        cast("strip", [(-2.05, 1.44), (-1.88, 1.60), (.72, 1.60), (1.00, 1.44)], .30, .05, "white", ch2=.08)
        for i in range(6):
            inlay([(-1.62 + i * .38, 1.56), (-1.40 + i * .38, 1.56), (-1.46 + i * .38, 1.49), (-1.68 + i * .38, 1.49)], .30, "pit", "void", .02)
    else:
        # Sights: the drum at the back, the hooded post at the front.
        x, q = px((690, 284))[0]
        for s in (-1, 1):
            at_side(lathe("drum", [(0, .27), (.16, .27, .04), (.2, .2, .02), (.14, .17), (.14, 0)], "raw", "body", segs=10, smooth=20), x, q, 0, s)
            at_side(lathe("dl", [(.1, .15), (.17, .1, .02), (.17, 0)], "strip", "glow", segs=32), x, q, 0, s)
        cast("base", px((655, 300), (662, 288), (722, 288), (730, 300)), .2, .03, D, "dark")
        cast("post", px((1216, 300), (1222, 270), (1246, 270), (1252, 300)), .16, .03, D, "dark")
        torus("hood", px((1234, 0))[0][0], .24, .055, "raw", "dark", squash=2.2, at=(0, 0, px((0, 262))[0][1]), segs=48)
        cast("needle", px((1231, 280), (1231, 258), (1237, 258), (1237, 280)), .03, .005, "ember", "glow")
    if stacked:
        cable([(.95, .40, -.78), (1.3, .5, -.82), (1.65, .5, -.5), (1.9, .44, -.1), (2.2, .4, .06)], .05, "wire")
    else:
        cable([(-.3, .46, -.35), (.3, .56, -.3), (1.0, .5, -.05), (1.5, .42, .06)], .05, "wire")
    if nose == "kilo":
        emitter(3.92, z, .52, 2.05, hoop="raw")
    elif nose == "spike":
        spike(3.98, z)
    else:
        stub(3.98, z, .42, .98)
    cast("hinge", px((588, 296), (630, 296), (630, 458), (588, 458)), .42, .06, "raw")
    for i in range(5):
        y = 322 + i * 17
        cast("tooth", px((580, y), (596, y), (596, y + 9), (580, y + 9)), .3, .02, "chrome")
    if not stocked:
        cast("cap", px((556, 312), (592, 300), (592, 452), (556, 440)), .46, .08, "white", ch2=.14)
        inlay(px((564, 345), (582, 345), (582, 410), (564, 410)), .46, "strip")
        return
    # Tuned, the stock rides up until its top, the receiver's and the barrel's
    # are one straight line.
    lift = 51 / 80 if tuned else 0
    up = lambda *p: [(x, w + lift, *c) for x, w, *c in px(*p)]
    shell("stock", up((90, 362), (552, 356), (596, 362), (596, 420), (552, 420), (392, 424), (150, 582), (108, 596), (90, 592)), .3, D, "dark", ch=.08, holes=[up((142, 408, .08), (258, 408, .08), (274, 420, .08), (264, 434, .08), (164, 506, .08), (142, 510, .08))])
    cast("pad", up((80, 372 - 10 * tuned), (90, 358 - 10 * tuned), (124, 358 - 10 * tuned), (128, 588), (104, 604), (86, 600)), .4, .06, "white", ch2=.12)
    cast("cheek", up((128, 366), (128, 348), (600, 348), (600, 366)) if tuned else up((160, 366), (172, 348), (400, 348), (424, 366)), .27, .05, "white")
    inlay(up((160, 384), (400, 384), (392, 394), (160, 394)), .3, "strip")
    inlay(up((440, 380), (540, 380), (540, 404), (426, 404)), .3, "pit", "void", .02)
    for i in range(4):
        inlay(up((450 + i * 22, 384), (462 + i * 22, 384), (456 + i * 22, 400), (444 + i * 22, 400)), .315, "strip")
    inlay(up((384, 416), (398, 416), (166, 568), (150, 570)), .3, "ember", "glow", .015)
    cable([(-3.75, .42, -.35), (-4.4, .42, -.4 + lift * .5), (-5.2, .34, -.2 + lift), (-5.9, .26, .1 + lift)], .05)


def fiverk():
    """The same gun with the stock off."""
    fiver(False)


def fiverp():
    """Fiver with Pulsar's nose and the name stacked."""
    fiver(nose="spike", stacked=True)


def fivern():
    """The stacked Fiver with Kilo's slotted nozzle, cut to its barrel."""
    fiver(nose="kilo", stacked=True)


def fivera():
    """fivern in the same proportions: the words in recesses cut along the
    body's lines, and the MP5's sights and front grip restyled,
    and the stock raised level with the spine."""
    fiver(nose="kilo", stacked=True, text="contour", tuned=True)


def field(key, x0, x1, z0, z1, y, rim=.1, deep=.09):
    """PHOTON in black on live plasma, framed."""
    for s in (-1, 1):
        plate("fld", oct_(x0 - .04, x1 + .04, z0 - .04, z1 + .04, .1), .03, "field", "glow", bevel=0, y=s * y)
        plate("frame", oct_(x0 - rim, x1 + rim, z0 - rim, z1 + rim, .2), deep, "plating", "body", bevel=.03, segs=2, y=s * y, holes=[oct_(x0, x1, z0, z1, .12)])
    m = .15 * (z1 - z0)
    letters(key, x0 + m * 1.4, x1 - m * 1.4, z0 + m, z1 - m, y + deep * .8, "jet", "silver")


def bolt(a, b, y, seed, r=.028):
    """A thread of lightning between two points."""
    rnd = __import__("random").Random(seed)
    pts = []
    for i in range(8):
        t, w = i / 7, .08 * (0 < i < 7)
        pts.append((a[0] + (b[0] - a[0]) * t + rnd.uniform(-w, w), y + rnd.uniform(-w, w) * .7, a[1] + (b[1] - a[1]) * t + rnd.uniform(-w, w) * .4))
    tube("bolt", pts, r, "spark", "glow")


def leviathan():
    """Fork cannon: a reactor at the back, PHOTON hung in the plasma between
    two long tines, lightning where they close."""
    cast("body", [(-3.3, -.35), (-3.3, 1.45), (-2.6, 2.1), (1.95, 2.1), (2.75, 1.6), (2.75, -.5), (2.1, -.95), (-2.5, -.85)], .64, .16, D, ch2=.26)
    bay("HEAVY", -2.6, 2.2, .3, 1.55, .63)
    inlay([(-2.3, 1.93), (1.75, 1.93), (1.9, 1.8), (-2.45, 1.8)], .56, "strip")
    inlay([(-2.3, -.12), (.4, -.12), (.2, -.42), (-2.1, -.42)], .64, "pit", "void", .02)
    for i in range(6):
        inlay([(-2.1 + i * .38, -.17), (-1.9 + i * .38, -.17), (-2.0 + i * .38, -.37), (-2.2 + i * .38, -.37)], .655, "ember" if i == 5 else "strip")
    cast("cowl", [(1.35, 2.15), (1.75, 2.25), (3.3, 2.25), (3.75, 1.85), (3.1, 1.75), (2.7, 1.45), (2.7, -.35), (3.1, -.7), (2.9, -1.05), (1.9, -1.05), (2.25, -.5), (2.25, 1.65)], .7, .12, "white", ch2=.18)
    # The reactor, a wheel standing across the gun.
    cx, cz = -4.35, .6
    for s in (-1, 1):
        at_side(lathe("tyre", [(0, 1.02), (0, 1.5), (.4, 1.5, .08), (.56, 1.34, .06), (.56, 1.08, .04), (.4, 1.02)], D, "dark", segs=96, smooth=25), cx, cz, 0, s)
        at_side(lathe("glow", [(.2, 1.03), (.26, .8), (.2, .5)], "arc", "glow", segs=96), cx, cz, 0, s)
        at_side(lathe("rimr", [(.55, 1.12), (.62, 1.12, .02), (.62, 1.2, .02), (.55, 1.2)], "strip", "glow", segs=96), cx, cz, 0, s)
        at_side(lathe("hub", [(.1, .56), (.5, .52, .06), (.66, .36, .05), (.66, .24, .03), (.52, .2), (.52, 0)], "chrome", "body", segs=96), cx, cz, 0, s)
        at_side(lathe("eye", [(.5, .19), (.6, .13, .03), (.62, 0)], "neon", "glow", segs=48), cx, cz, 0, s)
        for i in range(8):
            a = i * pi / 4 + pi / 8
            tube("spoke", [(cx + q * math.cos(a), s * y, cz + q * math.sin(a)) for q, y in ((.42, .42), (.75, .48), (1.12, .42))], .06, "chrome")
            at_side(lathe("rb", [(.5, .06), (.62, .06, .015), (.62, 0)], "chrome", "dark", segs=12), cx + 1.3 * math.cos(a + .39), cz + 1.3 * math.sin(a + .39), 0, s)
    for i in range(10):
        a = math.radians(70 + i * 24.5)
        o = plate("cog", [(1.42, -.13), (1.74, -.09), (1.74, .09), (1.42, .13)], .3, "raw", "dark", bevel=.03, segs=2)
        o.matrix_world = Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(-a, 4, "Y")
    cast("mount", [(-3.6, 1.5), (-3.1, 1.75), (-3.1, -.6), (-3.6, -.35)], .44, .06, "raw", "dark")
    # Tines, their conductors, and the field between.
    cast("tineT", [(2.5, 1.5), (2.5, 2.1), (7.9, 2.1), (9.9, 1.12), (9.8, .98), (8.0, 1.46)], .46, .12, D, ch2=.2)
    cast("tineB", [(2.5, -.3), (8.0, -.26), (9.8, .22), (9.9, .08), (7.8, -.92), (5.0, -.92), (4.4, -1.3), (2.4, -1.3)], .46, .12, D, ch2=.2)
    cast("capT", [(3.7, 2.02), (3.9, 2.32), (7.2, 2.32), (8.4, 1.72), (8.0, 1.62), (7.1, 2.02)], .36, .08, "white", ch2=.12)
    cast("capB", [(5.3, -.86), (5.7, -1.12), (7.4, -1.12), (8.5, -.62), (8.0, -.55), (7.3, -.86)], .36, .08, "white", ch2=.12)
    for s in (1, -1):
        w = (lambda v: v) if s > 0 else (lambda v: 1.2 - v)
        inlay([(3.7, w(1.86)), (7.5, w(1.86)), (7.7, w(1.75)), (3.7, w(1.75))], .46, "strip")
        lathe("rod", [(2.6, 0), (2.6, .085), (8.5, .085, .03), (8.5, 0)], "chrome", at=(0, 0, w(1.36)), segs=32)
        for i in range(9):
            lathe("node", [(3.2 + i * .62, .08), (3.2 + i * .62, .15, .03), (3.36 + i * .62, .15, .03), (3.36 + i * .62, .08)], "raw", "dark", at=(0, 0, w(1.36)), segs=32, closed=True)
        fins(1, [(8.7, w(1.2) - .6), (9.0, w(1.3) - .6), (9.75, w(1.06) - .6), (9.55, w(.9) - .6)], .2, "chrome", .6)
    for s in (-1, 1):
        plate("fieldp", [(2.7, .0), (2.7, 1.2), (8.1, 1.2), (9.0, .6), (8.1, .0)], .03, "field", "glow", bevel=0, y=s * .2)
    letters("PHOTON", 3.25, 7.95, .13, 1.07, .30, "jet", "silver", h=.1)
    lathe("lance", [(8.2, .16), (9.4, .10), (10.3, 0)], "neon", "glow", at=(0, 0, .6), segs=48)
    for i, (a, b) in enumerate((((8.75, 1.18), (9.35, .66)), ((8.95, .02), (9.6, .56)))):
        for y in (-.14, .14):
            bolt(a, b, y, i * 2 + (y > 0), .015)
    # Below and above.
    shell("frame", [(-2.9, -.7), (2.3, -.8), (1.8, -1.75), (-.1, -1.9), (-.6, -1.6), (-1.5, -1.45), (-2.8, -1.2)], .38, "plating", "dark", ch=.09, holes=[[(1.5, -1.0, .1), (-.1, -1.0, .1), (-.25, -1.5, .12), (1.25, -1.42, .12)]])
    grip((-1.0, -1.25), (-1.55, -3.15))
    lg.trig(.45, -.98, .48)
    shell("handle", [(-1.9, 2.0), (-1.3, 2.95), (-1.0, 3.1), (2.0, 3.1), (2.5, 2.95), (3.4, 2.0)], .2, D, "dark", ch=.06, holes=[[(-1.15, 2.22, .08), (-.8, 2.7, .1), (1.9, 2.7, .1), (2.45, 2.22, .08)]])
    inlay([(-.8, 2.96), (1.9, 2.96), (2.0, 2.86), (-.88, 2.86)], .2, "strip")
    spine(-.9, 2.0, 3.06, 20, .16)
    pipe(-3.2, 2.2, -.66, .6, .12, n=4)
    cable([(-4.0, .5, 1.7), (-3.3, .72, 2.0), (-2.5, .6, 1.95)], .08, "wire")
    cable([(-4.1, .5, -.6), (-3.4, .66, -1.0), (-2.6, .6, -.75)], .08)
    cable([(1.8, .62, -.75), (2.7, .8, -1.25), (3.6, .6, -1.15), (4.2, .46, -.8)], .07, "wire")


def pulsar():
    """Pulse rifle: a swept shell, a lit chamber, rings floating on the beam."""
    z = .92
    cast("shell", [(-6.0, .7), (-5.2, 1.6), (-4.3, 1.98), (1.9, 1.98), (2.6, 1.55), (2.6, .15), (-3.0, .15), (-3.7, .5)], .58, .15, D, ch2=.24)
    bay("HEAVY", -2.85, 2.2, .42, 1.62, .57)
    cast("crest", [(-6.35, .95), (-5.5, 1.85), (-4.5, 2.25), (.6, 2.25), (1.5, 1.95), (-4.2, 1.95), (-5.1, 1.55), (-5.9, .68)], .44, .09, "white", ch2=.16)
    inlay([(-5.0, 1.36), (-3.35, 1.36), (-3.35, 1.2), (-5.2, 1.2)], .55, "strip")
    inlay([(-5.35, 1.04), (-3.35, 1.04), (-3.35, .9), (-5.5, .9)], .55, "strip")
    shell("frame", [(-6.3, .75), (-3.9, .6), (-3.1, .25), (2.7, .25), (2.7, -.4), (1.85, -1.05), (1.2, -1.6), (-.4, -1.72), (-.95, -1.4), (-1.75, -1.15), (-3.2, -1.05), (-5.4, -1.9), (-6.3, -1.7)], .38, "plating", "dark", ch=.1,
          holes=[[(-2.1, -.22, .12), (-3.0, -.22, .12), (-3.8, .12, .12), (-5.75, .2, .12), (-5.75, -1.25, .15), (-3.2, -.6, .12), (-2.2, -.72, .12)],
                 [(1.5, -.22, .12), (-.3, -.22, .12), (-.45, -1.25, .15), (.95, -1.18, .15), (1.55, -.72, .12)]])
    grip((-1.05, -.85), (-1.7, -2.85))
    lg.trig(.15, -.22, .62)
    cast("pad", [(-6.25, 1.0), (-6.6, .8), (-6.6, -1.7), (-6.25, -1.9)], .42, .07, "white")
    # The power cell, bare inside the open stock.
    lathe("cellc", [(-5.6, .24), (-3.4, .24)], "arc", "glow", at=(0, 0, -.32), segs=48)
    lathe("cells", [(-5.6, .3), (-3.4, .3)], "sleeve", "none", at=(0, 0, -.32), segs=64)
    for x in (-5.72, -4.62, -3.6):
        lathe("cap", [(x, .2), (x, .36, .04), (x + .24, .36, .04), (x + .24, .2)], "chrome", at=(0, 0, -.32), segs=48, closed=True)
    # Chamber.
    cell(2.8, 7.0, z, .74, 13)
    collar(2.45, 2.95, z, .92)
    collar(6.85, 7.35, z, .90, "white")
    for s in (-1, 1):
        cast("shield", oct_(2.95, 6.85, z - .62, z + .62, .18), .13, .07, D, y=s * .73)
    field("PHOTON", 3.25, 6.55, z - .47, z + .47, .86)
    cast("spar", [(1.9, 1.92), (2.6, 1.72), (7.6, 1.78), (10.2, 1.66), (9.5, 1.98), (7.4, 2.12), (2.4, 2.12)], .3, .07, D, "dark", ch2=.12)
    inlay([(3.0, 2.0), (7.3, 2.0), (7.5, 1.91), (3.0, 1.91)], .3, "strip")
    cast("keel", [(2.4, .16), (7.6, .10), (10.2, .18), (9.4, -.14), (7.4, -.3), (5.2, -.3), (4.6, -.82), (2.4, -.82)], .34, .08, D, "dark", ch2=.14)
    cast("fang", [(7.3, -.24), (9.3, -.1), (10.35, .22), (9.2, -.34), (7.6, -.52)], .2, .05, "white")
    cast("brow", [(7.3, 2.06), (9.4, 1.92), (10.35, 1.62), (9.3, 2.16), (7.6, 2.34)], .2, .05, "white")
    inlay([(2.8, -.34), (4.4, -.34), (4.2, -.56), (2.8, -.56)], .34, "ember")
    pipe(2.8, 7.0, .06, .52, .1, n=3)
    # The beam and its rings, held by nothing.
    lathe("beam", [(7.2, .2), (9.6, .12), (10.9, 0)], "neon", "glow", at=(0, 0, z), segs=64)
    for x, q in ((7.8, .66), (8.6, .57), (9.35, .48)):
        lathe("ring", [(x, q - .15), (x, q, .03), (x + .24, q, .03), (x + .24, q - .15)], "white", "body", segs=8, closed=True, smooth=15).matrix_world = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(pi / 8, 4, "X")
        lathe("ringl", [(x + .05, q - .155), (x + .19, q - .155)], "strip", "glow", segs=8, smooth=15).matrix_world = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(pi / 8, 4, "X")
    cable([(2.2, .5, -.2), (2.8, .7, -.5), (3.7, .56, -.35)], .06, "wire")
    cable([(-3.2, .46, .3), (-3.8, .5, .0), (-4.6, .34, -.1)], .06)


GUNS = {"kilo": (shrunk(kilo), (1.4, 0, -.05), 11.6, -2.35), "ninety": (shrunk(ninety), (.65, 0, .1), 9.0, -1.8), "apex": (shrunk(apex), (1.8, 0, -.25), 12.0, -2.5),
        "clairon": (shrunk(clairon), (1.0, 0, 0), 10.4, -2.1), "fiver": (shrunk(fiver), (-1.5, 0, -.72), 11.0, -3.1), "fiverk": (shrunk(fiverk), (.05, 0, -.62), 10.0, -3.1),
        "fiverp": (shrunk(fiverp), (-1.5, 0, -.7), 11.4, -3.1), "fivern": (shrunk(fivern), (-1.35, 0, -.7), 11.8, -3.1),
        "fivera": (shrunk(fivera), (-1.35, 0, -.7), 11.8, -3.1),
        "leviathan": (shrunk(leviathan), (1.3, 0, .05), 10.8, -2.25), "pulsar": (shrunk(pulsar), (1.15, 0, -.1), 11.4, -2.05)}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    name, out = a[0], a[1]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    materials()
    fn, tgt, span, floor = GUNS[name]
    fn()
    stage(sc, floor)
    r, c, k = sc.render, sc.cycles, float(opt("--scale", 1))
    r.engine, c.device, c.use_denoising = "CYCLES", "CPU", True
    c.samples, c.max_bounces, c.transparent_max_bounces, c.caustics_refractive, c.caustics_reflective = int(opt("--samples", 32)), 6, 16, False, False
    c.sample_clamp_indirect = 4
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Khronos PBR Neutral", "None", .2
    for v in opt("--views", "hero").split(","):
        res = (int(1600 * k), int(800 * k))
        if v == "trace":
            # Square on at a photo's own scale, for laying over it: --map gives
            # pixels a unit and the pixel where x = 0, z = 0 falls, in 1400 x 1000.
            q, px, py = [float(n) for n in opt("--map", "80,935,415").split(",")]
            for o in sc.objects:
                o.hide_render = o.hide_render or o.get("id") == "stage"
            r.film_transparent = True
            c.samples = 8
            at = ((700 - px) / q * .6, 0, (py - 500) / q * .6)
            cyber._camera(sc, (at[0], -40, at[2]), at, 70, 1400 / q * .6, (1400, 1000))
            r.filepath = os.path.join(out, name + "_trace.png")
            bpy.ops.render.render(write_still=True)
            print("OK", name, v, flush=True)
            r.film_transparent = False
            c.samples = int(opt("--samples", 32))
            for o in sc.objects:
                if o.get("id") == "stage":
                    o.hide_render = False
            continue
        dr = {"hero": (.50, -.84, .20), "front": (.86, -.50, .10), "side": (0, -1, .04)}[v]
        lens = {"hero": 50, "front": 42, "side": 85}[v]
        d = span * lens / 36 * {"hero": 1.02, "front": {"ninety": 1.12, "fiver": 1.14, "fiverk": 1.14, "fiverp": 1.1, "fivern": 1.1, "fivera": 1.1}.get(name, .92), "side": 1.06}[v]
        u = Vector(dr).normalized() * d
        cam = kit._camera(sc, tuple(Vector(tgt) + u), tgt, lens, None, res) if hasattr(kit, "_camera") else cyber._camera(sc, tuple(Vector(tgt) + u), tgt, lens, None, res)
        cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, d - .4, .35
        if "--save" in a and v == "hero":
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(out), name + ".blend"), compress=True)
        r.filepath = os.path.join(out, "%s_%s.png" % (name, v))
        bpy.ops.render.render(write_still=True)
        print("OK", name, v, flush=True)


if __name__ == "__main__":
    main()
