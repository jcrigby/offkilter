"""The last stage of a gear puzzle: one carriage, four racks, four worms.

The puzzle is to be a train of odd gears on axles that slide in and
out; what the train does in the end is this. A carriage (the bolt that
lets the door fall) has a rack at each corner, and each rack sits in a
worm. A worm drives its rack and cannot be driven by it, so:

- all four worms turning together, the same way at the same rate, carry
  the carriage along, 6.28 mm a turn;
- a worm that is not being turned holds its corner where it is, and
  the other three cannot move the carriage past it.

The worm and the racks are the kernel's own (`add_worm`): the rack is
drawn from its worm's numbers, so the two are in mesh by construction.
The script draws the worm, the carriage and the base, puts them
together shut and open, and then tries the claims on the solids
themselves: a worm and its rack in step share no material at any
angle, a worm turned alone runs into its rack, and so does a rack
pushed along a worm that is standing still.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-lock/build.py
    cargo test -p ok-render --test puzzle_lock

Writes out/puzzle_lock.okpart, worm.stl, carriage.stl, base.stl,
shut.png, open.png, above.png and puzzle_lock.json.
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

# The worm and the rack's teeth
MODULE = 2.0                # axial module: a tooth every 6.28 mm, big enough to print and to see
PITCH = math.pi * MODULE
STARTS = 1                  # one thread: the lead is the pitch, and the lead angle stays under what plastic on plastic slides at
LEAD = PITCH * STARTS
WORM_D = 16.0               # pitch diameter: eight modules
PRESSURE = 20.0             # degrees, the flanks in a section through the worm's axis
ADDENDUM = MODULE           # the thread above the pitch cylinder, and a rack tooth above its pitch plane
DEDENDUM = 1.25 * MODULE    # below, as the kernel's worm has it: the 0.5 between a tip and a root is clearance
BACKLASH = 0.4              # a rack tooth is this much thinner than the worm's space, for a printed pair
THREAD = 30.0               # the threaded length: four and three quarter turns in the rack at once
FRICTION = 0.2              # PETG on PETG, dry, at the low end of what is published: the worm holds while tan(lead angle) is under it

# The worm's shaft
JOURNAL_D = 6.0             # the shaft either side of the thread, in the cradles
SHAFT_IN = 8.0              # its length at the inner end
SHAFT_OUT = 23.5            # and the outer, through the long cradle and into the gear
GEAR = (1.5, 12, 0.3, 6.0)  # the gear on the outer end, where the train will come in: module, teeth, shift, width
END_PLAY = 0.3              # between the thread's ends and the cradles, each side

# Where things are
AXIS_Z = 14.0               # the worms' axes above the base
WORM_X = 20.0               # where a worm's thread starts, from the middle
TRAVEL = 20.0               # the carriage's travel, shut to open
FACE = 10.0                 # a rack's face width: its teeth are straight, and a worm this size falls away from them beyond it

# The carriage
BODY = (124.0, 38.0, 17.0)  # long, wide and deep, less the racks
RUN = 3.0                   # it runs on a pad this high
RACK = (50.0, 1.0)          # a rack: its length, and how far its root stands off the carriage's side
SLOT_W = 4.5                # the slot down its middle, for two M4 shoulder screws that hold it down and stop it at each end
POST_X = 25.0               # where the screws are

# The base
BASE = (164.0, 92.0, 4.0)
PAD = (150.0, 32.0)
CRADLE = (11.0, 5.0)        # a cradle: across, and how far it stands over the axis
CRADLE_FIT = 0.3            # the cradle's slot over the journal, on the diameter
PILOT = 3.3                 # the screws' holes: M4 cuts its own thread in this

PETG = ("PETG", 1.27)

R_PITCH = WORM_D / 2
R_TIP = R_PITCH + ADDENDUM
R_ROOT = R_PITCH - DEDENDUM
TAN = math.tan(math.radians(PRESSURE))
LEAD_ANGLE = math.degrees(math.atan(LEAD / (math.pi * WORM_D)))
SIDE = BODY[1] / 2                                   # the carriage's side
ROOT_Y = SIDE + RACK[1]                              # the racks' root plane
AXIS_Y = ROOT_Y + R_PITCH + DEDENDUM                 # the worms' axes, from the middle
TOOTH = ADDENDUM + DEDENDUM                          # a rack tooth's height: the worm's tip clears the rack's root by what the rack's tip clears the worm's
WORMS = [(sx, sy) for sx in (1, -1) for sy in (1, -1)]


def mesh(verts, tris, name):
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", (round(c, 4) for c in v))) for v in verts], "triangles": tris, "name": name}


def right(x):
    """The plane across the worms' axes at `x`: its x is the world's y,
    its y the world's z, its normal +x."""
    return {"type": "standard", "base": "right", "offset": x}


