"""The pin-router sled's machine pulled apart, every part named: out/exploded.png.

    python3 examples/tile-pin-sled/exploded.py      # after build.py

The owner, on the lid's exploded stack (2026-12-17): "That's fantastic
now I need the same thing for the pin piece cutout router". Drawn from
`build.py`'s constants and `out/tile_pin_sled.json`, the same sizes the
machine tab is built from, the bit and the pin at the origin and the
sled centred over them. Each layer is lifted clear of the one under it;
the bit and pin's line is dashed through all of them. The router under
the table and the lift sheet are not bodies in the model and are drawn
only to name them; so are the clamps, which are not drawn at all.
"""
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import build as b  # noqa: E402

OUT = os.path.join(HERE, "out")
LIFT = 120.0
C, S = math.cos(math.radians(30)), math.sin(math.radians(30))
COL = {"ply": "#d8b98a", "ply_dark": "#b8935e", "print": "#5f7f9e", "print_light": "#8fb0cf", "channel": "#22303d", "blank": "#e8cfa3",
       "tile": "#c9955a", "runner": "#cdb38a", "sheet": "#8a7a64", "table": "#c4a57a", "steel": "#a9b1b8", "router": "#4b4f55"}
SHEET = 450.0                   # the lift sheet, square: past the sled's swing round the bit (218.6 mm, out/tile_pin_sled.json) every way, so the runners never ride off it. Not a body in the model


def iso(x, y, z):
    return ((x + y) * C, (y - x) * S + z)


def ccw(q):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))
    return q if a > 0 else q[::-1]


def prism(ax, q, z0, z1, colour, lw=0.3):
    q = ccw([tuple(p) for p in q])
    sides, depth = [], []
    for a, e in zip(q, q[1:] + q[:1]):
        nx, ny = e[1] - a[1], -(e[0] - a[0])
        if nx - ny > 1e-9:
            sides.append([iso(*a, z0), iso(*e, z0), iso(*e, z1), iso(*a, z1)])
            depth.append((a[1] + e[1]) / 2 - (a[0] + e[0]) / 2)
    sides = [s for _, s in sorted(zip(depth, sides), key=lambda t: -t[0])]
    shade = matplotlib.colors.to_rgb(colour)
    edge = "#1e1a16"
    ax.add_collection(PolyCollection(sides, facecolors=[tuple(c * 0.72 for c in shade)], edgecolors=edge, linewidths=lw if len(q) < 40 else 0.0))
    ax.add_collection(PolyCollection([[iso(*p, z1) for p in q]], facecolors=[colour], edgecolors=edge, linewidths=lw))


def flat(ax, q, z, colour, edge="#1e1a16", lw=0.3, fill=True):
    """A shape drawn on a top face, at height z."""
    ax.add_collection(PolyCollection([[iso(*p, z) for p in q]], facecolors=[colour] if fill else ["none"], edgecolors=edge, linewidths=lw))


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(c, d, n=48):
    return [(c[0] + d / 2 * math.cos(2 * math.pi * k / n), c[1] + d / 2 * math.sin(2 * math.pi * k / n)) for k in range(n)]


def at(poly, c=(0.0, 0.0)):
    return [(p[0] + c[0], p[1] + c[1]) for p in poly]


