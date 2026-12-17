"""The dome router: the jig that cuts the wood faces for the puzzle
sphere's pieces (examples/puzzle-sphere), a blank a piece, concave
underneath to sit on a printed piece's top and convex on top.

A turntable spins the blank about a vertical axis. Over it the router
hangs on a parallelogram, two equal links a side between pivots in
the frame's uprights and pins on the router's carriage, so it swings
without tilting: its bit stays vertical and every point of the
carriage, the ball of the bit among them, moves on an arc of the
links' length about a point no pivot marks, the middle of the
upright's pivots moved by the carriage's offset. That point is on the
turntable's axis, so the ball's centre sweeps a sphere about it, and
an upright ball-nose bit cuts a sphere the ball's radius nearer it or
further from it, whatever the slope. One set of links hangs from the
upper pivots for the concave face; another, longer, stands on the
lower pivots for the convex face, the blank on a printed dome.

The parts as built: a plywood frame (base, two uprights, a back),
a turntable on two 608 bearings, links with a 608 in each end, a
printed carriage of two plates and a clamp ring on the Colt's bare
round, M8 bolts for pivots; the printed parts laid out on print
plates, the plywood in a cut list.

    cargo build --release -p ok-mcp
    python3 examples/dome-router/build.py        # the document, STLs, cut list, drawings and numbers
    cargo test -p ok-render --test dome_router   # what CI runs

Writes `out/dome_router.okpart` (a tab for each set-up at three swing
angles, and the print plates), `out/print_*.stl`, `out/cutlist.csv`,
`out/concave.svg`, `out/convex.svg` and `out/changeover.svg` (side
elevations), the pictures and `out/dome_router.json`.

Millimetres and degrees. The turntable's axis is z, its top z = 0;
the links swing in planes parallel to x z, the carriage moving in x
and z only; the router's axis is in the plane y = 0.
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")

# The faces to cut
RO = 60.0                   # the concave face: the puzzle sphere's outer radius, which the wood sits on
WOOD = 1.5                  # the face's thickness: a veneer, the print carrying the strength; 0.3 to sand and over a millimetre left; the ball grows to 123
BLANK = 60.0                # a blank, one a piece, square: the pocket in the platter registers it by its sides, either way up
BLANK_T = 8.0               # its stock: the dish 5.5 deep at its middle, the face 1.5 and a millimetre to spare
DISH_D = 50.0               # the dish across, where it meets the blank's face: the largest piece reaches 20 degrees from its middle, 41 across on the ball
PIECE_R = 20.5              # the largest piece's reach from its middle, its outline seen down the dish's axis
PIECE_BACK = 54.03          # the nearest any piece's flat back comes to the ball's centre (examples/puzzle-sphere's out/puzzle_sphere.json, row 1 piece 2)
GLUE = 0.1                  # the glue line between the dish and the piece's top

# The router (examples/rail-positioner's Colt, the owner's callipers in docs/HANDOFF.md)
BODY_D = 70.71              # the aluminium ring at the rim
RING_L = 6.0                # its length, a guess
BARE_D = 69.0               # the plastic of the bare round above it
BARE_L = 51.0               # the rim to the rubber grip
GRIP_D = 76.0               # the grip and cap, read off the photographs
BODY_L = 159.0              # the rim to the cap's top
NUT_D = 22.0                # the collet nut, a guess
NUT_FACE = 30.0             # the body's rim to the nut's face, a bit tightened
CLAMP_UP = 25.0             # the clamp's middle above the rim, on the bare round

# The bit (Freud 72-405, 1/8 in tapered ball tip on a 1/4 in shank, 63.5 long, 32 of it in the collet)
BALL = 1.5875               # the tip's radius
BIT_OUT = 63.5 - 32.0       # out of the nut's face
TAPER = 3.1                 # the flutes' flank, degrees a side
FLUTE = 20.0                # up the bit to the end of the taper, a guess
SHANK = 6.35 / 2

# The swing
THETA_MAX = 25.5            # the links from upright: the cut past the dish's rim, 24.6 degrees for the dish and 24 for the face; the ball still inside the pocket's walls
STOP = 26.0                 # where the stop pins hold the links, just past the furthest drawn
THETA_MIN = -3.0            # and a little past the axis the other way, so the middle is cut
POSES = (THETA_MIN, 14.0, THETA_MAX)

# The parallelogram
KZ = 100.0                  # the carriage's pins above the ball's centre, the clamp between: set by the jack screw, +-8
H = 60.0                    # the carriage's two pins apart in x, and the upright's two alike: square to the links at rest, so the parallelogram is a rectangle, its stiffest
Y = 72.0                    # the carriage plates' inner faces, either side: clear of the router (38 at the grip) with the clamp's arms between
PLATE = 8.0                 # a carriage plate's thickness, printed
LINK = 8.0                  # a link's, printed: a 608 is 7 wide
LINK_W = 30.0               # a link's width, round its bearings
SLACK = 1.0                 # a washer on the bearing's inner race, between plate and link and between link and upright
PLATE_U = 48.0              # a carriage plate either side of the bit's axis
PLATE_V = (65.0, 118.0)     # and from under the ball's centre to over it

# Bought parts
B608 = (22.0, 8.0, 7.0)     # a 608 bearing: outside, bore, width
POCKET = 22.05              # its press fit in a print
BOLT = 8.0                  # M8
CLEAR = 8.5                 # an M8 through a print or plywood
M5 = 5.5                    # the clamp's bolts
NUT8_R = 7.6                # an M8 nut's corners (13 across the flats), with room

# The clamp
CLAMP_R = 46.0              # the ring's outside
CLAMP_BORE = 69.2           # on the 69 bare round, a slit closing it
CLAMP_H = 20.0
ARM_W = 24.0                # an arm, in x, from the ring to its plate
SLOT = 8.0                  # the clamp's travel up and down the plates' slots, either way

# The table and frame
PLY = 19.05                 # 3/4 in plywood
TABLE_D = 100.0             # the platter: inside the carriage plates (2 x 72)
TABLE_T = 12.0
POCKET_SQ = 60.2            # the square pocket the blank drops into, a 0.1 clearance a side
WALL_H = 7.0                # its walls over the floor: the shims' 4 and 3 to hold the blank by
SHIM_T = 2.0                # a shim frame: a square the blank's size with the dish's hole, so the piece hangs through
SHIMS = 2                   # the stack for the last pass; one pass a shim, the first with none
FLOOR_RECESS = (51.0, 2.0)  # a hole in the pocket's floor for the piece's back when the stack is out: across, deep
GAUGE_T = 3.0               # a setting block's plate: a square the blank's size, so the pocket centres it
GAUGE_PAD = 12.0            # its pad across, under the ball, the links upright
GAUGE_HOLE = 8.0            # a hole in a corner to lift it out by
PIN_R = 4.0                 # a stop pin: an M8 through the upright into the links' plane
PIN_D = 25.0                # its centre from the -x link's upper pivot
HOUSING_D = 44.0            # the bearings' housing
FLANGE = (90.0, 6.0)        # its flange on the base: across, thick; screwed down through slots in x, to set the axis under the swing's centre
WASHER = 1.0                # between the top bearing's inner race and the platter
RECESS = (25.0, 8.0)        # a Forstner hole in the base under the axle, for its bolt's head to turn in: across, deep
BASE_TOP = -60.0            # the base's top, the platter's 60 over it
UP_X = (-80.0, 42.0)        # an upright's extent in x: the back panel at -80, clear of the router at the swing's -3 degrees
BASE_X = (-110.0, 110.0)
BASE_Y = 135.0

ARC = 1.0                   # degrees to a piece of a drawn arc

# Derived
RIM_H = math.sqrt(RO * RO - (DISH_D / 2) ** 2)               # the sphere's centre to the plane of the dish's rim
SAG = RO - RIM_H                                             # the dish's depth
STACK = SHIMS * SHIM_T                                       # the blank's underside over the pocket's floor, the last pass
SETUPS = {
    # the concave face: the sphere's centre above the blank so the dish meets the blank's top at its edge; the links hang
    "concave": {"face": RO, "centre": STACK + BLANK_T + RIM_H, "reach": RO - BALL, "way": -1.0},
    # the convex face: the blank turned over, its piece glued in the dish, on the dish's rim; the centre below the table; the links stand
    "convex": {"face": RO + WOOD, "centre": STACK - RIM_H, "reach": RO + WOOD + BALL, "way": 1.0},
}
BALL_TO_NUT = BIT_OUT - BALL                                   # the ball's centre below the nut's face
CLAMP_V = BALL_TO_NUT + NUT_FACE + CLAMP_UP                    # the clamp's middle above the ball's centre
YP = (Y, Y + PLATE)                                            # the slabs, in y, on the +y side
YL = (YP[1] + SLACK, YP[1] + SLACK + LINK)
YU = (YL[1] + SLACK, YL[1] + SLACK + PLY)
PIVOT_Z = {s: v["centre"] + KZ for s, v in SETUPS.items()}     # each set-up's pair of holes in the uprights
UP_TOP = max(PIVOT_Z.values()) + 25.0


def stop_pin(setup):
    """Where a set-up's stop pin goes: beside the -x link's upper pivot, so that link's side meets it at STOP.
    The two pins stay in for both set-ups, each clear of the other's links."""
    s = SETUPS[setup]
    phi = math.radians(STOP) + math.asin((LINK_W / 2 + PIN_R) / PIN_D)
    return (-H / 2 + PIN_D * math.sin(phi), PIVOT_Z[setup] + s["way"] * PIN_D * math.cos(phi))




