"""The second tile's axle through a plank that slides with it: no slot in the floor that is seen.

    python3 examples/lid-sizes/ride.py        # after mesh.py and movie.py

The owner, 2026-12-09, after `tslot.py`: the second axle needs only to
turn and to slide along one line, so "if the plank was oriented
differently the slot slide and the plank slide could be parallel and
no T needed"; and, asked which mattered more, planks at 45 degrees or
no slot showing: "Hiding the visible slot".

So the planks run along the line through the two posts (56 degrees to
the frame, not 45), and the second axle goes through a round hole in
one plank and rides with it. That plank is the floor under the tile;
nothing in the floor that is seen is slotted, and the axle's size is
no longer limited by what the tile can hide.

- The plank's leading end butts the next plank, on bare floor. Flush,
  it cannot slide and so the axle cannot: that joint is the lock.
- Pressed there, the end dips below its neighbour, and the plank and
  the tile slide under it together, the way `mesh.py` pushes the tile.
- Come back, the end rises flush and all is held again.
- The plank's other end is between the two tiles. A seam opens there
  as wide as the push; the subfloor is whole under it, so what shows
  is wood 1/16 in down, and the tiles cover most of it (measured
  here).
- The plank lies on the subfloor, which has a slot for the axle (never
  seen: the plank is over it) and a pocket under the neighbour for the
  dipped end. The tile above and the D disc below, both glued to the
  axle, clamp the plank to the subfloor; its end over the pocket is
  its own spring. A keel wider than the plank, as the owner's tab
  was, would need a third layer to run in and is not drawn.
- The D discs and the rails on the box are `tslot.py`'s.

Mine, none of it agreed: where the plank is cut, the pocket, the
sizes. Not designed: whether a 1/16 in plank end springs back, how much the
tile tilts on a dipped plank, how the rails are fixed to the box, the
drawer's lock.

Writes out/ride.gif and out/ride.json.
"""

import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402
from matplotlib.path import Path  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from build import BEZEL, FIELD, FLOOR, GAP, THICKNESS, frame  # noqa: E402
from okmcp import clip_to  # noqa: E402

OUT = os.path.join(HERE, "out")
AXLE = 25.4 * 3 / 16                            # both axles, glued to their tiles
WIDE = 12.0                                     # the planks' width, as movie.py's
TAIL = 22.0                                     # the plank's trailing end, back from the second axle toward the first
JOINT = 21.0                                    # its leading end, the butt joint, past the second axle
PRESS_FROM_END = 5.0                            # where it is pressed, back from that end
POCKET = 9.0                                    # the pocket in the subfloor under the plank's end, back from the joint
SLOT = AXLE + 0.4                               # the axle's slot in the subfloor, under the plank
LAYER = FLOOR / 2                               # the floor's two layers, planks over a subfloor
DISC, RAIL, STOP, FLAT_CLEAR = 11.0, 10.0, 6.0, 0.4   # the D discs and the rails, as tslot.py's
MS = 70


