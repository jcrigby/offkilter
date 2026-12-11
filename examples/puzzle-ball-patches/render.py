"""The ball on its base, rendered: the pieces in their pigments, the
grooves dark, the base in plain cement.

    pip install bpy numpy
    python3 examples/puzzle-ball-patches/render.py            # out/render.png
    python3 examples/puzzle-ball-patches/render.py 30 48 800  # the view turned 30 degrees, 48 samples, 800 px

Reads what the builds wrote: `out/piece.stl`, the base's numbers in
`out/puzzle_ball_patches.json`, and the cells and their pigments in
`../puzzle-ball-cast/out/patches.json`. A picture of the plan, not of
cement: the colours are the script's swatches, and the finish is a
guess at sealed mortar.
"""
import importlib.util
import json
import math
import os
import struct
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("patches_build", os.path.join(HERE, "build.py"))
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)
cast = build.cast

DARK = "#2b2926"            # the layer behind the colour, seen in the grooves
BODY = "#8d8a84"            # plain Cement All
STEEL = "#3a3f47"


def linear(colour):
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


def material(name, colour, rough=0.55, metal=0.0, bumpy=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = linear(colour)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    if bumpy:
        noise = m.node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 900.0
        noise.inputs["Detail"].default_value = 6.0
        bump = m.node_tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bumpy
        bump.inputs["Distance"].default_value = 0.0002
        m.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        # A little unevenness in the colour itself, as mortar has.
        wide = m.node_tree.nodes.new("ShaderNodeTexNoise")
        wide.inputs["Scale"].default_value = 60.0
        mix = m.node_tree.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.35
        mix.inputs["A"].default_value = linear(colour)
        m.node_tree.links.new(wide.outputs["Fac"], mix.inputs["B"])
        m.node_tree.links.new(mix.outputs["Result"], shader.inputs["Base Color"])
    return m


def stl(path):
    with open(path, "rb") as f:
        data = f.read()
    count = struct.unpack("<I", data[80:84])[0]
    raw = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=count, offset=84)
    return raw["v"].astype(float)


def mesh(name, tris, slots, which):
    """An object from triangles (n, 3, 3) in mm, `which` the material
    slot of each."""
    me = bpy.data.meshes.new(name)
    verts = (tris.reshape(-1, 3) / 1000.0).tolist()
    me.from_pydata(verts, [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))])
    for m in slots:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", list(map(int, which)))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def main(turn=0.0, samples=128, size=1600):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    with open(os.path.join(HERE, "out", "puzzle_ball_patches.json")) as f:
        numbers = json.load(f)
    with open(build.CELLS) as f:
        cells = json.load(f)
    seeds = np.array(cells["seeds"])
    names = list(cells["pigments"])
    pigment = np.array([names.index(n) for n in cells["seed_pigments"]])
    slots = [material(n, cells["pigments"][n], rough=0.42, bumpy=0.25) for n in names]
    slots += [material("dark", DARK, rough=0.7, bumpy=0.3), material("body", BODY, rough=0.6, bumpy=0.3)]
    r, rho = cast.R, cast.RHO

    # The piece as printed sits flat face down on z = 0: lift it back.
    piece = stl(os.path.join(HERE, "out", "piece.stl")) + np.array([0.0, 0.0, rho])
    _, _, frames = cast.base.dodecahedron()
    for n, (u, w, axis) in enumerate(frames, 1):
        turned = piece @ np.array([u, w, axis])           # x along u, y along w, z along the axis
        far = np.linalg.norm(turned, axis=2)
        middle = turned.mean(axis=1)
        nearest = np.argmax((middle / np.linalg.norm(middle, axis=1, keepdims=True)) @ seeds.T, axis=1)
        which = np.full(len(turned), len(names) + 1)      # the walls and the flat face: plain
        which[far.min(axis=1) > r - 1.7] = len(names)     # in a groove: dark
        # The dome's facets are flat, so their corners are not all on the
        # sphere: a facet is dome when it faces out and is near it.
        normal = np.cross(turned[:, 1] - turned[:, 0], turned[:, 2] - turned[:, 0])
        normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-12
        out = middle / np.linalg.norm(middle, axis=1, keepdims=True)
        on_dome = (np.linalg.norm(middle, axis=1) > r - 0.3) & ((normal * out).sum(axis=1) > 0.95)
        which[on_dome] = pigment[nearest[on_dome]]
        mesh(f"piece {n}", turned, slots, which)

    # The base: its half section turned about z.
    b = numbers["base"]
    dish, depth, under = b["dish_radius"], b["dish_depth"], b["height"] - b["dish_depth"]
    rim = -(dish - depth)
    low, high = -dish - under + build.BASE_BAND[1], rim - build.BASE_BAND[0]
    mouth = b["dish_mouth_radius"]
    profile = [(0.0, -dish - under), (b["foot_radius"], -dish - under)]
    profile += [(b["top_radius"] + (b["foot_radius"] - b["top_radius"]) * (1 - math.cos(math.pi * k / 32)) / 2, low + (high - low) * (1 - k / 32)) for k in range(32, -1, -1)]
    profile += [(b["top_radius"], rim)] + [(mouth * k / 24, -math.sqrt(dish * dish - (mouth * k / 24) ** 2)) for k in range(24, -1, -1)]
    sides, tris = 160, []
    ring = lambda p, k: (p[0] * math.cos(2 * math.pi * k / sides), p[0] * math.sin(2 * math.pi * k / sides), p[1])
    for i in range(len(profile) - 1):
        for k in range(sides):
            a, c = profile[i], profile[i + 1]
            quad = [ring(a, k), ring(a, k + 1), ring(c, k + 1), ring(c, k)]
            tris += [[quad[0], quad[1], quad[2]], [quad[0], quad[2], quad[3]]]
    stand = mesh("base", np.array(tris), [material("base", BODY, rough=0.6, bumpy=0.3)], np.zeros(len(tris)))
    for poly in stand.data.polygons:
        poly.use_smooth = True
    # The core, to stop light coming through the seams.
    bpy.ops.mesh.primitive_uv_sphere_add(radius=(rho - 0.5) / 1000.0)
    bpy.context.object.data.materials.append(material("core", STEEL, rough=0.4, metal=1.0))

    # The table, the lights, the camera.
    floor = -(dish + under) / 1000.0
    k = r / 48.5                                          # the set was laid out round a 97 mm ball
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, 0.0, floor))
    bpy.context.object.data.materials.append(material("table", "#6f6a63", rough=0.45))
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.76, 0.78, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    scene.world = world
    for at, watts, width in (((0.28, -0.30, 0.38), 9.0, 0.35), ((-0.40, -0.12, 0.16), 2.0, 0.5), ((0.05, 0.40, 0.30), 4.0, 0.3)):
        light = bpy.data.lights.new("light", "AREA")
        light.energy, light.size = watts * k * k, width * k
        ob = bpy.data.objects.new("light", light)
        ob.location = tuple(c * k for c in at)
        bpy.context.collection.objects.link(ob)
        aim = ob.constraints.new("TRACK_TO")
        aim.target = stand
    target = bpy.data.objects.new("target", None)
    target.location = (0.0, 0.0, -0.006 * k)
    bpy.context.collection.objects.link(target)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    a = math.radians(turn - 62.0)
    cam.location = (0.37 * k * math.cos(a), 0.37 * k * math.sin(a), 0.055 * k)
    cam.data.lens = 85.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 16.0
    bpy.context.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = target
    scene.camera = cam

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.filepath = os.path.join(HERE, "out", "render.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", scene.render.filepath)


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:]]
    main(*(args[:1] + [int(a) for a in args[1:]]))
