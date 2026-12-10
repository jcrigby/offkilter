"""Lid sizes: the Missing Piece lid on paper, to choose its size by eye.

The owner held the first printed tile (edge 10.56 mm, 51 mm across)
and found it larger than they would like. Each page here is one lid at
full size, trimmed to its square, with the leaning half-ellipse tile
at one edge length: print it, cut the square out, lay it on the box.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/build.py
    cargo test -p ok-render --test lid_sizes

Writes out/lid_sizes.okpart (one tab a lid), out/lids.pdf (one page a
lid, Letter, 1:1; the pages are joined with pypdf), and then, for the lid
as it stands since the owner held a print of the last page's (3 1/4 in
over a butt-joined frame routed to 3/16 in, see LID below): out/lid_grey.pdf (the lid with its frame, its gaps
black and its pieces in three greys), out/tiles.pdf (the
chosen lid's tiles drawn apart to saw one by one, the grain where
the tile's thin necks do best, two rows on a 4 in board; drawn with reportlab), out/plan.pdf (24 such
lids mapped on one tiling, in four arrays of six), out/plan_grey.pdf (the
24 as they would look, in the three greys), out/lid_sizes.png
(the chosen one) and out/lid_sizes.json. `sample.py` beside this
draws the chosen lid as a print to hold.

The document's last tab is the stack under that lid as solids (the
owner, 2026-12-10: "Carry the stack into build.py"): the six layers of
`stack.py`, made from the plan it writes into out/stack.json, with
out/stack_iso.png, stack_cut.png and stack_under.png. `stack.py` needs
`mesh.py`'s and `movie.py`'s output, which need this script's, so on a
bare tree this script is run again after them; the tab is left out,
with a line saying so, when there is no plan yet.
"""
import collections
import json
import math
import os
import random
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from pypdf import PdfWriter  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, clip_to, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
# The pages, in order: the lid's side in inches and the tile's edge in
# mm. The six the owner asked for first, then the one between them.
LIDS = [(3.5, 8.5), (3.5, 9.5), (3.5, 10.5), (4.0, 8.5), (4.0, 9.5), (4.0, 10.5), (3.75, 9.0)]
THICKNESS = 5 * IN / 32                         # every tile, in the field or out of it: three layers of 1/16 in veneer glued up and sanded to halfway between 3/16 and 1/8 in (the owner, 2026-12-05, on seeing 1/8 in field tiles drawn under 3/16 in ones: "visually unappealing"; 1/8 in, 3/16 in and solid 1/4 in before)
LOOSE = THICKNESS                               # the three that are not in the field: one in the hidden compartment, and two glued on top of the field as if set down there, fastened through drilled holes to the mechanism. The same thickness as the field's, so they look like its tiles
CURVE, BULGE = "ellipse", 0.4                   # the leaning half ellipse, as the stick sled's tile
PAGE_GAP, PAGE_BIT = 0.7, 3.175                 # the paper pages' gap and inside corners, as they were when the owner chose from them
# The lid as it stands (the owner, 2026-12-05, after holding the print
# of the 3.75 in one): 3 1/4 in over all with a frame round the field
# of tiles, the 9 mm tile scaled down by as much as the frame's window
# is smaller than 3.75 in, and every gap 0.5 mm, between tiles and
# between the field and the frame. The frame is made of 1/4 in sticks,
# not mitred, two the lid's length and two butted between them (so a
# later lid's field and short ends can slide between the long sides),
# and then its window is routed 1/16 in wider all round with a round
# bit: the sides come out 3/16 in, the window's corners round, and the
# frame looks cut from one piece. The field's corners are rounded to match.
LID, STICK, BEZEL = 3.25 * IN, 0.25 * IN, 3 * IN / 16  # over all; the frame's sticks as glued up; its sides once the window is routed
FLOOR = IN / 8                                  # the lid's floor, which the field is glued to; where a tile is out, the floor shows, bare
INSET = STICK - THICKNESS                       # how far the floor is let up into the 1/4 in frame: 3/32 in, which is what brings the field flush with the frame's top (the owner said flush, and "inset just 1/16" when the tiles were to be 1/8 in). The floor's other 1/32 in stands below the frame
ROUT = STICK - BEZEL                            # what the router takes off the sticks' inner edges
CORNER = 3 * IN / 32                            # the window's corner radius: a 3/16 in bit's. The number is mine: the owner said "a rounded bit", saw 1/8 in drawn and asked for "a bit tighter" (2026-12-05). Up to 0.21 in the 1/4 in sticks have the wood for it
CHAMFER = 3 * IN / 64                           # on the frame's top outside edge and on its four upright corners (the owner asked for the chamfers, 2026-12-05; the size is mine)
EASE = 0.6                                      # the chamfer on every tile's top edge and on the frame's top inside edge: the owner asked for more than the 0.4 mm roundover, which did not show; the number is mine
GAP = 0.5                                       # between tiles and between the field and the frame
WINDOW = LID - 2 * BEZEL                        # the frame's opening
FIELD = WINDOW - 2 * GAP                        # the square the tiling is trimmed to, its corners then rounded CORNER - GAP
SCALE = WINDOW / (3.75 * IN)                    # what the tile is scaled by, from the lid that was printed
EDGE = 9.0 * SCALE                              # 6.9 mm
BIT = 3.175 * SCALE                             # the inside corners' rounding, scaled with the tile
ACROSS = 50.781856981688186 / 10.56             # the tile's longest size over its edge (stick-sled/out/sled.json)
SHEET = "Letter"                                # the owner's paper
# The sawing pattern: the tiles of one lid drawn apart, each cut on its
# own from the same stock, so the gap is the drawing's and not a kerf's.
PAGE = (279.4, 215.9)                           # Letter on its side, mm; the grain runs along the long way
BORDER = 9.0                                    # what a printer will not print, and a little; four strips just fit
LINE = 0.15                                     # the cutting line's width: saw it away, half from each side
BAR = 100.0                                     # a length to check the print's scale by
MM = 72 / 25.4
# The batch plan: lids cut from one continuous tiling, so no two are alike.
PLAN, ARRAY = (6, 4), (3, 2)                    # lids across and down, and how many of them an array: 24 lids as four arrays of six, five numbered boxes to sell and one over in each (the owner, 2026-12-05; 36 as four of 3 x 3, then three of 6 x 2, before)
MARGIN = 0.5 * IN                               # between lids on the grid: a kerf and something to trim. 1/2 in so that a lid nudged 1/8 in toward another nudged 1/8 in still has 1/4 in (the owner, 2026-12-05; 3/8 in with a 1/16 in nudge before, 1/4 in at first); to be checked by slicing one (docs/TO-VERIFY.md)
COPIES = {0: (0.90, 0.90, 0.90), 1: (0.62, 0.62, 0.62), 2: (1.0, 0.75, 0.2), 3: (0.9, 0.3, 0.2), 4: (0.6, 0.2, 0.7)}
GREYS = (0.82, 0.58, 0.36)                      # the three shades of the grey lid: light, medium, dark (1 is white)
BOARD = (4 * IN, 24 * IN)                       # the blank the pattern is drawn for: 4 in wide and 24 long, as Ocooch's boards were; the three-layer veneer blanks' size is the owner's to say once they have glued one up
NUDGE, NUDGE_STEP, TINY = IN / 8, IN / 64, 60.0 * SCALE ** 2  # each lid may move this far each way from its place on the grid, tried in these steps, to cut fewer tiles down to under TINY mm2 (the owner, 2026-12-05); the margin is never under MARGIN - 2 NUDGE. NUDGE 0 is the plain grid
ROWS, ALONG, SECTIONS = 2, 18, 3                # tiles across the board and along it, and the pieces of paper that cover its length
NECK, THIN = 14.0 * SCALE, 8.0 * SCALE                          # mm: what is looked at as a neck at all, and what is ranked as a thin one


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
    """Pages of the board's width, the tile in ROWS rows along it, the grain along x.

    A page is upright Letter and holds two sections, each the board's
    whole width and a third of its length: three sections end to end
    cover a board. The tiles sit half a gap in from a section's ends,
    so the spacing carries on across the joins. Returns tiles a page,
    pages, and tiles along a board.
    """
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    pw, ph = PAGE[1], PAGE[0]
    pitch = BOARD[1] / ALONG                    # a tile every this much of board
    between = (BOARD[0] - ROWS * h) / (ROWS + 1)  # wood at each edge and between the rows
    cols = ALONG // SECTIONS
    section = BOARD[1] / SECTIONS
    assert pitch - w > 4.0 and between > 4.0, f"{pitch - w:.1f} between tiles along the board, {between:.1f} across"
    assert cols * pitch - (pitch - w) < pw - 2 * 8.0, "the tiles of a section do not fit the paper's width"
    top = 14.0                                  # the title's strip
    per_page = int((ph - BORDER - top) // BOARD[0])
    c = canvas.Canvas(path, pagesize=(pw * MM, ph * MM))
    n, sheets = 0, -(-count // (cols * ROWS * per_page))
    x0 = (pw - section) / 2                     # the section's end, a little inside the paper's edge
    for sheet in range(sheets):
        c.setFont("Helvetica", 8)
        c.drawString(BORDER * MM, (ph - BORDER - 3) * MM, f"{title}  ·  sheet {sheet + 1} of {sheets}  ·  print at 100%")
        c.setFont("Helvetica", 7)
        c.drawString(BORDER * MM, (ph - BORDER - 7) * MM,
                     f"Each dashed box is the board's {BOARD[0] / IN:g} in width and {section / IN:g} in of its length: {SECTIONS} end to end cover a {BOARD[1] / IN:g} in board, {ALONG * ROWS} tiles.")
        c.setLineWidth(0.3 * MM)
        x1 = pw - BORDER
        c.line((x1 - BAR) * MM, (ph - BORDER - 10) * MM, x1 * MM, (ph - BORDER - 10) * MM)
        for x in (x1 - BAR, x1):
            c.line(x * MM, (ph - BORDER - 12) * MM, x * MM, (ph - BORDER - 8) * MM)
        c.drawRightString((x1 - BAR - 2) * MM, (ph - BORDER - 11) * MM, f"{BAR:.0f} mm, and the grain's way")
        y0 = ph - BORDER - top
        for r in range(per_page):
            yb = y0 - (r + 1) * BOARD[0] - r * 4.0   # the section's lower edge; a little paper between the two
            # The board's edges and the section's ends: cut the paper on them.
            c.setLineWidth(0.1 * MM)
            c.setDash(3, 2)
            c.rect(x0 * MM, yb * MM, section * MM, BOARD[0] * MM, stroke=1, fill=0)
            c.setDash()
            for row in range(ROWS):
                for k in range(cols):
                    ox = x0 + (k + 0.5) * pitch - w / 2 - min(xs)
                    oy = yb + between + row * (h + between) - min(ys)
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
    return cols * ROWS * per_page, sheets, ALONG, pitch, between


def layout(mcp, side, edge, whole=True):
    """The tiles a square board reaches, flat, from `spectre_layout`: outlines in the board's millimetres."""
    wide, high = side if isinstance(side, tuple) else (side, side)
    r = json.loads(mcp.call("spectre_layout", {"width": wide, "height": high, "edge": edge, "gap": GAP, "curve": CURVE,
                                               "bulge": BULGE, "bit": BIT, "whole": whole}))
    return [[tuple(q) for q in piece["outline"]] for piece in r["pieces"]]


def centre(loop):
    """An outline's centroid."""
    a = cx = cy = 0.0
    for k in range(len(loop)):
        (x1, y1), (x2, y2) = loop[k], loop[(k + 1) % len(loop)]
        w = x1 * y2 - x2 * y1
        a, cx, cy = a + w, cx + (x1 + x2) * w, cy + (y1 + y2) * w
    return cx / (3 * a), cy / (3 * a)


def facing(loops, near):
    """Which tiles face which across a gap, and along what length of it: {(i, j): mm}, i < j."""
    cells = collections.defaultdict(list)
    for i, lp in enumerate(loops):
        for k, (x, y) in enumerate(lp):
            cells[(int(x // near), int(y // near))].append((i, k))
    close = collections.defaultdict(set)        # (i, j) -> the points of i near j
    for i, lp in enumerate(loops):
        for k, (x, y) in enumerate(lp):
            cx, cy = int(x // near), int(y // near)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j, m in cells.get((cx + dx, cy + dy), ()):
                        if j > i and math.dist((x, y), loops[j][m]) < near:
                            close[(i, j)].add(k)
    share = {}
    for (i, j), ks in close.items():
        lp = loops[i]
        share[(i, j)] = sum(math.dist(lp[k], lp[(k + 1) % len(lp)]) for k in ks if (k + 1) % len(lp) in ks)
    return share


def shades(loops, near):
    """A shade of three for every tile, with little or no length of gap that has the same shade both sides.

    Three are not always enough (a map can need four). Up to thirty
    tiles every shading is tried, cut off as soon as it is no better
    than the best so far, and the answer is the least there is. Past
    that the shading is annealed: a tile and a shade are picked at
    random, a change for the better always taken and one for the
    worse less and less often, from four seeded starts, and the best
    seen is kept: good, and the same every time, but not proved the
    least. Returns the shades,
    who faces whom, and the pairs left alike with the length of gap
    between them.
    """
    n = len(loops)
    share = facing(loops, near)
    nb = [[] for _ in range(n)]
    for (i, j), d in share.items():
        nb[i].append((j, d))
        nb[j].append((i, d))

    def cost(got):
        return sum(d for (i, j), d in share.items() if got[i] == got[j])

    if n <= 30:
        best = [float("inf"), None]

        def place(k, got, sofar):
            if sofar >= best[0]:
                return
            if k == n:
                best[0], best[1] = sofar, got[:]
                return
            for c in range(3):
                if k == 0 and c:
                    break                       # the shades' names can be swapped: fix the first
                add = sum(d for j, d in nb[k] if j < k and got[j] == c)
                got.append(c)
                place(k + 1, got, sofar + add)
                got.pop()

        place(0, [], 0.0)
        got = best[1]
    else:
        got, least = None, float("inf")
        for seed in range(4):
            rng = random.Random(seed)
            trial = [rng.randrange(3) for _ in range(n)]
            now = cost(trial)
            kept, kept_cost = trial[:], now
            heat = 6.0                          # mm of gap: a worse step this size is taken about a third of the time
            for step in range(150 * n):
                i, c = rng.randrange(n), rng.randrange(3)
                if c == trial[i]:
                    continue
                delta = sum(d for j, d in nb[i] if trial[j] == c) - sum(d for j, d in nb[i] if trial[j] == trial[i])
                if delta <= 0 or rng.random() < math.exp(-delta / heat):
                    trial[i], now = c, now + delta
                    if now < kept_cost - 1e-9:
                        kept, kept_cost = trial[:], now
                heat = max(0.05, heat * (1 - 4.0 / (150 * n)))
            if kept_cost < least:
                got, least = kept, kept_cost
    alike = [(i, j, d) for (i, j), d in sorted(share.items()) if got[i] == got[j]]
    return got, [sorted(j for j, _ in nb[i]) for i in range(n)], alike


def rounded(lo, hi, r, steps=8):
    """The square from lo to hi both ways with its corners rounded r, as a polygon."""
    out = []
    for k, (cx, cy) in enumerate(((hi - r, hi - r), (lo + r, hi - r), (lo + r, lo + r), (hi - r, lo + r))):
        for i in range(steps + 1):
            t = math.radians(90 * k + 90 * i / steps)
            out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out


def frame(steps=8, inside=0.0, wider=0.0):
    """The frame's four sticks about a field whose corner is the origin, as routed: (name, outline, length).

    The long sides run the lid's whole length along x and the short
    ends butt between them on the 1/4 in sticks' line, which is ROUT
    inside the routed window; so each rounded corner of the window is
    part long side and part short end. The lid's four upright corners
    are chamfered CHAMFER. `inside` and `wider` draw the frame's
    outside that much in and its window that much wider, the joints
    staying where they are: the slices of a chamfered top.
    """
    w0, w1 = -GAP - wider, FIELD + GAP + wider  # the window
    o0, o1 = -GAP - BEZEL + inside, FIELD + GAP + BEZEL - inside    # the lid
    j0, j1 = -GAP + ROUT, FIELD + GAP - ROUT    # the joints
    r, mid = CORNER + wider, (w0 + w1) / 2
    c = max(0.0, CHAMFER - inside * (2.0 - math.sqrt(2.0)))    # the upright chamfer's leg, on a square drawn `inside` in
    tj = 180.0 + math.degrees(math.asin((w0 + r - j0) / r))    # where the joint crosses the corner's arc
    arc = lambda a, b: [(w0 + r + r * math.cos(math.radians(a + (b - a) * i / steps)), w0 + r + r * math.sin(math.radians(a + (b - a) * i / steps))) for i in range(steps + 1)]
    fx = lambda pts: [(2 * mid - x, y) for x, y in reversed(pts)]
    fy = lambda pts: [(x, 2 * mid - y) for x, y in reversed(pts)]
    below = [(o0, o0 + c), (o0 + c, o0), (o1 - c, o0), (o1, o0 + c), (o1, j0)] + fx(arc(270, tj)) + arc(270, tj) + [(o0, j0)]
    left = [(o0, j0)] + arc(tj, 180) + fy(arc(tj, 180)) + [(o0, j1)]
    long, short = FIELD + 2 * GAP + 2 * BEZEL, j1 - j0
    return [("frame, long side below", below, long), ("frame, long side above", fy(below), long),
            ("frame, short end left", left, short), ("frame, short end right", fx(left), short)]


def trace(c, pts, ox, oy, k=1.0):
    pth = c.beginPath()
    pth.moveTo((ox + pts[0][0] * k) * MM, (oy + pts[0][1] * k) * MM)
    for x, y in pts[1:]:
        pth.lineTo((ox + x * k) * MM, (oy + y * k) * MM)
    pth.close()
    return pth


def grey_lid(path, loops, shade, side, title):
    """The lid at 1:1 on an upright Letter page: the window black, so the gaps are, the tiles in three greys cut off at the field's rounded square, and the frame's four sticks round it with their butt joints."""
    w, h = PAGE[1], PAGE[0]
    c = canvas.Canvas(path, pagesize=(w * MM, h * MM))
    ox, oy = (w - side) / 2, h - 40.0 - BEZEL - GAP - side
    c.setFont("Helvetica", 10)
    c.drawString(20 * MM, (h - 22) * MM, title)
    c.setFont("Helvetica", 8)
    c.drawString(20 * MM, (h - 27) * MM, f"print at 100%; the frame should measure {LID:.2f} mm ({LID / IN:g} in) over all and its opening {WINDOW:.2f}.")
    c.drawString(20 * MM, (h - 31) * MM, f"The frame is {STICK / IN:g} in sticks, the long sides the lid's whole length and the short ends butted between them; "
                 f"the window is then routed {ROUT:.2f} mm wider all round, its corners {CORNER:.2f} mm round.")
    c.setFillGray(0)
    c.drawPath(trace(c, rounded(-GAP, side + GAP, CORNER), ox, oy), stroke=0, fill=1)
    c.setLineWidth(0.1 * MM)
    c.setStrokeGray(0)
    for _, pts, _ in frame():
        c.setFillGray(0.70)
        c.drawPath(trace(c, pts, ox, oy), stroke=1, fill=1)
    c.clipPath(trace(c, rounded(0.0, side, CORNER - GAP), ox, oy), stroke=0, fill=0)
    for lp, k in zip(loops, shade):
        c.setFillGray(GREYS[k])
        c.drawPath(trace(c, lp, ox, oy), stroke=0, fill=1)
    c.showPage()
    c.save()


def partials(loops, boxes, x0, y0, side):
    """What of each tile lies in the square at (x0, y0), for the tiles the square's edge cuts: areas, mm2."""
    square = [(x0, y0), (x0 + side, y0), (x0 + side, y0 + side), (x0, y0 + side)]
    area = lambda o: abs(sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o)))) / 2.0
    out = []
    for o, (a, b, c, d) in zip(loops, boxes):
        if c <= x0 or a >= x0 + side or d <= y0 or b >= y0 + side or (a >= x0 and c <= x0 + side and b >= y0 and d <= y0 + side):
            continue
        cut = clip_to(o, square)
        if cut and area(cut) > 0.5:
            out.append(area(cut))
    return out


def plan(mcp, side, edge):
    """The plan: every whole tile, the lids it reaches and the arrays those are in; and where each lid is.

    Each lid may be moved from its place on the grid by up to NUDGE
    each way, to wherever its square cuts the fewest tiles down to
    less than TINY (the owner's thought, 2026-12-05): of the places
    with the fewest, the nearest to the grid. The lids are looked at
    one by one, since a lid's partial tiles are its own. Returns the
    tiles' outlines in the plan's own millimetres (the first lid's
    place on the grid at the origin), the plan's size, each lid's
    corner, and the count of tiny partials before and after.
    """
    whole_side = tuple(n * side + (n - 1) * MARGIN for n in PLAN)
    # The tiling is laid NUDGE wider all round, so a lid moved outward still has tiles under it.
    loops = [[(x - NUDGE, y - NUDGE) for x, y in lp] for lp in layout(mcp, tuple(w + 2 * NUDGE for w in whole_side), edge)]
    thin = [lp[::2] for lp in loops]            # every other point is plenty for an area
    boxes = [(min(x for x, _ in lp), min(y for _, y in lp), max(x for x, _ in lp), max(y for _, y in lp)) for lp in thin]
    pitch = side + MARGIN
    at, before, after = {}, 0, 0
    reach = int(NUDGE / NUDGE_STEP + 1e-9)
    for a in range(PLAN[0]):
        for b in range(PLAN[1]):
            best = None
            for i in range(-reach, reach + 1):
                for j in range(-reach, reach + 1):
                    tiny = sum(1 for q in partials(thin, boxes, a * pitch + i * NUDGE_STEP, b * pitch + j * NUDGE_STEP, side) if q < TINY)
                    if (i, j) == (0, 0):
                        before += tiny
                    if best is None or (tiny, i * i + j * j) < best[0]:
                        best = ((tiny, i * i + j * j), i, j)
            after += best[0][0]
            at[(a, b)] = (a * pitch + best[1] * NUDGE_STEP, b * pitch + best[2] * NUDGE_STEP)
    tiles = []
    for lp in loops:
        lids = set()
        for x, y in lp:
            cell = (int((x + MARGIN / 2) // pitch), int((y + MARGIN / 2) // pitch))
            if cell in at and 0 <= x - at[cell][0] < side and 0 <= y - at[cell][1] < side:
                lids.add(cell)
        lids = sorted(lids)
        arrays = sorted({(a // ARRAY[0], b // ARRAY[1]) for a, b in lids})
        tiles.append({"outline": lp, "lids": lids, "arrays": arrays})
    return [t for t in tiles if t["lids"]], whole_side, at, (before, after)


def arrays(c, ox, oy, k, side, box=True):
    """Each array named down the map's right side, the first at the top, and outlined half a margin out."""
    c.setFillGray(0)
    for a in range(PLAN[0] // ARRAY[0]):
        for b in range(PLAN[1] // ARRAY[1]):
            x0, y0 = a * ARRAY[0] * (side + MARGIN) - MARGIN / 2, b * ARRAY[1] * (side + MARGIN) - MARGIN / 2
            wide, high = ARRAY[0] * (side + MARGIN), ARRAY[1] * (side + MARGIN)
            if box:
                c.setLineWidth(0.25 * MM)
                c.setDash(3, 2)
                c.rect((ox + x0 * k) * MM, (oy + y0 * k) * MM, wide * k * MM, high * k * MM, stroke=1, fill=0)
                c.setDash()
            if a == PLAN[0] // ARRAY[0] - 1:
                c.saveState()
                c.translate((ox + (x0 + wide) * k + 4.5) * MM, (oy + (y0 + high / 2) * k) * MM)
                c.rotate(-90)
                c.setFont("Helvetica-Bold", 8)
                c.drawCentredString(0, 0, "arrays " + " and ".join(str((PLAN[1] // ARRAY[1] - 1 - b) * (PLAN[0] // ARRAY[0]) + i + 1) for i in range(PLAN[0] // ARRAY[0])))
                c.restoreState()


def plan_grey(path, tiles, shade, side, whole_side, title, at):
    """The plan on one upright Letter page, to scale: each lid as it would look, gaps black, tiles in three greys."""
    w, h = PAGE[1], PAGE[0]
    k = (w - 2 * 14.0 - 8.0) / whole_side[0]
    c = canvas.Canvas(path, pagesize=(w * MM, h * MM))
    ox, oy = 14.0 + 8.0, h - 34.0 - whole_side[1] * k
    c.setFont("Helvetica", 10)
    c.drawString(14 * MM, (h - 16) * MM, title)
    c.setFont("Helvetica-Bold", 9)
    for a in range(PLAN[0]):
        mid = (a * (side + MARGIN) + side / 2) * k
        c.drawCentredString((ox + mid) * MM, (oy + whole_side[1] * k + 2.5) * MM, "ABCDEF"[a])
    for b in range(PLAN[1]):
        mid = (b * (side + MARGIN) + side / 2) * k
        c.drawCentredString((ox - 4.5) * MM, (oy + mid - 1.2) * MM, str(PLAN[1] - b))
    for a in range(PLAN[0]):
        for b in range(PLAN[1]):
            x, y = ox + at[(a, b)][0] * k, oy + at[(a, b)][1] * k
            c.saveState()
            c.setFillGray(0)
            c.roundRect(x * MM, y * MM, side * k * MM, side * k * MM, (CORNER - GAP) * k * MM, stroke=0, fill=1)
            square = c.beginPath()
            square.roundRect(x * MM, y * MM, side * k * MM, side * k * MM, (CORNER - GAP) * k * MM)
            c.clipPath(square, stroke=0, fill=0)
            for t, sh in zip(tiles, shade):
                if [a, b] not in [list(q) for q in t["lids"]]:
                    continue
                c.setFillGray(GREYS[sh])
                pth = c.beginPath()
                pth.moveTo((ox + t["outline"][0][0] * k) * MM, (oy + t["outline"][0][1] * k) * MM)
                for px, py in t["outline"][2::2]:  # every other point is plenty at this scale
                    pth.lineTo((ox + px * k) * MM, (oy + py * k) * MM)
                pth.close()
                c.drawPath(pth, stroke=0, fill=1)
            c.restoreState()
    arrays(c, ox, oy, k, side, box=False)
    c.showPage()
    c.save()


def seams(tiles, shade, side):
    """The tiles that cross from one array into another, numbered along the seams, and the part each array gets.

    Such a tile is sawn once and split before the glue-ups (the
    owner, 2026-12-05) on the line down the middle of the margin
    between the arrays, where both sides are trimmed off anyway. A
    part is what of the tile lies in one array's rectangle.
    """
    cols, rows = PLAN[0] // ARRAY[0], PLAN[1] // ARRAY[1]
    step = (ARRAY[0] * (side + MARGIN), ARRAY[1] * (side + MARGIN))
    far = 1e4
    xs = [-far] + [a * step[0] - MARGIN / 2 for a in range(1, cols)] + [far]
    ys = [-far] + [b * step[1] - MARGIN / 2 for b in range(1, rows)] + [far]
    area = lambda o: abs(sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o)))) / 2.0
    found = []
    for i, t in enumerate(tiles):
        if len(t["arrays"]) < 2:
            continue
        parts = []
        for a, b in t["arrays"]:
            piece = clip_to(t["outline"], [(xs[a], ys[b]), (xs[a + 1], ys[b]), (xs[a + 1], ys[b + 1]), (xs[a], ys[b + 1])])
            lids = [q for q in t["lids"] if (q[0] // ARRAY[0], q[1] // ARRAY[1]) == (a, b)]
            parts.append({"array": (rows - 1 - b) * cols + a + 1, "lids": ["ABCDEF"[q[0]] + str(PLAN[1] - q[1]) for q in lids], "area": area(piece) if piece else 0.0})
        # A tile on the corner where four arrays meet may have wood in the lids of three only: the fourth quarter is offcut.
        found.append({"tile": i, "at": centre(t["outline"]), "shade": shade[i], "parts": sorted(parts, key=lambda q: q["array"]),
                      "offcut": max(0.0, area(t["outline"]) - sum(q["area"] for q in parts))})
    # Numbered as they are met going along the seams: the upright ones left to right and top down, then the level ones.
    found.sort(key=lambda f: (min(q["array"] for q in f["parts"]), max(q["array"] for q in f["parts"]), -f["at"][1], f["at"][0]))
    for n, f in enumerate(found):
        f["name"] = f"S{n + 1}"
    return found, xs[1:-1], ys[1:-1]


def plan_map(path, tiles, side, whole_side, title, counts, split, at):
    """The plan on upright Letter, to scale: the tiles coloured by what the arrays' seams do to them, then the split tiles listed."""
    w, h = PAGE[1], PAGE[0]
    k = (w - 2 * 14.0) / (whole_side[0] + 60.0)
    c = canvas.Canvas(path, pagesize=(w * MM, h * MM))
    ox, oy = 14.0 + 30.0 * k, h - 34.0 - (whole_side[1] + 30.0) * k
    c.setFont("Helvetica", 10)
    c.drawString(14 * MM, (h - 16) * MM, title)
    c.setLineWidth(0.1 * MM)
    for t in tiles:
        key = len(t["arrays"]) if len(t["arrays"]) > 1 else (1 if len(t["lids"]) > 1 else 0)
        c.setFillColorRGB(*COPIES[key])
        pth = c.beginPath()
        pth.moveTo((ox + t["outline"][0][0] * k) * MM, (oy + t["outline"][0][1] * k) * MM)
        for x, y in t["outline"][2::2]:         # every other point is plenty at this scale
            pth.lineTo((ox + x * k) * MM, (oy + y * k) * MM)
        pth.close()
        c.drawPath(pth, stroke=1, fill=1)
    c.setFillGray(0)
    for a in range(PLAN[0]):
        for b in range(PLAN[1]):
            x, y = at[(a, b)]
            c.setLineWidth(0.45 * MM)
            c.rect((ox + x * k) * MM, (oy + y * k) * MM, side * k * MM, side * k * MM, stroke=1, fill=0)
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString((ox + (x + side / 2) * k) * MM, (oy + (y + side / 2) * k - 1) * MM, f"{'ABCDEF'[a]}{PLAN[1] - b}")
    arrays(c, ox, oy, k, side, box=False)
    found, sx, sy = split
    # The split lines, down the middle of the margins between arrays, and each split tile's name.
    c.setStrokeColorRGB(0.8, 0.0, 0.0)
    c.setLineWidth(0.35 * MM)
    for x in sx:
        c.line((ox + x * k) * MM, (oy - 12.0 * k) * MM, (ox + x * k) * MM, (oy + (whole_side[1] + 12.0) * k) * MM)
    for y in sy:
        c.line((ox - 12.0 * k) * MM, (oy + y * k) * MM, (ox + (whole_side[0] + 12.0) * k) * MM, (oy + y * k) * MM)
    c.setStrokeGray(0)
    c.setFont("Helvetica-Bold", 4.5)
    for f in found:
        c.drawCentredString((ox + f["at"][0] * k) * MM, (oy + f["at"][1] * k - 0.6) * MM, f["name"])
    y = oy - 12.0
    c.setFont("Helvetica", 8)
    for key, text in ((0, "inside one lid"), (1, "reaches two or more lids of one array: the saw that parts the lids splits it"),
                      (2, "crosses a seam between two arrays (the red lines): sawn once and split on the line before the glue-ups, S1 and up"),
                      (3, "crosses into three arrays: split in three"), (4, "crosses into four arrays, at the middle: split in four")):
        if key > 1 and not counts[key]:
            continue
        c.setFillColorRGB(*COPIES[key])
        c.rect(14 * MM, y * MM, 5 * MM, 3 * MM, stroke=1, fill=1)
        c.setFillGray(0)
        c.drawString(21 * MM, (y + 0.5) * MM, f"{counts[key]} tiles: {text}")
        y -= 5.0
    c.drawString(14 * MM, (y - 1) * MM, counts["line"])
    c.drawString(14 * MM, (y - 6) * MM, counts["nudge"])
    c.showPage()
    # The split tiles, one a line: its shade, and the part each array gets with the lids that part lies in.
    c.setFont("Helvetica", 10)
    c.drawString(14 * MM, (h - 16) * MM, f"The {len(found)} tiles sawn once and split on a seam: which part goes to which array")
    c.setFont("Helvetica", 7.5)
    c.drawString(14 * MM, (h - 21) * MM, "Mark each tile with its name before splitting, and each part with its array. A part's size is in mm2; a whole tile is "
                 f"{max(sum(q['area'] for q in f['parts']) for f in found):.0f}.")
    half = -(-len(found) // 2)
    for n, f in enumerate(found):
        x, y = 14.0 + (n // half) * 96.0, h - 30.0 - (n % half) * 8.6
        c.setFillGray(GREYS[f["shade"]])
        c.rect(x * MM, (y - 0.8) * MM, 4 * MM, 3.2 * MM, stroke=1, fill=1)
        c.setFillGray(0)
        c.setFont("Helvetica-Bold", 8)
        c.drawString((x + 6) * MM, y * MM, f["name"])
        c.setFont("Helvetica", 7.5)
        c.drawString((x + 14) * MM, y * MM, ("light", "medium", "dark")[f["shade"]])
        c.drawString((x + 27) * MM, (y + (1.6 if len(f["parts"]) > 2 else 0.0)) * MM, ";  ".join(f"array {q['array']}: {' '.join(q['lids'])} ({q['area']:.0f})" for q in f["parts"][:2]))
        if len(f["parts"]) > 2:
            c.drawString((x + 27) * MM, (y - 1.8) * MM, ";  ".join(f"array {q['array']}: {' '.join(q['lids'])} ({q['area']:.0f})" for q in f["parts"][2:]))
    c.showPage()
    c.save()


def stack_tab(mcp, plan):
    """The stack as solids, from `stack.py`'s plan: the owner's six layers, at home and meshed.

    Top to bottom: the two rotating pieces on their axles; the fixed
    pieces in the frame, slotted for the axles; the plank layer; the
    sub floor; the mechanism layer (three dovetail rails, the two
    behind the discs, the D discs, the plank's foot and its keeper);
    the sub sub floor. Each plate is made and cut before anything that
    passes through it is added, since a cut takes every body in its way.
    Returns the tab and each body's name, volume and the volume worked
    out from the plan where that is simple.
    """
    tab = new_tab(mcp, {"type": "add_part_studio", "name": f"{LID / IN:g} in lid, the stack"})
    p = Part(mcp, tab, "stack")
    T, L, M, S = THICKNESS, plan["layer"], plan["mech"], plan["subsub"]
    z_mech = -2 * L - M                                                      # the sub sub floor's top
    PLAY_Z = 0.3                                                             # between a rail and the floor it is not glued to
    pts = lambda q: [(round(x, 5), round(y, 5)) for x, y in q]

    def solid(z, outline, depth, name):
        sk = p.sketch("top", z, name)
        p.polygon(sk, pts(outline))
        p.extrude(sk, depth, op="new", name=name)

    def cut_slots(z, depth, slots, wide, name):
        sk = p.sketch("top", z, name)
        for a, b in slots:
            p.slot(sk, a, b, wide)
        p.cut(sk, depth, name=name)

    def cut_out(z, depth, outline, name):
        sk = p.sketch("top", z, name)
        p.polygon(sk, pts(outline))
        p.cut(sk, depth, name=name)

    def leaning(z0, low, z1, high, name):
        a, b = p.sketch("top", z0, name + ", below"), p.sketch("top", z1, name + ", above")
        p.polygon(a, pts(low))
        p.polygon(b, pts(high))
        p.feature({"type": "add_loft", "sketch": a, "sketch_b": b, "op": "new", "name": name})
    between = lambda low, high, f: [(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f) for (x0, y0), (x1, y1) in zip(low, high)]
    # Fixed pieces and their frame.
    for tile, outline in plan["field"]:
        solid(0.0, outline, T, f"Fixed piece {tile}")
    for name, q, _ in frame():
        solid(-INSET, q, STICK, name)
    cut_slots(0.0, T, plan["slots"], plan["slot_wide"], "axle slots, fixed pieces")
    # Plank layer.
    for k, q in enumerate(plan["planks"]):
        solid(-L, q, L, f"Plank {k + 1}")
    cut_slots(-L, L, plan["slots"], plan["slot_wide"], "axle slots, planks")
    solid(-L, plan["plank"], L, "Loose plank")
    # Sub floor.
    solid(-2 * L, plan["sub"], L, "Sub floor")
    cut_slots(-2 * L, L, plan["slots"], plan["slot_wide"], "axle slots, sub floor")
    cut_out(-2 * L, L, plan["window"], "window under the plank")
    cut_out(-2 * L, L, plan["tab_opening"], "opening for the plank's tab")
    for q in plan["magnets"]:                                                # each lies in a pocket through both layers, under a fixed piece
        cut_out(-2 * L, 2 * L, q, "magnet pocket")
    for name, q in zip("AB", plan["magnets"]):
        solid(-2 * L, q, 2 * L, f"Magnet {name}")
    solid(-2 * L, plan["tab"], L, "Plank tab")
    # Mechanism layer.
    for k, (low, high) in enumerate(plan["standing"]):
        leaning(z_mech, low, z_mech + M - PLAY_Z, between(low, high, (M - PLAY_Z) / M), f"Standing rail {k + 1}")
    cut_slots(z_mech, M, plan["bites"], plan["bite_wide"], "the discs' bites")
    for k, (low, high) in enumerate(plan["hanging"]):
        leaning(z_mech + PLAY_Z, between(low, high, PLAY_Z / M), z_mech + M, high, f"Hanging rail {k + 1}")
    for k, q in enumerate(plan["stops"]):
        solid(z_mech, q, M - PLAY_Z, f"Stop rail {k + 1}")
    solid(z_mech, plan["keeper"], M - PLAY_Z, "Keeper")
    solid(z_mech + PLAY_Z, plan["foot"], M - PLAY_Z, "Plank foot")
    for name, q in zip("AB", plan["discs"]):
        solid(z_mech + PLAY_Z, q, M - PLAY_Z - 0.15, f"D disc {name}")
    # Sub sub floor, and the drawer's rail through it.
    solid(z_mech - S, plan["inside"], S, "Sub sub floor")
    cut_out(z_mech - S, S, plan["blade_slot"], "slot for the drawer's rail")
    # The box under it, and the drawer: before the drawer's rail, which stands in the notch cut here.
    box = plan["box"]
    bottom, rim = z_mech - S, -INSET                                         # the sub sub floor's underside; the box's rim, which the frame sits on
    wall_top = bottom - box["under"]                                         # the drawer's walls
    floor_top = wall_top - box["depth"]                                      # the drawer's floor, inside
    box_floor = floor_top - box["thick"] - 0.3                               # the box's floor, inside
    solid(box_floor - box["thick"], box["floor"], box["thick"], "Box floor")
    for name, q in box["walls"].items():
        solid(box_floor, q, rim - box_floor, f"Box wall, {name}")
    for name, q in box["inner"].items():
        solid(box_floor, q, bottom - box_floor, f"Box inner wall, {name}")
    cut_out(bottom - box["pocket_deep"], box["pocket_deep"], box["pocket"], "pocket for the drawer's rail")
    solid(bottom - box["tab_hangs"], box["tab"], box["tab_hangs"], "Box tab")
    solid(floor_top - box["thick"], box["drawer"]["floor"], box["thick"], "Drawer floor")
    for name in ("back", "notched wall", "far wall"):
        solid(floor_top, box["drawer"][name], box["depth"], f"Drawer {name}")
    cut_out(wall_top - box["notch_deep"], box["notch_deep"], box["notch"], "notch for the drawer's rail")
    solid(box_floor - box["thick"], box["drawer"]["front"], rim - box_floor + box["thick"], "Drawer front")
    solid(z_mech - S - plan["drop"], plan["blade"], plan["drop"] + S + M, "Drawer rail")
    # Rotating pieces, each with a blind hole, and the axles up into them.
    for name, q in zip("AB", plan["tiles"]):
        solid(T, q, T, f"Rotating piece {name}")
    sk = p.sketch("top", T, "axle holes")
    for c in plan["axles"]:
        p.circle(sk, c, plan["axle"] / 2)
    p.cut(sk, T - 0.8, name="axle holes")
    for name, c in zip("AB", plan["axles"]):
        sk = p.sketch("top", -2 * L, f"Axle {name}")
        p.circle(sk, c, plan["axle"] / 2)
        p.extrude(sk, 2 * L + 2 * T - 0.8, op="new", name=f"Axle {name}")
    report = p.report()
    bad = [f for f in report["features"] if f.get("error")]
    if bad:
        raise RuntimeError(bad[0]["error"])

    def area(q):
        return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))) / 2
    expect = {"Sub sub floor": (area(plan["inside"]) - area(plan["blade_slot"])) * S,
              "Drawer rail": area(plan["blade"]) * (plan["drop"] + S + M),
              "Loose plank": area(plan["plank"]) * L, "Plank tab": area(plan["tab"]) * L,
              "Keeper": area(plan["keeper"]) * (M - PLAY_Z), "Plank foot": area(plan["foot"]) * (M - PLAY_Z),
              "Magnet A": area(plan["magnets"][0]) * 2 * L, "Magnet B": area(plan["magnets"][1]) * 2 * L,
              "Box floor": area(box["floor"]) * box["thick"], "Box tab": area(box["tab"]) * box["tab_hangs"],
              "Box inner wall, upper": area(box["inner"]["upper"]) * (bottom - box_floor),
              "Box inner wall, lower": area(box["inner"]["lower"]) * (bottom - box_floor) - area(box["pocket"]) * box["pocket_deep"],
              "Drawer back": area(box["drawer"]["back"]) * box["depth"], "Drawer far wall": area(box["drawer"]["far wall"]) * box["depth"],
              "Drawer notched wall": area(box["drawer"]["notched wall"]) * box["depth"] - area(box["notch"]) * box["notch_deep"],
              "Drawer front": area(box["drawer"]["front"]) * (rim - box_floor + box["thick"])}
    for k, (low, high) in enumerate(plan["hanging"]):
        expect[f"Hanging rail {k + 1}"] = (area(between(low, high, PLAY_Z / M)) + area(high)) / 2 * (M - PLAY_Z)
    for k, q in enumerate(plan["stops"]):
        expect[f"Stop rail {k + 1}"] = area(q) * (M - PLAY_Z)
    named = {f["id"]: {"the discs' bites": "Standing rail"}.get(f["name"], f["name"]) for f in report["features"]}   # a body cut in two is the cut's                  # a body is called after the feature that made it; a rail the bites cut in two is two bodies of one name
    count = collections.Counter(named[b["source"]] for b in report["bodies"])
    bodies = [{"name": named[b["source"]], "volume": b["volume"], "z": [b["bounds"][0]["z"], b["bounds"][1]["z"]],
               "expect": expect.get(named[b["source"]]) if count[named[b["source"]]] == 1 else None} for b in report["bodies"]]
    return tab, p, bodies, {"z_mech": z_mech, "play_z": PLAY_Z, "bottom": bottom, "top": 2 * T, "rim": rim, "box_floor": box_floor, "under": box_floor - box["thick"],
                             "drawer_inside": [box["drawer"]["front"][0][0] - box["drawer"]["back"][1][0], box["drawer"]["far wall"][0][1] - box["drawer"]["notched wall"][3][1], box["depth"]]}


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
                "gap": PAGE_GAP,
                "curve": CURVE,
                "bulge": BULGE,
                "bit": PAGE_BIT,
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
                            "note": f"{side_in:g} in lid ({side:.1f} mm), tile edge {edge:g} mm ({edge * ACROSS:.0f} across), gap {PAGE_GAP} mm; print at 100%",
                            "path": page})
        pages.append(page)
        os.remove(page)
        numbers.append({"tab": tab, "side_in": side_in, "side": side, "edge": edge, "across": edge * ACROSS,
                        "pieces": len(pieces), "wood": wood})
    pages.write(os.path.join(OUT, "lids.pdf"))
    # The chosen lid's tiles drawn apart. Every tile is the same shape
    # the same way up, so the pattern is one outline many times: as many
    # as there are whole tiles reaching the lid's square.
    side, edge = FIELD, EDGE
    tab = new_tab(mcp, {"type": "add_part_studio", "name": f"{LID / IN:g} in lid, edge {edge:g}, whole tiles"})
    whole = Part(mcp, tab, "whole")
    whole.feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": 0},
                   "width": side, "height": side, "edge": edge, "thickness": THICKNESS, "gap": GAP,
                   "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": True, "name": "Lid"})
    count = len([b for b in whole.report()["bodies"] if b["name"].startswith("Piece ")])
    # The chosen lid as it would look: the gaps black, the tiles in three greys.
    # Drawn from the whole tiles and clipped to the square, so the small
    # corners of tiles that the trimmed lid's tab leaves out are there too.
    lid_tab = tab
    loops = layout(mcp, side, edge)
    assert len(loops) == count, (len(loops), count)
    shade, faces, alike = shades(loops, GAP + 0.15)    # across a gap, not corner to corner where four meet
    grey_lid(os.path.join(OUT, "lid_grey.pdf"), loops, shade, side,
             f"{LID / IN:g} in lid with a {BEZEL / IN:g} in frame, tile edge {edge:g} mm, gap {GAP} mm in black")
    print(f"grey lid: {len(loops)} tiles, {[shade.count(k) for k in range(3)]} light, medium and dark; "
          f"alike across a gap: {[(i, j, round(d, 1)) for i, j, d in alike]}")
    grey = {"tab": lid_tab, "tiles": len(loops), "shade": shade, "facing": faces, "alike": alike,
            "centres": [centre(lp) for lp in loops]}
    tile = json.loads(mcp.call("spectre_tile", {"edge": edge, "curve": CURVE, "bulge": BULGE, "bit": BIT, "gap": GAP}))
    raw = [tuple(p) for p in tile["outline"]]
    # The grain is laid where the thin necks do best: every way round
    # is ranked, and the tile turned so the best one's grain is along x.
    rough = necks(raw)
    grain = max(range(180), key=lambda k: effective(rough, k))
    outline = turned(raw, -grain)
    length, wide = box(outline)
    per, sheets, cols, pitch, between = pattern(os.path.join(OUT, "tiles.pdf"), outline, count,
                                                f"{LID / IN:g} in lid with a {BEZEL / IN:g} in frame, tile edge {edge:g} mm, gap {GAP} mm: {count} tiles, on 4 x 24 in of the 3/16 in stock")
    print(f"pattern: {count} whole tiles reach the {side:.2f} mm field; {per} a sheet, {sheets} sheets; "
          f"tile {length:.2f} along the grain, {wide:.2f} across, {ROWS} rows in a {BOARD[0]:.1f} board with {between:.2f} at the edges and between, {tile['area']:.1f} mm2; "
          f"a tile every {pitch:.2f} along it, {pitch - length:.2f} apart, {ALONG * ROWS} a board")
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
    chosen = {"tab": tab, "lid": LID, "bezel": BEZEL, "window": WINDOW, "side": side, "edge": edge, "tiles": count, "per_sheet": per, "sheets": sheets,
              "long": length, "wide": wide, "board": list(BOARD), "rows": ROWS, "along_board": cols, "a_board": cols * ROWS, "sections": SECTIONS, "pitch": pitch,
              "apart": pitch - length, "between": between, "area": tile["area"], "outline": outline,
              "necks": [{"width": d, "at": mid, "angle": ang, "to_grain": to_grain(ang)} for d, mid, ang in found],
              "effective": ways[0]["effective"], "ways": ways}
    # The lid as it will be made: the field trimmed to its square, and the frame's four sticks round it.
    made_tab = new_tab(mcp, {"type": "add_part_studio", "name": f"{LID / IN:g} in lid, framed"})
    framed = Part(mcp, made_tab, "framed")
    framed.feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": 0},
                    "width": side, "height": side, "edge": edge, "thickness": THICKNESS, "gap": GAP,
                    "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": False, "scrap": 0.0, "name": "Lid"})
    sk = framed.sketch("top", 0, "the field's rounded square")
    framed.polygon(sk, [(round(x, 5), round(y, 5)) for x, y in rounded(0.0, side, CORNER - GAP)])
    framed.extrude(sk, THICKNESS, op="intersect", name="corners rounded")
    report = framed.report()
    bad = [f for f in report["features"] if f.get("error")]
    if bad:
        raise RuntimeError(bad[0]["error"])
    field = [b for b in report["bodies"] if b["name"].startswith("Piece ")]
    for name, pts, _ in frame():
        sk = framed.sketch("top", -INSET, name)
        framed.polygon(sk, [(round(x, 5), round(y, 5)) for x, y in pts])
        framed.extrude(sk, STICK, op="new", name=name)
    # The floor, drawn as the window's own shape: how it is let into the frame (a rabbet, and how wide) is not designed.
    sk = framed.sketch("top", -FLOOR, "floor")
    framed.polygon(sk, [(round(x, 5), round(y, 5)) for x, y in rounded(-GAP, side + GAP, CORNER)])
    framed.extrude(sk, FLOOR, op="new", name="floor")
    chosen["framed"] = {"tab": made_tab, "pieces": len(field), "wood": sum(b["volume"] for b in field) / THICKNESS,
                        "sticks": [{"name": name, "long": long, "wide": BEZEL, "from": STICK, "tall": STICK} for name, _, long in frame()]}
    print(f"framed lid: {len(field)} pieces in the {side:.2f} field, {chosen['framed']['wood'] / 100:.1f} cm2 of wood; sticks {[round(k['long'], 2) for k in chosen['framed']['sticks']]}; {len(report['bodies'])} bodies")
    mcp.call("screenshot", {"tab": made_tab, "view": "top", "width": 800, "height": 800, "path": os.path.join(OUT, "lid_sizes.png")})
    # The stack, from stack.py's plan when there is one: stack.py needs mesh.py's and movie.py's
    # output, which need this script's, so on a bare tree this tab waits for the second run.
    plan_path = os.path.join(OUT, "stack.json")
    stacked = None
    if os.path.exists(plan_path) and "plan" in json.load(open(plan_path)):
        stack_at, part, bodies, levels = stack_tab(mcp, json.load(open(plan_path))["plan"])
        part.screenshot(os.path.join(OUT, "stack_iso.png"), view="iso")
        part.screenshot(os.path.join(OUT, "stack_cut.png"), view="front", section="y:18")
        part.screenshot(os.path.join(OUT, "stack_under.png"), view="-1,-1,-1")
        stacked = {"tab": stack_at, "bodies": bodies, **levels}
        print(f"the stack: {len(bodies)} bodies; the box and lid {levels['top'] - levels['under']:.1f} mm high over all, the drawer {' x '.join(f'{v:.0f}' for v in levels['drawer_inside'])} mm inside; "
              + ", ".join(f"{b['name']} {b['volume']:.0f}" for b in bodies if b["expect"] is not None))
    else:
        print("the stack: no out/stack.json with a plan yet; run sample.py, mesh.py, movie.py and stack.py, then this again")
    chosen["stack"] = stacked
    # The batch plan and its map.
    side, edge = FIELD, EDGE
    tiles, whole_side, at, tiny = plan(mcp, side, edge)
    counts = {key: 0 for key in COPIES}
    for t in tiles:
        counts[len(t["arrays"]) if len(t["arrays"]) > 1 else (1 if len(t["lids"]) > 1 else 0)] += 1
    made = len(tiles)                           # a tile crossing a seam is sawn once and split, not made once for each array
    placed = sum(len(t["arrays"]) for t in tiles)
    per_array = {f"{a},{b}": sum((a, b) in [tuple(x) for x in t["arrays"]] for t in tiles) for a in range(PLAN[0] // ARRAY[0]) for b in range(PLAN[1] // ARRAY[1])}
    lids_n = PLAN[0] * PLAN[1]
    n_arrays = (PLAN[0] // ARRAY[0]) * (PLAN[1] // ARRAY[1])
    counts["line"] = (f"{len(tiles)} tiles in the plan; {made} to saw for the {n_arrays} arrays ({made / lids_n:.1f} a lid), {placed - made} fewer for splitting, "
                      f"against {lids_n * count} for {lids_n} lids made singly")
    moved = sum(1 for (a, b), (x, y) in at.items() if abs(x - a * (side + MARGIN)) + abs(y - b * (side + MARGIN)) > 1e-9)
    counts["nudge"] = (f"{moved} lids moved up to {NUDGE:.2f} mm from the grid: {tiny[1]} partial tiles under {TINY:.0f} mm2 in the {lids_n} lids, "
                      f"where the grid has {tiny[0]}")
    plan_shade, plan_faces, plan_alike = shades([t["outline"] for t in tiles], GAP + 0.15)
    gaps = sum(facing([t["outline"] for t in tiles], GAP + 0.15).values())
    split = seams(tiles, plan_shade, side)
    plan_map(os.path.join(OUT, "plan.pdf"), tiles, side, whole_side,
             f"{PLAN[0]} x {PLAN[1]} lids of {LID / IN:g} in (fields of {side:.2f} mm) from one tiling, tile edge {edge:g} mm, {MARGIN:.2f} mm between lids, {n_arrays} arrays of {ARRAY[0]} x {ARRAY[1]}", counts, split, at)
    plan_grey(os.path.join(OUT, "plan_grey.pdf"), tiles, plan_shade, side, whole_side,
              f"{lids_n} lids of {LID / IN:g} in (fields of {side:.2f} mm) from one tiling, no two alike: tile edge {edge:g} mm, gap {GAP} mm", at)
    print(f"plan in greys: {[plan_shade.count(k) for k in range(3)]} light, medium and dark; "
          f"{len(plan_alike)} of {len(plan_faces) and sum(len(f) for f in plan_faces) // 2} gaps alike both sides, "
          f"{sum(d for _, _, d in plan_alike):.0f} of {gaps:.0f} mm")
    print("plan:", counts["line"], {k: v for k, v in counts.items() if k not in ("line", "nudge")}, per_array)
    print("plan:", counts["nudge"])
    batch = {"lids": lids_n, "margin": MARGIN, "plan": list(PLAN), "side": list(whole_side), "tiles": len(tiles), "made": made, "placed": placed, "split": [{"name": f["name"], "tile": f["tile"], "shade": f["shade"], "parts": f["parts"], "offcut": f["offcut"]} for f in split[0]], "singly": lids_n * count,
             "array": list(ARRAY), "by_reach": {str(k): v for k, v in counts.items() if k not in ("line", "nudge")},
             "nudge": NUDGE, "tiny": TINY, "tiny_before": tiny[0], "tiny_after": tiny[1],
             "at": [[a, b, at[(a, b)][0] - a * (side + MARGIN), at[(a, b)][1] - b * (side + MARGIN)] for a, b in sorted(at)], "per_array": per_array,
             "reach": [{"lids": t["lids"], "arrays": t["arrays"]} for t in tiles],
             "shade": plan_shade, "facing": plan_faces, "alike": len(plan_alike), "alike_mm": sum(d for _, _, d in plan_alike), "gaps_mm": gaps}
    with open(os.path.join(OUT, "lid_sizes.json"), "w") as f:
        json.dump({"thickness": THICKNESS, "gap": GAP, "page_gap": PAGE_GAP, "lid": LID, "bezel": BEZEL, "loose": LOOSE, "chamfer": CHAMFER, "ease": EASE, "stick": STICK, "floor": FLOOR, "inset": INSET, "corner": CORNER, "window": WINDOW, "field": FIELD, "edge": EDGE, "bulge": BULGE, "bit": BIT, "lids": numbers, "grey": grey, "pattern": chosen, "plan": batch}, f, indent=1)


if __name__ == "__main__":
    main()
