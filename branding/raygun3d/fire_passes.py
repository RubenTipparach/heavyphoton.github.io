"""Render the light passes of the charge and fire film (fire_film.py cuts them).

    blender -b out/wall/fivera_wall.blend -P fire_passes.py -- OUT [--scale 1] [--samples 8] [--part 0/2] [--only a,b]

Nothing moves until the shot, and light adds up. So each bar, cell and letter
is rendered once, alone, in a room with no other light, and the film is those
pictures added together at whatever brightness each has in that frame. Only the
recoil and the trigger's pull are rendered at several positions.
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

a = sys.argv[sys.argv.index("--") + 1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
OUT = os.path.abspath(a[0])
KICK = [-.10, -.24, -.20, -.13, -.07, -.03]      # gun's travel, by recoil step
PULL = [.2, .5, .8, 1]                           # trigger's travel, by step, before the shot
sc = bpy.context.scene

# No lamps, no reflection cards, no sky: only what is on the gun.
for o in list(sc.objects):
    if o.type == "LIGHT" or any(s.material and s.material.name.startswith("card") for s in o.material_slots):
        bpy.data.objects.remove(o)
bg = sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value, bg.inputs[1].default_value = (0, 0, 0, 1), 0

groups = {}


def light(ob, name, base, seg=None):
    """Give an object its own copy of its lit material, switched by group.
    seg = (axis, [edges]) lights it a stretch at a time."""
    i = next(k for k, s in enumerate(ob.material_slots) if s.material.name.split(".")[0] in ("arc", "neon", "strip", "ember", "silver", "led"))
    m = ob.material_slots[i].material.copy()
    if ob.data.users > 1:
        ob.data = ob.data.copy()
    ob.data.materials[i] = m
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    sock = p.inputs["Emission Strength"] if p else next(n for n in nt.nodes if n.type == "EMISSION").inputs[1]
    if m.name.startswith("silver"):
        # Lit from inside, but still silver: bright edges and a chrome horizon.
        tc, sp, r = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB")]
        el = r.color_ramp.elements
        for _ in range(3):
            el.new(.5)
        for e, (q, v) in zip(el, ((0, .80), (.40, 1.0), (.47, .34), (.62, .62), (1, 1.0))):
            e.position, e.color = q, (v * .86, v * .94, v, 1)
        nt.links.new(tc.outputs["Generated"], sp.inputs[0])
        nt.links.new(sp.outputs["Z"], r.inputs[0])
        nt.links.new(r.outputs[0], p.inputs["Emission Color"])
    if name != "back":
        # With no lamp in the room the gun has to light itself and the wall: its
        # lights look as bright as before but throw further.
        lp, gl, df, cm, mu = nt.nodes.new("ShaderNodeLightPath"), *[nt.nodes.new("ShaderNodeMath") for _ in range(4)]
        for n, op, v in ((gl, "MULTIPLY_ADD", 2.6), (df, "MULTIPLY_ADD", 13 if name == "ember" else 8.5)):
            n.operation, n.inputs[1].default_value = op, v
        cm.operation = "MULTIPLY"
        gl.inputs[2].default_value = 1
        nt.links.new(lp.outputs["Is Glossy Ray"], gl.inputs[0])
        nt.links.new(lp.outputs["Is Diffuse Ray"], df.inputs[0])
        nt.links.new(gl.outputs[0], df.inputs[2])
        nt.links.new(df.outputs[0], cm.inputs[1])
        nt.links.new(cm.outputs[0], sock)
        sock = cm.inputs[0]
        nt.nodes.remove(mu)
    if not seg:
        def go(w):
            sock.default_value = base * w.get(name, 0)
        groups.setdefault(name, []).append(go)
        return
    (ax, az), edges = seg
    N = lambda op: (lambda n: (setattr(n, "operation", op), n)[1])(nt.nodes.new("ShaderNodeMath"))
    L = nt.links.new
    geo, xyz, mx, mz, s = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), N("MULTIPLY"), N("MULTIPLY"), N("ADD")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    piv = bpy.data.objects["pivot"]
    tc.object = piv                                     # so the stretches ride the recoil
    L(tc.outputs["Object"], xyz.inputs[0])
    L(xyz.outputs["X"], mx.inputs[0]), L(xyz.outputs["Z"], mz.inputs[0])
    mx.inputs[1].default_value, mz.inputs[1].default_value = ax, az
    L(mx.outputs[0], s.inputs[0]), L(mz.outputs[0], s.inputs[1])
    total = None
    gains = []
    for lo, hi in zip(edges, edges[1:]):
        u, d, mul = N("GREATER_THAN"), N("LESS_THAN"), N("MULTIPLY")
        L(s.outputs[0], u.inputs[0]), L(s.outputs[0], d.inputs[0])
        u.inputs[1].default_value, d.inputs[1].default_value = lo, hi
        L(u.outputs[0], mul.inputs[0]), L(d.outputs[0], mul.inputs[1])
        g = N("MULTIPLY")
        L(mul.outputs[0], g.inputs[0])
        gains.append(g.inputs[1])
        if total is None:
            total = g.outputs[0]
        else:
            t = N("ADD")
            L(total, t.inputs[0]), L(g.outputs[0], t.inputs[1])
            total = t.outputs[0]
    L(total, sock)
    for k, q in enumerate(gains):
        groups.setdefault(name + str(k), []).append(lambda w, q=q, k=k: setattr(q, "default_value", base * w.get(name + str(k), 0)))


# Everything on the gun hangs off one pivot, for the recoil.
piv = bpy.data.objects.new("pivot", None)
sc.collection.objects.link(piv)
for o in list(sc.objects):
    if o.type in ("MESH", "CURVE") and o.name != "wall":
        o.parent = piv
bpy.context.view_layer.update()
box = lambda o: [f(v[i] for v in [o.matrix_world @ __import__("mathutils").Vector(c) for c in o.bound_box]) for i in range(3) for f in (min, max)]

rungs = sorted((round(sum(box(o)[4:]) / 2, 3) for o in sc.objects if o.type == "MESH" and o.name.split(".")[0] == "bar" and box(o)[5] < -.6), reverse=True)
arc = [.6 * (1.35 + 2.37 * (i + .5) / 7) for i in range(7)]
for o in list(sc.objects):
    ms = {s.material.name.split(".")[0] for s in getattr(o, "material_slots", []) if s.material}
    n = o.name.split(".")[0]
    b = box(o) if o.type in ("MESH", "CURVE") else None
    if n == "core" and "arc" in ms:
        light(o, "barrel", 2.4, ((1, 0), [0] + arc + [9]))
    elif n == "charge":
        # Up from the foot; the rungs climb a little toward the muzzle.
        mid = [(z, .705 - (z + 1.6) * .44) for z in rungs]
        light(o, "mag", 2.4, ((-.24, 1), [-9] + sorted(z - .24 * x for z, x in mid) + [9]))
    elif n == "led":
        light(o, "back", 56)
    elif n.startswith("HEAVY"):
        light(o, "H" + str("HEAVY".index(n[5])), .82)
    elif n.startswith("PHOTON"):
        c = (b[0] + b[1]) / 2
        c = c if b[2] < 0 else -1.58 - c                 # the far side reads the other way
        k = min(range(6), key=lambda i: abs(c - (-1.615 + i * .331)))
        light(o, "P" + str(k), .82 if "silver" in ms else 2.1)
    elif "strip" in ms and b[0] < -5.5:
        light(o, "stock", 2.2, ((1, 0), [-9] + [-5.81 + 1.8 * i / 10 for i in range(1, 10)] + [9]))
    elif "strip" in ms and b[1] < -3 and b[4] > .4:
        light(o, "tick" + str(round((b[0] + 3.68) / .165)), 2.2)
    elif "ember" in ms:
        light(o, "ember", 2.2)
    elif n == "core" and "neon" in ms:
        light(o, "nozzle", 2.1)
    elif "strip" in ms:
        light(o, "strips", 2.2)
print("GROUPS", {k: len(v) for k, v in groups.items()}, "rungs", rungs, flush=True)

# The shot's own light: a ball at the claws and a bar down the bolt's path.
flash = []
m = bpy.data.materials.new("flash")
m.use_nodes = True
m.node_tree.nodes.clear()
fe, fo = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
fe.inputs[0].default_value = (.22, .62, 1, 1)
m.node_tree.links.new(fe.outputs[0], fo.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(3.95, 0, .435))
flash.append(bpy.context.object)
bpy.ops.mesh.primitive_cylinder_add(radius=.07, depth=7, location=(7.4, 0, .435), rotation=(0, 1.5707963, 0))
flash.append(bpy.context.object)
for o in flash:
    o.data.materials.append(m)
    o.visible_camera = False

r, c = sc.render, sc.cycles
c.samples, r.use_persistent_data, c.sample_clamp_indirect = int(opt("--samples", 8)), True, 4
c.max_bounces, c.transparent_max_bounces = 3, 8         # dark metal: later bounces add nothing you can see
r.resolution_percentage = int(100 * float(opt("--scale", 1)))
r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth, r.image_settings.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"

trigger = bpy.data.objects["trigger"]
rest = trigger.matrix_basis.copy()


def pull(v):
    """Swing the trigger back toward the grip about its pin."""
    p = Matrix.Translation((-.93, 0, -.72))
    trigger.matrix_basis = p @ Matrix.Rotation(math.radians(31) * v, 4, "Y") @ p.inverted() @ rest


# The gun as it stands in the hold, the charge's lights a little low (level() in fire_film.py).
held = {g: .924 if g.rstrip("0123456789") in ("barrel", "stock", "tick", "mag") else 1 for g in groups}
jobs = [(g, {g: 1}, 0, 0) for g in groups] + [("flash", {}, 1, 0)]
for i, dx in enumerate(KICK):
    jobs.append(("kflash%d" % i, {}, 1, dx))
    if i < 4:
        jobs.append(("kgun%d" % i, {g: 1 for g in groups}, 0, dx))
jobs += [("trig%d" % i, held, 0, 0) for i in range(len(PULL))] + [("trigrest", held, 0, 0)]
i, n = [int(v) for v in opt("--part", "0/1").split("/")]
only = opt("--only", "")
for name, w, f, dx in ([j for j in jobs if j[0] in only.split(",")] if only else jobs[i::n]):
    t = time.time()
    for fs in groups.values():
        for go in fs:
            go(w)
    fe.inputs[1].default_value = 60 * f
    piv.location.x = dx
    # Pulled for every pass of the shot itself; the bare light passes have it at rest.
    pull(0 if name == "trigrest" else PULL[int(name[4:])] if name[:4] == "trig" else 1 if f or name[0] == "k" else 0)
    r.filepath = os.path.join(OUT, name + ".exr")
    bpy.ops.render.render(write_still=True)
    # As plain linear numbers too, top row first, so the cutter needs no EXR reader.
    im = bpy.data.images.load(r.filepath)
    px = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(px)
    np.save(r.filepath[:-4] + ".npy", px.reshape(im.size[1], im.size[0], -1)[::-1, :, :3].astype(np.float16))
    bpy.data.images.remove(im)
    os.remove(r.filepath)
    print("OK", name, "%.0fs" % (time.time() - t), flush=True)
