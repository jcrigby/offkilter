"""A print to hold: the lid as it stands, 3 1/4 in over a 3/16 in frame
with a 6.9 mm tile edge and the window's corners rounded, its tiles' top edges rounded over, three
tiles out and one beside it.

The first of these was the 3.75 in lid at a 9 mm edge, 1/4 in thick,
without a frame (printed 2026-12-05). Having held it, the owner asked
for the frame, the smaller lid and 0.5 mm gaps, and then for the lid
as it is built: a 1/8 in floor let into the 1/4 in frame, the field's
tiles 1/8 in and glued to it, flush with the frame; three tiles out,
the floor bare where they were; two of the three, 3/16 in, glued on
top of the field as if set down there mid-puzzle (in the box they are
fastened through drilled holes to the mechanism, and may hang over a
hole's edge; here they are kept clear of the holes so nothing prints
over air); and the third, which lives in the hidden compartment,
beside the lid. What follows was written for the first print.

The owner likes the 3.75 in lid and wants the 9 mm tile in the hand
before it is settled, eased at its edges the way the earlier line
sample was (`examples/spectre-cauls/gap_sample.py --round`), since
that showed what rounded-over tiles look and feel like. This is that
sample again for the lid as it now stands: the whole square, the
leaning half-ellipse tile, the 0.7 mm gap. Every tile is a pad the
wood's 1/4 in high on a thin base, so the gaps are as deep as they
will be; three are left out to show what is under them, and one of
those is printed beside the lid, to turn over in the fingers.

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/sample.py

Writes out/lid_sample.stl, out/lid_sample.png and out/lid_sample.json.
The roundover is built as the printer builds one at its 0.2 mm
layers: the pad stops its radius short of the top and each layer
above is the tile eroded to where the circle stands at that height.
"""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, clip_to  # noqa: E402
sys.path.insert(0, HERE)
from build import BEZEL, BIT, CHAMFER, CORNER, EASE, EDGE, FIELD, FLOOR, GAP, INSET, LID, LOOSE, SCALE, STICK, THICKNESS, frame, rounded  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
SIDE = FIELD                                    # the square the tiles are trimmed to; the lid, frame, tile and gap are build.py's
CURVE, BULGE = "ellipse", 0.4                   # as build.py
PAD, BASE, SINK = THICKNESS, INSET, 0.0         # the field's tiles; as much of the floor as is inside the frame, so the print is the frame's 1/4 in tall (the floor's last 1/32 in, below the frame, is left off); and nothing sunk.
# (The first print's pads were the wood's 1/4 in on a 1.5 mm base; a first drawing had them 3 mm, which the owner questioned.)
TAKE, COMPLETE = 3, 0.6                         # tiles taken out to show what is under them, the first printed beside the lid: the nearest to the lower right corner that are at least this much of a tile (the owner's rule, 2026-12-05)
SLIVER = 3.0                                    # mm2: corners of tiles under this are not drawn, being less than the nozzle prints
MARGIN = 0.0                                    # base past the lid: none, so the print is the lid's own 3 1/4 in square and 1/4 in tall, the frame's height, with the 1/16 in base as the floor the tiles rest on (the owner, 2026-12-05; a 2 mm flange and a 1.5 mm base before)
LAYER = 0.2                                     # the printer's layer: the chamfers are stepped at it
LAP = 0.05                                      # each step starts this far down in the one under it, so the slicer joins them
PERCH = ((1.5, 1.5, 25.0), (None, 1.5, -40.0))  # the two tiles glued on top: how far each stops short of the lid's left edge and of its top edge, and its turn. The first is in the upper left corner, over the frame; the second is as near it as leaves APART between them, over the frame too (the owner, 2026-12-05). The millimetres and the turns are mine
APART = 1.5                                     # between the two
BESIDE = 5.0                                    # from the base to the loose tile


