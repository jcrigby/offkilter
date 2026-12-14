"""The printed mule, stage B: the lock's core, at the fits stage A found.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/mule_b.py     # after stack.py and mule.py
    cargo test -p ok-render --test lid_sizes

MULE.md is the plan. Stage B asks whether the D discs' flats pass the
rail only when the two rotating pieces are meshed, and whether the top
then slides on the dovetail. Its parts are the stack's own, from
`out/stack.json`'s plan, with the clearances stage A measured on this
printer in place of the model's:

- the dovetail at 0.05 mm a side (plate A2's P: "goes in, has a little
  bit of play", and slides out under its own weight once started);
- the axle's slots 5.1 mm wide (the narrowest gauge slot, 5.2, "has a
  little bit of slop");
- the pin holes in the tiles and the discs 5.0 mm (hole 3: pushed on,
  then "no wiggle"), for the pin to be glued in.

On the plate, each flat side down:

- the sub sub floor with the two standing rails (cut by the discs'
  bites), the two stop rails and the keeper, as one piece;
- the sub floor, turned over so its hanging rail points up, with the
  two axle slots and the two magnet pockets through it;
- the two D discs and the two rotating pieces, each with its pin hole.

Without the fixed pieces and the plank layer the tiles sit straight on
the sub floor, so each pin is cut to the tile, the sub floor, the gap
under it and the disc: about 8.4 mm.

Writes out/mule_b.stl, out/mule_b.okpart, out/mule_b.png and
out/mule_b.json.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
THICKNESS = 5 / 32 * IN                         # the rotating pieces, as build.py
PLAY = 0.05                                     # the dovetail a side, from plate A2 (P)
SLOT = 5.1                                      # the axle's slot, from stage A (7 at 5.2 had slop)
HOLE = 5.0                                      # the pin glued into a tile or a disc, from stage A (hole 3)
PLAY_Z = 0.3                                    # between a rail and the floor it is not glued to, as build.py
DISC_GAP = 0.15                                 # under the sub floor, over the disc, as build.py
APART = 6.0
BED = 256.0
N = (-1 / math.sqrt(2), 1 / math.sqrt(2))       # across the diagonal the top slides along


def area(q):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))) / 2


def bounds(qs):
    xs = [x for q in qs for x, _ in q]
    ys = [y for q in qs for _, y in q]
    return min(xs), min(ys), max(xs), max(ys)


def widened(q, by):
    """A rail's quad pushed out across the diagonal by `by` each side: the model's play less the printed one."""
    cx, cy = sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)
    out = []
    for x, y in q:
        t = (x - cx) * N[0] + (y - cy) * N[1]
        k = by if t > 0 else -by
        out.append((x + k * N[0], y + k * N[1]))
    return out


def main():
    m = json.load(open(os.path.join(OUT, "stack.json")))
    a = json.load(open(os.path.join(OUT, "mule_a2.json")))
    plan, dv = m["plan"], m["dovetail"]
    L, M, S = plan["layer"], plan["mech"], plan["subsub"]
    T = THICKNESS
    assert abs(a["plays"][1] - PLAY) < 1e-9, "the dovetail's play is plate A2's P"
    widen = dv["play"] - PLAY
    path = os.path.join(OUT, "mule_b.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "mule_b"})
    p = Part(mcp, 1, "stage B")
    pts = lambda q: [(round(x, 5), round(y, 5)) for x, y in q]
    between = lambda low, high, f: [(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f) for (x0, y0), (x1, y1) in zip(low, high)]

    def solid(z, q, depth, name, op="new"):
        sk = p.sketch("top", z, name)
        p.polygon(sk, pts(q))
        p.extrude(sk, depth, op=op, name=name)

    def leaning(z0, low, z1, high, name):
        sa, sb = p.sketch("top", z0, name + ", below"), p.sketch("top", z1, name + ", above")
        p.polygon(sa, pts(low))
        p.polygon(sb, pts(high))
        p.feature({"type": "add_loft", "sketch": sa, "sketch_b": sb, "op": "add", "name": name})

    def slots(z, depth, ends, wide, name):
        sk = p.sketch("top", z, name)
        for e0, e1 in ends:
            p.slot(sk, e0, e1, wide)
        p.cut(sk, depth, name=name)

    def holes(z, depth, centres, d, name):
        sk = p.sketch("top", z, name)
        for c in centres:
            p.circle(sk, c, d / 2)
        p.cut(sk, depth, name=name)

    parts = []
    # The sub sub floor, as it lies in the box: floor down, rails up. Its plan corner goes to the plate's.
    x0, y0, x1, _ = bounds([plan["inside"]])
    at = lambda q: [(x - x0, y - y0) for x, y in q]
    solid(0.0, at(plan["inside"]), S, "Sub sub floor")
    for k, (low, high) in enumerate(plan["standing"]):
        leaning(S, at(low), S + M - PLAY_Z, at(between(low, high, (M - PLAY_Z) / M)), f"standing rail {k + 1}")
    for k, q in enumerate(plan["stops"]):
        solid(S, at(q), M - PLAY_Z, f"stop rail {k + 1}", op="add")
    solid(S, at(plan["keeper"]), M - PLAY_Z, "keeper", op="add")
    slots(S, M, [[tuple(e) for e in at(b)] for b in plan["bites"]], plan["bite_wide"], "the discs' bites")
    parts.append("Sub sub floor")
    # The sub floor, turned over about a line along x: its top on the bed, the hanging rail up. Turning
    # over is a rotation, so the part is the real one; in plan its y runs the other way.
    ox = x1 - x0 + APART
    sx0, sy0, sx1, sy1 = bounds([plan["sub"]])
    over = lambda q: [(x - sx0 + ox, sy1 - y) for x, y in q]
    solid(0.0, over(plan["sub"]), L, "Sub floor")
    hanging = []
    for k, (low, high) in enumerate(plan["hanging"]):
        low, high = widened(low, widen), widened(high, widen)
        hanging.append([low, high])
        # In the stack the rail runs from the sub floor (high, the neck) down to PLAY_Z over the sub sub floor.
        leaning(L, over(high), L + M - PLAY_Z, over(between(low, high, PLAY_Z / M)), f"hanging rail {k + 1}")
    slots(0.0, L, [[tuple(e) for e in over(s)] for s in plan["slots"]], SLOT, "axle slots")
    for k, q in enumerate(plan["magnets"]):
        sk = p.sketch("top", 0.0, f"magnet pocket {k + 1}")
        p.polygon(sk, pts(over(q)))
        p.cut(sk, L, name=f"magnet pocket {k + 1}")
    parts.append("Sub floor")
    # The discs and the tiles, flat, in a column beside the sub floor; each keeps its turn about its axle.
    cx = ox + sx1 - sx0 + APART
    y = 0.0
    disc_t = M - PLAY_Z - DISC_GAP
    placed = {}
    for name, q, axle, depth in [("D disc A", plan["discs"][0], plan["axles"][0], disc_t), ("D disc B", plan["discs"][1], plan["axles"][1], disc_t),
                                 ("Rotating piece A", plan["tiles"][0], plan["axles"][0], T), ("Rotating piece B", plan["tiles"][1], plan["axles"][1], T)]:
        bx0, by0, _, by1 = bounds([q])
        mv = lambda r, bx0=bx0, by0=by0, y=y: [(u - bx0 + cx, v - by0 + y) for u, v in r]
        solid(0.0, mv(q), depth, name)
        holes(0.0, depth, mv([axle]), HOLE, f"pin hole, {name}")
        placed[name] = mv([axle])[0]
        parts.append(name)
        y += by1 - by0 + APART
    report = p.report()
    bad = [f for f in report["features"] if f.get("error")]
    if bad:
        raise RuntimeError(bad[0]["error"])
    bodies = [{"name": parts[i] if i < len(parts) else "?", "volume": b["volume"],
               "bounds": [[b["bounds"][0][k] for k in "xyz"], [b["bounds"][1][k] for k in "xyz"]]} for i, b in enumerate(report["bodies"])]
    assert len(bodies) == len(parts), f"{len(bodies)} bodies for {len(parts)} parts"
    lo = [min(b["bounds"][0][k] for b in bodies) for k in range(3)]
    hi = [max(b["bounds"][1][k] for b in bodies) for k in range(3)]
    assert all(abs(b["bounds"][0][2]) < 1e-9 for b in bodies), "a part is off the bed"
    assert hi[0] - lo[0] < BED and hi[1] - lo[1] < BED
    p.export(os.path.join(OUT, "mule_b.stl"), "stl")
    p.screenshot(os.path.join(OUT, "mule_b.png"), view="iso")
    neck = [math.dist(h[1][1], h[1][2]) for h in hanging]
    wide = [math.dist(h[0][1], h[0][2]) for h in hanging]
    pin = T + L + DISC_GAP + disc_t
    numbers = {"stage": "B", "play": PLAY, "model_play": dv["play"], "widened": widen, "slot": SLOT, "model_slot": plan["slot_wide"],
               "hole": HOLE, "pin": pin, "pin_d": plan["axle"], "disc_thick": disc_t, "tile_thick": T, "layer": L, "mech": M, "subsub": S,
               "play_z": PLAY_Z, "hanging_neck": neck, "hanging_wide": wide, "dovetail_wide": dv["wide"], "dovetail_neck": dv["neck"],
               "areas": {"inside": area(plan["inside"]), "sub": area(plan["sub"]), "discs": [area(q) for q in plan["discs"]], "tiles": [area(q) for q in plan["tiles"]]},
               "pin_at": placed, "bodies": bodies, "size": [hi[k] - lo[k] for k in range(3)], "volume": sum(b["volume"] for b in bodies), "bed": BED}
    with open(os.path.join(OUT, "mule_b.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"stage B: {len(bodies)} parts on {hi[0] - lo[0]:.0f} x {hi[1] - lo[1]:.0f} mm, {hi[2]:.1f} high, {numbers['volume'] / 1000:.1f} cm3; "
          f"pins {pin:.1f} mm: " + ", ".join(f"{b['name']} {b['volume'] / 1000:.2f}" for b in bodies))


if __name__ == "__main__":
    main()
