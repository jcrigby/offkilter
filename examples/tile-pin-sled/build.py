#!/usr/bin/env python3
"""A pin-router sled for the Spectre tile: six tiles cut out by hand, all the way round, one to one.

The router hangs under a table, its 3/32 in bit standing up through it
and never adjusted again. A 3/32 in pin hangs from an arm, dead over
the bit. Between them goes a printed sled, upside down as a sled goes:
the blank is taped under it and slides on the table, and sunk into its
top are six islands, each the tile full size, in one channel that
comes in from the plate's edge, goes round the first island, on to the
second and so to the sixth. The pin rides in the channel against each
island in turn, so the bit, under the pin, goes round each tile.

A pin router's trouble is the last inch of the cut: the piece comes
loose. Here the tiles and the waste are all taped to the sled, so
nothing comes loose until the sled is lifted off and the tape peeled.
The bit is under the sled from the first cut to the last, its tip in a
groove in the sled's underside. And because the channel runs out to
the edge, the sled slides onto the pin: the arm is never lifted.

The pin is no thicker than the bit, and that is forced: a pin fatter
than the bit wants a pattern smaller than the tile by half the
difference, a side, and the tile's necks are 2.6 mm wide. So each
island is the tile itself, and a tile, or the tile gauge's positive,
can be held against it.

The cut is two passes with the bit left alone: the first with a sheet
of 1/8 in hardboard on the table, which lifts the sled and the blank
off the bit by its thickness, the second with the sheet taken away.

The owner's ideas (2026-12-17), after the dome router: "Assume router
is in table. Pin is in arm above. An upside down sled ... could guide
the piece all the way around"; then, on seeing the channel run in
from the edge, that it "could go to multiple other outlines", and the
lift sheet, so that it is "a dirt simple hard mounted router table,
and you adjust the bit once with a gauge".

    cargo build --release -p ok-mcp
    python3 examples/tile-pin-sled/build.py
    cargo test -p ok-render --test tile_pin_sled   # what CI runs

Writes out/tile_pin_sled.okpart, sled.stl, setting_block.stl,
pin_holder.stl, height_gauge.stl, pictures and tile_pin_sled.json.

Frame: seen from above, the bit and the pin at the origin, x toward the
operator's right, z up from the table. The sled's own frame has the
middle of its plate at its origin; a tile's own frame has the middle of
the smallest circle round it there.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# The tile: the Missing Piece lid's, as examples/lid-sizes has it (docs/TO-VERIFY.md).
EDGE = 9.0 * (2.875 / 3.75)     # 6.9 mm: the 9 mm tile scaled to the 2 7/8 in window
CURVE, BULGE = "ellipse", 0.4   # the leaning half ellipse
GAP = 0.5                       # between tiles: each is cut half of it small, all round
THICK = 5 * IN / 32             # three 1/16 in veneers sanded to 5/32 in
DRAWN_BIT = 3.175 * (2.875 / 3.75)  # what the lid's drawings round the four inside corners to: 1/8 in, scaled with the tile

# The cutter and the follower.
BIT = 3 * IN / 32               # a 3/32 in spiral bit, 2.38 mm: the widest that cuts the inside corners as drawn (2.43). On a 1/8 in shank, so the Colt wants a 1/8 in collet or a sleeve. Not bought
PIN = 3 * IN / 32               # a 3/32 in drill blank. It cannot be fatter than the bit: see the docstring
EIGHTH = 3.175                  # the bit not chosen: a 1/8 in one leaves the inside corners rounder than drawn, and the script says by how much
INTO = IN / 32                  # the bit's tip over the blank's top face, into the sled's groove. Set once, with the height gauge
LIFT = IN / 8                   # the lift sheet: 1/8 in hardboard on the table for the first pass, taken away for the second. Not measured

# The sled: one print, its underside on the bed so the face the blank is taped to is the bed's.
COLS, ROWS = 3, 2               # six tiles to a plate: the owner's "3 or 6 or whatever the size makes sense given my printer", whose bed is 256
PITCH = (41.0, 33.0)            # from tile to tile, across and up: the closest that leaves a wall between two channels
PLATE = (190.0, 150.0)          # across, up
PLATE_T = 13.0                  # thick
PIN_GROOVE = 8.5                # the channel in its top, deep
PIN_IN = 4.0                    # the pin, into the channel on the second pass; LIFT more on the first
SLACK = 1.0                     # the channel is this much wider than the pin: how far the bit can wander, always into the waste
TIP_GROOVE = 1.5                # the groove in its underside for the bit's tip, deep
CLEAR = 0.4                     # that groove is this much wider than the bit can reach, each side
WALL = 1.2                      # the least plastic between two islands' channels
KNOB = (20.0, 16.0)             # four knobs to hold it by: across, tall
KNOB_AT = (82.0, 62.0)          # from the middle, across and up
SCALE = 1.004                   # the printer shrinks 0.4 % across the bed (examples/tile-gauge, one print): the channels are drawn up by it
PRINT_OFF = 0.15                # how far off a printed wall may still be. Not measured for this printer's outsides

# The blank, and what the sled rides on.
MARGIN = 4.0                    # blank past the outermost cut
RUNNER = 10.0                   # two offcuts of the same stock taped under two edges, this wide: the sled rides level on them and the blank

# The arm: straight cuts of 3/4 in plywood, clamped to the table.
PLY = 19.05
ARM_Z = 3 * PLY                 # the beam's underside over the table: it lies on a post of three layers
BEAM = (60.0, 340.0)            # across, long
POST = (60.0, 80.0)             # across, along the beam
REACH = 235.0                   # the post's near face from the pin: further than the sled's far corner swings
HOLDER = (24.0, 44.0)           # the printed pin holder under the beam's end: across, long
HOLDER_UP = LIFT + 1.5          # its underside over the sled's top: it clears the sled on the lift sheet
SLOT = (4.5, 10.0)              # its two screw slots: wide, long. The pin is brought over the bit in them
SCREW_AT = 15.0                 # the slots, each side of the pin
PIN_FIT = 0.1                   # the holder's bore over the pin: it slides, and a screw from the side holds it
SET_SCREW = 3.4                 # that screw's hole: an M4 cuts its own thread in it
TABLE = (520.0, 380.0)          # a router table, drawn only to stand things on
THROAT = 25.0                   # the hole in it round the bit

# The setting block: over the bit, and the pin let down into it.
SET = (25.0, 14.0)              # across, tall
SET_FIT = 0.15                  # its bore over the bit and the pin
# The height gauge: a bridge over the bit. The bit is raised until it touches the underside, once.
GAUGE = (40.0, 12.0, 6.0, 16.0)  # long, wide, its top thick, the opening between its feet


# -- plane geometry, standard library only -------------------------------------------------

def area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


def seg_dist(q, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    ll = ax * ax + ay * ay
    t = 0.0 if ll == 0.0 else max(0.0, min(1.0, ((q[0] - a[0]) * ax + (q[1] - a[1]) * ay) / ll))
    return math.hypot(q[0] - a[0] - t * ax, q[1] - a[1] - t * ay)


def dist(q, poly):
    """How far a point is from a polygon's boundary."""
    return min(seg_dist(q, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def inside(q, poly):
    n, c = len(poly), False
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + (q[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def densify(poly, step):
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        k = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    return out


def offset(poly, d, step=0.1, keep=0.05):
    """A counter-clockwise polygon grown by `d` (shrunk, if negative): the middle of every short piece of it moved
    along its normal, an arc round each corner that opens, and then every point nearer the polygon than `d` thrown
    away, which is what takes out the loops where a hollow closes up. Good to a hundredth, and used only for
    the path the test checks and for walls that touch nothing: the island the pin rides is the tile's own outline."""
    src = densify(poly, step)
    n, raw = len(src), []
    for i, p in enumerate(src):
        a, b = src[i - 1], src[(i + 1) % n]
        n0, n1 = _normal(a, p), _normal(p, b)
        turn = math.atan2(n0[0] * n1[1] - n0[1] * n1[0], n0[0] * n1[0] + n0[1] * n1[1])
        if turn * d > 1e-9:                                 # the corner opens: an arc round it
            k = max(1, math.ceil(abs(turn) / math.radians(3.0)))
            a0 = math.atan2(n0[1], n0[0])
            raw += [(p[0] + d * math.cos(a0 + turn * j / k), p[1] + d * math.sin(a0 + turn * j / k)) for j in range(k + 1)]
        raw.append(((p[0] + b[0]) / 2 + d * n1[0], (p[1] + b[1]) / 2 + d * n1[1]))
    # The outline is chords of its curves, so a point moved off one chord is a few thousandths nearer the next:
    # the test lets that much by. One point is kept past each end of what is left, so that where two stretches
    # meet across a loop their last pieces cross, and `uncross` puts the corner there.
    ok = [dist(q, src) > abs(d) - 0.008 for q in raw]
    m = len(raw)
    far = max(range(m), key=lambda i: math.hypot(*raw[i]) if ok[i] else 0.0)       # start well away from any loop
    out = []
    for i in range(far, far + m):
        q = raw[i % m]
        if (ok[i % m] or ok[(i - 1) % m] or ok[(i + 1) % m]) and (not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > keep):
            out.append(q)
    return uncross(out)


def uncross(pts, ahead=40):
    """Where a piece of the polygon crosses one a few pieces on, everything between goes, for the crossing point."""
    i = 0
    while i < len(pts) - 2:
        for j in range(i + 2, min(i + ahead, len(pts) - 1)):
            x = _cross(pts[i], pts[i + 1], pts[j], pts[j + 1])
            if x:
                pts[i + 1:j + 1] = [x]
                break
        else:
            i += 1
    return pts


def _cross(a, b, c, e):
    r, s = (b[0] - a[0], b[1] - a[1]), (e[0] - c[0], e[1] - c[1])
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-12:
        return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den
    u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
    return (a[0] + t * r[0], a[1] + t * r[1]) if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 else None


def _normal(a, b):
    lx, ly = b[0] - a[0], b[1] - a[1]
    ll = math.hypot(lx, ly) or 1.0
    return (ly / ll, -lx / ll)


def spans(y, poly):
    xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                for a, b in zip(poly, poly[1:] + poly[:1]) if (a[1] > y) != (b[1] > y))
    return [(xs[k], xs[k + 1]) for k in range(0, len(xs) - 1, 2)]


def union_area(polys, box, rows=1500):
    """The area several polygons cover between them, inside a box: line by line."""
    (x0, x1), (y0, y1) = box
    h, total = (y1 - y0) / rows, 0.0
    for k in range(rows):
        y, end = y0 + (k + 0.5) * h, x0
        for a, b in sorted(s for p in polys for s in spans(y, p)):
            a, b = max(a, end), min(b, x1)
            if b > a:
                total += b - a
                end = b
    return total * h


def rp(q):
    return (round(q[0], 5), round(q[1], 5))


def moved(poly, at, scale=1.0, by=(0.0, 0.0)):
    """A polygon in a tile's frame, put at `by` on the sled (scaled with it) and the sled at `at`."""
    return [rp(((q[0] + by[0]) * scale + at[0], (q[1] + by[1]) * scale + at[1])) for q in poly]


def strip(a, b, half):
    """A straight way from a to b, `half` each side."""
    u = _normal(a, b)
    return [(a[0] + half * u[0], a[1] + half * u[1]), (b[0] + half * u[0], b[1] + half * u[1]),
            (b[0] - half * u[0], b[1] - half * u[1]), (a[0] - half * u[0], a[1] - half * u[1])][::-1]


# -- the parts -------------------------------------------------------------------------------

def named(p, f, name):
    p.apply({"type": "rename_part", "source": f, "name": name})
    return f


def box(p, name, x, y, z, op="new"):
    s = p.sketch("top", z[0], name)
    p.rect(s, rp((x[0], y[0])), rp((x[1], y[1])))
    f = p.extrude(s, z[1] - z[0], op=op, name=name)
    return named(p, f, name) if op == "new" else f


def post_up(p, name, at, d, z, op="new"):
    s = p.sketch("top", z[0], name)
    p.circle(s, rp(at), d / 2)
    f = p.extrude(s, z[1] - z[0], op=op, name=name)
    return named(p, f, name) if op == "new" else f


def pockets(p, g, at, z, depth, scale, ring, ways, land, name):
    """A channel: a pocket round every tile out to `ring`, the ways between them and in from the edge, and then
    what stands in the middle of each pocket (`land`) put back. Three features, each a sketch of loops that do
    not touch: a feature a loop took minutes."""
    s = p.sketch("top", z, name)
    for c in g["centres"]:
        p.polygon(s, moved(g[ring], at, scale, c))
    p.cut(s, depth, name=name)
    s = p.sketch("top", z, f"{name} ways")
    for w in g[ways]:
        p.polygon(s, moved(w, at, scale))
    p.cut(s, depth, name=f"{name} ways")
    s = p.sketch("top", z, land)
    for c in g["centres"]:
        p.polygon(s, moved(g[land], at, scale, c))
    p.extrude(s, depth, op="add", name=land)


def sled(p, g, at, z0, scale):
    """The sled, its underside at z0 and its middle at `at`. `scale` draws the channels up for the printer; the
    plate and the knobs are left as they are."""
    hx, hy = PLATE[0] / 2, PLATE[1] / 2
    box(p, "sled", (at[0] - hx, at[0] + hx), (at[1] - hy, at[1] + hy), (z0, z0 + PLATE_T))
    top = z0 + PLATE_T
    pockets(p, g, at, top - PIN_GROOVE, PIN_GROOVE, scale, "wall", "pin_ways", "tile", "pin channel")
    pockets(p, g, at, z0, TIP_GROOVE, scale, "under", "tip_ways", "pad", "tip groove")
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        post_up(p, f"knob {k + 1}", (at[0] + sx * KNOB_AT[0], at[1] + sy * KNOB_AT[1]), KNOB[0], (top, top + KNOB[1]), op="add")


def work(p, g, at):
    """The blank as the cut leaves it: six tiles, and the waste round them with the bit's ways through it."""
    (x0, x1), (y0, y1) = g["blank"]
    box(p, "waste", (at[0] + x0, at[0] + x1), (at[1] + y0, at[1] + y1), (0.0, THICK))
    s = p.sketch("top", 0.0, "kerfs")
    for c in g["centres"]:
        p.polygon(s, moved(g["kerf"], at, 1.0, c))
    p.cut(s, THICK, name="kerfs")
    s = p.sketch("top", 0.0, "bit's ways")
    for w in g["bit_ways"]:
        p.polygon(s, moved(w, at))
    p.cut(s, THICK, name="bit's ways")
    for k, c in enumerate(g["centres"]):
        s = p.sketch("top", 0.0, f"tile {k + 1}")
        p.polygon(s, moved(g["tile"], at, 1.0, c))
        named(p, p.extrude(s, THICK, op="new", name=f"tile {k + 1}"), f"tile {k + 1}")
    for k, sy in enumerate((1, -1)):
        y = (at[1] + sy * (PLATE[1] / 2 - RUNNER), at[1] + sy * PLATE[1] / 2)
        box(p, f"runner {k + 1}", (at[0] - PLATE[0] / 2, at[0] + PLATE[0] / 2), (min(y), max(y)), (0.0, THICK))


def holder(p, at, z):
    """The pin holder: a block under the beam's end, slotted for its two screws, the pin sliding in its bore."""
    box(p, "pin holder", (at[0] - HOLDER[1] / 2, at[0] + HOLDER[1] / 2), (at[1] - HOLDER[0] / 2, at[1] + HOLDER[0] / 2), z)
    s = p.sketch("top", z[0], "pin bore")
    p.circle(s, rp(at), (PIN + PIN_FIT) / 2)
    p.cut(s, z[1] - z[0], name="pin bore")
    s = p.sketch("top", z[0], "screw slots")
    for sx in (1, -1):
        c = at[0] + sx * SCREW_AT
        p.slot(s, rp((c, at[1] - (SLOT[1] - SLOT[0]) / 2)), rp((c, at[1] + (SLOT[1] - SLOT[0]) / 2)), SLOT[0])
    p.cut(s, z[1] - z[0], name="screw slots")
    s = p.sketch("front", -at[1], "set screw")
    p.circle(s, rp((at[0], z[0] + 10.0)), SET_SCREW / 2)
    p.cut(s, HOLDER[0] / 2 + 1.0, name="set screw")


def machine(p, g, at):
    """Everything where it stands part way round the second pass: the sled's middle at `at`, the pin and the bit at
    the origin. The sled is drawn before what touches it, since what is added to a body joins every body it
    touches, and the bit and the pin after the grooves they stand in."""
    top = THICK + PLATE_T
    box(p, "table (yours)", (REACH + POST[1] + 20.0 - TABLE[0], REACH + POST[1] + 20.0), (-TABLE[1] / 2, TABLE[1] / 2), (-PLY, 0.0))
    s = p.sketch("top", -PLY, "throat")
    p.circle(s, (0.0, 0.0), THROAT / 2)
    p.cut(s, PLY, name="throat")
    sled(p, g, at, THICK, 1.0)
    work(p, g, at)
    post_up(p, "bit", (0.0, 0.0), BIT, (-PLY - 15.0, THICK + INTO))
    holder(p, (0.0, 0.0), (top + HOLDER_UP, ARM_Z))
    post_up(p, "pin", (0.0, 0.0), PIN, (top - PIN_IN, ARM_Z))
    box(p, "beam", (-HOLDER[1] / 2 - 3.0, -HOLDER[1] / 2 - 3.0 + BEAM[1]), (-BEAM[0] / 2, BEAM[0] / 2), (ARM_Z, ARM_Z + PLY))
    for k in range(3):
        box(p, f"post {k + 1}", (REACH, REACH + POST[1]), (-POST[0] / 2, POST[0] / 2), (k * PLY, (k + 1) * PLY))


def setting_block(p):
    post_up(p, "setting block", (0.0, 0.0), SET[0], (0.0, SET[1]))
    s = p.sketch("top", 0.0, "bore")
    p.circle(s, (0.0, 0.0), (BIT + SET_FIT) / 2)
    p.cut(s, SET[1], name="bore")


def height_gauge(p):
    """A bridge: its underside as far over the table as the bit's tip is to stand."""
    long, wide, thick, opening = GAUGE
    under = THICK + INTO
    box(p, "height gauge", (-long / 2, long / 2), (-wide / 2, wide / 2), (under, under + thick))
    for k, sx in enumerate((1, -1)):
        x = (sx * opening / 2, sx * long / 2)
        box(p, f"foot {k + 1}", (min(x), max(x)), (-wide / 2, wide / 2), (0.0, under), op="add")


# -- the geometry the parts are drawn from ----------------------------------------------------

def nearest(a, ca, b, cb):
    """The two points, one on each of two placed outlines, that are nearest each other."""
    best = None
    for q in a:
        qa = (q[0] + ca[0], q[1] + ca[1])
        for w in b:
            wb = (w[0] + cb[0], w[1] + cb[1])
            d = math.hypot(qa[0] - wb[0], qa[1] - wb[1])
            if best is None or d < best[0]:
                best = (d, qa, wb)
    return best


def geometry(mcp):
    call = lambda bit: json.loads(mcp.call("spectre_tile", {"edge": EDGE, "curve": CURVE, "bulge": BULGE, "bit": bit, "gap": GAP}))
    assert BIT <= DRAWN_BIT, "this bit cannot cut the inside corners as drawn"
    cut, other = call(DRAWN_BIT), call(EIGHTH)
    tile = [tuple(q) for q in cut["outline"]]              # the lid's tile, which this bit cuts as drawn
    eighth = [tuple(q) for q in other["outline"]]          # and what a 1/8 in bit would leave of it
    r = BIT / 2
    path = offset(tile, r)                                  # the bit's middle, and the pin's
    g = {
        "tile": tile, "eighth": eighth, "path": path,
        "across": cut["across"], "area": cut["area"],
        "kerf": offset(tile, BIT, keep=0.3),                # what the bit takes, its far side
        "wall": offset(tile, PIN + SLACK, keep=0.3),        # the channel's far wall
        "under": offset(tile, BIT + SLACK + CLEAR, keep=0.3),   # the tip's groove, its far side
        "pad": offset(tile, -CLEAR, keep=0.3),              # and its near side: what the tile is taped to
    }
    # where a 1/8 in bit would leave more than the drawings have: the four inside corners, rounded to its own radius
    g["proud"] = max(dist(q, tile) for q in eighth if not inside(q, tile))
    # how well the bit reaches the outline: every point of the tile has the path a radius away
    g["reach"] = max(abs(dist(q, path) - r) for q in tile)

    # The tiles on the plate, all one way up, the field centred on it; numbered in the order the pin meets them:
    # in at the right of the bottom row, along it, up, and back along the top row.
    xs, ys = [q[0] for q in tile], [q[1] for q in tile]
    mid = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    order = [(c, r_) for r_ in range(ROWS) for c in (reversed(range(COLS)) if r_ % 2 == 0 else range(COLS))]
    g["centres"] = [((c - (COLS - 1) / 2) * PITCH[0] - mid[0], (r_ - (ROWS - 1) / 2) * PITCH[1] - mid[1]) for c, r_ in order]
    cs = g["centres"]
    # The ways: in from the right-hand edge to the first tile's rightmost point, then from each tile to the next
    # between the two points where they are nearest. Each is a line the pin's middle and the bit's keep to.
    k = max(range(len(tile)), key=lambda i: tile[i][0])
    first = (tile[k][0] + cs[0][0], tile[k][1] + cs[0][1])
    lines = [((PLATE[0] / 2 + 2.0, first[1]), (first[0] + 0.3, first[1]))]
    g["apart"] = []
    for i in range(len(cs) - 1):
        d, a, b = nearest(tile, cs[i], tile, cs[i + 1])
        u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
        lines.append(((a[0] + 0.3 * u[0], a[1] + 0.3 * u[1]), (b[0] - 0.3 * u[0], b[1] - 0.3 * u[1])))
        g["apart"].append(d)
    g["lines"] = lines
    g["pin_ways"] = [strip(a, b, (PIN + SLACK) / 2) for a, b in lines]
    g["tip_ways"] = [strip(a, b, (BIT + SLACK) / 2 + CLEAR) for a, b in lines]
    g["bit_ways"] = [strip(a, b, BIT / 2) for a, b in lines]
    # the blank: past the outermost cut by a margin, to the next millimetre
    kx = [q[0] + c[0] for q in g["kerf"] for c in cs]
    ky = [q[1] + c[1] for q in g["kerf"] for c in cs]
    g["blank"] = ((math.floor(min(kx) - MARGIN), math.ceil(max(kx) + MARGIN)), (math.floor(min(ky) - MARGIN), math.ceil(max(ky) + MARGIN)))
    return g


def channel_area(g, ring, ways, land, scale):
    """What a channel takes out of the plate, seen from above: the pockets and the ways, less what is put back."""
    polys = [moved(g[ring], (0.0, 0.0), scale, c) for c in g["centres"]] + [moved(w, (0.0, 0.0), scale) for w in g[ways]]
    plate = ((-PLATE[0] / 2, PLATE[0] / 2), (-PLATE[1] / 2, PLATE[1] / 2))
    return union_area(polys, plate) - len(g["centres"]) * area(g[land]) * scale * scale


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "tile_pin_sled.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "tile_pin_sled"})
    tabs = ["machine", "sled", "setting block", "pin holder", "height gauge"]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Pin-router sled for the Spectre tile"},
                               {"type": "rename_tab", "tab": 1, "name": tabs[0]},
                               *[{"type": "add_part_studio", "name": n} for n in tabs[1:]]]})
    g = geometry(mcp)
    cs, tiles = g["centres"], len(g["centres"])
    blank = g["blank"]
    print(f"the tile: {g['across']:.2f} across, {g['area']:.1f} mm2, {len(g['tile'])} points; the path {len(g['path'])}, "
          f"the wall {len(g['wall'])}, the pad {len(g['pad'])}")
    print(f"a {EIGHTH:g} bit would leave {g['proud']:.3f} more than the drawings in the inside corners: the {GAP:g} gap would be {GAP - g['proud']:.2f} there")
    print(f"the bit reaches every point of the outline within {g['reach']:.4f}")
    print(f"{tiles} tiles, {min(g['apart']):.2f} apart at the least: {min(g['apart']) - 2 * (PIN + SLACK):.2f} of wall between their channels; "
          f"the blank {blank[0][1] - blank[0][0]:g} x {blank[1][1] - blank[1][0]:g}")
    assert g["reach"] < 0.03
    assert min(g["apart"]) - 2 * (PIN + SLACK) >= WALL, "the tiles are too close for a wall between their channels"

    # the sled part way round: the pin against the fourth island at its path's leftmost point
    k = min(range(len(g["path"])), key=lambda i: g["path"][i][0])
    at = (-g["path"][k][0] - cs[3][0], -g["path"][k][1] - cs[3][1])
    top = THICK + PLATE_T
    # Everywhere the pin goes, seen from the sled: round each island, and along each way.
    stations = [(q[0] + c[0], q[1] + c[1]) for c in cs for q in g["path"][::4]]
    for a, b in g["lines"]:
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1])))
        stations += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)]
    # nothing above the sled meets its knobs, however it is turned, on the lift sheet or off it
    knobs = [(sx * KNOB_AT[0], sy * KNOB_AT[1]) for sx in (1, -1) for sy in (1, -1)]
    knob_gap = min(math.hypot(q[0] - c[0], q[1] - c[1]) for q in stations for c in knobs) - KNOB[0] / 2 - math.hypot(HOLDER[0], HOLDER[1]) / 2
    swing = max(math.hypot(q[0], q[1]) for q in stations) + math.hypot(PLATE[0], PLATE[1]) / 2
    beam_gap = ARM_Z - top - KNOB[1] - LIFT
    print(f"the holder passes the knobs by {knob_gap:.1f} however the sled is turned; the beam clears them by {beam_gap:.1f} on the lift sheet; "
          f"the sled's corner swings {swing:.0f} from the pin, the post is at {REACH:g}")
    assert knob_gap > 2.0 and beam_gap > 5.0 and swing < REACH - 5.0
    # the two passes: on the sheet the bit is part way into the blank and the pin deeper in its channel
    first_pass = THICK + INTO - LIFT
    print(f"first pass, on the {LIFT:g} sheet: {first_pass:.2f} into the {THICK:.2f} blank, the pin {PIN_IN + LIFT:.2f} into its {PIN_GROOVE:g} channel; "
          f"second: through and {INTO:.2f} over, the pin {PIN_IN:g} in")
    assert 0.25 * THICK < first_pass < 0.75 * THICK and PIN_IN + LIFT < PIN_GROOVE - 0.5 and HOLDER_UP > LIFT + 1.0
    assert PLATE_T - PIN_GROOVE - TIP_GROOVE >= 3.0 and INTO < TIP_GROOVE - 0.5
    assert blank[1][1] < PLATE[1] / 2 - RUNNER - 2.0 and blank[0][1] < PLATE[0] / 2 - 2.0, "the blank does not fit between the runners"
    assert max(PLATE) < 250.0

    p = Part(mcp, 1, "machine")
    machine(p, g, at)
    p = Part(mcp, 2, "sled")
    sled(p, g, (0.0, 0.0), 0.0, SCALE)
    p = Part(mcp, 3, "setting block")
    setting_block(p)
    p = Part(mcp, 4, "pin holder")
    holder(p, (0.0, 0.0), (0.0, ARM_Z - top - HOLDER_UP))
    p = Part(mcp, 5, "height gauge")
    height_gauge(p)

    bodies = {}
    for k, name in enumerate(tabs):
        p = Part(mcp, k + 1, name)
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, (name, bad)
        bodies[name] = {b["name"]: round(b["volume"], 2) for b in r["bodies"]}
        print(f"{name}: " + ", ".join(f"{n} {v / 1000:.2f} cm3" for n, v in bodies[name].items()))
        if k:
            p.export(os.path.join(OUT, name.replace(" ", "_") + ".stl"))
    assert len(bodies["machine"]) == 12 + tiles and all(len(bodies[n]) == 1 for n in tabs[1:]), bodies

    shot = lambda tab, view, name, **kw: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1000, "path": os.path.join(OUT, name), **kw})
    shot(1, "-0.7,-1,0.8", "machine.png")
    shot(1, "front", "section.png", section="y:0", fit=f"-60,-1,-25,60,1,{ARM_Z + PLY + 5}")
    shot(2, "top", "sled_top.png")
    shot(2, "0.4,-0.5,-1", "sled_under.png")
    shot(2, "-0.4,-1,0.9", "sled.png")
    shot(3, "iso", "setting_block.png")
    shot(4, "iso", "pin_holder.png")
    shot(5, "iso", "height_gauge.png")

    numbers = {
        "edge": EDGE, "gap": GAP, "thick": THICK, "bit": BIT, "pin": PIN, "eighth_bit": EIGHTH, "drawn_bit": DRAWN_BIT, "into": INTO, "lift": LIFT,
        "cols": COLS, "rows": ROWS, "pitch": list(PITCH), "plate": list(PLATE), "plate_t": PLATE_T, "pin_groove": PIN_GROOVE, "pin_in": PIN_IN,
        "slack": SLACK, "tip_groove": TIP_GROOVE, "clear": CLEAR, "wall_min": WALL, "knob": list(KNOB), "knob_at": list(KNOB_AT), "scale": SCALE,
        "print_off": PRINT_OFF, "margin": MARGIN, "runner": RUNNER, "arm_z": ARM_Z, "ply": PLY, "reach": REACH, "holder": list(HOLDER),
        "holder_up": HOLDER_UP, "set": list(SET), "set_fit": SET_FIT, "gauge": list(GAUGE), "pin_fit": PIN_FIT, "slot": list(SLOT), "set_screw": SET_SCREW,
        "at": list(at), "at_tile": 4, "across": g["across"], "proud": g["proud"], "bit_reach": g["reach"], "knob_gap": knob_gap, "beam_gap": beam_gap,
        "swing": swing, "first_pass": first_pass, "apart": g["apart"], "blank": [list(blank[0]), list(blank[1])],
        "channel_area": channel_area(g, "wall", "pin_ways", "tile", SCALE), "groove_area": channel_area(g, "under", "tip_ways", "pad", SCALE),
        "centres": g["centres"], "lines": g["lines"],
        "tile": g["tile"], "eighth": g["eighth"], "path": g["path"], "kerf": g["kerf"], "wall": g["wall"], "under": g["under"], "pad": g["pad"],
        "bodies": bodies,
    }
    with open(os.path.join(OUT, "tile_pin_sled.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
