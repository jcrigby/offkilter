"""It Takes Two: a bolt that two knobs must draw together.

A bolt with one rack down its side, and two worms on that rack, each
with a knob at an opposite end of the puzzle. A worm drives the rack
and cannot be driven by it, so whichever knob is left alone holds the
bolt: one knob on its own gets the backlash and no more. Two hands,
or two people, turning together at the same rate draw the bolt out of
the keeper; so, slowly, does one hand going from knob to knob a
backlash at a time.

The worms are on one shaft line and the same hand, so the two knobs
turn the same way about that line: seen from its own end, one knob
goes clockwise and the other anticlockwise.

The script draws the parts, puts them together shut and open, and
tries the claim on the solids: both worms in step with the bolt share
nothing with its rack, and with one worm turned and the bolt carried
by it, the other worm is in the way.

    cargo build --release -p ok-mcp
    python3 examples/it-takes-two/build.py
    cargo test -p ok-render --test it_takes_two

Writes out/it_takes_two.okpart, worm.stl, bolt.stl, base.stl,
keeper.stl, shut.png, open.png, above.png and it_takes_two.json.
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

# The worms and the rack (the puzzle lock's, which see)
MODULE = 2.0                # axial module: a thread every 6.28 mm
PITCH = math.pi * MODULE
LEAD = PITCH                # one start
WORM_D = 16.0               # pitch diameter
PRESSURE = 20.0
DEDENDUM = 1.25 * MODULE    # as the kernel's worm has it
BACKLASH = 0.4              # a rack tooth thinner than the worm's space by this, for a printed pair
THREAD = 26.0               # a worm's threaded length: four turns in the rack
FACE = 10.0                 # the rack's face width
FRICTION = 0.2              # PETG on PETG, dry, the low end of what is published

# A worm's shaft and its knob
JOURNAL_D = 6.0
SHAFT_IN = 8.0              # the shaft at the inner end of the thread
SHAFT_OUT = 30.0            # and at the outer, through the long cradle to the knob's far face
KNOB = (1.5, 17, 8.0)       # the knob is a gear, for the grip: module, teeth, width. 28.5 mm across
END_PLAY = 0.3              # between the thread's ends and the cradles

# Where things are
AXIS_Z = 16.0               # the worms' axis above the base: the knobs clear it by 1.75
WORM_X = 20.0               # where each worm's thread starts, from the middle
TRAVEL = 16.0               # the bolt's travel, shut to open: two and a half turns of both knobs

# The bolt
BOLT = (116.0, 16.0, 20.0)  # long, wide and deep, less the rack and the tongue
RUN = 3.0                   # it runs on a pad this high
RACK_OFF = 1.0              # the rack's roots stand this far off the bolt's side
TONGUE = (24.0, 6.0)        # the tongue that goes through the keeper: long and wide, down the side away from the worms
SLOT_W = 4.5                # the slot down the bolt, for two M4 shoulder screws that hold it down and stop it
POST_X = 30.0               # where the screws are

# The base and the keeper
BASE = ((-82.0, 100.0), (-24.0, 38.0), 4.0)   # x from and to, y from and to, thickness
PAD = ((-62.0, 96.0), (-10.0, 10.0))
CRADLE = (11.0, 5.0)        # a cradle: across, and how far it stands over the axis
CRADLE_FIT = 0.3
PILOT = 3.3                 # M4 cuts its own thread in this
KEEPER = (4.0, 0.4)         # the keeper's plate: thick, and the room round the tongue in its hole
KEEPER_X = 80.0             # where the plate starts: the tongue is through it by 6 shut and short of it by 6 open

PETG = ("PETG", 1.27)

R_PITCH = WORM_D / 2
LEAD_ANGLE = math.degrees(math.atan(LEAD / (math.pi * WORM_D)))
SIDE = BOLT[1] / 2
ROOT_Y = SIDE + RACK_OFF
AXIS_Y = ROOT_Y + R_PITCH + DEDENDUM
RACK = (-WORM_X - THREAD - TRAVEL / 2, 2 * (WORM_X + THREAD) + TRAVEL)   # where the rack starts on the bolt and how long it is: under both worms at both ends of the travel
SHUT, OPEN = TRAVEL / 2, -TRAVEL / 2                 # the bolt's shift: it draws back along -x
WORMS = (-1, 1)             # the knob's end of each: one at each end of the puzzle


def mesh(verts, tris, name):
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", (round(c, 4) for c in v))) for v in verts], "triangles": tris, "name": name}


def right(x):
    """The plane across the worms' axis at `x`: its x is the world's y,
    its y the world's z, its normal +x."""
    return {"type": "standard", "base": "right", "offset": x}


