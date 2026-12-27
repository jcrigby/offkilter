"""The film's solids: "It Takes Two" and the two-rack design of the
article's section 9, built by the kernel and written as STL for the
Blender scene to move about. Nothing is animated here; each part is
exported once, in its place at the shut position, with a JSON of the
axes and leads the scene turns and slides them by.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-lock/video/parts.py [out dir]

Writes, in the out dir (`out/parts` beside this file unless given):
two_<part>.stl for It Takes Two (worm_left, worm_right, bolt, base,
keeper), shared_<part>.stl for the two-rack design (rack_one, rack_two,
worm_A ... worm_D, worm_S, base), plungers_<part>.stl for the reader's
two plungers (`../plungers.py`: bolt, worm_A, worm_B, gear_A, gear_B,
plunger_A, plunger_B, and a base drawn here for the film), and
parts.json.
"""
import importlib.util
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, EXAMPLES)
from okmcp import Mcp, Part, new_tab  # noqa: E402

_spec = importlib.util.spec_from_file_location("two_build", os.path.join(EXAMPLES, "it-takes-two", "build.py"))
two = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(two)

_spec = importlib.util.spec_from_file_location("plungers_build", os.path.join(os.path.dirname(HERE), "plungers.py"))
plg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(plg)

# The two-rack design (zones.py's `shared`): racks along x, side by
# side, S between them; A over rack one and C under it, B over rack
# two and D under it. Every worm's thread is at the same place along x.
THREAD = (0.0, 12.0)
TRAVEL = 60.0
H = 10.0                    # a rack is a bar 2H square
RACK_OFF = 1.0              # its teeth's roots stand this far off the bar
FACE = 10.0
BACKLASH = 0.4
MODULE, WORM_D, PRESSURE = two.MODULE, two.WORM_D, two.PRESSURE
PITCH, LEAD = math.pi * MODULE, math.pi * MODULE
DIST = H + RACK_OFF + WORM_D / 2 + 1.25 * MODULE      # a worm's axis from the rack's centre line: 21.5
BAR = (-80.0, 32.0)         # a rack bar along its own u, which is world x less the rack's position
RACK_Y = {"one": -DIST, "two": DIST}
RACK_Z = 16.0               # the racks' centre lines above the base's top: the outer worms' knobs clear it
SHAFT_TO = -104.0           # the worms' shafts run from the thread out to here, where the knobs are: well past the racks' ends, with a bearing between
KNOB = two.KNOB
JOURNAL_D = two.JOURNAL_D


def engaged_for(lo, hi):
    """zones.py's rule: the toothed stretch, in the rack's own u, that is
    in the thread while the rack is between `lo` and `hi`."""
    return (THREAD[1] - hi, THREAD[0] - lo)


ZONES = {
    "one": {"north": engaged_for(-20, 80), "east": engaged_for(-20, 30), "south": engaged_for(30, 80)},
    "two": {"north": engaged_for(-20, 80), "west": engaged_for(20, 80), "south": engaged_for(-20, 20)},
}
# Which worm is on which face, and where the rack is from the worm: the
# `side` angle on the kernel's right plane, whose x is world y and y is
# world z. zones.py's "south" face is here the rack's outer side, so
# that no worm is under a rack and the racks can lie low.
WORMS = {
    "A": ("one", "north", 270.0), "C": ("one", "south", 0.0), "S": ("one", "east", 180.0),
    "B": ("two", "north", 270.0), "D": ("two", "south", 180.0),
}
WORMS["S"] = ("one", "east", 180.0)
S_ALSO = ("two", "west", 0.0)


def worm_axis(name):
    rack, face, _ = WORMS[name]
    y, z = RACK_Y[rack], RACK_Z
    if face == "north":
        z += DIST
    elif face == "south":
        y += DIST if y > 0 else -DIST
    else:
        y = 0.0
    return y, z


def turn_for(shift):
    return -360.0 * shift / LEAD


def worm_op(name, angle):
    y, z = worm_axis(name)
    return {"type": "add_worm", "plane": {"type": "standard", "base": "right", "offset": THREAD[0]}, "center": {"x": y, "y": z},
            "module": MODULE, "diameter": WORM_D, "pressure_angle": PRESSURE, "length": THREAD[1] - THREAD[0], "angle": angle, "name": "Worm " + name}


def zone_op(name, rack, face, side, x):
    """The toothed stretch of `rack`'s `face` that worm `name` reads, with
    the rack at `x`, as the rack of that worm drawn from x = 0."""
    y, z = worm_axis(name)
    a, b = ZONES[rack][face]
    return {"type": "add_worm", "plane": {"type": "standard", "base": "right", "offset": 0.0}, "center": {"x": y, "y": z},
            "module": MODULE, "diameter": WORM_D, "pressure_angle": PRESSURE, "length": THREAD[1], "angle": turn_for(x), "name": f"{rack} {face}",
            "rack": {"start": a + x, "length": b - a, "face": FACE, "back": 2 * RACK_OFF, "backlash": BACKLASH, "side": side}}


