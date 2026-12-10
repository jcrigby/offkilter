"""The printed mule, stage A: fit coupons, to find the play this printer needs.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/mule.py       # after stack.py
    cargo test -p ok-render --test lid_sizes

MULE.md is the plan. The mule is the stack's mechanism in plastic, to
try its logic before veneer is cut, and the model's clearances are
finer than a 0.4 mm nozzle holds. This plate finds the ones that work
in print; the later stages are exported with them.

On the plate, all flat side down, nothing hanging:

- A base with three dovetail channels (each two standing rails) and
  three sliders (each a strip with the hanging rail on it), at 0.15,
  0.25 and 0.35 mm of play a side. One, two or three small holes say
  which. The rails are the stack's: 20 degrees, 8 mm at the wide
  face. A slider goes on rail down, from an end.
- A gauge strip: five holes for the 3/16 in pin, 4.8 to 5.2 mm, and
  three slots of the axle's 1.75 mm travel, 5.2 to 5.6 mm wide. The
  corner cut off is at the small end.
- A 3/32 in wall on a foot, with the drawer's angled notch twice, cut
  0.3 and 0.5 mm larger than the rail all round (the smaller nearer
  the cut-off corner), and the rail itself standing on a block.

Writes out/mule_a.stl (the plate), out/mule_a.okpart, out/mule_a.png
and out/mule_a.json.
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
PLAYS = (0.15, 0.25, 0.35)                      # a side, at the dovetail: the model's, then two looser
PIN = 25.4 * 3 / 16                             # the steel axle
HOLES = (4.8, 4.9, 5.0, 5.1, 5.2)               # for the pin: printed holes come out small, so these start just over it
SLOTS = (5.2, 5.4, 5.6)                         # the axle's slot: the model's is 5.16
GROW = (0.3, 0.5)                               # the notch, larger than the rail all round: the model's, then looser
PLATE = 2.0                                     # under the rails and the wall: enough to stay flat
LONG = 40.0                                     # each dovetail
APART = 6.0                                     # between parts on the plate
BED = 256.0


def main():
    m = json.load(open(os.path.join(OUT, "stack.json")))
    dv, plan = m["dovetail"], m["plan"]
    mech, rail, wide, neck, lip = plan["mech"], m["rail"], dv["wide"], dv["neck"], dv["lip"]
    half_travel, side, blade, drop = m["half"], m["drawer"]["side"], m["drawer"]["blade"], plan["drop"]
    path = os.path.join(OUT, "mule_a.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "mule_a"})
    p = Part(mcp, 1, "stage A")
    pts = lambda q: [(round(x, 5), round(y, 5)) for x, y in q]
    rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def solid(z, outline, depth, name, op="new"):
        sk = p.sketch("top", z, name)
        p.polygon(sk, pts(outline))
        p.extrude(sk, depth, op=op, name=name)

    def leaning(z0, low, z1, high, name):
        a, b = p.sketch("top", z0, name + ", below"), p.sketch("top", z1, name + ", above")
        p.polygon(a, pts(low))
        p.polygon(b, pts(high))
        p.feature({"type": "add_loft", "sketch": a, "sketch_b": b, "op": "add", "name": name})

    def drill(z, depth, centres, d, name):
        sk = p.sketch("top", z, name)
        for c in centres:
            p.circle(sk, c, d / 2)
        p.cut(sk, depth, name=name)
    parts = []
    # The base: three channels, each two standing rails leaning in over where the slider's rail runs.
    pitch = rail + 8.0
    base_w = 3 * pitch
    solid(0.0, rect(0.0, base_w, 0.0, LONG), PLATE, "Dovetail base")
    for k, play in enumerate(PLAYS):
        c = pitch * (k + 0.5)
        for way in (-1.0, 1.0):
            foot = sorted((c + way * rail / 2, c + way * (wide / 2 + play)))
            top = sorted((c + way * rail / 2, c + way * (neck / 2 + play)))
            leaning(PLATE, rect(*foot, 0.0, LONG), PLATE + mech, rect(*top, 0.0, LONG), f"standing rail, play {play}")
        drill(0.0, PLATE, [(c, 5.0 + 4.0 * i) for i in range(k + 1)], 2.0, f"mark {k + 1}")
    parts.append("Dovetail base")
    # The sliders: a strip with the hanging rail on it, narrow where it joins and wide at its free face.
    y0 = LONG + APART
    tall = mech - 0.3                                                        # the hanging rail stops short of the floor it runs over
    for k in range(3):
        c = pitch * (k + 0.5)
        name = f"Slider {k + 1}"
        solid(0.0, rect(c - rail / 2, c + rail / 2, y0, y0 + LONG), PLATE, name)
        leaning(PLATE, rect(c - neck / 2, c + neck / 2, y0, y0 + LONG), PLATE + tall,
                rect(c - neck / 2 - lip * tall / mech, c + neck / 2 + lip * tall / mech, y0, y0 + LONG), f"hanging rail {k + 1}")
        drill(0.0, PLATE + tall, [(c, y0 + 5.0 + 4.0 * i) for i in range(k + 1)], 2.0, f"slider mark {k + 1}")
        parts.append(name)
    # The gauge strip: holes for the pin, and slots of the axle's travel.
    x0 = base_w + APART
    gw, gl, gt = 14.0, 80.0, 3.2
    solid(0.0, [(x0 + 3.0, 0.0), (x0 + gw, 0.0), (x0 + gw, gl), (x0, gl), (x0, 3.0)], gt, "Gauge strip")
    for i, d in enumerate(HOLES):
        drill(0.0, gt, [(x0 + gw / 2, 7.0 + 9.0 * i)], d, f"hole {d}")
    for i, w in enumerate(SLOTS):
        y = 54.0 + 9.0 * i
        sk = p.sketch("top", 0.0, f"slot {w}")
        p.slot(sk, (x0 + gw / 2 - half_travel / 2, y), (x0 + gw / 2 + half_travel / 2, y), w)
        p.cut(sk, gt, name=f"slot {w}")
    parts.append("Gauge strip")
    # The drawer's wall on a foot, with the angled notch twice; and the rail on a block.
    x1 = x0 + gw + APART
    wl, wh, fw = 60.0, 10.0, 12.0
    wx = x1 + fw / 2                                                         # the wall's middle
    half_long = blade[1] * math.sqrt(2) / 2

    def rail_plan(cx, cy, grow=0.0):
        """The rail's footprint beside a wall that runs along y: thin across the wall, its ends on the diagonal."""
        h, e = blade[0] / 2 + grow, half_long + grow * math.sqrt(2)
        return [(cx - h, cy - h - e), (cx + h, cy + h - e), (cx + h, cy + h + e), (cx - h, cy - h + e)]
    solid(0.0, [(x1 + 3.0, 0.0), (x1 + fw, 0.0), (x1 + fw, wl), (x1, wl), (x1, 3.0)], PLATE, "Notched wall")
    solid(PLATE, rect(wx - side / 2, wx + side / 2, 0.0, wl), wh, "the wall", op="add")
    notch_deep = drop + 0.6
    for g, cy in zip(GROW, (18.0, 42.0)):
        q = rail_plan(wx, cy, g)
        across = side / 2 + 0.2                                              # the notch goes right through the wall
        q = [(wx - across, q[0][1] - (across - (blade[0] / 2 + g))), (wx + across, q[1][1] + (across - (blade[0] / 2 + g))),
             (wx + across, q[2][1] + (across - (blade[0] / 2 + g))), (wx - across, q[3][1] - (across - (blade[0] / 2 + g)))]
        sk = p.sketch("top", PLATE + wh - notch_deep, f"notch, {g} larger")
        p.polygon(sk, pts(q))
        p.cut(sk, notch_deep, name=f"notch, {g} larger")
    parts.append("Notched wall")
    x2 = x1 + fw + APART
    block = 20.0
    solid(0.0, rect(x2, x2 + block, 0.0, block), 4.0, "Rail block")
    solid(4.0, rail_plan(x2 + block / 2, block / 2), drop, "the rail", op="add")
    parts.append("Rail block")
    report = p.report()
    bad = [f for f in report["features"] if f.get("error")]
    if bad:
        raise RuntimeError(bad[0]["error"])
    bodies = [{"name": parts[i] if i < len(parts) else "?", "volume": b["volume"], "bounds": [[b["bounds"][0][k] for k in "xyz"], [b["bounds"][1][k] for k in "xyz"]]}
              for i, b in enumerate(report["bodies"])]
    assert len(bodies) == len(parts), f"{len(bodies)} bodies for {len(parts)} parts"
    lo = [min(b["bounds"][0][k] for b in bodies) for k in range(3)]
    hi = [max(b["bounds"][1][k] for b in bodies) for k in range(3)]
    assert abs(lo[2]) < 1e-9 and all(abs(b["bounds"][0][2]) < 1e-9 for b in bodies), "a part is off the bed"
    assert hi[0] - lo[0] < BED and hi[1] - lo[1] < BED
    p.export(os.path.join(OUT, "mule_a.stl"), "stl")
    p.screenshot(os.path.join(OUT, "mule_a.png"), view="iso")
    numbers = {"stage": "A", "plays": list(PLAYS), "holes": list(HOLES), "slots": list(SLOTS), "grow": list(GROW), "pin": PIN, "plate": PLATE, "long": LONG,
               "lean": dv["slope"], "lip": lip, "wide": wide, "neck": neck, "mech": mech, "wall": side, "rail": blade, "drop": drop, "notch_deep": notch_deep,
               "travel": half_travel, "bodies": bodies, "size": [hi[k] - lo[k] for k in range(3)], "volume": sum(b["volume"] for b in bodies), "bed": BED}
    with open(os.path.join(OUT, "mule_a.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"stage A: {len(bodies)} parts on {hi[0] - lo[0]:.0f} x {hi[1] - lo[1]:.0f} mm, {hi[2]:.1f} high, {numbers['volume'] / 1000:.1f} cm3: "
          + ", ".join(f"{b['name']} {b['volume'] / 1000:.2f}" for b in bodies))


if __name__ == "__main__":
    main()
