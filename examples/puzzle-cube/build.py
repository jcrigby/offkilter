"""The puzzle cube, a subset: two racks, four push-push spindles.

A module for worm puzzles. A cube houses racks that go all the way
through it and worms that drive them; the knobs are push-push
spindles on the faces, and what a knob does depends on which parts
are in the cube. This is the smallest edition that has every kind of
part: two racks at right angles, one in each of two layers, and two
spindles each. One spindle is parallel to its rack and carries a
worm on it directly; the other comes in through an orthogonal face
and turns its worm through a pair of bevel gears. Every spindle is a
push-push: pushed in, a hex lug on its end sits in a socket in the
worm's sleeve and the knob drives the worm; pushed again, it springs
out and the knob spins free. A heart cam in a cartridge on the face
remembers which.

Both worms on a rack must turn together to move it (It Takes Two),
so with everything populated each rack is two hands, and a hand that
has not been pushed in is no hand at all.

The housing is three printed plates: a layer each, with the pockets
open at the top and closed by the plate above, and a lid. Printed
scale: module 2 worms, 16 mm racks, a 100 mm cube.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-cube/build.py
    cargo test -p ok-render --test puzzle_cube

Writes out/puzzle_cube.okpart, the STLs, shut.png, open.png,
section.png and puzzle_cube.json.
"""
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")

# The worms and the racks (It Takes Two's)
MODULE = 2.0                # axial module: a thread every 6.28 mm
PITCH = math.pi * MODULE
LEAD = PITCH                # one start
WORM_D = 16.0               # pitch diameter
PRESSURE = 20.0
BACKLASH = 0.4              # a rack tooth thinner than the worm's space, for a printed pair
THREAD = 26.0               # a worm's threaded length: four turns in the rack
FACE = 10.0                 # the rack teeth's width, under the worm's root diameter
FRICTION = 0.2              # PETG on PETG, dry, the low end of what is published
LEAD_ANGLE = math.degrees(math.atan(LEAD / (math.pi * WORM_D)))

# A rack: a square bar through the cube, teeth on two sides
BAR = 16.0                  # square
RACK_OFF = 1.0              # the teeth's roots stand this far off the bar
RACK_LEN = (-70.0, 70.0)    # along the rack at shut: out of the cube by 20 each side
TRAVEL = 16.0               # shut to open, along +u
AXIS_OFF = BAR / 2 + RACK_OFF + WORM_D / 2 + 1.25 * MODULE   # a worm's axis from the rack's centre line: 19.5

# The cube: half-size, and the two layers' centre heights
L = 50.0
PLATE = 32.0                # a layer plate: the worms' 20 across in it with 4.7 under
ZC = {"X": PLATE / 2, "Y": -PLATE / 2}
LID = 4.0
CLEAR = 0.3                 # between a part and its pocket
TIP_R = WORM_D / 2 + MODULE  # a worm's tips: one module outside the pitch circle
FLOOR = -TIP_R - 1.0 - CLEAR    # a pocket's floor, from the layer's centre: 1.3 under the worm's tips

# Along a rack's layer (u along the rack, v across, w up), the parallel worm P
# at v = -AXIS_OFF with its spindle out of the u = -L face, the orthogonal
# worm O at v = +AXIS_OFF with its bevel at u = APEX_U and its spindle out of
# the v = +L face.
P_THREAD = (-32.7, -6.7)    # its zone, a travel longer, then ends 1.3 inside the face: the teeth, which lean, never leave the cube
O_THREAD = (-6.0, 20.0)
JOURNAL = 4.0               # a plain length each end of a thread
JOURNAL_D = 10.0
SOCKET_D = 12.0             # the sleeve end that holds the hex socket
SHAFT_D = 8.0               # the O worm's shaft to its bevel
APEX_U = 38.0               # the bevels' apex: on the O worm's axis
BEVEL = (1.25, 13, 3.5)     # module, teeth, face width: 1:1 at 90 degrees, 16.25 mm pitch diameter; 13 teeth clear the undercut rule on a 45 degree cone
CONE = 45.0
CONE_DIST = BEVEL[0] * BEVEL[1] / (2 * math.sin(math.radians(CONE)))      # 12.73
BEVEL_BACK = CONE_DIST * math.cos(math.radians(CONE))                   # 8.1 along the axis from the apex
BEVEL_R = BEVEL[0] * BEVEL[1] / 2 + BEVEL[0]                            # 9.4: outside the tips, for the pocket
THRUST_D = 16.0             # a collar on the orthogonal sleeve, behind the bevel, that bears on the thrust wall
COLLAR_V = (AXIS_OFF + BEVEL_R + 2 * CLEAR, AXIS_OFF + BEVEL_R + 2 * CLEAR + 1.5)   # clear of the worm's bevel tips
SLEEVE_V = (AXIS_OFF + BEVEL_BACK, 40.0)      # the orthogonal sleeve: from the bevel's back to its socket end
WALL = 3.0                  # a thrust wall inside a pocket