def shared_rack(p, rack, x=0.0):
    """One rack bar with its toothed zones, at position `x`."""
    y = RACK_Y[rack]
    s = p.sketch("right", BAR[0] + x, "bar")
    p.rect(s, (y - H, RACK_Z - H), (y + H, RACK_Z + H))
    f = p.extrude(s, BAR[1] - BAR[0], name="Rack " + rack)
    readers = [(n, r, face, side) for n, (r, face, side) in WORMS.items() if r == rack]
    if rack == "two":
        readers.append(("S",) + S_ALSO)
    for name, r, face, side in readers:
        z = p.feature(zone_op(name, r, face, side, x))
        p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [z], "name": face + " teeth"})
    return f


def shared_worm(p, name, angle=0.0):
    """A worm with its shaft out to the knobs' end and a knob there."""
    f = p.feature(worm_op(name, angle))
    y, z = worm_axis(name)
    s = p.sketch("right", SHAFT_TO + 1.0, "shaft")
    p.circle(s, (y, z), JOURNAL_D / 2)
    shaft = p.extrude(s, THREAD[1] - 1.0 - SHAFT_TO, name="shaft")
    m, teeth, width = KNOB
    g = p.gear(m, teeth, width, base="right", offset=SHAFT_TO, center=(y, z), angle=angle, name="Knob " + name)
    return p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [shaft, g], "name": "Worm and knob " + name})


def shared_base(p):
    """A slab under everything. Each rack rides on a low rail between
    two end walls. The outer worms and the one between the racks sit in
    cradles on posts; the two over the racks hang in cradles on arms
    from posts outboard of everything. Every cradle is open on top, a
    slot each side of the thread."""
    s = p.sketch("top", -4.0, "base")
    p.rect(s, (SHAFT_TO - 14.0, -4 * DIST - 2.0), (BAR[1] + TRAVEL + 6.0, 4 * DIST + 2.0))
    f = p.extrude(s, 4.0, name="Base")
    floor = RACK_Z - H
    for rack, y in RACK_Y.items():
        s = p.sketch("top", 0.0, "rail")
        p.rect(s, (BAR[0] - 1.0, y - 4.0), (BAR[1] + TRAVEL + 1.0, y + 4.0))
        p.extrude(s, floor - 0.3, op="add", name="rail")
        for x0 in (BAR[0] - 4.5, BAR[1] + TRAVEL + 0.5):
            s = p.sketch("top", 0.0, "wall")
            p.rect(s, (x0, y - H), (x0 + 4.0, y + H))
            p.extrude(s, RACK_Z + 2.0, op="add", name="wall")
    spans = ((THREAD[0] - 6.0, THREAD[0] - 0.3), (THREAD[1] + 0.3, THREAD[1] + 6.0), (BAR[0] - 13.0, BAR[0] - 7.0))   # a third cradle between the racks' ends and the knobs
    for name, (rack, face, _) in WORMS.items():
        y, z = worm_axis(name)
        for x0, x1 in spans:
            s = p.sketch("top", 0.0, "post")
            if face != "north":
                p.rect(s, (x0, y - 4.0), (x1, y + 4.0))
                p.extrude(s, z + 5.0, op="add", name="post")
            else:
                side = 1 if y > 0 else -1
                far = abs(y) + DIST + WORM_D / 2 + MODULE + 3.0      # beyond the outer worm's tips
                p.rect(s, (x0, side * far), (x1, side * (far + 8.0)))
                p.extrude(s, z + 5.0, op="add", name="post")
                s = p.sketch("top", z - 6.0, "arm")
                p.rect(s, (x0, min(y - 5.5, side * (far + 8.0))), (x1, max(y + 5.5, side * (far + 8.0))))
                p.extrude(s, 11.0, op="add", name="arm")
        r = (JOURNAL_D + 0.3) / 2
        s = p.sketch("right", BAR[0] - 14.0, "slot")
        p.circle(s, (y, z), r)
        p.cut(s, THREAD[1] + 22.0 - BAR[0], name="slot")
        s = p.sketch("right", BAR[0] - 14.0, "slot top")
        p.rect(s, (y - r, z), (y + r, z + 8.0))
        p.cut(s, THREAD[1] + 22.0 - BAR[0], name="slot top")


PLG_FLOOR = -8.0            # the top of the film's base under the plungers: the large gears' teeth come to -4


def plungers_base(p):
    """Something for the reader's lock to stand on in the film: a plate,
    a pad under the bolt, a post at each end of each worm and one with
    a pin for each compound gear. The plungers' guides are not drawn."""
    z, y0 = plg.AXIS_Z, plg.AXIS_Y
    s = p.sketch("top", PLG_FLOOR - 4.0, "plate")
    p.rect(s, (-40.0, -72.0), (74.0, 72.0))
    f = p.extrude(s, 4.0, name="Base")
    s = p.sketch("top", PLG_FLOOR, "pad")
    p.rect(s, (plg.BOLT[0], -14.0), (plg.BOLT[1] + 6.0, 14.0))
    p.extrude(s, plg.BOLT_Z[0] - PLG_FLOOR, op="add", name="pad")
    s = p.sketch("top", PLG_FLOOR, "posts")
    for sy in (1, -1):
        for x0, x1 in ((-7.0, -2.0), (32.0, 36.0)):
            p.rect(s, (x0, sy * y0 - 4.0), (x1, sy * y0 + 4.0))
        p.rect(s, (plg.X_SMALL + plg.GEAR_W + 1.0, sy * plg.KY - 4.0), (plg.X_SMALL + plg.GEAR_W + 6.0, sy * plg.KY + 4.0))
    p.extrude(s, z + 5.0 - PLG_FLOOR, op="add", name="posts")
    for sy in (1, -1):
        s = p.sketch("right", plg.X_PINION, "pin")
        p.circle(s, (sy * plg.KY, z), 3.0)
        pin = p.extrude(s, plg.X_SMALL + plg.GEAR_W + 2.0 - plg.X_PINION, name="pin")
        p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [pin], "name": "pin on"})


