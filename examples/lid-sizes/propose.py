"""Springs or magnets for each job on the two-lock box, and the plank's latch and the drawer's lock, proposed.

    python3 examples/lid-sizes/propose.py

The owner, 2026-12-09, after `bolt.py`: "Do some research on springs vs
rare earth magnets and propose a design. Likewise do the plank latch
and the drawer while you are at it." The reading is in MECHANISMS.md;
this script holds the numbers the proposal leans on, so that a change
of size shows up in them:

- the pull of a small neodymium cylinder on steel and on a like
  magnet, by gap, from the charge model (two discs of pole on each
  magnet, summed); catalogue figures run a quarter under it up close,
  so read it as an upper bound;
- a stock stainless extension spring between the axles, for the same
  job;
- the loose plank as a leaf spring: how long it must be free for its
  end to dip under the neighbour without overstressing 1/16 in
  veneer, and how hard the press is;
- the drawer's lock: a tongue under the top in an L-shaped groove in
  the drawer, and a spring behind the drawer to push it out.

Nothing here is made or tested. Writes out/proposal.json and
out/proposal.png (the plank in section, the drawer in plan).
"""

import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import BEZEL, FIELD, FLOOR, GAP  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
BR = 1.32                                       # tesla, grade N42
STEEL_ROD = 0.5                                 # a 3/16 in steel axle side-on takes about half what a thick plate would: a guess, to be measured
WEB = 0.5                                       # wood left between a magnet's face and the axle at home
HALF = 1.75                                     # each tile's slot, as bolt.py's
PUSH = 3.125                                    # what the mesh needs, both tiles together
SPRING = (0.36, 0.175, 3.0)                     # a stock 302 stainless extension spring, 0.094 in across of 0.012 in wire: tension wound in (N), rate (N/mm), and what it would be stretched at home (mm)
E_WOOD = 10000.0                                # N/mm2 along the grain: cherry about this, maple and oak a little stiffer
SAFE = 30.0                                     # N/mm2: a bending stress a thin strip should take many times over, a third of what breaks it
LAYER = FLOOR / 2
WIDE = 12.0                                     # the planks
DIP = LAYER + 0.3                               # how far the plank's end goes down to pass under its neighbour
LEAF = 45.0                                     # the plank's free length, from the tab that holds it down to where it is pressed
BOLT = 5.0                                      # the plank's slide, as bolt.py's
SLIDE, PULL = 6.0, 34.0                         # the top's slide and the drawer's travel, as movie.py's
TONGUE = (6.0, 5.0)                             # the tongue under the top: along the top's slide, and across it (what the drawer pulls against)
POP = (0.1, 12.0, 10.0)                         # the spring behind the drawer: rate (N/mm), compressed when shut (mm), and how far it pushes the drawer (mm)


def discs(radius, n=12):
    pts, w = [], []
    for r in np.sqrt((np.arange(n) + 0.5) / n):
        m = max(6, int(2 * math.pi * r * n))
        th = (np.arange(m) + 0.37) / m * 2 * math.pi
        pts.append(np.column_stack([radius * r * np.cos(th), radius * r * np.sin(th)]))
        w.append(np.full(m, math.pi * radius * radius / n / m))
    return np.vstack(pts), np.concatenate(w)


def pull(radius, long, gap):
    """Newtons between two like cylinders on one axis, unlike poles facing, `gap` mm apart."""
    p, w = discs(radius)
    d2 = ((p[:, None, :] - p[None, :, :]) ** 2).sum(2)
    ww = w[:, None] * w[None, :]
    face = lambda z: float((ww * z / (d2 + z * z) ** 1.5).sum())
    return BR * BR / (4 * math.pi * 4e-7 * math.pi) * 1e-6 * (face(gap) - 2 * face(gap + long) + face(gap + 2 * long))


def on_steel(radius, long, gap):
    """On a thick steel plate: the magnet and its image, twice the gap apart."""
    return pull(radius, long, 2 * gap)


