"""The stack pulled apart, every part named: out/stack_exploded.png.

    python3 examples/lid-sizes/exploded.py      # after stack.py

The owner asked (2026-12-17): "Show me an expanded stack that calls out
the parts". Drawn from `out/stack.json`'s plan, the same outlines and
heights `build.py`'s stack tab makes solids of, in an isometric view
from the drawer's side. Each layer is lifted clear of the one under it;
what is glued to a layer moves with it. The two axles are the dashed
lines through all of them. The drawer is drawn pulled out. The rails'
leaning faces are drawn upright: the picture is for naming the parts,
not for their sizes.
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
import build  # noqa: E402

OUT = os.path.join(HERE, "out")
LIFT = 62.0                     # between one layer and the next, in the picture
PULL = 55.0                     # the drawer, drawn out of the box
C, S = math.cos(math.radians(30)), math.sin(math.radians(30))
WOOD = {"rotating": "#b5793e", "fixed": "#e3c08d", "frame": "#8a5a32", "plank": "#d9b27c", "loose": "#c48a4a",
        "sub": "#cfae84", "rail": "#9c7650", "disc": "#7d8c99", "magnet": "#444a52", "subsub": "#c9a77c", "box": "#6f4a2c",
        "drawer": "#a77a4f", "blade": "#8f6a46", "tab": "#b08a5e"}


def iso(x, y, z):
    """Seen from the drawer's side, a little above: further back is up the page."""
    return ((x + y) * C, (y - x) * S + z)


def ccw(q):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))
    return q if a > 0 else q[::-1]


def prism(ax, q, z0, z1, colour, lw=0.25):
    """A part as an upright prism: the sides that face the viewer, then its top."""
    q = ccw([tuple(p) for p in q])
    sides, depth = [], []
    for a, b in zip(q, q[1:] + q[:1]):
        nx, ny = b[1] - a[1], -(b[0] - a[0])
        if nx - ny > 1e-9:                       # facing +x or -y: toward the viewer
            sides.append([iso(*a, z0), iso(*b, z0), iso(*b, z1), iso(*a, z1)])
            depth.append((a[1] + b[1]) / 2 - (a[0] + b[0]) / 2)
    sides = [s for _, s in sorted(zip(depth, sides), key=lambda t: -t[0])]
    shade = matplotlib.colors.to_rgb(colour)
    ax.add_collection(PolyCollection(sides, facecolors=[tuple(c * 0.72 for c in shade)], edgecolors="#2b2016", linewidths=lw))
    ax.add_collection(PolyCollection([[iso(*p, z1) for p in q]], facecolors=[colour], edgecolors="#2b2016", linewidths=lw))


def middle(q):
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    return (sum(xs) / len(xs), sum(ys) / len(ys))


