"""A puzzle ball cast in patches of colour, on a steel core, in a
dished base.

The piece is the cast ball's (`examples/puzzle-ball-cast`): twelve
alike that drop in along their own radius. What is new:

- Grooves in the domed face, 2 wide and 1.5 deep, along the borders of
  the cells `puzzle-ball-cast/patches.py` chose. In the silicone they
  are ridges that fence the mould's floor into pools, one pigment a
  pool; in the cement they are grooves again, dark to the bottom when
  a dark layer is poured over the colour. They meet a neighbour's at
  every seam, so one mould still makes all twelve.
- No magnets in the walls. One disc in each piece's flat inner face
  holds it to a core folded from sheet steel, a dodecahedron with a
  face under every piece and a hole in every face to solder its tabs
  through. The magnet sits off the middle, clear of the hole.
- A cap for the mould: it lies on the silicone, keyed to it by three
  pegs the mould's floor left sockets for, makes the flat face flat,
  leaves the magnet's seat, and carries a plug with the piece's number
  raised on it, mirrored.
- A base: a round stand with its top dished to the ball and an ogee
  from the top out to a wider foot, to cast in the same cement.

    cargo build --release -p ok-mcp
    PUZZLE_BALL_R=57.15 PATCHES_OUT=examples/puzzle-ball-patches/out PATCHES_SEEDS=examples/puzzle-ball-cast/out/patches.json \\
        python3 examples/puzzle-ball-cast/patches.py
                                                     # the cells and the plan at this ball's size (needs numpy and Pillow); committed
    python3 examples/puzzle-ball-patches/build.py
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, apply, full, new_tab  # noqa: E402

BALL_D = 4.5 * 25.4         # the owner's size for this ball: 114.3 across. The wall stays 20, so the core grows with it
os.environ["PUZZLE_BALL_R"] = repr(BALL_D / 2)      # read by puzzle-ball/build.py, which the cast ball's build loads

_spec = importlib.util.spec_from_file_location("cast", os.path.join(os.path.dirname(HERE), "puzzle-ball-cast", "build.py"))
cast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cast)
base = cast.base
add, sub, mul, dot, cross, unit = base.add, base.sub, base.mul, base.dot, base.cross, base.unit

OUT = os.path.join(HERE, "out")
CELLS = os.path.join(OUT, "patches.json")
R, RHO, SHELL = cast.R, cast.RHO, cast.SHELL

GROOVE_W = 2.0              # a groove's width: the owner's, twice the first try
GROOVE_D = 1.5              # its depth at its ends; a straight floor under a curved face makes it deeper between. A guess until the coupon says how tall a silicone ridge survives
GROOVE_REACH = 1.2          # a border this near the piece's outline still cuts it

CORE_T = 1.0                # the core's sheet. Mild steel: a magnet has to hold to it
CORE_GAP = 0.2              # between the core and a piece's flat face, in the model; the magnet closes it
ACCESS_D = 14.0             # the hole in every face of the core, for an iron
TAB = 5.0                   # a soldering tab's depth
TAB_LEAN = 30.0             # its ends, from the fold: under the 36 degrees two faces of a flower stand apart in the flat
FOLD = math.degrees(math.pi - math.acos(-1 / math.sqrt(5)))   # 63.43: every fold of the core, and of its tabs

DISC = (8.0, 3.0)           # the magnet: an 8 x 3 disc, a size up from the cast ball's for a piece nearly twice the weight
SEAT = (8.2, 3.3)           # its seat: 0.3 deeper than the disc, for glue under it and its face inside the flat face
MAGNET_AT = (14.0, 0.0)     # the magnet's middle on the flat face, toward the face's first corner: clear of the access hole by 3
PLUG_AT = (-2.5, 0.0)       # the number's
PLUG_D = 14.0
PLUG_FIT = 0.2
PLUG_FLANGE = (18.0, 1.0)   # behind the cap, so the plug cannot fall through
DIGIT_H = 6.5               # a digit's height; its strokes are a sixth of that
DIGIT_UP = 0.8              # how far it stands out of the plug, and so how deep the number is in the cement
CAP_T = 3.0
CAP_IN = 0.3                # the cap's edge inside the silicone's
VENT_D = 3.0
VENTS = ((0.0, 12.0), (0.0, -12.0))
KEY = (6.0, 3.0)            # a peg on the floor and on the cap: diameter, height
KEY_AT = (0.0, 120.0, 200.0)    # where round the piece, degrees: unevenly, so the cap goes on one way

DISH = 0.145 * R            # how deep the ball sits in the base
DISH_FIT = 0.5              # the dish's radius over the ball's
BASE_TOP = 0.557 * R        # the base's radius at its top: the proportions the owner settled on at 97 mm (27, 35, 7 and 10 there)
BASE_FOOT = 0.722 * R       # and at its foot
BASE_UNDER = 0.206 * R      # cement under the dish's lowest point
BASE_BAND = (2.0, 3.0)      # upright at the top and at the foot, the ogee between

SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def cylinder(at, n, d, depth, proud=0.0, sides=32):
    """The cast ball's cylinder as a mesh (from `proud` outside the
    point `at` along `n` to `depth` the other way), for any `n`: that
    one cannot stand upright."""
    upright = abs(n[2]) > 0.9
    if not upright:
        return cast.cylinder(at, n, d, depth, proud, sides)
    turned = cast.cylinder((at[2], at[0], at[1]), (n[2], n[0], n[1]), d, depth, proud, sides)
    turned["vertices"] = [{"x": v["y"], "y": v["z"], "z": v["x"]} for v in turned["vertices"]]
    return turned


def seeds():
    with open(CELLS) as f:
        made = json.load(f)
    return [tuple(s) for s in made["seeds"]], made


def borders(pts):
    """The borders between cells as pairs of unit vectors: the corners
    are the points as far from three (or more) of `pts` as from any,
    and two corners that share two cells are the ends of a border."""
    n = len(pts)
    near = [{j for j in range(n) if j != i and dot(pts[i], pts[j]) > 0.75} for i in range(n)]
    corners = []
    for i in range(n):
        for j in near[i]:
            if j < i:
                continue
            for k in near[i] & near[j]:
                if k < j:
                    continue
                c = cross(sub(pts[j], pts[i]), sub(pts[k], pts[i]))
                if dot(c, c) < 1e-18:
                    continue
                c = unit(c)
                if dot(c, pts[i]) < 0:
                    c = mul(c, -1.0)
                d = dot(c, pts[i])
                if any(dot(c, p) > d + 1e-9 for p in pts):
                    continue
                for at, cells in corners:
                    if dot(sub(at, c), sub(at, c)) < 1e-12:
                        cells.update((i, j, k))
                        break
                else:
                    corners.append((c, {i, j, k}))
    return [(a, b) for m, (a, ca) in enumerate(corners) for b, cb in corners[m + 1:] if len(ca & cb) >= 2]


def off_outline(pts, x, y):
    """How far (x, y) is outside the polygon; 0 inside."""
    if cast.inside(pts, x, y, 0.0):
        return 0.0
    best = 1e9
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return best


def on_piece(edges, pts):
    """The borders that cut the piece whose outline on the flat face
    is `pts`: those with a point on it, or near enough for half the
    groove's width to reach."""
    kept = []
    for a, b in edges:
        for k in range(9):
            v = unit(add(mul(a, 1 - k / 8), mul(b, k / 8)))
            if v[2] > 0.5 and off_outline(pts, v[0] * RHO / v[2], v[1] * RHO / v[2]) * R / math.hypot(RHO, RHO * math.hypot(v[0], v[1]) / v[2]) < GROOVE_REACH:
                kept.append((a, b))
                break
    return kept


