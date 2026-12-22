"""The classics again, built for depth: round barrels round a live plasma
cell, armour in layers, chrome HEAVY sunk in a dark bay, PHOTON in neon.

    blender -b --factory-startup -P scifi.py -- kilo|ninety|apex|clairon|fiver OUT [--views hero,front,side] [--samples N] [--scale S] [--save]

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
    # A cheap clear sleeve: see through face on, mirror at the rim.
    nt, p, new, ln = nodes("sleeve")
    tr, gl, fr, mx = new("BsdfTransparent"), new("BsdfGlossy"), new("Fresnel"), new("MixShader")
    tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, fr.inputs[0].default_value = (.80, .94, 1, 1), .04, 1.5
    ln(fr.outputs[0], mx.inputs[0])
    ln(tr.outputs[0], mx.inputs[1])
    ln(gl.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    for k, c, s in (("neon", (.0, .50, 1), 2.1), ("strip", (.0, .42, 1), 2.2), ("ember", (1, .16, .01), 2.2), ("bar_c", (.0, .30, .8), .8), ("bar_o", (1, .16, .02), .7)):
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
            plate(key + g["c"], f(g["out"]), h, m, "letter", bevel=bevel, segs=2, y=s * y, holes=[f(q) for q in g["holes"]])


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


def emitter(x, z, r, l=2.6, n=4, mat="hull", tip="white"):
    """The business end: prongs held round a naked core, and a lit throat."""
    lathe("neck", [(x, r * .9), (x + .25, r * .9, .04), (x + .4, r * .66, .05), (x + l * .45, r * .6, .03), (x + l * .45, 0)], "raw", "dark", at=(0, 0, z), segs=96)
    for i in range(4):
        torus("nr", x + .55 + i * .16, r * .66, .04, "chrome", "body", at=(0, 0, z))
    lathe("core", [(x + l * .4, r * .3), (x + l * .97, r * .2), (x + l * 1.04, 0)], "neon", "glow", at=(0, 0, z), segs=48)
    fins(n, [(x + .15, r * .62), (x + .3, r * 1.12), (x + l * .55, r * 1.12), (x + l * .8, r * .92), (x + l * .8, r * .55), (x + l * .5, r * .55)], r * .17, mat, z, pi / n)
    fins(n, [(x + l * .78, r * .5), (x + l * .78, r * .94), (x + l, r * .74), (x + l * 1.08, r * .42)], r * .21, tip, z, pi / n)
    fins(n, [(x + .5, r * 1.1), (x + l * .5, r * 1.1), (x + l * .5, r * 1.15), (x + .5, r * 1.15)], r * .06, "strip", z, pi / n)
    lathe("hoop", [(x + l * .66, r * .84), (x + l * .66, r * 1.2, .03), (x + l * .74, r * 1.2, .03), (x + l * .74, r * .84)], "chrome", "body", at=(0, 0, z), segs=96, closed=True)


def guard(x0, x1, z, r, n=11, key="PHOTON", half=.44):
    """A word's shroud: side shields over the cell, open above and below."""
    cell(x0, x1, z, r, n)
    for s in (-1, 1):
        cast("shield", oct_(x0 + .12, x1 - .12, z - half - .16, z + half + .16, .18), .13, .07, D, y=s * r * .98)
    bay(key, x0 + .4, x1 - .4, z - half, z + half, r * .98 + .13, *(("silver", None) if key == "HEAVY" else ("neon", "silver")), rim=.1, led="strip" if key == "HEAVY" else None, deep=.07)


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


