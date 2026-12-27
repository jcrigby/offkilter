"""Two plungers and one bolt: pressed together, they open it; pressed
alone, neither moves.

A reader's design. The bolt is a rack in two worms, one either side,
as in `build.py`. Each worm is turned not by a knob but by a plunger:
a rack the hand pushes, in mesh with a small gear on a compound gear
whose large gear drives a pinion on the worm's shaft. Spur gears drive
both ways and worms do not, so:

- a plunger pressed alone turns its worm against a bolt the other worm
  holds: the worm cannot turn, so the gears cannot, so the plunger
  does not go in;
- both pressed together turn both worms, and the bolt slides;
- the two plungers are racks in one group, so they stay level all the
  way in (Theorem 2 of the paper), not only at the start.

The numbers are chosen to show what a plunger costs. The worm moves
the bolt one lead (6.28 mm) a turn. A plunger on the worm's own 12-tooth
pinion would move the bolt a ninth of its own travel; the compound gear
(12 teeth on the plunger, 30 on the pinion) makes it a 3.6th, so 22.6 mm
of push turns each worm once and slides the bolt 6.28 mm.

The two halves are alike under a half-turn about the bolt's axis, not
under a mirror. A mirror changes the hand of a worm, and these are both
right-handed (worms are bought in pairs), so plunger B rides under its
gear where plunger A rides on top. Draw B on top, as a mirror would,
and pressing both turns the worms opposite ways.

The script draws the parts out, halfway and in, and tries the claims on
the solids: every pair in mesh shares no material at each place; a
plunger pressed alone drives its worm into the bolt's rack; and with
plunger B on top of its gear, both pressed, worm B runs into the rack.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-lock/plungers.py
    cargo test -p ok-render --test puzzle_lock

Writes out/plungers.okpart, plungers_out.png, plungers_in.png,
plungers_above.png and plungers.json.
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

# The worm and the bolt's racks: build.py's numbers
MODULE = 2.0
STARTS = 1
LEAD = math.pi * MODULE * STARTS     # 6.28 mm of bolt a turn
WORM_D = 16.0
PRESSURE = 20.0
THREAD = 30.0                        # the thread, from x = 0 to 30
RACK_BACKLASH = 0.4
FACE = 10.0
DEDENDUM = 1.25 * MODULE
ROOT_Y = 20.0                        # the bolt's racks' root plane, either side
AXIS_Y = ROOT_Y + WORM_D / 2 + DEDENDUM   # 30.5: the worms' axes, either side of the middle
AXIS_Z = 20.0                        # high enough for plunger B to pass under its gear
RACK = (-10.0, 40.0)                 # a bolt rack, along x, shut

# The spur gears: 25° so that twelve teeth need no shift
GM = 1.5                             # module
GPA = 25.0
PINION = 12                          # on the worm's shaft, and the small half of the compound gear
WHEEL = 30                           # the large half
GEAR_W = 6.0
GEAR_BACKLASH = 0.2
R_PIN = GM * PINION / 2              # 9
R_WHEEL = GM * WHEEL / 2             # 22.5
KY = AXIS_Y + R_PIN + R_WHEEL        # the compound gear's axle, either side
X_PINION = 48.0                      # the slice the pinion and the large gear share, clear of the bolt's rack at full travel
X_SMALL = X_PINION + GEAR_W + 1.0    # the slice the small gear and the plunger share

# What a push does
RATIO = WHEEL / PINION               # worm turns per compound-gear turn
STROKE = 2 * math.pi * R_PIN / RATIO # 22.6 mm of push: one turn of each worm
TRAVEL = LEAD * STROKE / (2 * math.pi * R_PIN / RATIO)   # 6.28 mm of bolt

# The plunger
P_PITCH = math.pi * GM
P_BACK = 5.0                         # material behind the teeth' roots
P_REACH = 10.0                       # teeth either side of the gear beyond the stroke
HEAD = 8.0                           # the button on its end

# The bolt
BOLT = (-30.0, 40.0, 19.0)           # from x, to x, half its width
BOLT_Z = (AXIS_Z - 9.0, AXIS_Z + 6.0)
SIDES = {"A": 1, "B": -1}


def right(x):
    """The plane across the axes at `x`: its x is the world's y, its y
    the world's z, its normal +x."""
    return {"type": "standard", "base": "right", "offset": x}