def pose(setup, theta):
    """Where things are with the links `theta` degrees from upright:
    the ball's centre, the carriage's two pins and the upright's two
    (1 toward -x, 2 toward +x)."""
    s = SETUPS[setup]
    c = (0.0, s["centre"])
    mid = (0.0, c[1] + KZ)                                     # between the upright's pivots: the centre moved by the carriage's offset
    u = (math.sin(math.radians(theta)), s["way"] * math.cos(math.radians(theta)))   # down the hanging links, up the standing ones
    out = {"theta": theta, "ball": (c[0] + s["reach"] * u[0], c[1] + s["reach"] * u[1])}
    for k, dx in (("1", -H / 2), ("2", H / 2)):
        out["post_" + k] = (mid[0] + dx, mid[1])
        out["carriage_" + k] = (mid[0] + dx + s["reach"] * u[0], mid[1] + s["reach"] * u[1])
    return out


def arc(cx, cz, r, a0, a1):
    """Points on a circle in a plane, angles from its x axis, degrees."""
    n = max(2, math.ceil(abs(a1 - a0) / ARC))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def r2(pts):
    return [(round(x, 5), round(y, 5)) for x, y in pts]


def rp(q):
    return (round(q[0], 5), round(q[1], 5))


# -- drawing helpers ---------------------------------------------------------

def named(p, f, name):
    """A new body, named for the test and the parts list."""
    p.apply({"type": "rename_part", "source": f, "name": name})
    return f


def solid(p, s, depth, name, op="new"):
    f = p.extrude(s, depth, op=op, name=name)
    return named(p, f, name) if op == "new" else f


def turned(p, name, profile, op="new", at=0.0):
    """A body turned about a vertical axis at x = `at`, y = 0 from a profile (radius, height)."""
    s = p.sketch("right", at, name)
    p.polygon(s, r2(profile))
    f = p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "y_axis"}, "angle": 360, "op": op, "name": name})
    return named(p, f, name) if op == "new" else f


class Flat:
    """Where a flat part is drawn: in a vertical plane parallel to x z
    (`front`), its face at y = y1 and its thickness toward -y, or lying
    on the print bed (`top`, z = 0 up). `place` takes the part's own
    two-dimensional coordinates to the sketch's."""

    def __init__(self, base, y1, place):
        self.base, self.y1, self.place = base, y1, place

    def sketch(self, p, name):
        return p.sketch(self.base, -self.y1 if self.base == "front" else 0.0, name)


