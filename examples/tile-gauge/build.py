"""A positive and a negative of the Spectre tile, to print and measure.

Before the tile's shape is fixed as a standard and a go/no-go gauge is
printed from it, the printer has to be measured: a printed outside
comes out a little big and a printed hole a little small. This is the
calibration print the owner asked for on 2026-12-03: the tile itself
(the positive), a plate with the tile's pocket through it (the
negative), and an L with two arms whose lengths and widths a
micrometer measures in X and in Y. The tile carries dots at three
pairs of places a micrometer's anvils sit square on.

    cargo build --release -p ok-mcp
    python3 examples/stick-sled/build.py        # the tile, which this reads
    python3 examples/tile-gauge/build.py
    cargo test -p ok-render --test tile_gauge   # what CI runs

Writes out/tile_gauge.okpart, plate.stl (all three, to print in one
go), positive.stl, negative.stl, l_gauge.stl,
tile_gauge.png and tile_gauge.json.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
SLED = os.path.join(os.path.dirname(HERE), "stick-sled", "out", "sled.json")

# The tile is the stick sled's: the leaning half ellipse at a 10.56 mm edge, each edge 0.35 in for the 0.7 mm gap,
# its inside corners rounded to a 1/8 in bit. Not yet a standard: this print comes before that.
THICK = 6.35                    # 1/4 in, the thicker of the two the owner is choosing between: tiles are pooled at it
FIT = 0.10                      # the pocket stands this far off the tile all round. The brief's starting value
# What the printer does, found with this print and put here. The first print (2026-12-03, PLA, drawn with all three
# at nothing) came out small everywhere, outsides and holes alike, which is shrinkage and not a wall's width: along X
# its eight sizes fit 0.4 % with nothing over. Along Y they fit nothing simple. So the second is drawn 0.4 % up and
# the other two left alone until it is measured.
SCALE = 1.004                   # everything is drawn this much bigger, across the bed. Not the thickness
COMP_OUT = 0.0                  # an outside prints this much too big, a side: the model is drawn in by it
COMP_IN = 0.0                   # a hole prints this much too small, a side: the model is drawn out by it
# The plate.
PLATE_AROUND = 8.0              # plate round the pocket
SLOT = (10.0, 20.0)             # two slots through the plate, one each way round: an inside size in X and in Y, twice
# The L: two arms, one along X and one along Y, each a length and a width for the micrometer.
ARM = (40.0, 10.0)
# The marks on the tile: beside each place an anvil sits, as many dots as the pair's number.
ANVIL = 6.35                    # a micrometer's anvil across. The two places of a pair are opposite each other well within it
DOT = (1.2, 0.6, 3.5)           # a dot: across, deep, and how far in from the tile's edge
PAIRS = 3                       # how many pairs are marked
# Labels, cut into the top faces as single strokes: which print this is, and which way X lay on the bed.
PRINT = 2                       # the second print. On every piece as P2, so prints are told apart in a drawer
LETTER = (4.0, 0.8, 0.6)        # a letter: tall, its stroke wide, cut this deep
# Each character on a grid 2 wide and 4 tall, as strokes from point to point.
STROKES = {
    "X": [((0, 0), (2, 4)), ((0, 4), (2, 0))],
    "Y": [((0, 4), (1, 2)), ((2, 4), (1, 2)), ((1, 2), (1, 0))],
    "P": [((0, 0), (0, 4)), ((0, 4), (2, 4)), ((2, 4), (2, 2)), ((2, 2), (0, 2))],
    ">": [((0, 2), (2, 2)), ((1, 3), (1.85, 2.15)), ((1, 1), (1.85, 1.85))],     # the barbs stop short of the point: three strokes ending at one place did not cut
    "-": [((0, 2), (2, 2))],
    "S": [((2, 4), (0, 4)), ((0, 4), (0, 2)), ((0, 2), (2, 2)), ((2, 2), (2, 0)), ((2, 0), (0, 0))],
    "1": [((1, 0), (1, 4))],
    "2": [((0, 4), (2, 4)), ((2, 4), (2, 2)), ((2, 2), (0, 2)), ((0, 2), (0, 0)), ((0, 0), (2, 0))],
    "3": [((0, 4), (2, 4)), ((2, 4), (2, 0)), ((0, 2), (2, 2)), ((0, 0), (2, 0))],
    "4": [((0, 4), (0, 2)), ((0, 2), (2, 2)), ((2, 4), (2, 0))],
    "5": [((2, 4), (0, 4)), ((0, 4), (0, 2)), ((0, 2), (2, 2)), ((2, 2), (2, 0)), ((2, 0), (0, 0))],
    "6": [((2, 4), (0, 4)), ((0, 4), (0, 0)), ((0, 0), (2, 0)), ((2, 0), (2, 2)), ((2, 2), (0, 2))],
    "7": [((0, 4), (2, 4)), ((2, 4), (2, 0))],
    "8": [((0, 0), (0, 4)), ((0, 4), (2, 4)), ((2, 4), (2, 0)), ((2, 0), (0, 0)), ((0, 2), (2, 2))],
    "9": [((2, 0), (2, 4)), ((2, 4), (0, 4)), ((0, 4), (0, 2)), ((0, 2), (2, 2))],
    "0": [((0, 0), (0, 4)), ((0, 4), (2, 4)), ((2, 4), (2, 0)), ((2, 0), (0, 0))],
}
APART = 25.0                    # two pairs' directions differ by at least this, degrees


def area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


def normals(outline):
    """The outward normal at each point of a closed outline."""
    m = len(outline)
    a2 = sum(outline[i][0] * outline[(i + 1) % m][1] - outline[(i + 1) % m][0] * outline[i][1] for i in range(m))
    sgn = 1.0 if a2 > 0 else -1.0
    out = []
    for i in range(m):
        p0, p2 = outline[i - 1], outline[(i + 1) % m]
        tx, ty = p2[0] - p0[0], p2[1] - p0[1]
        ln = math.hypot(tx, ty)
        out.append((sgn * ty / ln, -sgn * tx / ln))
    return out


def grown(outline, by):
    return [(q[0] + by * m[0], q[1] + by * m[1]) for q, m in zip(outline, normals(outline))]


def inside(q, poly):
    hit = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + (q[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            hit = not hit
    return hit


def width(outline, deg):
    """Between two flat anvils square to the direction `deg`: the width, the two points touched, and how far the
    one is aside of the other."""
    d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
    along = [q[0] * d[0] + q[1] * d[1] for q in outline]
    hi, lo = max(range(len(outline)), key=along.__getitem__), min(range(len(outline)), key=along.__getitem__)
    a, b = outline[hi], outline[lo]
    return along[hi] - along[lo], a, b, (a[0] - b[0]) * -d[1] + (a[1] - b[1]) * d[0]


def pairs(outline):
    """Directions in which the two places the anvils touch are straight across from each other, so a micrometer
    sits square and reads one size however it is rocked. The widest first, no two within APART degrees."""
    found, step = [], 0.05
    k, prev = 0, width(outline, 0.0)
    while k * step < 180.0:
        k += 1
        cur = width(outline, k * step)
        if prev[3] == 0.0 or (prev[3] < 0) != (cur[3] < 0):
            if abs(prev[3]) < 1.0 and abs(cur[3]) < 1.0:          # a crossing, not a jump from one bump to another
                best = prev if abs(prev[3]) <= abs(cur[3]) else cur
                found.append(((k - 1) * step if best is prev else k * step, best))
        prev = cur
    found.sort(key=lambda f: -f[1][0])
    out = []
    for deg, w in found:
        if all(min(abs(deg - o[0]), 180.0 - abs(deg - o[0])) >= APART for o in out):
            out.append((deg, w))
    return out[:PAIRS]


def strokes(text, at, tall=None):
    """The strokes of `text`, its lower left corner at `at`: each from one point to another, on the bed."""
    u = (tall or LETTER[0]) / 4.0
    out, x = [], at[0]
    for ch in text:
        if ch != " ":
            out += [((x + a[0] * u, at[1] + a[1] * u), (x + b[0] * u, at[1] + b[1] * u)) for a, b in STROKES[ch]]
        x += 3.2 * u
    return out


def wide(text, tall=None):
    return (3.2 * len(text) - 1.2) * (tall or LETTER[0]) / 4.0


def main():
    os.makedirs(OUT, exist_ok=True)
    n = json.load(open(SLED))
    nominal = [tuple(q) for q in n["tile"]["outline"]]
    cx = (max(q[0] for q in nominal) + min(q[0] for q in nominal)) / 2
    cy = (max(q[1] for q in nominal) + min(q[1] for q in nominal)) / 2
    nominal = [(q[0] - cx, q[1] - cy) for q in nominal]         # the tile about the middle of its box
    tile = grown(nominal, -COMP_OUT)                             # as drawn for the printer
    pocket_true = grown(nominal, FIT)                            # the pocket as it should come out
    pocket = grown(nominal, FIT + COMP_IN)                       # as drawn
    gap = min(min(math.hypot(q[0] - t[0], q[1] - t[1]) for t in nominal) for q in pocket_true)
    if abs(gap - FIT) > 0.02:
        raise SystemExit(f"the pocket stands {gap:.3f} off the tile somewhere, not {FIT}")

    marked = pairs(nominal)
    if len(marked) < PAIRS:
        raise SystemExit(f"only {len(marked)} places a micrometer sits square on the tile")

    def room(m):
        """How far in from the edge the tile runs behind the nearer of a pair's two places: the pair with least gets one dot."""
        deg, (_, a, b, _) = m
        d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
        r = 0.0
        while r < 12.0 and all(inside((q[0] + sg * d[0] * (r + 0.5), q[1] + sg * d[1] * (r + 0.5)), nominal) for q, sg in ((a, -1.0), (b, 1.0))):
            r += 0.5
        return r
    marked.sort(key=room)
    dots = []
    for k, (deg, (w, a, b, aside)) in enumerate(marked):
        d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
        if abs(aside) > ANVIL / 4:
            raise SystemExit("a pair's two places are not opposite each other")
        for q, sg in ((a, -1.0), (b, 1.0)):
            for j in range(k + 1):                               # k + 1 dots in a row running in from the edge
                inn = DOT[2] + j * 2.0 * DOT[0]
                c = (q[0] + sg * d[0] * inn, q[1] + sg * d[1] * inn)
                if not inside(c, grown(nominal, -DOT[0])):
                    raise SystemExit(f"a dot of pair {k + 1} is at the tile's edge")
                dots.append(c)
        print(f"pair {k + 1}: {w:.3f} mm across, at {deg:.2f} deg, its two places {abs(aside):.3f} aside of each other")

    xs, ys = [q[0] for q in pocket], [q[1] for q in pocket]
    slot_x0 = max(xs) + PLATE_AROUND
    slots = [((slot_x0, slot_x0 + SLOT[0]), (2.0, 2.0 + SLOT[1])), ((slot_x0, slot_x0 + SLOT[1]), (-2.0 - PLATE_AROUND - SLOT[0], -2.0 - PLATE_AROUND))]
    slots = [((x[0] - COMP_IN, x[1] + COMP_IN), (y[0] - COMP_IN, y[1] + COMP_IN)) for x, y in slots]
    plate = ((min(xs) - PLATE_AROUND, slot_x0 + SLOT[1] + PLATE_AROUND), (min(min(ys), slots[1][1][0]) - PLATE_AROUND, max(max(ys), slots[0][1][1]) + PLATE_AROUND))
    arm = (ARM[0] - 2 * COMP_OUT, ARM[1] - 2 * COMP_OUT)

    path = os.path.join(OUT, "tile_gauge.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "tile_gauge"})
    r4 = lambda pts: [(round(x, 4), round(y, 4)) for x, y in pts]
    rect = lambda x, y: [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]

    def prism(p, name, pts, z, op="new"):
        s = p.sketch("top", z[0], name)
        p.polygon(s, r4([(x * SCALE, y * SCALE) for x, y in pts]))
        return p.extrude(s, z[1] - z[0], op=op, name=name)

    def engrave(p, lines, shift=(0.0, 0.0)):
        """Each stroke its own slot, cut down from the top face."""
        for a, b in lines:
            sk = p.sketch("top", THICK - LETTER[2], "label")
            p.slot(sk, tuple(round((a[i] + shift[i]) * SCALE, 4) for i in (0, 1)), tuple(round((b[i] + shift[i]) * SCALE, 4) for i in (0, 1)), LETTER[1])
            p.cut(sk, LETTER[2] + 0.5, name="label")

    name = f"P{PRINT}"
    # On the tile: where there is most room, by trying a grid of places for the middle of the label.
    need = [(sx * wide(name) / 2, sy * LETTER[0] / 2) for sx in (-1, 1) for sy in (-1, 1)]
    room = lambda c: min(min(math.hypot(c[0] + q[0] - t[0], c[1] + q[1] - t[1]) for t in nominal + dots) for q in need + [(0.0, 0.0)])
    spots = [(x * 0.5, y * 0.5) for x in range(-40, 41) for y in range(-40, 41) if all(inside((x * 0.5 + q[0], y * 0.5 + q[1]), nominal) for q in need)]
    spot = max(spots, key=room)
    if room(spot) < 2.0:
        raise SystemExit(f"the tile's label is {room(spot):.1f} from its edge or a dot")
    tile_label = strokes(name, (spot[0] - wide(name) / 2, spot[1] - LETTER[0] / 2))
    # On the plate: along its front margin, under the pocket: the print, and which way X ran.
    plate_text = f"{name} X->"
    plate_label = strokes(plate_text, (plate[0][0] + 3.0, plate[1][0] + (PLATE_AROUND - LETTER[0]) / 2))
    if any(inside(q, grown(pocket, 1.2)) for ln in plate_label for q in ln) or plate[0][0] + 3.0 + wide(plate_text) > slots[1][0][0] - 2.0 and plate[1][0] + PLATE_AROUND > slots[1][1][0] - 1.0:
        raise SystemExit("the plate's label is in the pocket or a slot")
    # Beside each slot, its name: S1 is 10 along X and 20 along Y, S2 the other way round.
    s1, s2 = slots
    slot_label = (strokes("S1", (s1[0][1] + 3.0, (s1[1][0] + s1[1][1] - LETTER[0]) / 2))
                  + strokes("S2", ((s2[0][0] + s2[0][1] - wide("S2")) / 2, s2[1][0] - (PLATE_AROUND + LETTER[0]) / 2)))
    if s1[0][1] + 3.0 + wide("S1") > plate[0][1] - 1.5 or s2[1][0] - (PLATE_AROUND + LETTER[0]) / 2 < plate[1][0] + 1.5:
        raise SystemExit("a slot's label is off the plate")
    plate_label = plate_label + slot_label
    plate_text = plate_text + " S1 S2"
    # On the L: X on the arm that lies along X, Y on the other, the print at the corner.
    l_label = (strokes("X", (arm[0] - 8.0, (arm[1] - LETTER[0]) / 2)) + strokes("Y", ((arm[1] - 2.0) / 2, arm[0] - 8.0))
               + strokes(name, ((arm[1] - wide(name, 3.0)) / 2 + 0.3, (arm[1] - 3.0) / 2), 3.0))
    cut_len = lambda lines: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in lines)

    def positive(p):
        prism(p, "the tile", tile, (0.0, THICK))
        s = p.sketch("top", THICK, "dots")
        for c in dots:
            p.point(s, (round(c[0] * SCALE, 4), round(c[1] * SCALE, 4)))
        p.hole(s, DOT[0], depth=DOT[1], name="dots")
        engrave(p, tile_label)

    def negative(p):
        prism(p, "plate", rect(*plate), (0.0, THICK))
        prism(p, "the tile's pocket", pocket, (-0.5, THICK + 0.5), op="remove")
        for k, (x, y) in enumerate(slots):
            prism(p, f"slot {k + 1}", rect(x, y), (-0.5, THICK + 0.5), op="remove")
        engrave(p, plate_label)

    def l_gauge(p):
        prism(p, "L", [(0.0, 0.0), (arm[0], 0.0), (arm[0], arm[1]), (arm[1], arm[1]), (arm[1], arm[0]), (0.0, arm[0])], (0.0, THICK))
        engrave(p, l_label)

    parts = [("Tile, the positive", positive, "positive.stl"), ("Pocket plate, the negative", negative, "negative.stl"), ("L gauge", l_gauge, "l_gauge.stl")]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "A positive and a negative of the Spectre tile"}, {"type": "rename_tab", "tab": 1, "name": parts[0][0]}]})
    tabs, made = {}, {}
    for i, (title, make, stl) in enumerate(parts):
        tabs[title] = 1 if i == 0 else new_tab(mcp, {"type": "add_part_studio", "name": title})
        part = Part(mcp, tabs[title], title)
        make(part)
        made[title] = part.bodies()
        if len(made[title]) != 1:
            raise SystemExit(f"{title} is {len(made[title])} bodies")
        part.export(os.path.join(OUT, stl))
        print(f"{title}: {made[title][0][1]:.0f} mm3")
    # one plate to print: the three laid apart on the bed, the tile beside its pocket and not in it
    gapx = 6.0
    tile_at = (plate[0][0] - gapx - max(q[0] for q in tile), 0.0)
    l_at = (plate[0][0], plate[1][1] + gapx)

    def one_plate(p):
        prism(p, "the tile", [(q[0] + tile_at[0], q[1] + tile_at[1]) for q in tile], (0.0, THICK))
        sk = p.sketch("top", THICK, "dots")
        for c in dots:
            p.point(sk, (round((c[0] + tile_at[0]) * SCALE, 4), round((c[1] + tile_at[1]) * SCALE, 4)))
        p.hole(sk, DOT[0], depth=DOT[1], name="dots")
        engrave(p, tile_label, tile_at)
        prism(p, "plate", rect(*plate), (0.0, THICK))
        prism(p, "the tile's pocket", pocket, (-0.5, THICK + 0.5), op="remove")
        for k, (x, y) in enumerate(slots):
            prism(p, f"slot {k + 1}", rect(x, y), (-0.5, THICK + 0.5), op="remove")
        engrave(p, plate_label)
        prism(p, "L", [(l_at[0] + x, l_at[1] + y) for x, y in [(0.0, 0.0), (arm[0], 0.0), (arm[0], arm[1]), (arm[1], arm[1]), (arm[1], arm[0]), (0.0, arm[0])]], (0.0, THICK))
        engrave(p, l_label, l_at)
    title = "All three, one plate to print"
    tabs[title] = new_tab(mcp, {"type": "add_part_studio", "name": title})
    part = Part(mcp, tabs[title], title)
    one_plate(part)
    made[title] = part.bodies()
    if len(made[title]) != 3:
        raise SystemExit(f"the plate is {len(made[title])} bodies")
    part.export(os.path.join(OUT, "plate.stl"))
    xs_all = (tile_at[0] + min(q[0] for q in tile), plate[0][1])
    ys_all = (plate[1][0], l_at[1] + arm[0])
    bed = ((xs_all[1] - xs_all[0]) * SCALE, (ys_all[1] - ys_all[0]) * SCALE)
    print(f"one plate: {bed[0]:.0f} x {bed[1]:.0f} on the bed, " + ", ".join(f"{v:.0f} mm3" for _, v in made[title]))
    asm = new_tab(mcp, {"type": "add_assembly", "name": "As printed, and the tile in its pocket"})
    place = {"Tile, the positive": (0.0, 0.0, 0.0), "Pocket plate, the negative": (0.0, 0.0, 0.0), "L gauge": (plate[0][0], plate[1][1] + 10.0, 0.0)}
    ops = [{"type": "assembly", "tab": asm, "op": {"type": "add_instance", "studio": tabs[t], "body": 0, "name": t, "fixed": True,
                                                   "placement": {"position": {"x": place[t][0], "y": place[t][1], "z": place[t][2]}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}}}
           for t, _, _ in parts]
    text = mcp.call("apply", {"ops": ops})
    if "ERROR:" in text:
        raise SystemExit(text)
    mcp.call("screenshot", {"tab": asm, "view": "0.15,-0.35,0.9", "width": 1700, "height": 1200, "path": os.path.join(OUT, "tile_gauge.png")})
    mcp.close()

    numbers = {
        "edge": n["edge"], "bulge": n["bulge"], "gap": n["gap"], "bit": n["bit"], "thick": THICK, "fit": FIT, "comp_out": COMP_OUT, "comp_in": COMP_IN, "scale": SCALE,
        "tile": {"outline": [[round(x, 4), round(y, 4)] for x, y in nominal], "area": area(nominal), "drawn_area": area(tile)},
        "pocket": {"outline": [[round(x, 4), round(y, 4)] for x, y in pocket], "area": area(pocket), "off": gap},
        "plate": plate, "slots": slots, "slot": SLOT, "arm": ARM, "arm_drawn": arm, "anvil": ANVIL, "dot": DOT, "dots": len(dots), "bed": bed, "print": PRINT, "letter": LETTER,
        "labels": {"Tile, the positive": [name, cut_len(tile_label)], "Pocket plate, the negative": [plate_text, cut_len(plate_label)], "L gauge": ["X Y " + name, cut_len(l_label)]},
        "pairs": [{"deg": deg, "across": w, "a": list(a), "b": list(b), "aside": aside} for deg, (w, a, b, aside) in marked],
        "bodies": {k: [list(v) for v in b_] for k, b_ in made.items()},
    }
    with open(os.path.join(OUT, "tile_gauge.json"), "w") as fh:
        json.dump(numbers, fh)
    print(f"the tile {area(nominal):.1f} mm2, its pocket {FIT} off it all round; plate {plate[0][1] - plate[0][0]:.0f} x {plate[1][1] - plate[1][0]:.0f}; done")


if __name__ == "__main__":
    main()
