#!/usr/bin/env python3
"""A pin-router sled for the Spectre tile: the tile cut out by hand, all the way round, one to one.

The router hangs under a table, its 3/32 in bit standing up through it.
A 3/32 in pin hangs from an arm, dead over the bit. Between them goes a
printed sled, upside down as a sled goes: the blank is stuck under it
and slides on the table, and sunk into its top is a channel round an
island that is the tile, full size. The pin rides in the channel
against the island, so the bit, under the pin, goes round the tile.

A pin router's trouble is the last inch of the cut: the piece comes
loose. Here the tile and the waste are both stuck to the sled, so
nothing comes loose until the sled is lifted off and the tape peeled.
The bit is under the sled from the first cut to the last, its tip in a
groove in the sled's underside.

The pin is no thicker than the bit, and that is forced: a pin fatter
than the bit wants a pattern smaller than the tile by half the
difference, a side, and the tile's necks are 2.6 mm wide. So the island
is the tile itself, and a tile, or the tile gauge's positive, can be
held against it.

The owner's idea (2026-12-17), after the dome router: "Assume router is
in table. Pin is in arm above. An upside down sled ... could guide the
piece all the way around."

    cargo build --release -p ok-mcp
    python3 examples/tile-pin-sled/build.py
    cargo test -p ok-render --test tile_pin_sled   # what CI runs

Writes out/tile_pin_sled.okpart, sled.stl, setting_block.stl,
pin_holder.stl, six pictures and tile_pin_sled.json.

Frame: seen from above, the bit and the pin at the origin, x toward the
operator's right, z up from the table. The sled's own frame has the
tile's middle (the middle of the smallest circle round it) at its
origin.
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
INTO = IN / 32                  # the bit's tip over the blank's top face, into the sled's groove
PASSES = 2                      # the bit is raised in this many steps. Not tried

# The sled: one print, its underside on the bed so the face the blank is taped to is the bed's.
PLATE = 110.0                   # square
PLATE_T = 10.0                  # thick
PIN_GROOVE = 5.0                # the channel in its top, deep
PIN_IN = 4.0                    # the pin, into the channel
SLACK = 1.0                     # the channel is this much wider than the pin: how far the bit can wander, always into the waste
TIP_GROOVE = 1.5                # the groove in its underside for the bit's tip, deep
CLEAR = 0.4                     # that groove is this much wider than the bit can reach, each side
KNOB = (20.0, 18.0)             # four knobs to hold it by: across, tall
KNOB_AT = 41.0                  # from the middle, each way
SCALE = 1.004                   # the printer shrinks 0.4 % across the bed (examples/tile-gauge, one print): the channels are drawn up by it
PRINT_OFF = 0.15                # how far off a printed wall may still be. Not measured for this printer's outsides

# The blank, and what the sled rides on.
BLANK = 2 * IN                  # square, of the tile's stock, taped under the sled's middle
RUNNER = 10.0                   # two offcuts of the same stock taped under two edges, this wide: the sled rides level on them and the blank

# The arm: straight cuts of 3/4 in plywood, clamped to the table.
PLY = 19.05
ARM_Z = 2 * PLY                 # the beam's underside over the table: it lies on a post of two layers
BEAM = (60.0, 270.0)            # across, long
POST = (60.0, 80.0)             # across, along the beam
REACH = 170.0                   # the post's near face from the pin: the sled's far corner swings 134 from it
HOLDER = (24.0, 44.0)           # the printed pin holder under the beam's end: across, long
HOLDER_UP = 4.0                 # its underside over the sled's top
SLOT = (4.5, 10.0)              # its two screw slots: wide, long. The pin is brought over the bit in them
SCREW_AT = 15.0                 # the slots, each side of the pin
PIN_FIT = 0.1                   # the holder's bore over the pin: it slides, and a screw from the side holds it
SET_SCREW = 3.4                 # that screw's hole: an M4 cuts its own thread in it
TABLE = (420.0, 320.0)          # a router table, drawn only to stand things on
THROAT = 25.0                   # the hole in it round the bit

# The setting block: over the bit, and the pin let down into it.
SET = (25.0, 14.0)              # across, tall
SET_FIT = 0.15                  # its bore over the bit and the pin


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


def outside_length(y, x0, x1, poly):
    """How much of the line y, from x0 to x1, lies outside a polygon."""
    xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                for a, b in zip(poly, poly[1:] + poly[:1]) if (a[1] > y) != (b[1] > y))
    covered = sum(max(0.0, min(x1, xs[k + 1]) - max(x0, xs[k])) for k in range(0, len(xs) - 1, 2))
    return (x1 - x0) - covered


def lead_area(x0, x1, y0, half, poly, rows=400):
    """A lead-in's own area: the slot from x0 to x1, `half` each side of y0, less what the pocket round the tile
    already takes."""
    h = 2 * half / rows
    return sum(outside_length(y0 - half + (k + 0.5) * h, x0, x1, poly) for k in range(rows)) * h


def rp(q):
    return (round(q[0], 5), round(q[1], 5))


def moved(poly, at, scale=1.0):
    return [rp((q[0] * scale + at[0], q[1] * scale + at[1])) for q in poly]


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


def sled(p, g, at, z0, scale):
    """The sled, its underside at z0 and the tile's middle at `at`. `scale` draws the channels up for the printer;
    the plate and the knobs are left as they are."""
    h = PLATE / 2
    box(p, "sled", (at[0] - h, at[0] + h), (at[1] - h, at[1] + h), (z0, z0 + PLATE_T))
    top = z0 + PLATE_T
    y0 = g["lead_y"] * scale + at[1]
    x0, x1 = g["lead_x"] * scale + at[0], at[0] + h + 1.0
    # the pin's channel: a pocket out to the far wall and in along the lead-in, and the island put back
    s = p.sketch("top", top - PIN_GROOVE, "pin channel")
    p.polygon(s, moved(g["wall"], at, scale))
    p.cut(s, PIN_GROOVE, name="pin channel")
    s = p.sketch("top", top - PIN_GROOVE, "pin lead-in")
    p.rect(s, rp((x0, y0 - g["lead_half"] * scale)), rp((x1, y0 + g["lead_half"] * scale)))
    p.cut(s, PIN_GROOVE, name="pin lead-in")
    s = p.sketch("top", top - PIN_GROOVE, "island")
    p.polygon(s, moved(g["tile"], at, scale))
    p.extrude(s, PIN_GROOVE, op="add", name="island")
    # the tip's groove underneath, the same way: a pocket, and the pad the tile is taped to put back
    s = p.sketch("top", z0, "tip groove")
    p.polygon(s, moved(g["under"], at, scale))
    p.cut(s, TIP_GROOVE, direction="normal", name="tip groove")
    s = p.sketch("top", z0, "tip lead-in")
    p.rect(s, rp((x0, y0 - g["under_half"] * scale)), rp((x1, y0 + g["under_half"] * scale)))
    p.cut(s, TIP_GROOVE, direction="normal", name="tip lead-in")
    s = p.sketch("top", z0, "pad")
    p.polygon(s, moved(g["pad"], at, scale))
    p.extrude(s, TIP_GROOVE, op="add", name="pad")
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        post_up(p, f"knob {k + 1}", (at[0] + sx * KNOB_AT, at[1] + sy * KNOB_AT), KNOB[0], (top, top + KNOB[1]), op="add")


def work(p, g, at):
    """The blank as the cut leaves it: the tile, and the waste round it with the bit's way in through one edge."""
    h = BLANK / 2
    box(p, "waste", (at[0] - h, at[0] + h), (at[1] - h, at[1] + h), (0.0, THICK))
    s = p.sketch("top", 0.0, "kerf")
    p.polygon(s, moved(g["kerf"], at))
    p.cut(s, THICK, name="kerf")
    s = p.sketch("top", 0.0, "way in")
    p.rect(s, rp((g["lead_x"] + at[0], g["lead_y"] + at[1] - BIT / 2)), rp((at[0] + h + 1.0, g["lead_y"] + at[1] + BIT / 2)))
    p.cut(s, THICK, name="way in")
    s = p.sketch("top", 0.0, "tile")
    p.polygon(s, moved(g["tile"], at))
    named(p, p.extrude(s, THICK, op="new", name="tile"), "tile")
    for k, sy in enumerate((1, -1)):
        y = (at[1] + sy * (PLATE / 2 - RUNNER), at[1] + sy * PLATE / 2)
        box(p, f"runner {k + 1}", (at[0] - PLATE / 2, at[0] + PLATE / 2), (min(y), max(y)), (0.0, THICK))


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
    p.circle(s, rp((at[0], (z[0] + z[1]) / 2)), SET_SCREW / 2)
    p.cut(s, HOLDER[0] / 2 + 1.0, name="set screw")