def flat(p, where, name, outline, depth, holes=(), slots=()):
    s = where.sketch(p, name)
    p.polygon(s, r2([where.place(q) for q in outline]))
    solid(p, s, depth, name)
    if holes or slots:
        s = where.sketch(p, name + " holes")
        for c, d in holes:
            p.circle(s, rp(where.place(c)), d / 2)
        for a, b, w in slots:
            p.slot(s, rp(where.place(a)), rp(where.place(b)), w)
        p.cut(s, depth, name=name + " holes")


def link_outline(length):
    r = LINK_W / 2
    return arc(0.0, 0.0, r, 90, 270) + arc(length, 0.0, r, -90, 90)


def link(p, where, name, length):
    flat(p, where, name, link_outline(length), LINK, holes=[((0.0, 0.0), POCKET), ((length, 0.0), POCKET)])


def plate_outline():
    return [(-PLATE_U, PLATE_V[0]), (PLATE_U, PLATE_V[0]), (PLATE_U, PLATE_V[1]), (-PLATE_U, PLATE_V[1])]


def carriage_plate(p, where, name):
    """In its own coordinates: x along the plate from the bit's axis, z up from the ball's centre."""
    flat(p, where, name, plate_outline(), PLATE,
         holes=[((-H / 2, KZ), CLEAR), ((H / 2, KZ), CLEAR)],
         slots=[((dx, CLAMP_V - SLOT), (dx, CLAMP_V + SLOT), M5) for dx in (-7.0, 7.0)])


def clamp(p, cx, cy, z0, name="clamp"):
    """The ring on the router's bare round, an arm each side to the
    carriage plates (two M5 through each into the plates' slots) and a
    pinch boss on +x, the front, with its slit and bolt. Its arms and
    boss are added to the ring, and an added solid joins whatever it
    touches, so it is drawn first, before the frame."""
    s = p.sketch("top", z0, name)
    p.circle(s, rp((cx, cy)), CLAMP_R)
    solid(p, s, CLAMP_H, name)
    for sign in (1.0, -1.0):
        s = p.sketch("top", z0, f"{name} arm {sign:+.0f}")
        p.rect(s, rp((cx - ARM_W / 2, cy + sign * (CLAMP_R - 4.0))), rp((cx + ARM_W / 2, cy + sign * Y)))
        p.extrude(s, CLAMP_H, op="add", name=f"{name} arm {sign:+.0f}")
    s = p.sketch("top", z0, f"{name} boss")
    p.rect(s, rp((cx + CLAMP_R - 6.0, cy - 12.0)), rp((cx + CLAMP_R + 12.0, cy + 12.0)))
    p.extrude(s, CLAMP_H, op="add", name=f"{name} boss")
    s = p.sketch("top", z0 - 1.0, f"{name} bore")
    p.circle(s, rp((cx, cy)), CLAMP_BORE / 2)
    p.cut(s, CLAMP_H + 2.0, name=f"{name} bore")
    s = p.sketch("top", z0 - 1.0, f"{name} slit")
    p.rect(s, rp((cx + CLAMP_BORE / 2 - 1.0, cy - 1.0)), rp((cx + CLAMP_R + 14.0, cy + 1.0)))
    p.cut(s, CLAMP_H + 2.0, name=f"{name} slit")
    for sign in (1.0, -1.0):
        y1 = cy + (Y + 1.0 if sign > 0 else -(CLAMP_R - 6.0))
        s = p.sketch("front", -y1, f"{name} arm bolts {sign:+.0f}")
        for dx in (-7.0, 7.0):
            p.circle(s, rp((cx + dx, z0 + CLAMP_H / 2)), M5 / 2)
        p.cut(s, Y + 1.0 - (CLAMP_R - 6.0), name=f"{name} arm bolts {sign:+.0f}")
    s = p.sketch("front", -(cy + 13.0), f"{name} pinch bolt")
    p.circle(s, rp((cx + CLAMP_R + 4.0, z0 + CLAMP_H / 2)), M5 / 2)
    p.cut(s, 26.0, name=f"{name} pinch bolt")


def housing(p, at, zb, name="bearing housing"):
    """Two 608s in a printed housing, one pocket in each end; an M8's
    smooth shank is the axle. Turned in one piece about a vertical axis
    at x = `at` (an added solid would join the base it stands on); the
    flange's slots run in x, to set the axis under the swing's centre."""
    top = zb + (-TABLE_T - WASHER - BASE_TOP)
    pr, ar = POCKET / 2, CLEAR / 2
    turned(p, name, [(pr, zb), (FLANGE[0] / 2, zb), (FLANGE[0] / 2, zb + FLANGE[1]), (HOUSING_D / 2, zb + FLANGE[1]),
                     (HOUSING_D / 2, top), (pr, top), (pr, top - B608[2]), (ar, top - B608[2]), (ar, zb + B608[2]), (pr, zb + B608[2])], at=at)
    s = p.sketch("top", zb, f"{name} slots")
    for sy in (-36.0, 36.0):
        p.slot(s, rp((at - 6.0, sy)), rp((at + 6.0, sy)), 4.5)
    p.cut(s, FLANGE[1], name=f"{name} slots")


def platter(p, cx, cy, zt, name="platter"):
    """The turntable's top, `zt` the pocket's floor: walls round a square pocket the blank drops into, a hole in
    the floor for the piece's back, an M8 nut sunk under it for the axle."""
    s = p.sketch("top", zt - TABLE_T, name)
    p.circle(s, rp((cx, cy)), TABLE_D / 2)
    solid(p, s, TABLE_T, name)
    s = p.sketch("top", zt, f"{name} walls")
    p.circle(s, rp((cx, cy)), TABLE_D / 2)
    p.extrude(s, WALL_H, op="add", name=f"{name} walls")
    s = p.sketch("top", zt, f"{name} pocket")
    p.rect(s, rp((cx - POCKET_SQ / 2, cy - POCKET_SQ / 2)), rp((cx + POCKET_SQ / 2, cy + POCKET_SQ / 2)))
    p.cut(s, WALL_H, name=f"{name} pocket")
    s = p.sketch("top", zt - FLOOR_RECESS[1], f"{name} recess")
    p.circle(s, rp((cx, cy)), FLOOR_RECESS[0] / 2)
    p.cut(s, FLOOR_RECESS[1], name=f"{name} recess")
    s = p.sketch("top", zt - TABLE_T, f"{name} axle")
    p.circle(s, rp((cx, cy)), CLEAR / 2)
    p.cut(s, TABLE_T, name=f"{name} axle")
    s = p.sketch("top", zt - FLOOR_RECESS[1] - 8.5, f"{name} nut")
    p.hexagon(s, rp((cx, cy)), NUT8_R)
    p.cut(s, 8.5, name=f"{name} nut")


