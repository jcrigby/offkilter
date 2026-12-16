"""Two racks in one worm: when can both be there?

A worm's thread is one helix, so the teeth of every rack in it are
spaced along the axis from the same thread. Two racks on opposite
sides of one worm can both be in mesh only when their positions differ
by a whole number of pitches (the lead over the number of starts), to
within the backlash. This asks the kernel: a worm that has not turned,
a rack on one side that has not moved, and a rack on the other side
moved by `shift`; what does the second rack share with the worm?

    cargo build --release -p ok-mcp
    python3 examples/puzzle-lock/phase.py

Writes out/phase.json.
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
MODULE, WORM_D, THREAD, BACKLASH = 2.0, 16.0, 30.0, 0.4
PITCH = math.pi * MODULE


def op(starts, angle, rack=None):
    o = {"type": "add_worm", "plane": {"type": "standard", "base": "right", "offset": 0.0}, "module": MODULE, "starts": starts,
         "diameter": WORM_D if starts == 1 else 24.0, "length": THREAD, "angle": angle, "name": "worm"}
    if rack is not None:
        side, shift = rack
        o["rack"] = {"start": -10.0 + shift, "length": 50.0, "face": 10.0, "back": 3.0, "backlash": BACKLASH, "side": side}
    return o


def shared(mcp, starts, side, shift):
    """What a rack on `side`, carried `shift` along the axis, shares
    with a worm that has not turned. A rack's teeth are where its
    angle puts them: carried by `shift` is drawn at the angle that
    would have carried it there."""
    lead = PITCH * starts
    p = Part(mcp, new_tab(mcp, {"type": "add_part_studio", "name": "phase"}), "phase")
    r = p.feature(op(starts, -360.0 * shift / lead, (side, shift)))
    w = p.feature(op(starts, 0.0))
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [r], "tools": [w], "name": "shared"})
    return sum(v for _, v in p.bodies())


def main():
    mcp = Mcp(os.path.join(tempfile.mkdtemp(), "phase.okpart"))
    mcp.call("create_document", {"name": "phase"})
    rows = []
    for starts in (1, 2):
        for side in (0.0, 180.0, 90.0):
            for label, shift in (("none", 0.0), ("inside the backlash", 0.15), ("outside it", 0.35), ("a quarter pitch", PITCH / 4),
                                 ("half a pitch", PITCH / 2), ("a pitch", PITCH), ("two pitches", 2 * PITCH), ("three pitches less 0.15", 3 * PITCH - 0.15)):
                v = shared(mcp, starts, side, shift)
                rows.append({"starts": starts, "side": side, "moved": label, "shift": shift, "pitches": shift / PITCH, "shared": v})
                print(starts, side, label, round(v, 2))
    mcp.close()
    with open(os.path.join(OUT, "phase.json"), "w") as f:
        json.dump({"pitch": PITCH, "backlash": BACKLASH, "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main()
