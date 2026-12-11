"""The wood and epoxy ball on its base, rendered.

    pip install bpy numpy
    python3 examples/puzzle-ball-epoxy/render.py            # out/render.png
    python3 examples/puzzle-ball-epoxy/render.py 30 48 800  # the view turned 30 degrees, 48 samples, 800 px

Reads what the build wrote: the piece's two bodies as STL and the
numbers. A picture of the plan: the woods' colours are swatches, the
grain is a pattern, and the epoxy's tint is one guess (EPOXY below).
"""
import importlib.util
import json
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("patches_render", os.path.join(os.path.dirname(HERE), "puzzle-ball-patches", "render.py"))
pr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pr)
cast, build = pr.cast, pr.build

EPOXY = "#16323a"           # the tinted epoxy: a deep blue green


def wood(name, colour):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.35
    coords = nodes.new("ShaderNodeTexCoord")
    stretch = nodes.new("ShaderNodeMapping")
    stretch.inputs["Scale"].default_value = (1.0, 9.0, 9.0)
    grain = nodes.new("ShaderNodeTexWave")
    grain.inputs["Scale"].default_value = 60.0
    grain.inputs["Distortion"].default_value = 5.0
    grain.inputs["Detail"].default_value = 3.0
    ramp = nodes.new("ShaderNodeMix")
    ramp.data_type = "RGBA"
    base = np.array(pr.linear(colour))
    ramp.inputs["A"].default_value = tuple(base * np.array([0.55, 0.5, 0.45, 1.0]))
    ramp.inputs["B"].default_value = tuple(base)
    links.new(coords.outputs["Object"], stretch.inputs["Vector"])
    links.new(stretch.outputs["Vector"], grain.inputs["Vector"])
    links.new(grain.outputs["Fac"], ramp.inputs["Factor"])
    links.new(ramp.outputs["Result"], shader.inputs["Base Color"])
    return m


def resin(name, colour, clear):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = pr.linear(colour)
    shader.inputs["Roughness"].default_value = 0.04
    shader.inputs["IOR"].default_value = 1.55
    shader.inputs["Transmission Weight"].default_value = 1.0 if clear else 0.35
    return m


def rounded(ob, r):
    """Shade the object's facets of the sphere as the sphere: the
    kernel's ball is flat facets, and a polished one would show every
    one of them in its reflections."""
    me = ob.data
    at = np.array([v.co[:] for v in me.vertices])
    normals = []
    for poly in me.polygons:
        middle = np.array(poly.center[:])
        on_ball = np.linalg.norm(middle) > (r - 0.3) / 1000.0 and np.dot(np.array(poly.normal[:]), middle / np.linalg.norm(middle)) > 0.95
        for v in poly.vertices:
            normals.append(tuple(at[v] / np.linalg.norm(at[v])) if on_ball else poly.normal[:])
    me.normals_split_custom_set(normals)


def main(turn=0.0, samples=160, size=1600):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    with open(os.path.join(HERE, "out", "puzzle_ball_epoxy.json")) as f:
        numbers = json.load(f)
    r, rho = cast.R, cast.RHO
    k = r / 48.5
    woods = {name: wood(name, colour) for name, colour in numbers["wood"]["colours"].items()}
    tinted = resin("tinted epoxy", EPOXY, False)
    parts = {name: pr.stl(os.path.join(HERE, "out", f"piece_{name}.stl")) for name in ("body", "wood")}
    _, _, frames = cast.base.dodecahedron()
    for n, (u, w, axis) in enumerate(frames):
        turn_to = np.array([u, w, axis])
        for name, tris in parts.items():
            m = {"body": tinted, "wood": woods[numbers["wood"]["by_piece"][n]]}[name]
            rounded(pr.mesh(f"{name} {n + 1}", tris @ turn_to, [m], np.zeros(len(tris))), r)

    # The base from the patches ball's numbers.
    with open(os.path.join(os.path.dirname(HERE), "puzzle-ball-patches", "out", "puzzle_ball_patches.json")) as f:
        b = json.load(f)["base"]
    stage(r, rho, b, os.path.join(HERE, "out", "render.png"), turn, samples, size)