def steps(depth):
    """A chamfer `depth` deep as the printer's layers, bottom up: (how far below the top the step starts, how far it ends, how far in its wall stands)."""
    n = max(1, round(depth / LAYER))
    return [(depth - k * depth / n, depth - (k + 1) * depth / n, (k + 0.5) * depth / n) for k in range(n)]


def area(o):
    return sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) / 2.0


def tidy(o):
    """Anticlockwise, without points that repeat."""
    out = []
    for q in o:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 2e-3:
            out.append((float(q[0]), float(q[1])))
    while len(out) > 3 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= 2e-3:
        out.pop()
    return out if area(out) > 0 else out[::-1]


def shrunk(o, d):
    """The outline moved `d` in all round, corner by corner. Good where
    the outline curves more gently than `d`, as the tile does; a
    piece too thin for it is tried at half, and then left as it is."""
    o = tidy(o)
    while d > 0.04:
        out = []
        for i in range(len(o)):
            (x0, y0), (x1, y1), (x2, y2) = o[i - 1], o[i], o[(i + 1) % len(o)]
            l1, l2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
            n1, n2 = (-(y1 - y0) / l1, (x1 - x0) / l1), (-(y2 - y1) / l2, (x2 - x1) / l2)
            k = d / max(0.35, 1.0 + n1[0] * n2[0] + n1[1] * n2[1])
            out.append((x1 + (n1[0] + n2[0]) * k, y1 + (n1[1] + n2[1]) * k))
        if 0 < area(out) < area(o) and all(inside(q, o) for q in out) \
                and min(math.hypot(q[0] - a[0], q[1] - a[1]) for q in out[::3] for a in o) > 0.6 * d:
            return out
        d /= 2.0
    return o


def ears(o):
    """The outline cut into triangles on its own points (ear clipping)."""
    idx, out = list(range(len(o))), []
    cross = lambda a, b, c: (o[b][0] - o[a][0]) * (o[c][1] - o[a][1]) - (o[b][1] - o[a][1]) * (o[c][0] - o[a][0])
    while len(idx) > 3:
        n, best = len(idx), None
        for k in range(n):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % n]
            if cross(a, b, c) <= 1e-12:
                continue
            if not any(q not in (a, b, c) and cross(a, b, q) >= -1e-12 and cross(b, c, q) >= -1e-12 and cross(c, a, q) >= -1e-12 for q in idx):
                best = k
                break
        if best is None:                        # nothing clean: take the flattest corner, a triangle of no size
            best = min(range(n), key=lambda k: abs(cross(idx[k - 1], idx[k], idx[(k + 1) % n])))
        out.append((idx[best - 1], idx[best], idx[(best + 1) % n]))
        idx.pop(best)
    out.append(tuple(idx))
    return out


def prism(o, z0, z1):
    """The outline from z0 to z1 as a closed shell of triangles, each nine numbers."""
    o = tidy(o)
    out = []
    for a, b, c in ears(o):
        out.append((*o[a], z1, *o[b], z1, *o[c], z1))
        out.append((*o[a], z0, *o[c], z0, *o[b], z0))
    for i in range(len(o)):
        a, b = o[i - 1], o[i]
        out.append((*a, z0, *b, z0, *b, z1))
        out.append((*a, z0, *b, z1, *a, z1))
    return out


def eased(o, top):
    """The chamfered top of a piece whose outline is `o` and whose top is at `top`: the shells of its steps."""
    out = []
    for t0, t1, d in steps(EASE):
        out += prism(shrunk(o, d), top - t0 - LAP, top - t1)
    return out


def chamfered(lo, hi, c):
    """The square from lo to hi with its corners cut off c along each side."""
    return [(lo + c, lo), (hi - c, lo), (hi, lo + c), (hi, hi - c), (hi - c, hi), (lo + c, hi), (lo, hi - c), (lo, lo + c)]


