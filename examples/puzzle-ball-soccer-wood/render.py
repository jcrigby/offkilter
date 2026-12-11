"""The soccer ball in wood and clear epoxy on its base, lit from inside, rendered.

    pip install bpy numpy
    python3 examples/puzzle-ball-soccer-wood/render.py            # out/render.png
    python3 examples/puzzle-ball-soccer-wood/render.py 30 48 800  # the view turned 30 degrees, 48 samples, 800 px

Reads what the build wrote: each kind's two bodies as STL and the
numbers. A picture of the plan: the woods' colours are swatches, the
grain is a pattern, and the line of maple is painted on the walnut
where the strips would be.
"""
import importlib.util
import json
import math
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


def striped(name, colour, line, frame, turns, width, middle, dot=0.0):
    """The wood with a strip of the line's wood, `width` wide and
    straight down through the block, from the middle of one side to
    the middle of another (`turns`: the sides' angles about the axis
    from the frame's u; `middle`: how far a side's middle is from the
    axis): an arc about the point where the two sides' lines meet, or
    a straight strip when the sides are opposite. Where one of the two
    turns is None the line starts or stops here: a dot `dot` across on
    the axis and a straight strip from it to the other side."""
    m = er.wood(name, colour)
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = nodes["Principled BSDF"]
    walnut = shader.inputs["Base Color"].links[0].from_socket
    grain = next(n for n in nodes if n.bl_idname == "ShaderNodeTexWave")
    maple = nodes.new("ShaderNodeMix")
    maple.data_type = "RGBA"
    base = np.array(pr.linear(line))
    maple.inputs["A"].default_value = tuple(base * np.array([0.8, 0.78, 0.72, 1.0]))
    maple.inputs["B"].default_value = tuple(base)
    links.new(grain.outputs["Fac"], maple.inputs["Factor"])

    def math_(op, a, b=None):
        n = nodes.new("ShaderNodeMath")
        n.operation = op
        for socket, v in zip(n.inputs, (a, b)):
            if v is None:
                continue
            if isinstance(v, float):
                socket.default_value = v
            else:
                links.new(v, socket)
        return n.outputs[0]
    where = nodes.new("ShaderNodeNewGeometry").outputs["Position"]

    def along(v):
        n = nodes.new("ShaderNodeVectorMath")
        n.operation = "DOT_PRODUCT"
        links.new(where, n.inputs[0])
        n.inputs[1].default_value = tuple(float(c) for c in v)
        return n.outputs["Value"]
    u, w, _ = frame
    half = width / 2000.0
    if None in turns:
        a = next(t for t in turns if t is not None)
        d = np.array(u) * math.cos(a) + np.array(w) * math.sin(a)
        e = np.array(w) * math.cos(a) - np.array(u) * math.sin(a)
        strip = math_("MULTIPLY", math_("GREATER_THAN", along(d), 0.0), math_("LESS_THAN", math_("ABSOLUTE", along(e)), half))
        far = math_("SQRT", math_("ADD", math_("MULTIPLY", along(d), along(d)), math_("MULTIPLY", along(e), along(e))))
        mask = math_("MAXIMUM", strip, math_("LESS_THAN", far, dot / 2000.0))
        gap = None
    else:
        gap = abs(math.remainder(turns[1] - turns[0], 2 * math.pi))
    if gap is None:
        pass
    elif gap > math.pi - 1e-6:
        e = np.array(w) * math.cos(turns[0]) - np.array(u) * math.sin(turns[0])
        mask = math_("LESS_THAN", math_("ABSOLUTE", along(e)), half)
    else:
        a = turns[0] + math.remainder(turns[1] - turns[0], 2 * math.pi) / 2
        b = np.array(u) * math.cos(a) + np.array(w) * math.sin(a)             # toward the point the arc is drawn about
        c = np.array(w) * math.cos(a) - np.array(u) * math.sin(a)
        reach, radius = middle / math.cos(gap / 2) / 1000.0, middle * math.tan(gap / 2) / 1000.0
        dx, dy = math_("SUBTRACT", along(b), reach), along(c)
        far = math_("SQRT", math_("ADD", math_("MULTIPLY", dx, dx), math_("MULTIPLY", dy, dy)))
        mask = math_("LESS_THAN", math_("ABSOLUTE", math_("SUBTRACT", far, radius)), half)
    both = nodes.new("ShaderNodeMix")
    both.data_type = "RGBA"
    links.new(mask, both.inputs["Factor"])
    links.new(walnut, both.inputs["A"])
    links.new(maple.outputs["Result"], both.inputs["B"])
    links.new(both.outputs["Result"], shader.inputs["Base Color"])
    return m


def main(turn=0.0, samples=160, size=1600):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with open(os.path.join(HERE, "out", "puzzle_ball_soccer_wood.json")) as f:
        numbers = json.load(f)
    r = build.R
    clear = er.resin("clear epoxy", "#ffffff", True)
    _, faces, frames, _ = build.ball()
    for kind in ("pentagon", "hexagon"):
        parts = {name: pr.stl(os.path.join(HERE, "out", f"{kind}_{name}.stl")) for name in ("body", "wood")}
        for n, (f, (u, w, axis)) in enumerate(zip(faces, frames)):
            if build.KIND[len(f)] != kind:
                continue
            turn_to = np.array([u, w, axis])
            turns = [None if side is None else 2 * math.pi * (side + 0.5) / len(f) for side in numbers["line"]["sides"][n]]
            wood = striped(f"wood {n + 1}", numbers[kind]["wood"]["colour"], numbers["line"]["colour"], (u, w, axis), turns, numbers["line"]["width"], numbers[kind]["wood"]["side_middle_from_axis"], numbers["line"]["dot"])
            for name, tris in parts.items():
                er.rounded(pr.mesh(f"{name} {n + 1}", tris @ turn_to, [clear if name == "body" else wood], np.zeros(len(tris))), r)
    with open(os.path.join(EXAMPLES, "puzzle-ball-patches", "out", "puzzle_ball_patches.json")) as f:
        patches = json.load(f)
    k = r / patches["ball"]["outer_radius"]
    base = {name: v * k for name, v in patches["base"].items()}
    er.stage(r, build.RHO[6], base, os.path.join(HERE, "out", "render.png"), turn, samples, size, glow=("#ffd9a0", 6.0))


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:]]
    main(*(args[:1] + [int(a) for a in args[1:]]))