# The clutch
HEX_AF = 6.0                # the lug, across flats
SOCKET_AF = 6.4
SOCKET_DEPTH = 10.0
SPINDLE_D = 6.5
BORE = 7.2                  # the lug passes through it: 6.93 across corners
STROKE = 6.0                # a push
ENGAGED = 4.7               # lug in the socket when in
FREE = 1.3                  # lug short of the socket when out

# The cartridge on the face: a block, a carrier that slides in it with the heart cam, a spring, a knob
BLOCK = (32.0, 22.0, 26.0)  # along the spindle (out from the face), across, tall: 22 across clears the rack beside it by 0.5
BLOCK_SCREWS = ((5.0, 10.4), (-5.0, -10.4))   # (across, up) from the spindle: through the top and bottom walls, clear of the follower
BLOCK_END = 6.0             # its end wall, with the bore
CARRIER = (12.0, 14.0, 16.0)        # along, across, tall; its bore is the spindle's running fit
CAM_LEVEL = 0.5             # a step of the groove floor
GROOVE_W = 2.0              # for a 1.6 mm wire follower
GROOVE_DEPTH = 1.6          # at level 0
OVER = 2.0                  # overtravel past the latch
COLLAR = (9.0, 1.0)         # on the spindle, inboard of the carrier: the spring returns it through this
PIN = (2.0, 12.0)           # a cross pin outboard of the carrier: the push goes through this
PIN_ROOM = 4.0              # between the block's end wall and the carrier when out, for the pin
SPRING = (11.0, 9.5)        # outer and inner diameter, seated on the carrier round the collar
KNOB = (1.5, 17, 8.0)       # the knob is a gear, for the grip: module, teeth, width. 28.5 mm across
KNOB_GAP = 7.0              # knob to block when out: the stroke and one more
SCREW = (3.4, 2.8)          # M3 clearance and pilot
FOLLOWER_D = 1.6

PETG = ("PETG", 1.27)


def turn_for(shift):
    """The worm angle that carries its rack `shift` along +u."""
    return -360.0 * shift / LEAD


# -- frames ----------------------------------------------------------------

class Lay:
    """A layer: its rack runs along u, worms along u, the bevel shaft
    along v, w up from the layer's centre. Layer X has u = x, v = y;
    layer Y is X turned a quarter turn: u = -y, v = x."""

    def __init__(self, name):
        self.name = name
        self.zc = ZC[name]

    def w(self, u, v, w):
        if self.name == "X":
            return (u, v, self.zc + w)
        return (v, -u, self.zc + w)

    def plane_u(self, u):
        """The plane across u at `u`, normal +u; sketch x = v, sketch y = z."""
        return {"type": "standard", "base": "right" if self.name == "X" else "front", "offset": u}

    def c_u(self, v, w):
        return (v, self.zc + w)

    def plane_v(self, v):
        """The plane across v at `v`: normal -v in layer X (front), +v in Y (right)."""
        if self.name == "X":
            return {"type": "standard", "base": "front", "offset": -v}
        return {"type": "standard", "base": "right", "offset": v}

    def c_v(self, u, w):
        return (u if self.name == "X" else -u, self.zc + w)

    @property
    def v_plus(self):
        return "reverse" if self.name == "X" else "normal"

    @property
    def v_minus(self):
        return "normal" if self.name == "X" else "reverse"

    def angle_v(self, a):
        """An angle about +v as layer X's planes have it."""
        return a if self.name == "X" else -a



def sk(p, plane, name="sketch"):
    return p.feature({"type": "add_sketch", "plane": plane, "name": name})


def box(p, lo, hi, op="new", name=None):
    """An axis-aligned box from two world corners."""
    x0, y0, z0 = (min(a, b) for a, b in zip(lo, hi))
    x1, y1, z1 = (max(a, b) for a, b in zip(lo, hi))
    s = p.sketch("top", z0, name or "box")
    p.rect(s, (x0, y0), (x1, y1))
    return p.extrude(s, z1 - z0, op=op, name=name)


def lbox(p, lay, a, b, op="new", name=None):
    return box(p, lay.w(*a), lay.w(*b), op, name)


def prism(p, plane, c, length, direction, r, op, name, hexagon):
    s = sk(p, plane, name or "prism")
    if hexagon:
        p.hexagon(s, c, r)
    else:
        p.circle(s, c, r)
    return p.extrude(s, length, direction=direction, op=op, name=name)


def cyl_u(p, lay, u0, u1, v, w, r, op="new", name=None, hexagon=False):
    """A cylinder (or a hex prism, `r` its circumradius) along u from u0 to u1."""
    lo, hi = min(u0, u1), max(u0, u1)
    return prism(p, lay.plane_u(lo), lay.c_u(v, w), hi - lo, "normal", r, op, name, hexagon)


def cyl_v(p, lay, v0, v1, u, w, r, op="new", name=None, hexagon=False):
    lo, hi = min(v0, v1), max(v0, v1)
    return prism(p, lay.plane_v(lo), lay.c_v(u, w), hi - lo, lay.v_plus, r, op, name, hexagon)


