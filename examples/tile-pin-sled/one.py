"""The pin sled with one island: a first print, to try the tape, the two passes and the fit.

    cargo build --release -p ok-mcp
    python3 examples/tile-pin-sled/one.py
    cargo test -p ok-render --test tile_pin_sled

`build.py`'s sled, its tile, channel, grooves, knobs and the printer's
0.4 % all the same, with one island on a smaller plate. The owner asked
(2026-12-17) whether the sled cuts the shape the lid was validated with;
the drawing does (docs/HANDOFF-PIN-SLED.md), and this is the print that
shows whether the printed island does too: cut one tile from scrap and
set it in an empty place of the 3.25 in lid print (jcrigby/offkilter#155).

The setting block, pin holder and height gauge are `build.py`'s; this
writes out/sled_one.stl, sled_one.okpart, sled_one.png, sled_one_top.png
and sled_one.json.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import build as b  # noqa: E402
from okmcp import Mcp, Part  # noqa: E402

b.COLS, b.ROWS = 1, 1
b.PLATE = (130.0, 110.0)        # the smallest the knobs, the runners and the way in from the edge allow, by build.py's own checks
b.KNOB_AT = (55.0, 45.0)      # in the corners, as far from the island and the way in as the plate allows


def main():
    path = os.path.join(b.OUT, "sled_one.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "sled_one"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Pin-router sled, one tile"},
                               {"type": "rename_tab", "tab": 1, "name": "sled"}]})
    g = b.geometry(mcp)
    blank = g["blank"]
    top = b.THICK + b.PLATE_T
    stations = [(q[0] + c[0], q[1] + c[1]) for c in g["centres"] for q in g["path"][::4]]
    for a, e in g["lines"]:
        n = max(1, int(math.hypot(e[0] - a[0], e[1] - a[1])))
        stations += [(a[0] + (e[0] - a[0]) * t / n, a[1] + (e[1] - a[1]) * t / n) for t in range(n + 1)]
    knobs = [(sx * b.KNOB_AT[0], sy * b.KNOB_AT[1]) for sx in (1, -1) for sy in (1, -1)]
    knob_gap = min(math.hypot(q[0] - c[0], q[1] - c[1]) for q in stations for c in knobs) - b.KNOB[0] / 2 - math.hypot(*b.HOLDER) / 2
    beam_gap = b.ARM_Z - top - b.KNOB[1] - b.LIFT
    # build.py's checks, for this plate
    assert g["reach"] < 0.03
    assert knob_gap > 2.0 and beam_gap > 5.0, (knob_gap, beam_gap)
    assert blank[1][1] < b.PLATE[1] / 2 - b.RUNNER - 2.0 and blank[0][1] < b.PLATE[0] / 2 - 2.0, ("the blank does not fit between the runners", blank)
    assert all(abs(k[0]) + b.KNOB[0] / 2 <= b.PLATE[0] / 2 and abs(k[1]) + b.KNOB[0] / 2 <= b.PLATE[1] / 2 for k in knobs)
    p = Part(mcp, 1, "sled")
    b.sled(p, g, (0.0, 0.0), 0.0, b.SCALE)
    r = p.report()
    bad = [f["name"] for f in r["features"] if f.get("error")]
    assert not bad, bad
    assert len(r["bodies"]) == 1, len(r["bodies"])
    body = r["bodies"][0]
    p.export(os.path.join(b.OUT, "sled_one.stl"))
    shot = lambda view, name: mcp.call("screenshot", {"tab": 1, "view": view, "width": 1200, "height": 1000, "path": os.path.join(b.OUT, name)})
    shot("-0.4,-1,0.9", "sled_one.png")
    shot("top", "sled_one_top.png")
    numbers = {"cols": b.COLS, "rows": b.ROWS, "plate": list(b.PLATE), "plate_t": b.PLATE_T, "knob_at": list(b.KNOB_AT), "scale": b.SCALE,
               "edge": b.EDGE, "gap": b.GAP, "drawn_bit": b.DRAWN_BIT, "thick": b.THICK, "bit_reach": g["reach"],
               "knob_gap": knob_gap, "beam_gap": beam_gap, "blank": [list(blank[0]), list(blank[1])], "tile": g["tile"], "centres": g["centres"],
               "channel_area": b.channel_area(g, "wall", "pin_ways", "tile", b.SCALE), "groove_area": b.channel_area(g, "under", "tip_ways", "pad", b.SCALE),
               "volume": body["volume"], "bounds": [[body["bounds"][0][k] for k in "xyz"], [body["bounds"][1][k] for k in "xyz"]]}
    with open(os.path.join(b.OUT, "sled_one.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()
    print(f"one-tile sled: {b.PLATE[0]:g} x {b.PLATE[1]:g} x {b.PLATE_T:g} plate, {body['volume'] / 1000:.1f} cm3; "
          f"the blank {blank[0][1] - blank[0][0]:g} x {blank[1][1] - blank[1][0]:g}; knobs clear the holder by {knob_gap:.1f}")


if __name__ == "__main__":
    main()