def groove_tool(a, b, over=1.0, deeper=0.0):
    """What cuts a groove along the border from `a` to `b`: a bar
    GROOVE_W wide with flat sides, its floor GROOVE_D under the sphere
    at both ends and straight between rings, run on half a width past
    each end (times `over`) so that grooves meeting at a corner leave
    nothing standing, and `deeper` lowers its floor."""
    t = unit(sub(b, a))
    m = unit(add(a, b))
    s = unit(cross(m, t))
    length = R * math.acos(max(-1.0, min(1.0, dot(a, b))))
    steps = max(1, int(math.ceil(length / 5.0)))
    rings = [unit(sub(mul(a, R), mul(t, over * GROOVE_W / 2)))]
    rings += [unit(add(mul(a, 1 - k / steps), mul(b, k / steps))) for k in range(steps + 1)]
    rings.append(unit(add(mul(b, R), mul(t, over * GROOVE_W / 2))))
    verts = []
    for d in rings:
        for r, side in ((R - GROOVE_D - deeper, -1), (R - GROOVE_D - deeper, 1), (R + 2.0, 1), (R + 2.0, -1)):
            verts.append(add(mul(d, r), mul(s, side * GROOVE_W / 2)))
    tris = []
    for k in range(len(rings) - 1):
        for e in range(4):
            p, q = 4 * k + e, 4 * k + (e + 1) % 4
            tris += [[p, q, q + 4], [p, q + 4, p + 4]]
    last = 4 * (len(rings) - 1)
    tris += [[0, 2, 1], [0, 3, 2], [last, last + 1, last + 2], [last, last + 2, last + 3]]
    volume = sum(dot(verts[i], cross(verts[j], verts[k])) for i, j, k in tris)
    if volume < 0:
        tris = [[i, k, j] for i, j, k in tris]
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", v)) for v in verts], "triangles": tris}