def union(p, target, tools, name):
    """Unions `tools` into `target`'s body; returns `target`, which still names that body."""
    p.feature({"type": "add_boolean", "op": "union", "targets": [target], "tools": list(tools), "name": name})
    return target


# -- worms, racks, bevels ---------------------------------------------------

WORMS = {"P": {"v": -AXIS_OFF, "thread": P_THREAD, "side": 0.0}, "O": {"v": AXIS_OFF, "thread": O_THREAD, "side": 180.0}}
ZONES = {n: (w["thread"][0] - TRAVEL, w["thread"][1]) for n, w in WORMS.items()}     # on the rack, covering the thread shut to open


def worm_op(lay, name, turn, rack=None):
    """The op for worm `name` of layer `lay`, turned `turn`; with `rack`
    the rack's shift along +u, the toothed zone the worm reads instead."""
    wm = WORMS[name]
    lo, hi = wm["thread"]
    op = {"type": "add_worm", "plane": lay.plane_u(lo), "center": {"x": lay.c_u(wm["v"], 0.0)[0], "y": lay.c_u(wm["v"], 0.0)[1]},
          "module": MODULE, "diameter": WORM_D, "pressure_angle": PRESSURE, "length": hi - lo, "angle": turn, "name": "Worm " + name}
    if rack is not None:
        a, b = ZONES[name]
        op["rack"] = {"start": a + rack - lo, "length": b - a, "face": FACE, "back": 2 * RACK_OFF, "backlash": BACKLASH, "side": wm["side"]}
        op["name"] = "Zone " + name
    return op


def the_rack(p, lay, shift=0.0, zones=("P", "O")):
    """A rack bar with its toothed zones, `shift` along +u from shut."""
    f = lbox(p, lay, (RACK_LEN[0] + shift, -BAR / 2, -BAR / 2), (RACK_LEN[1] + shift, BAR / 2, BAR / 2), name="Rack " + lay.name)
    for n in zones:
        z = p.feature(worm_op(lay, n, turn_for(shift), rack=shift))
        union(p, f, [z], "teeth " + n)
    return f


def worm_p(p, lay, turn=0.0):
    """The parallel worm: thread, a socket boss at the spindle's end, a journal at the other."""
    lo, hi = P_THREAD
    v = WORMS["P"]["v"]
    f = p.feature(worm_op(lay, "P", turn))
    boss = cyl_u(p, lay, lo - JOURNAL, lo + 0.5, v, 0.0, SOCKET_D / 2, name="socket boss")
    j = cyl_u(p, lay, hi - 0.5, hi + JOURNAL, v, 0.0, JOURNAL_D / 2, name="journal")
    f = union(p, f, [boss, j], "Worm P")
    cyl_u(p, lay, lo - JOURNAL, lo - JOURNAL + SOCKET_DEPTH, v, 0.0, SOCKET_AF / math.sqrt(3.0), op="remove", name="socket", hexagon=True)
    return f


def worm_o(p, lay, turn=0.0):
    """The orthogonal worm: thread, journals, a shaft through the wall and the bevel on its end."""
    lo, hi = O_THREAD
    v = WORMS["O"]["v"]
    f = p.feature(worm_op(lay, "O", turn))
    j0 = cyl_u(p, lay, lo - JOURNAL, lo + 0.5, v, 0.0, JOURNAL_D / 2, name="journal")
    j1 = cyl_u(p, lay, hi - 0.5, hi + JOURNAL, v, 0.0, JOURNAL_D / 2, name="journal")
    shaft = cyl_u(p, lay, hi + JOURNAL - 0.5, APEX_U - BEVEL_BACK + 0.5, v, 0.0, SHAFT_D / 2, name="shaft")
    g = p.gear(BEVEL[0], BEVEL[1], BEVEL[2], plane=lay.plane_u(APEX_U), center=lay.c_u(v, 0.0), direction="reverse", cone=CONE,
               angle=turn, name="bevel")
    return union(p, f, [j0, j1, shaft, g], "Worm O")


def sleeve_o(p, lay, turn=0.0):
    """The orthogonal spindle's sleeve: the other bevel, a journal and the socket."""
    g = p.gear(BEVEL[0], BEVEL[1], BEVEL[2], plane=lay.plane_v(AXIS_OFF), center=lay.c_v(APEX_U, 0.0), direction=lay.v_plus, cone=CONE,
               angle=lay.angle_v(BEVEL_SIGN * turn), name="bevel")
    j = cyl_v(p, lay, SLEEVE_V[0] - 0.5, SLEEVE_V[1], APEX_U, 0.0, SOCKET_D / 2, name="sleeve")
    collar = cyl_v(p, lay, COLLAR_V[0], COLLAR_V[1], APEX_U, 0.0, THRUST_D / 2, name="thrust collar")
    f = union(p, g, [j, collar], "Sleeve O")
    cyl_v(p, lay, SLEEVE_V[1] - SOCKET_DEPTH, SLEEVE_V[1] + 0.1, APEX_U, 0.0, SOCKET_AF / math.sqrt(3.0), op="remove", name="socket", hexagon=True)
    return f


