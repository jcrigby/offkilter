"""The soccer ball in wood and black epoxy on its base, rendered.

    pip install bpy numpy
    python3 examples/puzzle-ball-soccer-wood/render.py            # out/render.png
    python3 examples/puzzle-ball-soccer-wood/render.py 30 48 800  # the view turned 30 degrees, 48 samples, 800 px

Reads what the build wrote: each kind's two bodies as STL and the
numbers. A picture of the plan: the woods' colours are swatches and
the grain is a pattern.
"""
import importlib.util
import json
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.dirname(HERE)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(EXAMPLES, path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


er = load("epoxy_render", "puzzle-ball-epoxy/render.py")
build = load("soccer_wood_build", "puzzle-ball-soccer-wood/build.py")
pr = er.pr


def main(turn=0.0, samples=160, size=1600):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with open(os.path.join(HERE, "out", "puzzle_ball_soccer_wood.json")) as f:
        numbers = json.load(f)
    r = build.R
    black = pr.material("black epoxy", "#0b0b0c", rough=0.12)
    _, faces, frames, _ = build.ball()
    for kind in ("pentagon", "hexagon"):
        wood = er.wood(numbers[kind]["wood"]["name"], numbers[kind]["wood"]["colour"])
        parts = {name: pr.stl(os.path.join(HERE, "out", f"{kind}_{name}.stl")) for name in ("body", "wood")}
        for n, (f, (u, w, axis)) in enumerate(zip(faces, frames)):
            if build.KIND[len(f)] != kind:
                continue
            turn_to = np.array([u, w, axis])
            for name, tris in parts.items():
                er.rounded(pr.mesh(f"{name} {n + 1}", tris @ turn_to, [black if name == "body" else wood], np.zeros(len(tris))), r)
    with open(os.path.join(EXAMPLES, "puzzle-ball-patches", "out", "puzzle_ball_patches.json")) as f:
        patches = json.load(f)
    k = r / patches["ball"]["outer_radius"]
    base = {name: v * k for name, v in patches["base"].items()}
    er.stage(r, build.RHO[6], base, os.path.join(HERE, "out", "render.png"), turn, samples, size)


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:]]
    main(*(args[:1] + [int(a) for a in args[1:]]))
