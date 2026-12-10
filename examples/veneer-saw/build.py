"""A foot-powered veneer saw: a Japanese pull saw blade stretched in a
wooden sash that slides up and down between two posts, pulled down by a
treadle and lifted back by a bungee, the way the spring pole lathe on
The Woodwright's Shop turns its work. The teeth point down, so the leg
makes the cutting stroke and the spring only lifts the blade; the blade
is in tension both ways and is never pushed. A board up to 4 in wide
stands on edge on the table against a fence and is fed into the teeth;
what comes off between the blade and the fence is a 1/16 in veneer.

    cargo build --release -p ok-mcp
    python3 examples/veneer-saw/build.py        # the document, pictures and numbers
    cargo test -p ok-render --test veneer_saw   # what CI runs

Writes out/veneer_saw.okpart, out/veneer_saw.json (the numbers the test
reads) and the PNGs the README shows.

Inches throughout, the document in millimetres. Frame: x across the
machine (the blade's plate is x = 0, the fence on +x), y the way the
board is fed (the teeth are at y = 0 and face the operator at -y), z up
from the floor.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import IDENTITY, Mcp, Part, apply, cylinder, full, mate_parameters, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# The work.
BOARD_W = 4.0               # the widest board, on edge: the owner's limit today
BOARD_T = 1.0               # the board drawn in the pictures
BOARD_Y = (-10.0, 6.0)      # where it is drawn: 6 in into the cut
VENEER = 1.0 / 16           # the slice between the blade and the fence
# The blade: a 300 mm replaceable rip blade (kataba, or a ryoba's rip edge). GUESSES until one is bought.
TEETH = 300.0 / IN          # the toothed length
BLADE_T = 0.5 / IN          # the plate
KERF = 0.6 / IN             # the set teeth: what the cut removes
BLADE_W = 2.4               # the plate, teeth to back
# The stroke.
STROKE = 5.5                # the sash's travel; more than BOARD_W, so every tooth leaves the wood each stroke, and short enough to spare the top clamp 1-1/4 in of teeth
TABLE_Z = 36.0              # the table's top: a bench height, with room under it for the knee
TABLE_T = 0.75              # 3/4 plywood
# The sash: 1 x 1 hardwood stiles with horns that stay in the guides, two rails, the blade between them.
OPEN_W = 6.0                # between the stiles: 3 in of board each side of the blade
STILE = 1.0                 # square
RAIL_H = 1.5                # each rail, tall
HORN = 4.0                  # the stiles run on past each rail
SASH_Y = (0.7, 1.7)         # the frame, front to back: the blade stands 0.7 proud at the teeth
RAIL_GAP = (0.75, 1.5)      # at the ends of the stroke: bottom rail under the table, top rail over the board
BOLT_D = 9.0 / 32           # the hole for a 1/4 in eye bolt: the blade's tension in the top rail, the bungee's hook in the beam
# The frame: construction 2x4s, 1.5 x 3.5.
TWO, FOUR = 1.5, 3.5
SLIDE = 1.0 / 16            # between a stile and its post, and each keeper strip
POST_TOP = 72.0             # the posts' tops; the beam lies on them
STRIP = 0.75                # the keeper strips that make the guides, square
STOP_X = (1.0, 2.5)         # the two stop blocks under the table, each side of the blade: offcuts of the strips
GUIDE_L = 6.0               # each guide, long: the lower pair under the table, the upper above the board
TABLE_X, TABLE_Y = 10.0, (-14.0, 14.0)   # the table, each way from the blade, and front to back
FENCE_H, FENCE_T, FENCE_FOOT = 4.5, 0.75, 3.0   # the fence: taller than the board, with a foot to clamp
FENCE_Y = (-14.0, 0.4)      # it ends just past the teeth, in front of the sash
SLEEPER = 12.0              # the two cross sleepers, each way: what keeps a 6 ft machine 11 in wide from tipping
RAIL_Y = (-14.0, 35.0)      # the two floor rails, front to back
# The treadle: a 1x6 hinged at the back on a 1/2 in rod through the floor rails, as a pole lathe's is.
TREADLE_W, TREADLE_T = 5.5, 0.75
HINGE_Y = 30.0              # the rod: far back, so the foot's travel is not much more than the blade's
ROD_D = 0.5
ROD_HOLE = 17.0 / 32
FOOT_Y = -9.0               # where the foot presses
TREADLE_FRONT = -12.0       # its end, which lands on the front sleeper: the bottom of the stroke
BLOCK = 1.5                 # the hinge block glued on the treadle's back end, square
CORD_D = 0.3                # the rope and the bungee, as drawn
MATERIALS = {"pine": ("construction pine", 0.5), "maple": ("hard maple", 0.7), "ply": ("3/4 plywood", 0.6),
             "steel": ("steel", 7.85), "cord": ("cord", 1.1)}

# Derived. The sash is drawn at the bottom of its stroke.
SASH_OPEN = RAIL_GAP[0] + TABLE_T + BOARD_W + STROKE + RAIL_GAP[1]      # between the rails: 12.5 in
SASH_Z = TABLE_Z - TABLE_T - RAIL_GAP[0] - STROKE                        # the bottom rail's top, sash down
STOP_Z = TABLE_Z - TABLE_T - RAIL_GAP[0]                                 # the stops' undersides: the bottom rail's top, sash up
TEETH_Z = SASH_Z + (SASH_OPEN - TEETH) / 2                               # the lowest tooth, sash down
SASH_YC = (SASH_Y[0] + SASH_Y[1]) / 2
POST_X = OPEN_W / 2 + STILE + SLIDE                                      # a post's inner face
POST_Y = (SASH_YC - FOUR / 2, SASH_YC + FOUR / 2)
BASE_Z = TWO                                                             # the sleepers' tops
RAIL_Z = (BASE_Z, BASE_Z + FOUR)                                         # the floor rails, on edge on the sleepers
TREADLE_Z = BASE_Z                                                       # its underside, down: lying on the front sleeper
HINGE_Z = TREADLE_Z + TREADLE_T + BLOCK / 2
ROPE_ARM = HINGE_Y - SASH_YC                                             # hinge to rope
FOOT_ARM = HINGE_Y - FOOT_Y                                              # hinge to foot


def treadle_angle():
    """How far the treadle swings to lift the rope's knot by STROKE,
    degrees: the knot is on the treadle's top, BLOCK / 2 below the rod."""
    lo, hi = 0.0, math.radians(30.0)
    for _ in range(60):
        t = (lo + hi) / 2
        rise = -BLOCK / 2 * math.cos(t) + ROPE_ARM * math.sin(t) + BLOCK / 2
        lo, hi = (t, hi) if rise < STROKE else (lo, t)
    return math.degrees(lo)


