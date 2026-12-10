"""The stack, reset: no buttons; a sliding dovetail under the sub floor holds the top on.

    python3 examples/lid-sizes/stack.py        # after mesh.py and movie.py

The owner, 2026-12-10, on `deck.py`: "Reset- we don't need buttons",
and the stack from the top:

1. rotating pieces
2. fixed pieces ("what I have called the deck")
3. plank layer
4. sub floor
5. mechanism layer "where the D shaped disks slide along a rail"
6. "That rail is glued to another sub sub floor"

"Add a sliding dovetail made of three dovetail rails one glued to
bottom of sub floor and mating 2 glued to sub sub floor", and
"Everything above sub sub floor will slide apart until the assembly is
lowered into the box".

Drawn here, and mine where it goes past those words:

- The two dovetail rails glued to the sub sub floor ARE the rail the
  discs slide along: their outer faces are what the flats face, and
  the third rail, glued under the sub floor, runs between them. Not
  what was said, which has a rail and a dovetail. The reason: every
  part in the mechanism layer has to lie along the diagonal, and
  across it the lanes are taken (a stop rail, a disc, the rail, a
  disc, a stop rail, the plank's foot, the drawer's rail) from one
  corner nearly to the other. The rail's own lane is the only one
  through the middle of the lid; a separate dovetail fits only in the
  lower right corner, 30 mm long and 50 mm off centre.
- The rail under the sub floor is in two lengths, one each side of the
  discs, which turn through its lane.
- Everything above the sub sub floor slides on from the upper right,
  down the diagonal, the way the top slides to open. That end because
  the plank's foot has to arrive at its keeper, not pass it. The two
  tiles are held meshed while it goes on, or their discs foul the rail.
- The box's walls are the stops: the sub floor sits inside them,
  against the upper and right walls, with the top's travel to spare at
  the lower and left ones.
- The drawer, in the owner's words the same day: it "is not full
  width"; it slides between walls of its own and "another wall outside
  that", and those outer walls "are in fact what the sub floor gets
  glued to" (read here as the sub sub floor, the one that is fixed).
  "The sub floor sits into the box. The top sits on top of the box."
  It "can have multiple false backs. The actual back, the one you
  could see from inside the drawer, there's a tab from the sub floor
  that keeps it from coming out too far", and the false back behind
  it has "an angled slot" with "a rail in that slot that keeps it from
  moving at all" until "that rail is displaced". Then: "if the drawer
  front went all the way to the edges, then we wouldn't have to push
  from the back to open it".
- So: the front is the box's whole face and is pulled by its edges;
  the box's back is closed.
- Then, asked whether the notch could also keep the top from sliding
  back while the drawer is out, I offered two ways, and the owner:
  "whichever one is less complicated, as long as the drawer is large
  enough to hold one piece. And it can't be tight, because we may put
  that piece in a little satin bag if we do a deluxe version". The
  less complicated: no false back at all. The angled notch is in the
  top edge of one side wall (3/32 in, the thickness the owner gave the
  false back). The rail hangs from the sub floor through a slot in
  the sub sub floor, its faces along the drawer and its ends on the
  diagonal; the top's slide carries it sideways out of the notch into
  a pocket in the fixed wall. With the drawer out, the wall's
  unbroken top is beside the rail and the top cannot slide back. The
  rail is glued in from below once the stack is together, after which
  the stack no longer slides apart even out of the box.
- The drawer goes into the box before the sub sub floor is glued
  down, and the tab then keeps it there for good.
- The tiles, magnets, discs, plank, foot and keeper are `deck.py`'s
  and `bolt.py`'s.

Mine, none of it agreed: every size, the dovetail's angle, the two
rails doing both jobs, where the rail and its notch are. Not designed:
nothing that this script draws; the drawer is 16 mm deep inside, a guess
at a piece in a bag, to be tried.

Writes out/stack.gif and out/stack.json, whose `plan` is every part's
outline at home and meshed: `build.py` makes the stack solid from it.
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
DISC, RAIL, STOP, FLAT_CLEAR = 11.0, 16.0, 4.0, 0.4   # the D discs, the rail between them (two dovetail rails and the third between), the rail behind each, and the flat's clearance
ENTER = 24.0                                    # how far out the top is drawn starting from, to show it sliding on
MAGNET = (25.4 / 8, 25.4 / 4)
WEB = 0.5
BOLT = 5.0                                      # how far the plank slides up the diagonal
TOP = 4.5                                       # how far the top slides down it: less than the plank's slide
FOOT = 5.0                                      # the foot under the tab, square to the diagonal
LEAF = 45.0
TAB = (LEAF + 4.0, 8.0, 13.0, 8.0)
PRESS_FROM_END = 5.0
WIDE = 12.0
MECH = 25.4 / 8                                 # the mechanism layer: the discs and the three dovetail rails
SUBSUB = 25.4 / 8                               # the sub sub floor
SLOPE = 20.0                                    # the dovetail's faces, from square
WIDE_RAIL = 8.0                                 # the rail under the sub floor, at its wide (lower) face
PLAY = 0.15                                     # between that rail and each of its neighbours
WALL = 3.0
INNER = 6.0                                     # the fixed walls each side of the drawer, which the sub sub floor is glued to
DWALL = 3.0                                     # the drawer's own walls, front and floor
BACK = 25.4 / 8                                 # the drawer's real back
SIDE = 25.4 * 3 / 32                            # the drawer's side wall with the notch in it: the 3/32 in the owner gave the false back, which this replaces
BLADE = (2.4, 6.0)                              # the rail under the sub floor that sits in the side wall's angled notch: its thickness across the drawer, its width across the diagonal
DROP = 5.0                                      # how far that rail hangs below the sub sub floor
TRAVEL = 40.0                                   # how far the drawer comes out before its real back meets the fixed tab
DEPTH = 16.0                                    # the drawer's walls above its floor. Mine: a 5/32 in piece in a bag is perhaps 8 mm, and a fingertip has to get under it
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
    inside = [(lo + WALL, lo + WALL), (w1, lo + WALL), (w1, w1), (lo + WALL, w1)]      # the sub sub floor, inside the box's walls: 3 mm at the lower and left sides, the frame's own width at the other two, so that the sub floor stays inside the frame's window there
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
    # The dovetail, in the rail's own lane. Two rails glued to the sub sub floor, their outer faces the rail the
    # flats face; the third, glued under the sub floor, between them, in two lengths, one each side of the discs.
    under = MECH * math.tan(math.radians(SLOPE))                             # how far each face leans over
    neck = WIDE_RAIL - 2 * under                                             # the hanging rail's glued face
    glued = RAIL / 2 - WIDE_RAIL / 2 - PLAY                                  # each standing rail's glued face
    assert neck > 4.0 and glued > 3.5 and under > 1.0
    gap = TOP / r2 + 0.3                                                     # what the sub floor leaves at the lower and left walls
    sub = [(lo + WALL + gap, lo + WALL + gap), (w1 - 0.2, lo + WALL + gap), (w1 - 0.2, w1 - 0.2), (lo + WALL + gap, w1 - 0.2)]

    def span(ta, tb, region, sa=-200.0, sb=200.0):
        """A rail across the diagonal from ta to tb, as long as fits in the region between sa and sb, its ends square."""
        fits = [s for s in np.arange(-40.0, 160.0, 0.25) if sa <= s <= sb and Path(region).contains_points(np.array([xy(ta, s), xy(tb, s)]), radius=-0.3).all()]
        return quad(ta, tb, fits[0], fits[-1])
    swing = math.sqrt((DISC + 0.6) ** 2 - (t_a - t_rail - WIDE_RAIL / 2) ** 2)
    s_up, s_down = max(s_a, s_b) + swing, min(s_a, s_b) - swing - HALF
    hanging = [span(t_rail - WIDE_RAIL / 2, t_rail + WIDE_RAIL / 2, sub, sa=s_up), span(t_rail - WIDE_RAIL / 2, t_rail + WIDE_RAIL / 2, sub, sb=s_down)]
    standing = [span(t_rail - RAIL / 2, t_rail - WIDE_RAIL / 2 - PLAY, inside), span(t_rail + WIDE_RAIL / 2 + PLAY, t_rail + RAIL / 2, inside)]
    rails = standing + [span(t_a + DISC + FLAT_CLEAR, t_a + DISC + FLAT_CLEAR + STOP, inside, s_a - DISC - TOP - 3, s_a + DISC + 2),
                        span(t_b - DISC - FLAT_CLEAR - STOP, t_b - DISC - FLAT_CLEAR, inside, s_b - DISC - TOP - 3, s_b + DISC + 2)]

    def grip(shift):
        """The least length, of the two hanging lengths and their two sides, that lies under a standing rail's lip."""
        least, run = 1e9, np.arange(-20.0, 140.0, 0.25)
        for piece in hanging:
            for side, post in ((1.0, at_a), (-1.0, at_b)):
                mine = Path(piece - d * shift).contains_points(np.array([xy(t_rail + side * (WIDE_RAIL / 2 - 0.3), s) for s in run]))
                lip = np.array([xy(t_rail + side * (WIDE_RAIL / 2 + PLAY + 0.3), s) for s in run])
                theirs = Path(inside).contains_points(lip) & (np.hypot(*(lip - post).T) > DISC + 0.4)
                least = min(least, 0.25 * int((mine & theirs).sum()))
        return least
    assert grip(0.0) > 15.0 and grip(TOP) > 15.0, "too little dovetail"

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

    # The drawer, as the owner has it: narrower than the box, between two fixed walls that the sub sub floor is
    # glued to. Its front covers the box's whole face, so it is pulled by its edges and the box's back is closed.
    # The lock is the simpler of two offered: an angled notch in the top edge of one side wall, with a rail hanging
    # from the sub floor in it. The top's slide carries the rail out sideways into a pocket in the fixed wall; as
    # the drawer comes out the unbroken top of its wall runs past the rail, so the top cannot slide back until the
    # drawer is home. No false back. The back meets a tab fixed under the sub sub floor, and that is as far as it comes.
    piece = min((np.ptp(rot(tile, v), axis=0) for v in np.arange(0.0, 180.0, 0.5)), key=lambda e: e[0] * e[1])     # the smallest rectangle a tile lies in
    y_lo, y_hi = lo + WALL + INNER + 0.3, w1 - INNER - 0.3            # the drawer, outside
    tall = BLADE[1] * r2                                                     # the rail's length along the drawer

    def blade(c, grow=0.0):
        """The rail's footprint: faces along the drawer, ends on the diagonal."""
        h, half_ = BLADE[0] / 2 + grow, tall / 2 + grow * r2
        return np.array([c + (-h - half_, -h), c + (-h + half_, -h), c + (h + half_, h), c + (h - half_, h)])
    x_back = lo + WALL + 0.5                                                 # the drawer's back, its rear face
    wall_y = y_lo + SIDE / 2                                                 # the middle of the notched side wall
    fixed_ = [Path(q) for q in rails] + [Path(keeper)]
    riding = [Path(q) for q in hanging] + [Path(np.vstack([foot_at(0.0, 0.0)[:2], foot_at(1.0, 0.0)[2:]]))]

    def free(c):
        for k in np.linspace(0.0, TOP, 6):
            q = blade(c - d * k, 2.0)
            pts = np.vstack([q + (r - q) * f for r in np.roll(q, -1, 0)[None] for f in np.linspace(0, 1, 7)[:, None, None]]).reshape(-1, 2)
            if not Path(inside).contains_points(pts).all() or any(g.contains_points(pts).any() for g in fixed_) or any(g.contains_path(Path(q)) or Path(q).contains_points(g.vertices).any() for g in fixed_):
                return False
        q = blade(c, 2.0)
        pts = np.vstack([q + (np.roll(q, -1, 0) - q) * f for f in np.linspace(0, 1, 7)[:, None, None]]).reshape(-1, 2)
        if not Path(sub).contains_points(pts).all() or any(g.contains_points(pts).any() or Path(q).contains_points(g.vertices).any() for g in riding):
            return False
        if min(np.hypot(*(pts - at_a).T).min(), np.hypot(*(pts - at_b).T).min()) < DISC + HALF + 0.5:
            return False
        return True
    x_first = x_back + TRAVEL + TOP / r2 + tall / 2 + BLADE[0] / 2 + 1.5      # far enough forward that the wall is still beside the rail with the drawer right out
    spots = [np.array([x, wall_y]) for x in np.arange(x_first, hi - DWALL - tall / 2 - 3.0, 0.5) if free(np.array([x, wall_y]))]
    assert spots, "nowhere for the rail over the side wall"
    tongue = spots[0]
    leaves = TOP / r2 - BLADE[0] / 2 - SIDE / 2                              # between the rail, displaced, and the side wall's outer face
    assert leaves > 0.7, "the rail does not leave the notch"
    beside = float(tongue[0] - TOP / r2 - tall / 2 - BLADE[0] / 2 - (x_back + TRAVEL))      # of the wall behind the displaced rail, with the drawer right out
    assert beside > 1.0, "the wall runs out from beside the rail"
    pocket = INNER - (TOP / r2 + BLADE[0] / 2 - SIDE / 2 - 0.3 + 0.5)        # what is left of the fixed wall behind the rail's pocket
    assert pocket > 2.0
    x_tab = x_back + BACK + TRAVEL                                           # the fixed tab's rear face
    assert x_tab + DWALL + 0.5 < hi - DWALL, "the tab is past the drawer's front"
    cavity = hi - DWALL - (x_back + BACK)
    assert TRAVEL > max(piece) + 8.0 and y_hi - y_lo - SIDE - DWALL > 2 * min(piece), "the drawer is tight for a piece in a bag"

    # The states: (degrees, degrees, mm pushed apart, plank 0..1 slid, pressed, note)
    states = []
    for i in range(0, i_not, 2):
        states.append((*st[i], 0.0, 0, notes[i] if i > 40 else "In the box. The dovetail holds the top down; two locks hold it from sliding. " + notes[i]))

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
    hold(10, "Both locks are open. The top will not go straight, either way: the dovetail is on the diagonal", slid=(1.0, 1.0))
    n_solved = len(states)
    frames = []
    PT = 0.27 * 17.0 * 72 / (hi + 26 - lo + 14)

    def capsule(ax, p0, p1, wide, **kw):
        e = np.array([p0, p1])
        ax.plot(e[:, 0], e[:, 1], lw=wide * PT, solid_capstyle="round", **kw)

    def draw(state, shift=0.0, pull=0.0, note=None, stage=2):
        """stage 0: sliding on, out of the box, no tongue yet; 1: together, the tongue glued in from below; 2: in the box."""
        ta, tb, sp, slid, mark, text = state
        fig = plt.figure(figsize=(17.0, 7.8), dpi=78)
        Y = lambda v: 0.23 + 0.77 * v
        move = -d * shift
        A, B, post_a, post_b = poses(ta, tb, sp)
        go = d * BOLT * slid
        tiles_ok, plank_ok = meshed(ta, tb, sp), room(slid) > TOP
        boxed = stage == 2
        for col, title in enumerate(("What is seen", "Plank layer and sub floor: slots, magnets, the plank's tab", "Mechanism layer, on the sub sub floor")):
            ax = fig.add_axes([0.003 + 0.25 * col, Y(0.20), 0.247, 0.77 * 0.72])
            ax.set_xlim(lo - 14, hi + 26)
            ax.set_ylim(lo - 10, hi + 19)
            ax.set_aspect("equal")
            ax.axis("off")
            fig.text(0.003 + 0.25 * col + 0.1235, Y(0.955), title, ha="center", fontsize=10, color="#333")
            if boxed:                                                         # the drawer, between its two fixed walls, and the box
                ax.fill([lo + WALL + 0.5 + pull, hi + pull, hi + pull, lo + WALL + 0.5 + pull], [y_lo, y_lo, y_hi, y_hi], color="#8a5a34", ec="#3a2414", lw=0.8, zorder=0)
                ax.fill([lo, hi - DWALL, hi - DWALL, lo], [lo, lo, hi, hi], color="#5a3c22", ec="#2a1a0c", lw=0.8, zorder=1)
                ax.fill([hi - DWALL + pull, hi + pull, hi + pull, hi - DWALL + pull], [lo, lo, hi, hi], color="#7a4c2a", ec="#2a1a0c", lw=0.8, zorder=1.05)      # the drawer's front, the box's whole face
                if pull and col == 0:
                    ax.annotate("", xy=(hi + pull + 13, (lo + hi) / 2), xytext=(hi + pull + 1, (lo + hi) / 2), arrowprops=dict(arrowstyle="-|>", color="#3a2414", lw=1.8), zorder=20)
            ax.fill(*np.array(inside).T, color="#f3efe6", ec="#8a7a60", lw=0.8, zorder=1.1)      # the sub sub floor
            box = plt.Rectangle((w0 + move[0], w0 + move[1]), w1 - w0, w1 - w0, transform=ax.transData)
            if col < 2:
                ax.fill(*(np.array([[lo, lo], [hi, lo], [hi, hi], [lo, hi]]) + move).T, color="#6e5a3a" if col == 0 else "#f3efe6", ec="#8a7a60", lw=0.6, zorder=2)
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
                for q in hanging:                                             # the rail glued under the sub floor, seen through it
                    ax.plot(*(np.vstack([q, q[:1]]) + move).T, color="#b08a4a", lw=0.9, ls=(0, (3, 2)), zorder=5)
            else:
                # Glued to the sub sub floor: the two dovetail rails (which are the rail), the two behind the discs, the keeper.
                seen = plt.Rectangle((lo + WALL, lo + WALL), w1 - lo - WALL, w1 - lo - WALL, transform=ax.transData)
                if boxed:                                                     # under the sub sub floor: the fixed walls and the tab, the drawer's backs
                    for ya, yb in ((lo + WALL, lo + WALL + INNER), (w1 - INNER, w1)):
                        ax.fill([lo, hi, hi, lo], [ya, ya, yb, yb], color="#d9d0bf", ec="#a89a80", lw=0.5, hatch="////", zorder=1.2).__getitem__(0).set_clip_path(seen)
                    hole = blade(tongue - d * TOP, 0.5)
                    ax.fill(*hole.T, color="#f3efe6", ec="#a89a80", lw=0.5, zorder=1.25)[0].set_clip_path(plt.Rectangle((lo, lo + WALL), hi - lo, INNER, transform=ax.transData))   # the pocket in the fixed wall
                    for ya, yb, colour in ((y_lo, y_lo + SIDE, "#6fa3c4"), (y_hi - DWALL, y_hi, "#b9d3e2")):
                        ax.fill([x_back + pull, hi - DWALL + pull, hi - DWALL + pull, x_back + pull], [ya, ya, yb, yb], color=colour, ec="#35556e", lw=0.6, zorder=1.3)[0].set_clip_path(seen)
                    ax.fill([x_back + pull, x_back + BACK + pull, x_back + BACK + pull, x_back + pull], [y_lo, y_lo, y_hi, y_hi], color="#b9d3e2", ec="#35556e", lw=0.6, zorder=1.3)[0].set_clip_path(seen)
                    ax.fill(*(blade(tongue, 0.3) + (pull, 0.0)).T, color="#f3efe6", ec="#35556e", lw=0.6, zorder=1.4)[0].set_clip_path(seen)      # the angled notch
                    ax.fill([x_tab, x_tab + DWALL, x_tab + DWALL, x_tab], [y_lo + 14, y_lo + 14, y_hi - 14, y_hi - 14], color="#5a3c22", ec="#2a1a0c", lw=0.6, zorder=1.5)
                slot = np.vstack([blade(tongue - d * TOP, 0.4)[[0, 1]], blade(tongue, 0.4)[[1, 2, 3]], blade(tongue - d * TOP, 0.4)[[3]]])
                ax.plot(*np.vstack([slot, slot[:1]]).T, color="#35556e", lw=0.9, zorder=1.6)          # the rail's slot through the sub sub floor
                for q in rails:
                    ax.fill(*q.T, color="#8a5a34", ec="#3a2414", lw=0.9, zorder=4)
                ax.fill(*keeper.T, color="#8a5a34", ec="#3a2414", lw=0.9, zorder=4)
                for p0, way in ((at_a, -1.0), (at_b, 1.0)):
                    capsule(ax, p0, p0 + along * way * HALF, 2 * DISC + 0.8, color="#f3efe6", zorder=4.1)
                # Glued under the sub floor, and moving with it: the third dovetail rail, the discs, the foot, the tongue.
                ax.plot(*(np.vstack([sub, sub[:1]]) + move).T, color="#6b5230", lw=1.0, ls=(0, (5, 3)), zorder=4.4)
                for q in hanging:
                    ax.fill(*(q + move).T, color="#e2c078", ec="#3a2414", lw=0.9, zorder=4.5)
                for post, turned, face in ((post_a, ta - mesh_a, -45), (post_b, tb - mesh_b, 135)):
                    ax.fill(*(rot(dee, face + turned) + post + move).T, color="#8fc08a" if tiles_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
                ax.fill(*foot_at(slid, shift).T, color="#8fc08a" if plank_ok else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=6)
                if stage:
                    ax.fill(*(blade(tongue) + move).T, color="#8fc08a" if shift > TOP - 0.05 else "#d98a7a", ec="#2f2f2f", lw=1.0, zorder=7)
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
        # The stack, cut across the diagonal through the first tile's axle, the dovetail as it is clear of the discs. Heights twice over.
        sx = fig.add_axes([0.755, Y(0.20), 0.243, 0.77 * 0.72])
        fig.text(0.755 + 0.1215, Y(0.955), "The stack, cut across the diagonal (heights twice over)", ha="center", fontsize=10, color="#333")
        Z, x0, x1 = 2.0, -14.0, 28.0
        T, L = THICKNESS, FLOOR / 2
        tops = np.cumsum([0, T, T, L, L, MECH, SUBSUB])
        sx.set_xlim(x0 - 34, x1 + 1)
        sx.set_ylim(-(tops[-1] + 4.5) * Z, 2.5 * Z)
        sx.axis("off")
        rect = lambda xa, xb, za, zb, **kw: sx.fill([xa, xb, xb, xa], [-za * Z, -za * Z, -zb * Z, -zb * Z], **kw)
        ax_x = t_a - t_rail
        hole = (ax_x - SLOT / 2, ax_x + SLOT / 2)
        rect(ax_x - 9, x1, tops[0], tops[1], color="#b5622f", ec="#3a1e08", lw=0.8)
        for k, colour in ((1, "#ecd9b4"), (2, "#d9c39a"), (3, "#c9b384")):
            for xa, xb in ((x0, hole[0]), (hole[1], x1)):
                rect(xa, xb, tops[k], tops[k + 1], color=colour, ec="#6b5230", lw=0.7)
        rect(x0, x1, tops[5], tops[6], color="#8a5a34", ec="#3a2414", lw=0.8)
        rect(ax_x - AXLE / 2, ax_x + AXLE / 2, tops[0] + 0.8, tops[5] - 0.3, color="#555", ec="#222", lw=0.6, zorder=5)
        rect(ax_x - flat, min(ax_x + DISC, x1), tops[4] + 0.15, tops[5] - 0.3, color="#8fc08a" if tiles_ok else "#d98a7a", ec="#2f2f2f", lw=0.9, zorder=6)
        za, zb = -(tops[4]) * Z, -(tops[5]) * Z
        sx.fill([-neck / 2, neck / 2, WIDE_RAIL / 2, -WIDE_RAIL / 2], [za, za, zb + 0.3 * Z, zb + 0.3 * Z], color="#e2c078", ec="#3a2414", lw=0.9, zorder=6)
        for m in (-1.0, 1.0):
            sx.fill([m * (neck / 2 + PLAY), m * RAIL / 2, m * RAIL / 2, m * (WIDE_RAIL / 2 + PLAY)], [za - 0.3 * Z, za - 0.3 * Z, zb, zb], color="#8a5a34", ec="#3a2414", lw=0.9, zorder=6)
        if ax_x + DISC + FLAT_CLEAR < x1:
            rect(ax_x + DISC + FLAT_CLEAR, x1, tops[4] + 0.3, tops[5], color="#8a5a34", ec="#3a2414", lw=0.9, zorder=6)
        for k, name in enumerate(("rotating piece", "fixed pieces", "plank layer", "sub floor", "mechanism layer", "sub sub floor")):
            sx.text(x0 - 1.5, -(tops[k] + tops[k + 1]) / 2 * Z, name, ha="right", va="center", fontsize=9, color="#222")
        sx.annotate("axle, its D disc\nunder the sub floor", xy=(ax_x + 3, -(tops[4] + MECH / 2) * Z), xytext=(ax_x + 2, -(tops[6] + 2.6) * Z), ha="center", fontsize=8, color="#333", arrowprops=dict(arrowstyle="-", color="#555", lw=0.7))
        sx.annotate("three dovetail rails:\none under the sub floor,\ntwo on the sub sub floor", xy=(0, -(tops[4] + MECH / 2) * Z), xytext=(-9, -(tops[6] + 3.0) * Z), ha="center", fontsize=8, color="#333", arrowprops=dict(arrowstyle="-", color="#555", lw=0.7))
        sx.text(x0 - 33, 1.2 * Z, "dark brown: glued to the sub sub floor.\nThe rest slides on the dovetail, into the page.", ha="left", va="center", fontsize=8, color="#444")
        # Along the drawer, cut where the rail hangs.
        dx = fig.add_axes([0.25, 0.004, 0.50, 0.222])
        dx.set_xlim(lo - 6, hi + TRAVEL + 6)
        dx.set_ylim(-DEPTH - 2 * DWALL - 1.5, SUBSUB + MECH + 6.5)
        dx.set_aspect("equal")
        dx.axis("off")
        box_ = lambda xa, xb, za, zb, **kw: dx.fill([xa, xb, xb, xa], [za, za, zb, zb], **kw)
        mx = move[0]
        if boxed:
            box_(lo, hi - DWALL, -DEPTH - 2 * DWALL, -DEPTH - DWALL - 0.3, color="#5a3c22", ec="#2a1a0c", lw=0.7)                # the box's floor
            box_(lo, lo + WALL, -DEPTH - DWALL - 0.3, SUBSUB + MECH + FLOOR / 2, color="#5a3c22", ec="#2a1a0c", lw=0.7)         # the box's back, closed
            box_(lo + WALL + 0.5 + pull, hi - DWALL + pull, -DEPTH - DWALL, -DEPTH, color="#b9d3e2", ec="#35556e", lw=0.7)      # the drawer
            box_(x_back + pull, hi - DWALL + pull, -DEPTH, -0.5, color="#d6e6ef", ec="#35556e", lw=0.7)                         # the notched side wall, which this cut runs along
            reach_ = tall / 2 + BLADE[0] / 2 + 0.3
            box_(tongue[0] - reach_ + pull, tongue[0] + reach_ + pull, -DROP - 0.6, -0.5, color="#f3efe6", ec="#35556e", lw=0.6)   # its notch
            box_(x_back + pull, x_back + BACK + pull, -DEPTH, -0.5, color="#b9d3e2", ec="#35556e", lw=0.7)
            box_(hi - DWALL + pull, hi + pull, -DEPTH - 2 * DWALL, SUBSUB + MECH + FLOOR / 2, color="#b9d3e2", ec="#35556e", lw=0.7)   # its front, the box's whole face
            box_(x_tab, x_tab + DWALL, -7.0, 0, color="#5a3c22", ec="#2a1a0c", lw=0.7, zorder=5)                          # the fixed tab
        gap_ = (tongue[0] - TOP / r2 - tall / 2 - BLADE[0] / 2 - 0.4, tongue[0] + tall / 2 + BLADE[0] / 2 + 0.4)
        box_(lo + WALL, gap_[0], 0, SUBSUB, color="#8a5a34", ec="#3a2414", lw=0.7)
        box_(gap_[1], hi - DWALL - 0.3, 0, SUBSUB, color="#8a5a34", ec="#3a2414", lw=0.7)
        box_(sub[0][0] + mx, sub[1][0] + mx, SUBSUB + MECH, SUBSUB + MECH + FLOOR / 2, color="#c9b384", ec="#6b5230", lw=0.7)   # the sub floor
        box_(lo + mx, hi + mx, SUBSUB + MECH + FLOOR / 2, SUBSUB + MECH + 5.0, color="#ecd9b4", ec="#6b5230", lw=0.7)           # the top, on the box's rim
        if stage:
            box_(tongue[0] - tall / 2 + mx, tongue[0] + tall / 2 + mx, -DROP, SUBSUB + MECH, color="#8fc08a" if shift > TOP - 0.05 else "#d98a7a", ec="#2f2f2f", lw=0.8, alpha=0.6 if shift > TOP - 0.05 else 1.0, zorder=6)
        fig.text(0.245, 0.20, "Along the drawer, cut along its notched side wall", ha="right", fontsize=10, color="#333")
        fig.text(0.245, 0.115, "side wall: an angled notch in its top edge, the rail in it\nback: one, the real one\nfront: the box's whole face, pulled by its edges", ha="right", va="center", fontsize=8.5, color="#444")
        fig.text(0.755, 0.115, f"the rail hangs from the sub floor through the sub sub floor;\nthe top's slide takes it {leaves:.1f} mm clear beside the wall (shown faint)\nwith the drawer out the wall's top is beside it: the top cannot go back\nthe tab stops the drawer's back after {TRAVEL:g} mm. Depth not designed", ha="left", va="center", fontsize=8.5, color="#444")
        yes = lambda ok_: ("yes", "#2f6b2a") if ok_ else ("no", "#a03a2a")
        for x, label, ok_ in ((0.24, "tiles meshed and home:", tiles_ok), (0.42, "plank slid:", plank_ok)):
            word, colour = yes(ok_)
            fig.text(x, Y(0.155), label, ha="right", fontsize=11, color="#333")
            fig.text(x + 0.006, Y(0.155), word, ha="left", fontsize=11, color=colour, weight="bold")
        both = tiles_ok and plank_ok
        verdict = ("the drawer can be pulled out" if shift > TOP - 0.05 else "the top can slide, on the diagonal") if both else "the top is held"
        if not boxed:
            verdict, both = "out of the box: nothing stops it sliding off again" if stage == 0 else "out of the box", False
        fig.text(0.62, Y(0.155), verdict, ha="center", fontsize=11.5, color="#2f6b2a" if both else "#a03a2a", weight="bold")
        fig.text(0.5, Y(0.085), note or text, ha="center", va="center", fontsize=11.5, color="#222")
        fig.text(0.5, Y(0.035), f"tiles {sp / 2:.2f} mm each from home, plank slid {BOLT * slid:.2f} mm, top slid {shift:.2f} mm, drawer {pull:.0f} mm", ha="center", va="center", fontsize=8.5, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").quantize(56, dither=Image.Dither.NONE))
        plt.close(fig)
    # First, how it goes together: everything above the sub sub floor slides onto it along the dovetail.
    built = (mesh_a, mesh_b, 0.0, 0.0, 0, "")
    for t in range(15, -1, -1):
        draw(built, shift=-ENTER * t / 15, stage=0, note="How it goes together: everything above the sub sub floor slides onto it along the dovetail, the two tiles held meshed so their discs pass the rail")
    for _ in range(6):
        frames.append(frames[-1])
    for _ in range(10):
        draw(built, stage=1, note="Turned over, the rail for the drawer's notch is glued up into the sub floor through its slot in the sub sub floor")
    for _ in range(12):
        draw(built, note="The drawer goes in first; then this is lowered in and the sub sub floor glued to the walls each side of the drawer. The box's walls are now the stops")
    n_built = len(frames)
    for q in states:
        draw(q)
    last = states[-1]
    for t in range(1, 13):
        draw(last, shift=TOP * t / 12, note=f"The top slides {TOP:g} mm down the diagonal, as far as the wall lets the sub floor go: the flats run along the rail, the dovetail along itself")
    for _ in range(8):
        frames.append(frames[-1])
    for t in range(1, 15):
        draw(last, shift=TOP, pull=TRAVEL * t / 14, note="The rail has left the side wall's notch. Pull the drawer by its front: the wall's top now runs beside the rail, so the top cannot slide back")
    for _ in range(12):
        frames.append(frames[-1])
    for t in range(13, -1, -1):
        draw(last, shift=TOP, pull=TRAVEL * t / 14, note="To reset: the drawer back in...")
    for t in range(11, -1, -1):
        draw(last, shift=TOP * t / 12, note="...the top back up the diagonal...")
    for t in range(9, -1, -1):
        draw((*last[:3], t / 10, 1, ""), note="...the plank back, and its end comes up...")
    for i in range(i_meshed - 1, i_in - 1, -2):
        draw((*st[i], 0.0, 0, "...and the tiles pulled apart and turned out"))
    for _ in range(12):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "stack.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    numbers = {"axle": AXLE, "half": HALF, "push": push, "rail": RAIL, "disc": DISC, "flat": flat, "square": square, "away": away, "bite_pushed": DISC - reach - away * HALF,
               "could_slide": [could[0], could[-1], len(could)], "meshed_from": i_meshed, "states": len(st),
               "bolt": BOLT, "top": TOP, "slide_angle": 225.0, "room": room(1.0), "leaf": LEAF,
               "layers": [["rotating pieces", THICKNESS], ["fixed pieces", THICKNESS], ["plank layer", FLOOR / 2], ["sub floor", FLOOR / 2], ["mechanism layer", MECH], ["sub sub floor", SUBSUB]],
               "height": float(2 * THICKNESS + FLOOR + MECH + SUBSUB), "buttons": 0,
               "dovetail": {"under_sub_floor": 1, "on_sub_sub_floor": 2, "is_the_rail": True, "slope": SLOPE, "lip": under, "neck": neck, "wide": WIDE_RAIL, "glued": glued, "play": PLAY,
                            "grip_home": grip(0.0), "grip_slid": grip(TOP), "lengths": len(hanging)},
               "enters": "from the upper right corner, down the diagonal", "stops": "the box's walls", "wall_gap": gap, "built_frames": n_built,
               "drawer": {"inner_walls": INNER, "width": y_hi - y_lo, "box_inside": y_hi - y_lo + 2 * INNER + 0.6, "backs": 1, "false_backs": 0, "front": "the box's whole face", "back_at": float(x_back), "back": BACK, "notch_in": "a side wall", "side": SIDE, "beside": beside, "holds_top_open": True, "pocket_leaves": pocket,
                          "inside": [float(hi - DWALL - x_back - BACK), float(y_hi - y_lo - SIDE - DWALL)], "piece": [float(v) for v in piece],
                          "rail": [float(v) for v in tongue], "blade": list(BLADE), "leaves": leaves, "spots": len(spots), "tab": float(x_tab), "travel": TRAVEL, "cavity": float(cavity), "opened_by": "pulling its front by the edges", "box_back": "closed"},
               "rail_glued_from_below": True, "spring": False,
               "solved_at": n_solved, "frames": len(frames), "ms": MS}
    # The plan of every part, at home and meshed, for build.py to make solid.
    from build import CORNER, rounded
    L_ = lambda q: [[float(x), float(y)] for x, y in np.asarray(q)]
    opening = rounded(w0, w1, CORNER)                                        # the frame's window, which the plank layer fills
    in_window = lambda q: np.array(clip_to([tuple(p) for p in q], opening))
    glued_planks = [in_window(quad(t_lo + k * WIDE + 0.15, t_lo + (k + 1) * WIDE - 0.15, -200, 200)) for k in range(-8, 9) if k != 0]
    glued_planks += [in_window(quad(t_lo + 0.15, t_hi - 0.15, -200, s_tail - 0.15)), in_window(quad(t_lo + 0.15, t_hi - 0.15, s_joint + 0.15, 200))]
    A_, B_, _, _ = poses(mesh_a, mesh_b, 0.0)
    lean = lambda q, inner_at_top: q                                         # (the sloped faces are made in build.py from the two outlines below)
    numbers["plan"] = {
        "tiles": [L_(A_), L_(B_)], "axles": [L_([at_a])[0], L_([at_b])[0]], "axle": AXLE,
        "field": [[t_["tile"], t_["outline"]] for t_ in scene["field"] if t_["tile"] not in out_tiles],
        "slots": [[L_([at_a])[0], L_([at_a - along * HALF])[0]], [L_([at_b])[0], L_([at_b + along * HALF])[0]]], "slot_wide": SLOT,
        "planks": [L_(q) for q in glued_planks if len(q) > 2],
        "plank": L_(quad(t_lo + 0.15, t_hi - 0.15, s_tail, s_joint)),
        "sub": L_(sub), "window": L_(window_), "tab": L_(tab),
        "tab_opening": L_(quad(t_mid - TAB[2] - 0.3, t_mid + TAB[3] + 0.3, s_tab - 4.3, s_tab + 4.3 + BOLT)),
        "foot": L_(foot_at(0.0, 0.0)), "keeper": L_(keeper),
        "standing": [[L_(standing[0]), L_(quad(t_rail - RAIL / 2, t_rail - neck / 2 - PLAY, float(s_of(standing[0][0])), float(s_of(standing[0][1]))))],
                     [L_(standing[1]), L_(quad(t_rail + neck / 2 + PLAY, t_rail + RAIL / 2, float(s_of(standing[1][0])), float(s_of(standing[1][1]))))]],      # each: at the sub sub floor, then at its top
        "hanging": [[L_(q), L_(quad(t_rail - neck / 2, t_rail + neck / 2, float(s_of(q[0])), float(s_of(q[1]))))] for q in hanging],                           # each: its wide face below, then its glued face
        "bites": [[L_([at_a])[0], L_([at_a - along * HALF])[0]], [L_([at_b])[0], L_([at_b + along * HALF])[0]]], "bite_wide": 2 * DISC + 0.8,
        "stops": [L_(q) for q in rails[2:]],
        "discs": [L_(rot(dee, -45) + at_a), L_(rot(dee, 135) + at_b)],
        "blade": L_(blade(tongue)), "blade_slot": L_(np.vstack([blade(tongue - d * TOP, 0.4)[[0, 1]], blade(tongue, 0.4)[[1, 2, 3]], blade(tongue - d * TOP, 0.4)[[3]]])),
        "inside": L_(inside), "drop": DROP, "mech": MECH, "subsub": SUBSUB, "layer": FLOOR / 2,
        "magnets": [L_(np.array([c0 - perp * MAGNET[0] / 2, c0 + perp * MAGNET[0] / 2, c0 + perp * MAGNET[0] / 2 - along * way * MAGNET[1], c0 - perp * MAGNET[0] / 2 - along * way * MAGNET[1]]))
                    for p0, way in ((at_a, -1.0), (at_b, 1.0)) for c0 in [p0 - along * way * (AXLE / 2 + WEB)]],
        "box": {
            "floor": L_([(lo, lo), (hi - DWALL, lo), (hi - DWALL, hi), (lo, hi)]),
            "walls": {"back": L_([(lo, lo), (lo + WALL, lo), (lo + WALL, hi), (lo, hi)]),
                      "lower": L_([(lo + WALL, lo), (hi - DWALL, lo), (hi - DWALL, lo + WALL), (lo + WALL, lo + WALL)]),
                      "upper": L_([(lo + WALL, w1), (hi - DWALL, w1), (hi - DWALL, hi), (lo + WALL, hi)])},
            "inner": {"lower": L_([(lo + WALL, lo + WALL), (hi - DWALL - 0.3, lo + WALL), (hi - DWALL - 0.3, lo + WALL + INNER), (lo + WALL, lo + WALL + INNER)]),
                      "upper": L_([(lo + WALL, w1 - INNER), (hi - DWALL - 0.3, w1 - INNER), (hi - DWALL - 0.3, w1), (lo + WALL, w1)])},
            "pocket": L_(clip_to([tuple(v) for v in blade(tongue - d * TOP, 0.5)], [(lo, lo + WALL), (hi, lo + WALL), (hi, lo + WALL + INNER), (lo, lo + WALL + INNER)])),
            "tab": L_([(x_tab, y_lo + 14), (x_tab + DWALL, y_lo + 14), (x_tab + DWALL, y_hi - 14), (x_tab, y_hi - 14)]), "tab_hangs": 7.0,
            "drawer": {"floor": L_([(x_back, y_lo), (hi - DWALL, y_lo), (hi - DWALL, y_hi), (x_back, y_hi)]),
                       "back": L_([(x_back, y_lo), (x_back + BACK, y_lo), (x_back + BACK, y_hi), (x_back, y_hi)]),
                       "notched wall": L_([(x_back + BACK, y_lo), (hi - DWALL, y_lo), (hi - DWALL, y_lo + SIDE), (x_back + BACK, y_lo + SIDE)]),
                       "far wall": L_([(x_back + BACK, y_hi - DWALL), (hi - DWALL, y_hi - DWALL), (hi - DWALL, y_hi), (x_back + BACK, y_hi)]),
                       "front": L_([(hi - DWALL, lo), (hi, lo), (hi, hi), (hi - DWALL, hi)])},
            "notch": L_(clip_to([tuple(v) for v in blade(tongue, 0.3)], [(lo, y_lo), (hi, y_lo), (hi, y_lo + SIDE), (lo, y_lo + SIDE)])),
            "depth": DEPTH, "thick": DWALL, "under": 0.5, "notch_deep": DROP + 0.6, "pocket_deep": DROP + 1.0, "travel": TRAVEL,
        },
        "areas": {"sub": float((sub[1][0] - sub[0][0]) ** 2), "inside": float((inside[1][0] - inside[0][0]) ** 2)},
    }
    with open(os.path.join(OUT, "stack.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"the axles' line is at {square:.0f}\N{DEGREE SIGN} to the diagonal; discs' flats {flat:.1f} mm from their axles, {DISC - reach - away * HALF:.1f} mm of bite left with an axle pushed out")
    print(f"dovetail: lips of {under:.2f} mm, the hanging rail {neck:.1f} mm at its glued face, the standing rails {glued:.2f}; at least {grip(0.0):.0f} mm under a lip at home, {grip(TOP):.0f} slid")
    print(f"drawer {y_hi - y_lo:.1f} of {w1 - lo - WALL:.1f} mm wide; inside {hi - DWALL - x_back - BACK:.0f} x {y_hi - y_lo - SIDE - DWALL:.0f} for a piece {piece[0]:.0f} x {piece[1]:.0f}; rail at ({tongue[0]:.1f}, {tongue[1]:.1f}) of {len(spots)} spots, clear by {leaves:.2f}; cavity {cavity:.0f}, travel {TRAVEL:g}")
    print(f"the stack is {2 * THICKNESS + FLOOR + MECH + SUBSUB:.1f} mm high; the top slides {TOP:g} of the {room(1.0):.1f} mm the foot leaves it; {len(frames)} frames")


if __name__ == "__main__":
    main()