def turn_for(shift):
    """Degrees a right-handed worm turns about +x to carry the rack
    `shift` along +x."""
    return -360.0 * shift / LEAD


def thread(sx, turn):
    """The op for one worm's thread: from WORM_X outward toward sx,
    turned `turn` from where it is in mesh with a bolt at no shift. All
    angles are given at the plane x = 0, where the rack is drawn from,
    and carried along the axis to the worm's own plane."""
    lo = WORM_X if sx > 0 else -WORM_X - THREAD
    return {"type": "add_worm", "plane": right(lo), "center": {"x": AXIS_Y, "y": AXIS_Z}, "module": MODULE, "diameter": WORM_D,
            "pressure_angle": PRESSURE, "length": THREAD, "angle": turn + 360.0 * lo / LEAD, "name": "Worm"}


def rack(shift):
    """The op for the bolt's rack at `shift`: the rack of a worm drawn
    from x = 0, moved along with the bolt."""
    return {"type": "add_worm", "plane": right(0.0), "center": {"x": AXIS_Y, "y": AXIS_Z}, "module": MODULE, "diameter": WORM_D,
            "pressure_angle": PRESSURE, "length": THREAD, "angle": turn_for(shift), "name": "Rack",
            "rack": {"start": RACK[0] + shift, "length": RACK[1], "face": FACE, "back": 2 * RACK_OFF, "backlash": BACKLASH, "side": 180.0}}


def a_worm(p, sx, turn=0.0):
    """A worm with its shaft and its knob."""
    f = p.feature(thread(sx, turn))
    lo, hi = WORM_X - SHAFT_IN, WORM_X + THREAD + SHAFT_OUT
    s = p.sketch("right", lo if sx > 0 else -hi, "shaft")
    p.circle(s, (AXIS_Y, AXIS_Z), JOURNAL_D / 2)
    shaft = p.extrude(s, hi - lo - 1.0 if sx > 0 else hi - lo, name="shaft")
    if sx < 0:                                         # the shaft stops a millimetre inside the knob's far face, at either end
        s = p.sketch("right", -hi, "shaft end")
        p.circle(s, (AXIS_Y, AXIS_Z), JOURNAL_D / 2 + 1.0)
        p.cut(s, 1.0, name="shaft end")
    m, teeth, width = KNOB
    g = p.gear(m, teeth, width, base="right", offset=hi - width if sx > 0 else -hi, center=(AXIS_Y, AXIS_Z), angle=turn, name="Knob")
    return p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [shaft, g], "name": "Worm and knob"})


def bolt(p, shift=0.0):
    long, wide, deep = BOLT
    s = p.sketch("top", RUN, "bolt")
    a, b, c = shift - long / 2, shift + long / 2, shift + long / 2 + TONGUE[0]
    p.polygon(s, [(a, -wide / 2), (c, -wide / 2), (c, -wide / 2 + TONGUE[1]), (b, -wide / 2 + TONGUE[1]), (b, wide / 2), (a, wide / 2)])
    f = p.extrude(s, deep, name="Bolt")                # body and tongue in one outline: an added tongue would join the pad it rests on
    s = p.sketch("top", RUN + deep, "slot")
    reach = POST_X + TRAVEL / 2
    p.slot(s, (shift - reach, 0.0), (shift + reach, 0.0), SLOT_W)
    p.cut(s, deep, direction="reverse", name="slot", through_all=True)
    r = p.feature(rack(shift))
    p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [r], "name": "rack on"})