BEVEL_SIGN = -1.0           # the sleeve's bevel turns the other way to the worm's in the planes' own angles; as drawn at 0 and 0 the gears mesh (the check says so, and a half pitch between them clashes)


# -- the spindles and their cartridges -----------------------------------------

class Spindle:
    """A push-push spindle: a frame with `a` along the spindle into the
    cube from the face (a = 0 at the face), `b` across, w up. `kind` P
    runs along u into the u = -L face; O along -v into the v = +L face."""

    def __init__(self, lay, kind):
        self.lay, self.kind = lay, kind
        if kind == "P":
            self.mouth = (P_THREAD[0] - JOURNAL) - (-L)         # along a: the socket's mouth from the face
            self.pos = (WORMS["P"]["v"], 0.0)                    # (v, w) of the axis
        else:
            self.mouth = L - SLEEVE_V[1]
            self.pos = (APEX_U, 0.0)

    def w(self, a, b, w):
        """World point from (a along the spindle into the cube, b across, w up)."""
        if self.kind == "P":
            return self.lay.w(-L + a, self.pos[0] + b, w)
        return self.lay.w(self.pos[0] - b, L - a, w)

    def cyl(self, p, a0, a1, b, w, r, op="new", name=None, hexagon=False):
        if self.kind == "P":
            return cyl_u(p, self.lay, -L + a0, -L + a1, self.pos[0] + b, w, r, op, name, hexagon)
        return cyl_v(p, self.lay, L - a0, L - a1, self.pos[0] - b, w, r, op, name, hexagon)

    def box(self, p, a, b, op="new", name=None):
        return box(p, self.w(*a), self.w(*b), op, name)

    def knob_plane(self, a):
        """A plane across the spindle at `a`, normal into the cube, for the knob gear."""
        if self.kind == "P":
            return self.lay.plane_u(-L + a), self.lay.c_u(self.pos[0], 0.0), "normal"
        return self.lay.plane_v(L - a), self.lay.c_v(self.pos[0], 0.0), self.lay.v_minus

    # Where things are along a, out (pushed = 0) and in (pushed = STROKE)
    def carrier_a(self, pushed):
        return -BLOCK[0] + BLOCK_END + PIN_ROOM + pushed        # the carrier's outer face

    def lug_tip(self, pushed):
        return self.mouth - FREE + pushed


def spindle(p, sp, pushed=0.0, turn=0.0):
    """The spindle with its knob, collar, cross pin and hex lug, pushed in by `pushed`."""
    tip = sp.lug_tip(pushed)
    c0 = sp.carrier_a(pushed)
    knob_in = -BLOCK[0] - KNOB_GAP + pushed
    shaft = sp.cyl(p, knob_in - KNOB[2] + 1.0, tip - 8.0 + 0.5, 0.0, 0.0, SPINDLE_D / 2, name="spindle")
    lug = sp.cyl(p, tip - 8.0, tip, 0.0, 0.0, HEX_AF / math.sqrt(3.0), name="lug", hexagon=True)
    collar = sp.cyl(p, c0 + CARRIER[0], c0 + CARRIER[0] + COLLAR[1], 0.0, 0.0, COLLAR[0] / 2, name="collar")
    pin = sp.box(p, (c0 - 0.3 - PIN[0], -PIN[1] / 2, -PIN[0] / 2), (c0 - 0.3, PIN[1] / 2, PIN[0] / 2), name="pin")
    plane, c, direction = sp.knob_plane(knob_in - KNOB[2])
    knob = p.gear(KNOB[0], KNOB[1], KNOB[2], plane=plane, center=c, direction=direction, angle=turn, name="knob")
    return union(p, shaft, [lug, collar, pin, knob], "Spindle " + sp.lay.name + sp.kind)


def heart(stroke=STROKE, over=OVER, half=2.2):
    """The heart cam's groove on the carrier, in (a, b) with the follower
    at (0, -half) when out: legs as (from, to, level), the level the
    floor steps down to on entering the leg (deeper is lower), and the
    return leg's ramp back up. The follower is fixed; the carrier moves
    with the spindle, so a push moves the follower +a in these
    coordinates and the spring moves it -a."""
    start = (0.0, -half)
    top = (stroke + over, half)
    notch = (stroke, 0.0)
    bottom = (stroke + over, -half)
    home = (1.5, -half)
    return {"legs": [(start, top, 0), (top, notch, -1), (notch, bottom, -2), (bottom, home, None), (home, start, 0)],
            "ramp": (bottom, home, -3, 1), "start": start, "notch": notch, "stroke": stroke, "over": over}