def machine(p, g, at):
    """Everything where it stands part way round a cut: the sled's middle at `at`, the pin and the bit at the origin.
    The sled is drawn before what touches it, since what is added to a body joins every body it touches, and the
    bit and the pin after the grooves they stand in."""
    top = THICK + PLATE_T
    box(p, "table (yours)", (REACH + POST[1] - TABLE[0], REACH + POST[1]), (-TABLE[1] / 2, TABLE[1] / 2), (-PLY, 0.0))
    s = p.sketch("top", -PLY, "throat")
    p.circle(s, (0.0, 0.0), THROAT / 2)
    p.cut(s, PLY, name="throat")
    sled(p, g, at, THICK, 1.0)
    work(p, g, at)
    post_up(p, "bit", (0.0, 0.0), BIT, (-PLY - 15.0, THICK + INTO))
    holder(p, (0.0, 0.0), (top + HOLDER_UP, ARM_Z))
    post_up(p, "pin", (0.0, 0.0), PIN, (top - PIN_IN, ARM_Z))
    box(p, "beam", (-HOLDER[1] / 2 - 3.0, -HOLDER[1] / 2 - 3.0 + BEAM[1]), (-BEAM[0] / 2, BEAM[0] / 2), (ARM_Z, ARM_Z + PLY))
    for k in range(2):
        box(p, f"post {k + 1}", (REACH, REACH + POST[1]), (-POST[0] / 2, POST[0] / 2), (k * PLY, (k + 1) * PLY))


