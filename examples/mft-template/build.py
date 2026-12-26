"""A printed routing template for an MFT top, and the plugs that pin it
to pilot holes: a plate with a 3 x 3 block of 20 mm holes on the 96 mm
grid, the most that fits a 256 mm bed, and one more line of holes each
way, 64 from the middle line, for the top's outer rows, which sit 64
from the row inside them and 32 from the edge. It lies on the top over holes
already rough-bored to 5/8 in; a 1/2 in bearing-guided flush trim bit
runs round each template hole and leaves a 20 mm hole below it. A plug
fills a template hole and carries a 3/8 in bore on its centre, so a
3/8 pin through the plug into a 3/8 pilot hole in the work places the
template for the first holes; after that, dogs through the template
into finished holes place it (`examples/mft/README.md` has the bench).

    cargo build --release -p ok-mcp
    python3 examples/mft-template/build.py        # the document, the STL, pictures, numbers
    cargo test -p ok-render --test mft_template   # what CI runs

Frame, mm: the template's holes at (0, 32, 96, 192) in x and y, z up
from the work. Writes `out/mft_template.okpart`, `plate.stl` (the template
with four plugs standing in its windows, one print), PNGs and
`mft_template.json`.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# The grid.
PITCH = 96.0            # the MFT grid
N = 3                   # holes each way: 192 between the outer ones, all a 256 bed holds
EDGE_STEP = 64.0        # the top's outer row to the row inside it (the Paulk plans: 32 from the edge)
BORE = 20.1             # the template's holes: 20 plus 0.1, since printed holes come out a little under
# The plate.
MARGIN = 18.0           # hole centre to the plate's edge: 8 of plate past the hole, 228 overall. At 240 the
                        # slicer could not place it: the P1S keeps an 18 x 28 corner of its 256 bed for itself
T = 8.0                 # thick: the bit's bearing (about 5 tall) rides inside it with room to set the depth
CORNER = 6.0            # chamfer on the four corners
NOTCH = 2.0             # V notches in the edges on every row and column, to set the plate to pencil lines
# Round windows between the holes: less to print, a view of the work,
# and where the plugs print. Centre and diameter; each as big as leaves
# 15 of plate to the holes round it.
WINDOWS = [(144.0, 144.0, 60.0), (144.0, 64.0, 50.0), (64.0, 144.0, 50.0), (64.0, 64.0, 40.0)]
# The plug: flange down on the bed, body up.
PLUG = 19.9             # its body, in a template hole
PIN = 9.7               # its bore: 3/8 in (9.525) plus what a printed hole loses, for a 3/8 pin to slide
FLANGE = 26.0           # the flange that stops it dropping through
FLANGE_T = 2.0
PLUGS = 4               # two to pin the plate, two spare
MATERIAL = ("PLA", 1.24)

# Derived.
SPAN = (N - 1) * PITCH
LO, HI = -MARGIN, SPAN + MARGIN
SIDE = HI - LO
EDGE_LINE = PITCH - EDGE_STEP                       # the extra line: 64 from the middle line, 160 from the far one
LINES = sorted([i * PITCH for i in range(N)] + [EDGE_LINE])
GRID = [(x, y) for y in LINES for x in LINES]
WEB = min(((x - wx) ** 2 + (y - wy) ** 2) ** 0.5 - d / 2 - BORE / 2       # least plate between a hole and a window
          for wx, wy, d in WINDOWS for x, y in GRID)
PLUG_H = FLANGE_T + T                               # the body ends flush with the template's underside


def outline():
    """The plate in plan, counter-clockwise from the bottom left: four
    chamfered corners and a V notch on each row and column line."""
    lines = LINES

    def edge(a, b, along, fixed, inward):
        """Points along one edge from a to b with the notches between."""
        pts = []
        for c in (lines if b > a else lines[::-1]):
            s = 1 if b > a else -1
            trio = [(c - s * NOTCH, 0.0), (c, NOTCH), (c + s * NOTCH, 0.0)]
            pts += [(u, fixed + inward * d) if along == "x" else (fixed + inward * d, u) for u, d in trio]
        return pts

    return ([(LO + CORNER, LO)] + edge(LO, HI, "x", LO, 1) + [(HI - CORNER, LO), (HI, LO + CORNER)]
            + edge(LO, HI, "y", HI, -1) + [(HI, HI - CORNER), (HI - CORNER, HI)]
            + edge(HI, LO, "x", HI, -1) + [(LO + CORNER, HI), (LO, HI - CORNER)]
            + edge(HI, LO, "y", LO, 1) + [(LO, LO + CORNER)])


def area(pts):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))


def named(p, f, name):
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": {"name": MATERIAL[0], "density": MATERIAL[1]}})


def template(p):
    s = p.sketch("top", 0.0, "plate")
    p.polygon(s, outline())
    f = p.extrude(s, T, op="new", name="plate")
    s = p.sketch("top", T, "grid")
    for c in GRID:
        p.point(s, c)
    p.hole(s, BORE, name=f"template holes, {BORE:g} at {PITCH:g} and {EDGE_STEP:g}")
    for wx, wy, d in WINDOWS:
        s = p.sketch("top", T, f"window, {d:g}")
        p.point(s, (wx, wy))
        p.hole(s, d, name=f"window, {d:g}")
    named(p, f, f"routing template, {PITCH:g} and {EDGE_STEP:g}")


def plug(p):
    s = p.sketch("top", 0.0, "flange")
    p.circle(s, (0.0, 0.0), FLANGE / 2)
    f = p.extrude(s, FLANGE_T, op="new", name="flange")
    s = p.sketch("top", FLANGE_T, "body")
    p.circle(s, (0.0, 0.0), PLUG / 2)
    p.extrude(s, T, op="add", name=f"body, {PLUG:g}")
    s = p.sketch("top", PLUG_H, "bore")
    p.point(s, (0.0, 0.0))
    p.hole(s, PIN, name=f"pin bore, {PIN:g} for 3/8 in")
    named(p, f, "plug, 3/8 pin")


def instance(studio, name, x=0.0, y=0.0):
    return {"type": "add_instance", "studio": studio, "body": 0, "name": name, "fixed": True,
            "placement": {"position": {"x": x, "y": y, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}}


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "mft_template.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "mft_template"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "MFT routing template and pin plugs"},
                               {"type": "rename_tab", "tab": 1, "name": "template"},
                               {"type": "add_part_studio", "name": "plug"},
                               {"type": "add_assembly", "name": "print"}]})
    volumes = {}
    for tab, build in ((1, template), (2, plug)):
        p = Part(mcp, tab, str(tab))
        build(p)
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad
        b = r["bodies"][0]
        lo, hi = b["bounds"]
        volumes[tab] = b["volume"]
        print(f"tab {tab}: {b['name']}: x {lo['x']:.1f}..{hi['x']:.1f}, y {lo['y']:.1f}..{hi['y']:.1f}, z {lo['z']:.1f}..{hi['z']:.1f} mm, {b['volume'] / 1000:.1f} cm3")
    # The print: the template as drawn, and a plug standing flange down
    # in each window.
    ops = [instance(1, "template")] + [instance(2, f"plug {n + 1}", wx, wy) for n, (wx, wy, _) in enumerate(WINDOWS[:PLUGS])]
    mcp.call("apply", {"ops": ops, "tab": 3})
    print(mcp.call("export", {"tab": 3, "format": "stl", "path": os.path.join(OUT, "plate.stl")}))
    mcp.call("screenshot", {"tab": 1, "view": "top", "width": 1200, "height": 1200, "path": os.path.join(OUT, "template_top.png")})
    mcp.call("screenshot", {"tab": 2, "view": "-0.5,-0.6,0.6", "width": 900, "height": 900, "path": os.path.join(OUT, "plug.png")})
    mcp.call("screenshot", {"tab": 2, "view": "front", "section": "y:0", "width": 900, "height": 700, "path": os.path.join(OUT, "plug_section.png")})
    mcp.call("screenshot", {"tab": 3, "view": "-0.5,-0.6,0.6", "width": 1600, "height": 1100, "path": os.path.join(OUT, "print.png")})
    numbers = {"pitch": PITCH, "n": N, "bore": BORE, "margin": MARGIN, "side": SIDE, "t": T, "web": WEB, "edge_step": EDGE_STEP, "lines": LINES,
               "plug": PLUG, "pin": PIN, "pin_nominal": 0.375 * IN, "flange": FLANGE, "flange_t": FLANGE_T, "plug_h": PLUG_H,
               "plugs": PLUGS, "area": area(outline()), "windows": WINDOWS, "solid_volume": volumes[1] + PLUGS * volumes[2]}
    with open(os.path.join(OUT, "mft_template.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