def piece(p, pts, cut):
    f = cast.wedge(p, cast.drawn_in(pts, cast.GAP), "wedge")
    cast.ball(p, R, "intersect", "dome")
    at = (MAGNET_AT[0], MAGNET_AT[1], RHO)
    tool = p.feature({**cylinder(at, (0.0, 0.0, -1.0), SEAT[0], SEAT[1], proud=1.0), "name": "magnet seat's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "magnet seat"})
    # Each runs past its ends by a little more or less than the next:
    # five that meet at the face's middle, alike, would have their walls
    # cross on one line, which the boolean cannot close.
    # Each is also a hair deeper than the next (0.07 at most), or two
    # floors would meet at a corner on one point. And when a cut still
    # will not close, it is tried again a little longer and deeper.
    for n, (a, b) in enumerate(cut, 1):
        before = {x["id"] for x in p.report()["features"]}
        for more in (0.0, 0.19, 0.37, 0.53):
            try:
                tool = p.feature({**groove_tool(a, b, 1.0 + 0.06 * (n % 7) + more, 0.013 * (n % 6) + more / 9), "name": f"groove {n}'s tool"})
                p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": f"groove {n}"})
                break
            except RuntimeError as e:
                failed = e
                print(f"groove {n}, again: {str(e)[:90]}", flush=True)
                for x in reversed([x["id"] for x in p.report()["features"] if x["id"] not in before]):
                    p.mcp.call("apply", {"ops": [{"type": "delete_feature", "id": x}], "tab": p.tab})
        else:
            raise failed
    cast.part_is(p, f, "puzzle piece", cast.CEMENT)
    return f


def magnet(p):
    at = (MAGNET_AT[0], MAGNET_AT[1], RHO + SEAT[1] - DISC[1])     # against the seat's floor, its face 0.3 inside the flat face
    f = p.feature({**cylinder(at, (0.0, 0.0, 1.0), DISC[0], 0.0, proud=DISC[1]), "name": "magnet"})
    cast.part_is(p, f, "magnet", cast.NEODYMIUM)


def shell(verts, faces, k):
    pts = [mul(v, k) for v in verts]
    tris = [[f[0], f[i], f[i + 1]] for f in faces for i in range(1, 4)]
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", v)) for v in pts], "triangles": tris}


def core(p, verts, faces, frames):
    """The folded core as it stands: a dodecahedron's skin CORE_T
    thick with a hole in every face. Its tabs are on the flat pattern
    only."""
    outer = (RHO - CORE_GAP) / RHO
    f = p.feature({**shell(verts, faces, outer), "name": "outside"})
    tool = p.feature({**shell(verts, faces, (RHO - CORE_GAP - CORE_T) / RHO), "name": "inside's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "inside"})
    for n, (_, _, axis) in enumerate(frames, 1):
        tool = p.feature({**cylinder(mul(axis, RHO - CORE_GAP), axis, ACCESS_D, CORE_T + 1.0, proud=1.0), "name": f"hole {n}'s tool"})
        p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": f"hole {n}"})
    cast.part_is(p, f, "core", cast.STEEL)
    return f


def stand(p):
    """The base: a disc with a dish the ball sits DISH deep in, turned
    about the upright axis, the ball's middle at the origin."""
    dish = R + DISH_FIT
    rim = -(dish - DISH)
    mouth = math.sqrt(dish * dish - rim * rim)
    arc = [(mouth * k / 12, -math.sqrt(dish * dish - (mouth * k / 12) ** 2)) for k in range(12, -1, -1)]
    under = -dish - BASE_UNDER
    # The ogee: an S from the top's radius out to the foot's, upright where it leaves each.
    high, low = rim - BASE_BAND[0], under + BASE_BAND[1]
    ogee = [(BASE_TOP + (BASE_FOOT - BASE_TOP) * (1 - math.cos(math.pi * k / 16)) / 2, low + (high - low) * (1 - k / 16)) for k in range(16, -1, -1)]
    s = p.sketch("front", 0.0, "half section")
    p.polygon(s, [(0.0, under), (BASE_FOOT, under)] + ogee + [(BASE_TOP, rim)] + arc)
    f = p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "y_axis"}, "angle": 360, "op": "new", "name": "base"})
    cast.part_is(p, f, "base", cast.CEMENT)
    return mouth


def keys(p, f, reach, name):
    for n, deg in enumerate(KEY_AT, 1):
        a = math.radians(deg)
        at = ((reach + cast.MOLD_WALL / 2) * math.cos(a), (reach + cast.MOLD_WALL / 2) * math.sin(a), 0.0)
        tool = p.feature({**cylinder(at, (0.0, 0.0, 1.0), KEY[0], 0.5, proud=KEY[1]), "name": f"{name} peg {n}'s tool"})
        p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [tool], "name": f"{name} peg {n}"})