def leg_polygon(a, b, w):
    """A rectangle `w` wide along the segment a-b, in (a, b) coordinates."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n * w / 2, dx / n * w / 2
    return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]


def carrier(p, sp, pushed=0.0):
    """The carrier: a block on the spindle, a running fit, the heart
    cam's groove in its top. Its groove origin is 1.5 in from its outer face."""
    c0 = sp.carrier_a(pushed)
    f = sp.box(p, (c0, -CARRIER[1] / 2, -CARRIER[2] / 2), (c0 + CARRIER[0], CARRIER[1] / 2, CARRIER[2] / 2), name="Carrier " + sp.lay.name + sp.kind)
    sp.cyl(p, c0 - 0.1, c0 + CARRIER[0] + 0.1, 0.0, 0.0, BORE / 2, op="remove", name="bore")
    top = sp.lay.zc + CARRIER[2] / 2
    h = heart()
    o = c0 + 1.5                                             # groove a = 0 at this a

    def at(pt):
        x, y, _ = sp.w(o + pt[0], pt[1], 0.0)
        return (x, y)

    def depth(level):
        return GROOVE_DEPTH - CAM_LEVEL * level

    for frm, to, level in h["legs"]:
        if level is None:
            continue
        s = p.sketch("top", top, "leg")
        p.polygon(s, [at(q) for q in leg_polygon(frm, to, GROOVE_W)])
        p.cut(s, depth(level), direction="reverse", name="leg")
        for q in (frm, to):
            s = p.sketch("top", top, "joint")
            p.circle(s, at(q), GROOVE_W / 2 + 0.08)        # a hair over: a circle tangent to the leg's sides fails the cut
            p.cut(s, depth(level), direction="reverse", name="joint")
    # The return leg: a wedge, its floor rising from `low` at the far end to `high` by home, along a
    frm, to, low, high = h["ramp"]
    s = p.sketch("top", top, "return")
    p.polygon(s, [at(q) for q in leg_polygon(frm, to, GROOVE_W)])
    p.cut(s, depth(high), direction="reverse", name="return")
    # the deeper part as a wedge in the vertical plane along a through the leg
    xa, ya, _ = sp.w(o + frm[0], frm[1], 0.0)
    xb, yb, _ = sp.w(o + to[0], to[1], 0.0)
    if abs(xa - xb) > abs(ya - yb):            # the leg runs along world x: draw in a front plane at its y
        plane = {"type": "standard", "base": "front", "offset": -ya}
        pts = [(xa, top - depth(low)), (xa, top - depth(high)), (xb, top - depth(high))]
    else:
        plane = {"type": "standard", "base": "right", "offset": xa}
        pts = [(ya, top - depth(low)), (ya, top - depth(high)), (yb, top - depth(high))]
    s = sk(p, plane, "ramp")
    p.polygon(s, pts)
    p.extrude(s, GROOVE_W, direction="symmetric", op="remove", name="ramp")
    return f


def block(p, sp):
    """The cartridge block on the face: open toward the face, the
    carrier's cavity, the end wall with the bore, the follower's hole,
    two screw holes."""
    a0 = -BLOCK[0]
    f = sp.box(p, (a0, -BLOCK[1] / 2, -BLOCK[2] / 2), (0.0, BLOCK[1] / 2, BLOCK[2] / 2), name="Block " + sp.lay.name + sp.kind)
    sp.box(p, (a0 + BLOCK_END, -CARRIER[1] / 2 - 0.2, -CARRIER[2] / 2 - 0.2), (0.1, CARRIER[1] / 2 + 0.2, CARRIER[2] / 2 + 0.2), op="remove", name="cavity")
    sp.cyl(p, a0 - 0.1, a0 + BLOCK_END + 0.1, 0.0, 0.0, BORE / 2, op="remove", name="bore")
    # the follower: a wire down through the top wall at the groove's start when out
    fx, fy, _ = sp.w(sp.carrier_a(0.0) + 1.5, -2.2, 0.0)
    s = p.sketch("top", sp.lay.zc + BLOCK[2] / 2, "follower")
    p.circle(s, (fx, fy), FOLLOWER_D / 2 + 0.1)
    p.cut(s, BLOCK[2] / 2 - CARRIER[2] / 2 + 0.3, direction="reverse", name="follower hole")
    for b, w in BLOCK_SCREWS:
        sp.cyl(p, a0 - 0.1, 0.1, b, w, SCREW[0] / 2, op="remove", name="screw")
    return f


def follower(p, sp):
    """The wire: down through the block's top into the groove."""
    fx, fy, _ = sp.w(sp.carrier_a(0.0) + 1.5, -2.2, 0.0)
    top = sp.lay.zc + BLOCK[2] / 2 + 3.0
    s = p.sketch("top", top, "wire")
    p.circle(s, (fx, fy), FOLLOWER_D / 2)
    return p.extrude(s, top - (sp.lay.zc + CARRIER[2] / 2 - GROOVE_DEPTH + 0.3), direction="reverse", name="Follower")


def spring(p, sp, pushed=0.0):
    """The return spring as a tube between the carrier and the face."""
    c1 = sp.carrier_a(pushed) + CARRIER[0]
    f = sp.cyl(p, c1, -0.5, 0.0, 0.0, SPRING[0] / 2, name="Spring")
    sp.cyl(p, c1 - 0.1, -0.4, 0.0, 0.0, SPRING[1] / 2, op="remove", name="spring bore")
    return f


