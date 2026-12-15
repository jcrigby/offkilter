"""The dome router: a schematic of the jig that cuts the wood faces
for the puzzle sphere's pieces (examples/puzzle-sphere), concave on
one side to sit on a piece's top, convex on the other.

A turntable spins the blank about a vertical axis. Over it the router
hangs on a parallelogram, two equal links a side between a post and a
carriage, so it swings without tilting: its bit stays vertical and
every point of the carriage, the ball of the bit among them, moves on
an arc of the links' length about a point the links' pivots do not
mark, the post's upper pivot moved by the carriage's offset. Put that
point on the turntable's axis and the ball's centre sweeps a sphere
about it; a ball-nose bit, vertical, then cuts a sphere the ball's
radius nearer that point or further from it, whatever the slope. The
same links cut the concave face hanging, the point above the blank,
and the convex face standing, the point below the table, the blank on
a printed dome.

    cargo build --release -p ok-mcp
    python3 examples/dome-router/build.py        # the document, pictures, the schematic and numbers
    cargo test -p ok-render --test dome_router   # what CI runs

Writes `out/dome_router.okpart` (a tab for each set-up at three swing
angles), `out/concave.svg` and `out/convex.svg` (side elevations with
the arcs), the pictures and `out/dome_router.json`.

Millimetres and degrees. The turntable's axis is z, its top z = 0;
the links swing in planes parallel to x z, the carriage moving in x
and z only; the router's axis is in the plane y = 0.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")

# The faces to cut
RO = 60.0                   # the concave face: the puzzle sphere's outer radius, which the wood sits on
WOOD = 2.0                  # the face's thickness, a guess: the convex face is RO + WOOD
BLANK_D = 50.0              # a blank, one a piece: the largest piece reaches 20 degrees from its middle, 41 across on the ball
BLANK_T = 10.0              # its stock: the dish 5.5 deep at its middle, the face 2 and some to hold
FORM_D = 56.0               # the printed dome the dished blank sits on for the convex cut
FORM_BASE = 4.0             # the dome's flat foot under the sphere

# The router (examples/rail-positioner's Colt, the owner's callipers in docs/HANDOFF.md)
BODY_D = 70.71              # the aluminium ring
BODY_L = 159.0              # the body's front face to the cap's top
NUT_D = 22.0                # the collet nut, a guess
NUT_FACE = 30.0             # the body's rim to the nut's face, a bit tightened
CLAMP_UP = 25.0             # the clamp's middle above the rim, on the 51 mm of bare round

# The bit (Freud 72-405, 1/8 in tapered ball tip on a 1/4 in shank, 63.5 long, 32 of it in the collet)
BALL = 1.5875               # the tip's radius
BIT_OUT = 63.5 - 32.0       # out of the nut's face
TAPER = 3.1                 # the flutes' flank, degrees a side
FLUTE = 20.0                # up the bit to the end of the taper, a guess
SHANK = 6.35 / 2

# The swing
THETA_MAX = 28.0            # the links from upright: the ball past the blank's rim, 24.6 degrees for the dish and 23.8 for the dome
THETA_MIN = -3.0            # and a little past the axis the other way, so the middle is cut
POSES = (THETA_MIN, 14.0, THETA_MAX)

# The parallelogram
KZ = 100.0                  # the carriage's pins above the ball's centre, over the clamp
H = 60.0                    # the carriage's two pins apart in x, and the post's two alike: square to the links at rest, so the parallelogram is a rectangle, its stiffest
Y = 72.0                    # the carriage's plates' inner faces, either side: clear of the router (35.4) with the clamp and its arm between
PLATE = 5.0                 # a carriage plate's thickness
LINK = 5.0                  # a link's
LINK_W = 14.0               # and its width
POST = 12.0                 # the post, thick in y
POST_W = 24.0               # and wide in x
SLACK = 1.0                 # between plate and link and post, in y
PIN_R = 4.0                 # the pivots, M8
CLAMP_R = 46.0              # the clamp ring round the router's body
CLAMP_H = 20.0

# The table
TABLE_D = 100.0             # the turntable: inside the carriage plates (2 x 72)
TABLE_T = 12.0
BASE_Z = -95.0              # the base plate's top, under the turntable's bearing column

ARC = 1.0                   # degrees to a piece of a drawn arc

# Derived
SAG = RO - math.sqrt(RO * RO - (BLANK_D / 2) ** 2)          # the dish's depth, its rim at the blank's edge
SETUPS = {
    # the concave face: the sphere's centre above the blank so the dish meets the blank's top at its edge; the links hang
    "concave": {"face": RO, "centre": BLANK_T + RO - SAG, "reach": RO - BALL, "way": -1.0},
    # the convex face: the blank on the printed dome, its centre that dome's, below the table; the links stand
    "convex": {"face": RO + WOOD, "centre": FORM_BASE + (RO - math.sqrt(RO * RO - (FORM_D / 2) ** 2)) - RO, "reach": RO + WOOD + BALL, "way": 1.0},
}
FORM_TOP = SETUPS["convex"]["centre"] + RO
BALL_TO_NUT = BIT_OUT - BALL                                   # the ball's centre below the nut's face


def pose(setup, theta):
    """Where things are with the links `theta` degrees from upright:
    the ball's centre, the carriage's two pins and the post's two
    (1 toward -x, 2 toward +x)."""
    s = SETUPS[setup]
    c = (0.0, s["centre"])
    mid = (0.0, c[1] + KZ)                                     # between the post's pivots: the centre moved by the carriage's offset
    u = (math.sin(math.radians(theta)), s["way"] * math.cos(math.radians(theta)))   # down the hanging links, up the standing ones
    out = {"theta": theta, "ball": (c[0] + s["reach"] * u[0], c[1] + s["reach"] * u[1])}
    for k, dx in (("1", -H / 2), ("2", H / 2)):
        out["post_" + k] = (mid[0] + dx, mid[1])
        out["carriage_" + k] = (mid[0] + dx + s["reach"] * u[0], mid[1] + s["reach"] * u[1])
    return out


def arc(cx, cz, r, a0, a1):
    """Points on a circle in the x z plane, angles from +x, degrees."""
    n = max(2, math.ceil(abs(a1 - a0) / ARC))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def r2(pts):
    return [(round(x, 5), round(y, 5)) for x, y in pts]


# -- the parts ------------------------------------------------------------

def named(p, f, name):
    """A new body, named for the test and the parts list."""
    p.apply({"type": "rename_part", "source": f, "name": name})
    return f


def solid(p, s, depth, name):
    return named(p, p.extrude(s, depth, name=name), name)

def table(p):
    s = p.sketch("top", BASE_Z - 12.0, "base")
    p.rect(s, (-70.0, -(Y + PLATE + 2 * SLACK + LINK + POST + 15.0)), (70.0, Y + PLATE + 2 * SLACK + LINK + POST + 15.0))
    solid(p, s, 12.0, "base")
    s = p.sketch("top", BASE_Z, "column")
    p.circle(s, (0.0, 0.0), 20.0)
    solid(p, s, -BASE_Z - TABLE_T, "bearing column")
    s = p.sketch("top", -TABLE_T, "turntable")
    p.circle(s, (0.0, 0.0), TABLE_D / 2)
    solid(p, s, TABLE_T, "turntable")


def turned(p, name, profile, op="new"):
    """A body turned about the turntable's axis from a profile (radius, height)."""
    s = p.sketch("right", 0.0, name)
    p.polygon(s, r2(profile))
    f = p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "y_axis"}, "angle": 360, "op": op, "name": name})
    return named(p, f, name) if op == "new" else f