def mould(p, reach):
    """The cast ball's ring and floor, the floor with three pegs that
    leave sockets in the silicone's face; and the cap that lies on that
    face when the cement is in, the master's flat face on z = 0 and the
    cap below it."""
    inner = reach + cast.MOLD_WALL
    height = SHELL + cast.MOLD_WALL
    outer = inner + cast.RING_T + cast.FIT + cast.LIP[0]

    def turned(name, profile):                            # a profile in the plane y = 0, x from the axis and y up, turned about the axis
        s = p.sketch("front", 0.0, name)
        p.polygon(s, profile)
        return p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "y_axis"}, "angle": 360, "op": "new", "name": name})

    ring = turned("ring", [(inner, 0.0), (inner + cast.RING_T, 0.0), (inner + cast.RING_T, height), (inner, height)])
    cast.part_is(p, ring, "mould ring", cast.PLA)
    floor = turned("floor", [(0.0, -cast.FLOOR_T), (outer, -cast.FLOOR_T), (outer, cast.LIP[1]), (outer - cast.LIP[0], cast.LIP[1]), (outer - cast.LIP[0], 0.0), (0.0, 0.0)])
    keys(p, floor, reach, "floor")
    cast.part_is(p, floor, "mould floor", cast.PLA)
    cap = turned("cap", [(0.0, -CAP_T), (inner - CAP_IN, -CAP_T), (inner - CAP_IN, 0.0), (0.0, 0.0)])
    keys(p, cap, reach, "cap")
    tool = p.feature({**cylinder((MAGNET_AT[0], MAGNET_AT[1], 0.0), (0.0, 0.0, 1.0), SEAT[0], 0.5, proud=SEAT[1]), "name": "boss's tool"})
    p.feature({"type": "add_boolean", "op": "union", "targets": [cap], "tools": [tool], "name": "boss"})
    s = p.sketch("top", 0.0, "plug's hole")
    p.point(s, PLUG_AT)
    p.hole(s, PLUG_D + PLUG_FIT, depth=CAP_T, name="plug's hole")
    s = p.sketch("top", 0.0, "vents")
    for at in VENTS:
        p.point(s, at)
    p.hole(s, VENT_D, depth=CAP_T, name="vents")
    cast.part_is(p, cap, "mould cap", cast.PLA)
    return inner, height, outer


def digit(ch, x, h):
    """The strokes of one digit, its middle at (x, 0), as rectangles:
    seven segments with a gap at each joint."""
    w, t = h * 0.5, h / 6
    g = t * 0.15
    bars = {"a": (-w / 2 + g, h / 2 - t, w / 2 - g, h / 2), "g": (-w / 2 + g, -t / 2, w / 2 - g, t / 2), "d": (-w / 2 + g, -h / 2, w / 2 - g, -h / 2 + t),
            "f": (-w / 2, t / 2 + g, -w / 2 + t, h / 2 - t - g), "b": (w / 2 - t, t / 2 + g, w / 2, h / 2 - t - g),
            "e": (-w / 2, -h / 2 + t + g, -w / 2 + t, -t / 2 - g), "c": (w / 2 - t, -h / 2 + t + g, w / 2, -t / 2 - g)}
    return [(x + x0, y0, x + x1, y1) for x0, y0, x1, y1 in (bars[s] for s in SEGMENTS[ch])]


def plugs(p):
    """Twelve plugs in a row, the one for piece n at x = 24 (n - 1):
    a flange, a body that fills the cap's hole, and the number standing
    out of its face, drawn mirrored so that the cement reads true."""
    for n in range(1, 13):
        x = 24.0 * (n - 1)
        s = p.sketch("top", -CAP_T - PLUG_FLANGE[1], f"plug {n}'s flange")
        p.circle(s, (x, 0.0), PLUG_FLANGE[0] / 2)
        f = p.extrude(s, PLUG_FLANGE[1], name=f"plug {n}")
        s = p.sketch("top", -CAP_T, f"plug {n}'s body")
        p.circle(s, (x, 0.0), PLUG_D / 2)
        p.extrude(s, CAP_T, op="add", name=f"plug {n}'s body")
        s = p.sketch("top", 0.0, f"plug {n}'s number")
        text = str(n)
        pitch = DIGIT_H * 0.5 + DIGIT_H / 6
        for k, ch in enumerate(text):
            across = (k - (len(text) - 1) / 2) * pitch
            for x0, y0, x1, y1 in digit(ch, 0.0, DIGIT_H):
                p.rect(s, (x - across - x1, y0), (x - across - x0, y1))       # mirrored: -x
        p.extrude(s, DIGIT_UP, op="add", name=f"plug {n}'s number")
        cast.part_is(p, f, f"number plug {n}", cast.PLA)


