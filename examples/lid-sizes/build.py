"""Lid sizes: the Missing Piece lid on paper, to choose its size by eye.

The owner held the first printed tile (edge 10.56 mm, 51 mm across)
and found it larger than they would like. Each page here is one lid at
full size, trimmed to its square, with the leaning half-ellipse tile
at one edge length: print it, cut the square out, lay it on the box.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/build.py
    cargo test -p ok-render --test lid_sizes

Writes out/lid_sizes.okpart (one tab a lid), out/lids.pdf (one page a
lid, Letter, 1:1; the pages are joined with pypdf), out/tiles.pdf (the
chosen lid's tiles drawn apart to saw one by one, the grain along
each tile's longest size; drawn with reportlab), out/lid_sizes.png
(the chosen one) and out/lid_sizes.json.
"""
import json
import math
import os
import sys

from pypdf import PdfWriter
from reportlab.pdfgen import canvas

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
# The sawing pattern: the tiles of one lid drawn apart, each cut on its
# own from the same stock, so the gap is the drawing's and not a kerf's.
CHOSEN = (3.75, 9.0)                            # "split the difference" (the owner, 2026-12-03)
PAGE = (279.4, 215.9)                           # Letter on its side, mm; the grain runs along the long way
APART = 7.0                                     # between tiles on the page: room to saw in and turn round
BORDER = 12.0                                   # what a printer will not print, and a little
LINE = 0.15                                     # the cutting line's width: saw it away, half from each side
BAR = 100.0                                     # a length to check the print's scale by
MM = 72 / 25.4


def long_way(outline):
    """The outline turned so its two farthest points lie along x, and their distance."""
    a, b = max(((p, q) for p in outline for q in outline), key=lambda pq: math.dist(*pq))
    t = -math.atan2(b[1] - a[1], b[0] - a[0])
    c, s = math.cos(t), math.sin(t)
    return [(x * c - y * s, x * s + y * c) for x, y in outline], math.dist(a, b)


def pattern(path, outline, count, title):
    """Pages of the one tile, all the same way round, the grain along x. Returns tiles a page."""
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    top = 14.0                                  # the title's strip
    cols = int((PAGE[0] - 2 * BORDER + APART) // (w + APART))
    rows = int((PAGE[1] - 2 * BORDER - top + APART) // (h + APART))
    c = canvas.Canvas(path, pagesize=(PAGE[0] * MM, PAGE[1] * MM))
    n, sheets = 0, -(-count // (cols * rows))
    for sheet in range(sheets):
        c.setFont("Helvetica", 9)
        c.drawString(BORDER * MM, (PAGE[1] - BORDER - 4) * MM, f"{title}  ·  sheet {sheet + 1} of {sheets}  ·  print at 100%")
        c.setLineWidth(0.3 * MM)
        x1 = PAGE[0] - BORDER
        c.line((x1 - BAR) * MM, (PAGE[1] - BORDER - 3) * MM, x1 * MM, (PAGE[1] - BORDER - 3) * MM)
        for x in (x1 - BAR, x1):
            c.line(x * MM, (PAGE[1] - BORDER - 5) * MM, x * MM, (PAGE[1] - BORDER - 1) * MM)
        c.setFont("Helvetica", 7)
        c.drawRightString(x1 * MM, (PAGE[1] - BORDER - 9) * MM, f"{BAR:.0f} mm, and the grain's way")
        for r in range(rows):
            for k in range(cols):
                ox = BORDER + k * (w + APART) - min(xs)
                oy = PAGE[1] - BORDER - top - (r + 1) * h - r * APART - min(ys)
                c.setLineWidth(LINE * MM)
                path_ = c.beginPath()
                path_.moveTo((ox + outline[0][0]) * MM, (oy + outline[0][1]) * MM)
                for x, y in outline[1:]:
                    path_.lineTo((ox + x) * MM, (oy + y) * MM)
                path_.close()
                c.drawPath(path_)
                n += 1
                c.setFont("Helvetica", 6)
                c.drawCentredString(ox * MM, (oy - 1) * MM, str(n) if n <= count else "spare")
        c.showPage()
    c.save()
    return cols * rows, sheets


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
    # The chosen lid's tiles drawn apart. Every tile is the same shape
    # the same way up, so the pattern is one outline many times: as many
    # as there are whole tiles reaching the lid's square.
    side_in, edge = CHOSEN
    tab = new_tab(mcp, {"type": "add_part_studio", "name": f"{side_in:g} in, edge {edge:g}, whole tiles"})
    whole = Part(mcp, tab, "whole")
    whole.feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": 0},
                   "width": side_in * IN, "height": side_in * IN, "edge": edge, "thickness": THICKNESS, "gap": GAP,
                   "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": True, "name": "Lid"})
    count = len([b for b in whole.report()["bodies"] if b["name"].startswith("Piece ")])
    tile = json.loads(mcp.call("spectre_tile", {"edge": edge, "curve": CURVE, "bulge": BULGE, "bit": BIT, "gap": GAP}))
    outline, length = long_way([tuple(p) for p in tile["outline"]])
    per, sheets = pattern(os.path.join(OUT, "tiles.pdf"), outline, count,
                          f"{side_in:g} in lid, tile edge {edge:g} mm, gap {GAP} mm: {count} tiles")
    ys = [p[1] for p in outline]
    print(f"pattern: {count} whole tiles reach the {side_in:g} in square; {per} a sheet, {sheets} sheets; "
          f"tile {length:.2f} long, {max(ys) - min(ys):.2f} across the grain, {tile['area']:.1f} mm2")
    chosen = {"tab": tab, "side_in": side_in, "edge": edge, "tiles": count, "per_sheet": per, "sheets": sheets,
              "long": length, "wide": max(ys) - min(ys), "area": tile["area"], "apart": APART, "outline": outline}
    mcp.call("screenshot", {"tab": numbers[-1]["tab"], "view": "top", "width": 800, "height": 800, "path": os.path.join(OUT, "lid_sizes.png")})
    with open(os.path.join(OUT, "lid_sizes.json"), "w") as f:
        json.dump({"thickness": THICKNESS, "gap": GAP, "bulge": BULGE, "bit": BIT, "lids": numbers, "pattern": chosen}, f, indent=1)


if __name__ == "__main__":
    main()