def work(p, setup):
    s = SETUPS[setup]
    c = s["centre"]
    if setup == "concave":
        b = p.sketch("top", 0.0, "blank")
        p.circle(b, (0.0, 0.0), BLANK_D / 2)
        solid(p, b, BLANK_T, "blank")
        rim = BLANK_D / 2 + 2.0
        dish = [(u, c - math.sqrt(RO * RO - u * u)) for u in [rim * k / 60 for k in range(61)]]
        turned(p, "dish", [(0.0, BLANK_T + 2.0)] + dish + [(rim, BLANK_T + 2.0)], op="remove")
    else:
        top = lambda r, u: c + math.sqrt(r * r - u * u)
        f = FORM_D / 2
        turned(p, "form", [(0.0, 0.0), (f, 0.0)] + [(u, top(RO, u)) for u in [f * (60 - k) / 60 for k in range(61)]])
        w = BLANK_D / 2
        turned(p, "face", [(u, top(RO, u)) for u in [w * k / 60 for k in range(61)]]
               + [(u, top(RO + WOOD, u)) for u in [w * (60 - k) / 60 for k in range(61)]])


def front_box(p, name, pts, y0, y1):
    """A prism of the outline `pts` (x, z), from y0 to y1."""
    s = p.sketch("front", -y1, name)
    p.polygon(s, r2(pts))
    solid(p, s, y1 - y0, name)