def separate(a, b):
    """Whether two convex polygons do not overlap (touching counts as
    apart)."""
    for poly in (a, b):
        for i in range(len(poly)):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = y2 - y1, x1 - x2
            pa = [nx * x + ny * y for x, y in a]
            pb = [nx * x + ny * y for x, y in b]
            if max(pa) <= min(pb) + 1e-6 or max(pb) <= min(pa) + 1e-6:
                return True
    return False


def flat_pattern(faces, frames, edge):
    """The core unfolded, seen from outside: two flowers of six faces
    joined by one edge. Returns each face's corners, the folds, the
    tabs (one to a seam, on whichever side leaves the pattern clear)
    and the seams they close."""
    touching = lambda f, g: [v for v in faces[f] if v in faces[g]]
    under = next(g for g in range(12) if dot(frames[g][2], frames[0][2]) < -0.999)
    upper = [g for g in range(1, 12) if len(touching(0, g)) == 2]
    lower = [g for g in range(12) if g != under and len(touching(under, g)) == 2]
    link = next(g for g in lower if len(touching(upper[0], g)) == 2)
    tree = [(0, g) for g in upper] + [(upper[0], link), (link, under)] + [(under, g) for g in lower if g != link]
    turn = lambda v, deg: (v[0] * math.cos(math.radians(deg)) - v[1] * math.sin(math.radians(deg)), v[0] * math.sin(math.radians(deg)) + v[1] * math.cos(math.radians(deg)))
    rc = edge / (2 * math.sin(math.pi / 5))
    flat = {0: {v: (rc * math.cos(2 * math.pi * k / 5), rc * math.sin(2 * math.pi * k / 5)) for k, v in enumerate(faces[0])}}
    for parent, child in tree:
        order = faces[child]
        start = next(k for k in range(5) if order[k] in faces[parent] and order[(k + 1) % 5] in faces[parent])
        order = order[start:] + order[:start]
        at = {order[0]: flat[parent][order[0]], order[1]: flat[parent][order[1]]}
        step = (at[order[1]][0] - at[order[0]][0], at[order[1]][1] - at[order[0]][1])
        for k in range(2, 5):
            step = turn(step, 72.0)
            at[order[k]] = (at[order[k - 1]][0] + step[0], at[order[k - 1]][1] + step[1])
        flat[child] = at
    poly = {f: [flat[f][v] for v in faces[f]] for f in flat}
    shrunk = lambda pts: [(sum(x for x, _ in pts) / len(pts) * 0.001 + x * 0.999, sum(y for _, y in pts) / len(pts) * 0.001 + y * 0.999) for x, y in pts]
    for f in poly:
        for g in poly:
            assert f >= g or separate(shrunk(poly[f]), shrunk(poly[g])), ("faces overlap in the flat", f, g)
    folds = [tuple(flat[a][v] for v in touching(a, b)) for a, b in tree]
    joined = {frozenset(e) for e in tree}
    tabs, seams = [], []
    for f in range(12):
        for g in range(f + 1, 12):
            if len(touching(f, g)) != 2 or frozenset((f, g)) in joined:
                continue
            for mine in (f, g):
                k = next(k for k in range(5) if faces[mine][k] in faces[f + g - mine] and faces[mine][(k + 1) % 5] in faces[f + g - mine])
                p, q = flat[mine][faces[mine][k]], flat[mine][faces[mine][(k + 1) % 5]]
                d = ((q[0] - p[0]) / edge, (q[1] - p[1]) / edge)
                out = (d[1], -d[0])
                lean = TAB / math.tan(math.radians(TAB_LEAN))
                tab = [p, q, (q[0] - d[0] * lean + out[0] * TAB, q[1] - d[1] * lean + out[1] * TAB), (p[0] + d[0] * lean + out[0] * TAB, p[1] + d[1] * lean + out[1] * TAB)]
                small = shrunk(tab)
                if all(separate(small, shrunk(poly[h])) for h in poly) and all(separate(small, shrunk(t)) for t in tabs):
                    tabs.append(tab)
                    seams.append({"tab_on": mine + 1, "soldered_under": f + g - mine + 1})
                    break
            else:
                raise AssertionError(("no room for a tab on the seam between faces", f + 1, g + 1))
    return poly, folds, tabs, seams