def shim(p, cx, cy, z0, name):
    """A square frame the blank's size, the dish's hole through it (a little over) for the piece to hang in."""
    s = p.sketch("top", z0, name)
    p.rect(s, rp((cx - BLANK / 2, cy - BLANK / 2)), rp((cx + BLANK / 2, cy + BLANK / 2)))
    solid(p, s, SHIM_T, name)
    s = p.sketch("top", z0, f"{name} hole")
    p.circle(s, rp((cx, cy)), FLOOR_RECESS[0] / 2)
    p.cut(s, SHIM_T, name=f"{name} hole")


def gauge_height(setup):
    """The ball's lowest point, the links upright, over the pocket's floor: the dish's middle, or the face's."""
    c = SETUPS[setup]
    return c["centre"] - c["face"] if setup == "concave" else c["centre"] + c["face"]


def gauge(p, cx, cy, z0, setup):
    """A setting block: dropped into the pocket, shims out, its pad's top where the ball's bottom must be with the
    links upright. The concave one sets the bit (lower it to touch, lock the collet); the convex one only checks the
    changeover, the bit left alone."""
    name = f"gauge {setup}"
    s = p.sketch("top", z0, name)
    p.rect(s, rp((cx - BLANK / 2, cy - BLANK / 2)), rp((cx + BLANK / 2, cy + BLANK / 2)))
    solid(p, s, GAUGE_T, name)
    s = p.sketch("top", z0 + GAUGE_T, f"{name} pad")
    p.circle(s, rp((cx, cy)), GAUGE_PAD / 2)
    p.extrude(s, gauge_height(setup) - GAUGE_T, op="add", name=f"{name} pad")
    s = p.sketch("top", z0, f"{name} hole")
    p.circle(s, rp((cx + BLANK / 2 - 8.0, cy + BLANK / 2 - 8.0)), GAUGE_HOLE / 2)
    p.cut(s, GAUGE_T, name=f"{name} hole")


def convex_cut(c):
    """What the convex cut takes away, as a profile (radius, height) to turn: everything over the face out to
    where the ball stops, and up the bit's flank from there, as the ball and flank leave it at THETA_MAX
    (a hair over the bit, so the bit standing there is not the same surface as the cut)."""
    s = SETUPS["convex"]
    t = math.radians(THETA_MAX)
    rb, zb = s["reach"] * math.sin(t), c + s["reach"] * math.cos(t)
    top = STACK + BLANK_T + 1.0
    face = [(u, c + math.sqrt(s["face"] ** 2 - u * u)) for u in [s["face"] * math.sin(t) * k / 40 for k in range(41)]]
    a0 = math.degrees(math.atan2(-math.cos(t), -math.sin(t)))
    br = BALL + 0.05
    ball = [(rb + br * math.cos(math.radians(a)), zb + br * math.sin(math.radians(a))) for a in [a0 * (1 - k / 12) for k in range(1, 13)]]
    flank = (rb + br + (top - zb) * math.tan(math.radians(TAPER)), top)
    return [(0.0, top)] + face + ball + [flank]


def dish_section(c, w):
    return [(u, c - math.sqrt(RO * RO - u * u)) for u in [-w + 2 * w * q / 60 for q in range(61)]]


def work(p, setup):
    """The blank in the pocket on the full stack of shims, at the last pass: dished (concave), or turned over with
    a stand-in for the largest piece glued in its dish and the face cut (convex)."""
    c = SETUPS[setup]["centre"]
    for k in range(SHIMS):                  # first: the hole through each is a cut, and would cut the piece
        shim(p, 0.0, 0.0, k * SHIM_T, f"shim {k + 1}")
    b = p.sketch("top", STACK, "blank")
    p.rect(b, (-BLANK / 2, -BLANK / 2), (BLANK / 2, BLANK / 2))
    solid(p, b, BLANK_T, "blank")
    if setup == "concave":
        rim = DISH_D / 2 + 2.0
        top = STACK + BLANK_T + 2.0
        turned(p, "dish", [(0.0, top)] + [(u, c - math.sqrt(RO * RO - u * u)) for u in [rim * k / 60 for k in range(61)]] + [(rim, top)], op="remove")
    else:
        w = DISH_D / 2
        turned(p, "dish", [(0.0, STACK), (w, STACK)] + [(u, c + math.sqrt(RO * RO - u * u)) for u in [w * (60 - k) / 60 for k in range(1, 61)]], op="remove")
        turned(p, "face", convex_cut(c), op="remove")
        r = RO - GLUE
        turned(p, "piece", [(0.0, c + PIECE_BACK), (PIECE_R, c + PIECE_BACK)]
               + [(u, c + math.sqrt(r * r - u * u)) for u in [PIECE_R * (40 - k) / 40 for k in range(41)]])


