"""The owner's simpler mechanism, animated: a T slot under the floor frees the axle.

    python3 examples/lid-sizes/tslot.py       # after mesh.py and movie.py

The owner, 2026-12-09, on finding `mech.py`'s crank and discs
complicated: "An axle going through two orthogonal slots is fixed. If
one slot is a T then sliding that slot to align the top of its T with
the other slot makes to parallel slots so the axle can now slide".
Then: the T is in a tab glued under the plank, wider than the plank,
so it also holds the plank in the floor; and the plank's other end
butts the next plank, "and that is where one presses to allow it to
slide under its neighbor".

So, on `mesh.py`'s way round (the tiles rest at the meshing distance,
the second is pushed away to make room, both are turned in and it
comes back):

- The floor has a slot along the axle's travel. The tab's T has its
  stem along the plank, which lies nearly square to that travel. With
  the axle in the stem it cannot move.
- Press the plank's end where it butts its neighbour, and slide it
  STEM under the neighbour. The T's bar is then in line with the
  floor's slot and the axle is free: the hand moves the tile.
- The plank cannot slide back until the axle is at the stem again, so
  it stays slid while the tile is away. Slid back, its end comes up
  flush, and that butt joint is the latch.

The plank frees the axle and does not drive it: no crank, no carrier,
no spring on the axle, no discs. The states are `mesh.py`'s own.

Mine, to draw it, none of it agreed: the stem's length, the tab's
size, where along its row the plank is cut (pressed where the floor is
bare, its other end under glued tiles so the gap the slide leaves is
hidden). Checked here: that the press is on bare floor and the gap is
covered, and that the bar is as long as the push. Not designed: the
pockets in the subfloor for the tab and under the neighbour, how far
the end dips and whether the wood takes a set held there, the top's
slide knowing the tiles are meshed, the drawer's lock.

Writes out/tslot.gif and out/tslot.json.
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
from build import BEZEL, FIELD, GAP, frame  # noqa: E402
from okmcp import clip_to  # noqa: E402

OUT = os.path.join(HERE, "out")
STEM = 4.0                                      # the T's stem, and so how far the plank slides: the axle's 1/8 in and a little
BAR_BACK = 1.5                                  # the T's bar past the stem on the side the axle does not go: what makes it a T and not an L
SLOT = 3.6                                      # the slots' width, for a 1/8 in axle
TAB = (3.0, 13.0, 8.0, 9.0)                     # the tab past the plank's far edge and past its near one, and before and after the axle along the plank, mm
PRESS_FROM_END = 5.0                            # where the plank is pressed, back from its butted end
WIDE = 12.0                                     # the planks' width, as movie.py's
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
    lo, hi, w0, w1 = -GAP - BEZEL, FIELD + GAP + BEZEL, -GAP, FIELD + GAP
    window = [(w0, w0), (w1, w0), (w1, w1), (w0, w1)]
    r2 = math.sqrt(2)
    d = np.array([1.0, 1.0]) / r2                # along the planks
    t_of = lambda p: ((w1 - p[..., 0]) + (p[..., 1] - w0)) / r2
    s_of = lambda p: ((p[..., 0] - w0) + (p[..., 1] - w0)) / r2
    xy = lambda t, s: np.array([w0 + (s - t) / r2 + (w1 - w0) / 2, w0 + (s + t) / r2 - (w1 - w0) / 2])
    quad = lambda ta, tb, sa, sb: np.array([xy(ta, sa), xy(ta, sb), xy(tb, sb), xy(tb, sa)])
    cut = lambda q: np.array(clip_to([tuple(p) for p in q], window))
    t_lo, t_hi = solve["band"]
    out_tiles = set(solve["out"])
    field = [(f["tile"] in out_tiles, np.array(f["outline"])) for f in scene["field"]]
    bare = lambda pts: np.any([Path(o).contains_points(pts) for is_out, o in field if is_out], axis=0)
    # The plank: one length of its row. Its butted end is past where it is pressed, on bare
    # floor; its other end is back under glued tiles, far enough that the gap the slide leaves is covered.
    press = np.array(solve["pressed_at"])
    s_press, s_axle = float(s_of(press)), float(s_of(at_b))
    s_joint = s_press + PRESS_FROM_END
    across = np.linspace(t_lo + 0.5, t_hi - 0.5, 9)
    covered = lambda sa, sb: not bare(np.array([xy(t, s) for t in across for s in np.linspace(sa, sb, 9)])).any()
    s_tail = next(s for s in np.arange(s_axle - TAB[2] - 2.0, s_axle - 60.0, -0.5) if covered(s - 0.5, s + STEM + 0.5))
    assert bare(press[None])[0] and bare(xy((t_lo + t_hi) / 2, s_joint - 1.0)[None])[0], "the plank is not pressed on bare floor"
    stem_angle = math.degrees(math.acos(float(np.dot(along, d))))
    # The T, in the tab, with the plank at rest: the axle at the stem's end, the bar STEM back along the plank.
    junction = at_b - d * STEM
    bar = (junction - along * BAR_BACK, junction + along * travel)
    tab = quad(t_lo - TAB[0], t_hi + TAB[1], s_axle - STEM - TAB[2], s_axle + TAB[3])
    assert Path(tab).contains_points(np.array([at_b, junction, bar[0], bar[1]]), radius=-SLOT / 2 - 1.0).all(), "the tab does not hold the T"

    # The states: mesh.py's, with the plank's part put in. (degrees, degrees, mm pushed, plank 0..1 slid, mark, note)
    st, notes = scene["states"], scene["notes"]
    first = lambda text: next(i for i, n in enumerate(notes) if text in n)
    i_not, i_press, i_in, i_meshed = first("not quite"), first("Press the bare floor"), first("Floor held down"), first("Meshed")
    push = max(q[2] for q in st)
    states = []
    for i in range(0, i_not):
        states.append((*st[i], 0.0, 0, notes[i] if i > 40 else "The second tile's axle is held: under the floor it sits in the stem of a T. " + notes[i]))

    def hold(count, note, slid=None, mark=0):
        q = states[-1]
        for f in range(count):
            t = (f + 1) / count
            states.append((q[0], q[1], q[2], q[3] if slid is None else slid[0] + (slid[1] - slid[0]) * t, mark, note))
    hold(14, "...but not quite: they touch, a little short of meshing")
    hold(10, "Press the end of the plank, where it butts the next one: it dips below its neighbour...", mark=1)
    hold(14, f"...and slides {STEM:g} mm under it. Under the floor the T's bar comes into line with the axle's slot", slid=(0.0, 1.0), mark=1)
    hold(8, "The axle is free. The plank stays slid", slid=(1.0, 1.0), mark=1)
    peak = max(range(i_in, i_meshed), key=lambda i: st[i][2])
    for i in range(i_in, i_meshed):
        states.append((*st[i], 1.0, 1, f"Push the second tile {push:.1f} mm away, turn both in, and let it come back"))
        if i == peak:
            hold(16, "While the tile is away the plank cannot slide back: the axle is in the bar, not at the stem", slid=(1.0, 1.0), mark=2)
    hold(8, "Meshed, and the axle is at the stem again...", slid=(1.0, 1.0), mark=1)
    hold(14, "...so the plank slides back. Its end comes up flush: that butt joint is the latch", slid=(1.0, 0.0), mark=1)
    hold(16, "Meshed and held: the axle cannot slide, and the tiles cannot turn")
    n_solved = len(states)

    def strip(shift):
        """The plank as it lies, slid `shift` along its row."""
        return quad(t_lo + 0.15, t_hi - 0.15, s_tail + shift, s_joint + shift)
    frames = []

    def works(ax, go, move, pt):
        """The tab under the plank, the T cut in it, and the floor's slot, at `pt` points to the millimetre."""
        ax.fill(*(tab + go + move).T, color="#8fc08a", ec="#2f6b2a", lw=1.0, alpha=0.8, zorder=4)
        for p0, p1 in ((at_b, junction), bar):
            e = np.array([p0, p1]) + go + move
            ax.plot(e[:, 0], e[:, 1], color="#f8f6ef", lw=SLOT * pt, solid_capstyle="round", zorder=5)
        e = np.array([at_b, at_b + along * travel]) + move
        ax.plot(e[:, 0], e[:, 1], color="#1e4f8a", lw=SLOT * pt, alpha=0.4, solid_capstyle="round", zorder=5.5)

    def draw(state, shift=0.0, pull=0.0):
        ta, tb, sp, slid, mark, note = state
        fig = plt.figure(figsize=(14.0, 6.4), dpi=80)
        move = np.array([-shift, 0.0])
        post_b = at_b + along * sp
        A = rot(tile - a, ta + turn) + at_a
        B = rot(rot(tile, scene["dt"]) + np.array(scene["rel"]) - b, tb + turn) + post_b
        go = d * STEM * slid
        for col, title in enumerate(("What is seen", "Under the floor")):
            ax = fig.add_axes([0.005 + 0.385 * col, 0.14, 0.385, 0.80])
            ax.set_xlim(lo - 10, hi + 26)
            ax.set_ylim(lo - 8, hi + 8)
            ax.set_aspect("equal")
            ax.axis("off")
            ax.text((lo + hi) / 2, hi + 3.5, title, ha="center", fontsize=11, color="#333")
            if shift or pull:
                ax.fill([hi - 14 + pull, hi + pull, hi + pull, hi - 14 + pull], [lo + 5, lo + 5, hi - 5, hi - 5], color="#8a5a34", ec="#3a2414", lw=0.8, zorder=0)
                ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#5a3c22", ec="#2a1a0c", lw=0.8, zorder=1)
            box = plt.Rectangle((w0 + move[0], w0), w1 - w0, w1 - w0, transform=ax.transData)
            ax.fill(*(np.array([[lo, lo], [hi, lo], [hi, hi], [lo, hi]]) + move).T, color="#6e5a3a" if col == 0 else "#f3efe6", zorder=2)
            # The floor's planks: every row, with its butt joints, the loose plank's row apart.
            for k in range(-8, 9):
                ta_, tb_ = t_lo + k * WIDE, t_lo + (k + 1) * WIDE
                if col == 0 and k != 0:
                    q = cut(quad(ta_ + 0.15, tb_ - 0.15, -200, 200))
                    if len(q) > 2:
                        ax.fill(*(q + move).T, color="#d9c39a", zorder=2.05)
                if col == 1:
                    e = np.array([xy(ta_, -200), xy(ta_, 200)]) + move
                    ax.plot(e[:, 0], e[:, 1], color="#ddd6c6", lw=0.6, zorder=2.1)[0].set_clip_path(box)
                if k != 0:
                    for c in np.arange(-60 + (k * 17) % 45, 200, 45.0):
                        e = np.array([xy(ta_, c), xy(tb_, c)]) + move
                        ax.plot(e[:, 0], e[:, 1], color="#a58a5c" if col == 0 else "#ddd6c6", lw=0.7, zorder=2.2)[0].set_clip_path(box)
            # In the loose plank's row: what is before it, the plank, and its neighbour, which it goes under.
            before, after = cut(quad(t_lo + 0.15, t_hi - 0.15, -200, s_tail - 0.15)), cut(quad(t_lo + 0.15, t_hi - 0.15, s_joint + 0.15, 200))
            plank = strip(STEM * slid)
            tone = "#d9c39a" if mark == 0 else "#b79a66" if mark == 1 else "#c0392b"
            if col == 0:
                for q in (before,):
                    if len(q) > 2:
                        ax.fill(*(q + move).T, color="#d9c39a", zorder=2.05)
                ax.fill(*(cut(plank) + move).T, color=tone, ec="#6b5230", lw=0.7, zorder=2.2)
                for g in np.arange(s_tail + 6.0, s_joint - 2.0, 9.0):          # marks on the plank, to see it slide
                    e = np.array([xy((t_lo + t_hi) / 2 - 2.5, g), xy((t_lo + t_hi) / 2 + 2.5, g)]) + go + move
                    ax.plot(e[:, 0], e[:, 1], color="#6b5230", lw=0.8, zorder=2.3)[0].set_clip_path(box)
                ax.fill(*(after + move).T, color="#d9c39a", ec="#6b5230", lw=0.7, zorder=2.4)
                if mark:
                    ax.add_patch(Circle(press + go + move, 2.6, color="#3a2414", alpha=0.35, zorder=2.5))
            else:
                ax.fill(*(after + move).T, color="#efe3c4", ec="#a08a5a", lw=0.7, zorder=2.2)
                ax.fill(*(cut(plank) + move).T, color="#e7d3a4", ec="#6b5230", lw=0.9, alpha=0.85, zorder=2.4)
                # The tab under the plank, the T cut in it, the floor's slot, and the axle through both.
                works(ax, go, move, 0.385 * 14.0 * 72 / (hi + 26 - lo + 10))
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
                ax.add_patch(Circle(post + move, 1.6, color="#3a2414", zorder=10))
        # The T, enlarged: the tab's T in white, the floor's slot in blue over it, the axle through both.
        zx = fig.add_axes([0.775, 0.30, 0.215, 0.215 * 14.0 / 6.4])
        mid = at_b + along * travel / 2 - d * STEM / 2 + move
        zx.set_xlim(mid[0] - 9, mid[0] + 9)
        zx.set_ylim(mid[1] - 9, mid[1] + 9)
        zx.set_aspect("equal")
        zx.set_xticks([])
        zx.set_yticks([])
        zx.set_facecolor("#f3efe6")
        zx.set_title("The T, enlarged", fontsize=10, color="#333")
        works(zx, go, move, 0.215 * 14.0 * 72 / 18)
        zx.add_patch(Circle(post_b + move, scene["post_d"] / 2, color="#3a2414", zorder=10))
        fig.text(0.882, 0.24, "white: the T in the tab, which goes with the plank", ha="center", fontsize=8, color="#444")
        fig.text(0.882, 0.205, "blue: the slot in the floor, which does not move", ha="center", fontsize=8, color="#1e4f8a")
        fig.text(0.882, 0.17, "dot: the second tile's axle", ha="center", fontsize=8, color="#3a2414")
        fig.text(0.5, 0.075, note, ha="center", va="center", fontsize=11.5, color="#222")
        fig.text(0.5, 0.03, f"axle {sp:.2f} mm from home, plank slid {STEM * slid:.2f} mm", ha="center", va="center", fontsize=8.5, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").quantize(56, dither=Image.Dither.NONE))
        plt.close(fig)
    for q in states:
        draw(q)
    last = states[-1]
    for t in range(1, 11):
        draw((*last[:5], "Now the top slides (how it knows the tiles are meshed, and the drawer's lock, are not designed)"), shift=6.0 * t / 10)
    for t in range(1, 13):
        draw((*last[:5], "...and the drawer comes out"), shift=6.0, pull=22.0 * t / 12)
    for _ in range(10):
        frames.append(frames[-1])
    # The reset: the same, backwards.
    for t in range(11, -1, -1):
        draw((*last[:5], "To reset: the drawer in, the top back..."), shift=6.0, pull=22.0 * t / 12)
    for t in range(9, -1, -1):
        draw((*last[:5], "To reset: the drawer in, the top back..."), shift=6.0 * t / 10)
    for t in range(1, 11):
        draw((*last[:3], t / 10, 1, "...press and slide the plank..."))
    for i in range(i_meshed - 1, i_in - 1, -2):
        draw((*st[i], 1.0, 1, "...push the tile away, turn both out, let it back..."))
    for t in range(9, -1, -1):
        draw((*st[i_in], t / 10, 1, "...and slide the plank back. The tiles turn freely again"))
    for i in range(i_not - 1, i_not - 40, -3):
        draw((*st[i], 0.0, 0, "...and slide the plank back. The tiles turn freely again"))
    for _ in range(12):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "tslot.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    numbers = {"stem": STEM, "slot": SLOT, "post_d": scene["post_d"], "bar": travel + BAR_BACK, "travel": travel, "push": push, "stem_angle": stem_angle,
               "plank": [s_tail, s_joint], "plank_long": s_joint - s_tail, "pressed_at": [float(v) for v in press], "pressed_on_bare": True, "gap_covered": bool(covered(s_tail, s_tail + STEM)),
               "tab": [WIDE + TAB[0] + TAB[1], TAB[2] + TAB[3] + STEM], "wide": WIDE, "solved_at": n_solved, "frames": len(frames), "ms": MS}
    with open(os.path.join(OUT, "tslot.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"plank {s_joint - s_tail:.1f} mm long in its row, pressed {PRESS_FROM_END:g} from its butted end on bare floor, the gap at its other end covered: {numbers['gap_covered']}")
    print(f"T: stem {STEM:g} mm at {stem_angle:.0f}\N{DEGREE SIGN} to the axle's slot, bar {travel + BAR_BACK:g} mm for a push of {push:g}; tab {numbers['tab'][0]:g} x {numbers['tab'][1]:g} mm; {len(frames)} frames")


if __name__ == "__main__":
    main()