SWING = treadle_angle()
FOOT_TRAVEL = FOOT_ARM * math.sin(math.radians(SWING)) - BLOCK / 2 * (math.cos(math.radians(SWING)) - 1.0)


def mm(*v):
    return tuple(c * IN for c in v)


def box(p, name, x, y, z, op="new", material=None):
    """A block, inches; named and given its material when it is a new body."""
    s = p.sketch("top", z[0] * IN, name)
    p.rect(s, mm(x[0], y[0]), mm(x[1], y[1]))
    f = p.extrude(s, (z[1] - z[0]) * IN, op=op, name=name)
    if op == "new":
        ops = [{"type": "rename_part", "source": f, "name": name}]
        if material:
            ops.append({"type": "set_part_material", "source": f, "material": dict(zip(("name", "density"), MATERIALS[material]))})
        p.apply(*ops)
    return f


def drill_z(p, name, x, y, z_top, depth, d):
    """A hole straight down from z_top, inches."""
    s = p.sketch("top", z_top * IN, name)
    p.point(s, mm(x, y))
    p.hole(s, d * IN, depth=depth * IN, name=name)


def drill_x(p, name, x0, x1, y, z, d):
    """A hole along x through everything on the line, inches."""
    s = p.sketch("right", (x0 - 0.5) * IN, name)
    p.point(s, mm(y, z))
    p.hole(s, d * IN, depth=(x1 - x0 + 1.0) * IN, direction="normal", name=name)


def rod_x(p, name, x0, x1, y, z, d, material):
    s = p.sketch("right", x0 * IN, name)
    p.circle(s, mm(y, z), d / 2 * IN)
    f = p.extrude(s, (x1 - x0) * IN, name=name)
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": dict(zip(("name", "density"), MATERIALS[material]))})


