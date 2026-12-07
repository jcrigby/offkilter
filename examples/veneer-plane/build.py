"""A veneer plane: an upside-down plane, or a cheese slicer for boards.
A pull saw blade lies flat on two steel shims on a flat board, teeth
toward the operator, screwed down at its tang and pinched at its tip,
with one bolt pulling the tip to keep the plate taut. The gap under the
blade is the veneer. The stock is slid side to side along the teeth by
hand, under a carrier with a handle, and eased into them: what will be
the veneer passes under the blade and the rest of the stock over it.
Nothing but the stock moves.

    cargo build --release -p ok-mcp
    python3 examples/veneer-plane/build.py        # the document, pictures and numbers
    cargo test -p ok-render --test veneer_plane   # what CI runs

Writes out/veneer_plane.okpart, out/veneer_plane.json (the numbers the
test reads) and the PNGs the README shows.

Millimetres. Frame: x along the blade (the stroke; the tang at -x), y
the way the stock is fed (the teeth are the plate's y = 0 edge and face
the operator at -y), z up from the bed.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import IDENTITY, Mcp, Part, apply, full, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# The work.
STOCK = (4.0 * IN, 12.0 * IN, 2.0 * IN)   # along the blade, along the feed, thick: the owner's 4 in limit, and a size to draw
CUT = 150.0                     # how far the stock is drawn into the cut
# The blade: the Suizan 300 mm ryoba the owner ordered. Only the two lengths are the maker's.
TEETH = 300.0                   # the toothed length: Suizan's "blade length"
TANG = 80.0                     # 380 overall less the teeth
TANG_W = 30.0                   # GUESS
BLADE_T, KERF = 0.5, 0.6        # GUESSES until it is measured: the plate, and what the set teeth remove
BLADE_W = 100.0                 # GUESS: teeth to back; a ryoba is wide and wider at its tip
TIP_HELD = 25.0                 # of the teeth, under the strap at the tip, which has no tang
REACH = 0.5 * IN                # the free teeth pass the stock's edge by at least this at each end of the stroke
STROKE = 140.0                  # 5-1/2 in: more than the stock's width, so every tooth leaves the wood each stroke
# The bed and what holds the blade to it.
SHIM = IN / 16                  # steel shim stock under each end of the blade: the gap
BED = (300.0, (-320.0, 220.0), 38.1)   # half its length along the blade, front and back of the teeth, and thick: two layers of 3/4 plywood
STRAP_T = 12.0                  # the steel bar over each end of the blade
STRAP_L = 47.5                  # along the blade
EDGE = 10.0                     # the shims and straps past the blade's edges, front and back, for their screws
BOLT_D, BOLT_HOLE = 8.0, 9.0    # the tension bolt, M8, and its hole in the cleat
CLEAT = (25.0, 60.0, 25.0)      # the block the bolt pulls against: along the blade, across, tall
CLEAT_GAP = 40.0                # between the tip's strap and the cleat: room to pull
# The carrier: a board on the stock with a cleat down each side and behind, and a handle.
CARRIER_T = 12.0
CLEAT_DOWN = 20.0               # the carrier's cleats, down the stock's sides
CLEAT_W = 19.0
HANDLE = (30.0, 120.0, 45.0)    # across, along the feed, tall
STEEL_E, STEEL_RHO = 200000.0, 7.85e-6   # MPa, kg per mm3
MATERIALS = {"ply": ("3/4 plywood", 0.6), "maple": ("hard maple", 0.7), "steel": ("steel", 7.85)}

# Derived.
FREE = TEETH - TIP_HELD                         # the teeth between the shims
HALF = FREE / 2                                 # each shim's inner edge
BLADE_Z = (SHIM, SHIM + BLADE_T)                # the plate lies on the shims
VENEER = SHIM - (KERF - BLADE_T) / 2            # what comes off: the teeth are set half the difference below the plate
CUT_Z = VENEER + KERF                           # the stock's new face
SWEPT = STOCK[0] / 2 + STROKE / 2               # the stock's edge at the end of a stroke
STRAP_Y = (-EDGE, BLADE_W + EDGE)
CLEAT_X = (HALF + STRAP_L + CLEAT_GAP, HALF + STRAP_L + CLEAT_GAP + CLEAT[0])
BOLT_Z = BLADE_Z[1] + STRAP_T / 2
STOCK_Y = (CUT - STOCK[1], CUT)


def flat(tension_n):
    """How far the middle of the free plate hangs below its ends under
    its own weight: as a plate built in at both ends, as a cable under
    `tension_n`, and the two acting together."""
    w = STEEL_RHO * 9.81 * BLADE_T * BLADE_W            # N per mm of length
    i = BLADE_W * BLADE_T ** 3 / 12
    plate = w * FREE ** 4 / (384 * STEEL_E * i)
    if tension_n <= 0.0:
        return plate
    cable = w * FREE ** 2 / (8 * tension_n)
    return plate * cable / (plate + cable)


def box(p, name, x, y, z, op="new", material=None):
    """A block; named and given its material when it is a new body."""
    s = p.sketch("top", z[0], name)
    p.rect(s, (x[0], y[0]), (x[1], y[1]))
    f = p.extrude(s, z[1] - z[0], op=op, name=name)
    if op == "new":
        ops = [{"type": "rename_part", "source": f, "name": name}]
        if material:
            ops.append({"type": "set_part_material", "source": f, "material": dict(zip(("name", "density"), MATERIALS[material]))})
        p.apply(*ops)
    return f


def round_x(p, name, x, y, z, d, cut=False):
    """A cylinder along x, or a bore when `cut`."""
    s = p.sketch("right", x[0], name)
    p.circle(s, p.plane_point(s, (x[0], y, z)), d / 2)
    if cut:
        return p.cut(s, x[1] - x[0], name=name)
    f = p.extrude(s, x[1] - x[0], name=name)
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": dict(zip(("name", "density"), MATERIALS["steel"]))})
    return f


# -- the parts ----------------------------------------------------------

def bed(p):
    """A flat board, and the cleat the tension bolt pulls against."""
    box(p, "bed", (-BED[0], BED[0]), BED[1], (-BED[2], 0.0), material="ply")
    y = (BLADE_W / 2 - CLEAT[1] / 2, BLADE_W / 2 + CLEAT[1] / 2)
    box(p, "cleat", CLEAT_X, y, (0.0, CLEAT[2]), material="maple")
    round_x(p, "bolt hole", CLEAT_X, BLADE_W / 2, BOLT_Z, BOLT_HOLE, cut=True)


def holders(p):
    """A steel shim under each end of the blade and a steel strap over
    it. The tang's are screwed to the bed; the tip's are bolted to each
    other only, so that pair slides when the bolt pulls it."""
    for end, x in (("tang", (-HALF - STRAP_L, -HALF)), ("tip", (HALF, HALF + STRAP_L))):
        box(p, f"shim, {end}", x, STRAP_Y, (0.0, SHIM), material="steel")
        box(p, f"strap, {end}", x, STRAP_Y, (BLADE_Z[1], BLADE_Z[1] + STRAP_T), material="steel")
    round_x(p, "tension bolt", (HALF + STRAP_L, CLEAT_X[1] + 15.0), BLADE_W / 2, BOLT_Z, BOLT_D)


def blade(p):
    """The plate on its shims, the tang under one strap and the last of
    the teeth under the other. The teeth are its y = 0 edge."""
    box(p, "blade", (-HALF, HALF + TIP_HELD), (0.0, BLADE_W), BLADE_Z, material="steel")
    box(p, "tang", (-HALF - TANG, -HALF), (BLADE_W / 2 - TANG_W / 2, BLADE_W / 2 + TANG_W / 2), BLADE_Z, op="add")


def stock(p):
    """The stock part way through the cut: the kerf runs back from the
    teeth, the veneer under it still joined to the stock in front."""
    box(p, "stock", (-STOCK[0] / 2, STOCK[0] / 2), STOCK_Y, (0.0, STOCK[2]), material="maple")
    s = p.sketch("right", -STOCK[0] / 2 - 1.0, "kerf")
    a, b = p.plane_point(s, (0.0, 0.0, VENEER)), p.plane_point(s, (0.0, STOCK_Y[1] + 1.0, CUT_Z))
    p.rect(s, (min(a[0], b[0]), min(a[1], b[1])), (max(a[0], b[0]), max(a[1], b[1])))
    p.cut(s, STOCK[0] + 2.0, name="kerf")


def carrier(p):
    """A board on top of the stock with a cleat down each side, which
    take the stroke, and one behind, which pushes; and a handle over the
    part of the stock that is not yet cut."""
    top = STOCK[2]
    half = STOCK[0] / 2 + CLEAT_W
    back = STOCK_Y[0] - CLEAT_W
    box(p, "carrier", (-half, half), (back, STOCK_Y[1]), (top, top + CARRIER_T), material="ply")
    for sx in (-1, 1):
        x = sorted((sx * STOCK[0] / 2, sx * half))
        box(p, "side cleat", x, (back, STOCK_Y[1]), (top - CLEAT_DOWN, top), op="add")
    box(p, "back cleat", (-STOCK[0] / 2, STOCK[0] / 2), (back, STOCK_Y[0]), (top - CLEAT_DOWN, top), op="add")
    y = (STOCK_Y[0] + 20.0, STOCK_Y[0] + 20.0 + HANDLE[1])
    box(p, "handle", (-HANDLE[0] / 2, HANDLE[0] / 2), y, (top + CARRIER_T, top + CARRIER_T + HANDLE[2]), op="add")


FIXED = [("bed", bed), ("holders", holders), ("blade", blade)]
MOVING = [("stock", stock), ("carrier", carrier)]


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "veneer_plane.okpart")
    if os.path.exists(path):
        os.remove(path)
    if HALF - SWEPT < REACH or STROKE <= STOCK[0]:
        raise SystemExit("the free teeth do not pass the stock by REACH at the ends of the stroke, or the stroke is no longer than the stock is wide")
    if y_handle_over_cut():
        raise SystemExit("the handle is over the cut part of the stock")
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "veneer_plane"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Veneer plane"}]})
    tabs, bodies = {}, {}
    for i, (title, fn) in enumerate(FIXED + MOVING):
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
            size = " x ".join(f"{hi[k] - lo[k]:.2f}" for k in "xyz")
            print(f"{title:<8} {b['name']:<14} {size}")

    def assemble(name, across):
        """Everything where it is drawn, the stock and its carrier moved
        `across` along the blade, or left out when that is None."""
        asm = new_tab(mcp, {"type": "add_assembly", "name": name})
        ops = []
        for titles, dx in (([t for t, _ in FIXED], 0.0), ([t for t, _ in MOVING] if across is not None else [], across)):
            place = {"position": {"x": dx, "y": 0.0, "z": 0.0}, "rotation": IDENTITY["rotation"]}
            ops += [{"type": "add_instance", "studio": tabs[t], "body": k, "name": b["name"], "fixed": True, "placement": place}
                    for t in titles for k, b in enumerate(bodies[t])]
        apply(mcp, ops, asm)
        return asm

    mid = assemble("veneer plane", 0.0)
    left = assemble("veneer plane, stroke left", -STROKE / 2)
    assemble("veneer plane, stroke right", STROKE / 2)
    empty = assemble("veneer plane, empty", None)

    def shot(tab, name, view, fit=None, section=None, size=(1600, 1200)):
        args = {"tab": tab, "view": view, "width": size[0], "height": size[1], "path": os.path.join(OUT, f"{name}.png")}
        if fit:
            args["fit"] = ",".join(f"{c:g}" for c in fit)
        if section:
            args["section"] = section
        mcp.call("screenshot", args)

    shot(mid, "iso", "-0.45,-0.7,0.55")
    shot(left, "left", "-0.45,-0.7,0.55")
    shot(empty, "bare", "-0.45,-0.7,0.55", fit=(-HALF - TANG - 20.0, -60.0, 0.0, CLEAT_X[1] + 30.0, BLADE_W + 60.0, 30.0))
    shot(mid, "top", "top")
    shot(mid, "kerf", "right", section="x:0:flip", fit=(0.0, -12.0, -3.0, 0.0, 22.0, 8.0), size=(1600, 600))

    tensions = [0.0, 100.0, 300.0, 1000.0]
    numbers = {
        "stock": STOCK, "cut": CUT, "teeth": TEETH, "free": FREE, "reach": REACH, "stroke": STROKE, "shim": SHIM,
        "blade_t": BLADE_T, "blade_w": BLADE_W, "kerf": KERF, "veneer": VENEER, "cut_z": CUT_Z,
        "bolt_z": BOLT_Z, "bolt_d": BOLT_D, "pull_room": CLEAT_GAP,
        "sag": [[t, flat(t)] for t in tensions],
    }
    with open(os.path.join(OUT, "veneer_plane.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"free teeth {FREE:g}; the stock's edge comes to {SWEPT:.1f} of {HALF:g}: {HALF - SWEPT:.1f} to spare each end")
    print(f"shim {SHIM:.4f}, veneer {VENEER:.4f}, the stock's new face at {CUT_Z:.4f}")
    print("the free plate hangs, in its middle: " + ", ".join(f"{flat(t):.3f} mm at {t:g} N" for t in tensions))
    print(f"an M8 bolt pulling 1000 N stretches the plate {1000.0 * FREE / (STEEL_E * BLADE_T * BLADE_W) :.3f} mm")
    mcp.close()


def y_handle_over_cut():
    return STOCK_Y[0] + 20.0 + HANDLE[1] > 0.0


if __name__ == "__main__":
    main()