def worm(sx, sy, turn=0.0, rack=None):
    """The op for one worm in its place: right-handed, its axis along x
    at (sy * AXIS_Y, AXIS_Z), its thread from WORM_X outward toward sx,
    turned `turn` degrees about +x. With `rack`, the carriage's shift,
    it is the rack beside that worm: the same plane and numbers, so the
    two are in mesh when the angle is the same."""
    lo = WORM_X if sx > 0 else -WORM_X - THREAD
    op = {"type": "add_worm", "plane": right(lo), "center": {"x": sy * AXIS_Y, "y": AXIS_Z}, "module": MODULE, "starts": STARTS,
          "diameter": WORM_D, "pressure_angle": PRESSURE, "length": THREAD, "angle": turn, "name": "Worm"}
    if rack is not None:
        at = WORM_X - TRAVEL / 2 if sx > 0 else -WORM_X + TRAVEL / 2 - RACK[0]
        op["rack"] = {"start": at + rack - lo, "length": RACK[0], "face": FACE, "back": 2 * RACK[1], "backlash": BACKLASH,
                      "side": 180.0 if sy > 0 else 0.0}     # the plane's x is +y: the rack is on the carriage's side of the worm
        op["name"] = "Rack"
    return op


def along_x(points, x0, x1):
    """A prism along x on the polygon `points` in (y, z), anticlockwise
    seen from +x and every point seen from the first two's middle."""
    n = len(points)
    cy, cz = sum(p[0] for p in points) / n, sum(p[1] for p in points) / n
    verts = [(x0, y, z) for y, z in points] + [(x1, y, z) for y, z in points] + [(x0, cy, cz), (x1, cy, cz)]
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [[i, j, j + n], [i, j + n, i + n], [2 * n, j, i], [2 * n + 1, i + n, j + n]]
    return verts, tris


def turn_for(shift):
    """Degrees a right-handed worm turns about +x to carry its rack
    `shift` along +x."""
    return -360.0 * shift / LEAD


def a_worm(p, sx, sy, turn=0.0):
    """A worm with its shaft and its gear, in its place."""
    f = p.feature(worm(sx, sy, turn))
    lo, hi = WORM_X - SHAFT_IN, WORM_X + THREAD + SHAFT_OUT
    s = p.sketch("right", lo if sx > 0 else -hi, "shaft")
    p.circle(s, (sy * AXIS_Y, AXIS_Z), JOURNAL_D / 2)
    shaft = p.extrude(s, hi - lo, name="shaft")
    m, teeth, shift, width = GEAR
    end = hi - width / 2                               # the shaft stops half way into the gear
    g = p.gear(m, teeth, width, base="right", offset=sx * end if sx > 0 else sx * end - width, center=(sy * AXIS_Y, AXIS_Z),
               shift=shift, angle=turn, name="Gear")
    return p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [shaft, g], "name": "Worm and gear"})


