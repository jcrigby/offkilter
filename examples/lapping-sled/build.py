"""A lapping sled: brings sawn veneer to one even thickness by hand. The
veneer lies finished face down on a flat board between two steel rails.
A stiff flat block with abrasive on the middle of its underside rides
the rails on its bare ends and is pushed back and forth until it stops
cutting. The veneer is then as thick as the rails.

The companion of examples/veneer-plane, which saws the veneer a little
thick; the rails are strips of the same sheet metal as its shims.

    cargo build --release -p ok-mcp
    python3 examples/lapping-sled/build.py        # the document, pictures and numbers
    cargo test -p ok-render --test lapping_sled   # what CI runs

Writes out/lapping_sled.okpart, out/lapping_sled.json (the numbers the
test reads) and the PNGs the README shows.

Millimetres. Frame: x across the sled, y the way the block is pushed
(the veneer lies from y = 0 to its length), z up from the base's top.
The veneer is drawn finished, the block over its middle.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import IDENTITY, Mcp, Part, apply, full, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# The work: a sheet off the veneer plane.
WORK = (4.0 * IN, 12.0 * IN)    # across and along: the plane's 4 in limit, and a length to draw
SAWN = 2.24                     # as it comes off the plane over a 16 gauge and a 22 gauge shim (examples/veneer-plane)
# The rails: strips of 16 gauge steel sheet. Their thickness is the veneer's.
RAIL_T = 0.060 * IN             # 16 gauge, nominal: measure the sheet
RAIL_W = 25.0
BESIDE = 10.0                   # between the veneer's edge and a rail
# The abrasive: stick-on paper. Its thickness is under the rails too, so it cancels.
PAPER_T = 0.4                   # GUESS: measure the paper with its adhesive
PAPER_IN = 5.0                  # the paper stops this far short of each rail, and passes the veneer's edge by the rest
# The block: a stiff flat bar across both rails.
BLOCK = (200.0, 2.0 * IN, 0.75 * IN)   # across, along the push, thick: 3/4 x 2 bar
KNOB = (30.0, 30.0, 40.0)
PUSH_N = 50.0                   # a firm hand on the block
STIFF = {"aluminium": 69000.0, "hard maple": 12000.0, "MDF": 3500.0}   # MPa, what the block might be made of
# The stops: thinner than the veneer, so the block passes over them.
STOP_T = 0.030 * IN             # 22 gauge
STOP_W = 15.0
BASE_T = 19.05                  # 3/4 in, as flat as can be found
RUN = 15.0                      # the block runs this far past each stop
MATERIALS = {"ply": ("3/4 plywood", 0.6), "maple": ("hard maple", 0.7), "steel": ("steel", 7.85), "al": ("aluminium", 2.7),
             "paper": ("abrasive paper", 1.0)}

# Derived.
RAIL_X = (WORK[0] / 2 + BESIDE, WORK[0] / 2 + BESIDE + RAIL_W)     # a rail, from the middle
PAPER_X = RAIL_X[0] - PAPER_IN                                      # the paper's half width
RIDE = PAPER_T + RAIL_T                                             # the block's underside: a rail on its strip of paper
BASE_X = RAIL_X[1] + 15.0
BASE_Y = (-STOP_W - RUN - BLOCK[1], WORK[1] + STOP_W + RUN + BLOCK[1])
MID = WORK[1] / 2
ENDS = (BASE_Y[0] + BLOCK[1] / 2 - MID, BASE_Y[1] - BLOCK[1] / 2 - MID)   # how far the block goes each way from the middle


def bow(e):
    """How far the block's middle bows up under PUSH_N at its centre, resting on the two rails."""
    span = RAIL_X[0] + RAIL_X[1]
    i = BLOCK[1] * BLOCK[2] ** 3 / 12
    return PUSH_N * span ** 3 / (48 * e * i)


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


def sled(p):
    """The base, a strip of the block's own paper under each rail, the rails, and a stop at each end of the veneer."""
    box(p, "base", (-BASE_X, BASE_X), BASE_Y, (-BASE_T, 0.0), material="ply")
    for side, sx in (("left", -1), ("right", 1)):
        x = sorted((sx * RAIL_X[0], sx * RAIL_X[1]))
        box(p, f"paper under rail, {side}", x, BASE_Y, (0.0, PAPER_T), material="paper")
        box(p, f"rail, {side}", x, BASE_Y, (PAPER_T, RIDE), material="steel")
    box(p, "stop, near", (-PAPER_X, PAPER_X), (-STOP_W, 0.0), (0.0, STOP_T), material="steel")
    box(p, "stop, far", (-PAPER_X, PAPER_X), (WORK[1], WORK[1] + STOP_W), (0.0, STOP_T), material="steel")


