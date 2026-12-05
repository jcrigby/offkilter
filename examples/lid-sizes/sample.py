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
from okmcp import Mcp, Part  # noqa: E402
sys.path.insert(0, HERE)
from build import BEZEL, BIT, CORNER, EDGE, FIELD, FLOOR, GAP, INSET, LID, LOOSE, SCALE, STICK, THICKNESS, frame, rounded  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4
SIDE = FIELD                                    # the square the tiles are trimmed to; the lid, frame, tile and gap are build.py's
CURVE, BULGE = "ellipse", 0.4                   # as build.py
PAD, BASE, SINK = THICKNESS, INSET, 0.0         # the field's tiles; as much of the floor as is inside the frame, so the print is the frame's 1/4 in tall (the floor's last 1/32 in, below the frame, is left off); and nothing sunk.
# (The first print's pads were the wood's 1/4 in on a 1.5 mm base; a first drawing had them 3 mm, which the owner questioned.)
TAKE, COMPLETE = 3, 0.6                         # tiles taken out to show what is under them, the first printed beside the lid: the nearest to the lower right corner that are at least this much of a tile (the owner's rule, 2026-12-05)
SLIVER = 3.0                                    # mm2: corners of tiles under this are not drawn, being less than the nozzle prints
MARGIN = 0.0                                    # base past the lid: none, so the print is the lid's own 3 1/4 in square and 1/4 in tall, the frame's height, with the 1/16 in base as the floor the tiles rest on (the owner, 2026-12-05; a 2 mm flange and a 1.5 mm base before)
ROUND = 0.4                                     # the radius on the top edges: the first print's 0.6 scaled with the tile, to a whole number of layers
LAYER = 0.2                                     # the printer's layer
WIDEST = 1.14 * SCALE                                   # the widest gap the tiling builds at this edge: past it the erosion crosses itself
PERCH = (25.0, -40.0)                           # how far each of the two tiles glued on top is turned. Where they sit is found: inside the field, as clear of the three holes and of each other as can be. My placing; the owner has not said where
BESIDE = 5.0                                    # from the base to the loose tile