def cartridge(p, sp, pushed=0.0, turn=0.0):
    block(p, sp)
    carrier(p, sp, pushed)
    follower(p, sp)
    spring(p, sp, pushed)
    spindle(p, sp, pushed, turn)


# -- the housing ---------------------------------------------------------------

def layer_pockets(p, lay):
    """What a layer's plate has cut out of it, in its own frame."""
    top = PLATE / 2 + 0.1
    # the rack's tunnel, through
    lbox(p, lay, (-L - 1, -BAR / 2 - CLEAR, -BAR / 2 - CLEAR), (L + 1, BAR / 2 + CLEAR, BAR / 2 + CLEAR), op="remove", name="tunnel")
    # channels beside the tunnel for the teeth, which stand 5.5 proud of the bar, wherever a zone travels
    tip = AXIS_OFF - WORM_D / 2 + MODULE        # the teeth's tips from the rack's centre line: 13.5
    for n, wm in WORMS.items():
        a, b = ZONES[n]
        sgn = -1.0 if wm["v"] < 0 else 1.0
        lbox(p, lay, (a - CLEAR - 1.0, sgn * (BAR / 2 - 0.1), -FACE / 2 - CLEAR), (b + TRAVEL + CLEAR + 1.0, sgn * (tip + CLEAR), FACE / 2 + CLEAR), op="remove", name="teeth channel " + n)   # a millimetre over each end: the teeth lean
    # the parallel worm's pocket: from the face wall to the solid its journal bears on, open to the rack
    lbox(p, lay, (P_THREAD[0] - JOURNAL - CLEAR, -AXIS_OFF - TIP_R - CLEAR, FLOOR), (P_THREAD[1] + JOURNAL + CLEAR, -BAR / 2 - CLEAR + 0.1, top), op="remove", name="pocket P")
    cyl_u(p, lay, -L - 1, P_THREAD[0] - JOURNAL, WORMS["P"]["v"], 0.0, BORE / 2, op="remove", name="bore P")
    # the orthogonal worm's pocket, and the slot its shaft runs out through
    lbox(p, lay, (O_THREAD[0] - JOURNAL - CLEAR, BAR / 2 + CLEAR - 0.1, FLOOR), (O_THREAD[1] + JOURNAL + CLEAR, AXIS_OFF + TIP_R + CLEAR, top), op="remove", name="pocket O")
    w0, w1 = O_THREAD[1] + JOURNAL + CLEAR, O_THREAD[1] + JOURNAL + CLEAR + WALL + 1.0
    cyl_u(p, lay, w0 - 0.1, w1 + 0.1, AXIS_OFF, 0.0, SHAFT_D / 2 + CLEAR, op="remove", name="slot O")
    lbox(p, lay, (w0 - 0.1, AXIS_OFF - SHAFT_D / 2 - CLEAR, 0.0), (w1 + 0.1, AXIS_OFF + SHAFT_D / 2 + CLEAR, top), op="remove", name="slot O top")
    # the bevels' pocket
    lbox(p, lay, (w1, BAR / 2 + CLEAR - 0.1, -BEVEL_R - 2 * CLEAR), (APEX_U + BEVEL_R + CLEAR, COLLAR_V[1] + CLEAR, top), op="remove", name="pocket bevels")
    # the sleeve's pocket beyond a thrust wall it runs through, and the bore to the face
    s0, s1 = COLLAR_V[1] + CLEAR, SLEEVE_V[1] + CLEAR
    lbox(p, lay, (APEX_U - SOCKET_D / 2 - 2.0, s0 + WALL, FLOOR), (APEX_U + SOCKET_D / 2 + 2.0, s1, top), op="remove", name="pocket sleeve")
    cyl_v(p, lay, s0 - 0.1, s0 + WALL + 0.1, APEX_U, 0.0, SOCKET_D / 2 + CLEAR, op="remove", name="slot sleeve")
    lbox(p, lay, (APEX_U - SOCKET_D / 2 - CLEAR, s0 - 0.1, 0.0), (APEX_U + SOCKET_D / 2 + CLEAR, s0 + WALL + 0.1, top), op="remove", name="slot sleeve top")
    cyl_v(p, lay, s1 - 0.1, L + 1, APEX_U, 0.0, BORE / 2, op="remove", name="bore O")
    # the cartridges' screw pilots
    for sp in (Spindle(lay, "P"), Spindle(lay, "O")):
        for b, w in BLOCK_SCREWS:
            sp.cyl(p, -0.1, 8.0, b, w, SCREW[1] / 2, op="remove", name="pilot")


