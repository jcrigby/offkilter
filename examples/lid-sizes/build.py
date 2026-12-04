"""Lid sizes: the Missing Piece lid on paper, to choose its size by eye.

The owner held the first printed tile (edge 10.56 mm, 51 mm across)
and found it larger than they would like. Each page here is one lid at
full size, trimmed to its square, with the leaning half-ellipse tile
at one edge length: print it, cut the square out, lay it on the box.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/build.py
    cargo test -p ok-render --test lid_sizes

Writes out/lid_sizes.okpart (one tab a lid), out/lids.pdf (one page a
lid, Letter, 1:1; the pages are joined with pypdf), out/lid_grey.pdf (the chosen lid with its gaps
black and its pieces in three greys), out/tiles.pdf (the
chosen lid's tiles drawn apart to saw one by one, the grain where
the tile's thin necks do best, on strips 1 13/16 in wide; drawn with reportlab), out/plan.pdf (36 such
lids mapped on one tiling, in four arrays), out/lid_sizes.png
(the chosen one) and out/lid_sizes.json.
"""
import collections
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from pypdf import PdfWriter  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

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
BORDER = 9.0                                    # what a printer will not print, and a little; four strips just fit
LINE = 0.15                                     # the cutting line's width: saw it away, half from each side
BAR = 100.0                                     # a length to check the print's scale by
MM = 72 / 25.4
# The batch plan: lids cut from one continuous tiling, so no two are alike.
PLAN, ARRAY = 6, 3                              # 6 x 6 lids, glued up as four arrays of 3 x 3 (the owner, 2026-12-04)
MARGIN = 0.25 * IN                              # between lids, everywhere the same: a saw's kerf and something to trim
COPIES = {0: (0.90, 0.90, 0.90), 1: (0.62, 0.62, 0.62), 2: (1.0, 0.75, 0.2), 3: (0.9, 0.3, 0.2), 4: (0.6, 0.2, 0.7)}
GREYS = (0.82, 0.58, 0.36)                      # the three shades of the grey lid: light, medium, dark (1 is white)
STRIP = (1 + 13 / 16) * IN                      # the wood: 1/4 in slices off the edge of 8/4 cherry, surfaced to 1 13/16 (the seller's listing, 2026-12-04)
NECK, THIN = 14.0, 8.0                          # mm: what is looked at as a neck at all, and what is ranked as a thin one


def turned(outline, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x * c - y * s, x * s + y * c) for x, y in outline]


def box(outline):
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    return max(xs) - min(xs), max(ys) - min(ys)


def inside(q, outline):
    c = False
    for i in range(len(outline)):
        (x1, y1), (x2, y2) = outline[i], outline[(i + 1) % len(outline)]
        if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def necks(outline):
    """The tile's necks: where two stretches of its edge come nearest across the wood.

    The edge is walked in 0.2 mm steps; from each step, the nearest
    point of the edge that is straight across wood and at least 2.5
    times as far round the edge as across. A neck is where that is
    least among its neighbours. Each is (width, middle, the angle of
    the line across it from x, degrees). Wood splits along the grain,
    so a neck is weakest with the grain along the line across it (0)
    and strongest with the grain through it (90).
    """
    pts = []
    for i in range(len(outline)):
        a, b = outline[i], outline[(i + 1) % len(outline)]
        n = max(1, int(math.dist(a, b) / 0.2))
        pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    cum = [0.0]
    for i in range(len(pts)):
        cum.append(cum[-1] + math.dist(pts[i], pts[(i + 1) % len(pts)]))
    near = []
    for i, p in enumerate(pts):
        best = (NECK, -1)
        for j, q in enumerate(pts):
            d = math.dist(p, q)
            round_ = abs(cum[i] - cum[j])
            if d < 1.0 or d >= best[0] or min(round_, cum[-1] - round_) < 2.5 * d:
                continue
            if all(inside((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f), outline) for f in (0.1, 0.3, 0.5, 0.7, 0.9)):
                best = (d, j)
        near.append(best)
    found = []
    for i, (d, j) in enumerate(near):
        if j < 0 or any(d > near[(i + e) % len(near)][0] for e in range(-15, 16)):
            continue
        mid = ((pts[i][0] + pts[j][0]) / 2, (pts[i][1] + pts[j][1]) / 2)
        if all(math.dist(mid, f[1]) > 1.5 for f in found):
            found.append((d, mid, math.degrees(math.atan2(pts[j][1] - pts[i][1], pts[j][0] - pts[i][0])) % 180))
    return sorted(found)


