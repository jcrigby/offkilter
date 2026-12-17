"""One hexagon, finished, from six directions: out/six_views.png.

    python3 examples/puzzle-ball-soccer-wood/six_views.py [piece number]

Blender's `bpy` and Pillow; reads what the build wrote. The piece is
drawn as it sits at the top of the ball: its flat inside face down.
"""
import importlib.util
import json
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("soccer_wood_render", os.path.join(HERE, "render.py"))
render = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(render)
er, pr, build = render.er, render.pr, render.build

VIEWS = (("from outside the ball", (0, 0, 1), (0, 1, 0)), ("from inside: the flat face and the magnet", (0, 0, -1), (0, 1, 0)),
         ("side", (0, -1, 0), (0, 0, 1)), ("opposite side", (0, 1, 0), (0, 0, 1)),
         ("end", (1, 0, 0), (0, 0, 1)), ("opposite end", (-1, 0, 0), (0, 0, 1)))


def main(piece=None, size=700, samples=48):
    with open(os.path.join(HERE, "out", "puzzle_ball_soccer_wood.json")) as f:
        numbers = json.load(f)
    _, faces, _, _ = build.ball()
    n = piece - 1 if piece else next(i for i, f in enumerate(faces) if len(f) == 6 and None not in numbers["line"]["sides"][i] and abs(numbers["line"]["sides"][i][0] - numbers["line"]["sides"][i][1]) in (2, 4))
    kind = build.KIND[len(faces[n])]
    rho = numbers[kind]["flat_face_from_centre"]
    middle = np.array([0.0, 0.0, (rho + build.R) / 2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    frame = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    turns = [None if side is None else 2 * math.pi * (side + 0.5) / len(faces[n]) for side in numbers["line"]["sides"][n]]
    wood = render.striped("wood", numbers[kind]["wood"]["colour"], numbers["line"]["colour"], frame, turns, numbers["line"]["width"], numbers[kind]["wood"]["side_middle_from_axis"], numbers["line"]["dot"])
    clear = er.resin("clear epoxy", "#ffffff", True)
    for name, m in (("body", clear), ("wood", wood)):
        tris = pr.stl(os.path.join(HERE, "out", f"{kind}_{name}.stl"))
        pr.mesh(name, tris, [m], np.zeros(len(tris)))
    seat, disc = numbers["magnet"]["seat"], numbers["magnet"]["disc"]
    bpy.ops.mesh.primitive_cylinder_add(radius=disc[0] / 2000, depth=disc[1] / 1000, location=(numbers["magnet"]["at"][0] / 1000, numbers["magnet"]["at"][1] / 1000, (rho + seat[1] - disc[1] / 2) / 1000))
    bpy.context.object.data.materials.append(pr.material("magnet", "#b9bcc2", rough=0.25, metal=1.0))
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    scene.world = world
    target = bpy.data.objects.new("target", None)
    target.location = tuple(middle / 1000)
    bpy.context.collection.objects.link(target)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 0.115
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "SUN"))
    lamp.data.energy = 2.5
    bpy.context.collection.objects.link(lamp)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.film_transparent = False
    sheet = Image.new("RGB", (3 * size, 2 * size), "white")
    draw = ImageDraw.Draw(sheet)
    for k, (label, d, up) in enumerate(VIEWS):
        d, up = np.array(d, float), np.array(up, float)
        z = d                                             # a camera looks down its own -z
        x = np.cross(up, z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        import mathutils
        turn = mathutils.Matrix(((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2])))
        for ob, lean in ((cam, 0.0), (lamp, 0.35)):
            ob.rotation_euler = (turn @ mathutils.Euler((lean, lean, 0.0)).to_matrix()).to_euler()
        cam.location = tuple((middle + 400.0 * d) / 1000)
        scene.render.filepath = os.path.join(HERE, "out", "_view.png")
        bpy.ops.render.render(write_still=True)
        sheet.paste(Image.open(scene.render.filepath).convert("RGB"), ((k % 3) * size, (k // 3) * size))
        draw.text(((k % 3) * size + 16, (k // 3) * size + 12), label, fill="black")
    os.remove(os.path.join(HERE, "out", "_view.png"))
    out = os.path.join(HERE, "out", "six_views.png")
    sheet.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main(*[int(a) for a in sys.argv[1:2]])