def housing(p, split=True, layers=("X", "Y")):
    """The cube: a plate per layer and a lid, drawn as one and split.
    With one layer only, the other plate is left solid: for a check
    of that layer's parts, which is as strict and half the work."""
    f = box(p, (-L, -L, ZC["Y"] - PLATE / 2), (L, L, ZC["X"] + PLATE / 2 + LID), name="Housing")
    for name in layers:
        layer_pockets(p, Lay(name))
    s = p.sketch("top", ZC["X"] + PLATE / 2 + LID, "corner screws")
    for x in (-46.5, 46.5):
        for y in (-46.5, 46.5):
            p.point(s, (x, y))
    p.hole(s, SCREW[0], name="corner screws")
    if split:
        p.split({"type": "standard", "base": "top", "offset": 0.0}, name="plates")
        p.split({"type": "standard", "base": "top", "offset": ZC["X"] + PLATE / 2}, name="lid")
    return f


# -- together ---------------------------------------------------------------

def together(p, shift, pushed, turns=None):
    """Everything in place: the racks `shift` along +u (one value or
    per layer), every spindle pushed in by `pushed`, the worms turned
    for the shift."""
    housing(p, split=False)
    for name in ("X", "Y"):
        lay = Lay(name)
        s = shift[name] if isinstance(shift, dict) else shift
        t = turn_for(s)
        the_rack(p, lay, s)
        worm_p(p, lay, t)
        worm_o(p, lay, t)
        sleeve_o(p, lay, t)
        for kind in ("P", "O"):
            cartridge(p, Spindle(lay, kind), pushed, t if kind == "P" else lay.angle_v(BEVEL_SIGN * t))


# -- checks --------------------------------------------------------------------

