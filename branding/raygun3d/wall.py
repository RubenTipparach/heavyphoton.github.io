"""Fivera square on, hung on a dark red wall in floral paper, with a dim blue
LED strip behind it. The gun is scifi.py's own, untouched.

    blender -b --factory-startup -P wall.py -- OUT_DIR [--scale 1] [--samples 32] [--save]

The strip is a real light: a ribbon that follows the gun's outline, set in from
the edge so only its glow on the paper shows. outline.json is that ribbon's
path, written by `python3 wall.py OUT_DIR` from fiver_logo.py's outline.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def outline(path):
    """The gun's outline stepped in, in scene units."""
    import fiver_logo as fl
    from shapely.ops import unary_union
    s = fl.parts()
    big = unary_union([s[k] for k in s if k not in ("fin", "sensor", "strip", "claws", "hoop", "arms")]).buffer(4).buffer(-14)
    rings = [list(g.exterior.simplify(2).segmentize(12).coords) for g in getattr(big, "geoms", [big]) if g.area > 900]
    json.dump([[((x - 935) / 80 * .6, (415 - y) / 80 * .6) for x, y in r] for r in rings], open(path, "w"))


def paper(M, nodes, img):
    """Matte burgundy paper with the pattern in raised satin flock."""
    import bpy
    nt, p, new, ln = nodes("paper")
    tc, mp, im = new("TexCoord"), new("Mapping"), new("TexImage")
    im.image = bpy.data.images.load(img)
    im.image.colorspace_settings.name = "Non-Color"
    im.interpolation = "Cubic"
    # One tile is 5 units wide on the wall.
    mp.inputs["Scale"].default_value = (1 / 5.0, 1 / 7.0, 1)
    mp.inputs["Location"].default_value = (.773, .02, 0)
    ln(tc.outputs["Object"], mp.inputs[0])
    ln(mp.outputs[0], im.inputs[0])
    col, rough, h, fine, add, bump = new("Mix"), new("MapRange"), new("MapRange"), new("TexNoise"), new("Math"), new("Bump")
    col.data_type = "RGBA"
    col.inputs["A"].default_value = col.inputs[6].default_value = (.075, .004, .0075, 1)
    col.inputs[7].default_value = (.235, .012, .019, 1)
    ln(im.outputs[0], col.inputs[0])
    ln(col.outputs[2], p.inputs["Base Color"])
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = .78, .40
    ln(im.outputs[0], rough.inputs[0])
    ln(rough.outputs[0], p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = .55
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 60, 4
    ln(tc.outputs["Object"], fine.inputs["Vector"])
    h.inputs["To Max"].default_value = .12
    ln(fine.outputs[0], h.inputs[0])
    ln(im.outputs[0], add.inputs[0])
    ln(h.outputs[0], add.inputs[1])
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .55, .035
    ln(add.outputs[0], bump.inputs["Height"])
    ln(bump.outputs[0], p.inputs["Normal"])
    return M["paper"]


def scene(out):
    import bpy
    from mathutils import Vector
    import scifi as sf
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sf.materials()
    fn, tgt, span, floor = sf.GUNS["fivera"]
    fn()
    sf.stage(sc, floor)
    gun = bpy.data.collections["gun"]
    # The studio floor and its light bars go; the lamps that light the gun stay
    # and pass through the wall, the orange one turned down to a warm edge.
    for o in list(sc.objects):
        if o.type == "MESH" and o.get("id") == "stage" and not o.data.materials[0].name.startswith("card"):
            bpy.data.objects.remove(o)
        elif o.type == "LIGHT":
            o.light_linking.blocker_collection = gun
            if o.data.color[0] > .99:
                o.data.energy, o.data.color = 500, (1.0, .62, .40)
            else:
                o.data.energy *= .62
    # Square on, flat metal mirrors what is behind the camera: a chrome horizon
    # there, at the height HEAVY sees, keeps the letters silver.
    sf.card((-1.365, -44, 1.75), (-1.365, 0, 1.75), (40, 8), [(0, (.02, .03, .05)), (.36, (.10, .13, .18)), (.485, (.62, .70, .80)), (.50, (.16, .20, .27)), (.55, (.70, .78, .88)), (.63, (1, 1, 1)), (1, (.25, .32, .42))], 1.25)
    for o in sc.objects:
        if o.type == "MESH" and o.get("id") == "stage":
            o.light_linking.receiver_collection = gun
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.004, .004, .006, 1)

    wall = 1.0
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, wall, 0), rotation=(1.5707963, 0, 0))
    bpy.context.object.name = "wall"
    bpy.context.object.data.materials.append(paper(sf.M, sf.nodes, os.path.join(out, "damask.png")))

    # The LED strip: a ribbon round the back of the gun, facing the paper.
    m = bpy.data.materials.new("led")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (0, .20, 1, 1), float(opt("--led", 46))
    nt.links.new(e.outputs[0], o.inputs[0])
    for ring in json.load(open(os.path.join(out, "outline.json"))):
        cu = bpy.data.curves.new("led", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .045, 1
        s = cu.splines.new("POLY")
        s.points.add(len(ring) - 1)
        for q, (x, z) in zip(s.points, ring):
            q.co = (x, wall - .25, z, 1)
        s.use_cyclic_u = True
        cu.materials.append(m)
        ob = bpy.data.objects.new("led", cu)
        ob.visible_camera = ob.visible_glossy = False
        sc.collection.objects.link(ob)

    def lamp(loc, at, size, watts, rgb):
        d = bpy.data.lights.new("room", "AREA")
        d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", *size, watts, rgb
        ob = bpy.data.objects.new("room", d)
        ob.location, ob.rotation_euler = loc, (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        ob.visible_glossy = False
        sc.collection.objects.link(ob)
    k = float(opt("--room", 1.35))
    # A low warm wash down the paper, and a little fill so the pattern holds.
    lamp((-1.4, -5.5, 8.5), (-1.4, wall, 1.2), (9, .8), 400 * k, (1, .66, .42))
    lamp((-1.4, -16, 1), (-1.4, wall, -.8), (12, 8), 300 * k, (1, .70, .50))

    r, c, q = sc.render, sc.cycles, float(opt("--scale", 1))
    r.engine, c.device, c.use_denoising = "CYCLES", "CPU", True
    c.samples, c.max_bounces, c.transparent_max_bounces, c.caustics_refractive, c.caustics_reflective = int(opt("--samples", 32)), 6, 16, False, False
    c.sample_clamp_indirect = 4
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Khronos PBR Neutral", "None", .1
    at = (-1.365, 0, -.80)
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    cd.lens, cam.location, cam.rotation_euler = 110, (at[0], -12.7 * 110 / 36, at[2]), (1.5707963, 0, 0)
    sc.camera = cam
    r.resolution_x, r.resolution_y, r.resolution_percentage = int(1920 * q), int(1080 * q), 100
    if "--save" in a:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(out), "fivera_wall.blend"), compress=True)
    r.filepath = os.path.join(os.path.abspath(out), "fivera_wall.png")
    bpy.ops.render.render(write_still=True)
    print("OK wall", flush=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        scene(sys.argv[sys.argv.index("--") + 1])
    else:
        os.makedirs(sys.argv[1], exist_ok=True)
        outline(os.path.join(sys.argv[1], "outline.json"))
        subprocess.run([sys.executable, os.path.join(HERE, "wallpaper.py"), os.path.join(sys.argv[1], "damask.png")], check=True)