def frame(p):
    s = p.sketch("top", BASE_TOP - PLY, "base")
    p.rect(s, (BASE_X[0], -BASE_Y), (BASE_X[1], BASE_Y))
    solid(p, s, PLY, "base")
    s = p.sketch("top", BASE_TOP - RECESS[1], "base recess")
    p.circle(s, (0.0, 0.0), RECESS[0] / 2)
    p.cut(s, RECESS[1], name="base recess")
    s = p.sketch("top", BASE_TOP, "back")
    p.rect(s, (UP_X[0], -YU[0]), (UP_X[0] + PLY, YU[0]))
    solid(p, s, UP_TOP - BASE_TOP, "back")
    for side, sign in (("right", 1.0), ("left", -1.0)):
        y1 = YU[1] if sign > 0 else -YU[0]
        holes = [((dx, z), CLEAR) for z in PIVOT_Z.values() for dx in (-H / 2, H / 2)] + [(stop_pin(st), CLEAR) for st in SETUPS]
        flat(p, Flat("front", y1, lambda q: q), f"upright {side}",
             [(UP_X[0], BASE_TOP), (UP_X[1], BASE_TOP), (UP_X[1], UP_TOP), (UP_X[0], UP_TOP)], PLY, holes=holes)


def ring(p, name, at, y0, y1, r_out, r_in):
    """A ring about an axis along y through (x, z) = at, from y0 to y1: a 608, or (r_in 0) a bolt."""
    s = p.sketch("front", -y1, name)
    p.circle(s, rp(at), r_out)
    solid(p, s, y1 - y0, name)
    if r_in:
        s = p.sketch("front", -y1, name + " bore")
        p.circle(s, rp(at), r_in)
        p.cut(s, y1 - y0, name=name + " bore")


def rig_clamp(p, at):
    clamp(p, at["ball"][0], 0.0, at["ball"][1] + CLAMP_V - CLAMP_H / 2)


def rig(p, setup, at):
    """The router and bit, the carriage plates, the links with their bearings and the bolts, at pose `at`; the clamp is drawn first, by `rig_clamp`."""
    bx, bz = at["ball"]
    nut = bz + BALL_TO_NUT
    rim = nut + NUT_FACE
    turned(p, "router", [(0.0, rim), (BODY_D / 2, rim), (BODY_D / 2, rim + RING_L), (BARE_D / 2, rim + RING_L),
                         (BARE_D / 2, rim + BARE_L), (GRIP_D / 2, rim + BARE_L), (GRIP_D / 2, rim + BODY_L), (0.0, rim + BODY_L)], at=bx)
    turned(p, "collet nut", [(0.0, nut), (NUT_D / 2, nut), (NUT_D / 2, rim), (0.0, rim)], at=bx)
    flank = BALL + FLUTE * math.tan(math.radians(TAPER))
    prof = [(0.0, bz - BALL)] + [(BALL * math.cos(math.radians(a)), bz + BALL * math.sin(math.radians(a))) for a in range(-90 + 5, 1, 5)]
    prof += [(flank, bz + FLUTE), (SHANK, bz + FLUTE + 2.0), (SHANK, nut), (0.0, nut)]
    turned(p, "bit", prof, at=bx)
    s = SETUPS[setup]
    for side, sign in (("right", 1.0), ("left", -1.0)):
        span = lambda a: (a[0], a[1]) if sign > 0 else (-a[1], -a[0])
        yp, yl, yu = span(YP), span(YL), span(YU)
        carriage_plate(p, Flat("front", yp[1], lambda q, bx=bx, bz=bz: (bx + q[0], bz + q[1])), f"carriage plate {side}")
        for k in ("1", "2"):
            a, b = at[f"post_{k}"], at[f"carriage_{k}"]
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            ca, sa = math.cos(ang), math.sin(ang)
            link(p, Flat("front", yl[1], lambda q, a=a, ca=ca, sa=sa: (a[0] + ca * q[0] - sa * q[1], a[1] + sa * q[0] + ca * q[1])),
                 f"link {k} {side}", s["reach"])
            for end, q in (("upright", a), ("carriage", b)):
                ring(p, f"bearing {end} {k} {side}", q, yl[0] + 0.5, yl[1] - 0.5, B608[0] / 2, B608[1] / 2)
            ring(p, f"bolt upright {k} {side}", a, *((yl[0] + 0.5, yu[1]) if sign > 0 else (yu[0], yl[1] - 0.5)), BOLT / 2, 0.0)
            ring(p, f"bolt carriage {k} {side}", b, *((yp[0], yl[1] - 0.5) if sign > 0 else (yl[0] + 0.5, yp[1])), BOLT / 2, 0.0)


def table(p):
    housing(p, 0.0, BASE_TOP)
    platter(p, 0.0, 0.0, 0.0)


def stops(p):
    """The stop pins, both set-ups', in both uprights: M8s from outside into the links' plane."""
    for side, sign in (("right", 1.0), ("left", -1.0)):
        span = lambda a: (a[0], a[1]) if sign > 0 else (-a[1], -a[0])
        yl, yu = span(YL), span(YU)
        for st in SETUPS:
            ring(p, f"stop {st} {side}", stop_pin(st), *((yl[0] + 0.5, yu[1]) if sign > 0 else (yu[0], yl[1] - 0.5)), PIN_R, 0.0)


# -- drawings -------------------------------------------------------------------

def work_sections(setup):
    """The platter, the shims, the blank at its last pass and (convex) the piece, cut through the axis in x z: (outline, fill)."""
    c = SETUPS[setup]["centre"]
    out = [([(-TABLE_D / 2, -TABLE_T), (TABLE_D / 2, -TABLE_T), (TABLE_D / 2, WALL_H), (POCKET_SQ / 2, WALL_H), (POCKET_SQ / 2, 0),
             (FLOOR_RECESS[0] / 2, 0), (FLOOR_RECESS[0] / 2, -FLOOR_RECESS[1]), (-FLOOR_RECESS[0] / 2, -FLOOR_RECESS[1]),
             (-FLOOR_RECESS[0] / 2, 0), (-POCKET_SQ / 2, 0), (-POCKET_SQ / 2, WALL_H), (-TABLE_D / 2, WALL_H)], "#ddd")]
    h = FLOOR_RECESS[0] / 2
    for k in range(SHIMS):
        z0, z1 = k * SHIM_T, (k + 1) * SHIM_T
        for sg in (1, -1):
            out.append(([(sg * h, z0), (sg * BLANK / 2, z0), (sg * BLANK / 2, z1), (sg * h, z1)], "#c9c9e8"))
    w, b0, b1 = DISH_D / 2, STACK, STACK + BLANK_T
    if setup == "concave":
        out.append(([(-BLANK / 2, b1), (-BLANK / 2, b0), (BLANK / 2, b0), (BLANK / 2, b1), (w, b1)] + dish_section(c, w)[::-1] + [(-w, b1)], "#e2be8a"))
    else:
        cut = convex_cut(c)[1:]
        outer = cut[-1][0]
        dish = [(u, c + math.sqrt(RO * RO - u * u)) for u in [-w + 2 * w * q / 60 for q in range(61)]]
        right = [(-BLANK / 2, b0), (-w, b0)] + dish + [(w, b0), (BLANK / 2, b0), (BLANK / 2, b1), (outer, b1)]
        out.append((right + [(r, z) for r, z in cut[::-1]] + [(-r, z) for r, z in cut] + [(-outer, b1), (-BLANK / 2, b1)], "#e2be8a"))
        r = RO - GLUE
        out.append(([(-PIECE_R, c + PIECE_BACK), (PIECE_R, c + PIECE_BACK)]
                    + [(u, c + math.sqrt(r * r - u * u)) for u in [PIECE_R - 2 * PIECE_R * q / 60 for q in range(61)]], "#9cc3e6"))
    return out