def export(mcp, name, draw, out, stem):
    p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
    draw(p)
    p.export(os.path.join(out, f"{stem}.stl"))
    return p.bodies()


def main(out=None):
    out = out or os.path.join(HERE, "out", "parts")
    os.makedirs(out, exist_ok=True)
    mcp = Mcp(os.path.join(tempfile.mkdtemp(), "parts.okpart"))
    mcp.call("create_document", {"name": "film parts"})
    made = {}
    # It Takes Two, at the shut position: the bolt at +TRAVEL/2 and the
    # worms turned to match.
    shut = two.SHUT
    for stem, draw in (("two_worm_left", lambda p: two.a_worm(p, -1, two.turn_for(shut))),
                       ("two_worm_right", lambda p: two.a_worm(p, 1, two.turn_for(shut))),
                       ("two_bolt", lambda p: two.bolt(p, shut)), ("two_base", two.the_base), ("two_keeper", two.the_keeper)):
        made[stem] = export(mcp, stem, draw, out, stem)
        print(stem, made[stem])
    for rack in RACK_Y:
        made["shared_rack_" + rack] = export(mcp, rack, lambda p, r=rack: shared_rack(p, r), out, "shared_rack_" + rack)
        print(rack, made["shared_rack_" + rack])
    for name in WORMS:
        made["shared_worm_" + name] = export(mcp, name, lambda p, n=name: shared_worm(p, n), out, "shared_worm_" + name)
    made["shared_base"] = export(mcp, "base", shared_base, out, "shared_base")
    print("base", made["shared_base"])
    rest = {side: plg.train(side, 0.0) for side in plg.SIDES}
    made["plungers_bolt"] = export(mcp, "plungers bolt", lambda p: plg.bolt(p, 0.0), out, "plungers_bolt")
    for side in plg.SIDES:
        t = rest[side]
        made["plungers_worm_" + side] = export(mcp, "worm " + side, lambda p: plg.worm(p, side, t), out, "plungers_worm_" + side)
        made["plungers_gear_" + side] = export(mcp, "gear " + side, lambda p: plg.compound(p, side, t), out, "plungers_gear_" + side)
        made["plungers_plunger_" + side] = export(mcp, "plunger " + side, lambda p: plg.plunger(p, side, 0.0, t["top"]), out, "plungers_plunger_" + side)
    made["plungers_base"] = export(mcp, "plungers base", plungers_base, out, "plungers_base")
    print("plungers", [k for k in made if k.startswith("plungers")])
    mcp.close()
    info = {
        "two": {"axis": {"y": two.AXIS_Y, "z": two.AXIS_Z}, "lead": two.LEAD, "travel": two.TRAVEL, "shut": two.SHUT, "open": two.OPEN,
                "backlash": two.BACKLASH, "keeper": {"from": two.KEEPER_X, "to": two.KEEPER_X + two.KEEPER[0]},
                "bolt_tip_shut": two.BOLT[0] / 2 + two.TONGUE[0] + two.SHUT, "knob_across": KNOB[0] * (KNOB[1] + 2)},
        "shared": {"axes": {n: dict(zip("yz", worm_axis(n))) for n in WORMS}, "lead": LEAD, "pitch": PITCH, "travel": TRAVEL, "thread": THREAD,
                   "racks": {r: {"y": y, "z": RACK_Z, "bar": BAR, "zones": ZONES[r]} for r, y in RACK_Y.items()},
                   "reads": {**{n: [list(v[:2])] for n, v in WORMS.items()}, "S": [list(WORMS["S"][:2]), list(S_ALSO[:2])]},
                   "knobs_at": SHAFT_TO},
        "plungers": {"worm_axis": {"y": plg.AXIS_Y, "z": plg.AXIS_Z}, "gear_axis": {"y": plg.KY, "z": plg.AXIS_Z}, "lead": plg.LEAD,
                     "small_radius": plg.R_PIN, "ratio": plg.RATIO, "stroke": plg.STROKE, "travel": plg.TRAVEL, "floor": PLG_FLOOR - 4.0,
                     "sides": plg.SIDES, "backlash": plg.RACK_BACKLASH},
        "volumes": {k: v[0][1] for k, v in made.items()},
    }
    with open(os.path.join(out, "parts.json"), "w") as f:
        json.dump(info, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
