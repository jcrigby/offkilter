#!/usr/bin/env python3
"""A pantograph for the Spectre tile, every wooden part a rectangle.

The stick sled (examples/stick-sled) mills the tile on four motors.
This cuts it by hand instead: a 3 to 1 reducing pantograph carries the
owner's Bosch Colt, a 3/8 in follower runs round a printed pattern of
the tile three times its size, and the 1/8 in bit cuts the tile out of
a 3 mm blank, three to a set-up.

Two things are the owner's asking. Every wooden part is glued up from
strips of 3/4 in Baltic birch, so that a track saw's rip and a mitre
saw's chop make all of it; the one bevel is a 45 degree rip for the
V the router lies in. And every pivot is a length of the owner's
20 mm round rail in its own supports and ball-bushing blocks, which
bolt to flat faces: nothing in the wood is bored to a fit.

The linkage is in linkage.py. The links ride at two heights: the
router link and arm 2 low, carrying the shafts in supports, and arm 1
and the fourth link high, riding those shafts on blocks. Laid out so,
nothing meets anything anywhere in the pattern area, which this
script tries at every place.

    cargo build --release -p ok-mcp
    python3 examples/stick-sled/build.py          # the tile, in its out/sled.json
    python3 examples/tile-pantograph/build.py
    cargo test -p ok-render --test tile_pantograph   # what CI runs

Writes out/pantograph.okpart, pictures, out/pattern.stl (one plate: print
three), out/sleeve.stl (a roughing sleeve for the follower),
out/cutlist.csv and out/pantograph.json.

Frame: seen from above, the fixed pivot at the origin, x across, y away
from it toward the patterns; z up from the table.
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from okmcp import Mcp, Part, new_tab  # noqa: E402
import linkage as K  # noqa: E402

OUT = os.path.join(HERE, "out")
SLED = os.path.join(os.path.dirname(HERE), "stick-sled", "out", "sled.json")

# The linkage.
ARM = 300.0                     # each arm, pivot to pivot. A third of it is 100: room for two supports, or two blocks, side by side on one link
ROUTER_PAST = 80.0              # the router's axis past the router link's far pivot, along the link: a support's half width, a gap, and the router's own
# The rail, as examples/rail-positioner has it: outside sizes by the owner's callipers, the centres' heights confirmed by the owner.
SK = (60.2, 20.0, 31.0, 50.8)   # an SK20 support: its base across, thick along the shaft, base to the shaft's centre, high
BLK = (50.0, 50.1, 40.7, 21.0)  # an SC20UU block: across, long along the shaft, high, its mounting face to the shaft's centre
SHAFT_D = 20.0
ON_HAND = (8, 8, 4000.0)        # supports, blocks, and millimetres of shaft in the owner's two sets
COLLAR = (40.0, 15.0)           # a 20 mm shaft collar: across, thick. Two, bought or printed: arm 1 carries the low links by them
WASHER = 2.0                    # a printed washer under each block that rests on a support
PLAY = 0.02                     # what a bushing is usually let have on its shaft. Not measured

PLY = 19.05                     # 3/4 in Baltic birch, nominal
BEAM = 2 * PLY                  # a beam: two layers glued face to face
LOW_H = 80.0                    # the low links, tall: a rip's width
THIN_H = 50.0                   # the fourth link, one layer, tall
POST = (90.0, 4 * PLY)          # the post under the fixed pivot: across, and deep (four layers)
PACK = PLY                      # under the router link's two supports: one more layer. A support stands its shaft 31 off its base and the router's axis is 50 off the V's corner, so the supports are packed out to meet it
ENDS = (40.0, 35.0, 28.0)       # a beam runs on past its end pivots by this much: the links with supports, arm 1, the fourth link

# The router: the owner's Bosch Colt, as examples/router-positioner measured it. Lengths from the rim.
ROUTER_D, ROUTER_BARE, ROUTER_GRIP, ROUTER_L = 70.71, 51.0, 76.5, 156.0
NOSE, SPINDLE_D, COLLET, NUT_FACE = (44.0, 14.2), 13.0, (20.0, 12.5), 30.0
BIT, BIT_OUT = 3.175, 42.0      # the 1/8 in bit, and how far it stands out of the collet nut
# It lies in a V on the router link's face: a stick of two layers ripped corner to corner at 45 degrees makes the two
# wedges, and a bar across the front with two bolts holds it in.
WEDGE = BEAM                    # a wedge's two short sides
KEEPER = (140.0, PLY)           # the bar: long, thick

# The work, and the patterns.
TILE_T = 3.0                    # a blank: 3 mm of solid wood, the owner's
SPOIL = PLY                     # the board under the blanks, which the bit goes into
INTO = 0.5                      # by this much
FOLLOWER = BIT / K.RATIO        # the follower: three times the bit. 3/8 in rod
PLATE = (200.0, 3.0, 8.0)       # a pattern plate: square, its floor thick, the pattern standing this far off it. 190 was 1.3 mm too small for the follower round a lobe
FOLLOWER_UP = 2.0               # the follower's end over the plate's floor
NEAR = 480.0                    # the plates' near edge from the fixed pivot
SLEEVE = (1.0, 12.0)            # a printed sleeve on the follower for a first, roughing round: its wall, its length. It leaves a third of its wall on the tile
BASE = (700.0, (-150.0, 700.0))  # the base board: across, and from where to where from the pivot

STEEL_E = 200000.0
HAND_N = 10.0                   # a hand's push sideways on the follower, for how far its rod bends
PRINT_OFF = 0.15                # how far off a printed pattern's wall may be


def main():
    os.makedirs(OUT, exist_ok=True)
    n = json.load(open(SLED))
    tile = [tuple(q) for q in n["tile"]["outline"]]
    if abs(n["bit"] - BIT) > 1e-9:
        raise SystemExit("the tile's inside corners are not this bit's")
    swing = max(math.hypot(*q) for q in tile)

    # -- the router's place on its link, and the follower's on arm 2 ----------------------
    v_axis = ROUTER_D / 2 * math.sqrt(2.0)          # a cylinder in a square V: its axis this far from the V's corner
    rl_off = SK[2] + PACK                            # the router link's face from the line of its pivots: a support on its packing
    aside = rl_off - v_axis                          # the bit's axis toward the link's face from the line of its pivots: the V's corner is on the face
    if not 0.0 <= aside < 6.0:
        raise SystemExit(f"the V's corner would be {-aside:.1f} inside the router link's face: change the packing under its supports")
    d = (ROUTER_PAST, aside)                         # along the link, and toward its face. linkage.py takes the second to the left; the side is settled below
    follower_at = (ARM + d[0] / K.RATIO, d[1] / K.RATIO)       # on arm 2, from the elbow: along, and toward its face from the line of its pivots

    # -- where the patterns and the work are ---------------------------------------------------
    centres = [(k * PLATE[0], NEAR + PLATE[0] / 2) for k in (-1, 0, 1)]
    work = [(c[0] * K.RATIO, c[1] * K.RATIO) for c in centres]
    ns = _normals(tile)
    path = [(q[0] / K.RATIO + FOLLOWER / 2 * m[0], q[1] / K.RATIO + FOLLOWER / 2 * m[1]) for q, m in zip(tile, ns)]     # the follower's centre round a pattern
    if max(math.hypot(*q) for q in path) + FOLLOWER / 2 > PLATE[0] / 2:
        raise SystemExit("the follower runs off a plate")

    # -- heights ----------------------------------------------------------------------------------
    tip = SPOIL - INTO                               # the bit's tip over the table
    rim = tip + BIT_OUT + NUT_FACE                   # the router's rim
    low = (rim + 1.0, rim + 1.0 + LOW_H)             # the low links: their foot level with the front of the bare body the V holds
    high0 = low[1] + WASHER
    arm1_h = 2 * BLK[1] + 2.0                        # arm 1, tall: its two blocks at each pivot, one over the other
    high = (high0, high0 + arm1_h)
    pair_z = ((low[0], low[0] + SK[1]), (low[1] - SK[1], low[1]))       # a pair of supports on a low link
    single_z = (low[1] - SK[1], low[1])              # one support, at the top
    blocks_z = ((high0, high0 + BLK[1]), (high0 + BLK[1] + 2.0, high[1]))
    shaft_z = {"O": (low[0], high[1]), "B": (low[0], high[1] + 1.0 + COLLAR[1] + 2.0), "A": (low[0], high[1] + 1.0 + COLLAR[1] + 2.0),
               "C": (single_z[0], blocks_z[0][1] + 2.0), "P": (single_z[0], blocks_z[0][1] + 2.0)}
    if low[0] - (SPOIL + TILE_T) < 40.0:
        raise SystemExit("the low links are too near the work for a hold-down")

    # -- every body, seen from above, for a place of the follower -------------------------------------
    def bodies(ps, wrong=False):
        """name: (level, what it is made of, shapes). A shape is (kind, points or (centre, radius), z)."""
        u1, u2 = ps["u1"], ps["u2"]
        dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
        s2 = 1.0 if dot(K.left(u2), u1) > 0 else -1.0          # the side of a line along arm 2 that arm 1 points to: inside the parallelogram for the router link, outside it for arm 2
        s1 = 1.0 if dot(K.left(u1), (-u2[0], -u2[1])) > 0 else -1.0     # the side of a line along arm 1 away from arm 2
        if wrong:
            s2 = -s2                                 # the router link's and arm 2's beams on the other side: a lay-out that does not work, to see that the check can tell
        A, B, C, P, O = ps["A"], ps["B"], ps["C"], ps["P"], ps["O"]
        rng = lambda a, b: (min(a, b), max(a, b))
        sup = lambda q, u, s: K.box(q, u, (-SK[0] / 2, SK[0] / 2), rng(-s * (SK[3] - SK[2]), s * SK[2]))
        blk = lambda q, u, s: K.box(q, u, (-BLK[0] / 2, BLK[0] / 2), rng(-s * (BLK[2] - BLK[3]), s * BLK[3]))
        out = {}
        # low: the router link. Its beam is inside the parallelogram; the router lies against its face past P.
        rl_end = ARM * K.RATIO + d[0] + WEDGE + 7.0
        qa = ARM * K.RATIO + d[0]                    # the router's axis along the link, from B
        pack_end = ARM * K.RATIO + SK[0] / 2 + 5.0   # the packing runs under both supports and stops short of the V
        out["Router link"] = ("low", "ply", [("box", K.box(B, u2, (-ENDS[0], rl_end), rng(s2 * rl_off, s2 * (rl_off + BEAM))), low)])
        out["Packing"] = ("low", "ply", [("box", K.box(B, u2, (-ENDS[0], pack_end), rng(s2 * SK[2], s2 * rl_off)), low)])
        out["Router's V"] = ("low", "ply", [("box", [K.add(B, u2, qa, s2 * rl_off), K.add(B, u2, qa + sg * WEDGE, s2 * rl_off), K.add(B, u2, qa + sg * WEDGE, s2 * (rl_off - WEDGE))], (low[0], low[0] + BEAM))
                                            for sg in (-1.0, 1.0)])
        keep_n = rl_off - v_axis - ROUTER_D / 2 - 1.0
        out["Keeper bar"] = ("low", "ply", [("box", K.box(B, u2, (qa - KEEPER[0] / 2, qa + KEEPER[0] / 2), rng(s2 * keep_n, s2 * (keep_n - KEEPER[1]))), (low[0], low[0] + BEAM))])
        out["Arm 2"] = ("low", "ply", [("box", K.box(A, u2, (-ENDS[0], follower_at[0] + 30.0), rng(s2 * SK[2], s2 * (SK[2] + BEAM))), low)])
        out["Follower block"] = ("low", "ply", [("box", K.box(A, u2, (follower_at[0] - 25.0, follower_at[0] + 25.0), rng(s2 * SK[2], s2 * (SK[2] - 4 * PLY))), low)])
        out["Post"] = ("low", "ply", [("box", K.box(O, (1.0, 0.0), (-POST[0] / 2, POST[0] / 2), (-SK[2] - POST[1], -SK[2])), (0.0, low[1]))])
        out["Supports SK20"] = ("low", "rail", [("box", sup(O, (1.0, 0.0), -1.0), z) for z in pair_z] + [("box", sup(q, u2, s2), z) for q in (B, A) for z in pair_z]
                                + [("box", sup(q, u2, s2), single_z) for q in (P, C)])
        # high: arm 1 and the fourth link, on blocks
        out["Arm 1"] = ("high", "ply", [("box", K.box(O, u1, (-ENDS[1], ARM + ENDS[1]), rng(s1 * BLK[3], s1 * (BLK[3] + BEAM))), high)])
        out["Fourth link"] = ("high", "ply", [("box", K.box(P, u1, (-ENDS[2], ARM * (1 - K.RATIO) + ENDS[2]), rng(s1 * BLK[3], s1 * (BLK[3] + PLY))), (high0, high0 + THIN_H))])
        out["Blocks SC20UU"] = ("high", "rail", [("box", blk(q, u1, s1), z) for q in (O, B, A) for z in blocks_z] + [("box", blk(q, u1, s1), blocks_z[0]) for q in (P, C)])
        out["Shafts"] = ("both", "rail", [("disc", (ps[k], SHAFT_D / 2), shaft_z[k]) for k in "OBACP"])
        out["Collars"] = ("high", "rail", [("ring", (ps[k], COLLAR[0] / 2, SHAFT_D / 2), (high[1] + 1.0, high[1] + 1.0 + COLLAR[1])) for k in "BA"])
        out["Router"] = ("both", "router", [("disc", (ps["bit"], ROUTER_D / 2), (rim, rim + ROUTER_BARE)), ("disc", (ps["bit"], ROUTER_GRIP / 2), (rim + ROUTER_BARE, rim + ROUTER_L)),
                                             ("disc", (ps["bit"], NOSE[0] / 2), (rim - NOSE[1], rim)), ("disc", (ps["bit"], SPINDLE_D / 2), (rim - NUT_FACE + COLLET[1], rim - NOSE[1])),
                                             ("disc", (ps["bit"], COLLET[0] / 2), (rim - NUT_FACE, rim - NUT_FACE + COLLET[1])), ("disc", (ps["bit"], BIT / 2), (tip, rim - NUT_FACE))])
        out["Follower"] = ("low", "rail", [("disc", (ps["follower"], FOLLOWER / 2), (PLATE[1] + FOLLOWER_UP, low[1] + 15.0))])
        return out

    def plan(shape):
        return shape[1] if shape[0] == "box" else K.ring(shape[1][0], shape[1][1])

    # What may not meet what, seen from above: bodies of different links that are at one height. A link's own
    # hardware is its own; a shaft belongs to the link whose supports hold it and passes through its mate's blocks.
    owner = {"Router link": "rl", "Packing": "rl", "Router's V": "rl", "Keeper bar": "rl", "Arm 2": "a2", "Follower block": "a2", "Follower": "a2", "Post": "post", "Arm 1": "a1", "Fourth link": "l4"}

    def groups(ps, wrong=False):
        b = bodies(ps, wrong)
        g = {"low": {}, "high": {}}
        for name, (level, _, shapes) in b.items():
            if name in owner:
                g[level].setdefault(owner[name], []).extend(plan(s) for s in shapes)
        sk, bl = b["Supports SK20"][2], b["Blocks SC20UU"][2]
        g["low"]["post"] += [plan(s) for s in sk[0:2]]
        g["low"]["rl"] += [plan(s) for s in sk[2:4]] + [plan(sk[6])] + [K.ring(ps["bit"], ROUTER_GRIP / 2)]
        g["low"]["a2"] += [plan(s) for s in sk[4:6]] + [plan(sk[7])]
        g["high"]["a1"] += [plan(s) for s in bl[0:6]]
        g["high"]["l4"] += [plan(s) for s in bl[6:8]]
        g["high"]["router"] = [K.ring(ps["bit"], ROUTER_GRIP / 2)]                 # the router stands up through the high links' height
        g["high"]["pins of a1"] = [K.ring(ps[k], SHAFT_D / 2) for k in "OBA"]      # the shafts arm 1 rides
        g["high"]["pins of l4"] = [K.ring(ps[k], SHAFT_D / 2) for k in "PC"]
        return g
    own = {("a1", "pins of a1"), ("l4", "pins of l4")}

    def nearest(ps, wrong=False):
        best = (9e9, "")
        for level, g in groups(ps, wrong).items():
            names = sorted(g)
            for i, a in enumerate(names):
                for b_ in names[i + 1:]:
                    if (a, b_) in own or (b_, a) in own:
                        continue
                    gap = min(K.apart(p, q) for p in g[a] for q in g[b_])
                    if gap < best[0]:
                        best = (gap, f"{a} and {b_}, {level}")
        return best

    # -- every place the follower goes: round each of the three patterns ---------------------------------
    places = [(c[0] + q[0], c[1] + q[1]) for c in centres for q in path[::6]]
    least, elbows, off = (9e9, "", None), [], 0.0
    for f in places:
        ps = _pose(ARM, d, f)
        if ps is None:
            raise SystemExit(f"the follower cannot reach {f}")
        elbows.append(ps["elbow"])
        off = max(off, math.hypot(ps["bit"][0] - f[0] * K.RATIO, ps["bit"][1] - f[1] * K.RATIO))
        gap = nearest(ps)
        if gap[0] < least[0]:
            least = (gap[0], gap[1], f)
    drawn_at = (centres[1][0] + path[40][0], centres[1][1] + path[40][1])       # the follower against the middle pattern, the bit against the middle tile
    told = nearest(_pose(ARM, d, drawn_at), wrong=True)
    print(f"the linkage: arms of {ARM:.0f}, the router {d[0]:.0f} past its link's pivot and {d[1]:.2f} aside, the follower {follower_at[0]:.0f} along arm 2 and {follower_at[1]:.2f} aside")
    print(f"round all three patterns, {len(places)} places: the bit is a third of the way to the follower to {off:.1e} mm; the elbow opens {min(elbows):.0f} to {max(elbows):.0f} deg; "
          f"the nearest any two links come is {least[0]:.1f} mm ({least[1]})")
    print(f"and the check can tell: with two beams on the wrong side, {told[1]} are {told[0]:.1f} apart")
    if least[0] < 10.0 or off > 1e-9 or told[0] > 0.0:
        raise SystemExit("two links come within 10 mm of each other, the bit is off, or the check cannot tell a lay-out that does not work")

    # -- the rail ---------------------------------------------------------------------------------------------
    shafts = {k: shaft_z[k][1] - shaft_z[k][0] for k in "OBACP"}
    used = (8, 8, sum(shafts.values()))
    if used[0] > ON_HAND[0] or used[1] > ON_HAND[1] or used[2] > ON_HAND[2]:
        raise SystemExit("more rail than is on hand")
    print(f"rail: 8 supports and 8 blocks of the 8 and 8 on hand; five shafts, " + ", ".join(f"{v:.0f}" for v in shafts.values()) + f": {used[2]:.0f} mm of {ON_HAND[2]:.0f}")

    # -- how true ---------------------------------------------------------------------------------------------
    rod = low[0] - (PLATE[1] + FOLLOWER_UP)          # the follower's rod below its block
    rod_i = math.pi * FOLLOWER ** 4 / 64.0
    rod_bends = HAND_N * rod ** 3 / (3 * STEEL_E * rod_i)
    true = {"play": 5 * PLAY, "pattern": PRINT_OFF * K.RATIO, "rod": rod_bends * K.RATIO}
    print(f"how true, each at its worst: play in five pivots {true['play']:.2f} mm at the bit, which is not divided; a pattern {PRINT_OFF} off, {true['pattern']:.2f}; "
          f"the follower's rod, {rod:.0f} long, bent by {HAND_N:.0f} N, {true['rod']:.3f}. About {sum(true.values()):.2f} in all, and likely half that")

    # -- drawing -----------------------------------------------------------------------------------------------
    path_ok = os.path.join(OUT, "pantograph.okpart")
    if os.path.exists(path_ok):
        os.remove(path_ok)
    mcp = Mcp(path_ok)
    mcp.call("create_document", {"name": "pantograph"})
    r4 = lambda pts: [(round(x, 4), round(y, 4)) for x, y in pts]

    def prism(p, name, pts, z, op="new"):
        s = p.sketch("top", z[0], name)
        p.polygon(s, r4(pts))
        return p.extrude(s, z[1] - z[0], op=op, name=name)

    def disc(p, name, c, r, z, op="new"):
        s = p.sketch("top", z[0], name)
        p.circle(s, (round(c[0], 4), round(c[1], 4)), r)
        return p.extrude(s, z[1] - z[0], op=op, name=name)

    ps = _pose(ARM, d, drawn_at)
    drawn = bodies(ps)

    def linked(title):
        def make(p):
            for k, shape in enumerate(drawn[title][2]):
                if title == "Router":
                    disc(p, title, shape[1][0], shape[1][1], shape[2], op="new" if k == 0 else "add")
                elif shape[0] == "box":
                    prism(p, title, shape[1], shape[2])
                elif shape[0] == "ring":
                    disc(p, title, shape[1][0], shape[1][1], shape[2])
                    disc(p, "bore", shape[1][0], shape[1][2], (shape[2][0] - 0.5, shape[2][1] + 0.5), op="remove")
                else:
                    disc(p, title, shape[1][0], shape[1][1], shape[2])
            # a shaft's way through its supports and blocks, and the follower's through its block
            if title in ("Supports SK20", "Blocks SC20UU"):
                for k in "OBACP":
                    disc(p, "the shaft's way", ps[k], SHAFT_D / 2 + 0.05, (low[0] - 1.0, high[1] + 1.0), op="remove")
            if title == "Follower block":
                disc(p, "the follower's way", ps["follower"], FOLLOWER / 2 + 0.05, (low[0] - 1.0, low[1] + 1.0), op="remove")
        return make

    def base(p):
        prism(p, "base", [(-BASE[0] / 2, BASE[1][0]), (BASE[0] / 2, BASE[1][0]), (BASE[0] / 2, BASE[1][1]), (-BASE[0] / 2, BASE[1][1])], (-PLY, 0.0))

    def a_plate(p, c):
        h = PLATE[0] / 2
        prism(p, "plate", [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)], (0.0, PLATE[1]))
        prism(p, "the tile, three times its size", [(c[0] + q[0] / K.RATIO, c[1] + q[1] / K.RATIO) for q in tile], (PLATE[1], PLATE[1] + PLATE[2]), op="add")

    def patterns(p):
        for c in centres:
            a_plate(p, c)

    def work_pieces(p):
        x = (work[0][0] - 40.0, work[2][0] + 40.0)
        y = (work[0][1] - 40.0, work[0][1] + 40.0)
        prism(p, "spoilboard", [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], (0.0, SPOIL))
        for c in work:
            prism(p, "a tile", [(c[0] + q[0], c[1] + q[1]) for q in tile], (SPOIL, SPOIL + TILE_T))

    def sleeve(p):
        disc(p, "roughing sleeve", (0.0, 0.0), FOLLOWER / 2 + 0.05 + SLEEVE[0], (0.0, SLEEVE[1]))
        disc(p, "the follower's way", (0.0, 0.0), FOLLOWER / 2 + 0.05, (-0.5, SLEEVE[1] + 0.5), op="remove")

    parts = [("Base", base), ("Post", linked("Post")), ("Router link", linked("Router link")), ("Packing", linked("Packing")), ("Router's V", linked("Router's V")), ("Keeper bar", linked("Keeper bar")),
             ("Arm 2", linked("Arm 2")), ("Follower block", linked("Follower block")), ("Arm 1", linked("Arm 1")), ("Fourth link", linked("Fourth link")),
             ("Supports SK20", linked("Supports SK20")), ("Blocks SC20UU", linked("Blocks SC20UU")), ("Shafts", linked("Shafts")), ("Collars", linked("Collars")),
             ("Router", linked("Router")), ("Follower", linked("Follower")), ("Patterns", patterns), ("Work", work_pieces)]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "A straight-cut pantograph for the Spectre tile"}, {"type": "rename_tab", "tab": 1, "name": parts[0][0]}]})
    tabs, made = {}, {}
    for i, (title, make) in enumerate(parts):
        tabs[title] = 1 if i == 0 else new_tab(mcp, {"type": "add_part_studio", "name": title})
        part = Part(mcp, tabs[title], title)
        make(part)
        made[title] = part.bodies()
        print(f"{title}: " + ", ".join(f"{v:.0f} mm3" for _, v in made[title]))
    asm = new_tab(mcp, {"type": "add_assembly", "name": "Pantograph"})
    ops = [{"type": "assembly", "tab": asm, "op": {"type": "add_instance", "studio": tabs[t], "body": k, "name": t if len(made[t]) == 1 else f"{t} {k + 1}", "fixed": True,
                                                   "placement": {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}}}
           for t, _ in parts for k in range(len(made[t]))]
    text = mcp.call("apply", {"ops": ops})
    if "ERROR:" in text:
        raise SystemExit(text)
    # the two things to print, each in its own tab at the origin
    for title, make, name in (("Pattern plate, to print", lambda p: a_plate(p, (0.0, 0.0)), "pattern.stl"), ("Roughing sleeve, to print", sleeve, "sleeve.stl")):
        tabs[title] = new_tab(mcp, {"type": "add_part_studio", "name": title})
        part = Part(mcp, tabs[title], title)
        make(part)
        made[title] = part.bodies()
        part.export(os.path.join(OUT, name))
    mcp.call("screenshot", {"tab": asm, "view": "0.5,-0.7,0.55", "width": 1600, "height": 1100, "path": os.path.join(OUT, "pantograph.png")})
    mcp.call("screenshot", {"tab": asm, "view": "0,0,1", "width": 1300, "height": 1300, "path": os.path.join(OUT, "top.png")})
    mcp.call("screenshot", {"tab": asm, "view": "-0.8,-0.5,0.35", "width": 1600, "height": 1000, "path": os.path.join(OUT, "side.png")})
    mcp.call("screenshot", {"tab": tabs["Pattern plate, to print"], "view": "0.4,-0.6,0.7", "width": 900, "height": 800, "path": os.path.join(OUT, "pattern.png")})
    mcp.close()

    # -- what to cut ---------------------------------------------------------------------------------------------
    rl_long = ENDS[0] + ARM * K.RATIO + d[0] + WEDGE + 7.0
    rows = [("arm 1", 2, ARM + 2 * ENDS[1], arm1_h, "rip, chop, glue face to face"),
            ("arm 2", 2, ENDS[0] + follower_at[0] + 30.0, LOW_H, "rip, chop, glue face to face"),
            ("router link", 2, rl_long, LOW_H, "rip, chop, glue face to face"),
            ("packing", 1, ENDS[0] + ARM * K.RATIO + SK[0] / 2 + 5.0, LOW_H, "rip, chop; glue to the router link's face at its pivot end, under its two supports"),
            ("fourth link", 1, ARM * (1 - K.RATIO) + 2 * ENDS[2], THIN_H, "rip, chop"),
            ("post", 4, low[1], POST[0], "rip, chop, glue: it stands on its end on the base"),
            ("follower block", 4, 50.0, LOW_H, "rip, chop, glue; then one 3/8 in hole for the follower"),
            ("V stick", 2, 200.0, WEDGE, "rip, glue to a square stick; rip it corner to corner at 45; chop two wedges 38 long"),
            ("keeper bar", 1, KEEPER[0], BEAM, "rip, chop; two bolt holes"),
            ("spoilboard", 1, work[2][0] - work[0][0] + 80.0, 80.0, "rip, chop"),
            ("base", 1, BASE[1][1] - BASE[1][0], BASE[0], "any flat 3/4 in sheet")]
    with open(os.path.join(OUT, "cutlist.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "layers of 3/4 ply", "long", "wide", "how"])
        for row in rows:
            w.writerow([row[0], row[1], round(row[2], 1), round(row[3], 1), row[4]])
        for k in "OBACP":
            w.writerow([f"shaft at {k}", "20 mm shaft", round(shafts[k], 1), "", "abrasive wheel"])

    numbers = {
        "ratio": K.RATIO, "arm": ARM, "router_at": list(d), "follower_at": list(follower_at), "follower_d": FOLLOWER, "bit": BIT,
        "sk": SK, "blk": BLK, "shaft_d": SHAFT_D, "on_hand": ON_HAND, "used": used, "shafts": shafts, "collar": COLLAR, "washer": WASHER, "play": PLAY,
        "ply": PLY, "beam": BEAM, "low_h": LOW_H, "arm1_h": arm1_h, "thin_h": THIN_H, "post": POST, "ends": ENDS, "wedge": WEDGE, "pack": PACK, "rl_off": rl_off, "keeper": KEEPER,
        "router": {"d": ROUTER_D, "bare": ROUTER_BARE, "grip": ROUTER_GRIP, "long": ROUTER_L, "bit_out": BIT_OUT, "nut_face": NUT_FACE, "v_axis": v_axis},
        "z": {"tip": tip, "rim": rim, "low": low, "high": high, "pair": pair_z, "single": single_z, "blocks": blocks_z, "shaft": shaft_z, "spoil": SPOIL, "tile": TILE_T, "into": INTO},
        "plate": PLATE, "follower_up": FOLLOWER_UP, "near": NEAR, "centres": centres, "work": work, "sleeve": SLEEVE, "sleeve_leaves": SLEEVE[0] * K.RATIO, "base": BASE,
        "tile": {"outline": [[round(x, 4), round(y, 4)] for x, y in tile], "area": n["tile"]["area"], "swing": swing},
        "sweep": {"places": len(places), "off": off, "elbow": [min(elbows), max(elbows)], "least": least[0], "least_between": least[1], "least_at": list(least[2]), "wrong_side": told[0], "wrong_between": told[1]},
        "drawn": {"follower": list(drawn_at), **{k: list(ps[k]) for k in ("O", "A", "B", "C", "P", "bit", "follower", "u1", "u2")}, "elbow": ps["elbow"]},
        "true": {**true, "hand": HAND_N, "rod": rod, "print_off": PRINT_OFF, "rod_bends": rod_bends, "all": sum(true.values())},
        "cutlist": [{"part": r_[0], "layers": r_[1], "long": r_[2], "wide": r_[3]} for r_ in rows],
        "made_of": {name: v[1] for name, v in drawn.items()},
        "bodies": {k: [list(v) for v in b_] for k, b_ in made.items()},
    }
    with open(os.path.join(OUT, "pantograph.json"), "w") as fh:
        json.dump(numbers, fh)
    print("done")


def _pose(arm, d, follower):
    """linkage.pose with the router's sideways offset taken toward its link's face, whichever side that is: the face
    is on the side of arm 2's line that arm 1 points to."""
    for side in (1.0, -1.0):
        ps = K.pose(arm, (d[0], side * d[1]), follower)
        if ps is None:
            return None
        if (K.left(ps["u2"])[0] * ps["u1"][0] + K.left(ps["u2"])[1] * ps["u1"][1] > 0) == (side > 0):
            return ps
    return ps


def _normals(outline):
    """The outward normal at each point of a closed outline."""
    m = len(outline)
    a2 = sum(outline[i][0] * outline[(i + 1) % m][1] - outline[(i + 1) % m][0] * outline[i][1] for i in range(m))
    sgn = 1.0 if a2 > 0 else -1.0
    out = []
    for i in range(m):
        p0, p2 = outline[i - 1], outline[(i + 1) % m]
        tx, ty = p2[0] - p0[0], p2[1] - p0[1]
        ln = math.hypot(tx, ty)
        out.append((sgn * ty / ln, -sgn * tx / ln))
    return out


if __name__ == "__main__":
    main()