def cradles():
    """Each cradle as (x0, x1): two to a worm, hard by the ends of its
    thread, the outer one out to the knob."""
    outer = WORM_X + THREAD + SHAFT_OUT - KNOB[2] - 1.0
    out = []
    for sx in WORMS:
        for a, b in ((WORM_X - END_PLAY - 5.7, WORM_X - END_PLAY), (WORM_X + THREAD + END_PLAY, outer)):
            out.append((min(sx * a, sx * b), max(sx * a, sx * b)))
    return out


def along_x(points, x0, x1):
    """A prism along x on the polygon `points` in (y, z), anticlockwise
    seen from +x and every point seen from their middle."""
    n = len(points)
    cy, cz = sum(q[0] for q in points) / n, sum(q[1] for q in points) / n
    verts = [(x0, y, z) for y, z in points] + [(x1, y, z) for y, z in points] + [(x0, cy, cz), (x1, cy, cz)]
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [[i, j, j + n], [i, j + n, i + n], [2 * n, j, i], [2 * n + 1, i + n, j + n]]
    return verts, tris


def keeper_hole():
    """The hole the tongue goes through, in (y, z): low and high corners."""
    fit = KEEPER[1]
    return (-SIDE - fit, RUN - fit), (-SIDE + TONGUE[1] + fit, RUN + BOLT[2] + fit)


def the_base(p):
    (x0, x1), (y0, y1), thick = BASE
    s = p.sketch("top", -thick, "base")
    p.rect(s, (x0, y0), (x1, y1))
    f = p.extrude(s, thick, name="Base")
    s = p.sketch("top", 0.0, "pad")
    p.rect(s, (PAD[0][0], PAD[1][0]), (PAD[0][1], PAD[1][1]))
    p.extrude(s, RUN, op="add", name="pad")
    s = p.sketch("top", 0.0, "cradles")
    for a, b in cradles():
        p.rect(s, (a, AXIS_Y - CRADLE[0] / 2), (b, AXIS_Y + CRADLE[0] / 2))
    p.extrude(s, AXIS_Z + CRADLE[1], op="add", name="cradles")
    r = (JOURNAL_D + CRADLE_FIT) / 2
    for n, (a, b) in enumerate(cradles()):
        slot = [(AXIS_Y + r * math.cos(t), AXIS_Z + r * math.sin(t)) for t in [math.pi + math.pi * i / 16 for i in range(17)]]
        slot += [(AXIS_Y + r, AXIS_Z + CRADLE[1] + 2.0), (AXIS_Y - r, AXIS_Z + CRADLE[1] + 2.0)]
        t = p.feature(mesh(*along_x(slot, a - 1.0, b + 1.0), "slot"))
        p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [t], "name": f"cradle {n + 1}"})
    s = p.sketch("top", RUN, "screws")
    for x in (-POST_X, POST_X):
        p.point(s, (x, 0.0))
    p.hole(s, PILOT, name="screw holes")


def the_keeper(p):
    """What the bolt locks: a plate with a hole for the tongue, standing
    in for the staple on a lid or a drawer's front. It lifts off the
    base when the tongue is out of it."""
    (ya, za), (yb, zb) = keeper_hole()
    wall = 5.0
    s = p.sketch("top", RUN, "keeper")
    p.rect(s, (KEEPER_X, ya - wall), (KEEPER_X + KEEPER[0], yb + wall))
    f = p.extrude(s, zb + wall - RUN, name="Keeper")
    hole = [(ya, za - 5.0), (yb, za - 5.0), (yb, zb), (ya, zb)]     # open below: the plate lifts straight up off the pad
    t = p.feature(mesh(*along_x(hole, KEEPER_X - 1.0, KEEPER_X + KEEPER[0] + 1.0), "hole"))
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [t], "name": "hole"})


def together(p, shift):
    the_base(p)
    bolt(p, shift)
    for sx in WORMS:
        a_worm(p, sx, turn_for(shift))
    the_keeper(p)