def worm_op(sy, angle, rack=None):
    op = {"type": "add_worm", "plane": right(0.0), "center": {"x": sy * AXIS_Y, "y": AXIS_Z}, "module": MODULE, "starts": STARTS,
          "diameter": WORM_D, "pressure_angle": PRESSURE, "length": THREAD, "angle": angle, "name": "Worm"}
    if rack is not None:
        op["rack"] = {"start": RACK[0] + rack, "length": RACK[1] - RACK[0], "face": FACE, "back": 2.0, "backlash": RACK_BACKLASH,
                      "side": 180.0 if sy > 0 else 0.0}
        op["name"] = "Rack"
    return op


def mesh_angle(c1, z1, a1, c2, z2):
    """The angle for gear 2 (centre c2, z2 teeth) to mesh with gear 1
    (c1, z1 teeth, its first tooth at a1): where gear 1 has a tooth on
    the line of centres, gear 2 has a space."""
    phi = math.degrees(math.atan2(c2[1] - c1[1], c2[0] - c1[0]))
    return phi + 180.0 + 180.0 / z2 - (a1 - phi) * z1 / z2


def train(side, s, on_top=None):
    """Where side `side`'s parts are with its plunger pushed `s`: the
    compound gear's angle (both halves), the pinion's, the worm's turn
    and the bolt's shift that worm asks for. `on_top` puts the plunger
    over its gear (A's place) or under it (B's)."""
    sy = SIDES[side]
    top = (sy > 0) if on_top is None else on_top
    k = (sy * KY, AXIS_Z)
    p = (sy * AXIS_Y, AXIS_Z)
    push = -sy                                     # a plunger goes in toward the middle
    # A rack over its gear moving -y turns it anticlockwise seen from +x;
    # under it, +y does.
    theta = math.degrees(s * push * (-1 if top else 1) / R_PIN)
    small = (90.0 if top else -90.0) + theta
    wheel = theta
    pinion = mesh_angle(k, WHEEL, wheel, p, PINION)
    pinion0 = mesh_angle(k, WHEEL, 0.0, p, PINION)
    turn = pinion - pinion0
    return {"small": small, "wheel": wheel, "pinion": pinion, "turn": turn, "shift": -LEAD * turn / 360.0, "top": top}


def worm(p, side, t):
    """Worm, shaft and pinion as one body."""
    sy = SIDES[side]
    f = p.feature(worm_op(sy, t["turn"]))
    s = p.sketch("right", -8.0, "shaft")
    p.circle(s, (sy * AXIS_Y, AXIS_Z), 3.0)
    shaft = p.extrude(s, X_PINION + GEAR_W / 2 + 8.0, name="shaft")
    g = p.gear(GM, PINION, GEAR_W, base="right", offset=X_PINION, center=(sy * AXIS_Y, AXIS_Z), pressure_angle=GPA,
               angle=t["pinion"], backlash=GEAR_BACKLASH, name="Pinion")
    return p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [shaft, g], "name": f"Worm {side}"})


def compound(p, side, t):
    sy = SIDES[side]
    c = (sy * KY, AXIS_Z)
    w = p.gear(GM, WHEEL, GEAR_W, base="right", offset=X_PINION, center=c, pressure_angle=GPA, angle=t["wheel"],
               backlash=GEAR_BACKLASH, name="Wheel")
    g = p.gear(GM, PINION, GEAR_W, base="right", offset=X_SMALL, center=c, pressure_angle=GPA, angle=t["small"],
               backlash=GEAR_BACKLASH, name="Small")
    s = p.sketch("right", X_PINION, "hub")
    p.circle(s, c, 5.0)
    hub = p.extrude(s, X_SMALL - X_PINION, name="hub")
    return p.feature({"type": "add_boolean", "op": "union", "targets": [w], "tools": [hub, g], "name": f"Gear {side}"})


