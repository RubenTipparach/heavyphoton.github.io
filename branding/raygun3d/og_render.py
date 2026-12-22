"""Extrude an OG style lockup SVG into a lit 3D logo.

    blender -b --factory-startup -P og_render.py -- LOCKUP.svg OUT.png [--samples 48] [--scale 1] [--save X.blend]

Bone becomes ceramic plate, cyan becomes lit plasma, ink becomes raised steel
lettering."""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cyber  # noqa: E402
import kit  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
bpy.ops.preferences.addon_enable(module="io_curve_svg")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
cyber.materials()
m = bpy.data.materials.new("beam")
m.use_nodes = True
p = m.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (.02, .45, .62, 1), .18
p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (.03, .62, .95, 1), .62
kit.M["beam"] = m
bpy.ops.import_curve.svg(filepath=os.path.abspath(a[0]))
obs = [o for o in bpy.data.objects if o.type == "CURVE"]
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
W = 13.0
k = W / (hi.x - lo.x)
mid = (lo + hi) / 2
for i, o in enumerate(obs):
    c = o.data.materials[0].diffuse_color if o.data.materials else (0, 0, 0, 1)
    kind = "ink" if max(c[:3]) < .1 else ("cyan" if c[0] < .3 else "bone")
    bb = [o.matrix_world @ Vector(q) for q in o.bound_box]
    cx, wd = (sum(q.x for q in bb) / 8 - lo.x) * k, (max(q.x for q in bb) - min(q.x for q in bb)) * k
    letter_o = kind == "bone" and cx > 6.2 and len(o.data.splines) > 1
    depth, mat, bev = {"ink": (.50, "poly", .018), "cyan": (.26, "beam", .03), "bone": (.42, "ceramic", .045)}[kind]
    if kind == "bone" and wd < .5 and cx > 4.5 and not letter_o:
        depth = .5                                  # muzzle collars stand proud
    if kind == "ink" and cx > 6.4:
        depth = .36
    if letter_o:
        depth, bev = .36, .018
    depth += .0025 * (i % 5)                        # keep overlapping strokes off one plane
    d = o.data
    s = o.matrix_world.to_scale().x
    d.dimensions, d.fill_mode, d.resolution_u = "2D", "BOTH", 4
    o.matrix_world = kit.Matrix.Rotation(math.pi / 2, 4, "X") @ kit.Matrix.Scale(k, 4) @ kit.Matrix.Translation(-mid) @ o.matrix_world
    f = s * k
    d.bevel_depth, d.offset, d.extrude, d.bevel_resolution = bev / f, -bev / f, (depth - bev) / f, 3
    d.materials.clear()
    d.materials.append(kit.M[mat])
cyber.neon(sc)
r, c = sc.render, sc.cycles
r.engine, c.device, c.use_denoising, c.samples, c.max_bounces = "CYCLES", "CPU", True, int(opt("--samples", 48)), 6
c.caustics_refractive = c.caustics_reflective = False
sc.view_settings.view_transform, sc.view_settings.look = "Khronos PBR Neutral", "None"
q = float(opt("--scale", 1))
kit._camera = None
cam = cyber._camera(sc, (-6.6, -24, 3.4), (-.12, 0, -.15), 63, None, (int(1800 * q), int(760 * q)))
if "--save" in a:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "")), compress=True)
r.filepath = os.path.abspath(a[1])
bpy.ops.render.render(write_still=True)
print("OK", a[1])