def carriage(p, shift=0.0):
    """The carriage at `shift` from the middle of its travel."""
    long, wide, deep = BODY
    s = p.sketch("top", RUN, "carriage")
    p.rect(s, (shift - long / 2, -wide / 2), (shift + long / 2, wide / 2))
    f = p.extrude(s, deep, name="Carriage")
    s = p.sketch("top", RUN + deep, "slot")
    reach = POST_X + TRAVEL / 2
    p.slot(s, (shift - reach, 0.0), (shift + reach, 0.0), SLOT_W)
    p.cut(s, deep, direction="reverse", name="slot", through_all=True)
    for sx, sy in WORMS:
        r = p.feature(worm(sx, sy, turn_for(shift), rack=shift))
        p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [r], "name": "rack on"})


def cradles():
    """Each cradle as (x0, x1, sy): two to a worm, hard by the ends of
    its thread, the outer one as long as the shaft is to the gear."""
    outer = WORM_X + THREAD + SHAFT_OUT - GEAR[3] - 0.5
    out = []
    for sx, sy in WORMS:
        for a, b in ((WORM_X - END_PLAY - 5.7, WORM_X - END_PLAY), (WORM_X + THREAD + END_PLAY, outer)):
            out.append((min(sx * a, sx * b), max(sx * a, sx * b), sy))
    return out


def the_base(p):
    long, wide, thick = BASE
    s = p.sketch("top", -thick, "base")
    p.rect(s, (-long / 2, -wide / 2), (long / 2, wide / 2))
    f = p.extrude(s, thick, name="Base")
    s = p.sketch("top", 0.0, "pad and cradles")
    p.rect(s, (-PAD[0] / 2, -PAD[1] / 2), (PAD[0] / 2, PAD[1] / 2))
    p.extrude(s, RUN, op="add", name="pad")
    s = p.sketch("top", 0.0, "cradles")
    for x0, x1, sy in cradles():
        p.rect(s, (x0, sy * AXIS_Y - CRADLE[0] / 2), (x1, sy * AXIS_Y + CRADLE[0] / 2))
    p.extrude(s, AXIS_Z + CRADLE[1], op="add", name="cradles")
    r = (JOURNAL_D + CRADLE_FIT) / 2
    for n, (x0, x1, sy) in enumerate(cradles()):
        yc = sy * AXIS_Y
        slot = [(yc + r * math.cos(a), AXIS_Z + r * math.sin(a)) for a in [math.pi + math.pi * i / 16 for i in range(17)]]
        slot += [(yc + r, AXIS_Z + CRADLE[1] + 2.0), (yc - r, AXIS_Z + CRADLE[1] + 2.0)]
        t = p.feature(mesh(*along_x(slot, x0 - 1.0, x1 + 1.0), "slot"))
        p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [t], "name": f"cradle {n + 1}"})
    s = p.sketch("top", RUN, "screws")
    for x in (-POST_X, POST_X):
        p.point(s, (x, 0.0))
    p.hole(s, PILOT, name="screw holes")


def together(p, shift):
    the_base(p)
    carriage(p, shift)
    for sx, sy in WORMS:
        a_worm(p, sx, sy, turn_for(shift))