def fiver():
    """MP5."""
    z = .85
    cast("receiver", [(-3.0, .1), (-3.0, 1.35), (-2.5, 1.85), (2.5, 1.85), (2.85, 1.5), (2.85, .1)], .55, .16, D, ch2=.22)
    bay("HEAVY", -2.6, 2.5, .36, 1.5, .54)
    shell("lower", [(-2.95, .2), (2.8, .2), (2.8, -.2), (2.55, -1.0), (1.3, -1.0), (.95, -1.1), (-.5, -1.2), (-.9, -1.0), (-1.75, -.75), (-2.95, -.2)], .39, "plating", "dark", ch=.08, holes=[[(.85, -.22, .08), (-.55, -.22, .08), (-.7, -.85, .12), (.7, -.76, .12)]])
    grip((-1.28, -.68), (-1.78, -2.7))
    lg.trig(-.1, -.22, .5)
    cast("well", [(1.2, -.3), (2.7, -.3), (2.6, -1.15), (1.3, -1.15)], .46, .08, D, "dark")
    inlay([(1.45, -.5), (2.4, -.5), (2.38, -.63), (1.45, -.63)], .46, "ember")
    shell("mag", [(1.35, -1.0), (2.5, -1.0), (2.68, -1.75), (3.1, -2.6), (3.85, -3.4), (2.95, -4.15), (2.05, -3.15), (1.55, -2.05)], .25, D, "dark", ch=.05,
          holes=[[(1.62, -1.35), (2.28, -1.35), (2.45, -1.95), (2.85, -2.72), (3.45, -3.38), (2.96, -3.8), (2.25, -2.98), (1.8, -2.0)]])
    plate("charge", [(1.62, -1.35), (2.28, -1.35), (2.45, -1.95), (2.85, -2.72), (3.45, -3.38), (2.96, -3.8), (2.25, -2.98), (1.8, -2.0)], .14, "arc", "glow", bevel=0)
    for a, b in (((1.66, -1.68), (2.38, -1.62)), ((1.76, -2.02), (2.5, -1.88)), ((1.96, -2.42), (2.68, -2.2)), ((2.2, -2.82), (2.9, -2.56)), ((2.5, -3.2), (3.16, -2.88))):
        plate("bar", [(a[0] - .06, a[1] + .04), (b[0] + .06, b[1] + .04), (b[0] + .06, b[1] - .04), (a[0] - .06, a[1] - .04)], .2, "chrome", "body", bevel=.02, segs=2)
    guard(3.1, 7.4, z, .66, 10, half=.42)
    collar(2.75, 3.2, z, .82)
    collar(7.3, 7.85, z, .84, "white")
    lathe("tube", [(2.6, 0), (2.6, .24, .06), (8.2, .24, .06), (8.2, 0)], "hull", at=(0, 0, 1.85), segs=64)
    for x in (3.4, 5.2, 7.0):
        lathe("clip", [(x, .2), (x, .3, .03), (x + .25, .3, .03), (x + .25, .2)], "chrome", at=(0, 0, 1.85), segs=64, closed=True)
    lathe("tl", [(5.6, .246), (6.8, .246)], "strip", "glow", at=(0, 0, 1.85), segs=48)
    lathe("lever", [(0, .09), (.62, .09, .03), (.66, .15, .04), (.9, .15, .05), (.9, 0)], "chrome", at=(3.9, -.1, 1.9), axis="Y", segs=32).matrix_world = Matrix.Translation((4.2, 0, 1.92)) @ Matrix.Rotation(-pi / 2 + .5, 4, "Z")
    torus("hood", 7.9, .34, .075, "chrome", squash=2.2, at=(0, 0, 2.45), segs=64)
    plate("post", [(7.86, 2.05), (7.94, 2.05), (7.94, 2.5), (7.86, 2.5)], .035, "ember", "glow", bevel=0)
    cast("block", [(7.55, 1.6), (7.65, 2.2), (8.15, 2.2), (8.25, 1.6)], .2, .05, D, "dark")
    holo(-1.6, 1.8)
    cast("belly", [(2.7, .12), (7.4, .12), (7.0, -.25), (5.0, -.3), (4.6, -.6), (3.1, -.6), (2.7, -.4)], .33, .08, "plating", "dark")
    inlay([(3.2, -.2), (4.5, -.2), (4.4, -.36), (3.2, -.36)], .33, "strip")
    pipe(2.9, 7.4, .1, .48, .09, n=3)
    for q in (1.3, .55):
        pipe(-5.9, -2.8, q, .28, .1)
    cast("stock", [(-6.6, 1.65), (-5.7, 1.65), (-5.4, 1.3), (-5.4, .0), (-5.7, -1.3), (-6.6, -1.5)], .42, .12, D, "dark", ch2=.16)
    cast("pad", [(-6.55, 1.75), (-6.9, 1.6), (-6.9, -1.45), (-6.55, -1.6)], .44, .08, "white")
    inlay([(-6.35, 1.2), (-5.7, 1.2), (-5.7, 1.05), (-6.35, 1.05)], .42, "strip")
    inlay([(-6.35, .8), (-5.7, .8), (-5.7, -.6), (-6.35, -.8)], .42, "pit", "void", .02)
    cast("cap", [(-3.35, 1.7), (-2.85, 1.7), (-2.85, .2), (-3.35, .2)], .46, .08, "raw")
    cable([(-2.7, .5, .1), (-3.4, .5, -.25), (-4.6, .4, -.1), (-5.5, .3, .1)], .06)
    cable([(2.6, .5, -.2), (3.1, .6, -.45), (3.8, .5, -.4)], .06, "wire")
    emitter(7.8, z, .54, 2.7, 3)


GUNS = {"kilo": (shrunk(kilo), (1.4, 0, -.05), 11.6, -2.35), "ninety": (shrunk(ninety), (.65, 0, .1), 9.0, -1.8), "apex": (shrunk(apex), (1.8, 0, -.25), 12.0, -2.5),
        "clairon": (shrunk(clairon), (1.0, 0, 0), 10.4, -2.1), "fiver": (shrunk(fiver), (1.3, 0, -.35), 11.6, -2.7)}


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
        dr = {"hero": (.50, -.84, .20), "front": (.86, -.50, .10), "side": (0, -1, .04)}[v]
        lens = {"hero": 50, "front": 42, "side": 85}[v]
        d = span * lens / 36 * {"hero": 1.02, "front": 1.12 if name == "ninety" else .92, "side": 1.06}[v]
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