def work(p):
    """The veneer, finished: as thick as a rail."""
    box(p, "veneer", (-WORK[0] / 2, WORK[0] / 2), (0.0, WORK[1]), (0.0, RAIL_T), material="maple")


def block(p):
    """The bar with a knob, and the paper on the middle of its underside. Drawn over the veneer's middle."""
    y = (MID - BLOCK[1] / 2, MID + BLOCK[1] / 2)
    box(p, "paper", (-PAPER_X, PAPER_X), y, (RAIL_T, RIDE), material="paper")
    box(p, "block", (-BLOCK[0] / 2, BLOCK[0] / 2), y, (RIDE, RIDE + BLOCK[2]), material="al")
    box(p, "knob", (-KNOB[0] / 2, KNOB[0] / 2), (MID - KNOB[1] / 2, MID + KNOB[1] / 2), (RIDE + BLOCK[2], RIDE + BLOCK[2] + KNOB[2]), op="add")


FIXED = [("sled", sled), ("work", work)]
MOVING = [("block", block)]


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "lapping_sled.okpart")
    if os.path.exists(path):
        os.remove(path)
    if BLOCK[0] / 2 < RAIL_X[1] or STOP_T >= RAIL_T or PAPER_X < WORK[0] / 2:
        raise SystemExit("the block does not span the rails, a stop is as thick as the veneer, or the paper is narrower than the veneer")
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "lapping_sled"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Lapping sled"}]})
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
            print(f"{title:<6} {b['name']:<24} " + " x ".join(f"{hi[k] - lo[k]:.2f}" for k in "xyz"))

    def assemble(name, along):
        """Everything where it is drawn, the block moved `along` the sled."""
        asm = new_tab(mcp, {"type": "add_assembly", "name": name})
        ops = []
        for titles, dy in (([t for t, _ in FIXED], 0.0), ([t for t, _ in MOVING], along)):
            place = {"position": {"x": 0.0, "y": dy, "z": 0.0}, "rotation": IDENTITY["rotation"]}
            ops += [{"type": "add_instance", "studio": tabs[t], "body": k, "name": b["name"], "fixed": True, "placement": place}
                    for t in titles for k, b in enumerate(bodies[t])]
        apply(mcp, ops, asm)
        return asm

    mid = assemble("lapping sled", 0.0)
    assemble("lapping sled, near end", ENDS[0])
    assemble("lapping sled, far end", ENDS[1])

    def shot(tab, name, view, fit=None, section=None, size=(1600, 1200)):
        args = {"tab": tab, "view": view, "width": size[0], "height": size[1], "path": os.path.join(OUT, f"{name}.png")}
        if fit:
            args["fit"] = ",".join(f"{c:g}" for c in fit)
        if section:
            args["section"] = section
        mcp.call("screenshot", args)

    shot(mid, "iso", "-0.5,-0.7,0.5")
    shot(mid, "across", "front", section=f"y:{MID:g}", fit=(-BASE_X, MID, -BASE_T, BASE_X, MID, RIDE + BLOCK[2] + KNOB[2]), size=(1600, 700))
    shot(mid, "edge", "front", section=f"y:{MID:g}", fit=(WORK[0] / 2 - 12.0, MID, -2.0, RAIL_X[1] + 4.0, MID, 8.0), size=(1600, 500))

    numbers = {
        "work": WORK, "sawn": SAWN, "rail_t": RAIL_T, "paper_t": PAPER_T, "stop_t": STOP_T, "ride": RIDE,
        "rail_x": RAIL_X, "paper_x": PAPER_X, "block": BLOCK, "ends": ENDS, "push_n": PUSH_N,
        "bow": {k: bow(e) for k, e in STIFF.items()},
    }
    with open(os.path.join(OUT, "lapping_sled.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"the veneer goes from {SAWN:g} to {RAIL_T:.3f}: {SAWN - RAIL_T:.2f} to take off")
    print(f"the block rides at {RIDE:.3f}; its paper's face is at {RIDE - PAPER_T:.3f}")
    print("under a 50 N push the block's middle bows: " + ", ".join(f"{bow(e):.4f} mm in {k}" for k, e in STIFF.items()))
    mcp.close()


if __name__ == "__main__":
    main()
