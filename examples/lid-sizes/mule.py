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
  0.25 and 0.35 mm of play a side: A, C and E, cut into each
  channel's floor and each slider's rail. The rails are the stack's:
  20 degrees, 8 mm at the wide face. A slider goes on rail down, from
  an end.
- A gauge strip: five holes for the 3/16 in pin, 4.8 to 5.2 mm,
  numbered 1 to 5, and three slots of the axle's 1.75 mm travel, 5.2
  to 5.6 mm wide, numbered 7 to 9.
- A 3/32 in wall on a foot, with the drawer's angled notch twice, cut
  0.3 and 0.5 mm larger than the rail all round, F and H, and the
  rail itself standing on a block.

Every label is printed in the part (the owner asked, 2026-12-10, "Are
there labels printed in the piece to easy our communication?"): seven
segment figures 4.8 by 8 mm, cut 0.6 mm into a top face. Letters and
figures are chosen so that none reads as another: no B, no 6.

Writes out/mule_a.stl (the plate), out/mule_a.okpart, out/mule_a.png
and out/mule_a.json; and the same four as mule_a2, a second plate of
dovetails only at 0, 0.05 and 0.10 mm a side (L, P, U), made after the
owner found all three of the first plate's quite loose.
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
ENGRAVE, FIGURE = 0.6, 0.8                      # the labels: three layers deep, and the size of a figure against the 6 x 10 mm cell below (a 0.96 mm stroke, over two nozzle widths)
# Seven segments on a cell 6 wide and 10 tall, a 1.2 stroke, 0.3 between bars so the sketch's regions stay simple (as examples/track-gauge).
SEG = {"a": (0.0, 8.8, 6.0, 10.0), "b": (4.8, 5.9, 6.0, 8.5), "c": (4.8, 1.5, 6.0, 4.1), "d": (0.0, 0.0, 6.0, 1.2),
       "e": (0.0, 1.5, 1.2, 4.1), "f": (0.0, 5.9, 1.2, 8.5), "g": (0.0, 4.4, 6.0, 5.6)}
FIGURES = {"1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "7": "abc", "8": "abcdefg", "9": "abcdfg",
           "A": "abcefg", "C": "adef", "E": "adefg", "F": "aefg", "H": "bcefg", "L": "def", "P": "abefg", "U": "bcdef"}
DOVETAILS, PIN_HOLES, PIN_SLOTS, NOTCHES = "ACE", "12345", "789", "FH"
# Stage A, printed 2026-12-13: the owner, "All three a quite loose". A dovetail's play a side is also its lift,
# over the tangent of its lean: 0.15 mm a side at 20 degrees lets a slider rise 0.41 mm. So a second plate of
# dovetails only, tighter: none, 0.05 and 0.10 mm a side, lettered L, P and U.
TIGHTER, TIGHTER_LETTERS = (0.0, 0.05, 0.10), "LPU"


def main(tag="a", PLAYS=PLAYS, DOVETAILS=DOVETAILS, gauges=True):
    m = json.load(open(os.path.join(OUT, "stack.json")))
    dv, plan = m["dovetail"], m["plan"]
    mech, rail, wide, neck, lip = plan["mech"], m["rail"], dv["wide"], dv["neck"], dv["lip"]
    half_travel, side, blade, drop = m["half"], m["drawer"]["side"], m["drawer"]["blade"], plan["drop"]
    path = os.path.join(OUT, f"mule_{tag}.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": f"mule_{tag}"})
    p = Part(mcp, 1, f"stage {tag.upper()}")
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
    labels = {}

    def label(ch, cx, cy, z_top, means):
        """One figure cut into a top face, its middle at (cx, cy), reading with +y up."""
        sk = p.sketch("top", z_top - ENGRAVE, f"label {ch}")
        for k in FIGURES[ch]:
            u0, v0, u1, v1 = SEG[k]
            p.rect(sk, (cx + (u0 - 3.0) * FIGURE, cy + (v0 - 5.0) * FIGURE), (cx + (u1 - 3.0) * FIGURE, cy + (v1 - 5.0) * FIGURE))
        p.cut(sk, ENGRAVE, name=f"label {ch}")
        labels[ch] = means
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
        label(DOVETAILS[k], c, LONG - 8.0, PLATE, {"what": "dovetail channel", "play": play})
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
        label(DOVETAILS[k], c, y0 + LONG - 8.0, PLATE + tall, {"what": "dovetail channel", "play": PLAYS[k]})
        parts.append(name)
    half_long = blade[1] * math.sqrt(2) / 2

    def rail_plan(cx, cy, grow=0.0, turned_over=False):
        """The rail's footprint beside a wall that runs along y: thin across the wall, its ends on the diagonal.
        A part printed rail up and turned over to be tried has it mirrored."""
        h, e = blade[0] / 2 + grow, half_long + grow * math.sqrt(2)
        q = [(cx - h, cy - h - e), (cx + h, cy + h - e), (cx + h, cy + h + e), (cx - h, cy - h + e)]
        return [(2 * cx - x, y) for x, y in reversed(q)] if turned_over else q
    x2 = base_w + APART
    if gauges:
        # The gauge strip: holes for the pin, and slots of the axle's travel.
        x0 = base_w + APART
        gw, gl, gt = 20.0, 84.0, 3.2
        gx = x0 + 7.0                                                            # the holes and slots; the labels are beside them
        solid(0.0, rect(x0, x0 + gw, 0.0, gl), gt, "Gauge strip")
        for i, d in enumerate(HOLES):
            drill(0.0, gt, [(gx, 7.0 + 10.0 * i)], d, f"hole {d}")
            label(PIN_HOLES[i], x0 + 15.5, 7.0 + 10.0 * i, gt, {"what": "pin hole", "diameter": d})
        for i, w in enumerate(SLOTS):
            y = 57.0 + 10.0 * i
            sk = p.sketch("top", 0.0, f"slot {w}")
            p.slot(sk, (gx - half_travel / 2, y), (gx + half_travel / 2, y), w)
            p.cut(sk, gt, name=f"slot {w}")
            label(PIN_SLOTS[i], x0 + 15.5, y, gt, {"what": "axle slot", "wide": w})
        parts.append("Gauge strip")
        # The drawer's wall on a foot, with the angled notch twice; and the rail on a block.
        x1 = x0 + gw + APART
        wl, wh, fw = 60.0, 10.0, 16.0
        wx = x1 + 4.0                                                            # the wall's middle; the labels are on the foot beside it
        solid(0.0, rect(x1, x1 + fw, 0.0, wl), PLATE, "Notched wall")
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
            label(NOTCHES[GROW.index(g)], x1 + 11.0, cy, PLATE, {"what": "notch", "larger_by": g})
        parts.append("Notched wall")
        x2 = x1 + fw + APART
    # The rail on a block. It is printed rail up and turned over into the notch, so it is the mirror of the
    # rail in the box: the first print (2026-12-13) had it as drawn, and it would not go in either notch.
    block = 20.0
    solid(0.0, rect(x2, x2 + block, 0.0, block), 4.0, "Rail block")
    solid(4.0, rail_plan(x2 + block / 2, block / 2, turned_over=True), drop, "the rail", op="add")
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
    p.export(os.path.join(OUT, f"mule_{tag}.stl"), "stl")
    p.screenshot(os.path.join(OUT, f"mule_{tag}.png"), view="iso")
    numbers = {"stage": tag.upper(), "rail_turned_over": True, "lift": [q / math.tan(math.radians(dv["slope"])) for q in PLAYS], "labels": labels, "engrave": ENGRAVE, "figure": [6.0 * FIGURE, 10.0 * FIGURE, 1.2 * FIGURE], "plays": list(PLAYS), "holes": list(HOLES), "slots": list(SLOTS), "grow": list(GROW), "pin": PIN, "plate": PLATE, "long": LONG,
               "lean": dv["slope"], "lip": lip, "wide": wide, "neck": neck, "mech": mech, "wall": side, "rail": blade, "drop": drop, "notch_deep": drop + 0.6,
               "travel": half_travel, "bodies": bodies, "size": [hi[k] - lo[k] for k in range(3)], "volume": sum(b["volume"] for b in bodies), "bed": BED}
    with open(os.path.join(OUT, f"mule_{tag}.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"stage {tag.upper()}: {len(bodies)} parts on {hi[0] - lo[0]:.0f} x {hi[1] - lo[1]:.0f} mm, {hi[2]:.1f} high, {numbers['volume'] / 1000:.1f} cm3: "
          + ", ".join(f"{b['name']} {b['volume'] / 1000:.2f}" for b in bodies))


if __name__ == "__main__":
    main()
    main("a2", TIGHTER, TIGHTER_LETTERS, gauges=False)