def pin(p, name, at, y0, y1):
    s = p.sketch("front", -y1, name)
    p.circle(s, (round(at[0], 5), round(at[1], 5)), PIN_R)
    solid(p, s, y1 - y0, name)


def bar(a, b, w):
    """A link's outline: the rectangle round the segment a b, w wide, its ends square."""
    d = (b[0] - a[0], b[1] - a[1])
    n = math.hypot(*d)
    t = (d[0] / n, d[1] / n)
    q = (-t[1] * w / 2, t[0] * w / 2)
    e = (t[0] * w / 2, t[1] * w / 2)
    return [(a[0] - e[0] + q[0], a[1] - e[1] + q[1]), (b[0] + e[0] + q[0], b[1] + e[1] + q[1]),
            (b[0] + e[0] - q[0], b[1] + e[1] - q[1]), (a[0] - e[0] - q[0], a[1] - e[1] - q[1])]


def rig(p, setup, at):
    """The post, links, carriage, router and bit, at pose `at`."""
    bx, bz = at["ball"]
    nut = bz + BALL_TO_NUT
    rim = nut + NUT_FACE
    clamp = rim + CLAMP_UP
    yp = (Y, Y + PLATE)
    yl = (yp[1] + SLACK, yp[1] + SLACK + LINK)
    yq = (yl[1] + SLACK, yl[1] + SLACK + POST)
    pz = at["post_1"][1]
    for side, sign in (("right", 1.0), ("left", -1.0)):
        span = lambda a: (a[0], a[1]) if sign > 0 else (-a[1], -a[0])
        # the post: a column up to a head across both pivots
        head = [(-H / 2 - 12.0, pz - 12.0), (H / 2 + 12.0, pz - 12.0), (H / 2 + 12.0, pz + 12.0), (-H / 2 - 12.0, pz + 12.0)]
        front_box(p, f"post {side}", [(-POST_W / 2, BASE_Z), (POST_W / 2, BASE_Z), (POST_W / 2, pz - 12.0)] + head[1:3] + [head[3], head[0], (-POST_W / 2, pz - 12.0)], *span(yq))
        for which in ("1", "2"):
            front_box(p, f"link {which} {side}", bar(at[f"post_{which}"], at[f"carriage_{which}"], LINK_W), *span(yl))
            pin(p, f"post pin {which} {side}", at[f"post_{which}"], *span((yl[0], yq[1])))
            pin(p, f"carriage pin {which} {side}", at[f"carriage_{which}"], *span((yp[0], yl[1])))
        kz = at["carriage_1"][1]
        lo, hi = min(kz, clamp - CLAMP_H / 2) - 12.0, max(kz, clamp + CLAMP_H / 2) + 12.0
        front_box(p, f"carriage plate {side}", [(bx - H / 2 - 12.0, lo), (bx + H / 2 + 12.0, lo), (bx + H / 2 + 12.0, hi), (bx - H / 2 - 12.0, hi)], *span(yp))
        a = p.sketch("top", clamp - CLAMP_H / 2, f"clamp arm {side}")
        p.rect(a, (round(bx - 10.0, 5), round(sign * (CLAMP_R - 2.0), 5)), (round(bx + 10.0, 5), round(sign * Y, 5)))
        solid(p, a, CLAMP_H, f"clamp arm {side}")
    s = p.sketch("top", clamp - CLAMP_H / 2, "clamp")
    p.circle(s, (round(bx, 5), 0.0), CLAMP_R)
    solid(p, s, CLAMP_H, "clamp")
    s = p.sketch("top", clamp - CLAMP_H / 2 - 1.0, "clamp bore")
    p.circle(s, (round(bx, 5), 0.0), BODY_D / 2)
    p.cut(s, CLAMP_H + 2.0, name="clamp bore")
    s = p.sketch("top", rim, "router")
    p.circle(s, (round(bx, 5), 0.0), BODY_D / 2)
    solid(p, s, BODY_L, "router")
    s = p.sketch("top", nut, "collet nut")
    p.circle(s, (round(bx, 5), 0.0), NUT_D / 2)
    solid(p, s, NUT_FACE, "collet nut")
    # the bit: a ball, the taper up from it, the shank to the nut
    s = p.sketch("right", bx, "bit")
    flank = BALL + FLUTE * math.tan(math.radians(TAPER))
    prof = [(0.0, bz - BALL)] + [(BALL * math.cos(math.radians(a)), bz + BALL * math.sin(math.radians(a))) for a in range(-90 + 5, 1, 5)]
    prof += [(flank, bz + FLUTE), (SHANK, bz + FLUTE + 2.0), (SHANK, nut), (0.0, nut)]
    p.polygon(s, r2(prof))
    named(p, p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "y_axis"}, "angle": 360, "op": "new", "name": "bit"}), "bit")


