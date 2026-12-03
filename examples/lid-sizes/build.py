"""Lid sizes: the Missing Piece lid on paper, to choose its size by eye.

The owner held the first printed tile (edge 10.56 mm, 51 mm across)
and found it larger than they would like. Each page here is one lid at
full size, trimmed to its square, with the leaning half-ellipse tile
at one edge length: print it, cut the square out, lay it on the box.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/build.py
    cargo test -p ok-render --test lid_sizes

Writes out/lid_sizes.okpart (one tab a lid), out/lids.pdf (one page a
lid, Letter, 1:1; the pages are joined with pypdf), out/lid_sizes.png
(the chosen middle one) and out/lid_sizes.json.
"""
import json
import os
import sys

from pypdf import PdfWriter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
# The pages, in order: the lid's side in inches and the tile's edge in
# mm. The six the owner asked for first, then the one between them.
LIDS = [(3.5, 8.5), (3.5, 9.5), (3.5, 10.5), (4.0, 8.5), (4.0, 9.5), (4.0, 10.5), (3.75, 9.0)]
THICKNESS = 6.35                                # 1/4 in, as the tile gauge
CURVE, BULGE = "ellipse", 0.4                   # the leaning half ellipse, as the stick sled's tile
GAP = 0.7                                       # between tiles: chosen for its look and for tiles as buttons
BIT = 3.175                                     # the inside corners' rounding, a 1/8 in bit's
ACROSS = 50.781856981688186 / 10.56             # the tile's longest size over its edge (stick-sled/out/sled.json)
SHEET = "Letter"                                # the owner's paper


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "lid_sizes.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "lid_sizes"})
    numbers, pages = [], PdfWriter()
    for i, (side_in, edge) in enumerate(LIDS):
        side = side_in * IN
        name = f"{side_in:g} in, edge {edge:g}"
        tab = 1 if i == 0 else new_tab(mcp, {"type": "add_part_studio", "name": name})
        lid = Part(mcp, tab, name)
        if i == 0:
            lid.apply({"type": "rename_tab", "tab": 1, "name": name})
        lid.feature(
            {
                "type": "add_spectre",
                "plane": {"type": "standard", "base": "top", "offset": 0},
                "width": side,
                "height": side,
                "edge": edge,
                "thickness": THICKNESS,
                "gap": GAP,
                "curve": CURVE,
                "bulge": BULGE,
                "bit": BIT,
                "whole": False,
                "name": "Lid",
            }
        )
        report = lid.report()
        if report["features"][0].get("error"):
            raise RuntimeError(report["features"][0]["error"])
        pieces = [b for b in report["bodies"] if b["name"].startswith("Piece ")]
        wood = sum(b["volume"] for b in pieces) / THICKNESS
        print(f"{name}: {len(pieces)} pieces, {wood / 100:.1f} of {side * side / 100:.1f} cm2 is wood, tile {edge * ACROSS:.1f} across")
        page = os.path.join(OUT, f"page{i}.pdf")
        mcp.call("export", {"tab": tab, "format": "pdf", "views": ["top"], "scale": 1.0, "sheet": SHEET, "parts": False,
                            "note": f"{side_in:g} in lid ({side:.1f} mm), tile edge {edge:g} mm ({edge * ACROSS:.0f} across), gap {GAP} mm; print at 100%",
                            "path": page})
        pages.append(page)
        os.remove(page)
        numbers.append({"tab": tab, "side_in": side_in, "side": side, "edge": edge, "across": edge * ACROSS,
                        "pieces": len(pieces), "wood": wood})
    pages.write(os.path.join(OUT, "lids.pdf"))
    mcp.call("screenshot", {"tab": numbers[-1]["tab"], "view": "top", "width": 800, "height": 800, "path": os.path.join(OUT, "lid_sizes.png")})
    with open(os.path.join(OUT, "lid_sizes.json"), "w") as f:
        json.dump({"thickness": THICKNESS, "gap": GAP, "bulge": BULGE, "bit": BIT, "lids": numbers}, f, indent=1)


if __name__ == "__main__":
    main()