def cord_z(p, name, y, z0, z1):
    s = p.sketch("top", z0 * IN, name)
    p.circle(s, mm(0.0, y), CORD_D / 2 * IN)
    f = p.extrude(s, (z1 - z0) * IN, name=name)
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": dict(zip(("name", "density"), MATERIALS["cord"]))})


# -- the parts ----------------------------------------------------------

def floor_rails(p):
    """Two 2x4s on edge, front to back, drilled for the treadle's rod."""
    for side, sx in (("left", -1), ("right", 1)):
        x = sorted((sx * POST_X, sx * (POST_X + TWO)))
        box(p, f"floor rail, {side}", x, RAIL_Y, RAIL_Z, material="pine")
    drill_x(p, "rod holes", -(POST_X + TWO), POST_X + TWO, HINGE_Y, HINGE_Z, ROD_HOLE)


def sleepers(p):
    """Two 2x4s flat across the floor: the front one is also where the treadle lands."""
    box(p, "sleeper, front", (-SLEEPER, SLEEPER), (RAIL_Y[0], RAIL_Y[0] + FOUR), (0.0, BASE_Z), material="pine")
    box(p, "sleeper, back", (-SLEEPER, SLEEPER), (RAIL_Y[1] - FOUR, RAIL_Y[1]), (0.0, BASE_Z), material="pine")


def hinge_rod(p):
    rod_x(p, "hinge rod", -(POST_X + TWO + 0.5), POST_X + TWO + 0.5, HINGE_Y, HINGE_Z, ROD_D, "steel")


def posts(p):
    """The two posts standing on the floor rails, with the keeper strips
    that make the sash's four guides: a stile runs against the post's
    inner face between a strip in front and a strip behind."""
    for side, sx in (("left", -1), ("right", 1)):
        x = sorted((sx * POST_X, sx * (POST_X + TWO)))
        box(p, f"post, {side}", x, POST_Y, (RAIL_Z[1], POST_TOP), material="pine")
        xs = sorted((sx * (POST_X - STRIP), sx * POST_X))
        for level, z0 in (("lower", TABLE_Z - TABLE_T - 0.25 - GUIDE_L), ("upper", TABLE_Z + BOARD_W + 1.0)):
            box(p, f"guide strip, {side} {level} front", xs, (SASH_Y[0] - SLIDE - STRIP, SASH_Y[0] - SLIDE), (z0, z0 + GUIDE_L), material="maple")
            box(p, f"guide strip, {side} {level} back", xs, (SASH_Y[1] + SLIDE, SASH_Y[1] + SLIDE + STRIP), (z0, z0 + GUIDE_L), material="maple")


def beam(p):
    """A 2x4 flat across the posts' tops, drilled for the bungee's eye bolt."""
    box(p, "top beam", (-(POST_X + TWO), POST_X + TWO), POST_Y, (POST_TOP, POST_TOP + TWO), material="pine")
    drill_z(p, "bungee eye", 0.0, SASH_YC, POST_TOP + TWO, TWO + 0.5, BOLT_D)


def table_frame(p):
    """An apron bolted to each post's outer face and a leg under its front end, standing on the front sleeper."""
    z = (TABLE_Z - TABLE_T - FOUR, TABLE_Z - TABLE_T)
    for side, sx in (("left", -1), ("right", 1)):
        x = sorted((sx * (POST_X + TWO), sx * (POST_X + 2 * TWO)))
        box(p, f"apron, {side}", x, TABLE_Y, z, material="pine")
        box(p, f"front leg, {side}", x, (TABLE_Y[0], TABLE_Y[0] + FOUR), (BASE_Z, z[0]), material="pine")


