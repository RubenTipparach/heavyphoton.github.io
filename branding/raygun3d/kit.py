"""Modelling kit for the raygun concepts: lathes, lofts, bevelled plates,
tubes, materials and the studio. Guns point along +X, up is +Z, and the
barrel axis is z = 0. Every part carries an "id" (body, dark, glow), which
the flat silhouette pass turns into tones."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

M = {}


# ---- 2D helpers ------------------------------------------------------------

def fillet(pts, closed=True, n=7):
    """Round a polygon's corners. pts: (u, v) or (u, v, radius)."""
    out, m = [], len(pts)
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0
        c = Vector(p[:2])
        if r <= 0 or (not closed and i in (0, m - 1)):
            out.append(tuple(c))
            continue
        a, b = Vector(pts[i - 1][:2]) - c, Vector(pts[(i + 1) % m][:2]) - c
        ang = a.angle(b)
        if ang > math.pi - 0.02:
            out.append(tuple(c))
            continue
        d = min(r / math.tan(ang / 2), a.length * 0.49, b.length * 0.49)
        rr = d * math.tan(ang / 2)
        ctr = c + (a.normalized() + b.normalized()).normalized() * (rr / math.sin(ang / 2))
        p0, p1 = c + a.normalized() * d - ctr, c + b.normalized() * d - ctr
        t0 = math.atan2(p0.y, p0.x)
        dt = (math.atan2(p1.y, p1.x) - t0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            t = t0 + dt * k / n
            out.append((ctr.x + rr * math.cos(t), ctr.y + rr * math.sin(t)))
    return out


def catmull(rows, sub=8, closed=False):
    n, out = len(rows), []
    for i in range(n if closed else n - 1):
        g = (lambda k: rows[k % n]) if closed else (lambda k: rows[max(0, min(n - 1, k))])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for s in range(sub):
            t = s / sub
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    if not closed:
        out.append(tuple(rows[-1]))
    return out


# ---- mesh helpers ----------------------------------------------------------

def obj(name, bm, mat, id_, smooth=35):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(M[mat])
    ob["id"] = id_
    return ob


def lathe(name, prof, mat, id_="body", segs=112, at=(0, 0, 0), axis="X", closed=False, smooth=30):
    """Spin (x, r[, fillet]) about an axis."""
    pts = fillet(prof, closed=closed)
    bm = bmesh.new()
    rings = []
    for x, r in pts:
        if r < 1e-5:
            rings.append([bm.verts.new((x, 0, 0))])
        else:
            rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs)))
                          for k in range(segs)])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for k in range(segs):
            j = (k + 1) % segs
            q = [a[k % len(a)], a[j % len(a)], b[j % len(b)], b[k % len(b)]]
            q = list(dict.fromkeys(q))
            if len(q) > 2:
                try:
                    bm.faces.new(q)
                except ValueError:
                    pass
    ob = obj(name, bm, mat, id_, smooth)
    rot = {"X": Matrix.Identity(4), "Y": Matrix.Rotation(-math.pi / 2, 4, "Z"),
           "Z": Matrix.Rotation(-math.pi / 2, 4, "Y")}[axis]
    ob.matrix_world = Matrix.Translation(at) @ rot
    return ob


def torus(name, x, R, r, mat, id_="body", squash=1.0, **k):
    return lathe(name, [(x + r * squash * math.cos(a), R + r * math.sin(a))
                        for a in [2 * math.pi * i / 28 for i in range(28)]], mat, id_, closed=True, **k)