def plunger(p, side, s, top):
    """The plunger, pushed `s`, over its gear (`top`) or under it: a
    rack in the plane across the axes, its teeth toward the gear, a
    button on its outer end."""
    sy = SIDES[side]
    zp = AXIS_Z + (R_PIN if top else -R_PIN)       # the pitch line
    toward = -1 if top else 1                      # the teeth point at the gear
    add, ded = GM, 1.25 * GM
    tan = math.tan(math.radians(GPA))
    half = P_PITCH / 4 - GEAR_BACKLASH / 2
    shift = -sy * s
    # Tooth centres: a space faces the gear's tooth on the line of centres when s = 0.
    lo, hi = KY - P_REACH, KY + STROKE + P_REACH       # in |y|, out
    n0 = math.floor((lo - KY - P_PITCH / 2) / P_PITCH)
    n1 = math.ceil((hi - KY - P_PITCH / 2) / P_PITCH)
    tip, root = zp + toward * add, zp - toward * ded
    back = root - toward * P_BACK
    edge = []
    for n in range(n0, n1 + 1):
        yc = KY + P_PITCH / 2 + n * P_PITCH
        if yc - P_PITCH / 2 < lo or yc + P_PITCH / 2 > hi:
            continue
        hr, ht = half + ded * tan, half - add * tan
        edge += [(yc - hr, root), (yc - ht, tip), (yc + ht, tip), (yc + hr, root)]
    pts = [(edge[0][0], back)] + edge + [(edge[-1][0], back)]
    # into world y (mirror for side B, then push), anticlockwise
    world = [(sy * y + shift, z) for y, z in pts]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(world, world[1:] + world[:1]))
    if area < 0:
        world.reverse()
    sk = p.sketch("right", X_SMALL, "plunger")
    p.polygon(sk, world)
    f = p.extrude(sk, GEAR_W, name=f"Plunger {side}")
    out = edge[-1][0]
    hz = sorted((back - toward * 3.0, root))       # the button stands off the plunger's back, clear of the gear
    sk = p.sketch("right", X_SMALL, "button")
    a, b = sy * (out - 1.0) + shift, sy * (out + HEAD) + shift
    p.rect(sk, (min(a, b), hz[0]), (max(a, b), hz[1]))
    head = p.extrude(sk, GEAR_W, name="button")
    p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [head], "name": f"Plunger {side}"})
    return f


def bolt(p, shift):
    x0, x1, half = BOLT
    s = p.sketch("top", BOLT_Z[0], "bolt")
    p.rect(s, (x0 + shift, -half), (x1 + shift, half))
    f = p.extrude(s, BOLT_Z[1] - BOLT_Z[0], name="Bolt")
    for sy in (1, -1):
        r = p.feature(worm_op(sy, -360.0 * shift / LEAD, rack=shift))
        p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [r], "name": "rack on"})
    return f


def together(p, sa, sb):
    ta, tb = train("A", sa), train("B", sb)
    assert abs(ta["shift"] - tb["shift"]) < 1e-9, "the plungers are not level"
    bolt(p, ta["shift"])
    for side, s, t in (("A", sa, ta), ("B", sb, tb)):
        worm(p, side, t)
        compound(p, side, t)
        plunger(p, side, s, t["top"])


def shared(mcp, name, make):
    """The volume two bodies have in common, from the kernel, in a tab
    of its own: `make(p)` draws them and returns their two ids."""
    p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
    a, b = make(p)
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [a], "tools": [b], "name": "shared"})
    return sum(v for _, v in p.bodies())