def table(p):
    """3/4 plywood with an opening each side for a stile and its post, and a slot for the blade.
    Under it, a block each side of the blade that the bottom rail meets: the top of the stroke."""
    box(p, "table", (-TABLE_X, TABLE_X), TABLE_Y, (TABLE_Z - TABLE_T, TABLE_Z), material="ply")
    s = p.sketch("top", TABLE_Z * IN, "openings")
    for sx in (-1, 1):
        x = sorted((sx * (OPEN_W / 2 - 0.1), sx * (POST_X + TWO + 0.1)))
        p.rect(s, mm(x[0], POST_Y[0] - 0.1), mm(x[1], POST_Y[1] + 0.1))
    p.rect(s, mm(-0.06, -0.25), mm(0.06, BLADE_W + 0.15))
    p.cut(s, TABLE_T * IN, direction="reverse", name="openings")
    for side, sx in (("left", -1), ("right", 1)):
        x = sorted((sx * STOP_X[0], sx * STOP_X[1]))
        box(p, f"stop, {side}", x, (SASH_YC - STRIP / 2, SASH_YC + STRIP / 2), (STOP_Z, TABLE_Z - TABLE_T), material="maple")


def fence(p):
    """An L of plywood clamped to the table: its face is the veneer's thickness from the teeth."""
    x0 = KERF / 2 + VENEER
    box(p, "fence", (x0, x0 + FENCE_T), FENCE_Y, (TABLE_Z, TABLE_Z + FENCE_H), material="ply")
    box(p, "fence foot", (x0 + FENCE_T, x0 + FENCE_T + FENCE_FOOT), FENCE_Y, (TABLE_Z, TABLE_Z + FENCE_T), op="add")


def sash(p):
    """Two stiles and two rails as one glued frame, slotted for the blade's
    ends and drilled down through the top rail for the tension bolt."""
    lo, hi = SASH_Z, SASH_Z + SASH_OPEN
    box(p, "sash", (-OPEN_W / 2 - STILE, -OPEN_W / 2), SASH_Y, (lo - RAIL_H - HORN, hi + RAIL_H + HORN), material="maple")
    box(p, "stile, right", (OPEN_W / 2, OPEN_W / 2 + STILE), SASH_Y, (lo - RAIL_H - HORN, hi + RAIL_H + HORN), op="add")
    box(p, "rail, bottom", (-OPEN_W / 2, OPEN_W / 2), SASH_Y, (lo - RAIL_H, lo), op="add")
    box(p, "rail, top", (-OPEN_W / 2, OPEN_W / 2), SASH_Y, (hi, hi + RAIL_H), op="add")
    for name, z in (("slot, bottom", lo - RAIL_H / 2), ("slot, top", hi)):
        s = p.sketch("top", z * IN, name)
        p.rect(s, mm(-0.03, SASH_Y[0] - 0.1), mm(0.03, SASH_Y[1] + 0.1))
        p.cut(s, RAIL_H / 2 * IN, name=name)
    drill_z(p, "tension bolt", 0.0, SASH_YC, hi + RAIL_H, RAIL_H / 2, BOLT_D)


def blade(p):
    """The plate, its ends in the rails' slots; the teeth are its y = 0 edge."""
    box(p, "blade", (-BLADE_T / 2, BLADE_T / 2), (0.0, BLADE_W), (SASH_Z - RAIL_H / 2 + 0.05, SASH_Z + SASH_OPEN + RAIL_H / 2 - 0.05), material="steel")


def treadle(p):
    """A 1x6 with a block glued on its back end, drilled across for the rod. Drawn down, on the front sleeper."""
    box(p, "treadle", (-TREADLE_W / 2, TREADLE_W / 2), (TREADLE_FRONT, HINGE_Y + BLOCK / 2), (TREADLE_Z, TREADLE_Z + TREADLE_T), material="pine")
    box(p, "hinge block", (-TREADLE_W / 2, TREADLE_W / 2), (HINGE_Y - BLOCK / 2, HINGE_Y + BLOCK / 2),
        (TREADLE_Z + TREADLE_T, TREADLE_Z + TREADLE_T + BLOCK), op="add")
    drill_x(p, "rod hole", -TREADLE_W / 2, TREADLE_W / 2, HINGE_Y, HINGE_Z, ROD_HOLE)


def work(p):
    """A board on edge against the fence, 6 in into the cut: the kerf behind the teeth, the veneer on the fence's side."""
    x1 = KERF / 2 + VENEER
    box(p, "board", (x1 - BOARD_T, x1), BOARD_Y, (TABLE_Z, TABLE_Z + BOARD_W), material="maple")
    s = p.sketch("top", TABLE_Z * IN, "kerf")
    p.rect(s, mm(-KERF / 2, 0.0), mm(KERF / 2, BOARD_Y[1] + 0.1))
    p.cut(s, BOARD_W * IN, name="kerf")