def write_pattern(path, poly, folds, tabs):
    """The flat pattern as a DXF (layers CUT and FOLD, millimetres) and
    an SVG beside it with the faces numbered."""
    key = lambda a, b: tuple(sorted(((round(a[0], 4), round(a[1], 4)), (round(b[0], 4), round(b[1], 4)))))
    fold = {key(a, b) for a, b in folds} | {key(t[0], t[1]) for t in tabs}
    count = {}
    for pts in poly.values():
        for i in range(5):
            count[key(pts[i], pts[(i + 1) % 5])] = (pts[i], pts[(i + 1) % 5])
    cut = [e for k, e in sorted(count.items()) if k not in fold]
    for t in tabs:
        cut += [(t[1], t[2]), (t[2], t[3]), (t[3], t[0])]
    lines = [("FOLD", a, b) for a, b in folds] + [("FOLD", t[0], t[1]) for t in tabs] + [("CUT", a, b) for a, b in cut]
    holes = [(sum(x for x, _ in pts) / 5, sum(y for _, y in pts) / 5) for _, pts in sorted(poly.items())]
    out = ["0", "SECTION", "2", "ENTITIES"]
    for layer, a, b in lines:
        out += ["0", "LINE", "8", layer, "10", f"{a[0]:.4f}", "20", f"{a[1]:.4f}", "11", f"{b[0]:.4f}", "21", f"{b[1]:.4f}"]
    for x, y in holes:
        out += ["0", "CIRCLE", "8", "CUT", "10", f"{x:.4f}", "20", f"{y:.4f}", "40", f"{ACCESS_D / 2:.4f}"]
    out += ["0", "ENDSEC", "0", "EOF"]
    with open(path + ".dxf", "w") as f:
        f.write("\n".join(out) + "\n")
    xs = [p[0] for _, a, b in lines for p in (a, b)]
    ys = [p[1] for _, a, b in lines for p in (a, b)]
    x0, y1 = min(xs) - 5, max(ys) + 5
    w, h = max(xs) - min(xs) + 10, max(ys) - min(ys) + 10
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w * 4:.0f}" height="{h * 4:.0f}">', f'<rect width="{w:.1f}" height="{h:.1f}" fill="white"/>']
    for layer, a, b in lines:
        style = 'stroke="#1f4fd8" stroke-width="0.4" stroke-dasharray="2 1.5"' if layer == "FOLD" else 'stroke="black" stroke-width="0.5"'
        svg.append(f'<line x1="{a[0] - x0:.2f}" y1="{y1 - a[1]:.2f}" x2="{b[0] - x0:.2f}" y2="{y1 - b[1]:.2f}" {style}/>')
    for n, (x, y) in enumerate(holes, 1):
        svg.append(f'<circle cx="{x - x0:.2f}" cy="{y1 - y:.2f}" r="{ACCESS_D / 2:.2f}" fill="none" stroke="black" stroke-width="0.5"/>')
        svg.append(f'<text x="{x - x0:.2f}" y="{y1 - y - 10:.2f}" font-family="sans-serif" font-size="5" text-anchor="middle">{n}</text>')
    svg.append("</svg>")
    with open(path + ".svg", "w") as f:
        f.write("\n".join(svg) + "\n")
    return w - 10, h - 10