def shared(mcp, name, a_ops, b_ops, tools_apart=False):
    """The volume two groups of features have in common, in a tab of its
    own: `a` first (its cuts must not reach `b`), then `b`, unioned
    into one tool unless `tools_apart` (bodies that do not touch)."""
    p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
    a = [f(p) for f in a_ops]
    b = [f(p) for f in b_ops]
    ta = a[0] if len(a) == 1 else union(p, a[0], a[1:], "a")
    tb = b if tools_apart else [b[0] if len(b) == 1 else union(p, b[0], b[1:], "b")]
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [ta], "tools": tb, "name": "shared"})
    return sum(v for _, v in p.bodies())


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_cube.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_cube"})
    tabs, volumes = {}, {}
    X = Lay("X")

    def studio(name):
        if not tabs:
            mcp.call("apply", {"ops": [{"type": "rename_tab", "tab": 1, "name": name}]})
            p = Part(mcp, 1, name)
        else:
            p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
        tabs[name] = p.tab
        return p

    parts = (("housing", lambda p: housing(p)), ("rack", lambda p: the_rack(p, X)), ("worm_p", lambda p: worm_p(p, X)),
             ("worm_o", lambda p: worm_o(p, X)), ("sleeve_o", lambda p: sleeve_o(p, X)),
             ("spindle", lambda p: spindle(p, Spindle(X, "P"))), ("carrier", lambda p: carrier(p, Spindle(X, "P"))),
             ("block", lambda p: block(p, Spindle(X, "P"))))
    for name, draw in parts:
        p = studio(name)
        draw(p)
        bodies = p.bodies()
        volumes[name] = sum(v for _, v in bodies) if name != "housing" else [v for _, v in bodies]
        p.export(os.path.join(OUT, name + ".stl"))
        print(name, [(n, round(v)) for n, v in bodies])

    for name, shift, pushed in (("shut", 0.0, 0.0), ("open", TRAVEL, STROKE)):
        p = studio(name)
        together(p, shift, pushed)
        p.screenshot(os.path.join(OUT, name + ".png"))
        if name == "shut":
            p.screenshot(os.path.join(OUT, "section.png"), view="top", section=f"z:{ZC['X']}:flip")
            p.screenshot(os.path.join(OUT, "above.png"), view="top")
        print(name, len(p.bodies()), "bodies")

    # The claims, on the solids. The first of each kind stays in the document for the test.
    scratch = Mcp(os.path.join(tempfile.mkdtemp(), "scratch.okpart"))
    scratch.call("create_document", {"name": "scratch"})
    checks = {"in_step": [], "one": [], "bevels": [], "clutch": [], "housing": []}
    n = 0

    def doc():
        nonlocal n
        n += 1
        return mcp if n <= 12 else scratch       # in step and one worm alone stay in the document

    for shift in (0.0, 2.3, 5.0, TRAVEL):
        for name in ("P", "O"):
            v = shared(doc(), "in step", [lambda p, s=shift: the_rack(p, X, s)], [lambda p, s=shift, nm=name: p.feature(worm_op(X, nm, turn_for(s)))])
            checks["in_step"].append({"worm": name, "shift": shift, "shared": v})
    for moved in (1.5, PITCH / 2):
        for turned in ("P", "O"):
            other = "O" if turned == "P" else "P"
            ok = shared(doc(), "one, turned", [lambda p, s=moved: the_rack(p, X, s)], [lambda p, s=moved, nm=turned: p.feature(worm_op(X, nm, turn_for(s)))])
            v = shared(doc(), "one, the other", [lambda p, s=moved: the_rack(p, X, s)], [lambda p, nm=other: p.feature(worm_op(X, nm, 0.0))])
            checks["one"].append({"turned": turned, "moved": moved, "turned_shares": ok, "other_shares": v})
    for t in (0.0, 7.0, 15.0, 23.0):
        v = shared(doc(), "bevels", [lambda p, t=t: sleeve_o(p, X, t)], [lambda p, t=t: worm_o(p, X, t)])
        checks["bevels"].append({"turn": t, "shared": v})
    for kind in ("P", "O"):
        sp = Spindle(X, kind)
        mate = (lambda p: worm_p(p, X)) if kind == "P" else (lambda p: sleeve_o(p, X))
        for pushed in (0.0, STROKE):
            v = shared(doc(), "clutch", [mate], [lambda p, sp=sp, q=pushed: spindle(p, sp, q)])
            checks["clutch"].append({"spindle": kind, "pushed": pushed, "shared": v, "engaged": sp.lug_tip(pushed) - sp.mouth})
    # What moves in layer X against the housing, shut and open, a part a tab (the housing is the slow part to draw)
    for shift, pushed in ((0.0, 0.0), (TRAVEL, STROKE)):
        for name, draw in (("rack", lambda p, s=shift: the_rack(p, X, s)), ("worm P", lambda p, s=shift: worm_p(p, X, turn_for(s))),
                           ("worm O", lambda p, s=shift: worm_o(p, X, turn_for(s))), ("sleeve O", lambda p, s=shift: sleeve_o(p, X, turn_for(s))),
                           ("spindle P", lambda p, q=pushed: spindle(p, Spindle(X, "P"), q)), ("spindle O", lambda p, q=pushed: spindle(p, Spindle(X, "O"), q))):
            v = shared(doc(), "housing clear", [lambda p: housing(p, split=False, layers=("X",))], [draw])
            checks["housing"].append({"part": name, "shift": shift, "pushed": pushed, "shared": v})
        # and the rack against the cartridge block beside its exit
        v = shared(doc(), "rack by the block", [lambda p: block(p, Spindle(X, "P"))], [lambda p, s=shift: the_rack(p, X, s)])
        checks["housing"].append({"part": "rack by block P", "shift": shift, "pushed": pushed, "shared": v})
    # the carrier in its block, out and in
    for pushed in (0.0, STROKE):
        v = shared(doc(), "carrier in block", [lambda p: block(p, Spindle(X, "P"))], [lambda p, q=pushed: carrier(p, Spindle(X, "P"), q)])
        checks["housing"].append({"part": "carrier in block", "shift": 0.0, "pushed": pushed, "shared": v})
    scratch.close()
    for k, rows in checks.items():
        print(k, [round(r["shared"] if "shared" in r else r["other_shares"], 2) for r in rows])

    density = PETG[1] / 1000.0
    h = heart()
    numbers = {
        "worm": {"module": MODULE, "pitch": PITCH, "lead": LEAD, "pitch_diameter": WORM_D, "pressure_angle": PRESSURE, "lead_angle": LEAD_ANGLE,
                 "threads": {k: list(v["thread"]) for k, v in WORMS.items()}, "axis_off": AXIS_OFF},
        "holds": {"friction": FRICTION, "friction_angle": math.degrees(math.atan(FRICTION)), "lead_angle": LEAD_ANGLE, "free_play": BACKLASH},
        "rack": {"bar": BAR, "length": list(RACK_LEN), "travel": TRAVEL, "turns": TRAVEL / LEAD, "zones": {k: list(v) for k, v in ZONES.items()}},
        "bevel": {"module": BEVEL[0], "teeth": BEVEL[1], "width": BEVEL[2], "cone": CONE, "cone_distance": CONE_DIST, "apex_u": APEX_U, "sign": BEVEL_SIGN},
        "clutch": {"hex": HEX_AF, "socket": SOCKET_AF, "stroke": STROKE, "engaged": ENGAGED, "free": FREE, "bore": BORE, "spindle": SPINDLE_D},
        "cam": {"stroke": h["stroke"], "over": h["over"], "level": CAM_LEVEL, "groove": GROOVE_W, "depth": GROOVE_DEPTH, "legs": [[list(a), list(b), lv] for a, b, lv in h["legs"]]},
        "cube": {"half": L, "plate": PLATE, "lid": LID, "layers": ZC, "block": list(BLOCK), "carrier": list(CARRIER)},
        "spindles": {f"{lay}{kind}": {"face": face, "at": at} for lay, kind, face, at in (
            ("X", "P", "-x", Lay("X").w(-L, WORMS["P"]["v"], 0)), ("X", "O", "+y", Lay("X").w(APEX_U, L, 0)),
            ("Y", "P", "+y", Lay("Y").w(-L, WORMS["P"]["v"], 0)), ("Y", "O", "+x", Lay("Y").w(APEX_U, L, 0)))},
        "tabs": tabs,
        "volumes": volumes,
        "material": PETG[0],
        "weights": {k: (sum(v) if isinstance(v, list) else v) * density for k, v in volumes.items()},
        "checks": checks,
    }
    with open(os.path.join(OUT, "puzzle_cube.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    mcp.close()


if __name__ == "__main__":
    main()