def cords(lift):
    """The bungee from the beam's eye to the top rail and the rope from
    the bottom rail to the treadle, drawn straight for the sash `lift`
    above the bottom of its stroke. They stretch, so each pose has its own."""
    def build(p):
        cord_z(p, "bungee", SASH_YC, SASH_Z + SASH_OPEN + RAIL_H + lift, POST_TOP)
        cord_z(p, "rope", SASH_YC, TREADLE_Z + TREADLE_T + lift, SASH_Z - RAIL_H + lift)
    return build


FIXED = [("floor rails", floor_rails), ("sleepers", sleepers), ("hinge rod", hinge_rod), ("posts", posts), ("top beam", beam),
         ("table frame", table_frame), ("table", table), ("fence", fence), ("work", work)]
MOVING = [("sash", sash), ("blade", blade), ("treadle", treadle)]
CORDS = [("cords, down", cords(0.0)), ("cords, up", cords(STROKE))]


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "veneer_saw.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "veneer_saw"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Foot-powered veneer saw"}]})
    tabs, bodies = {}, {}
    for i, (title, fn) in enumerate(FIXED + MOVING + CORDS):
        if i == 0:
            mcp.call("apply", {"ops": [{"type": "rename_tab", "tab": 1, "name": title}]})
            tab = 1
        else:
            tab = new_tab(mcp, {"type": "add_part_studio", "name": title})
        tabs[title] = tab
        fn(Part(mcp, tab, title))
        bodies[title] = full(mcp, tab)["bodies"]
        for b in bodies[title]:
            lo, hi = b["bounds"]
            size = " x ".join(f"{(hi[k] - lo[k]) / IN:.2f}" for k in "xyz")
            print(f"{title:<12} {b['name']:<34} {size} in")

    def instances(titles, fixed):
        return [{"type": "add_instance", "studio": tabs[t], "body": k, "name": b["name"], "fixed": fixed, "placement": IDENTITY}
                for t in titles for k, b in enumerate(bodies[t])]

    # The sash and its blade as one rigid group.
    sash_asm = new_tab(mcp, {"type": "add_assembly", "name": "sash assembly"})
    apply(mcp, instances(["sash", "blade"], True), sash_asm)
    sash_ids = {i["name"]: i["id"] for i in full(mcp, sash_asm)["instances"]}

    def assemble(name, cord_tab, lift, swing):
        """The whole saw with its two mates, then moved to a pose."""
        asm = new_tab(mcp, {"type": "add_assembly", "name": name})
        ops = instances([t for t, _ in FIXED] + [cord_tab], True)
        ops.append({"type": "add_instance", "studio": sash_asm, "body": 0, "name": "sash assembly", "fixed": False, "placement": IDENTITY})
        ops += instances(["treadle"], False)
        apply(mcp, ops, asm)
        ids = {i["name"]: i["id"] for i in full(mcp, asm)["instances"]}
        # The slide: the tension bolt's hole in the top rail under the
        # bungee eye's hole in the beam, one vertical line.
        cb, tb = cylinder(bodies["top beam"][0], BOLT_D / 2 * IN)
        cs, ts = cylinder(bodies["sash"][0], BOLT_D / 2 * IN)
        offset, angle, flip = mate_parameters(tb, ts)
        # The hinge: the treadle's block on the rod.
        cr, tr = cylinder(bodies["hinge rod"][0], ROD_D / 2 * IN)
        ct, tt = cylinder(bodies["treadle"][0], ROD_HOLE / 2 * IN)
        offset2, angle2, flip2 = mate_parameters(tr, tt)
        apply(mcp, [{"type": "add_mate", "kind": "slider", "a": {"instance": ids["top beam"], "face": cb["reference"]},
                     "b": {"instance": ids["sash assembly"], "sub": sash_ids["sash"], "face": cs["reference"]},
                     "offset": offset, "angle": angle, "flip": flip, "name": "stroke"},
                    {"type": "add_mate", "kind": "revolute", "a": {"instance": ids["hinge rod"], "face": cr["reference"]},
                     "b": {"instance": ids["treadle"], "face": ct["reference"]},
                     "offset": offset2, "angle": angle2, "flip": flip2, "name": "hinge"}], asm)
        report = full(mcp, asm)
        for k in ("mates", "instances"):
            for m in report[k]:
                if m.get("error"):
                    raise RuntimeError(f"{k} {m['name']}: {m['error']}")
        for inst in report["instances"]:
            pl = inst.get("placed") or IDENTITY
            moved = max(abs(v) for v in (*pl["position"].values(), *pl["rotation"].values()))
            if moved > 1e-3:
                raise RuntimeError(f"{inst['name']} resolved {moved:.3f} away from where it was drawn")
        mates = {m["name"]: m for m in report["mates"]}

        def low(body_name):
            return next(b for b in full(mcp, asm)["bodies"] if b["name"] == body_name)["bounds"][0]["z"]

        # Which way each mate lifts.
        z0 = low("sash assembly / sash")
        apply(mcp, [{"type": "set_mate", "id": mates["stroke"]["id"], "offset": offset + IN}], asm)
        up = 1.0 if low("sash assembly / sash") > z0 else -1.0
        # The treadle's lowest point barely moves when its front lifts and drops below the floor when it dips.
        dips = {}
        for way in (1.0, -1.0):
            apply(mcp, [{"type": "set_mate", "id": mates["hinge"]["id"], "angle": angle2 + way * 5.0}], asm)
            dips[way] = low("treadle")
        turn = max(dips, key=dips.get)
        apply(mcp, [{"type": "set_mate", "id": mates["stroke"]["id"], "offset": offset + up * lift * IN},
                    {"type": "set_mate", "id": mates["hinge"]["id"], "angle": angle2 + turn * swing}], asm)
        return asm, {"stroke": {"offset": offset, "up": up}, "hinge": {"angle": angle2, "up": turn}}

    down, mate_numbers = assemble("veneer saw", "cords, down", 0.0, 0.0)
    top, _ = assemble("veneer saw, top of stroke", "cords, up", STROKE, SWING)

    def shot(tab, name, view, fit=None, section=None, size=(1400, 1600)):
        args = {"tab": tab, "view": view, "width": size[0], "height": size[1], "path": os.path.join(OUT, f"{name}.png")}
        if fit:
            args["fit"] = ",".join(f"{c * IN:g}" for c in fit)
        if section:
            args["section"] = section
        mcp.call("screenshot", args)

    shot(down, "iso", "-0.55,-0.75,0.35")
    shot(down, "side", "right", section="x:0:flip")
    shot(top, "side_top", "right", section="x:0:flip")
    shot(down, "front", "front")
    cut = (-TABLE_X, TABLE_Y[0], TABLE_Z - 12.0, TABLE_X, 8.0, TABLE_Z + 14.0)
    shot(down, "cut", "-0.45,-0.8,0.4", fit=cut, size=(1400, 1200))
    shot(top, "cut_top", "-0.45,-0.8,0.4", fit=cut, size=(1400, 1200))

    numbers = {
        "inch": IN,
        "board_w": BOARD_W, "veneer": VENEER, "teeth": TEETH, "kerf": KERF, "blade_t": BLADE_T, "stroke": STROKE,
        "table_z": TABLE_Z, "table_t": TABLE_T, "sash_open": SASH_OPEN, "sash_z": SASH_Z, "teeth_z": TEETH_Z,
        "rail_gap": RAIL_GAP, "swing": SWING, "foot_travel": FOOT_TRAVEL, "rope_arm": ROPE_ARM, "foot_arm": FOOT_ARM,
        "fence_x": KERF / 2 + VENEER, "stop_z": STOP_Z, "mates": mate_numbers,
    }
    with open(os.path.join(OUT, "veneer_saw.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"sash opening {SASH_OPEN:g} in; teeth {TEETH:.2f} in from z = {TEETH_Z:.2f} (down) to {TEETH_Z + STROKE + TEETH:.2f} (up)")
    print(f"teeth past the board: {TABLE_Z - (TEETH_Z + STROKE):.2f} in below the table at the top of the stroke, "
          f"{TEETH_Z + TEETH - (TABLE_Z + BOARD_W):.2f} above the board at the bottom")
    print(f"treadle swings {SWING:.1f} degrees; the foot travels {FOOT_TRAVEL:.1f} in for {STROKE:g} at the blade")
    mcp.close()


if __name__ == "__main__":
    main()