def rot(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.asarray(pts, float) @ np.array([[c, s], [-s, c]])


def main():
    scene = json.load(open(os.path.join(OUT, "mesh_scene.json")))
    solve = json.load(open(os.path.join(OUT, "solve.json")))
    tile = np.array(scene["tile"])
    a, b, u = np.array(scene["a"]), np.array(scene["b"]), np.array(scene["u"])
    turn, at_a, at_b, travel = scene["turn"], np.array(scene["at_a"]), np.array(scene["at_b"]), scene["travel"]
    along = rot(u[None], turn)[0]
    perp = np.array([-along[1], along[0]])
    apart = float(np.hypot(*(at_b - at_a)))
    assert abs(float(np.dot(at_b - at_a, along)) - apart) < 1e-6, "the push is not along the line through the posts"
    lo, hi, w0, w1 = -GAP - BEZEL, FIELD + GAP + BEZEL, -GAP, FIELD + GAP
    window = [(w0, w0), (w1, w0), (w1, w1), (w0, w1)]
    # Along the planks: s from the second axle's home, away from the first; t across.
    xy = lambda t, s: at_b + along * s + perp * t
    quad = lambda ta, tb, sa, sb: np.array([xy(ta, sa), xy(ta, sb), xy(tb, sb), xy(tb, sa)])
    cut = lambda q: np.array(clip_to([tuple(p) for p in q], window))
    out_tiles = set(solve["out"])
    movers = [f["tile"] for f in scene["field"] if any(Path(np.array(f["outline"])).contains_point(p) for p in (at_a, at_b))]
    field = [(f["tile"] in out_tiles, np.array(f["outline"])) for f in scene["field"] if f["tile"] not in movers]
    bare = lambda pts: np.any([Path(o).contains_points(pts) for is_out, o in field if is_out], axis=0)
    glued = lambda pts: np.any([Path(o).contains_points(pts) for is_out, o in field if not is_out], axis=0)
    press = xy(0.0, JOINT - PRESS_FROM_END)
    across = np.linspace(-WIDE / 2 + 0.3, WIDE / 2 - 0.3, 12)
    assert bare(np.array([xy(t, s) for t in across[2:-2] for s in (JOINT - PRESS_FROM_END, JOINT - 1.0)])).all(), "the plank is not pressed on bare floor"
    assert TAIL < apart - AXLE / 2 - 1.0
    assert JOINT - POCKET - (travel + SLOT / 2) > 4.0, "no subfloor left between the axle's slot and the pocket"
    plank_angle = math.degrees(math.atan2(-along[1], along[0]))

    st, notes = scene["states"], scene["notes"]
    first = lambda text: next(i for i, n in enumerate(notes) if text in n)
    i_not, i_in, i_meshed = first("not quite"), first("Floor held down"), first("Meshed")
    push = max(q[2] for q in st)

    def poses(ta, tb, sp):
        post_b = at_b + along * sp
        return rot(tile - a, ta + turn) + at_a, rot(rot(tile, scene["dt"]) + np.array(scene["rel"]) - b, tb + turn) + post_b, post_b
    # The seam at the plank's trailing end: how much of it the two tiles and the glued ones cover, over the solve.
    seen = []
    for q in st:
        if q[2] > 0.05:
            A, B, _ = poses(*q)
            pts = np.array([xy(t, s) for t in across for s in np.linspace(-TAIL + 0.05, -TAIL + q[2] - 0.05, 6)])
            seen.append(float((Path(A).contains_points(pts) | Path(B).contains_points(pts) | glued(pts)).mean()))

    # The D discs and the rails, as tslot.py's.
    rail_y = (at_a[1] + at_b[1]) / 2
    reach = at_a[1] - rail_y - RAIL / 2
    flat = reach - FLAT_CLEAR
    half = math.degrees(math.acos(flat / DISC))
    ring = np.radians(np.linspace(half, 360 - half, 60))
    dee = DISC * np.column_stack([np.cos(ring), np.sin(ring)])
    mesh_a, mesh_b = st[i_meshed][0], st[i_meshed][1]
    wrap = lambda v: abs((v + 180) % 360 - 180)
    bulge = lambda off: DISC if off > half else DISC * math.cos(math.radians(half - off))
    away = -along[1]
    wall = at_b[1] - DISC - FLAT_CLEAR
    slides = lambda ta, tb, sp: bulge(wrap(ta - mesh_a)) <= reach and bulge(wrap(tb - mesh_b)) <= reach + away * sp and away * sp <= FLAT_CLEAR
    assert DISC - reach - away * travel > 1.0 and away * travel < STOP - 2.0
    could = [i for i, q in enumerate(st) if slides(*q)]

    # The states: (degrees, degrees, mm pushed, 0..1 pressed, note)
    states = []
    for i in range(0, i_not):
        states.append((*st[i], 0.0, notes[i] if i > 40 else "The second tile's axle goes through a plank of the floor, and the plank cannot slide. " + notes[i]))

    def hold(count, note, pressed=None):
        q = states[-1]
        for f in range(count):
            t = (f + 1) / count
            states.append((q[0], q[1], q[2], q[3] if pressed is None else pressed[0] + (pressed[1] - pressed[0]) * t, note))
    hold(14, "...but not quite: they touch, a little short of meshing")
    hold(12, "Press the end of the tile's plank, where it butts the next one: it dips below its neighbour", pressed=(0.0, 1.0))
    peak = max(range(i_in, i_meshed), key=lambda i: st[i][2])
    for i in range(i_in, i_meshed):
        states.append((*st[i], 1.0, f"Now the plank slides under its neighbour, and the tile with it: push it {push:.1f} mm away, turn both in, and let it come back"))
        if i == peak:
            hold(16, "Nothing in the floor is slotted: the tile rides on its own piece of floor. A seam opens behind the plank, between the tiles")
    hold(12, "Meshed and home: the plank's end comes up flush with its neighbour, and that butt joint is the lock", pressed=(1.0, 0.0))
    hold(16, "Meshed and held: the plank cannot slide, the tiles cannot turn, and on the box both discs have their flats to the rail")
    n_solved = len(states)
    frames = []
    PT = 0.245 * 17.5 * 72 / (hi + 26 - lo + 10)
    DIP = LAYER + 0.3
    rows = range(-8, 9)

    def draw(state, shift=0.0, pull=0.0):
        ta, tb, sp, pressed, note = state
        fig = plt.figure(figsize=(17.5, 6.0), dpi=76)
        free = slides(ta, tb, sp)
        move = np.array([-shift, 0.0])
        A, B, post_b = poses(ta, tb, sp)
        go = along * sp
        plank = quad(-WIDE / 2 + 0.15, WIDE / 2 - 0.15, -TAIL + sp, JOINT + sp)
        for col, title in enumerate(("What is seen", "Under the planks: the subfloor", "On the box: the discs and the rails")):
            ax = fig.add_axes([0.003 + 0.245 * col, 0.14, 0.245, 0.80])
            ax.set_xlim(lo - 10, hi + 26)
            ax.set_ylim(lo - 8, hi + 8)
            ax.set_aspect("equal")
            ax.axis("off")
            ax.text((lo + hi) / 2, hi + 3.5, title, ha="center", fontsize=10.5, color="#333")
            if shift or pull:
                ax.fill([hi - 14 + pull, hi + pull, hi + pull, hi - 14 + pull], [lo + 5, lo + 5, hi - 5, hi - 5], color="#8a5a34", ec="#3a2414", lw=0.8, zorder=0)
                ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#5a3c22", ec="#2a1a0c", lw=0.8, zorder=1)
            box = plt.Rectangle((w0 + move[0], w0), w1 - w0, w1 - w0, transform=ax.transData)
            ax.fill(*(np.array([[lo, lo], [hi, lo], [hi, hi], [lo, hi]]) + move).T, color="#c9b388" if col == 0 else "#f3efe6", zorder=2)
            if col == 2:
                for y0, y1 in ((rail_y - RAIL / 2, rail_y + RAIL / 2), (wall - STOP, wall)):
                    ax.fill([lo + 3, hi - 3, hi - 3, lo + 3], [y0, y0, y1, y1], color="#8a5a34", ec="#3a2414", lw=0.9, zorder=4)
                ax.add_patch(Circle(at_a, DISC + 0.4, color="#f3efe6", zorder=4.1))
                e = np.array([at_b, at_b + along * travel])
                ax.plot(e[:, 0], e[:, 1], color="#f3efe6", lw=(2 * DISC + 0.8) * PT, solid_capstyle="round", zorder=4.1)
                for post, turned, face in ((at_a, ta - mesh_a, -90), (post_b, tb - mesh_b, 90)):
                    ax.fill(*(rot(dee, face + turned) + post + move).T, color="#8fc08a" if free else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
                ax.text((lo + hi) / 2, lo - 5.5, "the top can slide" if free else "the top is held", ha="center", fontsize=10, color="#2f6b2a" if free else "#a03a2a")
            else:
                # Every row of planks, with its butt joints; the tile's own row has the one plank that slides.
                for k in rows:
                    ta_, tb_ = (k - 0.5) * WIDE, (k + 0.5) * WIDE
                    if col == 0 and k != 0:
                        q = cut(quad(ta_ + 0.15, tb_ - 0.15, -200, 200))
                        if len(q) > 2:
                            ax.fill(*(q + move).T, color="#d9c39a", zorder=2.05)
                    if col == 1:
                        e = np.array([xy(ta_, -200), xy(ta_, 200)]) + move
                        ax.plot(e[:, 0], e[:, 1], color="#ddd6c6", lw=0.6, zorder=2.1)[0].set_clip_path(box)
                    if k != 0:
                        for c in np.arange(-110 + (k * 17) % 45, 200, 45.0):
                            e = np.array([xy(ta_, c), xy(tb_, c)]) + move
                            ax.plot(e[:, 0], e[:, 1], color="#a58a5c" if col == 0 else "#ddd6c6", lw=0.7, zorder=2.2)[0].set_clip_path(box)
                before, after = cut(quad(-WIDE / 2 + 0.15, WIDE / 2 - 0.15, -200, -TAIL - 0.15)), cut(quad(-WIDE / 2 + 0.15, WIDE / 2 - 0.15, JOINT + 0.15, 200))
                if col == 0:
                    ax.fill(*(before + move).T, color="#d9c39a", zorder=2.05)
                    ax.fill(*(cut(plank) + move).T, color="#d9c39a" if pressed < 0.05 and sp < 0.05 else "#b79a66", ec="#6b5230", lw=0.7, zorder=2.2)
                    ax.fill(*(after + move).T, color="#d9c39a", ec="#6b5230", lw=0.7, zorder=2.4)
                    if pressed > 0.05:
                        ax.add_patch(Circle(press + go + move, 2.6, color="#3a2414", alpha=0.35 * pressed, zorder=2.5))
                else:
                    pocket = quad(-WIDE / 2 - 0.3, WIDE / 2 + 0.3, JOINT - POCKET, JOINT + travel + 0.6)
                    ax.fill(*(pocket + move).T, color="#9fc3d8", ec="#35556e", lw=0.8, zorder=2.3)
                    e = np.array([at_b, at_b + along * travel]) + move
                    ax.plot(e[:, 0], e[:, 1], color="#5f93b3", lw=SLOT * PT, solid_capstyle="round", zorder=2.8)
                    ax.fill(*(cut(plank) + move).T, color="#e7d3a4", ec="#6b5230", lw=0.9, alpha=0.6, zorder=2.6)
                    ax.fill(*(after + move).T, color="#efe3c4", ec="#a08a5a", lw=0.7, alpha=0.7, zorder=2.7)
            for is_out, o in field:
                if col == 0 and not is_out:
                    ax.fill(*(o + move).T, color="#ecd9b4", ec="#8a6a40", lw=0.4, zorder=3)
                elif col == 1:
                    ax.plot(*(np.vstack([o, o[:1]]) + move).T, color="#cfc8ba", lw=0.4, zorder=3)
            for _, pts, _ in frame():
                ax.fill(*(np.array(pts) + move).T, color="#6b3f22" if col == 0 else "#e2d8c6", ec="#3a2414" if col == 0 else "#b5aa94", lw=0.6, zorder=8)
            for pts, post, colour in ((A, at_a, "#b5622f"), (B, post_b, "#e6c98f")):
                if col == 0:
                    ax.fill(*(pts + move).T, color=colour, ec="#3a1e08", lw=1.0, alpha=0.95, zorder=9)
                else:
                    ax.plot(*(np.vstack([pts, pts[:1]]) + move).T, color="#8a6a40", lw=0.8, ls=(0, (3, 2)), zorder=9)
                ax.add_patch(Circle(post + move, AXLE / 2, color="#3a2414", zorder=10))
        # A section along the plank, through both axles, heights drawn three times over.
        sx = fig.add_axes([0.75, 0.30, 0.245, 0.50])
        Z = 3.0
        sx.set_xlim(-apart - 9, JOINT + 13)
        sx.set_ylim(-(FLOOR + 4.5) * Z, (THICKNESS + 3.0) * Z)
        sx.axis("off")
        sx.set_title("Cut along the plank (heights three times over)", fontsize=10, color="#333")
        rect = lambda s0, s1, z0, z1, **kw: sx.fill([s0, s1, s1, s0], [z0 * Z, z0 * Z, z1 * Z, z1 * Z], **kw)
        dip = DIP * pressed
        rect(-apart - 9, -SLOT / 2, -FLOOR, -LAYER, color="#d8c7a0", ec="#8a7a55", lw=0.6)                          # the subfloor, with the axle's slot and the pocket under the neighbour
        rect(travel + SLOT / 2, JOINT - POCKET, -FLOOR, -LAYER, color="#d8c7a0", ec="#8a7a55", lw=0.6)
        rect(JOINT + travel + 0.6, JOINT + 13, -FLOOR, -LAYER, color="#d8c7a0", ec="#8a7a55", lw=0.6)
        rect(-apart - 9, -TAIL - 0.15, -LAYER, 0, color="#d9c39a", ec="#6b5230", lw=0.6)                           # the floor before the plank, and its neighbour after
        rect(JOINT + 0.15, JOINT + 13, -LAYER, 0, color="#d9c39a", ec="#6b5230", lw=0.6)
        hinge = JOINT - POCKET
        for s0, s1 in ((-TAIL + sp, hinge),):
            rect(s0, s1, -LAYER, 0, color="#b79a66" if pressed > 0.05 else "#d9c39a", ec="#6b5230", lw=0.6)
        sx.fill([hinge, JOINT + sp, JOINT + sp, hinge], [0, -dip * Z, (-dip - LAYER) * Z, -LAYER * Z], color="#b79a66" if pressed > 0.05 else "#d9c39a", ec="#6b5230", lw=0.6, zorder=1.5)
        for s0, label, colour in ((-apart, "first", "#b5622f"), (sp, "second", "#e6c98f")):
            rect(s0 - 6.3, s0 + 6.3, 0.25, 0.25 + THICKNESS, color=colour, ec="#3a1e08", lw=0.8, zorder=4)
            rect(s0 - AXLE / 2, s0 + AXLE / 2, -FLOOR - 2.6, 0.25 + THICKNESS, color="#3a2414", zorder=5)
            rect(s0 - DISC, s0 + DISC * 0.55, -FLOOR - 2.6, -FLOOR - 0.3, color="#8fc08a" if free else "#d98a7a", ec="#2f2f2f", lw=0.8, zorder=4)
            sx.text(s0, (THICKNESS + 1.2) * Z, f"{label} tile", ha="center", fontsize=8, color="#444")
        if pressed > 0.05:
            sx.annotate("", xy=(JOINT - PRESS_FROM_END + sp, 0.3 * Z), xytext=(JOINT - PRESS_FROM_END + sp, 3.2 * Z), arrowprops=dict(arrowstyle="-|>", color="#3a2414", lw=1.4))
        sx.text(JOINT + 6.5, 0.7 * Z, "neighbour", ha="center", fontsize=7.5, color="#444")
        fig.text(0.872, 0.235, "grey in the second panel: cut out of the subfloor (the axle's slot, the pocket)", ha="center", fontsize=7.5, color="#444")
        fig.text(0.872, 0.20, f"both axles {AXLE:.2f} mm (3/16 in), each through a round hole", ha="center", fontsize=7.5, color="#444")
        fig.text(0.5, 0.075, note, ha="center", va="center", fontsize=11.5, color="#222")
        fig.text(0.5, 0.03, f"plank and axle {sp:.2f} mm from home", ha="center", va="center", fontsize=8.5, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").quantize(56, dither=Image.Dither.NONE))
        plt.close(fig)
    for q in states:
        draw(q)
    last = states[-1]
    for t in range(1, 11):
        draw((*last[:4], "Both flats face the rail, so the top slides (the drawer's lock is not designed)"), shift=6.0 * t / 10)
    for t in range(1, 13):
        draw((*last[:4], "...and the drawer comes out"), shift=6.0, pull=22.0 * t / 12)
    for _ in range(10):
        frames.append(frames[-1])
    for t in range(11, -1, -1):
        draw((*last[:4], "To reset: the drawer in, the top back..."), shift=6.0, pull=22.0 * t / 12)
    for t in range(9, -1, -1):
        draw((*last[:4], "To reset: the drawer in, the top back..."), shift=6.0 * t / 10)
    for t in range(1, 9):
        draw((*last[:3], t / 8, "...press the plank's end..."))
    for i in range(i_meshed - 1, i_in - 1, -2):
        draw((*st[i], 1.0, "...slide the tile away on its plank, turn both out, let it back..."))
    for t in range(7, -1, -1):
        draw((*st[i_in], t / 8, "...and the plank's end comes up. The tiles turn freely again"))
    for i in range(i_not - 1, i_not - 40, -3):
        draw((*st[i], 0.0, "...and the plank's end comes up. The tiles turn freely again"))
    for _ in range(12):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "ride.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    numbers = {"axle": AXLE, "wide": WIDE, "plank_angle": plank_angle, "plank": [-TAIL, JOINT], "plank_long": TAIL + JOINT, "axles_apart": apart, "travel": travel, "push": push,
               "pressed_at": [float(v) for v in press], "pressed_on_bare": True, "floor_slots": 0, "seam_covered": [min(seen), sum(seen) / len(seen)],
               "subfloor_slot": travel + SLOT, "pocket": POCKET + travel, "between": JOINT - POCKET - travel - SLOT / 2, "dip": DIP, "layer": LAYER, "disc": DISC, "rail": RAIL, "stop": STOP, "flat": flat,
               "could_slide": [could[0], could[-1], len(could)], "meshed_from": i_meshed, "states": len(st), "solved_at": n_solved, "frames": len(frames), "ms": MS}
    with open(os.path.join(OUT, "ride.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"planks at {plank_angle:.0f}\N{DEGREE SIGN} to the frame; the plank {TAIL + JOINT:g} mm long, pressed {PRESS_FROM_END:g} from its end on bare floor")
    print(f"the seam behind it: {min(seen):.0%} covered at worst, {sum(seen) / len(seen):.0%} on average over the solve; {len(frames)} frames")


if __name__ == "__main__":
    main()