def main():
    g = json.load(open(os.path.join(OUT, "tile_pin_sled.json")))
    T, PT, PLY = b.THICK, b.PLATE_T, b.PLY
    top = T + PT
    hx, hy = b.PLATE[0] / 2, b.PLATE[1] / 2
    centres = g["centres"]
    lines = g["lines"]
    # (layer's name, note, [(outline, z0, z1, colour, label or None, overlay)]); an overlay draws on the part's top face
    pin_ways = [b.strip(tuple(a), tuple(e), (b.PIN + b.SLACK) / 2) for a, e in lines]
    channel = [at(g["wall"], c) for c in centres] + pin_ways
    islands = [at(g["tile"], c) for c in centres]
    (bx0, bx1), (by0, by1) = g["blank"]
    tiles = [at(g["tile"], c) for c in centres]
    layers = [
        ("The arm", "3/4 in plywood, clamped to the table",
         [(rect(-b.HOLDER[1] / 2 - 3.0, -b.HOLDER[1] / 2 - 3.0 + b.BEAM[1], -b.BEAM[0] / 2, b.BEAM[0] / 2), b.ARM_Z, b.ARM_Z + PLY, COL["ply"],
           "Beam, 60 x 340: lies on the post, the pin holder under its end", None)]),
        ("Pin holder and pin", "printed holder; 3/32 in drill blank",
         [(rect(-b.HOLDER[1] / 2, b.HOLDER[1] / 2, -b.HOLDER[0] / 2, b.HOLDER[0] / 2), top + b.HOLDER_UP, b.ARM_Z, COL["print"],
           "Pin holder: two screw slots bring the pin over the bit", "holder"),
          (circle((0.0, 0.0), b.PIN, 16), top - b.PIN_IN, top + b.HOLDER_UP, COL["steel"], "Pin, 3/32 in: rides round each island; M4 screw from the side holds it", None)]),
        ("The sled", "printed, 13 mm, upside down as a sled goes",
         [(rect(-hx, hx, -hy, hy), T, top, COL["print_light"], "Sled: six islands, each the tile full size, on one channel", "channel")]
         + [(circle((sx * b.KNOB_AT[0], sy * b.KNOB_AT[1]), b.KNOB[0]), top, top + b.KNOB[1], COL["print"], "Knobs, 4: hold it here" if k == 0 else None, None)
            for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))]),
        ("The blank and runners", "5/32 in three-ply, taped under the sled",
         [(rect(bx0, bx1, by0, by1), 0.0, T, COL["blank"], "Blank, grain along x: taped to the sled, show face up", "tiles")]
         + [(rect(-hx, hx, sy * hy - (b.RUNNER if sy > 0 else -b.RUNNER), sy * hy) if sy > 0 else rect(-hx, hx, -hy, -hy + b.RUNNER), 0.0, T, COL["runner"],
             "Runners, 2: offcuts of the blank's stock, taped under the sled's edges; they slide with it" if k == 0 else None, None) for k, sy in enumerate((1, -1))]),
        ("Lift sheet", "first pass only",
         [(rect(-SHEET / 2, SHEET / 2, -SHEET / 2, SHEET / 2), -b.LIFT, 0.0, COL["sheet"],
           "Lift sheet, 1/8 in hardboard, under the runners and the blank alike: 450 square, a hole for the bit, fixed to the table", "throat")]),
        ("Router table", "yours; the bit set once",
         [(rect(b.REACH + b.POST[1] + 20.0 - b.TABLE[0], b.REACH + b.POST[1] + 20.0, -b.TABLE[1] / 2, b.TABLE[1] / 2), -PLY, 0.0, COL["table"],
           "Router table, with its throat round the bit", "throat")]
         + [(rect(b.REACH, b.REACH + b.POST[1], -b.POST[0] / 2, b.POST[0] / 2), k * PLY, (k + 1) * PLY, COL["ply_dark"],
             "Post, three layers of 3/4 in plywood: the beam lies on it" if k == 2 else None, None) for k in range(3)]
         + [(circle((0.0, 0.0), b.BIT, 16), -PLY - 15.0, T + b.INTO, COL["steel"], "Bit, 3/32 in spiral, on a 1/8 in shank: 1/32 in over the blank", None),
            (circle((-150.0, -120.0), b.SET[0]), 0.0, b.SET[1], COL["print"], "Setting block: over the bit, the pin let down into it", "bore"),
            (rect(-110.0 - b.GAUGE[0] / 2, -110.0 + b.GAUGE[0] / 2, -160.0 - b.GAUGE[1] / 2, -160.0 + b.GAUGE[1] / 2), 0.0, T + b.INTO + b.GAUGE[2],
             COL["print"], "Height gauge: raise the bit to touch it, once", None)]),
        ("Router", "under the table, hard mounted",
         [(circle((0.0, 0.0), 75.0), -PLY - 160.0, -PLY - 15.0, COL["router"], "Router: a 1/8 in collet or a sleeve for the bit's shank", None)]),
    ]
    fig, ax = plt.subplots(figsize=(17, 34))
    labels, groups, lifts, drawn = [], [], [], []
    n = len(layers)
    for k, (name, note, parts) in enumerate(layers):
        lift = (n - 1 - k) * LIFT
        lifts.append(lift)
        for q, z0, z1, colour, label, overlay in parts:
            mx, my = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
            drawn.append((z0 + lift, -(my - mx), q, z1 + lift, colour, overlay))
            if label:
                anchor = (mx, my)
                if overlay == "channel":
                    anchor = tuple(islands[0][0])
                elif overlay == "tiles":
                    anchor = tuple(tiles[2][len(tiles[2]) // 3])
                labels.append((label, iso(anchor[0], anchor[1], z1 + lift)))
        groups.append((name, note, parts[0][2] + lift))
    for z0, _, q, z1, colour, overlay in sorted(drawn, key=lambda d: (round(d[0], 3), d[1])):
        prism(ax, q, z0, z1, colour)
        if overlay == "channel":                        # the pin's channel, with the islands standing in it
            for w in channel:
                flat(ax, w, z1, COL["channel"], lw=0.0)
            for w in islands:
                flat(ax, w, z1, colour, edge="#10161c", lw=0.4)
        elif overlay == "tiles":                         # where the bit will go round each tile
            for w in tiles:
                flat(ax, w, z1, COL["tile"], edge="#3b2410", lw=0.4)
        elif overlay == "throat":
            flat(ax, circle((0.0, 0.0), b.THROAT), z1, "#2a2a2a", lw=0.3)
        elif overlay == "bore":
            flat(ax, circle((-150.0, -120.0), b.BIT + b.SET_FIT, 16), z1, "#1a1a1a", lw=0.2)
        elif overlay == "holder":
            flat(ax, circle((0.0, 0.0), b.PIN + b.PIN_FIT, 16), z1, "#1a1a1a", lw=0.2)
            for sx in (1, -1):
                flat(ax, rect(sx * b.SCREW_AT - b.SLOT[0] / 2, sx * b.SCREW_AT + b.SLOT[0] / 2, -b.SLOT[1] / 2, b.SLOT[1] / 2), z1, "#1a1a1a", lw=0.2)
    # the bit and the pin's one line, through every layer
    a, e = iso(0.0, 0.0, b.ARM_Z + PLY + lifts[0] + 10), iso(0.0, 0.0, -PLY - 15.0 + lifts[-1])
    ax.plot([a[0], e[0]], [a[1], e[1]], ls=(0, (5, 3)), color="#b02a1e", lw=1.4, zorder=5)
    labels.append(("The pin over the bit: one line, set with the setting block", a))
    ax.autoscale_view()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    right = x1 + 10
    labels.sort(key=lambda t: -t[1][1])
    ys, last = [], None
    for _, (u, v) in labels:
        y = v if last is None else min(v, last - 17.0)
        ys.append(y)
        last = y
    for (text, (u, v)), y in zip(labels, ys):
        ax.annotate(text, xy=(u, v), xytext=(right, y), fontsize=12.5, va="center",
                    arrowprops=dict(arrowstyle="-", color="#555", lw=0.7, shrinkA=2, shrinkB=0), zorder=6)
        ax.plot([u], [v], "o", ms=3, color="#111", zorder=7)
    for name, note, ztop in groups:
        ax.text(x0 - 10, ztop + 20.0, f"{name}\n{note}", fontsize=14, fontweight="bold", ha="right", va="center", color="#2c2418")
    ax.set_xlim(x0 - 190, right + 260)
    ax.set_ylim(min(y0, min(ys)) - 10, y1 + 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("The pin-router sled, pulled apart: the arm, the pin, the sled, the blank, the lift sheet and the table", fontsize=17, pad=12)
    path = os.path.join(OUT, "exploded.png")
    fig.savefig(path, dpi=100, bbox_inches="tight", facecolor="white")
    print(f"{path}: {len(layers)} layers, {sum(len(p) for _, _, p in layers)} parts, {len(labels)} labels")


if __name__ == "__main__":
    main()