def setting_block(p):
    post_up(p, "setting block", (0.0, 0.0), SET[0], (0.0, SET[1]))
    s = p.sketch("top", 0.0, "bore")
    p.circle(s, (0.0, 0.0), (BIT + SET_FIT) / 2)
    p.cut(s, SET[1], name="bore")


# -- the geometry the parts are drawn from ----------------------------------------------------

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
        "kerf": offset(tile, BIT, keep=0.15),                          # what the bit takes, its far side
        "wall": offset(tile, PIN + SLACK, keep=0.15),                  # the channel's far wall
        "under": offset(tile, BIT + SLACK + CLEAR, keep=0.15),         # the tip's groove, its far side
        "pad": offset(tile, -CLEAR, keep=0.15),                        # and its near side: what the tile is taped to
    }
    # where a 1/8 in bit would leave more than the drawings have: the four inside corners, rounded to its own radius
    g["proud"] = max(dist(q, tile) for q in eighth if not inside(q, tile))
    # how well the bit reaches the outline: every point of the tile has the path a radius away
    g["reach"] = max(abs(dist(q, path) - r) for q in tile)
    # the way in: along x to the tile's rightmost point
    k = max(range(len(tile)), key=lambda i: tile[i][0])
    g["lead_x"], g["lead_y"] = tile[k][0] + 0.5, tile[k][1]
    g["lead_half"], g["under_half"] = (PIN + SLACK) / 2, (BIT + SLACK) / 2 + CLEAR
    return g


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "tile_pin_sled.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "tile_pin_sled"})
    tabs = ["machine", "sled", "setting block", "pin holder"]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Pin-router sled for the Spectre tile"},
                               {"type": "rename_tab", "tab": 1, "name": tabs[0]},
                               *[{"type": "add_part_studio", "name": n} for n in tabs[1:]]]})
    g = geometry(mcp)
    print(f"the tile: {g['across']:.2f} across, {g['area']:.1f} mm2, {len(g['tile'])} points; the path {len(g['path'])}, "
          f"the wall {len(g['wall'])}, the pad {len(g['pad'])}")
    print(f"a {EIGHTH:g} bit would leave {g['proud']:.3f} more than the drawings in the inside corners: the {GAP:g} gap would be {GAP - g['proud']:.2f} there")
    print(f"the bit reaches every point of the outline within {g['reach']:.4f}")
    assert g["reach"] < 0.03

    # the sled part way round: the pin against the island at the path's leftmost point
    k = min(range(len(g["path"])), key=lambda i: g["path"][i][0])
    at = (-g["path"][k][0], -g["path"][k][1])
    top = THICK + PLATE_T
    # nothing above the sled meets its knobs, wherever the pin is in the channel or the lead-in
    stations = g["path"] + [(g["lead_x"] + t, g["lead_y"]) for t in range(0, int(PLATE / 2 - g["lead_x"]) + 1)]
    knobs = [(sx * KNOB_AT, sy * KNOB_AT) for sx in (1, -1) for sy in (1, -1)]
    knob_gap = min(math.hypot(q[0] - c[0], q[1] - c[1]) for q in stations for c in knobs) - KNOB[0] / 2 - math.hypot(HOLDER[0], HOLDER[1]) / 2
    swing = max(math.hypot(q[0], q[1]) for q in stations) + PLATE / 2 * math.sqrt(2.0)
    print(f"the holder passes the knobs by {knob_gap:.1f} however the sled is turned; the beam clears them by {ARM_Z - top - KNOB[1]:.1f}; "
          f"the sled's corner swings {swing:.0f} from the pin, the post is at {REACH:g}")
    assert knob_gap > 2.0 and ARM_Z - top - KNOB[1] > 5.0 and swing < REACH - 5.0
    assert PLATE_T - PIN_GROOVE - TIP_GROOVE >= 3.0 and INTO < TIP_GROOVE - 0.5 and PIN_IN < PIN_GROOVE
    assert g["across"] / 2 + BIT + SLACK + 3.0 < BLANK / 2, "the blank is too small"

    p = Part(mcp, 1, "machine")
    machine(p, g, at)
    p = Part(mcp, 2, "sled")
    sled(p, g, (0.0, 0.0), 0.0, SCALE)
    p = Part(mcp, 3, "setting block")
    setting_block(p)
    p = Part(mcp, 4, "pin holder")
    holder(p, (0.0, 0.0), (0.0, ARM_Z - top - HOLDER_UP))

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
    assert len(bodies["machine"]) == 12 and all(len(bodies[n]) == 1 for n in tabs[1:]), bodies

    shot = lambda tab, view, name, **kw: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1000, "path": os.path.join(OUT, name), **kw})
    shot(1, "-0.7,-1,0.8", "machine.png")
    shot(1, "-0.5,-1,0.9", "close.png", fit=f"-75,-75,0,75,75,{ARM_Z}")
    shot(1, "front", "section.png", section="y:0", fit=f"-70,-1,-25,70,1,{ARM_Z + PLY + 5}")
    shot(2, "top", "sled_top.png")
    shot(2, "0.4,-0.5,-1", "sled_under.png")
    shot(3, "iso", "setting_block.png")
    shot(4, "iso", "pin_holder.png")

    s = SCALE
    wall, under, pad, tile = (moved(g[k], (0.0, 0.0), s) for k in ("wall", "under", "pad", "tile"))
    x0, x1, y0 = g["lead_x"] * s, PLATE / 2, g["lead_y"] * s
    numbers = {
        "edge": EDGE, "gap": GAP, "thick": THICK, "bit": BIT, "pin": PIN, "eighth_bit": EIGHTH, "drawn_bit": DRAWN_BIT, "into": INTO, "passes": PASSES,
        "plate": PLATE, "plate_t": PLATE_T, "pin_groove": PIN_GROOVE, "pin_in": PIN_IN, "slack": SLACK, "tip_groove": TIP_GROOVE,
        "clear": CLEAR, "knob": list(KNOB), "knob_at": KNOB_AT, "scale": SCALE, "print_off": PRINT_OFF, "blank": BLANK, "runner": RUNNER,
        "arm_z": ARM_Z, "ply": PLY, "reach": REACH, "holder": list(HOLDER), "holder_up": HOLDER_UP, "set": list(SET), "set_fit": SET_FIT,
        "pin_fit": PIN_FIT, "slot": list(SLOT), "set_screw": SET_SCREW,
        "at": list(at), "across": g["across"], "proud": g["proud"], "bit_reach": g["reach"], "knob_gap": knob_gap, "swing": swing,
        "lead": {"x": g["lead_x"], "y": g["lead_y"], "half": g["lead_half"], "under_half": g["under_half"],
                 "area": lead_area(x0, x1, y0, g["lead_half"] * s, wall), "under_area": lead_area(x0, x1, y0, g["under_half"] * s, under)},
        "tile": g["tile"], "eighth": g["eighth"], "path": g["path"], "kerf": g["kerf"], "wall": g["wall"], "under": g["under"], "pad": g["pad"],
        "bodies": bodies,
    }
    with open(os.path.join(OUT, "tile_pin_sled.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