def inside(q, outline):
    """Is the point in the outline (even-odd)?"""
    x, y = q
    odd = False
    for i in range(len(outline)):
        (x0, y0), (x1, y1) = outline[i - 1], outline[i]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            odd = not odd
    return odd


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "lid_sample.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "lid sample"})
    p = Part(mcp, 1, "lid sample")
    common = {"width": SIDE, "height": SIDE, "edge": EDGE, "curve": CURVE, "bulge": BULGE, "bit": BIT}
    floor = -BASE - SINK
    # Which tiles come out, from the flat layout, which names the tile
    # each piece is cut from.
    r = json.loads(mcp.call("spectre_layout", {"gap": GAP, "whole": False, "scrap": 0.0, **common}))
    full = max(q["area"] for q in r["pieces"])
    there = {}
    for q in r["pieces"]:
        there.setdefault(q["tile"], []).append(q)
    def far(tile):
        """From the lower right corner to the middle of the tile's largest piece."""
        o = max(there[tile], key=lambda q: q["area"])["outline"]
        a = sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) / 2.0
        cx = sum((o[i - 1][0] + o[i][0]) * (o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1]) for i in range(len(o))) / (6.0 * a)
        cy = sum((o[i - 1][1] + o[i][1]) * (o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1]) for i in range(len(o))) / (6.0 * a)
        return math.hypot(cx - SIDE, cy)
    share = {t: sum(q["area"] for q in qs) / full for t, qs in there.items()}
    REMOVED = tuple(sorted((t for t in there if share[t] >= COMPLETE), key=far)[:TAKE])
    print("taken out, nearest the lower right corner first:", ", ".join(f"tile {t} ({share[t]:.0%} of a tile, {far(t):.0f} mm off)" for t in REMOVED))
    # The one printed beside the lid: the nearest that is a whole tile, if one of them is.
    aside = next((t for t in REMOVED if all(q["whole"] for q in there[t])), REMOVED[0])
    # The lid: its pieces as pads up to where their chamfer starts; the
    # chamfer's steps are shells of this script's own (the tiling will
    # not draw a gap wide enough to step it back that far).
    extra, size = [], None
    p.feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": -SINK}, "thickness": PAD - EASE + SINK,
               "gap": GAP, "whole": False, "scrap": 0.0, "show": "design", "name": "lid", **common})
    pads = len(p.bodies())
    # The field's corners, rounded to follow the window's.
    corners = rounded(0.0, SIDE, CORNER - GAP)
    s = p.sketch("top", -SINK, "the field's rounded square")
    p.polygon(s, [(round(x, 5), round(y, 5)) for x, y in corners])
    p.extrude(s, PAD - EASE + SINK, op="intersect", name="corners rounded")
    bad = [f for f in p.report()["features"] if f.get("error")]
    if bad:
        raise RuntimeError(bad[0]["error"])
    for q in r["pieces"]:
        o = clip_to(q["outline"], corners)
        if q["tile"] not in REMOVED and len(o) > 2 and abs(area(o)) > 0.05:
            extra += eased(o, PAD)
    s = p.sketch("top", floor, "base")
    out = GAP + BEZEL                           # from the field to the lid's edge
    p.polygon(s, [(round(x, 5), round(y, 5)) for x, y in chamfered(-out, SIDE + out, CHAMFER)])
    p.extrude(s, BASE, op="new", name="base")
    # The frame as routed: sides of 3/16 in, the window's corners
    # round, each stick its own body; its upright corners chamfered,
    # and its top edges, the outside one CHAMFER and the inside one
    # EASE as the tiles are.
    for name, pts, _ in frame():
        s = p.sketch("top", 0.0, name)
        p.polygon(s, [(round(x, 5), round(y, 5)) for x, y in pts])
        p.extrude(s, STICK - BASE - CHAMFER, op="new", name=name)
    for t0, t1, d in steps(CHAMFER):
        for _, pts, _ in frame(inside=d, wider=max(0.0, d - (CHAMFER - EASE))):
            extra += prism(pts, PAD - t0 - LAP, PAD - t1)
    others = [t for t in REMOVED if t != aside]
    w = json.loads(mcp.call("spectre_layout", {"gap": GAP, "whole": True, **common}))
    perched = {t: next(q for q in w["pieces"] if q["tile"] == t) for t in others}
    loose = max((q for q in r["pieces"] if q["tile"] == aside), key=lambda q: q["area"])
    # The other two, whole, glued on top as if set down there while the
    # puzzle is put together: each turned and moved to where PERCH
    # says, standing on the field's tiles and the frame.
    gone = [q["outline"] for q in json.loads(mcp.call("spectre_layout", {"gap": 0.0, "whole": True, **common}))["pieces"] if q["tile"] in REMOVED]
    spots, placed = [], []
    for t, (left, down, turn) in zip(others, PERCH):
        o = perched[t]["outline"]
        mx, my = sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o)
        c, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        put = lambda pts, px, py: [(px + (x - mx) * c - (y - my) * sn, py + (x - mx) * sn + (y - my) * c) for x, y in pts]
        rel = put(o, 0.0, 0.0)
        py = SIDE + out - down - max(q[1] for q in rel)
        if left is not None:
            left = -out + left - min(q[0] for q in rel)
        else:
            # As near the one before as leaves APART between their outlines.
            left = next(x / 2 for x in range(0, int(4 * SIDE))
                        if x / 2 > spots[-1][0] and min(math.hypot(a[0] - b[0], a[1] - b[1]) for a in put(o, x / 2, py) for b in placed[-1]) >= APART
                        and not any(inside(a, placed[-1]) for a in put(o, x / 2, py)) and not any(inside(b, put(o, x / 2, py)) for b in placed[-1]))
        px = left
        pts = put(o, px, py)
        if min(min(q) for q in pts) < -out or max(max(q) for q in pts) > SIDE + out:
            raise RuntimeError(f"tile {t} stands past the lid's edge")
        if any(inside(q, h) for q in pts for h in gone):
            raise RuntimeError(f"tile {t} hangs over a hole, which this print cannot do without support")
        spots.append((px, py))
        placed.append(pts)
        s = p.sketch("top", PAD, f"perched tile {t}")
        p.polygon(s, [(round(x, 4), round(y, 4)) for x, y in pts])
        p.extrude(s, LOOSE - EASE, op="new", name=f"perched tile {t}")
        extra += eased(pts, PAD + LOOSE)
    over = [sum(1 for x, y in pts if not (0 <= x <= SIDE and 0 <= y <= SIDE)) / len(pts) for pts in placed]
    print("glued on top at", spots, "over the frame:", [f"{v:.0%}" for v in over])
    # One of the three, stood on the plate beside the base.
    xs, ys = [q[0] for q in loose["outline"]], [q[1] for q in loose["outline"]]
    dx, dy = SIDE + out + MARGIN + BESIDE - min(xs), SIDE / 2 - (min(ys) + max(ys)) / 2
    size = (max(xs) - min(xs), max(ys) - min(ys), loose["area"])
    pts = [(x + dx, y + dy) for x, y in loose["outline"]]
    s = p.sketch("top", floor, "loose tile")
    p.polygon(s, [(round(x, 4), round(y, 4)) for x, y in pts])
    p.extrude(s, LOOSE - EASE, op="new", name="loose tile")
    extra += eased(pts, floor + LOOSE)
    stl = os.path.join(OUT, "lid_sample.stl")
    mcp.call("export", {"tab": 1, "format": "stl", "path": stl})
    # The three tiles come out of the mesh: every pad is its own closed
    # shell lying inside its tile's outline, so a triangle with all its
    # corners inside one of the three outlines (drawn at half the gap,
    # to stand a little outside the pad) and above the base is theirs.
    # The picture below reads the STL back, which refuses a mesh that
    # does not close: a pad half taken out would stop the build there.
    # The outlines are the whole tiles', so a corner on the lid's own
    # edge, where the square cut the tile, is inside too.
    r = json.loads(mcp.call("spectre_layout", {"gap": GAP / 2.0, "whole": True, **common}))
    holes = [q["outline"] for q in r["pieces"] if q["tile"] in REMOVED]
    assert len(holes) == TAKE, len(holes)
    data = open(stl, "rb").read()
    count = struct.unpack_from("<I", data, 80)[0]
    kept, out = [], 0
    for i in range(count):
        v = struct.unpack_from("<12f", data, 84 + 50 * i)
        corners = [(v[3 + 3 * k], v[4 + 3 * k], v[5 + 3 * k]) for k in range(3)]
        if all(-SINK - 1e-4 < z < PAD - EASE + 1e-4 for _, _, z in corners) and any(all(inside((x, y), o) for x, y, _ in corners) for o in holes):
            out += 1
        else:
            kept.append(v)
    with open(stl, "wb") as f:
        f.write(b"offkilter lid sample".ljust(80, b"\0") + struct.pack("<I", len(kept) + len(extra)))
        for v in kept:
            f.write(struct.pack("<12f", *v) + b"\0\0")
        for v in extra:
            ux, uy, uz, wx, wy, wz = v[3] - v[0], v[4] - v[1], v[5] - v[2], v[6] - v[0], v[7] - v[1], v[8] - v[2]
            n = (uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx)
            ln = math.sqrt(sum(k * k for k in n)) or 1.0
            f.write(struct.pack("<12f", *(k / ln for k in n), *v) + b"\0\0")
    mcp.close()
    for left in (path, os.path.join(OUT, "lid-sample.okpart")):     # the server names its file after the document
        if os.path.exists(left):
            os.remove(left)
    # The picture is of the STL itself, read back.
    view = os.path.join(OUT, "lid_sample_view.okpart")
    mcp = Mcp(view)
    mcp.call("create_document", {"name": "lid sample view"})
    mcp.call("import", {"path": stl, "name": "lid sample", "tab": 1})
    report = mcp.call("report", {"tab": 1})
    if "ERROR" in report:
        raise RuntimeError(report[:400])
    mcp.call("screenshot", {"tab": 1, "view": "0.3,-0.8,0.6", "width": 1800, "height": 1200, "path": os.path.join(OUT, "lid_sample.png")})
    mcp.close()
    for left in (view, os.path.join(OUT, "lid-sample-view.okpart")):
        if os.path.exists(left):
            os.remove(left)
    numbers = {"lid": LID, "bezel": BEZEL, "corner": CORNER, "side": SIDE, "edge": EDGE, "gap": GAP, "ease": EASE, "chamfer": CHAMFER, "pad": PAD, "base": BASE, "sink": SINK, "pads": pads, "triangles": len(kept) + len(extra), "triangles_out": out, "aside": aside, "removed": [{"tile": t, "share": share[t], "from_corner": far(t)} for t in REMOVED],
               "height": PAD + BASE + SINK + LOOSE, "frame": STICK, "perched": [{"tile": t, "at": list(at), "turn": q[2], "over_frame": v} for t, at, q, v in zip(others, spots, PERCH, over)], "tile": {"long": size[0], "wide": size[1], "area": size[2], "thickness": LOOSE},
               "plate": [LID + 2 * MARGIN + BESIDE + size[0], LID + 2 * MARGIN], "stl_bytes": os.path.getsize(stl)}
    with open(os.path.join(OUT, "lid_sample.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"lid {LID:.2f} square over a {BEZEL:.2f} frame, field {SIDE:.2f}, {pads} pads {PAD} high on a {BASE} base, {TAKE} tiles out, top edges chamfered {EASE}, the frame's {CHAMFER:.2f}; "
          f"loose tile {size[0]:.1f} x {size[1]:.1f}, {LOOSE} thick; plate {numbers['plate'][0]:.0f} x {numbers['plate'][1]:.0f}; wrote {stl}")


if __name__ == "__main__":
    main()