def shared(mcp, name, sx, shift, turn):
    """The volume one worm turned `turn` (from mesh at no shift) and the
    rack of a bolt at `shift` have in common, in a tab of its own."""
    p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
    r = p.feature(rack(shift))
    w = p.feature(thread(sx, turn))
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [r], "tools": [w], "name": "shared"})
    return sum(v for _, v in p.bodies())


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "it_takes_two.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "it_takes_two"})
    tabs, volumes = {}, {}

    def studio(name):
        if not tabs:
            mcp.call("apply", {"ops": [{"type": "rename_tab", "tab": 1, "name": name}]})
            p = Part(mcp, 1, name)
        else:
            p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
        tabs[name] = p.tab
        return p

    for name, draw in (("worm", lambda p: a_worm(p, 1)), ("bolt", bolt), ("base", the_base), ("keeper", the_keeper)):
        p = studio(name)
        draw(p)
        volumes[name] = p.bodies()[0][1]
        p.export(os.path.join(OUT, name + ".stl"))

    for name, shift in (("shut", SHUT), ("open", OPEN)):
        p = studio(name)
        together(p, shift)
        p.screenshot(os.path.join(OUT, name + ".png"))
        if name == "shut":
            p.screenshot(os.path.join(OUT, "above.png"), view="top")
        print(name, [(n, round(v)) for n, v in p.bodies()])

    # The claim, tried on the solids: the first of each kind in the
    # document for the test to try again, the rest in one thrown away.
    scratch = Mcp(os.path.join(tempfile.mkdtemp(), "scratch.okpart"))
    scratch.call("create_document", {"name": "scratch"})
    checks = {"both": [], "one": []}
    for n, shift in enumerate((SHUT, 3.1, 0.0, -2.2, OPEN)):
        for sx in WORMS:
            v = shared(mcp if n == 0 else scratch, "both", sx, shift, turn_for(shift))
            checks["both"].append({"worm": sx, "shift": shift, "shared": v, "kept": n == 0})
    for n, moved in enumerate((1.5, 0.5, PITCH / 2)):
        # One knob turned far enough to carry the bolt `moved`; the other left where it was.
        for turned in WORMS:
            other = -turned
            ok = shared(mcp if n == 0 else scratch, "one, the turned worm", turned, moved, turn_for(moved))
            v = shared(mcp if n == 0 else scratch, "one, the other worm", other, moved, 0.0)
            checks["one"].append({"turned": turned, "moved": moved, "turned_shares": ok, "other_shares": v, "kept": n == 0})
    scratch.close()
    print("both", [round(r["shared"], 2) for r in checks["both"]])
    print("one", [(round(r["turned_shares"], 2), round(r["other_shares"], 1)) for r in checks["one"]])

    density = PETG[1] / 1000.0
    (ya, za), (yb, zb) = keeper_hole()
    numbers = {
        "worm": {"module": MODULE, "pitch": PITCH, "lead": LEAD, "pitch_diameter": WORM_D, "pressure_angle": PRESSURE, "lead_angle": LEAD_ANGLE,
                 "hand": "right", "thread": THREAD, "journal": JOURNAL_D, "axis": {"y": AXIS_Y, "z": AXIS_Z}, "starts_at": WORM_X,
                 "knob": {"module": KNOB[0], "teeth": KNOB[1], "width": KNOB[2], "across": KNOB[0] * (KNOB[1] + 2)}},
        "holds": {"friction": FRICTION, "friction_angle": math.degrees(math.atan(FRICTION)), "lead_angle": LEAD_ANGLE, "free_play": BACKLASH},
        "rack": {"length": RACK[1], "face": FACE, "backlash": BACKLASH, "tip_y": ROOT_Y + 2.25 * MODULE},
        "bolt": {"body": BOLT, "tongue": TONGUE, "travel": TRAVEL, "per_turn": LEAD, "turns": TRAVEL / LEAD, "runs_at": RUN,
                 "tip_shut": BOLT[0] / 2 + TONGUE[0] + SHUT, "tip_open": BOLT[0] / 2 + TONGUE[0] + OPEN},
        "keeper": {"from": KEEPER_X, "to": KEEPER_X + KEEPER[0], "hole": [[ya, za], [yb, zb]]},
        "tabs": tabs,
        "volumes": volumes,
        "material": PETG[0],
        "weights": {k: v * density for k, v in volumes.items()},
        "checks": checks,
    }
    with open(os.path.join(OUT, "it_takes_two.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print({k: round(v * density, 1) for k, v in volumes.items()})
    mcp.close()


if __name__ == "__main__":
    main()