def instance(studio, body, name, place):
    return {"type": "add_instance", "studio": studio, "body": body, "name": name, "fixed": True, "placement": place}


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_ball_patches.okpart")
    if os.path.exists(path):
        os.remove(path)
    verts, faces, frames = base.dodecahedron()
    pts = cast.outline(verts, faces[0])
    points, cells = seeds()
    edges = borders(points)
    cut = on_piece(edges, cast.drawn_in(pts, cast.GAP))
    print(f"{len(points)} cells, {len(edges)} borders on the ball, {len(cut)} of them cut this piece", flush=True)
    # One mould for twelve: the borders that cut the piece are the same
    # set after a fifth of a turn, so it is fenced alike whichever way
    # round it sits, and a groove at a seam is the neighbour's too.
    c5, s5 = math.cos(2 * math.pi / 5), math.sin(2 * math.pi / 5)
    turn = lambda v: (v[0] * c5 - v[1] * s5, v[0] * s5 + v[1] * c5, v[2])
    same = lambda u, v: dot(sub(u, v), sub(u, v)) < 1e-12
    for a, b in cut:
        ta, tb = turn(a), turn(b)
        assert any((same(ta, c) and same(tb, d)) or (same(ta, d) and same(tb, c)) for c, d in cut), "the grooves are not the same after a fifth of a turn"
    reach = max(R * math.hypot(x, y) / math.sqrt(x * x + y * y + RHO * RHO) for x, y in pts)
    core_edge = base.EDGE * (RHO - CORE_GAP) / RHO
    poly, folds, tabs, seams = flat_pattern(faces, frames, core_edge)
    sheet = write_pattern(os.path.join(OUT, "core_flat"), poly, folds, tabs)
    print(f"the core's flat pattern: {sheet[0]:.0f} x {sheet[1]:.0f} mm, {len(folds)} folds between faces, {len(tabs)} tabs", flush=True)
    # The magnet has to land on steel: clear of the hole, and of the face's edge.
    hole_gap = math.hypot(*MAGNET_AT) - DISC[0] / 2 - ACCESS_D / 2
    assert hole_gap > 1.5, "the magnet overhangs the core's hole"

    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_ball_patches"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Puzzle ball in patches: grooves, a steel core, a dished base"},
                               {"type": "rename_tab", "tab": 1, "name": "piece"},
                               {"type": "add_part_studio", "name": "magnet"},
                               {"type": "add_part_studio", "name": "core"},
                               {"type": "add_part_studio", "name": "base"},
                               {"type": "add_part_studio", "name": "mould"},
                               {"type": "add_part_studio", "name": "number plugs"},
                               {"type": "add_assembly", "name": "ball on its base"},
                               {"type": "add_assembly", "name": "one out"},
                               {"type": "add_assembly", "name": "print piece"},
                               {"type": "add_assembly", "name": "pouring the mould"},
                               {"type": "add_assembly", "name": "casting"},
                               {"type": "add_assembly", "name": "print cap"},
                               {"type": "add_assembly", "name": "print floor"}]})
    volumes = {}

    def made(p):
        r = p.report()
        bad = [(f["name"], f.get("error")) for f in r["features"] if f.get("error")]
        assert not bad, (p.name, bad)
        for b in r["bodies"]:
            lo, hi = b["bounds"]
            volumes[b["name"]] = b["volume"]
            print(f"{p.name}: {b['name']}: x {lo['x']:.2f}..{hi['x']:.2f}, y {lo['y']:.2f}..{hi['y']:.2f}, z {lo['z']:.2f}..{hi['z']:.2f} mm, {b['volume'] / 1000:.2f} cm3", flush=True)
        return r

    p = Part(mcp, 1, "piece")
    piece(p, pts, cut)
    assert len(made(p)["bodies"]) == 1
    p = Part(mcp, 2, "magnet")
    magnet(p)
    made(p)
    p = Part(mcp, 3, "core")
    core(p, verts, faces, frames)
    assert len(made(p)["bodies"]) == 1
    p = Part(mcp, 4, "base")
    mouth = stand(p)
    made(p)
    p = Part(mcp, 5, "mould")
    inner, height, outer = mould(p, reach)
    r = made(p)
    order = [b["name"] for b in r["bodies"]]
    assert sorted(order) == ["mould cap", "mould floor", "mould ring"], order
    p = Part(mcp, 6, "number plugs")
    plugs(p)
    r = made(p)
    assert [b["name"] for b in r["bodies"]] == [f"number plug {n}" for n in range(1, 13)], [b["name"] for b in r["bodies"]]

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    for tab, out in ((7, None), (8, 0)):
        ops = [instance(3, 0, "core", still), instance(4, 0, "base", still)]
        for n, frame in enumerate(frames):
            place = base.placement(frame, cast.LIFT if n == out else 0.0)
            ops += [instance(1, 0, f"piece {n + 1}", place), instance(2, 0, f"magnet {n + 1}", place)]
        apply(mcp, ops, tab)
        r = full(mcp, tab)
        assert not r.get("errors"), r.get("errors")
    down = {"position": {"x": 0.0, "y": 0.0, "z": -RHO}, "rotation": still["rotation"]}
    ring, floor, cap = order.index("mould ring"), order.index("mould floor"), order.index("mould cap")
    apply(mcp, [instance(1, 0, "piece, flat face down", down)], 9)
    apply(mcp, [instance(1, 0, "master", down), instance(5, ring, "ring", still), instance(5, floor, "floor", still)], 10)
    plug_here = {"position": {"x": PLUG_AT[0] - 24.0 * 6, "y": PLUG_AT[1], "z": 0.0}, "rotation": still["rotation"]}
    apply(mcp, [instance(1, 0, "piece 7 as cast", down), instance(5, cap, "cap", still), instance(6, 6, "number plug 7", plug_here)], 11)
    over = {"position": {"x": 0.0, "y": 0.0, "z": CAP_T}, "rotation": still["rotation"]}
    apply(mcp, [instance(5, cap, "cap, back down", over)], 12)
    apply(mcp, [instance(5, floor, "floor", {"position": {"x": 0.0, "y": 0.0, "z": cast.FLOOR_T}, "rotation": still["rotation"]})], 13)
    for tab, name in ((9, "piece"), (12, "mold_cap"), (13, "mold_floor")):
        print(mcp.call("export", {"tab": tab, "format": "stl", "path": os.path.join(OUT, name + ".stl")}))
    print(mcp.call("export", {"tab": 6, "format": "stl", "path": os.path.join(OUT, "number_plugs.stl")}))
    print(mcp.call("export", {"tab": 5, "format": "stl", "body": "mould ring", "path": os.path.join(OUT, "mold_ring.stl")}))

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", 7, "0.5,-0.6,0.45")
    shot("ball_section.png", 7, "0,-1,0.1", section="y:0.5")
    shot("one_out.png", 8, "0.5,-0.6,0.65")
    shot("piece.png", 1, "0.6,-0.6,0.5")
    shot("piece_top.png", 1, "top")
    shot("piece_under.png", 1, "0.5,-0.6,-0.6")
    shot("core.png", 3, "0.5,-0.6,0.45")
    shot("base.png", 4, "0.5,-0.6,0.65")
    shot("casting.png", 11, "0.5,-0.6,-0.5")
    shot("cap.png", 12, "0.4,-0.5,0.75")
    shot("plugs.png", 6, "0.1,-0.5,0.85")
    shot("mold.png", 10, "0.5,-0.6,0.65")
    mcp.close()

    grams = lambda name, material: volumes[name] * material[1] / 1000
    piece_g = grams("puzzle piece", cast.CEMENT)
    numbers = {
        "ball": {"diameter": BALL_D, "outer_radius": R, "pieces": 12, "shell": SHELL, "flat_face_from_centre": RHO, "gap": cast.GAP},
        "piece": {"volume_cm3": volumes["puzzle piece"] / 1000, "grams": piece_g, "grooves": len(cut), "groove": {"width": GROOVE_W, "depth": GROOVE_D},
                  "borders_on_the_ball": len(edges), "cells_on_the_ball": len(points)},
        "magnet": {"disc": [DISC[0], DISC[1]], "seat": list(SEAT), "at": list(MAGNET_AT), "clear_of_the_hole": hole_gap, "count": 12},
        "core": {"sheet": CORE_T, "gap_to_a_piece": CORE_GAP, "edge": core_edge, "face_from_centre": RHO - CORE_GAP, "access_hole": ACCESS_D, "grams": grams("core", cast.STEEL),
                 "fold_degrees": FOLD, "folds": len(folds), "tabs": len(tabs), "tab_depth": TAB, "flat": {"width": sheet[0], "height": sheet[1]}, "seams": seams},
        "base": {"top_radius": BASE_TOP, "foot_radius": BASE_FOOT, "dish_depth": DISH, "dish_radius": R + DISH_FIT, "dish_mouth_radius": mouth, "height": DISH + BASE_UNDER, "grams": grams("base", cast.CEMENT)},
        "mould": {"ring_inside_diameter": 2 * inner, "ring_height": height, "floor_diameter": 2 * outer, "cap_diameter": 2 * (inner - CAP_IN), "cap_thickness": CAP_T,
                  "pegs": {"diameter": KEY[0], "height": KEY[1], "at_degrees": list(KEY_AT), "from_the_middle": reach + cast.MOLD_WALL / 2},
                  "plug": {"diameter": PLUG_D, "at": list(PLUG_AT), "digit_height": DIGIT_H, "digit_depth": DIGIT_UP}, "vents": [list(v) for v in VENTS]},
        "weights": {"pieces": 12 * piece_g, "magnets": 12 * grams("magnet", cast.NEODYMIUM), "ball": 12 * piece_g + 12 * grams("magnet", cast.NEODYMIUM) + grams("core", cast.STEEL)},
        "cells": {"from": "out/patches.json", "regions_on_a_piece": cells["regions_on_a_piece"], "patches_on_the_ball": cells["patches_on_the_ball"]},
    }
    with open(os.path.join(OUT, "puzzle_ball_patches.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"a piece is {piece_g:.0f} g with {len(cut)} grooves; the core {numbers['core']['grams']:.0f} g; the ball {numbers['weights']['ball']:.0f} g on a base of {numbers['base']['grams']:.0f} g")


if __name__ == "__main__":
    main()