def checks(mcp, scratch):
    out = {"in_step": [], "alone": [], "mirrored": []}
    first = True
    for s in (0.0, 0.37 * STROKE, STROKE):
        for side in ("A", "B"):
            t = train(side, s)
            sy = SIDES[side]
            doc = mcp if first else scratch
            pairs = {
                "worm and bolt": lambda p: (p.feature(worm_op(sy, t["turn"])), p.feature(worm_op(sy, t["turn"], rack=t["shift"]))),
                "pinion and wheel": lambda p: (p.gear(GM, PINION, GEAR_W, base="right", offset=X_PINION, center=(sy * AXIS_Y, AXIS_Z),
                                                      pressure_angle=GPA, angle=t["pinion"], backlash=GEAR_BACKLASH, name="Pinion"),
                                               p.gear(GM, WHEEL, GEAR_W, base="right", offset=X_PINION, center=(sy * KY, AXIS_Z),
                                                      pressure_angle=GPA, angle=t["wheel"], backlash=GEAR_BACKLASH, name="Wheel")),
                "small gear and plunger": lambda p: (p.gear(GM, PINION, GEAR_W, base="right", offset=X_SMALL, center=(sy * KY, AXIS_Z),
                                                            pressure_angle=GPA, angle=t["small"], backlash=GEAR_BACKLASH, name="Small"),
                                                     plunger(p, side, s, t["top"])),
            }
            for what, make in pairs.items():
                v = shared(doc, f"{what} {side}", make)
                out["in_step"].append({"side": side, "push": s, "pair": what, "shared": v, "kept": first})
            first = False
    # Plunger A pressed alone: worm B holds the bolt where it is, and worm A,
    # turned by its plunger, runs into the bolt's rack.
    for n, s in enumerate((3.0, 1.0, 8.0)):
        t = train("A", s)
        v = shared(mcp if n == 0 else scratch, "A alone",
                   lambda p: (p.feature(worm_op(1, t["turn"])), p.feature(worm_op(1, 0.0, rack=0.0))))
        out["alone"].append({"push": s, "worm_turn": t["turn"], "shared": v, "kept": n == 0})
    # Plunger B drawn over its gear, as a mirror image would put it: both
    # pressed, the bolt goes where A says, and worm B turns the other way.
    for n, s in enumerate((3.0, 8.0)):
        ta, tb = train("A", s), train("B", s, on_top=True)
        v = shared(mcp if n == 0 else scratch, "B mirrored",
                   lambda p: (p.feature(worm_op(-1, tb["turn"])), p.feature(worm_op(-1, ta["turn"], rack=ta["shift"]))))
        out["mirrored"].append({"push": s, "bolt_shift": ta["shift"], "worm_b_asks": tb["shift"], "shared": v, "kept": n == 0})
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "plungers.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "plungers"})
    tabs, bodies = {}, {}
    for n, (name, s) in enumerate((("out", 0.0), ("halfway", STROKE / 2), ("in", STROKE))):
        if n == 0:
            mcp.call("apply", {"ops": [{"type": "rename_tab", "tab": 1, "name": name}]})
            p = Part(mcp, 1, name)
        else:
            p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
        tabs[name] = p.tab
        together(p, s, s)
        bodies[name] = p.bodies()
        if name != "halfway":
            p.screenshot(os.path.join(OUT, f"plungers_{name}.png"))
        if name == "out":
            p.screenshot(os.path.join(OUT, "plungers_above.png"), view="top")
        print(name, [(b, round(v)) for b, v in bodies[name]])
    scratch = Mcp(os.path.join(tempfile.mkdtemp(), "scratch.okpart"))
    scratch.call("create_document", {"name": "scratch"})
    found = checks(mcp, scratch)
    scratch.close()
    for k, rows in found.items():
        print(k, [round(r["shared"], 2) for r in rows])
    t = train("A", STROKE)
    numbers = {
        "worm": {"module": MODULE, "lead": LEAD, "pitch_diameter": WORM_D, "hand": "right", "both": "right"},
        "gears": {"module": GM, "pressure_angle": GPA, "pinion": PINION, "wheel": WHEEL, "small": PINION, "width": GEAR_W,
                  "backlash": GEAR_BACKLASH, "centres": R_PIN + R_WHEEL},
        "stroke": STROKE,
        "worm_turns": -t["turn"] / 360.0,
        "bolt_travel": t["shift"],
        "push_per_bolt": STROKE / t["shift"],
        "without_the_compound_gear": {"push_per_bolt": 2 * math.pi * R_PIN / LEAD, "bolt_for_this_stroke": STROKE * LEAD / (2 * math.pi * R_PIN)},
        "plunger_a": "over its gear",
        "plunger_b": "under its gear",
        "tabs": tabs,
        "bodies": {k: [[b, v] for b, v in rows] for k, rows in bodies.items()},
        "checks": found,
    }
    assert abs(numbers["bolt_travel"] - TRAVEL) < 1e-9
    with open(os.path.join(OUT, "plungers.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print("stroke", round(STROKE, 2), "bolt", round(t["shift"], 2), "turns", round(numbers["worm_turns"], 3))
    mcp.close()


if __name__ == "__main__":
    main()