def main():
    sizes = {"1/8 x 1/8": (IN / 16, IN / 8), "1/8 x 1/4": (IN / 16, IN / 4), "1/4 x 1/8": (IN / 8, IN / 8)}
    gaps = [0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 11.0]
    table = {name: {"steel": [on_steel(r, l, g) for g in gaps], "magnet": [pull(r, l, g) for g in gaps]} for name, (r, l) in sizes.items()}
    # The tiles: a 1/8 x 1/4 in magnet in the floor at the home end of each slot, drawing a steel axle home.
    r, l = sizes["1/8 x 1/4"]
    home, far = STEEL_ROD * on_steel(r, l, WEB), STEEL_ROD * on_steel(r, l, WEB + PUSH / 2)
    spring_home, spring_far = SPRING[0] + SPRING[1] * SPRING[2], SPRING[0] + SPRING[1] * (SPRING[2] + PUSH)
    # The plank as a leaf: fixed at the tab, pressed LEAF away, its end DIP down.
    inertia = WIDE * LAYER ** 3 / 12
    stress = 3 * E_WOOD * LAYER * DIP / (2 * LEAF * LEAF)
    press = 3 * E_WOOD * inertia * DIP / LEAF ** 3
    shortest = math.sqrt(3 * E_WOOD * LAYER * DIP / (2 * SAFE))
    assert stress < SAFE and LEAF > shortest
    # The drawer.
    shut, popped = POP[0] * POP[1], POP[0] * (POP[1] - POP[2])
    rub = 0.3 * shut                                                         # what the spring adds to the top's slide, wood on wood
    r4, l4 = sizes["1/4 x 1/8"]
    magnet_pop = [pull(r4, l4, 1.0), pull(r4, l4, 1.0 + POP[2])]
    numbers = {"gaps": gaps, "pull": table, "steel_rod": STEEL_ROD, "web": WEB,
               "tiles_magnet": [home, far], "tiles_spring": [spring_home, spring_far],
               "leaf": LEAF, "dip": DIP, "layer": LAYER, "leaf_stress": stress, "safe": SAFE, "leaf_press": press, "leaf_shortest": shortest, "e_wood": E_WOOD,
               "bolt": BOLT, "slide": SLIDE, "pull_out": PULL, "tongue": list(TONGUE), "groove": [TONGUE[0] + SLIDE + 0.5, PULL + TONGUE[1] + 0.5],
               "pop_spring": [shut, popped], "pop_travel": POP[2], "pop_rub": rub, "pop_magnet": magnet_pop}
    with open(os.path.join(OUT, "proposal.json"), "w") as f:
        json.dump(numbers, f, indent=1)

    fig = plt.figure(figsize=(13.0, 7.4), dpi=110)
    # The plank in section, heights four times over.
    ax = fig.add_axes([0.04, 0.61, 0.92, 0.34])
    Z = 4.0
    tail, joint = -LEAF - 16.0, 5.0
    ax.set_xlim(tail - 10, joint + 22)
    ax.set_ylim(-(FLOOR + 3.0) * Z, 7.0 * Z)
    ax.axis("off")
    ax.set_title("The loose plank, cut along its length (heights four times over): pressed 5 mm from its butted end, it bends as a leaf and passes under its neighbour", fontsize=10.5, color="#222", loc="left")
    box = lambda s0, s1, z0, z1, **kw: ax.fill([s0, s1, s1, s0], [z0 * Z, z0 * Z, z1 * Z, z1 * Z], **kw)
    wood, edge = "#d9c39a", "#6b5230"
    box(tail - 10, tail - 0.2, -LAYER, 0, color=wood, ec=edge, lw=0.7)
    box(joint + 0.2, joint + 22, -LAYER, 0, color=wood, ec=edge, lw=0.7)
    box(tail - 10, -LEAF + 12.0, -FLOOR, -LAYER, color="#cdb98f", ec="#8a7a55", lw=0.7)
    box(joint + BOLT + 0.8, joint + 22, -FLOOR, -LAYER, color="#cdb98f", ec="#8a7a55", lw=0.7)
    xs = np.linspace(-LEAF, 0, 40)
    bend = lambda x, k: -k * DIP * (3 * (x + LEAF) ** 2 * LEAF - (x + LEAF) ** 3) / (2 * LEAF ** 3)
    for k, colour, shift in ((0.0, wood, 0.0), (1.0, "#b79a66", 0.0)):
        top = [bend(x, k) for x in xs] + [bend(0, k) + k * -DIP * 1.5 * (joint / LEAF)]
        run = list(xs) + [joint]
        ax.fill([tail] + run + run[::-1] + [tail], [0] + [t * Z for t in top] + [(t - LAYER) * Z for t in top[::-1]] + [-LAYER * Z], color=colour, ec=edge, lw=0.7, alpha=0.95 if k else 0.45, zorder=3 if k else 2)
    box(-LEAF - 8.0, -LEAF, -FLOOR, -LAYER, color="#8fc08a", ec="#2f6b2a", lw=0.8, zorder=4)
    box(-LEAF - 6.5, -LEAF - 1.5, -FLOOR - 2.6, -FLOOR, color="#8fc08a", ec="#2f6b2a", lw=0.8, zorder=4)
    box(-LEAF - 14.5, -LEAF - 6.8, -FLOOR - 2.6, -FLOOR - 0.2, color="#8a5a34", ec="#3a2414", lw=0.8)
    ax.annotate("", xy=(0, 0.4 * Z), xytext=(0, 4.2 * Z), arrowprops=dict(arrowstyle="-|>", color="#3a2414", lw=1.6))
    ax.text(0, 4.6 * Z, f"press, about {press:.1f} N", ha="center", fontsize=9, color="#3a2414")
    ax.annotate("", xy=(-LEAF, 2.2 * Z), xytext=(0, 2.2 * Z), arrowprops=dict(arrowstyle="<->", color="#555", lw=0.9))
    ax.text(-LEAF / 2, 2.6 * Z, f"{LEAF:g} mm free over a window in the subfloor: {stress:.0f} N/mm² in the veneer at the tab", ha="center", fontsize=9, color="#444")
    ax.text(-LEAF + 1.5, -(FLOOR + 1.3) * Z, "tab, wider than the plank, under its neighbours;\nits foot stands against the keeper on the box", ha="left", va="center", fontsize=8.5, color="#2f6b2a")
    ax.text(joint + 11, 0.8 * Z, "neighbour", ha="center", fontsize=8.5, color="#444")
    ax.text(joint + 3.5, -(FLOOR + 1.2) * Z, f"down {DIP:.1f} mm,\nthen {BOLT:g} mm under", ha="center", va="top", fontsize=8.5, color="#444")
    # The drawer in plan, three times.
    lo, hi = -GAP - BEZEL, FIELD + GAP + BEZEL
    wall = 5.0
    for k, (title, slid, out) in enumerate((("Shut: the tongue is in the short leg,\nand the drawer cannot move", 0.0, 0.0), (f"The top slid {SLIDE:g} mm: the tongue is at the corner,\nand the spring pushes the drawer {POP[2]:g} mm out", 1.0, POP[2]), ("Drawn out: the tongue in the long leg\nkeeps the top from sliding back", 1.0, PULL))):
        ax = fig.add_axes([0.03 + 0.325 * k, 0.02, 0.30, 0.46])
        ax.set_xlim(lo - 12, hi + 6)
        ax.set_ylim(lo - PULL - 6, hi + 16)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text((lo + hi) / 2, hi + 3.0, title, ha="center", va="bottom", fontsize=9, color="#222")
        ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#f3efe6", ec="#3a2414", lw=1.2)
        ty = -out
        x0, x1, y0, y1 = lo + wall + 0.6, hi - wall - 0.6, lo, hi - wall - POP[1] - 1.0
        ax.fill([x0, x1, x1, x0], [y0 + ty, y0 + ty, y1 + ty, y1 + ty], color="#e7d3a4", ec="#6b5230", lw=1.0)
        ax.fill([x0 + wall, x1 - wall, x1 - wall, x0 + wall], [y0 + wall + ty, y0 + wall + ty, y1 - wall + ty, y1 - wall + ty], color="#f8f2e2", ec="#6b5230", lw=0.6)
        # The groove in the top of the drawer's right-hand wall: a short leg along the top's slide, a long one along the drawer's.
        gx, gy = x0 + wall / 2, y0 + 14.0
        short, long_ = TONGUE[0] + SLIDE + 0.5, PULL + TONGUE[1] + 0.5
        ax.fill([x0, x0 + wall + 10, x0 + wall + 10, x0], [gy - 6 + ty, gy - 6 + ty, gy + 6 + ty, gy + 6 + ty], color="#e7d3a4", ec="#6b5230", lw=0.8)
        cx = gx + SLIDE                                                        # the tongue at home, at the short leg's closed end
        ax.fill([cx - short + TONGUE[0] / 2, cx + TONGUE[0] / 2 + 0.3, cx + TONGUE[0] / 2 + 0.3, cx - short + TONGUE[0] / 2], [gy - TONGUE[1] / 2 - 0.3 + ty, gy - TONGUE[1] / 2 - 0.3 + ty, gy + TONGUE[1] / 2 + 0.3 + ty, gy + TONGUE[1] / 2 + 0.3 + ty], color="#9fc3d8", ec="#35556e", lw=0.7)
        lx = cx - SLIDE
        ax.fill([lx - TONGUE[0] / 2 - 0.3, lx + TONGUE[0] / 2 + 0.3, lx + TONGUE[0] / 2 + 0.3, lx - TONGUE[0] / 2 - 0.3], [gy - TONGUE[1] / 2 - 0.3 + ty, gy - TONGUE[1] / 2 - 0.3 + ty, gy - TONGUE[1] / 2 + long_ + ty, gy - TONGUE[1] / 2 + long_ + ty], color="#9fc3d8", ec="#35556e", lw=0.7)
        tx = cx - SLIDE * slid
        ax.fill([tx - TONGUE[0] / 2, tx + TONGUE[0] / 2, tx + TONGUE[0] / 2, tx - TONGUE[0] / 2], [gy - TONGUE[1] / 2, gy - TONGUE[1] / 2, gy + TONGUE[1] / 2, gy + TONGUE[1] / 2], color="#8fc08a" if slid else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=5)
        # The spring behind the drawer.
        sy0, sy1 = y1 + ty, hi - wall
        zig = np.linspace(sy0, sy1, 14)
        ax.plot([(lo + hi) / 2 + (2.5 if i % 2 else -2.5) for i in range(14)], zig, color="#8a2f2f", lw=1.3)
        ax.fill([lo, hi, hi, lo], [hi - wall, hi - wall, hi, hi], color="#8a5a34", ec="#3a2414", lw=0.8)
        for xa, xb in ((lo, lo + wall), (hi - wall, hi)):
            ax.fill([xa, xb, xb, xa], [lo, lo, hi, hi], color="#8a5a34", ec="#3a2414", lw=0.8)
        ax.text((lo + hi) / 2, lo - PULL - 4.0, "the side the drawer comes out of", ha="center", fontsize=8, color="#666")
    fig.text(0.04, 0.545, "The drawer from above, the top taken off. Blue: the L-shaped groove in the drawer. Red or green: the tongue under the top. It leaves by a side square to the top's slide.", ha="left", fontsize=10, color="#222")
    fig.savefig(os.path.join(OUT, "proposal.png"))
    print("gap mm      " + "  ".join(f"{g:5g}" for g in gaps))
    for name, row in table.items():
        for kind in ("steel", "magnet"):
            print(f"{name:9s} on {kind:6s} " + "  ".join(f"{v:5.2f}" for v in row[kind]))
    print(f"tiles: magnet on a steel axle {home:.2f} N at home, {far:.2f} N pushed out; spring {spring_home:.2f} N at home, {spring_far:.2f} N pushed out")
    print(f"plank: {LEAF:g} mm free, {stress:.0f} N/mm2 (safe {SAFE:g}, shortest {shortest:.0f} mm), press {press:.1f} N")
    print(f"drawer: spring {shut:.1f} N shut, {popped:.1f} N after {POP[2]:g} mm, adds {rub:.2f} N to the top's slide; a 1/4 x 1/8 magnet pair {magnet_pop[0]:.1f} N shut, {magnet_pop[1]:.2f} N after")


if __name__ == "__main__":
    main()