def shared(mcp, name, sx, sy, shift, turn):
    """The volume a worm turned `turn` and the rack of a carriage at
    `shift` have in common, from the kernel, in a tab of its own."""
    p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
    r = p.feature(worm(sx, sy, turn_for(shift), rack=shift))
    w = p.feature(worm(sx, sy, turn))
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [r], "tools": [w], "name": "shared"})
    return sum(v for _, v in p.bodies())


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_lock.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_lock"})
    tabs, volumes = {}, {}

    def studio(name):
        if not tabs:
            mcp.call("apply", {"ops": [{"type": "rename_tab", "tab": 1, "name": name}]})
            p = Part(mcp, 1, name)
        else:
            p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": name}), name)
        tabs[name] = p.tab
        return p

    p = studio("worm")
    a_worm(p, 1, 1)
    volumes["worm"] = p.bodies()[0][1]
    p.export(os.path.join(OUT, "worm.stl"))

    p = studio("carriage")
    carriage(p)
    volumes["carriage"] = p.bodies()[0][1]
    p.export(os.path.join(OUT, "carriage.stl"))

    p = studio("base")
    the_base(p)
    volumes["base"] = p.bodies()[0][1]
    p.export(os.path.join(OUT, "base.stl"))

    for name, shift in (("shut", -TRAVEL / 2), ("open", TRAVEL / 2)):
        p = studio(name)
        together(p, shift)
        p.screenshot(os.path.join(OUT, name + ".png"))
        if name == "shut":
            p.screenshot(os.path.join(OUT, "above.png"), view="top")
        print(name, [(n, round(v)) for n, v in p.bodies()])

    # The claims, tried on the solids: one of each in the document for
    # the test to try again, the rest in a document that is thrown away.
    scratch = Mcp(os.path.join(tempfile.mkdtemp(), "scratch.okpart"))
    scratch.call("create_document", {"name": "scratch"})
    checks = {"in_step": [], "worm_alone": [], "rack_alone": []}
    where = lambda n: mcp if n == 0 else scratch
    for sx, sy in WORMS:
        for n, shift in enumerate((-3.3, -TRAVEL / 2, 0.0, 1.9, TRAVEL / 2)):
            v = shared(where(n), "in step", sx, sy, shift, turn_for(shift))
            checks["in_step"].append({"worm": [sx, sy], "shift": shift, "turn": turn_for(shift), "shared": v, "kept": n == 0})
    for n, degrees in enumerate((90.0, 30.0, 180.0)):
        v = shared(where(n), "worm alone", 1, 1, 0.0, degrees)
        checks["worm_alone"].append({"turn": degrees, "shared": v, "kept": n == 0})
    for n, shift in enumerate((1.5, 0.5, PITCH / 2)):
        v = shared(where(n), "rack alone", 1, 1, shift, 0.0)
        checks["rack_alone"].append({"shift": shift, "shared": v, "kept": n == 0})
    scratch.close()
    for k, rows in checks.items():
        print(k, [round(r["shared"], 2) for r in rows])

    density = PETG[1] / 1000.0
    numbers = {
        "worm": {"module": MODULE, "pitch": PITCH, "starts": STARTS, "lead": LEAD, "pitch_diameter": WORM_D, "tip_diameter": 2 * R_TIP,
                 "root_diameter": 2 * R_ROOT, "pressure_angle": PRESSURE, "lead_angle": LEAD_ANGLE, "hand": "right", "thread": THREAD,
                 "journal": JOURNAL_D, "gear": {"module": GEAR[0], "teeth": GEAR[1], "shift": GEAR[2], "width": GEAR[3]},
                 "axis": {"y": AXIS_Y, "z": AXIS_Z}, "starts_at": WORM_X, "places": WORMS},
        "holds": {"friction": FRICTION, "friction_angle": math.degrees(math.atan(FRICTION)), "lead_angle": LEAD_ANGLE},
        "rack": {"teeth": int(RACK[0] // PITCH), "length": RACK[0], "face": FACE, "tooth": TOOTH, "backlash": BACKLASH, "lean": LEAD_ANGLE, "root_y": ROOT_Y},
        "carriage": {"body": BODY, "travel": TRAVEL, "per_turn": LEAD, "turns": TRAVEL / LEAD, "slot": SLOT_W, "runs_at": RUN},
        "base": {"size": BASE, "pad": PAD, "cradles": len(cradles()), "pilot": PILOT, "screws_at": POST_X},
        "tabs": tabs,
        "volumes": volumes,
        "material": PETG[0],
        "weights": {k: v * density for k, v in volumes.items()},
        "checks": checks,
    }
    with open(os.path.join(OUT, "puzzle_lock.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print({k: round(v * density, 1) for k, v in volumes.items()})
    mcp.close()


if __name__ == "__main__":
    main()