def main():
    m = json.load(open(os.path.join(OUT, "stack.json")))
    plan = m["plan"]
    box = plan["box"]
    T, L, M, SS = build.THICKNESS, plan["layer"], plan["mech"], plan["subsub"]
    z_mech = -2 * L - M
    play = 0.3
    bottom = z_mech - SS
    wall_top = bottom - box["under"]
    floor_top = wall_top - box["depth"]
    box_floor = floor_top - box["thick"] - 0.3
    rim = -build.INSET
    shift = lambda q, dx=0.0: [(p[0] + dx, p[1]) for p in q]
    # (layer's name, its thickness for the label, [(part, outline, z0, z1, colour, label or None)])
    layers = [
        ("Rotating pieces", f"5/32 in, 2 tiles on the axles",
         [(f"Rotating piece {n}", q, T, 2 * T, WOOD["rotating"], f"Rotating piece {n}") for n, q in zip("AB", plan["tiles"])]),
        ("Fixed pieces (the deck) and frame", "5/32 in tiles, 1/4 in frame",
         [(f"Fixed piece {t}", q, 0.0, T, WOOD["fixed"], "Fixed pieces, 31, glued down" if k == 0 else None) for k, (t, q) in enumerate(plan["field"])]
         + [(name, q, -build.INSET, build.STICK - build.INSET, WOOD["frame"], "Frame: two long sides, two short ends" if k == 0 else None)
            for k, (name, q, _) in enumerate(build.frame())]),
        ("Plank layer", "1/16 in",
         [(f"Plank {k + 1}", q, -L, 0.0, WOOD["plank"], "Planks, 10, glued" if k == 0 else None) for k, q in enumerate(plan["planks"])]
         + [("Loose plank", plan["plank"], -L, 0.0, WOOD["loose"], "Loose plank: press and slide")]),
        ("Sub floor", "1/16 in, with what is glued to it",
         [("Sub floor", plan["sub"], -2 * L, -L, WOOD["sub"], "Sub floor")]
         + [("Plank tab", plan["tab"], -2 * L, -L, WOOD["tab"], "Plank's tab, in the sub floor's opening")]
         + [(f"Magnet {n}", q, -2 * L, 0.0, WOOD["magnet"], "Magnets, 2, draw the axles home" if n == "A" else None) for n, q in zip("AB", plan["magnets"])]),
        ("Hanging rail", "glued under the sub floor",
         [(f"Hanging rail {k + 1}", low, z_mech + play, -2 * L, WOOD["rail"], "Hanging rail, 2 lengths: rides between the standing rails" if k == 0 else None)
          for k, (low, high) in enumerate(plan["hanging"])]),
        ("Mechanism layer", "1/8 in",
         [(f"Standing rail {k + 1}", low, z_mech, z_mech + M - play, WOOD["rail"], "Standing rails, 2: the dovetail, and the discs' rail" if k == 0 else None)
          for k, (low, high) in enumerate(plan["standing"])]
         + [(f"Stop rail {k + 1}", q, z_mech, z_mech + M - play, WOOD["rail"], "Stop rails, 2" if k == 0 else None) for k, q in enumerate(plan["stops"])]
         + [("Keeper", plan["keeper"], z_mech, z_mech + M - play, WOOD["rail"], "Keeper: holds the plank's foot")]
         + [("Plank foot", plan["foot"], z_mech + play, z_mech + M, WOOD["loose"], "Plank's foot")]
         + [(f"D disc {n}", q, z_mech + play, z_mech + M - play - 0.15, WOOD["disc"], "D discs, 2, on the axles" if n == "A" else None) for n, q in zip("AB", plan["discs"])]),
        ("Sub sub floor", "1/8 in, glued to the box's inner walls",
         [("Sub sub floor", plan["inside"], z_mech - SS, z_mech, WOOD["subsub"], "Sub sub floor: the standing rails are glued to it")]),
        ("Drawer's rail", "glued up into the sub floor",
         [("Drawer rail", plan["blade"], z_mech - SS - plan["drop"], z_mech + M, WOOD["blade"],
           "Drawer's rail: through the sub sub floor's slot into the drawer's notch")]),
        ("Box", "drawer drawn pulled out",
         [("Box floor", box["floor"], box_floor - box["thick"], box_floor, WOOD["box"], "Box floor")]
         + [(f"Box wall, {n}", q, box_floor, rim, WOOD["box"], "Box walls, 3" if n == "back" else None) for n, q in box["walls"].items()]
         + [(f"Box inner wall, {n}", q, box_floor, bottom, WOOD["frame"], "Inner walls, 2: the drawer's channel" if n == "lower" else None) for n, q in box["inner"].items()]
         + [("Box tab", box["tab"], bottom - box["tab_hangs"], bottom, WOOD["tab"], "Tab: stops the drawer")]
         + [("Drawer floor", shift(box["drawer"]["floor"], PULL), floor_top - box["thick"], floor_top, WOOD["drawer"], "Drawer")]
         + [(f"Drawer {n}", shift(box["drawer"][n], PULL), floor_top, floor_top + box["depth"], WOOD["drawer"],
             "Drawer's notched wall: the rail's notch" if n == "notched wall" else None) for n in ("back", "notched wall", "far wall")]
         + [("Drawer front", shift(box["drawer"]["front"], PULL), box_floor - box["thick"], rim, WOOD["box"], "Drawer front: the box's whole face")]),
    ]
    fig, ax = plt.subplots(figsize=(15, 34))
    labels, groups, lifts = [], [], []
    n = len(layers)
    drawn = []
    for k, (name, note, parts) in enumerate(layers):
        lift = (n - 1 - k) * LIFT + (35.0 if k < n - 1 else 0.0)          # the box is tall: more room over it
        lifts.append(lift)
        for part, q, z0, z1, colour, label in parts:
            drawn.append((z0 + lift, -(middle(q)[1] - middle(q)[0]), q, z1 + lift, colour))
            if label:
                c = middle(q)
                labels.append((label, iso(c[0], c[1], z1 + lift)))
        groups.append((name, note, (max(p[3] for p in parts) + min(p[2] for p in parts)) / 2 + lift))
    # the whole picture painted from the bottom up, and back to front within a height: the viewer is above
    for z0, _, q, z1, colour in sorted(drawn, key=lambda d: (round(d[0], 3), d[1])):
        prism(ax, q, z0, z1, colour)
    # the axles, through every layer from the rotating pieces down to the discs
    for c in plan["axles"]:
        top, low = iso(c[0], c[1], 2 * T + lifts[0]), iso(c[0], c[1], z_mech + play + lifts[[g[0] for g in layers].index("Mechanism layer")])
        ax.plot([top[0], low[0]], [top[1], low[1]], ls=(0, (4, 3)), color="#b02a1e", lw=1.4, zorder=5)
    a = plan["axles"][0]
    labels.append(("Axles, 2, 3/16 in steel: tile to disc", iso(a[0], a[1], 2 * T + lifts[0] + 8)))
    ax.autoscale_view()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    right = x1 + 8
    # part labels down the right, in the order they stand, kept apart
    labels.sort(key=lambda t: -t[1][1])
    ys, last = [], None
    for _, (u, v) in labels:
        y = v if last is None else min(v, last - 8.0)
        ys.append(y)
        last = y
    for (text, (u, v)), y in zip(labels, ys):
        ax.annotate(text, xy=(u, v), xytext=(right, y), fontsize=12, va="center",
                    arrowprops=dict(arrowstyle="-", color="#555", lw=0.7, shrinkA=2, shrinkB=0, connectionstyle="arc3"), zorder=6)
        ax.plot([u], [v], "o", ms=3, color="#222", zorder=7)
    # the layers' names down the left
    for name, note, top in groups:
        v = top + 22.0
        ax.text(x0 - 6, v, f"{name}\n{note}", fontsize=14, fontweight="bold", ha="right", va="center", color="#3a2a1a")
    ax.set_xlim(x0 - 95, right + 120)
    ax.set_ylim(min(y0, min(ys)) - 5, y1 + 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("The Missing Piece lid and box, pulled apart: the six layers of the stack, the box and the drawer", fontsize=16, pad=12)
    path = os.path.join(OUT, "stack_exploded.png")
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    print(f"{path}: {len(layers)} groups, {sum(len(p) for _, _, p in layers)} parts, {len(labels)} labels")


if __name__ == "__main__":
    main()