def layers(top):
    """The slabs of a rounded-over piece `top` high: (z0, z1, how far in from the outline)."""
    steps = max(1, round(ROUND / LAYER))
    out = [(None, top - ROUND, 0.0)]
    for i in range(steps):
        h = (i + 0.5) * ROUND / steps
        # The top layer wants 0.27 in and gets 0.22: a twentieth of a
        # millimetre, under what a 0.4 nozzle draws.
        inset = min(ROUND - math.sqrt(max(0.0, ROUND * ROUND - h * h)), (WIDEST - GAP) / 2.0)
        z0 = top - ROUND + i * ROUND / steps
        out.append((z0 - 0.05, z0 + ROUND / steps, inset))
    return out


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
    # The lid: its pieces as pads the wood's height, sunk into the base.
    pads, size = None, None
    for z0, z1, inset in layers(PAD):
        z0 = -SINK if z0 is None else z0
        p.feature({"type": "add_spectre", "plane": {"type": "standard", "base": "top", "offset": z0}, "thickness": z1 - z0,
                   "gap": GAP + 2.0 * inset, "whole": False, "scrap": 0.0, "show": "design", "name": f"lid, {inset:.2f} in", **common})
        if pads is None:
            pads = len(p.bodies())
    # The field's corners, rounded to follow the window's.
    s = p.sketch("top", -SINK, "the field's rounded square")
    p.polygon(s, [(round(x, 5), round(y, 5)) for x, y in rounded(0.0, SIDE, CORNER - GAP)])
    p.extrude(s, PAD + SINK, op="intersect", name="corners rounded")
    bad = [f for f in p.report()["features"] if f.get("error")]
    if bad:
        raise RuntimeError(bad[0]["error"])
    s = p.sketch("top", floor, "base")
    out = GAP + BEZEL                           # from the field to the lid's edge
    p.rect(s, (-out - MARGIN, -out - MARGIN), (SIDE + out + MARGIN, SIDE + out + MARGIN))
    p.extrude(s, BASE, op="new", name="base")
    # The frame as routed: sides of 3/16 in, the window's corners
    # round, each stick its own body.
    for name, pts, _ in frame():
        s = p.sketch("top", 0.0, name)
        p.polygon(s, [(round(x, 5), round(y, 5)) for x, y in pts])
        p.extrude(s, STICK - BASE, op="new", name=name)
    loose = []
    others = [t for t in REMOVED if t != aside]
    perched = {t: [] for t in others}
    for z0, z1, inset in layers(LOOSE):
        r = json.loads(mcp.call("spectre_layout", {"gap": GAP + 2.0 * inset, "whole": False, "scrap": 0.0, **common}))
        loose.append(max((q for q in r["pieces"] if q["tile"] == aside), key=lambda q: q["area"]))
        w = json.loads(mcp.call("spectre_layout", {"gap": GAP + 2.0 * inset, "whole": True, **common}))
        for t in others:
            perched[t].append(next(q for q in w["pieces"] if q["tile"] == t))
    # The other two, whole, glued on top of the field as if set down
    # there while the puzzle is put together: each turned and moved to
    # where PERCH says, standing on the field's tiles.
    gone = [q["outline"] for q in json.loads(mcp.call("spectre_layout", {"gap": 0.0, "whole": True, **common}))["pieces"] if q["tile"] in REMOVED]
    spots = []
    for t, turn in zip(others, PERCH):
        o = perched[t][0]["outline"]
        mx, my = sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o)
        c, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        put = lambda pts, px, py: [(px + (x - mx) * c - (y - my) * sn, py + (x - mx) * sn + (y - my) * c) for x, y in pts]
        best = None
        for i in range(0, int(SIDE) + 1, 2):
            for j in range(0, int(SIDE) + 1, 2):
                pts = put(o, i, j)
                if min(min(q) for q in pts) < 1.0 or max(max(q) for q in pts) > SIDE - 1.0:
                    continue
                over = sum(any(inside(q, h) for h in gone) for q in pts)
                clear = min([math.hypot(i - a, j - b) for a, b in spots] or [1e9])
                score = (-over, min(clear, 40.0) + min(min(math.hypot(q[0] - a, q[1] - b) for h in gone for a, b in h[::4]) for q in pts[::4]))
                if best is None or score > best[0]:
                    best = (score, i, j)
        (_, (px, py)), over = (None, best[1:]), -best[0][0]
        if over:
            raise RuntimeError(f"no place for tile {t} clear of the holes")
        spots.append((px, py))
        for k, ((z0, z1, inset), tile) in enumerate(zip(layers(LOOSE), perched[t])):
            z0 = 0.0 if z0 is None else z0
            s = p.sketch("top", PAD + z0, f"perched tile {t}, {inset:.2f} in")
            p.polygon(s, [(round(x, 4), round(y, 4)) for x, y in put(tile["outline"], px, py)])
            p.extrude(s, z1 - z0, op="new" if k == 0 else "add", name=f"perched tile {t}, {inset:.2f} in")
    print("glued on top at", spots)
    # One of the three, stood on the plate beside the base.
    for k, ((z0, z1, inset), tile) in enumerate(zip(layers(LOOSE), loose)):
        if k == 0:
            xs, ys = [q[0] for q in tile["outline"]], [q[1] for q in tile["outline"]]
            dx, dy = SIDE + out + MARGIN + BESIDE - min(xs), SIDE / 2 - (min(ys) + max(ys)) / 2
            size = (max(xs) - min(xs), max(ys) - min(ys), tile["area"])
        z0 = 0.0 if z0 is None else z0
        s = p.sketch("top", floor + z0, f"loose tile, {inset:.2f} in")
        p.polygon(s, [(round(x + dx, 4), round(y + dy, 4)) for x, y in tile["outline"]])
        p.extrude(s, z1 - z0, op="new" if k == 0 else "add", name=f"loose tile, {inset:.2f} in")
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
        if all(-SINK - 1e-4 < z < PAD + 1e-4 for _, _, z in corners) and any(all(inside((x, y), o) for x, y, _ in corners) for o in holes):
            out += 1
        else:
            kept.append(v)
    with open(stl, "wb") as f:
        f.write(b"offkilter lid sample".ljust(80, b"\0") + struct.pack("<I", len(kept)))
        for v in kept:
            f.write(struct.pack("<12f", *v) + b"\0\0")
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
    numbers = {"lid": LID, "bezel": BEZEL, "corner": CORNER, "side": SIDE, "edge": EDGE, "gap": GAP, "round": ROUND, "pad": PAD, "base": BASE, "sink": SINK, "pads": pads, "triangles": len(kept), "triangles_out": out, "aside": aside, "removed": [{"tile": t, "share": share[t], "from_corner": far(t)} for t in REMOVED],
               "height": PAD + BASE + SINK + LOOSE, "frame": STICK, "perched": [{"tile": t, "at": list(at), "turn": turn} for t, at, turn in zip(others, spots, PERCH)], "tile": {"long": size[0], "wide": size[1], "area": size[2], "thickness": LOOSE},
               "plate": [LID + 2 * MARGIN + BESIDE + size[0], LID + 2 * MARGIN], "stl_bytes": os.path.getsize(stl)}
    with open(os.path.join(OUT, "lid_sample.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"lid {LID:.2f} square over a {BEZEL:.2f} frame, field {SIDE:.2f}, {pads} pads {PAD} high on a {BASE} base, {TAKE} tiles out, top edges rounded {ROUND}; "
          f"loose tile {size[0]:.1f} x {size[1]:.1f}, {LOOSE} thick; plate {numbers['plate'][0]:.0f} x {numbers['plate'][1]:.0f}; wrote {stl}")


if __name__ == "__main__":
    main()