def stage(r, rho, b, path, turn, samples, size, glow=None):
    """The base (`b`: the patches ball's numbers for it, at this ball's
    size), a core, a table, lights and a camera round the pieces
    already in the scene, and the picture written to `path`. With
    `glow` (a colour and a strength) the core is a lamp and the room is
    dimmed to let it show."""
    scene = bpy.context.scene
    k = r / 48.5
    dish, depth, under = b["dish_radius"], b["dish_depth"], b["height"] - b["dish_depth"]
    rim = -(dish - depth)
    low, high = -dish - under + build.BASE_BAND[1], rim - build.BASE_BAND[0]
    mouth = b["dish_mouth_radius"]
    profile = [(0.0, -dish - under), (b["foot_radius"], -dish - under)]
    profile += [(b["top_radius"] + (b["foot_radius"] - b["top_radius"]) * (1 - math.cos(math.pi * i / 32)) / 2, low + (high - low) * (1 - i / 32)) for i in range(32, -1, -1)]
    profile += [(b["top_radius"], rim)] + [(mouth * i / 24, -math.sqrt(dish * dish - (mouth * i / 24) ** 2)) for i in range(24, -1, -1)]
    sides, tris = 160, []
    ring = lambda p, i: (p[0] * math.cos(2 * math.pi * i / sides), p[0] * math.sin(2 * math.pi * i / sides), p[1])
    for i in range(len(profile) - 1):
        for j in range(sides):
            a, c = profile[i], profile[i + 1]
            quad = [ring(a, j), ring(a, j + 1), ring(c, j + 1), ring(c, j)]
            tris += [[quad[0], quad[1], quad[2]], [quad[0], quad[2], quad[3]]]
    stand = pr.mesh("base", np.array(tris), [pr.material("base", "#2a2a2c", rough=0.25)], np.zeros(len(tris)))
    for poly in stand.data.polygons:
        poly.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=(rho - 0.5) / 1000.0)
    if glow:
        lamp = bpy.data.materials.new("lamp")
        lamp.use_nodes = True
        lit = lamp.node_tree.nodes.new("ShaderNodeEmission")
        lit.inputs["Color"].default_value = pr.linear(glow[0])
        lit.inputs["Strength"].default_value = glow[1]
        lamp.node_tree.links.new(lit.outputs["Emission"], lamp.node_tree.nodes["Material Output"].inputs["Surface"])
        bpy.context.object.data.materials.append(lamp)
    else:
        bpy.context.object.data.materials.append(pr.material("core", pr.STEEL, rough=0.4, metal=1.0))
    dim = 0.3 if glow else 1.0

    floor = -(dish + under) / 1000.0
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, 0.0, floor))
    bpy.context.object.data.materials.append(pr.material("table", "#6f6a63", rough=0.45))
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.76, 0.78, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3 * dim
    scene.world = world
    for at, watts, width in (((0.28, -0.30, 0.38), 9.0, 0.35), ((-0.40, -0.12, 0.16), 2.0, 0.5), ((0.05, 0.40, 0.30), 4.0, 0.3)):
        light = bpy.data.lights.new("light", "AREA")
        light.energy, light.size = watts * k * k * dim, width * k
        ob = bpy.data.objects.new("light", light)
        ob.location = tuple(c * k for c in at)
        bpy.context.collection.objects.link(ob)
        ob.constraints.new("TRACK_TO").target = stand
    target = bpy.data.objects.new("target", None)
    target.location = (0.0, 0.0, -0.006 * k)
    bpy.context.collection.objects.link(target)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    a = math.radians(turn - 62.0)
    cam.location = (0.37 * k * math.cos(a), 0.37 * k * math.sin(a), 0.085 * k)
    cam.data.lens = 85.0
    bpy.context.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = target
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 16
    scene.cycles.transmission_bounces = 16
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("wrote", scene.render.filepath)


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:]]
    main(*(args[:1] + [int(a) for a in args[1:]]))
