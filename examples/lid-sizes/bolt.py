"""Two locks, not one: the tiles mesh freely, and the plank is a bolt of its own.

    python3 examples/lid-sizes/bolt.py        # after mesh.py and movie.py

The owner, 2026-12-09, after `ride.py` turned out wrong: "Allow the
two tiles some degree of freedom need to rotate and engage. Perhaps
lined up slots. Plank mechanism is still there but not connected to
the pieces. Pushing the plank simply releases a lock. So the pieces
must be engaged and the plank must be pushed to slide the top." Then:
"Yes draw it with a spring". Then, asked for, a comparison of springs
and magnets (MECHANISMS.md, `propose.py`), whose proposal is drawn
here: magnets in place of that spring, and the plank as a long leaf.

So nothing under the floor has to meet an axle:

- Both tiles slide, each in a short slot on the line between them,
  half the push each. The axles are steel, and a magnet in the floor
  at the home end of each slot draws its axle home: hardest to pull
  at the start, nearly nothing once apart, so the two are easy to
  hold apart while they are turned in. Let go, they come home. The slots are through the field tiles under the two,
  and being half as long they hide under the top tiles with room to
  spare at 3/16 in (checked here).
- A D disc on each axle and rails on the box, as `tslot.py`'s: the top
  can slide only with both flats to the rail and both axles home.
  Each disc has a second rail behind it now, since both move.
- The planks are at 45 degrees again. The loose plank, pressed at its
  butted end, slides under its neighbour; a tab glued under it, wider
  than it, carries a foot down beside a keeper block on the box. Slid,
  the foot is clear of the block. That is all the plank does.
- The top slides only with both. Either alone does nothing, in either
  order. Once it has slid, the flats ride the rail and the foot rides
  over the block, so neither the tiles nor the plank can go back
  until the top is home.

Mine, none of it agreed: the split of the push, every size, where the
foot and the keeper are, the magnets. The tab is at the plank's far
end, 45 mm from the press, so the plank bends as a leaf over a window
in the subfloor (`propose.py` has the stress). Not designed: the pockets in
the subfloor, how the rails and the keeper are fixed to the box, the
drawer's lock.

Writes out/bolt.gif and out/bolt.json.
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
AXLE = 25.4 * 3 / 16                            # both axles, glued to their tiles
HALF = 1.75                                     # each tile's slot: half of what the push needs, and a little
SLOT = AXLE + 0.4                               # the slots' width
DISC, RAIL, STOP, FLAT_CLEAR = 11.0, 10.0, 4.0, 0.4   # the D discs, the rail between them, the rail behind each, and the flat's clearance
MAGNET = (25.4 / 8, 25.4 / 4)                   # a 1/8 x 1/4 in magnet in the floor at the home end of each slot; the axles are steel
WEB = 0.5                                       # wood between the magnet and the axle at home
BOLT = 5.0                                      # how far the plank slides under its neighbour
FOOT = 5.0                                      # the foot under the tab, square
CATCH = 2.6                                     # how much of the foot stands against the keeper at rest
LEAF = 45.0                                     # the plank's free length, from the tab to where it is pressed: propose.py has why
TAB = (LEAF + 4.0, 6.0, 11.0, 8.0)              # the tab: its middle back from the pressed point, the foot's offset to the side, and the tab's reach to that side and the other, mm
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
    turn, at_a, at_b = scene["turn"], np.array(scene["at_a"]), np.array(scene["at_b"])
    along = rot(u[None], turn)[0]
    perp = np.array([-along[1], along[0]])
    apart = float(np.hypot(*(at_b - at_a)))
    lo, hi, w0, w1 = -GAP - BEZEL, FIELD + GAP + BEZEL, -GAP, FIELD + GAP
    window = [(w0, w0), (w1, w0), (w1, w1), (w0, w1)]
    r2 = math.sqrt(2)
    d = np.array([1.0, 1.0]) / r2                # along the planks
    s_of = lambda p: ((p[..., 0] - w0) + (p[..., 1] - w0)) / r2
    t_of = lambda p: ((w1 - p[..., 0]) + (p[..., 1] - w0)) / r2
    xy = lambda t, s: np.array([w0 + (s - t) / r2 + (w1 - w0) / 2, w0 + (s + t) / r2 - (w1 - w0) / 2])
    quad = lambda ta, tb, sa, sb: np.array([xy(ta, sa), xy(ta, sb), xy(tb, sb), xy(tb, sa)])
    cut = lambda q: np.array(clip_to([tuple(p) for p in q], window))
    t_lo, t_hi = solve["band"]
    out_tiles = set(solve["out"])
    field = [(f["tile"] in out_tiles, np.array(f["outline"])) for f in scene["field"]]
    bare = lambda pts: np.any([Path(o).contains_points(pts) for is_out, o in field if is_out], axis=0)

    # The slots hide under the top tiles, however they are turned, with the axles home.
    def cover(outline, post):
        seg = np.roll(outline, -1, 0) - outline
        k = np.clip(((post - outline) * seg).sum(1) / (seg * seg).sum(1), 0, 1)
        return float(np.hypot(*(outline + seg * k[:, None] - post).T).min())
    covers = (cover(tile, a), cover(rot(tile, scene["dt"]) + np.array(scene["rel"]), b))
    assert HALF + SLOT / 2 < min(covers) - 1.5, "a slot shows past its tile"

    st, notes = scene["states"], scene["notes"]
    first = lambda text: next(i for i, n in enumerate(notes) if text in n)
    i_not, i_in, i_meshed = first("not quite"), first("Floor held down"), first("Meshed")
    push = max(q[2] for q in st)
    assert push / 2 < HALF
    assert apart - 2 * (AXLE / 2 + WEB + MAGNET[1]) > 4.0, "the two magnets meet between the axles"

    def poses(ta, tb, sp):
        post_a, post_b = at_a - along * sp / 2, at_b + along * sp / 2
        return rot(tile - a, ta + turn) + post_a, rot(rot(tile, scene["dt"]) + np.array(scene["rel"]) - b, tb + turn) + post_b, post_a, post_b

    # The discs and the rails. Both axles move away from the middle rail when pushed, so each has a rail behind it.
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
    behind = (at_a[1] + DISC + FLAT_CLEAR, at_b[1] - DISC - FLAT_CLEAR)
    assert away > 0 and DISC - reach - away * HALF > 1.0 and away * HALF < STOP - 2.0 and 2 * DISC < apart
    meshed = lambda ta, tb, sp: bulge(wrap(ta - mesh_a)) <= reach + away * sp / 2 and bulge(wrap(tb - mesh_b)) <= reach + away * sp / 2 and away * sp / 2 <= FLAT_CLEAR
    could = [i for i, q in enumerate(st) if meshed(*q)]

    # The plank, as tslot.py cuts it: pressed on bare floor at its butted end, its other end under glued tiles.
    press = np.array(solve["pressed_at"])
    s_press, t_mid = float(s_of(press)), (t_lo + t_hi) / 2
    s_joint = s_press + PRESS_FROM_END
    across = np.linspace(t_lo + 0.5, t_hi - 0.5, 9)
    covered = lambda sa, sb: not bare(np.array([xy(t, s) for t in across for s in np.linspace(sa, sb, 9)])).any()
    s_tail = next(s for s in np.arange(s_press - 20.0, s_press - 80.0, -0.5) if covered(s - 0.5, s + BOLT + 0.5))
    assert bare(press[None])[0] and bare(xy(t_mid, s_joint - 1.0)[None])[0], "the plank is not pressed on bare floor"
    # The tab under it, wider than the plank, and its foot beside a keeper block on the box.
    s_tab = s_press - TAB[0]
    foot = xy(t_mid - TAB[1], s_tab)
    tab = quad(t_mid - TAB[2], t_mid + TAB[3], s_tab - 4.0, s_tab + 4.0)
    rise = BOLT / r2                                                          # what the plank's slide lifts the foot, and moves it along the top's slide
    keeper = np.array([[foot[0] - FOOT / 2 - 0.3 - 7.0, foot[1] - FOOT / 2 - 6.0], [foot[0] - FOOT / 2 - 0.3, foot[1] - FOOT / 2 + CATCH]])
    bolted = lambda slid: rise * slid < CATCH + 0.2
    assert rise > CATCH + 0.6, "slid, the foot does not clear the keeper"
    assert foot[1] + FOOT / 2 + rise < behind[1] - STOP - 0.5 and keeper[0][1] > lo + 1.0 and keeper[0][0] > lo + 1.0, "the foot or the keeper is in a rail or out of the box"
    assert s_tab - 4.0 > s_tail + 2.0, "the tab is off the plank's end"
    window_ = quad(t_lo - 0.3, t_hi + 0.3, s_tab + 4.0 + 10.0, s_joint + BOLT + 0.6)                # cut through the subfloor, for the plank to bend into

    # The states: (degrees, degrees, mm pushed apart, plank 0..1 slid, pressed, note)
    states = []
    for i in range(0, i_not):
        states.append((*st[i], 0.0, 0, notes[i] if i > 40 else "Two locks hold the top: the tiles, and a plank of the floor. " + notes[i]))

    def hold(count, note, slid=None, mark=None):
        q = states[-1]
        for f in range(count):
            t = (f + 1) / count
            states.append((q[0], q[1], q[2], q[3] if slid is None else slid[0] + (slid[1] - slid[0]) * t, q[4] if mark is None else mark, note))
    hold(14, "...but not quite: they touch, a little short of meshing")
    hold(8, "The plank by itself: press its end where it butts the next one...", mark=1)
    hold(12, f"...and it slides {BOLT:g} mm under. Its foot is clear of the keeper, but the discs still hold the top", slid=(0.0, 1.0))
    hold(10, "The plank alone does nothing", slid=(1.0, 1.0))
    hold(10, "Back it goes, and its end comes up flush", slid=(1.0, 0.0))
    hold(4, "Now the tiles", mark=0)
    for i in range(i_in, i_meshed):
        states.append((*st[i], 0.0, 0, f"Pull the tiles apart off their magnets, {push / 2:.1f} mm each: there is room to turn both in. Let go, and the magnets draw them home"))
    hold(14, "Meshed: both flats face the rail. But the tiles alone do nothing either: the plank's foot still stands against the keeper")
    hold(8, "Press the plank's end...", mark=1)
    hold(12, "...and slide it under its neighbour: the foot clears the keeper", slid=(0.0, 1.0))
    hold(12, "Tiles meshed and plank slid: both locks are open", slid=(1.0, 1.0))
    n_solved = len(states)
    frames = []
    PT = 0.30 * 15.5 * 72 / (hi + 26 - lo + 10)

    def draw(state, shift=0.0, pull=0.0):
        ta, tb, sp, slid, mark, note = state
        fig = plt.figure(figsize=(15.5, 6.0), dpi=80)
        move = np.array([-shift, 0.0])
        A, B, post_a, post_b = poses(ta, tb, sp)
        go = d * BOLT * slid
        tiles_ok, plank_ok = meshed(ta, tb, sp), not bolted(slid)
        for col, title in enumerate(("What is seen", "Under the floor: slots, magnets, the plank's tab and window", "On the box: discs and rails, and the keeper")):
            ax = fig.add_axes([0.02 + 0.325 * col, 0.20, 0.30, 0.74])
            ax.set_xlim(lo - 10, hi + 26)
            ax.set_ylim(lo - 8, hi + 8)
            ax.set_aspect("equal")
            ax.axis("off")
            ax.text((lo + hi) / 2, hi + 3.5, title, ha="center", fontsize=10.5, color="#333")
            if shift or pull:
                ax.fill([hi - 14 + pull, hi + pull, hi + pull, hi - 14 + pull], [lo + 5, lo + 5, hi - 5, hi - 5], color="#8a5a34", ec="#3a2414", lw=0.8, zorder=0)
                ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#5a3c22", ec="#2a1a0c", lw=0.8, zorder=1)
            box = plt.Rectangle((w0 + move[0], w0), w1 - w0, w1 - w0, transform=ax.transData)
            ax.fill(*(np.array([[lo, lo], [hi, lo], [hi, hi], [lo, hi]]) + move).T, color="#6e5a3a" if col == 0 else "#f3efe6", zorder=2)
            plank = quad(t_lo + 0.15, t_hi - 0.15, s_tail + BOLT * slid, s_joint + BOLT * slid)
            after = cut(quad(t_lo + 0.15, t_hi - 0.15, s_joint + 0.15, 200))
            if col < 2:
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
            if col == 0:
                q = cut(quad(t_lo + 0.15, t_hi - 0.15, -200, s_tail - 0.15))
                if len(q) > 2:
                    ax.fill(*(q + move).T, color="#d9c39a", zorder=2.05)
                ax.fill(*(cut(plank) + move).T, color="#b79a66" if mark or slid > 0.02 else "#d9c39a", ec="#6b5230", lw=0.7, zorder=2.2)
                for g in np.arange(s_tail + 6.0, s_joint - 2.0, 9.0):          # marks on the plank, to see it slide
                    e = np.array([xy(t_mid - 2.5, g), xy(t_mid + 2.5, g)]) + go + move
                    ax.plot(e[:, 0], e[:, 1], color="#6b5230", lw=0.8, zorder=2.3)[0].set_clip_path(box)
                ax.fill(*(after + move).T, color="#d9c39a", ec="#6b5230", lw=0.7, zorder=2.4)
                if mark:
                    ax.add_patch(Circle(press + go + move, 2.6, color="#3a2414", alpha=0.35, zorder=2.5))
            elif col == 1:
                ax.fill(*(after + move).T, color="#efe3c4", ec="#a08a5a", lw=0.7, zorder=2.2)
                ax.fill(*(cut(plank) + move).T, color="#e7d3a4", ec="#6b5230", lw=0.9, alpha=0.85, zorder=2.4)
                ax.fill(*(cut(window_) + move).T, color="#9fc3d8", ec="#35556e", lw=0.7, alpha=0.5, zorder=2.3)
                ax.fill(*(tab + go + move).T, color="#8fc08a", ec="#2f6b2a", lw=1.0, alpha=0.8, zorder=4)
                for p0, p1 in ((at_a, at_a - along * HALF), (at_b, at_b + along * HALF)):
                    e = np.array([p0, p1]) + move
                    ax.plot(e[:, 0], e[:, 1], color="#1e4f8a", lw=SLOT * PT, alpha=0.45, solid_capstyle="round", zorder=5)
                for p0, way in ((at_a, 1.0), (at_b, -1.0)):                  # a magnet in the floor at the home end of each slot, drawing the steel axle home
                    c0 = p0 + along * way * (AXLE / 2 + WEB)
                    q = np.array([c0 - perp * MAGNET[0] / 2, c0 + perp * MAGNET[0] / 2, c0 + perp * MAGNET[0] / 2 + along * way * MAGNET[1], c0 - perp * MAGNET[0] / 2 + along * way * MAGNET[1]]) + move
                    ax.fill(q[:, 0], q[:, 1], color="#8a2f2f", ec="#3a1010", lw=0.6, zorder=9.5)
            else:
                for y0, y1 in ((rail_y - RAIL / 2, rail_y + RAIL / 2), (behind[0], behind[0] + STOP), (behind[1] - STOP, behind[1])):
                    ax.fill([lo + 3, hi - 3, hi - 3, lo + 3], [y0, y0, y1, y1], color="#8a5a34", ec="#3a2414", lw=0.9, zorder=4)
                for p0, p1 in ((at_a, at_a - along * HALF), (at_b, at_b + along * HALF)):
                    e = np.array([p0, p1])
                    ax.plot(e[:, 0], e[:, 1], color="#f3efe6", lw=(2 * DISC + 0.8) * PT, solid_capstyle="round", zorder=4.1)
                for post, turned, face in ((post_a, ta - mesh_a, -90), (post_b, tb - mesh_b, 90)):
                    ax.fill(*(rot(dee, face + turned) + post + move).T, color="#8fc08a" if tiles_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
                (kx0, ky0), (kx1, ky1) = keeper
                ax.fill([kx0, kx1, kx1, kx0], [ky0, ky0, ky1, ky1], color="#8a5a34", ec="#3a2414", lw=0.9, zorder=4)
            if col:
                f = foot + go + move
                ax.fill([f[0] - FOOT / 2, f[0] + FOOT / 2, f[0] + FOOT / 2, f[0] - FOOT / 2], [f[1] - FOOT / 2, f[1] - FOOT / 2, f[1] + FOOT / 2, f[1] + FOOT / 2],
                        color="#8fc08a" if plank_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
            for is_out, o in field:
                if col == 0 and not is_out:
                    ax.fill(*(o + move).T, color="#ecd9b4", ec="#8a6a40", lw=0.4, zorder=3)
                elif col == 1:
                    ax.plot(*(np.vstack([o, o[:1]]) + move).T, color="#cfc8ba", lw=0.4, zorder=3)
            for _, pts, _ in frame():
                ax.fill(*(np.array(pts) + move).T, color="#6b3f22" if col == 0 else "#e2d8c6", ec="#3a2414" if col == 0 else "#b5aa94", lw=0.6, zorder=8)
            for pts, post, colour in ((A, post_a, "#b5622f"), (B, post_b, "#e6c98f")):
                if col == 0:
                    ax.fill(*(pts + move).T, color=colour, ec="#3a1e08", lw=1.0, alpha=0.95, zorder=9)
                else:
                    ax.plot(*(np.vstack([pts, pts[:1]]) + move).T, color="#8a6a40", lw=0.8, ls=(0, (3, 2)), zorder=9)
                ax.add_patch(Circle(post + move, AXLE / 2, color="#3a2414", zorder=10))
        yes = lambda ok: ("yes", "#2f6b2a") if ok else ("no", "#a03a2a")
        for x, label, ok in ((0.30, "tiles meshed and home:", tiles_ok), (0.50, "plank slid:", plank_ok)):
            word, colour = yes(ok)
            fig.text(x, 0.155, label, ha="right", fontsize=11, color="#333")
            fig.text(x + 0.006, 0.155, word, ha="left", fontsize=11, color=colour, weight="bold")
        both = tiles_ok and plank_ok
        fig.text(0.70, 0.155, "the top can slide" if both else "the top is held", ha="center", fontsize=11.5, color="#2f6b2a" if both else "#a03a2a", weight="bold")
        fig.text(0.5, 0.085, note, ha="center", va="center", fontsize=11.5, color="#222")
        fig.text(0.5, 0.035, f"tiles {sp:.2f} mm apart from home ({sp / 2:.2f} each), plank slid {BOLT * slid:.2f} mm", ha="center", va="center", fontsize=8.5, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").quantize(56, dither=Image.Dither.NONE))
        plt.close(fig)
    for q in states:
        draw(q)
    last = states[-1]
    for t in range(1, 11):
        draw((*last[:5], "So the top slides: the flats run along the rail, the foot over the keeper (the drawer's lock is not designed)"), shift=6.0 * t / 10)
    for t in range(1, 13):
        draw((*last[:5], "...and the drawer comes out"), shift=6.0, pull=22.0 * t / 12)
    for _ in range(10):
        frames.append(frames[-1])
    for t in range(11, -1, -1):
        draw((*last[:5], "To reset: the drawer in, the top back..."), shift=6.0, pull=22.0 * t / 12)
    for t in range(9, -1, -1):
        draw((*last[:5], "To reset: the drawer in, the top back..."), shift=6.0 * t / 10)
    for t in range(9, -1, -1):
        draw((*last[:3], t / 10, 1, "...the plank back, in either order with the tiles..."))
    for i in range(i_meshed - 1, i_in - 1, -2):
        draw((*st[i], 0.0, 0, "...and the tiles pushed apart and turned out. They turn freely again"))
    for i in range(i_not - 1, i_not - 40, -3):
        draw((*st[i], 0.0, 0, "...and the tiles pushed apart and turned out. They turn freely again"))
    for _ in range(12):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "bolt.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    alone = [sum(1 for q in states if meshed(*q[:3]) and bolted(q[3])), sum(1 for q in states if not meshed(*q[:3]) and not bolted(q[3])), sum(1 for q in states if meshed(*q[:3]) and not bolted(q[3]))]
    numbers = {"axle": AXLE, "half": HALF, "push": push, "slot_reach": HALF + SLOT / 2, "tile_cover": list(covers), "spring": False, "magnet": list(MAGNET), "web": WEB, "between_magnets": apart - 2 * (AXLE / 2 + WEB + MAGNET[1]), "axles_apart": apart,
               "disc": DISC, "rail": RAIL, "stop": STOP, "flat": flat, "bite_pushed": DISC - reach - away * HALF, "could_slide": [could[0], could[-1], len(could)], "meshed_from": i_meshed, "states": len(st),
               "leaf": LEAF, "bolt": BOLT, "rise": rise, "catch": CATCH, "foot": FOOT, "tab_wide": TAB[2] + TAB[3], "wide": WIDE, "plank": [s_tail, s_joint], "plank_long": s_joint - s_tail,
               "pressed_on_bare": True, "gap_covered": bool(covered(s_tail, s_tail + BOLT)), "plank_angle": 45.0,
               "tiles_alone": alone[0], "plank_alone": alone[1], "both": alone[2], "solved_at": n_solved, "frames": len(frames), "ms": MS}
    with open(os.path.join(OUT, "bolt.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"slots {HALF:g} mm each for a push of {push:g}: they reach {HALF + SLOT / 2:.2f} mm from the axle, under {min(covers):.2f} mm of tile")
    print(f"plank {s_joint - s_tail:.1f} mm, slides {BOLT:g}; the foot rises {rise:.2f} past a catch of {CATCH:g}")
    print(f"states with the tiles meshed alone {alone[0]}, the plank slid alone {alone[1]}, both {alone[2]}; {len(frames)} frames")


if __name__ == "__main__":
    main()
