"""Two printed bushings that reduce a 1 in hole in a shop-made MDF
template: one to 20 mm, for a bearing-guided 1/2 in flush trim bit to
finish an MFT top's dog holes, and one to 1/2 in, to hold the steel
guide bushing of a dowelling jig for drilling the 3/8 in pilot holes.
The template is nine 1 in Forstner holes laid out by hand; these took
over from the printed template of `examples/mft-template`, which was
too big a print to be worth fighting for.

    cargo build --release -p ok-mcp
    python3 examples/mft-bushings/build.py        # the document, the STL, pictures, numbers
    cargo test -p ok-render --test mft_bushings   # what CI runs

The router bushing is a plain ring with no flange, so the router's
base slides over it; it rests on the work under the template. The
drill bushing has a flange on top to stop it and to lift it out by.

Frame, mm: each bushing on its own axis, z up from the bed. Writes
`out/mft_bushings.okpart`, `bushings.stl` (one of each, as printed),
PNGs and `mft_bushings.json`.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# The template's holes.
OD = 1.0 * IN           # a 1 in Forstner bit's hole; the bushings are drawn at that and print a hair under, to slide
H = 12.0                # both bodies: under 1/2 in MDF's thickness, so nothing stands proud of the template
# The router bushing.
DOG = 20.1              # its bore: the finished hole, 20 plus 0.1 for what a printed hole loses
# The drill bushing.
GUIDE = 12.8            # its bore: 1/2 in (12.7) plus 0.1; tight is cured with a 1/2 in drill, loose is not
PILOT = 0.375 * IN      # what the steel guide drills, for the record
FLANGE = 32.0           # across the flange
FLANGE_T = 2.0
GAP = 10.0              # between the two on the bed
MATERIAL = ("PLA", 1.24)

# Derived.
DOG_WALL = (OD - DOG) / 2
GUIDE_WALL = (OD - GUIDE) / 2
DRILL_H = FLANGE_T + H
DRILL_X = OD / 2 + GAP + FLANGE / 2     # the drill bushing's axis on the bed, the router bushing's at 0


def named(p, f, name):
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": {"name": MATERIAL[0], "density": MATERIAL[1]}})


def router_bushing(p):
    s = p.sketch("top", 0.0, "ring")
    p.circle(s, (0.0, 0.0), OD / 2)
    f = p.extrude(s, H, op="new", name="ring, 1 in")
    s = p.sketch("top", H, "bore")
    p.point(s, (0.0, 0.0))
    p.hole(s, DOG, name=f"bore, {DOG:g}")
    named(p, f, "router bushing, 1 in to 20 mm")


def drill_bushing(p):
    """As printed: the flange on the bed, the body standing on it."""
    s = p.sketch("top", 0.0, "flange")
    p.circle(s, (0.0, 0.0), FLANGE / 2)
    f = p.extrude(s, FLANGE_T, op="new", name="flange")
    s = p.sketch("top", FLANGE_T, "body")
    p.circle(s, (0.0, 0.0), OD / 2)
    p.extrude(s, H, op="add", name="body, 1 in")
    s = p.sketch("top", DRILL_H, "bore")
    p.point(s, (0.0, 0.0))
    p.hole(s, GUIDE, name=f"bore, {GUIDE:g} for a 1/2 in guide")
    named(p, f, "drill bushing, 1 in to 1/2 in")


def instance(studio, name, x=0.0):
    return {"type": "add_instance", "studio": studio, "body": 0, "name": name, "fixed": True,
            "placement": {"position": {"x": x, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}}


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "mft_bushings.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "mft_bushings"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "MFT template bushings, 1 in to 20 mm and to 1/2 in"},
                               {"type": "rename_tab", "tab": 1, "name": "router bushing"},
                               {"type": "add_part_studio", "name": "drill bushing"},
                               {"type": "add_assembly", "name": "print"}]})
    for tab, build in ((1, router_bushing), (2, drill_bushing)):
        p = Part(mcp, tab, str(tab))
        build(p)
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad
        b = r["bodies"][0]
        lo, hi = b["bounds"]
        print(f"tab {tab}: {b['name']}: {hi['x'] - lo['x']:.2f} across, z {lo['z']:.1f}..{hi['z']:.1f} mm, {b['volume'] / 1000:.2f} cm3")
    mcp.call("apply", {"ops": [instance(1, "router bushing"), instance(2, "drill bushing", DRILL_X)], "tab": 3})
    print(mcp.call("export", {"tab": 3, "format": "stl", "path": os.path.join(OUT, "bushings.stl")}))
    mcp.call("screenshot", {"tab": 3, "view": "-0.5,-0.6,0.6", "width": 1400, "height": 900, "path": os.path.join(OUT, "bushings.png")})
    mcp.call("screenshot", {"tab": 3, "view": "front", "section": "y:0", "width": 1400, "height": 700, "path": os.path.join(OUT, "bushings_section.png")})
    numbers = {"od": OD, "h": H, "dog": DOG, "guide": GUIDE, "guide_nominal": 0.5 * IN, "pilot": PILOT,
               "flange": FLANGE, "flange_t": FLANGE_T, "drill_h": DRILL_H, "drill_x": DRILL_X,
               "dog_wall": DOG_WALL, "guide_wall": GUIDE_WALL}
    with open(os.path.join(OUT, "mft_bushings.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
