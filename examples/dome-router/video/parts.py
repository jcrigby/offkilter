"""The film's solids: every body of the dome router's two set-ups at
14 degrees, exported one STL a body, in place, from the committed
document (`../out/dome_router.okpart`), for the Blender scene to move
about. Nothing is built here: a copy of the document is opened and
read.

    cargo build --release -p ok-mcp
    python3 examples/dome-router/video/parts.py

Writes out/parts/<setup>/<body>.stl and out/parts/parts.json: for each
set-up its ball, pivots and pins at 14 degrees (from ../out/dome_router.json)
and the bodies in each of the groups the scene moves; and the two
setting blocks off the table's print plate, out/parts/gauges/.
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTER = os.path.dirname(HERE)
sys.path.insert(0, os.path.dirname(ROUTER))
from okmcp import Mcp  # noqa: E402

OUT = os.path.join(HERE, "out", "parts")
AT = 14.0                   # the tab the parts come from


def group(name):
    """Which way a body moves: with the carriage, with a link, with the table, or not at all."""
    if name.startswith("link "):
        return "link"
    if name.startswith(("bearing upright", "bearing carriage")):
        return "link"           # a bearing's outer race turns with its link
    if name.startswith(("router", "collet nut", "bit", "clamp", "carriage plate", "bolt carriage")):
        return "carriage"
    if name in ("platter", "blank", "piece") or name.startswith("shim"):
        return "table"
    return "fixed"


def main():
    numbers = json.load(open(os.path.join(ROUTER, "out", "dome_router.json")))
    tmp = tempfile.mkdtemp()
    doc = os.path.join(tmp, "dome_router.okpart")
    shutil.copy(os.path.join(ROUTER, "out", "dome_router.okpart"), doc)
    mcp = Mcp(doc)
    info = {"at": AT, "numbers": {k: numbers[k] for k in ("h", "kz", "ball", "stop", "theta_min", "theta_max", "link_w", "pin_r")},
            "setups": {}}
    for k, t in enumerate(numbers["tabs"], 1):
        if t["theta"] != AT:
            continue
        setup = t["setup"]
        folder = os.path.join(OUT, setup)
        os.makedirs(folder, exist_ok=True)
        r = json.loads(mcp.call("report", {"tab": k, "detail": "full"}))
        bodies = {}
        for b in r["bodies"]:
            name = b["name"]
            mcp.call("export", {"tab": k, "format": "stl", "body": name, "path": os.path.join(folder, name.replace(" ", "_") + ".stl")})
            bodies[name] = group(name)
        info["setups"][setup] = {"tab": t, **numbers["setups"][setup], "bodies": bodies}
        print(f"{setup}: {len(bodies)} bodies")
    # The setting blocks, from the table's print plate: the scene drops them into the pocket.
    plate = numbers["prints"]["print table"]["tab"]
    os.makedirs(os.path.join(OUT, "gauges"), exist_ok=True)
    for setup in numbers["gauges"]:
        mcp.call("export", {"tab": plate, "format": "stl", "body": f"gauge {setup}",
                            "path": os.path.join(OUT, "gauges", f"gauge_{setup}.stl")})
    info["numbers"]["gauges"] = numbers["gauges"]
    for name in ("print_links", "print_carriage", "print_table"):
        shutil.copy(os.path.join(ROUTER, "out", name + ".stl"), os.path.join(OUT, name + ".stl"))
    json.dump(info, open(os.path.join(OUT, "parts.json"), "w"), indent=1)
    mcp.close()
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