def to_grain(angle, grain=0.0):
    """Degrees between a neck's line across and the grain: 0 weakest, 90 strongest."""
    x = abs(angle - grain) % 180
    return min(x, 180 - x)


def effective(found, grain=0.0):
    """The thinnest neck, each counted as its width times the sine of its angle to the grain: a rough rank, not a strength."""
    return min(d * math.sin(math.radians(to_grain(a, grain))) for d, _, a in found if d < THIN)


def pattern(path, outline, count, title):
    """Pages of strips STRIP wide, the one tile along each, the grain along x. Returns tiles a page and pages."""
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    assert h < STRIP - 1.0, f"the tile is {h:.1f} across the grain and the strip {STRIP:.1f}"
    top = 12.0                                  # the title's strip
    cols = int((PAGE[0] - 2 * BORDER + APART) // (w + APART))
    rows = int((PAGE[1] - 2 * BORDER - top) // STRIP)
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
        y0 = PAGE[1] - BORDER - top
        # The strips' edges: cut the paper along them and lay each on its strip of wood.
        c.setLineWidth(0.1 * MM)
        c.setDash(3, 2)
        for r in range(rows + 1):
            c.line(BORDER * MM, (y0 - r * STRIP) * MM, x1 * MM, (y0 - r * STRIP) * MM)
        c.setDash()
        for r in range(rows):
            for k in range(cols):
                ox = BORDER + k * (w + APART) - min(xs)
                oy = y0 - r * STRIP - (STRIP - h) / 2 - h - min(ys)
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
    return cols * rows, sheets, cols


def loops_of(dxf):
    """The closed outlines in a top-view DXF of LINEs: one per piece, since no two pieces touch."""
    lines = [ln.strip() for ln in open(dxf)]
    segs, i = set(), 0
    while i < len(lines) - 1:
        if lines[i] == "0" and lines[i + 1] == "LINE":
            v, j = {}, i + 2
            while j < len(lines) - 1 and lines[j] != "0":
                v[lines[j]] = lines[j + 1]
                j += 2
            a = (round(float(v["10"]), 3), round(float(v["20"]), 3))
            b = (round(float(v["11"]), 3), round(float(v["21"]), 3))
            if a != b:
                segs.add((min(a, b), max(a, b)))
            i = j
        else:
            i += 1
    adj = collections.defaultdict(set)
    for a, b in segs:
        adj[a].add(b)
        adj[b].add(a)
    assert all(len(v) == 2 for v in adj.values()), "an outline does not close"
    seen, loops = set(), []
    for start in adj:
        if start in seen:
            continue
        loop, prev, cur = [start], None, start
        seen.add(start)
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in seen]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            loop.append(cur)
            seen.add(cur)
        loops.append(loop)
    return sorted(loops, key=lambda lp: (-round(max(q[1] for q in lp)), min(q[0] for q in lp)))


def centre(loop):
    """An outline's centroid."""
    a = cx = cy = 0.0
    for k in range(len(loop)):
        (x1, y1), (x2, y2) = loop[k], loop[(k + 1) % len(loop)]
        w = x1 * y2 - x2 * y1
        a, cx, cy = a + w, cx + (x1 + x2) * w, cy + (y1 + y2) * w
    return cx / (3 * a), cy / (3 * a)


def shades(loops, near):
    """A shade of three for every piece, with the least length of gap that has the same shade both sides.

    Three are not always enough (a map can need four), so this is a
    search for the least: every way of shading is tried, cut off as
    soon as it is no better than the best so far. Returns the shades,
    who faces whom across a gap, and the pairs left alike with the
    length of gap between them.
    """
    n = len(loops)
    share = {}
    for i in range(n):
        for j in range(i + 1, n):
            close = [p for p in loops[i] if any(math.dist(p, q) < near for q in loops[j])]
            if close:
                share[(i, j)] = sum(math.dist(close[k], close[k + 1]) for k in range(len(close) - 1) if math.dist(close[k], close[k + 1]) < 1.0)
    nb = [[j for j in range(n) if (min(i, j), max(i, j)) in share] for i in range(n)]
    best = [float("inf"), None]

    def place(k, got, cost):
        if cost >= best[0]:
            return
        if k == n:
            best[0], best[1] = cost, got[:]
            return
        for c in range(3):
            if k == 0 and c:
                break                           # the shades' names can be swapped: fix the first
            add = sum(share[(j, k)] for j in nb[k] if j < k and got[j] == c)
            got.append(c)
            place(k + 1, got, cost + add)
            got.pop()

    place(0, [], 0.0)
    got = best[1]
    alike = [(i, j, share[(i, j)]) for (i, j) in share if got[i] == got[j]]
    return got, nb, alike


def grey_lid(path, loops, shade, side, title):
    """The lid at 1:1 on an upright Letter page: the square black, so the gaps are, and the tiles in three greys, cut off at the square."""
    w, h = PAGE[1], PAGE[0]
    c = canvas.Canvas(path, pagesize=(w * MM, h * MM))
    ox, oy = (w - side) / 2, h - 40.0 - side
    c.setFont("Helvetica", 10)
    c.drawString(ox * MM, (h - 28) * MM, title)
    c.setFont("Helvetica", 8)
    c.drawString(ox * MM, (h - 33) * MM, "print at 100%; the black square should measure the lid's side")
    c.setFillGray(0)
    c.rect(ox * MM, oy * MM, side * MM, side * MM, stroke=0, fill=1)
    square = c.beginPath()
    square.rect(ox * MM, oy * MM, side * MM, side * MM)
    c.clipPath(square, stroke=0, fill=0)
    for lp, k in zip(loops, shade):
        c.setFillGray(GREYS[k])
        pth = c.beginPath()
        pth.moveTo((ox + lp[0][0]) * MM, (oy + lp[0][1]) * MM)
        for x, y in lp[1:]:
            pth.lineTo((ox + x) * MM, (oy + y) * MM)
        pth.close()
        c.drawPath(pth, stroke=0, fill=1)
    c.showPage()
    c.save()


def plan(mcp, side, edge):
    """The 6 x 6 plan: every whole tile, the lids it reaches and the arrays those are in.

    A tile reaching lids of two arrays cannot be shared without being
    cut before the glue-up, so it is made once for each array it
    reaches: twice, or three or four times where the arrays' corners
    meet. Returns the tiles' outlines in the plan's own millimetres
    (the first lid's corner at the origin) and what each reaches.
    """
    whole_side = PLAN * side + (PLAN - 1) * MARGIN
    loops, mids = {}, {}
    for whole in (True, False):
        tab = new_tab(mcp, {"type": "add_part_studio", "name": f"Plan, {PLAN} x {PLAN} lids, {'whole tiles' if whole else 'trimmed'}"})
        Part(mcp, tab, "plan").feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": 0},
                                        "width": whole_side, "height": whole_side, "edge": edge, "thickness": THICKNESS, "gap": GAP,
                                        "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": whole, "name": "Plan"})
        path = os.path.join(OUT, "plan.dxf")
        mcp.call("export", {"tab": tab, "format": "dxf", "view": "top", "path": path})
        loops[whole] = loops_of(path)
        mids[whole] = [centre(lp) for lp in loops[whole]]
        os.remove(path)
    # Slide the whole tiles onto the trimmed plan, whose corner is the origin.
    grid = {(round(x, 1), round(y, 1)) for x, y in mids[False]}
    full = max(range(len(loops[False])), key=lambda k: len(loops[False][k]))
    slide = max(((mids[False][full][0] - m[0], mids[False][full][1] - m[1]) for m in mids[True]),
                key=lambda d: sum((round(m[0] + d[0], 1), round(m[1] + d[1], 1)) in grid for m in mids[True]))
    tiles = []
    for lp in loops[True]:
        lp = [(x + slide[0], y + slide[1]) for x, y in lp]
        lids = sorted({(int(x // (side + MARGIN)), int(y // (side + MARGIN))) for x, y in lp
                       if 0 <= x < whole_side and 0 <= y < whole_side and x % (side + MARGIN) < side and y % (side + MARGIN) < side})
        arrays = sorted({(a // ARRAY, b // ARRAY) for a, b in lids})
        tiles.append({"outline": lp, "lids": lids, "arrays": arrays})
    return [t for t in tiles if t["lids"]], whole_side


def plan_map(path, tiles, side, whole_side, title, counts):
    """The plan on one upright Letter page, to scale: the tiles coloured by how many arrays need a copy."""
    w, h = PAGE[1], PAGE[0]
    k = (w - 2 * 14.0) / (whole_side + 60.0)
    c = canvas.Canvas(path, pagesize=(w * MM, h * MM))
    ox, oy = 14.0 + 30.0 * k, h - 34.0 - (whole_side + 30.0) * k
    c.setFont("Helvetica", 10)
    c.drawString(14 * MM, (h - 16) * MM, title)
    c.setLineWidth(0.1 * MM)
    for t in tiles:
        key = len(t["arrays"]) if len(t["arrays"]) > 1 else (1 if len(t["lids"]) > 1 else 0)
        c.setFillColorRGB(*COPIES[key])
        pth = c.beginPath()
        pth.moveTo((ox + t["outline"][0][0] * k) * MM, (oy + t["outline"][0][1] * k) * MM)
        for x, y in t["outline"][1:]:
            pth.lineTo((ox + x * k) * MM, (oy + y * k) * MM)
        pth.close()
        c.drawPath(pth, stroke=1, fill=1)
    c.setFillGray(0)
    for a in range(PLAN):
        for b in range(PLAN):
            x, y = a * (side + MARGIN), b * (side + MARGIN)
            c.setLineWidth(0.45 * MM)
            c.rect((ox + x * k) * MM, (oy + y * k) * MM, side * k * MM, side * k * MM, stroke=1, fill=0)
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString((ox + (x + side / 2) * k) * MM, (oy + (y + side / 2) * k - 1) * MM, f"{'ABCDEF'[a]}{PLAN - b}")
    y = oy - 12.0
    c.setFont("Helvetica", 8)
    for key, text in ((0, "inside one lid"), (1, "reaches two or more lids of one array: the saw that parts the lids splits it"),
                      (2, "reaches two arrays: made twice"), (3, "reaches three arrays: made three times"), (4, "reaches four arrays: made four times")):
        c.setFillColorRGB(*COPIES[key])
        c.rect(14 * MM, y * MM, 5 * MM, 3 * MM, stroke=1, fill=1)
        c.setFillGray(0)
        c.drawString(21 * MM, (y + 0.5) * MM, f"{counts[key]} tiles: {text}")
        y -= 5.0
    c.drawString(14 * MM, (y - 1) * MM, counts["line"])
    c.showPage()
    c.save()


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
    # The chosen lid as it would look: the gaps black, the tiles in three greys.
    # Drawn from the whole tiles and clipped to the square, so the small
    # corners of tiles that the trimmed lid's tab leaves out are there too.
    lid_tab = tab
    dxf_path = os.path.join(OUT, "lid.dxf")
    mcp.call("export", {"tab": lid_tab, "format": "dxf", "view": "top", "path": dxf_path})
    loops = loops_of(dxf_path)
    # A DXF's origin is its own drawing's corner, so the whole tiles are
    # slid to where the trimmed lid's tab has the same tiles: the slide
    # that lays the most whole tiles of the one on tiles of the other.
    mcp.call("export", {"tab": next(n["tab"] for n in numbers if (n["side_in"], n["edge"]) == CHOSEN),
                        "format": "dxf", "view": "top", "path": dxf_path})
    trimmed = [centre(lp) for lp in loops_of(dxf_path)]
    os.remove(dxf_path)
    mids = [centre(lp) for lp in loops]
    slide = max(((t[0] - m[0], t[1] - m[1]) for t in trimmed for m in mids),
                key=lambda d: sum(any(math.dist((m[0] + d[0], m[1] + d[1]), t) < 0.05 for t in trimmed) for m in mids))
    loops = [[(x + slide[0], y + slide[1]) for x, y in lp] for lp in loops]
    shade, facing, alike = shades(loops, GAP + 0.15)    # across a gap, not corner to corner where four meet
    grey_lid(os.path.join(OUT, "lid_grey.pdf"), loops, shade, side_in * IN,
             f"{side_in:g} in lid, tile edge {edge:g} mm, gap {GAP} mm in black")
    print(f"grey lid: {len(loops)} tiles, {[shade.count(k) for k in range(3)]} light, medium and dark; "
          f"alike across a gap: {[(i, j, round(d, 1)) for i, j, d in alike]}")
    grey = {"tab": lid_tab, "tiles": len(loops), "shade": shade, "facing": facing, "alike": alike,
            "centres": [centre(lp) for lp in loops], "slide": slide}
    tile = json.loads(mcp.call("spectre_tile", {"edge": edge, "curve": CURVE, "bulge": BULGE, "bit": BIT, "gap": GAP}))
    raw = [tuple(p) for p in tile["outline"]]
    # The grain is laid where the thin necks do best: every way round
    # is ranked, and the tile turned so the best one's grain is along x.
    rough = necks(raw)
    grain = max(range(180), key=lambda k: effective(rough, k))
    outline = turned(raw, -grain)
    length, wide = box(outline)
    per, sheets, cols = pattern(os.path.join(OUT, "tiles.pdf"), outline, count,
                                f"{side_in:g} in lid, tile edge {edge:g} mm, gap {GAP} mm: {count} tiles on 1 13/16 in strips")
    print(f"pattern: {count} whole tiles reach the {side_in:g} in square; {per} a sheet, {sheets} sheets; "
          f"tile {length:.2f} along the grain, {wide:.2f} across in a {STRIP:.2f} strip, {tile['area']:.1f} mm2; "
          f"a tile every {length + APART:.1f} of strip, {count * (length + APART) / IN:.0f} in of strip for the lid")
    found = necks(outline)
    for d, mid, ang in found:
        print(f"  neck {d:.2f} mm at ({mid[0]:.1f}, {mid[1]:.1f}), {to_grain(ang):.0f} degrees to the grain")
    fig, ax = plt.subplots(figsize=(8, 6.4), dpi=110)
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    for y in range(int(min(ys)) - 2, int(max(ys)) + 3, 2):
        ax.plot([min(xs) - 3, max(xs) + 3], [y, y], color="#e0d2b8", lw=0.8, zorder=0)
    ax.fill(xs, ys, facecolor="none", edgecolor="black", lw=1.2)
    for d, mid, ang in found:
        c, s_ = math.cos(math.radians(ang)) * d / 2, math.sin(math.radians(ang)) * d / 2
        colour = "#c0392b" if d < THIN and to_grain(ang) < 30 else "#d68910" if d < THIN and to_grain(ang) < 60 else "#1e8449"
        ax.plot([mid[0] - c, mid[0] + c], [mid[1] - s_, mid[1] + s_], color=colour, lw=3)
        ax.annotate(f"{d:.1f} mm, {to_grain(ang):.0f}\N{DEGREE SIGN}", mid, textcoords="offset points", xytext=(6, 6), fontsize=8, color=colour)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Edge {edge:g} mm tile, the grain (the faint lines) where the thin necks do best: each neck's width and its angle to the grain.\n"
                 "90\N{DEGREE SIGN} is the grain running through the neck, strong; 0\N{DEGREE SIGN} is the grain along the break, weak.", fontsize=8)
    fig.savefig(os.path.join(OUT, "necks.png"), bbox_inches="tight")
    # How the other ways of laying the tile on the board would do.
    ways = []
    for k in range(180):
        w = box(turned(outline, -k))
        ways.append({"grain": k, "along": w[0], "across": w[1], "effective": effective(found, k)})
    best = max(ways, key=lambda w: w["effective"])
    print(f"  thinnest neck as the grain leaves it: {ways[0]['effective']:.2f} mm here; at best {best['effective']:.2f} "
          f"with the grain {best['grain']} degrees round ({best['along']:.1f} x {best['across']:.1f}); at worst {min(w['effective'] for w in ways):.2f}")
    chosen = {"tab": tab, "side_in": side_in, "edge": edge, "tiles": count, "per_sheet": per, "sheets": sheets,
              "long": length, "wide": wide, "strip": STRIP, "pitch": length + APART, "along_strip": cols, "area": tile["area"], "apart": APART, "outline": outline,
              "necks": [{"width": d, "at": mid, "angle": ang, "to_grain": to_grain(ang)} for d, mid, ang in found],
              "effective": ways[0]["effective"], "ways": ways}
    mcp.call("screenshot", {"tab": numbers[-1]["tab"], "view": "top", "width": 800, "height": 800, "path": os.path.join(OUT, "lid_sizes.png")})
    # The batch plan and its map.
    side_in, edge = CHOSEN
    tiles, whole_side = plan(mcp, side_in * IN, edge)
    counts = {key: 0 for key in COPIES}
    for t in tiles:
        counts[len(t["arrays"]) if len(t["arrays"]) > 1 else (1 if len(t["lids"]) > 1 else 0)] += 1
    made = sum(len(t["arrays"]) for t in tiles)
    per_array = {f"{a},{b}": sum((a, b) in [tuple(x) for x in t["arrays"]] for t in tiles) for a in range(PLAN // ARRAY) for b in range(PLAN // ARRAY)}
    lids_n = PLAN * PLAN
    counts["line"] = (f"{len(tiles)} tiles in the plan; {made} to saw for the four arrays ({made / lids_n:.1f} a lid), "
                      f"against {lids_n * count} for {lids_n} lids made singly")
    plan_map(os.path.join(OUT, "plan.pdf"), tiles, side_in * IN, whole_side,
             f"{PLAN} x {PLAN} lids of {side_in:g} in from one tiling, tile edge {edge:g} mm, {MARGIN:.2f} mm between lids, four arrays of {ARRAY} x {ARRAY}", counts)
    print("plan:", counts["line"], {k: v for k, v in counts.items() if k != "line"}, per_array)
    batch = {"lids": lids_n, "margin": MARGIN, "side": whole_side, "tiles": len(tiles), "made": made, "singly": lids_n * count,
             "by_reach": {str(k): v for k, v in counts.items() if k != "line"}, "per_array": per_array,
             "reach": [{"lids": t["lids"], "arrays": t["arrays"]} for t in tiles]}
    with open(os.path.join(OUT, "lid_sizes.json"), "w") as f:
        json.dump({"thickness": THICKNESS, "gap": GAP, "bulge": BULGE, "bit": BIT, "lids": numbers, "grey": grey, "pattern": chosen, "plan": batch}, f, indent=1)


if __name__ == "__main__":
    main()