def plate(name, pts, hw, mat, id_="body", bevel=0.05, segs=4, y=0.0, holes=(), mirror=False):
    """A side profile (x, z[, fillet]) extruded across Y with rolled edges."""
    bm = bmesh.new()
    loops = [fillet(pts)] + [fillet(h) for h in holes]
    edges = []
    for lp in loops:
        vs = [bm.verts.new((x, -hw, z)) for x, z in lp]
        edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    r = bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges)
    faces = [f for f in r["geom"] if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=[e for e in bm.edges if len(e.link_faces) == 2])
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    bmesh.ops.translate(bm, vec=(0, 2 * hw, 0), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
    ob = obj(name, bm, mat, id_, 40)
    ob.location.y = y
    if mirror:
        m = ob.modifiers.new("Mirror", "MIRROR")
        m.use_axis = (False, True, False)
        e = bpy.data.objects.get("centre") or bpy.data.objects.new("centre", None)
        if not e.users_collection:
            bpy.context.scene.collection.objects.link(e)
        m.mirror_object = e
    if bevel:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, segs, "ANGLE", math.radians(50)
        b.harden_normals = True
    return ob


def loft(name, secs, mat, id_="body", sub=8, segs=56, dome=(1, 1), smooth=50):
    """Skin superellipse sections along a curve. secs: (x, z, half depth in the
    side view, half width across Y, exponent)."""
    rows = catmull(secs, sub)
    P = [Vector((r[0], 0, r[1])) for r in rows]
    fr = []
    for i, r in enumerate(rows):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        fr.append((P[i], t, Vector((-t.z, 0, t.x)), r[2], r[3], r[4]))

    def cap(f, sign, k):
        out = []
        for j in range(1, 8):
            a = j / 7 * math.pi / 2
            s = max(0.02, math.cos(a))
            out.append((f[0] + f[1] * sign * f[2 + 1] * k * math.sin(a), f[1], f[2], f[3] * s, f[4] * s, f[5]))
        return out
    fr = (cap(fr[0], -1, dome[0])[::-1] if dome[0] else []) + fr + (cap(fr[-1], 1, dome[1]) if dome[1] else [])
    bm = bmesh.new()
    rings = []
    for c, t, nrm, a, b, n in fr:
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            cs, sn = math.cos(th), math.sin(th)
            u = math.copysign(abs(cs) ** (2 / n), cs) * a
            v = math.copysign(abs(sn) ** (2 / n), sn) * b
            ring.append(bm.verts.new(c + nrm * u + Vector((0, v, 0))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return obj(name, bm, mat, id_, smooth)


def tube(name, pts, r, mat, id_="dark", closed=False, flat=1.0):
    """A pipe through 3D points. flat squashes it across Y."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 6, True
    path = catmull(pts, 10, closed)
    sp = cu.splines.new("POLY")
    sp.points.add(len(path) - 1)
    for i, p in enumerate(path):
        sp.points[i].co = (p[0], p[1], p[2], 1)
    sp.use_cyclic_u = closed
    sp.use_smooth = True
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.scale.y = flat
    cu.materials.append(M[mat])
    ob["id"] = id_
    return ob


def bolts(name, spots, r, mat="steel", id_="body"):
    """Domed cap screws at (x, y, z), facing out along Y."""
    for i, (x, y, z) in enumerate(spots):
        s = 1 if y > 0 else -1
        o = lathe("%s%d" % (name, i), [(0, r), (r * 0.55, r, r * 0.3), (r * 0.6, r * 0.45), (r * 0.25, r * 0.4), (r * 0.25, 0)],
                  mat, id_, segs=24)
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(s * math.pi / 2, 4, "Z")


def cut(ob, cutter, first=True):
    b = ob.modifiers.new("Cut", "BOOLEAN")
    b.object, b.solver, b.operation = cutter, "EXACT", "DIFFERENCE"
    cutter.hide_render = True
    cutter["id"] = "cutter"
    if first:
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_move_to_index(modifier=b.name, index=0)


# ---- materials -------------------------------------------------------------

def _paint(name, base, rough, metal, wear, coat=0.0, edge=(0.42, 0.43, 0.45), bump=0.02):
    """Painted or bare metal with worn edges and uneven gloss."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes, nt.links
    p = N["Principled BSDF"]

    def math_(op, a, b=None, cl=False):
        n = N.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, cl
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                K.new(v, n.inputs[i])
        return n.outputs[0]
    tc = N.new("ShaderNodeTexCoord").outputs["Object"]

    def noise(s, d=6):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = s, d
        K.new(tc, n.inputs["Vector"])
        return n.outputs["Fac"]
    bev = N.new("ShaderNodeBevel")
    bev.samples = 8
    bev.inputs["Radius"].default_value = 0.035
    geo = N.new("ShaderNodeNewGeometry")
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    K.new(bev.outputs[0], dot.inputs[0])
    K.new(geo.outputs["Normal"], dot.inputs[1])
    e = math_("MULTIPLY", math_("SUBTRACT", 1.0, dot.outputs["Value"]), 9.0, True)
    e = math_("GREATER_THAN", math_("MULTIPLY", e, math_("ADD", noise(5.0), 0.1)), 1.0 - wear)
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*base, 1)
    mix.inputs["B"].default_value = (*edge, 1)
    K.new(e, mix.inputs["Factor"])
    K.new(mix.outputs["Result"], p.inputs["Base Color"])
    K.new(math_("MAXIMUM", e, metal), p.inputs["Metallic"])
    K.new(math_("ADD", math_("MULTIPLY", noise(2.2), 0.28), rough - 0.14, True), p.inputs["Roughness"])
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.12
    bm = N.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = bump
    K.new(noise(60, 3), bm.inputs["Height"])
    K.new(bm.outputs[0], p.inputs["Normal"])
    M[name] = m


def materials():
    M.clear()
    _paint("bone", (0.80, 0.77, 0.69), 0.36, 0.0, 0.66, coat=0.35)
    _paint("gun", (0.055, 0.062, 0.075), 0.36, 1.0, 0.55, edge=(0.5, 0.52, 0.55))
    _paint("steel", (0.46, 0.48, 0.50), 0.28, 1.0, 0.3, edge=(0.7, 0.7, 0.72))
    _paint("grip", (0.022, 0.025, 0.032), 0.62, 0.0, 0.0, bump=0.12)
    # Plasma: hot at the centre of the form, saturated cyan at its edge.
    for n, s, hot in (("plasma", 1.35, (0.0, 0.50, 0.95)), ("plasma_hot", 2.6, (0.22, 0.85, 1.0))):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (0.0, 0.04, 0.06, 1)
        lw, mx = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMix")
        lw.inputs[0].default_value = 0.4
        mx.data_type = "RGBA"
        mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*hot, 1), (0.0, 0.24, 0.75, 1)
        nt.links.new(lw.outputs["Facing"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = s
        M[n] = m
    m = bpy.data.materials.new("glass")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.75, 0.95, 1.0, 1)
    p.inputs["Roughness"].default_value = 0.02
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["IOR"].default_value = 1.25
    M["glass"] = m


# ---- studio ----------------------------------------------------------------

def area(loc, tgt, size, energy, col=(1, 1, 1)):
    l = bpy.data.lights.new("soft", "AREA")
    l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", size[0], size[1], energy, col
    o = bpy.data.objects.new("soft", l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def studio(sc):
    sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.026, 0.036, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    area((1.5, -7, 7.5), (0, 0, 0), (7, 3), 1500, (1.0, 0.97, 0.92))      # key, above the camera side
    area((9, -5, 0.5), (0.5, 0, 0), (2, 6), 380, (0.85, 0.93, 1.0))       # muzzle side fill
    area((-7, 5, 4), (-0.5, 0, 0), (2, 7), 1300, (0.45, 0.8, 1.0))        # cool rim from behind
    area((2, 6, 5), (0.5, 0, 0), (7, 1.2), 900, (1, 1, 1))                # top back edge
    area((-3, -6, -4.5), (-0.5, 0, -1), (6, 2), 160, (0.5, 0.7, 1.0))     # under fill
    bm = bmesh.new()
    prof = [(-60, 14), (-60, 40)]
    pts = [(-60, -5.2), (6, -5.2)] + [(6 + 9 * math.sin(a), -5.2 + 9 - 9 * math.cos(a))
                                       for a in [math.pi / 2 * i / 16 for i in range(1, 17)]] + [(15, 60)]
    a = [[bm.verts.new((x, y, z)) for y, z in pts] for x in (-80, 80)]
    for i in range(len(pts) - 1):
        bm.faces.new((a[0][i], a[1][i], a[1][i + 1], a[0][i + 1]))
    m = bpy.data.materials.new("cyc")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.045, 0.055, 0.07, 1)
    p.inputs["Roughness"].default_value = 0.75
    M["cyc"] = m
    obj("cyc", bm, "cyc", "stage")


def camera(sc, loc, tgt, lens=70, ortho=None, res=(1600, 1000)):
    c = bpy.data.cameras.new("cam")
    o = bpy.data.objects.new("cam", c)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.lens, c.clip_end = lens, 300
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = res
    return o
