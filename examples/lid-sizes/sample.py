"""A print to hold: the chosen lid, 3.75 in at a 9 mm tile edge, with
its tiles' top edges rounded over, and one loose tile beside it.

The owner likes the 3.75 in lid and wants the 9 mm tile in the hand
before it is settled, eased at its edges the way the earlier line
sample was (`examples/spectre-cauls/gap_sample.py --round`), since
that showed what rounded-over tiles look and feel like. This is that
sample again for the lid as it now stands: the whole square, the
leaning half-ellipse tile, the 0.7 mm gap. Every tile is a pad on a
thin base, so the gaps are the lines; the loose tile is the full
1/4 in thick and whole, to turn over in the fingers.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/sample.py

Writes out/lid_sample.stl, out/lid_sample.png and out/lid_sample.json.
The roundover is built as the printer builds one at its 0.2 mm
layers: the pad stops its radius short of the top and each layer
above is the tile eroded to where the circle stands at that height.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
SIDE, EDGE = 3.75 * IN, 9.0                     # build.py's CHOSEN
THICKNESS = 6.35                                # the loose tile: the wood's 1/4 in
CURVE, BULGE, GAP, BIT = "ellipse", 0.4, 0.7, 3.175  # as build.py
PAD, BASE, SINK = 3.0, 1.5, 0.3                 # the lid's tiles stand this high; the base under them; the pads sunk into it
MARGIN = 2.0                                    # base past the lid
ROUND = 0.6                                     # the radius on the top edges, as the line sample's
LAYER = 0.2                                     # the printer's layer
WIDEST = 1.14                                   # the widest gap the tiling builds at this edge: past it the erosion crosses itself
BESIDE = 5.0                                    # from the base to the loose tile


def layers(top):
    """The slabs of a rounded-over piece `top` high: (z0, z1, how far in from the outline)."""
    steps = max(1, round(ROUND / LAYER))
    out = [(None, top - ROUND, 0.0)]
    for i in range(steps):
        h = (i + 0.5) * ROUND / steps
        # The top layer wants 0.27 in and gets 0.22: a twentieth of a
        # millimetre, under what a 0.4 nozzle draws.
        inset = min(ROUND - math.sqrt(max(0.0, ROUND * ROUND - h * h)), (WIDEST - GAP) / 2.0)
        z0 = top - ROUND + i * ROUND / steps
        out.append((z0 - 0.05, z0 + ROUND / steps, inset))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "lid_sample.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "lid sample"})
    p = Part(mcp, 1, "lid sample")
    common = {"width": SIDE, "height": SIDE, "edge": EDGE, "curve": CURVE, "bulge": BULGE, "bit": BIT}
    # The lid: its pieces as pads, sunk into the base.
    pads = None
    for z0, z1, inset in layers(PAD):
        z0 = -SINK if z0 is None else z0
        p.feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": z0}, "thickness": z1 - z0,
                   "gap": GAP + 2.0 * inset, "whole": False, "scrap": 0.0, "show": "design", "name": f"lid, {inset:.2f} in", **common})
        if pads is None:
            pads = len(p.bodies())
    s = p.sketch("top", -BASE - SINK, "base")
    p.rect(s, (-MARGIN, -MARGIN), (SIDE + MARGIN, SIDE + MARGIN))
    p.extrude(s, BASE, op="new", name="base")
    # The loose tile: the whole tile nearest the lid's middle, stood on
    # the plate beside the base. The flat layout gives its outline at
    # each layer's erosion in the same place, which the solid feature
    # with whole tiles does not (it reports from the pieces' own box).
    floor = -BASE - SINK
    size = None
    for k, (z0, z1, inset) in enumerate(layers(THICKNESS)):
        r = json.loads(mcp.call("spectre_layout", {"gap": GAP + 2.0 * inset, "whole": True, **common}))
        tile = min(r["pieces"], key=lambda q: math.hypot(q["at"][0] - SIDE / 2, q["at"][1] - SIDE / 2))
        if k == 0:
            xs, ys = [q[0] for q in tile["outline"]], [q[1] for q in tile["outline"]]
            dx, dy = SIDE + MARGIN + BESIDE - min(xs), SIDE / 2 - (min(ys) + max(ys)) / 2
            size = (max(xs) - min(xs), max(ys) - min(ys), tile["area"])
        z0 = 0.0 if z0 is None else z0
        s = p.sketch("top", floor + z0, f"loose tile, {inset:.2f} in")
        p.polygon(s, [(round(x + dx, 4), round(y + dy, 4)) for x, y in tile["outline"]])
        p.extrude(s, z1 - z0, op="new" if k == 0 else "add", name=f"loose tile, {inset:.2f} in")
    stl = os.path.join(OUT, "lid_sample.stl")
    mcp.call("export", {"tab": 1, "format": "stl", "path": stl})
    mcp.call("screenshot", {"tab": 1, "view": "-0.3,-0.8,0.5", "width": 1800, "height": 1200, "path": os.path.join(OUT, "lid_sample.png")})
    mcp.close()
    for left in (path, os.path.join(OUT, "lid-sample.okpart")):     # the server names its file after the document
        if os.path.exists(left):
            os.remove(left)
    numbers = {"side": SIDE, "edge": EDGE, "gap": GAP, "round": ROUND, "pad": PAD, "base": BASE, "sink": SINK, "pads": pads,
               "height": PAD + BASE + SINK, "tile": {"long": size[0], "wide": size[1], "area": size[2], "thickness": THICKNESS},
               "plate": [SIDE + 2 * MARGIN + BESIDE + size[0], SIDE + 2 * MARGIN], "stl_bytes": os.path.getsize(stl)}
    with open(os.path.join(OUT, "lid_sample.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"lid {SIDE:.2f} square, {pads} pads {PAD} high on a {BASE} base, top edges rounded {ROUND}; "
          f"loose tile {size[0]:.1f} x {size[1]:.1f}, {THICKNESS} thick; plate {numbers['plate'][0]:.0f} x {numbers['plate'][1]:.0f}; wrote {stl}")


if __name__ == "__main__":
    main()