# -- the side elevations ---------------------------------------------------

def elevation(path, setup):
    """The set-up seen from the side (along y), the three poses drawn over each other: the arc the ball's centre
    runs on, the face it cuts, the links, the carriage's pins and the router's outline."""
    s = SETUPS[setup]
    c = s["centre"]
    k, ox, oz = 2.2, 300.0, 456.0 if setup == "concave" else 368.0
    X = lambda x: ox + k * x
    Z = lambda z: oz - k * z
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 540" width="640" height="540" font-family="sans-serif" font-size="13">',
           '<rect width="640" height="540" fill="#ffffff"/>']
    line = lambda a, b, col, w=1.5, dash="": out.append(
        f'<line x1="{X(a[0]):.1f}" y1="{Z(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Z(b[1]):.1f}" stroke="{col}" stroke-width="{w}"{dash}/>')
    poly = lambda pts, fill, stroke="#333": out.append(
        f'<polygon points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    path_ = lambda pts, col, w=1.5, dash="": out.append(
        f'<polyline points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)}" fill="none" stroke="{col}" stroke-width="{w}"{dash}/>')
    text = lambda at, t, col="#111", anchor="start": out.append(
        f'<text x="{X(at[0]):.1f}" y="{Z(at[1]):.1f}" fill="{col}" text-anchor="{anchor}">{t}</text>')
    # the table and the work
    poly([(-TABLE_D / 2, 0), (TABLE_D / 2, 0), (TABLE_D / 2, -TABLE_T), (-TABLE_D / 2, -TABLE_T)], "#ddd")
    line((0, -TABLE_T - 15 if setup == "concave" else c - 10), (0, 185 if setup == "concave" else 140), "#999", 1, ' stroke-dasharray="6 4"')
    text((2, -TABLE_T - 12), "turntable axis", "#777")
    if setup == "concave":
        w = BLANK_D / 2
        dish = [(u, c - math.sqrt(RO * RO - u * u)) for u in [-w + 2 * w * q / 60 for q in range(61)]]
        poly([(-w, BLANK_T), (-w, 0), (w, 0), (w, BLANK_T)] + dish[::-1], "#e2be8a")
    else:
        f, w = FORM_D / 2, BLANK_D / 2
        top = lambda r, u: c + math.sqrt(r * r - u * u)
        poly([(-f, 0), (f, 0)] + [(u, top(RO, u)) for u in [f - 2 * f * q / 60 for q in range(61)]], "#9cc3e6")
        poly([(u, top(RO, u)) for u in [-w + 2 * w * q / 60 for q in range(61)]] + [(u, top(RO + WOOD, u)) for u in [w - 2 * w * q / 60 for q in range(61)]], "#e2be8a")
    # the circles: the face, the ball's centre
    lo, hi = (-90 - 40, -90 + 40) if setup == "concave" else (90 - 40, 90 + 40)
    path_(arc(0, c, s["face"], lo, hi), "#b5651d", 1.2, ' stroke-dasharray="3 3"')
    path_(arc(0, c, s["reach"], lo, hi), "#1f4fd8", 1.5)
    out.append(f'<circle cx="{X(0):.1f}" cy="{Z(c):.1f}" r="4" fill="#1f4fd8"/>')
    text((-4, c - 2), f"the centre, {abs(c):.1f} {'above' if c > 0 else 'below'} the table top", "#1f4fd8", "end")
    # the poses
    shades = {THETA_MIN: "#888", 14.0: "#555", THETA_MAX: "#111"}
    for th in POSES:
        at = pose(setup, th)
        col = shades[th]
        bx, bz = at["ball"]
        nut = bz + BALL_TO_NUT
        rim = nut + NUT_FACE
        out.append(f'<g opacity="{0.45 if th != THETA_MAX else 1.0}">')
        poly([(bx - BODY_D / 2, rim), (bx + BODY_D / 2, rim), (bx + BODY_D / 2, rim + 60), (bx - BODY_D / 2, rim + 60)], "none", col)
        poly([(bx - NUT_D / 2, nut), (bx + NUT_D / 2, nut), (bx + NUT_D / 2, rim), (bx - NUT_D / 2, rim)], "none", col)
        line((bx, bz), (bx, nut), col, 3)
        out.append(f'<circle cx="{X(bx):.1f}" cy="{Z(bz):.1f}" r="{k * BALL:.1f}" fill="{col}"/>')
        line((bx, bz), (bx, at["carriage_1"][1]), col, 1, ' stroke-dasharray="2 3"')
        for w in ("1", "2"):
            line(at[f"post_{w}"], at[f"carriage_{w}"], "#2a8a2a", 4)
            out.append(f'<circle cx="{X(at[f"carriage_{w}"][0]):.1f}" cy="{Z(at[f"carriage_{w}"][1]):.1f}" r="4" fill="#fff" stroke="#2a8a2a" stroke-width="2"/>')
        line(at["carriage_1"], at["carriage_2"], col, 2)
        out.append("</g>")
    for w in ("1", "2"):
        q = pose(setup, 0.0)[f"post_{w}"]
        out.append(f'<circle cx="{X(q[0]):.1f}" cy="{Z(q[1]):.1f}" r="5" fill="#2a8a2a"/>')
    q = pose(setup, 0.0)["post_1"]
    text((q[0] - 8, q[1] + 2), "post pivots (beside the table)", "#2a8a2a", "end")
    at = pose(setup, THETA_MAX)
    text((at["ball"][0] + 6, at["ball"][1] + (-6 if setup == "concave" else 4)), f"ball at {THETA_MAX:g} deg", "#111")
    title = (f"{setup}: the face R {s['face']:g}, the ball's centre on R {s['reach']:.2f}; "
             f"links {s['reach']:.2f} long, {'hanging' if setup == 'concave' else 'standing'}")
    out.append(f'<text x="20" y="28" font-size="15" fill="#111">{title}</text>')
    out.append(f'<text x="20" y="48" fill="#555">the links swing {THETA_MIN:g} to {THETA_MAX:g} deg; the router never tilts; '
               f'{k:g} px a mm</text>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


def changeover(path):
    """Both set-ups side by side at one scale, the links upright: the
    router, clamp and carriage are the same bolted unit in both, the
    ball 100 mm under the carriage's pins; what moves is the post's
    head, down 113.6 mm, and the links, turned from hanging to
    standing and pinned at their other hole."""
    k, top_z, w = 1.6, 265.0, 420.0
    Z = lambda z: 70.0 + k * (top_z - z)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * w:.0f} 630" width="{2 * w:.0f}" height="630" font-family="sans-serif" font-size="13">',
           f'<rect width="{2 * w:.0f}" height="630" fill="#ffffff"/>',
           '<text x="20" y="26" font-size="16" fill="#111">Changing over: the router unit stays as it is; the post head and the links move</text>',
           '<text x="20" y="46" fill="#555">both drawn with the links upright, the ball over the turntable axis; the same scale</text>']
    for n, setup in enumerate(("concave", "convex")):
        s = SETUPS[setup]
        X = lambda x, n=n: w * n + w / 2 + k * x
        poly = lambda pts, fill, stroke="#333", wd=1.0: out.append(
            f'<polygon points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{wd}"/>')
        text = lambda x, z, t, col="#111", anchor="start", size=13: out.append(
            f'<text x="{X(x):.1f}" y="{Z(z):.1f}" fill="{col}" text-anchor="{anchor}" font-size="{size}">{t}</text>')
        at = pose(setup, 0.0)
        bx, bz = at["ball"]
        nut = bz + BALL_TO_NUT
        rim = nut + NUT_FACE
        clamp = rim + CLAMP_UP
        pz = at["post_1"][1]
        kz = at["carriage_1"][1]
        c = s["centre"]
        text(-125, 262, f"{setup.upper()}", "#111", "start", 16)
        # table and work
        poly([(-TABLE_D / 2, 0), (TABLE_D / 2, 0), (TABLE_D / 2, -TABLE_T), (-TABLE_D / 2, -TABLE_T)], "#ddd")
        if setup == "concave":
            wb = BLANK_D / 2
            dish = [(u, c - math.sqrt(RO * RO - u * u)) for u in [-wb + 2 * wb * q / 60 for q in range(61)]]
            poly([(-wb, BLANK_T), (-wb, 0), (wb, 0), (wb, BLANK_T)] + dish[::-1], "#e2be8a")
            text(30, 3, "flat blank, dished", "#8a5a1a")
        else:
            f, wb = FORM_D / 2, BLANK_D / 2
            tp = lambda r, u: c + math.sqrt(r * r - u * u)
            poly([(-f, 0), (f, 0)] + [(u, tp(RO, u)) for u in [f - 2 * f * q / 60 for q in range(61)]], "#9cc3e6")
            poly([(u, tp(RO, u)) for u in [-wb + 2 * wb * q / 60 for q in range(61)]] + [(u, tp(RO + WOOD, u)) for u in [wb - 2 * wb * q / 60 for q in range(61)]], "#e2be8a")
            text(32, 3, "blank on the printed dome", "#8a5a1a")
        post = [(-POST_W / 2, -45), (POST_W / 2, -45), (POST_W / 2, pz - 12)] + [(H / 2 + 12, pz - 12), (H / 2 + 12, pz + 12), (-H / 2 - 12, pz + 12), (-H / 2 - 12, pz - 12)] + [(-POST_W / 2, pz - 12)]
        # the router unit, outlined in one colour
        unit = "#1f4fd8"
        poly([(bx - H / 2 - 12, min(kz, clamp - CLAMP_H / 2) - 12), (bx + H / 2 + 12, min(kz, clamp - CLAMP_H / 2) - 12),
              (bx + H / 2 + 12, max(kz, clamp + CLAMP_H / 2) + 12), (bx - H / 2 - 12, max(kz, clamp + CLAMP_H / 2) + 12)], "#dfe8fb", unit, 1.5)
        poly([(bx - BODY_D / 2, rim), (bx + BODY_D / 2, rim), (bx + BODY_D / 2, rim + BODY_L), (bx - BODY_D / 2, rim + BODY_L)], "#eef2fb", unit, 1.5)
        poly([(bx - CLAMP_R, clamp - CLAMP_H / 2), (bx + CLAMP_R, clamp - CLAMP_H / 2), (bx + CLAMP_R, clamp + CLAMP_H / 2), (bx - CLAMP_R, clamp + CLAMP_H / 2)], "#c8d6f6", unit, 1.5)
        poly([(bx - NUT_D / 2, nut), (bx + NUT_D / 2, nut), (bx + NUT_D / 2, rim), (bx - NUT_D / 2, rim)], "#c8d6f6", unit, 1.5)
        out.append(f'<line x1="{X(bx):.1f}" y1="{Z(bz):.1f}" x2="{X(bx):.1f}" y2="{Z(nut):.1f}" stroke="{unit}" stroke-width="3"/>')
        out.append(f'<circle cx="{X(bx):.1f}" cy="{Z(bz):.1f}" r="3" fill="{unit}"/>')
        text(-BODY_D / 2, rim + BODY_L + 4, "router + clamp + carriage: unchanged", unit)
        # the post stands beside the router (it is drawn as seen through it), its head at either height
        out.append(f'<polygon points="{" ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in post)}" fill="#c9b28a" fill-opacity="0.25" stroke="#7a6340" stroke-width="1.5" stroke-dasharray="6 3"/>')
        text(-H / 2 - 16, pz - 4, f"post head at {pz:.1f}", "#7a6340", "end")
        # the links, drawn over the plate as they sit outside it
        for q in ("1", "2"):
            a_, b_ = at[f"post_{q}"], at[f"carriage_{q}"]
            out.append(f'<line x1="{X(a_[0]):.1f}" y1="{Z(a_[1]):.1f}" x2="{X(b_[0]):.1f}" y2="{Z(b_[1]):.1f}" stroke="#2a8a2a" stroke-width="7" stroke-linecap="round" opacity="0.85"/>')
            out.append(f'<circle cx="{X(a_[0]):.1f}" cy="{Z(a_[1]):.1f}" r="4.5" fill="#7a6340"/>')
            out.append(f'<circle cx="{X(b_[0]):.1f}" cy="{Z(b_[1]):.1f}" r="4.5" fill="#fff" stroke="{unit}" stroke-width="2"/>')
        mid = (at["post_2"][1] + at["carriage_2"][1]) / 2
        text(H / 2 + 16, mid - 4, f"links {'hang' if setup == 'concave' else 'stand'},", "#2a8a2a")
        text(H / 2 + 16, mid - 14, f"{s['reach']:.2f} centres", "#2a8a2a")
        # the centre
        out.append(f'<circle cx="{X(0):.1f}" cy="{Z(c):.1f}" r="4" fill="#d02020"/>')
        out.append(f'<line x1="{X(0):.1f}" y1="{Z(-45):.1f}" x2="{X(0):.1f}" y2="{Z(240):.1f}" stroke="#999" stroke-dasharray="5 4"/>')
        text(-8, c - 4, f"swing centre, {abs(c):.1f} {'over' if c > 0 else 'under'} the table", "#d02020", "end")
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "dome_router.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "dome_router"})
    tabs = [(setup, th) for setup in SETUPS for th in POSES]
    names = [f"{setup} {th:g}" for setup, th in tabs]
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Dome router: the wood faces for the puzzle sphere"},
                               {"type": "rename_tab", "tab": 1, "name": names[0]},
                               *[{"type": "add_part_studio", "name": n} for n in names[1:]]]})
    numbers = {"ro": RO, "wood": WOOD, "ball": BALL, "blank_d": BLANK_D, "blank_t": BLANK_T, "form_d": FORM_D,
               "form_top": FORM_TOP, "sag": SAG, "kz": KZ, "h": H, "y": Y, "table_d": TABLE_D,
               "theta_min": THETA_MIN, "theta_max": THETA_MAX, "ball_to_nut": BALL_TO_NUT, "setups": {}, "tabs": []}
    for k, ((setup, th), name) in enumerate(zip(tabs, names)):
        p = Part(mcp, k + 1, name)
        at = pose(setup, th)
        table(p)
        work(p, setup)
        rig(p, setup, at)
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad
        print(f"{name}: {len(r['bodies'])} bodies; the ball at x {at['ball'][0]:.2f} z {at['ball'][1]:.2f}")
        numbers["tabs"].append({"name": name, "setup": setup, **at})
    for setup, s in SETUPS.items():
        pz = pose(setup, 0.0)["post_1"][1]
        numbers["setups"][setup] = {**s, "post_z": pz}
        print(f"{setup}: the face R {s['face']:g}, centre z {s['centre']:.2f}, links {s['reach']:.3f}, post pivots at z {pz:.2f}, {H:g} apart")
    shot = lambda tab, view, name: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1000, "path": os.path.join(OUT, name)})
    shot(names.index(f"concave {THETA_MAX:g}") + 1, "iso", "concave.png")
    shot(names.index(f"convex {THETA_MAX:g}") + 1, "iso", "convex.png")
    for setup in SETUPS:
        elevation(os.path.join(OUT, f"{setup}.svg"), setup)
    changeover(os.path.join(OUT, "changeover.svg"))
    with open(os.path.join(OUT, "dome_router.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
