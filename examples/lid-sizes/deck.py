"""The top slides on the diagonal, held down by buttons in a deck; the drawer is pushed through.

    python3 examples/lid-sizes/deck.py        # after mesh.py and movie.py

The owner, 2026-12-09 and 10, on `bolt.py` and the proposal: the top
"slides not in X or Y but half way in between", after the impossible
dovetail, which is not impossible once one sees it does not slide the
way one thinks; the drawer "does not pop out. You push it from the
opposite end"; and, on what keeps the lid on, "Draw your mushrooms
buttons".

- The diagonal is the planks' own. Only that one will do: the rail has
  to pass between the two tiles' discs, and the line between the axles
  is at 101 degrees to it. On the other diagonal the rail would run
  along that line.
- The owner, on building it: "Perhaps a side could be a stop and that
  would allow the lid and deck to be completely assembled the the
  last side glued on?" Taken with a change he agreed to ("Yes redraw
  it with the plugs"): every slot runs out to the deck's edge, the
  finished lid slides into the finished deck from the corner, and a
  plug slid into each slot from the edge and glued is the stop: a
  stick that fills the slot up to where the button's travel ends. A
  wall is too far along the slot to be one. The keeper behind the
  plank's foot is such a plug too, since the foot has to come in past
  it. The far button on the rail gets none, the near one being in the
  way; three stops are enough.
- Buttons: a dowel glued under the lid with a disc on its end, a
  mushroom. The box has a deck under the lid in two layers; the upper
  has a narrow slot for the dowel, the lower a wide one for the disc.
  The disc is under the upper layer, so the lid cannot lift; the slots
  are parallel, so it moves only on the diagonal; their ends are its
  stops. The rail and discs lie across the deck, and no slot from
  beyond them can reach the edge the lid comes in by, except down the
  middle of the rail itself: so the rail is 14 mm wide and two
  buttons share a slot in it, one each side of the discs. The other
  two are found here: of the places with a clear run to the edge, the
  pair that puts the lid's middle furthest inside the four.
- The plank slides up the diagonal and the top down it. The plank's
  foot stands against a keeper on its lower side; slid, the foot has
  backed away, and the top can follow it that far and no further.
- The drawer runs through the box, flush at both ends. A tongue under
  the lid sits in a notch across the drawer's top edge, cut on the
  diagonal; the top's slide takes it out of the notch into a groove
  along the drawer, and the drawer can be pushed either way. While it
  is out the tongue is in the groove, and the top cannot go back.
- The tiles, their magnets, the discs and the plank are `bolt.py`'s.

Mine, none of it agreed: every size, the deck's two layers, where the
tongue is. Not designed: the box below the deck, how the drawer is
kept from dropping out when the box is tipped, the order of gluing.

Writes out/deck.gif and out/deck.json.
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
AXLE = 25.4 * 3 / 16                            # both axles, steel, glued to their tiles
HALF = 1.75                                     # each tile's slot
SLOT = AXLE + 0.4
DISC, RAIL, STOP, FLAT_CLEAR = 11.0, 14.0, 4.0, 0.4   # the D discs, the rail between them (wide enough for a button's slot down its middle), the rail behind each, and the flat's clearance
ENTER = 20.0                                    # how far out the lid is drawn starting from, to show it going in
MAGNET = (25.4 / 8, 25.4 / 4)
WEB = 0.5
BOLT = 5.0                                      # how far the plank slides up the diagonal
TOP = 4.5                                       # how far the top slides down it: less than the plank's slide
FOOT = 5.0                                      # the foot under the tab, square to the diagonal
LEAF = 45.0
TAB = (LEAF + 4.0, 8.0, 13.0, 8.0)
PRESS_FROM_END = 5.0
WIDE = 12.0
BUTTON = (AXLE, 9.0)                            # a button's dowel and its disc
TONGUE = 4.0                                    # the tongue under the lid, square
PUSHED = 22.0                                   # how far the drawer is pushed through, to draw it
DECK = 1.6                                      # each of the deck's two layers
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
    inside = [(lo + 3, lo + 3), (hi - 3, lo + 3), (hi - 3, hi - 3), (lo + 3, hi - 3)]      # the deck, inside the box's walls
    r2 = math.sqrt(2)
    d = np.array([1.0, 1.0]) / r2                # up the diagonal: the planks, the plank's slide; the top slides the other way
    n = np.array([-1.0, 1.0]) / r2               # across it
    s_of = lambda p: ((p[..., 0] - w0) + (p[..., 1] - w0)) / r2
    t_of = lambda p: ((w1 - p[..., 0]) + (p[..., 1] - w0)) / r2
    xy = lambda t, s: np.array([w0 + (s - t) / r2 + (w1 - w0) / 2, w0 + (s + t) / r2 - (w1 - w0) / 2])
    quad = lambda ta, tb, sa, sb: np.array([xy(ta, sa), xy(ta, sb), xy(tb, sb), xy(tb, sa)])
    cut = lambda q, win=window: np.array(clip_to([tuple(p) for p in q], win))
    t_lo, t_hi = solve["band"]
    out_tiles = set(solve["out"])
    field = [(f["tile"] in out_tiles, np.array(f["outline"])) for f in scene["field"]]
    bare = lambda pts: np.any([Path(o).contains_points(pts) for is_out, o in field if is_out], axis=0)

    def cover(outline, post):
        seg = np.roll(outline, -1, 0) - outline
        k = np.clip(((post - outline) * seg).sum(1) / (seg * seg).sum(1), 0, 1)
        return float(np.hypot(*(outline + seg * k[:, None] - post).T).min())
    covers = (cover(tile, a), cover(rot(tile, scene["dt"]) + np.array(scene["rel"]), b))
    assert HALF + SLOT / 2 < min(covers) - 1.5, "a slot shows past its tile"

    st, notes = scene["states"], scene["notes"]
    first = lambda text: next(i for i, n_ in enumerate(notes) if text in n_)
    i_not, i_in, i_meshed = first("not quite"), first("Floor held down"), first("Meshed")
    push = max(q[2] for q in st)
    assert push / 2 < HALF

    def poses(ta, tb, sp):
        post_a, post_b = at_a - along * sp / 2, at_b + along * sp / 2
        return rot(tile - a, ta + turn) + post_a, rot(rot(tile, scene["dt"]) + np.array(scene["rel"]) - b, tb + turn) + post_b, post_a, post_b

    # The rail on the diagonal, between the two discs; a short rail behind each.
    mid = (at_a + at_b) / 2
    t_rail = float(t_of(mid))
    t_a, t_b, s_a, s_b = float(t_of(at_a)), float(t_of(at_b)), float(s_of(at_a)), float(s_of(at_b))
    assert abs((t_a - t_rail) + (t_b - t_rail)) < 1e-9 and t_a > t_b
    square = math.degrees(math.acos(float(np.dot(along, d))))                # the axles' line against the diagonal
    reach = t_a - t_rail - RAIL / 2
    flat = reach - FLAT_CLEAR
    half = math.degrees(math.acos(flat / DISC))
    ring = np.radians(np.linspace(half, 360 - half, 60))
    dee = DISC * np.column_stack([np.cos(ring), np.sin(ring)])
    mesh_a, mesh_b = st[i_meshed][0], st[i_meshed][1]
    wrap = lambda v: abs((v + 180) % 360 - 180)
    bulge = lambda off: DISC if off > half else DISC * math.cos(math.radians(half - off))
    away = float(np.dot(-along, n))                                          # of each mm an axle is pushed, how much is away from the rail
    assert away > 0.9 and DISC - reach - away * HALF > 1.0 and away * HALF < STOP - 2.0 and 2 * DISC < apart
    meshed = lambda ta, tb, sp: bulge(wrap(ta - mesh_a)) <= reach + away * sp / 2 and bulge(wrap(tb - mesh_b)) <= reach + away * sp / 2 and away * sp / 2 <= FLAT_CLEAR
    could = [i for i, q in enumerate(st) if meshed(*q)]
    # Two buttons share a slot down the middle of the rail: one beyond the discs toward the far side, one before them.
    need = BUTTON[1] / 2 + 1.5
    edge_in = lambda p: Path(inside).contains_points(p[None] + np.array([[need, 0], [-need, 0], [0, need], [0, -need]])).all()
    far = math.sqrt((DISC + need) ** 2 - (t_a - t_rail) ** 2)                # along the rail from a disc's axle before a button clears it
    S_TOP = max(s for s in np.arange(s_a + far, 140.0, 0.5) if edge_in(xy(t_rail, s)))
    S_LOW = min(s for s in np.arange(s_b - far - TOP, -20.0, -0.5) if edge_in(xy(t_rail, s - TOP)))
    strip = (RAIL - BUTTON[1] - 0.8) / 2                                     # what is left of the rail each side of that slot
    assert strip > 2.0 and S_TOP - S_LOW > 40.0
    rails = [cut(quad(t_rail - RAIL / 2, t_rail + RAIL / 2, -200, S_TOP + BUTTON[1] / 2 + 3.0), inside),                # out to the edge the lid comes in by, and up to the far button
             cut(quad(t_a + DISC + FLAT_CLEAR, t_a + DISC + FLAT_CLEAR + STOP, -200, s_a + DISC + 2), inside),
             cut(quad(t_b - DISC - FLAT_CLEAR - STOP, t_b - DISC - FLAT_CLEAR, -200, s_b + DISC + 2), inside)]

    # The plank and its tab, as bolt.py's.
    press = np.array(solve["pressed_at"])
    s_press, t_mid = float(s_of(press)), (t_lo + t_hi) / 2
    s_joint = s_press + PRESS_FROM_END
    across = np.linspace(t_lo + 0.5, t_hi - 0.5, 9)
    covered = lambda sa, sb: not bare(np.array([xy(t, s) for t in across for s in np.linspace(sa, sb, 9)])).any()
    s_tail = next(s for s in np.arange(s_press - 20.0, s_press - 80.0, -0.5) if covered(s - 0.5, s + BOLT + 0.5))
    assert bare(press[None])[0] and bare(xy(t_mid, s_joint - 1.0)[None])[0], "the plank is not pressed on bare floor"
    s_tab, t_foot = s_press - TAB[0], t_mid - TAB[1]
    assert s_tab - 4.0 > s_tail + 2.0
    tab = quad(t_mid - TAB[2], t_mid + TAB[3], s_tab - 4.0, s_tab + 4.0)
    window_ = quad(t_lo - 0.3, t_hi + 0.3, s_tab + 4.0 + 10.0, s_joint + BOLT + 0.6)
    foot_at = lambda slid, shift: quad(t_foot - FOOT / 2, t_foot + FOOT / 2, s_tab - FOOT / 2 + BOLT * slid - shift, s_tab + FOOT / 2 + BOLT * slid - shift)
    keeper = quad(t_foot - FOOT / 2 - 1.0, t_foot + FOOT / 2 + 1.0, s_tab - FOOT / 2 - 0.3 - 6.0, s_tab - FOOT / 2 - 0.3)
    room = lambda slid: BOLT * slid + 0.3                                    # how far down the diagonal the top can go before the foot meets the keeper
    assert TOP < BOLT and room(1.0) > TOP + 0.5
    assert t_foot + FOOT / 2 + 1.0 < t_b - DISC - FLAT_CLEAR - STOP - 0.5, "the foot is under the rail behind the second disc"

    # The drawer runs through the box from left to right. The tongue under the lid sits in a notch on the
    # diagonal in the top of the drawer's near wall; the top's slide takes it down into a groove along the drawer.
    wall_y = lo + 9.0                                                        # the middle of the drawer's near wall, and of the groove in it
    tongue = np.array([w0 + 46.0, wall_y + TOP / r2])
    assert abs(float(np.dot(tongue - d * TOP - np.array([tongue[0] - TOP / r2, wall_y]), n))) < 1e-9

    # The other two buttons: places whose disc, all the way from the edge the lid comes in by to its home,
    # clears the rails and the keeper, and in its working travel clears the discs and the tongue as well.
    solid = [Path(q) for q in rails] + [Path(keeper)]
    ringed = np.array([[math.cos(v), math.sin(v)] for v in np.linspace(0, 2 * math.pi, 16, endpoint=False)]) * need
    in_deck = Path(inside)

    def clear(p):
        if not edge_in(p) or not edge_in(p - d * TOP):
            return False
        for k in np.arange(0.0, 120.0, 1.5):                                 # down the diagonal to the edge
            c = p - d * k
            if not in_deck.contains_point(c):
                break
            pts = np.vstack([c + ringed, c[None]])
            if any(q.contains_points(pts).any() for q in solid):
                return False
            if k <= TOP + 1.5:
                for post, way in ((at_a, -1.0), (at_b, 1.0)):
                    for e in (0.0, HALF):
                        if np.hypot(*(c - (post + along * way * e))) < DISC + need:
                            return False
                if np.hypot(*(c - (tongue - d * TOP / 2))) < need + TONGUE + TOP / 2:
                    return False
        return True
    centre = np.array([(lo + hi) / 2, (lo + hi) / 2])
    ok = [p for p in (np.array([x, y]) for x in np.arange(lo + 3, hi - 3, 1.0) for y in np.arange(lo + 3, hi - 3, 1.0)) if clear(p)]
    assert len(ok) > 20, "no room for buttons"
    on_rail = [xy(t_rail, S_TOP), xy(t_rail, S_LOW)]

    def inside_by(four):
        ring_ = sorted(four, key=lambda p: math.atan2(p[1] - centre[1], p[0] - centre[0]))
        least = 1e9
        for p, q in zip(ring_, ring_[1:] + ring_[:1]):
            e = np.array(q) - np.array(p)
            least = min(least, float(e[0] * (centre - np.array(p))[1] - e[1] * (centre - np.array(p))[0]) / float(np.hypot(*e)))
        return least
    from itertools import combinations
    ways = [np.array([math.cos(v), math.sin(v)]) for v in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    rim = {tuple(max(ok, key=lambda p: float(np.dot(p - centre, w)))) for w in ways}
    pair = max(combinations(sorted(rim), 2), key=lambda two: inside_by([tuple(q) for q in on_rail] + list(two)))
    buttons = on_rail + [np.array(p) for p in pair]
    held = inside_by([tuple(p) for p in buttons])
    assert held > 5.0, "the buttons are all to one side of the lid's middle"

    stopped = buttons[1:]                                                    # the far button on the rail has the near one between it and the edge: no plug can reach it

    def lane(p):
        """From a button's home down the diagonal to the deck's edge."""
        k = next(k for k in np.arange(0.0, 200.0, 0.25) if not in_deck.contains_point(p - d * k))
        return p - d * k
    stance = min(float(np.hypot(*(p - q))) for i, p in enumerate(buttons) for q in buttons[i + 1:])

    # The states: (degrees, degrees, mm pushed apart, plank 0..1 slid, pressed, note)
    states = []
    for i in range(0, i_not, 2):
        states.append((*st[i], 0.0, 0, notes[i] if i > 40 else "The top is held down by four buttons, and from sliding by two locks. " + notes[i]))

    def hold(count, note, slid=None, mark=None):
        q = states[-1]
        for f in range(count):
            t = (f + 1) / count
            states.append((q[0], q[1], q[2], q[3] if slid is None else slid[0] + (slid[1] - slid[0]) * t, q[4] if mark is None else mark, note))
    hold(10, "...but not quite: they touch, a little short of meshing")
    for i in range(i_in, i_meshed):
        states.append((*st[i], 0.0, 0, f"Pull the tiles apart off their magnets, {push / 2:.1f} mm each, turn both in, and let them home"))
    hold(12, "Meshed: both flats face the rail, which lies on the diagonal. The plank's foot still stands against its keeper")
    hold(8, "Press the plank's end...", mark=1)
    hold(12, "...and slide it up the diagonal, under its neighbour: its foot backs away from the keeper", slid=(0.0, 1.0))
    hold(10, "Both locks are open. The top will not go straight, either way: the buttons' slots are on the diagonal", slid=(1.0, 1.0))
    n_solved = len(states)
    frames = []
    PT = 0.27 * 17.0 * 72 / (hi + 26 - lo + 14)

    def capsule(ax, p0, p1, wide, **kw):
        e = np.array([p0, p1])
        ax.plot(e[:, 0], e[:, 1], lw=wide * PT, solid_capstyle="round", **kw)

    def draw(state, shift=0.0, pull=0.0, note=None, plugs=True):
        ta, tb, sp, slid, mark, text = state
        fig = plt.figure(figsize=(17.0, 6.0), dpi=78)
        move = -d * shift
        A, B, post_a, post_b = poses(ta, tb, sp)
        go = d * BOLT * slid
        tiles_ok, plank_ok = meshed(ta, tb, sp), room(slid) > TOP
        for col, title in enumerate(("What is seen", "Under the floor: slots, magnets, the plank's tab and window", "The deck: rails, buttons in slots run out to the edge, plugs (blue)")):
            ax = fig.add_axes([0.005 + 0.275 * col, 0.20, 0.27, 0.74])
            ax.set_xlim(lo - 14, hi + 26)
            ax.set_ylim(lo - 10, hi + 8)
            ax.set_aspect("equal")
            ax.axis("off")
            ax.text((lo + hi) / 2, hi + 3.5, title, ha="center", fontsize=10, color="#333")
            # The drawer, through the box from side to side, and the box.
            ax.fill([lo + pull, hi + pull, hi + pull, lo + pull], [lo + 5, lo + 5, hi - 5, hi - 5], color="#8a5a34", ec="#3a2414", lw=0.8, zorder=0)
            ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#5a3c22" if col < 2 else "#f3efe6", ec="#2a1a0c", lw=0.8, zorder=1)
            if pull and col == 0:
                ax.annotate("", xy=(lo + pull - 1, (lo + hi) / 2), xytext=(lo - 13, (lo + hi) / 2), arrowprops=dict(arrowstyle="-|>", color="#3a2414", lw=1.8), zorder=20)
            box = plt.Rectangle((w0 + move[0], w0 + move[1]), w1 - w0, w1 - w0, transform=ax.transData)
            if col < 2:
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
                for g in np.arange(s_tail + 6.0, s_joint - 2.0, 9.0):
                    e = np.array([xy(t_mid - 2.5, g), xy(t_mid + 2.5, g)]) + go + move
                    ax.plot(e[:, 0], e[:, 1], color="#6b5230", lw=0.8, zorder=2.3)[0].set_clip_path(box)
                ax.fill(*(after + move).T, color="#d9c39a", ec="#6b5230", lw=0.7, zorder=2.4)
                if mark:
                    ax.add_patch(Circle(press + go + move, 2.6, color="#3a2414", alpha=0.35, zorder=2.5))
            elif col == 1:
                ax.fill(*(after + move).T, color="#efe3c4", ec="#a08a5a", lw=0.7, zorder=2.2)
                ax.fill(*(cut(window_) + move).T, color="#9fc3d8", ec="#35556e", lw=0.7, alpha=0.5, zorder=2.3)
                ax.fill(*(cut(plank) + move).T, color="#e7d3a4", ec="#6b5230", lw=0.9, alpha=0.85, zorder=2.4)
                ax.fill(*(tab + go + move).T, color="#8fc08a", ec="#2f6b2a", lw=1.0, alpha=0.8, zorder=4)
                for p0, way in ((at_a, -1.0), (at_b, 1.0)):
                    capsule(ax, p0 + move, p0 + along * way * HALF + move, SLOT, color="#1e4f8a", alpha=0.45, zorder=5)
                    c0 = p0 - along * way * (AXLE / 2 + WEB)
                    q = np.array([c0 - perp * MAGNET[0] / 2, c0 + perp * MAGNET[0] / 2, c0 + perp * MAGNET[0] / 2 - along * way * MAGNET[1], c0 - perp * MAGNET[0] / 2 - along * way * MAGNET[1]]) + move
                    ax.fill(q[:, 0], q[:, 1], color="#8a2f2f", ec="#3a1010", lw=0.6, zorder=9.5)
                for p in buttons:
                    ax.add_patch(Circle(p + move, BUTTON[0] / 2, color="#6b5230", zorder=6))
            else:
                # Fixed to the box: the rails with the discs' bites, the keeper, the buttons' slots, the drawer below.
                gx = np.array([[lo + pull, wall_y], [hi + pull, wall_y]])
                ax.plot(gx[:, 0], gx[:, 1], color="#9fc3d8", lw=(TONGUE + 0.6) * PT, zorder=1.5, solid_capstyle="butt")
                capsule(ax, np.array([tongue[0] - TOP / r2 + pull, wall_y]), tongue + d * 1.0 + np.array([pull, 0.0]), TONGUE + 1.2, color="#5f93b3", zorder=1.6)
                for q in rails:
                    ax.fill(*q.T, color="#8a5a34", ec="#3a2414", lw=0.9, zorder=4)
                for p0, way in ((at_a, -1.0), (at_b, 1.0)):
                    capsule(ax, p0, p0 + along * way * HALF, 2 * DISC + 0.8, color="#f3efe6", zorder=4.1)
                for p in buttons:                                             # each slot runs out to the edge the lid came in by
                    capsule(ax, p, lane(p), BUTTON[1] + 0.8, color="#d8cdb8", zorder=4.2)
                    capsule(ax, p, lane(p), BUTTON[0] + 0.6, color="#a89a80", zorder=4.3)
                if plugs:                                                     # slid in from the edge and glued, once the lid is in: the stops
                    for p0, wide in [(p, BUTTON[1] + 0.8) for p in stopped] + [(xy(t_foot, s_tab - FOOT / 2 - 0.3 + TOP + BUTTON[1] / 2 + 0.3), FOOT + 2.0)]:
                        c = p0 - d * (TOP + BUTTON[1] / 2 + 0.3)
                        e = lane(c)
                        q = np.array([c + n * wide / 2, c - n * wide / 2, e - n * wide / 2, e + n * wide / 2])
                        ax.fill(q[:, 0], q[:, 1], color="#2f6f8f", ec="#173847", lw=0.9, zorder=4.6)
                for p in buttons:
                    ax.add_patch(Circle(p + move, BUTTON[1] / 2, color="#c9a56a", ec="#3a2414", lw=0.8, alpha=0.9, zorder=6))
                for post, turned, face in ((post_a, ta - mesh_a, -45), (post_b, tb - mesh_b, 135)):
                    ax.fill(*(rot(dee, face + turned) + post + move).T, color="#8fc08a" if tiles_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
                ax.fill(*foot_at(slid, shift).T, color="#8fc08a" if plank_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
                tg = tongue + move
                ax.fill([tg[0] - TONGUE / 2, tg[0] + TONGUE / 2, tg[0] + TONGUE / 2, tg[0] - TONGUE / 2], [tg[1] - TONGUE / 2, tg[1] - TONGUE / 2, tg[1] + TONGUE / 2, tg[1] + TONGUE / 2],
                        color="#8fc08a" if shift > TOP - 0.05 else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=7)
            if col == 1:
                ax.fill(*(foot_at(slid, 0.0) + move).T, color="#8fc08a" if plank_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
            for is_out, o in field:
                if col == 0 and not is_out:
                    ax.fill(*(o + move).T, color="#ecd9b4", ec="#8a6a40", lw=0.4, zorder=3)
                elif col == 1:
                    ax.plot(*(np.vstack([o, o[:1]]) + move).T, color="#cfc8ba", lw=0.4, zorder=3)
            if col < 2:
                for _, pts, _ in frame():
                    ax.fill(*(np.array(pts) + move).T, color="#6b3f22" if col == 0 else "#e2d8c6", ec="#3a2414" if col == 0 else "#b5aa94", lw=0.6, zorder=8)
            for pts, post, colour in ((A, post_a, "#b5622f"), (B, post_b, "#e6c98f")):
                if col == 0:
                    ax.fill(*(pts + move).T, color=colour, ec="#3a1e08", lw=1.0, alpha=0.95, zorder=9)
                else:
                    ax.plot(*(np.vstack([pts, pts[:1]]) + move).T, color="#8a6a40", lw=0.8, ls=(0, (3, 2)), zorder=9)
                ax.add_patch(Circle(post + move, AXLE / 2, color="#3a2414", zorder=10))
        # A button, cut through, heights four times over.
        sx = fig.add_axes([0.835, 0.34, 0.16, 0.50])
        Z = 4.0
        sx.set_xlim(-11, 11)
        sx.set_ylim(-(FLOOR + 2 * DECK + 2.5) * Z, 3.0 * Z)
        sx.axis("off")
        sx.set_title("A button, cut through\n(heights four times over)", fontsize=9.5, color="#333")
        rect = lambda x0, x1, z0, z1, **kw: sx.fill([x0, x1, x1, x0], [z0 * Z, z0 * Z, z1 * Z, z1 * Z], **kw)
        off = -shift / 2                                                       # drawn at half the top's slide, to fit
        rect(-11 + off, 11 + off, -FLOOR, 0, color="#d9c39a", ec="#6b5230", lw=0.7)
        for x0, x1 in ((-11, -BUTTON[0] / 2 - 0.3 - TOP / 2), (BUTTON[0] / 2 + 0.3, 11)):
            rect(x0, x1, -FLOOR - DECK, -FLOOR, color="#8a5a34", ec="#3a2414", lw=0.7)
        for x0, x1 in ((-11, -BUTTON[1] / 2 - 0.4 - TOP / 2), (BUTTON[1] / 2 + 0.4, 11)):
            rect(x0, x1, -FLOOR - 2 * DECK, -FLOOR - DECK, color="#7a4c2a", ec="#3a2414", lw=0.7)
        rect(-BUTTON[0] / 2 + off, BUTTON[0] / 2 + off, -FLOOR - DECK - 0.1, -FLOOR, color="#6b5230", zorder=4)
        rect(-BUTTON[1] / 2 + off, BUTTON[1] / 2 + off, -FLOOR - 2 * DECK + 0.2, -FLOOR - DECK - 0.1, color="#c9a56a", ec="#3a2414", lw=0.8, zorder=4)
        sx.text(0, 1.0 * Z, "the lid's floor", ha="center", fontsize=8, color="#444")
        sx.text(0, -(FLOOR + 2 * DECK + 1.6) * Z, "the deck's two layers, glued to the box:\nthe disc is under the upper one", ha="center", fontsize=8, color="#444")
        yes = lambda ok_: ("yes", "#2f6b2a") if ok_ else ("no", "#a03a2a")
        for x, label, ok_ in ((0.24, "tiles meshed and home:", tiles_ok), (0.42, "plank slid:", plank_ok)):
            word, colour = yes(ok_)
            fig.text(x, 0.155, label, ha="right", fontsize=11, color="#333")
            fig.text(x + 0.006, 0.155, word, ha="left", fontsize=11, color=colour, weight="bold")
        both = tiles_ok and plank_ok
        if not plugs:
            both = False
        fig.text(0.62, 0.155, ("the drawer can be pushed through" if shift > TOP - 0.05 else "the top can slide, on the diagonal") if both else "the top is held", ha="center", fontsize=11.5, color="#2f6b2a" if both else "#a03a2a", weight="bold")
        fig.text(0.5, 0.085, note or text, ha="center", va="center", fontsize=11.5, color="#222")
        fig.text(0.5, 0.035, f"tiles {sp / 2:.2f} mm each from home, plank slid {BOLT * slid:.2f} mm, top slid {shift:.2f} mm, drawer {pull:.0f} mm", ha="center", va="center", fontsize=8.5, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").quantize(56, dither=Image.Dither.NONE))
        plt.close(fig)
    # First, how it goes together: the lid, with everything on it, slides into the finished deck from the corner.
    built = (mesh_a, mesh_b, 0.0, 0.0, 0, "")
    for t in range(15, -1, -1):
        draw(built, shift=ENTER * t / 15, plugs=False, note="How it goes together: the deck is finished first, and the lid slides into it from the corner, every slot open at that edge")
    for _ in range(6):
        frames.append(frames[-1])
    for _ in range(14):
        draw(built, note="Then a plug is slid into each slot from the edge and glued, and one behind the plank's foot, which is its keeper. The plugs are the stops")
    n_built = len(frames)
    for q in states:
        draw(q)
    last = states[-1]
    for t in range(1, 13):
        draw(last, shift=TOP * t / 12, note=f"The top slides {TOP:g} mm down the diagonal, as far as the foot has backed off: the flats run along the rail, the buttons along their slots")
    for _ in range(8):
        frames.append(frames[-1])
    for t in range(1, 15):
        draw(last, shift=TOP, pull=PUSHED * t / 14, note="The tongue has left its notch for the groove along the drawer. Push the drawer's other end, and it comes out of this one")
    for _ in range(12):
        frames.append(frames[-1])
    for t in range(13, -1, -1):
        draw(last, shift=TOP, pull=PUSHED * t / 14, note="To reset: the drawer back until both ends are flush...")
    for t in range(11, -1, -1):
        draw(last, shift=TOP * t / 12, note="...the top back up the diagonal...")
    for t in range(9, -1, -1):
        draw((*last[:3], t / 10, 1, ""), note="...the plank back, and its end comes up...")
    for i in range(i_meshed - 1, i_in - 1, -2):
        draw((*st[i], 0.0, 0, "...and the tiles pulled apart and turned out"))
    for _ in range(12):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "deck.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    numbers = {"axle": AXLE, "half": HALF, "push": push, "rail": RAIL, "disc": DISC, "flat": flat, "square": square, "away": away, "bite_pushed": DISC - reach - away * HALF,
               "could_slide": [could[0], could[-1], len(could)], "meshed_from": i_meshed, "states": len(st),
               "bolt": BOLT, "top": TOP, "slide_angle": 225.0, "room": room(1.0), "leaf": LEAF,
               "buttons": [[float(v) for v in p] for p in buttons], "on_rail": 2, "strip": strip, "plugs": len(stopped) + 1, "enters": "from the lower left corner, up the diagonal", "built_frames": n_built, "button": list(BUTTON), "stance": stance, "held": held, "places": len(ok), "deck": 2 * DECK,
               "tongue": [float(v) for v in tongue], "notch": TOP, "drawer_through": True, "spring": False, "pushed": PUSHED,
               "solved_at": n_solved, "frames": len(frames), "ms": MS}
    with open(os.path.join(OUT, "deck.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"the axles' line is at {square:.0f}\N{DEGREE SIGN} to the diagonal; discs' flats {flat:.1f} mm from their axles, {DISC - reach - away * HALF:.1f} mm of bite left with an axle pushed out")
    print("buttons at " + ", ".join(f"({p[0]:.0f}, {p[1]:.0f})" for p in buttons) + f"; the nearest two {stance:.0f} mm apart, the lid's middle {held:.0f} mm inside them; {len(ok)} places were clear")
    print(f"the top slides {TOP:g} of the {room(1.0):.1f} mm the foot leaves it; {len(frames)} frames")


if __name__ == "__main__":
    main()
