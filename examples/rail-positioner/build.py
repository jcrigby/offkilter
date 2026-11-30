#!/usr/bin/env python3
"""A two-axis router positioner on round rail.

The router positioner (examples/router-positioner) holds the owner's
Bosch Colt on its side and places it along the bit and up and down, as
three plywood boxes sliding one inside the next. This is the same
job on the owner's two sets of 20 mm round rail, bought for the router
lift and never cut: two shafts, four end supports and four ball-bushing
blocks to an axis.

Everything stacks sideways off one plywood wall that stands beside the
router. Two shafts stand upright on the wall and a plate rides up and
down on them: the height. Two shafts lie level on that plate, one above
the other, pointing at the work, and a second plate rides along them:
the depth. The router is clamped to that plate in the block the first
positioner drew for it. Each axis has its screw in the gap beside its
shafts.

The stick sled (examples/stick-sled) reads out/positioner.json: the
numbers it takes are the first positioner's to the tenth, so its table
is the same rows.

    cargo build --release -p ok-mcp
    python3 examples/rail-positioner/build.py
    cargo test -p ok-render --test rail_positioner   # what CI runs

Writes out/positioner.okpart, pictures, out/cutlist.csv (the plywood,
the shafts and what is bought) and out/positioner.json with the numbers
the test checks and the sled reads.

Frame: x along the bit from the face, the plane nothing fixed stands in
front of, toward the rear; y sideways from the bit's axis toward the
wall; z up from what the module stands on. Every part is drawn at home:
drawn back, and down.
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")

# The router: the owner's Bosch Colt out of its base, as examples/router-positioner measured it. Its README says which
# of these are the owner's callipers and which are read off photographs. Lengths are from the rim, the front edge of
# the aluminium ring.
ROUTER = {"d": 70.71, "ring": 18.0, "plastic": 69.0, "housing": 51.0, "grip": [76.5, 105.0], "cap": 76.0, "length": 156.0, "nose": [44.0, 14.2], "collet": [20.0, 12.5],
          "nut_face": 30.0, "flats": 9.49, "shank_in": 32.0, "chin": [88.0, 130.0, 15.0, 45.5], "hump": [101.0, 119.0, 22.0, 44.5]}
ROUTER["shaft"] = [13.0, ROUTER["nut_face"] - ROUTER["nose"][1] - ROUTER["collet"][1]]
ROUTER_KG = 1.5                 # the Colt's motor, out of its base. Not weighed
X_TRAVEL, Z_TRAVEL = 80.0, 80.0  # as the first positioner's: the sled uses 78 of the one and under half of the other

# The rail. Across, thick and high for a support, and long and high for a block, are the owner's callipers' (2026-11-30);
# the two heights of a shaft's centre, 31 and 21, the owner confirmed the same day. A block's width is a catalogue's still.
SK = (60.2, 20.0, 31.0, 50.8)   # an SK20 shaft support: its base across, thick along the shaft, base to the shaft's centre, high
BLK = (54.0, 50.1, 40.7, 21.0)  # an SC20UU block: across, long along the shaft, high, its mounting face to the shaft's centre
SHAFT_D = 20.0
SHAFT_BOUGHT, SHAFTS, SUPPORTS, BLOCKS = 1000.0, 4, 8, 8        # the owner's two sets: each two shafts, four supports, four blocks
END = 5.0                       # a block comes no nearer a support than this at either end of its travel
X_APART, Z_APART = 100.0, 104.0  # the two blocks on one shaft, centre to centre
X_SHAFTS = 60.0                 # the two level shafts, above and below the bit's axis
STEEL_E = 200000.0              # MPa
PLAY = 0.02                     # what a ball bushing of this kind is usually let have on its shaft, across. Not measured: the README says how to find it

PLY, T12 = 19.05, 12.7          # 3/4 in and 1/2 in plywood, nominal
# The router's mount is the first positioner's block: two layers of 3/4 in glued up, bored once for the body, split by
# a saw kerf and pinched by two bolts, with the same printed liner on the plastic behind the ring. Here one side of
# it is screwed to the cradle plate.
BLOCK, BLOCK_L, BLOCK_AT, BODY_FIT = 97.6, 2 * PLY, 1.0, 0.6
# What the sled takes: with the depth at home the collet nut's face is this far behind the face, and the bit's axis
# this far over the base with the height at home. Both are the first positioner's, so the sled does not change.
NUT_BEHIND = 65.9
HOME_UP = 103.65

# The screws, as the first positioner's: M8 rod, a brass coupling nut caged with a little play, a thrust bearing and a
# collar each side of a bulkhead, a rigid coupling, a NEMA 17. The controller's steps are for this pitch.
SCREW_D, SCREW_PITCH = 8.0, 1.25
NUT_AF, NUT_L, NUT_LEAD, TIP_CLEAR = 13.0, 24.0, 3.0, 4.0
CAGE = (44.0, 40.0)             # the block a nut is caged in: across, and along the screw
CHAMBER = 35.5                  # between a bulkhead and a motor's plate: collar, coupling
MOTOR = (42.3, 40.0)            # a NEMA 17: square, long
GUSSET = (120.0, 200.0)         # the wall's two braces: along the base, and up the wall

# Play. A ball bushing is not adjustable, and the bit's tip stands well in front of the nearest block, so any play is
# magnified there. The router hangs to one side of both pairs of shafts, which presses every bushing one way; a
# heavy cut along the work can push some of them back the other way. Three sprung ball plungers in the cradle's nut
# block push off the height plate's face and add to the weight's push, so that no bushing changes sides.
CUT_N = 15.0                    # the heaviest push the sled's table makes at the bit's tip, rounded up from its 14.4
BIT_OUT = 42.0                  # the bit out of the collet nut on the sled, about
PLUNGERS, PLUNGER_N = 3, 60.0   # M8 ball plungers, heavy: how many, and what each pushes with at mid stroke. Two pressed every bushing 1.4 times over
KEEP = 1.5                      # every bushing stays pressed its own way by this many times what the cut takes from it


def main():
    os.makedirs(OUT, exist_ok=True)
    r = ROUTER
    # -- along the bit ---------------------------------------------------------
    sk_front = (0.0, SK[1])
    deep = [(sk_front[1] + END + k * X_APART, sk_front[1] + END + k * X_APART + BLK[1]) for k in (0, 1)]      # the level blocks with the depth run right out
    home = [(a + X_TRAVEL, b + X_TRAVEL) for a, b in deep]
    sk_rear = (home[1][1] + END, home[1][1] + END + SK[1])
    x_shaft = (sk_front[0], sk_rear[1])
    rim = NUT_BEHIND + r["nut_face"]                # the router's rim behind the face, at home
    block_x = (rim + BLOCK_AT, rim + BLOCK_AT + BLOCK_L)
    cradle_x = (block_x[0], home[1][1])
    if cradle_x[0] - X_TRAVEL < 0.0 or block_x[1] > home[1][1]:
        raise SystemExit("the router's block is in front of the face with the depth run out, or behind the cradle's blocks")
    # -- sideways ------------------------------------------------------------------
    cradle_y = (BLOCK / 2, BLOCK / 2 + PLY)
    xs_y = cradle_y[1] + BLK[3]                     # the level shafts
    zplate_y = (xs_y + SK[2], xs_y + SK[2] + PLY)
    zs_y = zplate_y[1] + BLK[3]                     # the upright shafts
    wall_y = (zs_y + SK[2], zs_y + SK[2] + PLY)
    # A support's top stands 19.8 off its shaft's centre and a block's mounting face 21: the plate on the blocks
    # passes 1.2 over the supports, which is how the two are made to be used together.
    if xs_y - (SK[3] - SK[2]) < cradle_y[1] + 1.0:
        raise SystemExit("a level shaft's support meets the cradle plate")
    # -- up ----------------------------------------------------------------------------
    half_x = X_SHAFTS + SK[0] / 2 + 5.0             # the height plate, above and below the bit's axis: the level shafts' supports and a margin
    half_c = X_SHAFTS + BLK[0] / 2 + 5.0            # the cradle plate: the level blocks
    zb = Z_APART / 2 + BLK[1] / 2
    z_shaft = (HOME_UP - zb - END - SK[1], HOME_UP + Z_TRAVEL + zb + END + SK[1])
    zs_x = (SK[0] / 2 + 10.0, x_shaft[1] - SK[0] / 2 - 10.0)        # the two upright shafts, along the bit
    if z_shaft[0] < 0.0 or HOME_UP - half_x < 5.0 or zb > half_x:
        raise SystemExit(f"an upright shaft goes {z_shaft[0]:.1f} below the base, the height plate is within 5 of it, or its blocks are off it")
    # -- the two screws ----------------------------------------------------------------
    # Depth: level with the bit's axis, between the level shafts, in the gap from the cradle plate to the height plate.
    xscrew_y = (cradle_y[1] + zplate_y[0]) / 2
    xcage = (home[1][1] - CAGE[1], home[1][1])      # the nut's cage on the cradle's back, at its rear end
    xbulk = (sk_rear[1] + 5.0, sk_rear[1] + 5.0 + PLY)
    xmotor_plate = (xbulk[1] + CHAMBER, xbulk[1] + CHAMBER + T12)
    xmotor = (xmotor_plate[1], xmotor_plate[1] + MOTOR[1])
    xscrew = (xcage[0] - X_TRAVEL - NUT_LEAD, xbulk[1] + 12.0)
    zplate_x = (0.0, xmotor_plate[1])               # the height plate carries the depth's bulkhead and motor on its rear end
    # Height: upright, half way between the upright shafts, in the gap from the height plate to the wall.
    zscrew_x, zscrew_y = (zs_x[0] + zs_x[1]) / 2, (zplate_y[1] + wall_y[0]) / 2
    zcage = (HOME_UP - half_x + 5.0, HOME_UP - half_x + 5.0 + CAGE[1])
    zbulk = (z_shaft[1] + 5.0, z_shaft[1] + 5.0 + PLY)
    zmotor_plate = (zbulk[1] + CHAMBER, zbulk[1] + CHAMBER + T12)
    zmotor = (zmotor_plate[1], zmotor_plate[1] + MOTOR[1])
    zscrew = (zcage[0] - NUT_LEAD, zbulk[1] + 12.0)
    wall_z = (0.0, zmotor_plate[1])
    if zscrew[0] < TIP_CLEAR or xscrew[0] < sk_front[1] + TIP_CLEAR or CAGE[0] / 2 > X_SHAFTS - BLK[0] / 2 - 3.0 or CAGE[0] / 2 > (zs_x[1] - zs_x[0]) / 2 - BLK[0] / 2 - 3.0:
        raise SystemExit("a screw's tip or its nut's cage does not fit between the shafts")
    size = (wall_y[1] + BLOCK / 2, xmotor[1], zmotor[1])
    print(f"along the bit: level shafts {x_shaft[1]:.0f} long, the router's rim {rim:.1f} behind the face at home and {rim - X_TRAVEL:.1f} run out; the module {xmotor[1]:.0f} deep with the depth's motor")
    print(f"sideways from the bit: cradle plate at {cradle_y[0]:.1f}, level shafts {xs_y:.1f}, height plate {zplate_y[0]:.1f}, upright shafts {zs_y:.1f}, wall {wall_y[0]:.1f} to {wall_y[1]:.1f}")
    print(f"up: the bit {HOME_UP:.2f} to {HOME_UP + Z_TRAVEL:.2f} over the base; upright shafts {z_shaft[1] - z_shaft[0]:.0f} long from {z_shaft[0]:.2f}; the height plate {HOME_UP - half_x:.1f} over the base at home; {zmotor[1]:.0f} tall with the height's motor")

    # -- the rail on hand ----------------------------------------------------------------
    cuts = [x_shaft[1] - x_shaft[0]] * 2 + [z_shaft[1] - z_shaft[0]] * 2
    from_each = cuts[0] + cuts[2]
    if from_each > SHAFT_BOUGHT - 6.0:
        raise SystemExit("a level and an upright shaft do not come out of one bought shaft")
    print(f"rail: 8 supports of {SUPPORTS}, 8 blocks of {BLOCKS}; two of the {SHAFTS} shafts cut {cuts[0]:.0f} + {cuts[2]:.0f} with {SHAFT_BOUGHT - from_each:.0f} over, two left whole")

    # -- how far it gives, and whether the bushings stay pressed ------------------------
    inertia = math.pi * SHAFT_D ** 4 / 64.0

    def sinks(span, load, at, where):
        """A beam held at its two ends: how far it moves at `where` under `load` at `at`."""
        a_, x_ = (at, where) if where <= at else (span - at, span - where)
        b_ = span - a_
        return load * b_ * x_ * (span * span - b_ * b_ - x_ * x_) / (6.0 * STEEL_E * inertia * span)
    span = sk_rear[0] - sk_front[1]
    tip_run = rim - X_TRAVEL - r["nut_face"] - BIT_OUT             # the bit's tip from the face, the depth run out: in front of it
    gives, loads = [], []
    for name, blocks, tip in (("run out", deep, tip_run), ("home", home, tip_run + X_TRAVEL)):
        at = [(a + b) / 2 - sk_front[1] for a, b in blocks]
        lever = (blocks[0][0] + blocks[0][1]) / 2 - tip
        front, rear = CUT_N * (1 + lever / X_APART) / 2, -CUT_N * lever / X_APART / 2      # a push sideways at the tip, on each of the two shafts
        d = [sinks(span, front, at[0], w) + sinks(span, rear, at[1], w) for w in at]
        gives.append({"at": name, "lever": lever, "tip": d[0] + (d[0] - d[1]) * lever / X_APART, "front": front, "rear": rear})
        loads.append(front)
    give = max(g["tip"] for g in gives)
    lever = max(g["lever"] for g in gives)
    slop = PLAY * (1 + 2 * lever / X_APART)        # what the play would be at the tip if nothing took it up
    # The weight's push on each level bushing: the router and its cradle hang xs_y from the level shafts' plane.
    hung = (ROUTER_KG + 0.8) * 9.81                # the router, its block and the cradle plate
    weight_push = hung * xs_y / (2 * X_SHAFTS) / 2      # on each bushing, sideways: toward the router on the upper shaft, away on the lower
    spring_push = PLUNGERS * PLUNGER_N / 4.0
    # The upper shaft's bushings are pulled toward the router by the weight, and the plungers push the cradle the same
    # way. The lower shaft's are pushed away by the weight and toward the router by the plungers: the plungers win.
    upper, lower = weight_push + spring_push, spring_push - weight_push
    worst_cut = max(loads)
    keeps = min(upper, lower) / worst_cut
    print(f"a push of {CUT_N:.0f} N sideways at the bit's tip, {lever:.0f} in front of the nearest block: the level shafts let the tip move {1000 * give:.1f} um. "
          f"A play of {PLAY} in the bushings would be {1000 * slop:.0f} um there if nothing took it up")
    print(f"the weight presses each level bushing {weight_push:.1f} N sideways, {PLUNGERS} plungers of {PLUNGER_N:.0f} N another {spring_push:.0f}: {min(upper, lower):.1f} N or more on every one, "
          f"and the cut takes at most {worst_cut:.1f}: pressed {keeps:.1f} times over")
    if keeps < KEEP or give > 0.005:
        raise SystemExit("a cut can push a bushing off its side, or the shafts bend more than a finished face allows")

    # -- drawing -----------------------------------------------------------------------------
    path = os.path.join(OUT, "positioner.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "positioner"})
    z0 = HOME_UP                                    # the bit's axis, at home

    def box(p, name, x, y, z, op="new"):
        s = p.sketch("top", z[0], name)
        p.rect(s, (x[0], y[0]), (x[1], y[1]))
        return p.extrude(s, z[1] - z[0], op=op, name=name)

    def xcyl(p, name, x, c, d, op="new"):
        s = p.sketch("right", x[0], name)
        p.circle(s, c, d / 2)
        return p.extrude(s, x[1] - x[0], op=op, name=name)

    def zcyl(p, name, z, c, d, op="new"):
        s = p.sketch("top", z[0], name)
        p.circle(s, c, d / 2)
        return p.extrude(s, z[1] - z[0], op=op, name=name)

    def wall(p):
        box(p, "wall", zplate_x, wall_y, wall_z)
        box(p, "foot", (zplate_x[0], zplate_x[1]), (wall_y[1], wall_y[1] + GUSSET[0]), (0.0, PLY), op="add")
        for x in ((zplate_x[0], zplate_x[0] + PLY), (zplate_x[1] - PLY, zplate_x[1])):
            s = p.sketch("right", x[0], "brace")
            p.polygon(s, [(wall_y[1], PLY), (wall_y[1] + GUSSET[0], PLY), (wall_y[1], PLY + GUSSET[1])])
            p.extrude(s, PLY, op="add", name="brace")

    def z_supports(p):
        for x in zs_x:
            for z in ((z_shaft[0], z_shaft[0] + SK[1]), (z_shaft[1] - SK[1], z_shaft[1])):
                box(p, "SK20 on the wall", (x - SK[0] / 2, x + SK[0] / 2), (wall_y[0] - SK[3], wall_y[0]), z)
                zcyl(p, "bore", (z[0] - 0.5, z[1] + 0.5), (x, zs_y), SHAFT_D + 0.1, op="remove")

    def z_shafts(p):
        for x in zs_x:
            zcyl(p, f"upright shaft, {z_shaft[1] - z_shaft[0]:.0f}", z_shaft, (x, zs_y), SHAFT_D)

    def z_blocks(p):
        for x in zs_x:
            for c in (z0 - Z_APART / 2, z0 + Z_APART / 2):
                box(p, "SC20UU on the height plate", (x - BLK[0] / 2, x + BLK[0] / 2), (zplate_y[1], zplate_y[1] + BLK[2]), (c - BLK[1] / 2, c + BLK[1] / 2))
                zcyl(p, "bore", (c - BLK[1] / 2 - 0.5, c + BLK[1] / 2 + 0.5), (x, zs_y), SHAFT_D + 0.1, op="remove")

    def z_plate(p):
        box(p, "height plate", zplate_x, zplate_y, (z0 - half_x, z0 + half_x))
        # on its rear end, the depth's bulkhead and motor plate, standing off its face
        for name, x in (("depth's bulkhead", xbulk), ("depth's motor plate", xmotor_plate)):
            box(p, name, x, (xscrew_y - MOTOR[0] / 2 - 4.0, zplate_y[0]), (z0 - MOTOR[0] / 2 - 4.0, z0 + MOTOR[0] / 2 + 4.0), op="add")
        xcyl(p, "the screw's way", (xbulk[0] - 0.5, xmotor_plate[1] + 0.5), (xscrew_y, z0), 22.5, op="remove")
        # and on its back, low down, the height's nut cage
        box(p, "height's nut cage", (zscrew_x - CAGE[0] / 2, zscrew_x + CAGE[0] / 2), (zplate_y[1], zscrew_y + CAGE[0] / 2), zcage, op="add")
        zcyl(p, "the nut's way", (zcage[0] - 0.5, zcage[1] + 0.5), (zscrew_x, zscrew_y), NUT_AF + 2.0, op="remove")

    def x_supports(p):
        for dz in (-X_SHAFTS, X_SHAFTS):
            for x in (sk_front, sk_rear):
                box(p, "SK20 on the height plate", x, (zplate_y[0] - SK[3], zplate_y[0]), (z0 + dz - SK[0] / 2, z0 + dz + SK[0] / 2))
                xcyl(p, "bore", (x[0] - 0.5, x[1] + 0.5), (xs_y, z0 + dz), SHAFT_D + 0.1, op="remove")

    def x_shafts(p):
        for dz in (-X_SHAFTS, X_SHAFTS):
            xcyl(p, f"level shaft, {x_shaft[1] - x_shaft[0]:.0f}", x_shaft, (xs_y, z0 + dz), SHAFT_D)

    def x_blocks(p):
        for dz in (-X_SHAFTS, X_SHAFTS):
            for x in home:
                box(p, "SC20UU on the cradle", x, (cradle_y[1], cradle_y[1] + BLK[2]), (z0 + dz - BLK[0] / 2, z0 + dz + BLK[0] / 2))
                xcyl(p, "bore", (x[0] - 0.5, x[1] + 0.5), (xs_y, z0 + dz), SHAFT_D + 0.1, op="remove")

    def cradle(p):
        box(p, "cradle plate", cradle_x, cradle_y, (z0 - half_c, z0 + half_c))
        box(p, "depth's nut cage", xcage, (cradle_y[1], xscrew_y + CAGE[0] / 2), (z0 - CAGE[0] / 2, z0 + CAGE[0] / 2), op="add")
        xcyl(p, "the nut's way", (xcage[0] - 0.5, xcage[1] + 0.5), (xscrew_y, z0), NUT_AF + 2.0, op="remove")
        box(p, "router's block", block_x, (-BLOCK / 2, BLOCK / 2), (z0 - BLOCK / 2, z0 + BLOCK / 2), op="add")
        xcyl(p, "bore for the body", (block_x[0] - 0.5, block_x[1] + 0.5), (0.0, z0), r["d"] + BODY_FIT, op="remove")

    def router(p):
        xcyl(p, "ring and body", (rim, rim + r["housing"]), (0.0, z0), r["d"])
        xcyl(p, "grip and cap", (rim + r["housing"], rim + r["length"]), (0.0, z0), r["grip"][0], op="add")
        xcyl(p, "nose", (rim - r["nose"][1], rim), (0.0, z0), r["nose"][0], op="add")
        xcyl(p, "spindle", (rim - r["nose"][1] - r["shaft"][1], rim - r["nose"][1]), (0.0, z0), r["shaft"][0], op="add")
        xcyl(p, "collet nut", (rim - r["nut_face"], rim - r["nose"][1] - r["shaft"][1]), (0.0, z0), r["collet"][0], op="add")
        xcyl(p, "bit", (rim - r["nut_face"] - BIT_OUT, rim - r["nut_face"]), (0.0, z0), 6.35, op="add")

    def x_drive(p):
        xcyl(p, "depth's screw", xscrew, (xscrew_y, z0), SCREW_D)
        box(p, "depth's motor", xmotor, (xscrew_y - MOTOR[0] / 2, xscrew_y + MOTOR[0] / 2), (z0 - MOTOR[0] / 2, z0 + MOTOR[0] / 2))

    def z_drive(p):
        zcyl(p, "height's screw", zscrew, (zscrew_x, zscrew_y), SCREW_D)
        box(p, "height's motor", (zscrew_x - MOTOR[0] / 2, zscrew_x + MOTOR[0] / 2), (zscrew_y - MOTOR[0] / 2, zscrew_y + MOTOR[0] / 2), zmotor)

    def z_head(p):
        # on the wall, over the upright shafts: the height's bulkhead and motor plate
        for name, z in (("height's bulkhead", zbulk), ("height's motor plate", zmotor_plate)):
            box(p, name, (zscrew_x - MOTOR[0] / 2 - 4.0, zscrew_x + MOTOR[0] / 2 + 4.0), (zscrew_y - MOTOR[0] / 2 - 4.0, wall_y[0]), z)
            zcyl(p, "the screw's way", (z[0] - 0.5, z[1] + 0.5), (zscrew_x, zscrew_y), 22.5, op="remove")

    # name, how it is drawn, and what it moves with: nothing, the height, or the height and the depth
    parts = [("Wall", wall, ""), ("Upright supports SK20", z_supports, ""), ("Upright shafts", z_shafts, ""), ("Height drive mounts", z_head, ""), ("Height drive", z_drive, ""),
             ("Height blocks SC20UU", z_blocks, "z"), ("Height plate", z_plate, "z"), ("Level supports SK20", x_supports, "z"), ("Level shafts", x_shafts, "z"), ("Depth drive", x_drive, "z"),
             ("Level blocks SC20UU", x_blocks, "xz"), ("Cradle", cradle, "xz"), ("Router", router, "xz")]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Two-axis router positioner on round rail"}, {"type": "rename_tab", "tab": 1, "name": parts[0][0]}]})
    tabs, bodies = {}, {}
    for i, (title, make, _) in enumerate(parts):
        tabs[title] = 1 if i == 0 else new_tab(mcp, {"type": "add_part_studio", "name": title})
        part = Part(mcp, tabs[title], title)
        make(part)
        bodies[title] = part.bodies()
        print(f"{title}: " + ", ".join(f"{v:.0f} mm3" for _, v in bodies[title]))

    def assembled(name, depth, height):
        tab = new_tab(mcp, {"type": "add_assembly", "name": name})
        ops = [{"type": "assembly", "tab": tab, "op": {"type": "add_instance", "studio": tabs[t], "body": k, "name": t if len(bodies[t]) == 1 else f"{t} {k + 1}", "fixed": True,
                                                       "placement": {"position": {"x": -depth if "x" in m else 0.0, "y": 0.0, "z": height if "z" in m else 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}}}
               for t, _, m in parts for k in range(len(bodies[t]))]
        text = mcp.call("apply", {"ops": ops})
        if "ERROR:" in text:
            raise SystemExit(text)
        return tab
    at_home = assembled("Home", 0.0, 0.0)
    run_out = assembled("Run out and up", X_TRAVEL, Z_TRAVEL)
    mcp.call("screenshot", {"tab": at_home, "view": "-0.7,-0.55,0.45", "width": 1500, "height": 1000, "path": os.path.join(OUT, "positioner.png")})
    mcp.call("screenshot", {"tab": run_out, "view": "-0.7,-0.55,0.45", "width": 1500, "height": 1000, "path": os.path.join(OUT, "positioner-run-out.png")})
    mcp.call("screenshot", {"tab": at_home, "view": "0,0,1", "width": 1300, "height": 1000, "path": os.path.join(OUT, "top.png")})
    mcp.call("screenshot", {"tab": at_home, "view": "-1,0,0", "width": 1300, "height": 1000, "path": os.path.join(OUT, "front.png")})
    mcp.close()

    # -- what to cut and buy -------------------------------------------------------------
    rows = [("wall", "3/4 ply", zplate_x[1] - zplate_x[0], wall_z[1], 1), ("wall's foot", "3/4 ply", zplate_x[1] - zplate_x[0], GUSSET[0], 1), ("wall's braces, triangles", "3/4 ply", GUSSET[0], GUSSET[1], 2),
            ("height plate", "3/4 ply", zplate_x[1] - zplate_x[0], 2 * half_x, 1), ("cradle plate", "3/4 ply", cradle_x[1] - cradle_x[0], 2 * half_c, 1),
            ("router's block, two layers glued", "3/4 ply", BLOCK, BLOCK, 2), ("bulkheads", "3/4 ply", MOTOR[0] + 8.0, MOTOR[0] + 8.0, 2), ("motor plates", "1/2 ply", MOTOR[0] + 8.0, MOTOR[0] + 8.0, 2),
            ("nut cages, glued up", "3/4 ply", CAGE[0], CAGE[1], 4),
            ("level shafts", "20 mm shaft", cuts[0], 0.0, 2), ("upright shafts", "20 mm shaft", cuts[2], 0.0, 2)]
    with open(os.path.join(OUT, "cutlist.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "of", "long", "wide", "how many"])
        for row in rows:
            w.writerow([row[0], row[1], round(row[2], 1), round(row[3], 1), row[4]])

    def span3(x, y, z):
        return {"x": list(x), "y": list(y), "z": list(z)}
    # What the sled draws of it: its plates, supports, blocks, motors and the router's block as boxes, at home, each
    # with what it moves with. No two of them share anything. The shafts and screws are left out: a block drawn as
    # a box would have its shaft inside it.
    half_m = MOTOR[0] / 2 + 4.0
    envelope = [{"name": "height plate", "moves": "z", **span3(zplate_x, zplate_y, (z0 - half_x, z0 + half_x))},
                {"name": "router's block", "moves": "xz", **span3(block_x, (-BLOCK / 2, BLOCK / 2), (z0 - BLOCK / 2, z0 + BLOCK / 2))},
                {"name": "cradle plate", "moves": "xz", **span3(cradle_x, cradle_y, (z0 - half_c, z0 + half_c))},
                {"name": "wall", "moves": "", **span3(zplate_x, wall_y, wall_z)},
                {"name": "wall's foot and braces", "moves": "", **span3(zplate_x, (wall_y[1], wall_y[1] + GUSSET[0]), (0.0, PLY + GUSSET[1]))},
                {"name": "height's bulkhead to its motor", "moves": "", **span3((zscrew_x - half_m, zscrew_x + half_m), (zscrew_y - half_m, wall_y[0]), (zbulk[0], zmotor[1]))},
                {"name": "depth's bulkhead to its motor", "moves": "z", **span3((xbulk[0], xmotor[1]), (xscrew_y - half_m, zplate_y[0]), (z0 - half_m, z0 + half_m))},
                {"name": "depth's nut cage", "moves": "xz", **span3(xcage, (cradle_y[1], xscrew_y + CAGE[0] / 2), (z0 - CAGE[0] / 2, z0 + CAGE[0] / 2))},
                {"name": "height's nut cage", "moves": "z", **span3((zscrew_x - CAGE[0] / 2, zscrew_x + CAGE[0] / 2), (zplate_y[1], zscrew_y + CAGE[0] / 2), zcage)}]
    for x in zs_x:
        for z in ((z_shaft[0], z_shaft[0] + SK[1]), (z_shaft[1] - SK[1], z_shaft[1])):
            envelope.append({"name": "upright support", "moves": "", **span3((x - SK[0] / 2, x + SK[0] / 2), (wall_y[0] - SK[3], wall_y[0]), z)})
        for c in (z0 - Z_APART / 2, z0 + Z_APART / 2):
            envelope.append({"name": "height block", "moves": "z", **span3((x - BLK[0] / 2, x + BLK[0] / 2), (zplate_y[1], zplate_y[1] + BLK[2]), (c - BLK[1] / 2, c + BLK[1] / 2))})
    for dz in (-X_SHAFTS, X_SHAFTS):
        for x in (sk_front, sk_rear):
            envelope.append({"name": "level support", "moves": "z", **span3(x, (zplate_y[0] - SK[3], zplate_y[0]), (z0 + dz - SK[0] / 2, z0 + dz + SK[0] / 2))})
        for x in home:
            envelope.append({"name": "level block", "moves": "xz", **span3(x, (cradle_y[1], cradle_y[1] + BLK[2]), (z0 + dz - BLK[0] / 2, z0 + dz + BLK[0] / 2))})
    numbers = {
        "router": r, "travel": {"x": X_TRAVEL, "z": Z_TRAVEL}, "nut_behind": NUT_BEHIND, "home_up": HOME_UP, "rim_home": rim,
        "reach": {"head": BLOCK / 2, "tail": wall_y[1] + GUSSET[0]}, "depth": xmotor[1], "top": zmotor[1], "size": list(size), "envelope": envelope,
        "screw": {"d": SCREW_D, "pitch": SCREW_PITCH, "per_step": SCREW_PITCH / 200.0, "nut": [NUT_AF, NUT_L], "lead": NUT_LEAD, "tip_clear": TIP_CLEAR},
        "rail": {"sk": SK, "blk": BLK, "shaft_d": SHAFT_D, "bought": [SHAFT_BOUGHT, SHAFTS, SUPPORTS, BLOCKS], "end": END, "x_apart": X_APART, "z_apart": Z_APART, "x_shafts": X_SHAFTS,
                 "cuts": cuts, "over": SHAFT_BOUGHT - from_each},
        "x": {"sk_front": sk_front, "sk_rear": sk_rear, "blocks_home": home, "blocks_out": deep, "shaft": x_shaft, "block": block_x, "cradle": cradle_x, "cage": xcage, "screw": xscrew, "bulkhead": xbulk,
              "motor": xmotor, "screw_y": xscrew_y},
        "y": {"cradle": cradle_y, "level_shafts": xs_y, "height_plate": zplate_y, "upright_shafts": zs_y, "wall": wall_y},
        "z": {"shaft": z_shaft, "half_plate": half_x, "half_cradle": half_c, "blocks": zb, "cage": zcage, "screw": zscrew, "bulkhead": zbulk, "motor": zmotor, "shafts_x": zs_x, "screw_x": zscrew_x, "screw_y": zscrew_y,
              "plate_x": zplate_x, "wall": wall_z},
        "block": {"square": BLOCK, "long": BLOCK_L, "at": BLOCK_AT, "body_fit": BODY_FIT},
        "give": {"cut": CUT_N, "bit_out": BIT_OUT, "span": span, "steel_e": STEEL_E, "at": gives, "tip": give, "lever": lever, "play": PLAY, "slop": slop},
        "press": {"kg": ROUTER_KG + 0.8, "weight": weight_push, "plungers": [PLUNGERS, PLUNGER_N], "spring": spring_push, "least": min(upper, lower), "cut": worst_cut, "keeps": keeps, "keep": KEEP},
        "moves": {t: m for t, _, m in parts},
        "bodies": {k: [list(v) for v in b_] for k, b_ in bodies.items()},
    }
    with open(os.path.join(OUT, "positioner.json"), "w") as fh:
        json.dump(numbers, fh, indent=1)
    print(f"the module: {size[0]:.0f} along the work, {size[1]:.0f} deep, {size[2]:.0f} tall")


if __name__ == "__main__":
    main()