def elevation(path, setup):
    """The set-up seen from the side (along y), the three poses drawn over each other: the arc the ball's centre
    runs on, the face it cuts, the links, the carriage's pins and the router's outline."""
    s = SETUPS[setup]
    c = s["centre"]
    k, ox, oz = 2.2, 300.0, 456.0 if setup == "concave" else 368.0
    X = lambda x: ox + k * x
    Z = lambda z: oz - k * z
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 540" width="640" height="540" font-family="sans-serif" font-size="13">',
           '<rect width="640" height="540" fill="#ffffff"/>']
    line = lambda a, b, col, w=1.5, dash="": out.append(
        f'<line x1="{X(a[0]):.1f}" y1="{Z(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Z(b[1]):.1f}" stroke="{col}" stroke-width="{w}"{dash}/>')
    poly = lambda pts, fill, stroke="#333": out.append(
        f'<polygon points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    path_ = lambda pts, col, w=1.5, dash="": out.append(
        f'<polyline points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)}" fill="none" stroke="{col}" stroke-width="{w}"{dash}/>')
    text = lambda at, t, col="#111", anchor="start": out.append(
        f'<text x="{X(at[0]):.1f}" y="{Z(at[1]):.1f}" fill="{col}" text-anchor="{anchor}">{t}</text>')
    # the table and the work
    for poly_, fill in work_sections(setup):
        poly(poly_, fill)
    line((0, -TABLE_T - 15 if setup == "concave" else c - 10), (0, 185 if setup == "concave" else 140), "#999", 1, ' stroke-dasharray="6 4"')
    text((2, -TABLE_T - 12), "turntable axis", "#777")
    # the circles: the face, the ball's centre
    lo, hi = (-90 - 40, -90 + 40) if setup == "concave" else (90 - 40, 90 + 40)
    path_(arc(0, c, s["face"], lo, hi), "#b5651d", 1.2, ' stroke-dasharray="3 3"')
    path_(arc(0, c, s["reach"], lo, hi), "#1f4fd8", 1.5)
    out.append(f'<circle cx="{X(0):.1f}" cy="{Z(c):.1f}" r="4" fill="#1f4fd8"/>')
    text((-4, c - 2), f"the centre, {abs(c):.1f} {'above' if c > 0 else 'below'} the table top", "#1f4fd8", "end")
    # the poses
    shades = dict(zip(POSES, ("#888", "#555", "#111")))
    for th in POSES:
        at = pose(setup, th)
        col = shades[th]
        bx, bz = at["ball"]
        nut = bz + BALL_TO_NUT
        rim = nut + NUT_FACE
        out.append(f'<g opacity="{0.45 if th != THETA_MAX else 1.0}">')
        poly([(bx - BODY_D / 2, rim), (bx + BODY_D / 2, rim), (bx + BODY_D / 2, rim + 60), (bx - BODY_D / 2, rim + 60)], "none", col)
        poly([(bx - NUT_D / 2, nut), (bx + NUT_D / 2, nut), (bx + NUT_D / 2, rim), (bx - NUT_D / 2, rim)], "none", col)
        line((bx, bz), (bx, nut), col, 3)
        out.append(f'<circle cx="{X(bx):.1f}" cy="{Z(bz):.1f}" r="{k * BALL:.1f}" fill="{col}"/>')
        line((bx, bz), (bx, at["carriage_1"][1]), col, 1, ' stroke-dasharray="2 3"')
        for w in ("1", "2"):
            line(at[f"post_{w}"], at[f"carriage_{w}"], "#2a8a2a", 4)
            out.append(f'<circle cx="{X(at[f"carriage_{w}"][0]):.1f}" cy="{Z(at[f"carriage_{w}"][1]):.1f}" r="4" fill="#fff" stroke="#2a8a2a" stroke-width="2"/>')
        line(at["carriage_1"], at["carriage_2"], col, 2)
        out.append("</g>")
    for w in ("1", "2"):
        q = pose(setup, 0.0)[f"post_{w}"]
        out.append(f'<circle cx="{X(q[0]):.1f}" cy="{Z(q[1]):.1f}" r="5" fill="#2a8a2a"/>')
    q = pose(setup, 0.0)["post_1"]
    text((q[0] - 8, q[1] + 2), "upright pivots (beside the table)", "#2a8a2a", "end")
    at = pose(setup, THETA_MAX)
    text((at["ball"][0] + 6, at["ball"][1] + (-6 if setup == "concave" else 4)), f"ball at {THETA_MAX:g} deg", "#111")
    title = (f"{setup}: the face R {s['face']:g}, the ball's centre on R {s['reach']:.2f}; "
             f"links {s['reach']:.2f} long, {'hanging' if setup == 'concave' else 'standing'}")
    out.append(f'<text x="20" y="28" font-size="15" fill="#111">{title}</text>')
    out.append(f'<text x="20" y="48" fill="#555">the links swing {THETA_MIN:g} to {THETA_MAX:g} deg; the router never tilts; '
               f'{k:g} px a mm</text>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


def changeover(path):
    """Both set-ups side by side at one scale, the links upright: the
    router, clamp and carriage are the same bolted unit in both, the
    ball 100 mm under the carriage's pins; what moves is the links,
    from hanging off the upper pair of holes in the uprights to
    standing on the lower pair."""
    k, top_z, w = 1.6, 265.0, 420.0
    Z = lambda z: 70.0 + k * (top_z - z)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * w:.0f} 630" width="{2 * w:.0f}" height="630" font-family="sans-serif" font-size="13">',
           f'<rect width="{2 * w:.0f}" height="630" fill="#ffffff"/>',
           '<text x="20" y="26" font-size="16" fill="#111">Changing over: the router unit stays as it is; the links move to the other pair of holes</text>',
           '<text x="20" y="46" fill="#555">both drawn with the links upright, the ball over the turntable axis; the same scale</text>']
    for n, setup in enumerate(("concave", "convex")):
        s = SETUPS[setup]
        X = lambda x, n=n: w * n + w / 2 + k * x
        poly = lambda pts, fill, stroke="#333", wd=1.0: out.append(
            f'<polygon points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{wd}"/>')
        text = lambda x, z, t, col="#111", anchor="start", size=13: out.append(
            f'<text x="{X(x):.1f}" y="{Z(z):.1f}" fill="{col}" text-anchor="{anchor}" font-size="{size}">{t}</text>')
        at = pose(setup, 0.0)
        bx, bz = at["ball"]
        nut = bz + BALL_TO_NUT
        rim = nut + NUT_FACE
        clamp = rim + CLAMP_UP
        pz = at["post_1"][1]
        kz = at["carriage_1"][1]
        c = s["centre"]
        text(-125, 262, f"{setup.upper()}", "#111", "start", 16)
        # table and work
        for poly_, fill in work_sections(setup):
            poly(poly_, fill)
        for n_, line_ in enumerate(("square blank,", "dished") if setup == "concave" else ("turned over,", "piece glued in")):
            text(BLANK / 2 + 22, 6 - 11 * n_, line_, "#8a5a1a")
        post = [(UP_X[0], BASE_TOP), (UP_X[1], BASE_TOP), (UP_X[1], UP_TOP), (UP_X[0], UP_TOP)]
        # the router unit, outlined in one colour
        unit = "#1f4fd8"
        poly([(bx + u, bz + v) for u, v in plate_outline()], "#dfe8fb", unit, 1.5)
        poly([(bx - GRIP_D / 2, rim + BARE_L), (bx + GRIP_D / 2, rim + BARE_L), (bx + GRIP_D / 2, rim + BODY_L), (bx - GRIP_D / 2, rim + BODY_L)], "#eef2fb", unit, 1.5)
        poly([(bx - BODY_D / 2, rim), (bx + BODY_D / 2, rim), (bx + BODY_D / 2, rim + BARE_L), (bx - BODY_D / 2, rim + BARE_L)], "#eef2fb", unit, 1.5)
        poly([(bx - CLAMP_R, clamp - CLAMP_H / 2), (bx + CLAMP_R, clamp - CLAMP_H / 2), (bx + CLAMP_R, clamp + CLAMP_H / 2), (bx - CLAMP_R, clamp + CLAMP_H / 2)], "#c8d6f6", unit, 1.5)
        poly([(bx - NUT_D / 2, nut), (bx + NUT_D / 2, nut), (bx + NUT_D / 2, rim), (bx - NUT_D / 2, rim)], "#c8d6f6", unit, 1.5)
        out.append(f'<line x1="{X(bx):.1f}" y1="{Z(bz):.1f}" x2="{X(bx):.1f}" y2="{Z(nut):.1f}" stroke="{unit}" stroke-width="3"/>')
        out.append(f'<circle cx="{X(bx):.1f}" cy="{Z(bz):.1f}" r="3" fill="{unit}"/>')
        text(-BODY_D / 2, rim + BODY_L + 4, "router + clamp + carriage: unchanged", unit)
        # the post stands beside the router (it is drawn as seen through it), its head at either height
        out.append(f'<polygon points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in post)}" fill="#c9b28a" fill-opacity="0.25" stroke="#7a6340" stroke-width="1.5" stroke-dasharray="6 3"/>')
        for zz in PIVOT_Z.values():
            for dx in (-H / 2, H / 2):
                out.append(f'<circle cx="{X(dx):.1f}" cy="{Z(zz):.1f}" r="4" fill="none" stroke="#7a6340" stroke-width="1.5"/>')
        text(UP_X[1] + 4, pz + 6, f"holes in use, {pz:.1f} up", "#7a6340")
        # the links, drawn over the plate as they sit outside it
        for q in ("1", "2"):
            a_, b_ = at[f"post_{q}"], at[f"carriage_{q}"]
            out.append(f'<line x1="{X(a_[0]):.1f}" y1="{Z(a_[1]):.1f}" x2="{X(b_[0]):.1f}" y2="{Z(b_[1]):.1f}" stroke="#2a8a2a" stroke-width="7" stroke-linecap="round" opacity="0.85"/>')
            out.append(f'<circle cx="{X(a_[0]):.1f}" cy="{Z(a_[1]):.1f}" r="4.5" fill="#7a6340"/>')
            out.append(f'<circle cx="{X(b_[0]):.1f}" cy="{Z(b_[1]):.1f}" r="4.5" fill="#fff" stroke="{unit}" stroke-width="2"/>')
        mid = (at["post_2"][1] + at["carriage_2"][1]) / 2
        text(UP_X[1] + 4, mid - 4, f"links {'hang' if setup == 'concave' else 'stand'},", "#2a8a2a")
        text(UP_X[1] + 4, mid - 14, f"{s['reach']:.2f} centres", "#2a8a2a")
        # the centre
        out.append(f'<circle cx="{X(0):.1f}" cy="{Z(c):.1f}" r="4" fill="#d02020"/>')
        out.append(f'<line x1="{X(0):.1f}" y1="{Z(-45):.1f}" x2="{X(0):.1f}" y2="{Z(240):.1f}" stroke="#999" stroke-dasharray="5 4"/>')
        text(-14, c - 4, f"swing centre, {abs(c):.1f} {'over' if c > 0 else 'under'} the table", "#d02020", "end")
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


# -- the print plates and the cut list ----------------------------------------

LINK_ROWS = (0.0, 34.0, 68.0, 102.0)


def print_links(p):
    for setup, cx in (("concave", 0.0), ("convex", 100.0)):
        for n, row in enumerate(LINK_ROWS):
            link(p, Flat("top", 0.0, lambda q, cx=cx, row=row: (cx + LINK_W / 2 + q[0], row + q[1])),
                 f"link {setup} {n + 1}", SETUPS[setup]["reach"])


def print_carriage(p):
    clamp(p, 0.0, 0.0, 0.0)
    for n, yoff in enumerate((-70.0, 5.0)):
        carriage_plate(p, Flat("top", 0.0, lambda q, yoff=yoff: (110.0 + q[0], yoff + q[1] - PLATE_V[0])), f"carriage plate {n + 1}")


def print_table(p):
    housing(p, 0.0, 0.0)
    platter(p, 40.0, 100.0, TABLE_T)
    for k in range(SHIMS):
        shim(p, 82.0 + k * (BLANK + 4.0), 0.0, 0.0, f"shim {k + 1}")
    for k, setup in enumerate(SETUPS):
        gauge(p, 146.0, 70.0 + k * (BLANK + 4.0), 0.0, setup)


def cut_list():
    up_h = UP_TOP - BASE_TOP
    return [("base", 1, BASE_X[1] - BASE_X[0], 2 * BASE_Y, PLY),
            ("upright", 2, UP_X[1] - UP_X[0], up_h, PLY),
            ("back", 1, 2 * YU[0], up_h, PLY)]


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "dome_router.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "dome_router"})
    tabs = [(setup, th) for setup in SETUPS for th in POSES]
    names = [f"{setup} {th:g}" for setup, th in tabs]
    prints = [("print links", print_links), ("print carriage", print_carriage), ("print table", print_table)]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Dome router: the wood faces for the puzzle sphere"},
                               {"type": "rename_tab", "tab": 1, "name": names[0]},
                               *[{"type": "add_part_studio", "name": n} for n in names[1:] + [n for n, _ in prints]]]})
    numbers = {"ro": RO, "wood": WOOD, "ball": BALL, "blank": BLANK, "blank_t": BLANK_T, "dish_d": DISH_D,
               "sag": SAG, "stack": STACK, "shim_t": SHIM_T, "pocket": POCKET_SQ, "wall_h": WALL_H,
               "floor_recess": list(FLOOR_RECESS), "gauge_t": GAUGE_T, "gauges": {k: gauge_height(k) for k in SETUPS}, "piece_r": PIECE_R, "stop": STOP, "pin_r": PIN_R, "link_w": LINK_W, "kz": KZ, "h": H, "y": Y, "table_d": TABLE_D, "ply": PLY,
               "theta_min": THETA_MIN, "theta_max": THETA_MAX, "ball_to_nut": BALL_TO_NUT, "clamp_v": CLAMP_V,
               "setups": {}, "tabs": [], "prints": {}, "cut_list": []}
    for k, ((setup, th), name) in enumerate(zip(tabs, names)):
        p = Part(mcp, k + 1, name)
        at = pose(setup, th)
        rig_clamp(p, at)
        frame(p)
        table(p)
        work(p, setup)
        stops(p)
        rig(p, setup, at)
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad
        assert len(r["bodies"]) == 33 + SHIMS + 4 + (setup == "convex"), sorted(b["name"] for b in r["bodies"])
        print(f"{name}: {len(r['bodies'])} bodies; the ball at x {at['ball'][0]:.2f} z {at['ball'][1]:.2f}")
        numbers["tabs"].append({"name": name, "setup": setup, **at})
    for k, (name, draw) in enumerate(prints):
        p = Part(mcp, len(tabs) + k + 1, name)
        draw(p)
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad
        stl = os.path.join(OUT, name.replace(" ", "_") + ".stl")
        p.export(stl)
        numbers["prints"][name] = {"tab": len(tabs) + k + 1, "stl": os.path.basename(stl),
                                   "bodies": {b["name"]: round(b["volume"], 1) for b in r["bodies"]}}
        print(f"{name}: {len(r['bodies'])} bodies, {sum(b['volume'] for b in r['bodies']) / 1000:.1f} cm3")
    for setup, s in SETUPS.items():
        pz = pose(setup, 0.0)["post_1"][1]
        numbers["setups"][setup] = {**s, "post_z": pz}
        print(f"{setup}: the face R {s['face']:g}, centre z {s['centre']:.2f}, links {s['reach']:.3f}, pivots at z {pz:.2f}, {H:g} apart")
    with open(os.path.join(OUT, "cutlist.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["part", "count", "width_mm", "height_mm", "thickness_mm"])
        for row in cut_list():
            w.writerow([row[0], row[1], f"{row[2]:.1f}", f"{row[3]:.1f}", f"{row[4]:.2f}"])
            numbers["cut_list"].append(dict(zip(("part", "count", "width", "height", "thickness"), row)))
    shot = lambda tab, view, name: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1000, "path": os.path.join(OUT, name)})
    shot(names.index(f"concave {THETA_MAX:g}") + 1, "iso", "concave.png")
    shot(names.index(f"convex {THETA_MAX:g}") + 1, "iso", "convex.png")
    for k, (name, _) in enumerate(prints):
        shot(len(tabs) + k + 1, "iso", name.replace(" ", "_") + ".png")
    for setup in SETUPS:
        elevation(os.path.join(OUT, f"{setup}.svg"), setup)
    changeover(os.path.join(OUT, "changeover.svg"))
    with open(os.path.join(OUT, "dome_router.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
