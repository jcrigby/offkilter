"""The puzzle ball to cast in cement: `examples/puzzle-ball`'s twelve
identical pieces made hollow, with a round knob and a round dent on
every edge, a disc's seat in the middle of every wall, a ring and a
floor to pour the silicone mould in, and two dotted stencils a piece
that paint a cartoon earth into the mould before the cement goes in:
green dots for land, blue for sea.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-cast/build.py       # the document, the STLs, pictures, numbers
    cargo test -p ok-render --test puzzle_ball_cast  # what CI runs

It writes `out/puzzle_ball_cast.okpart`, `piece.stl` (the master, to
print once), `mold_ring.stl` and `mold_floor.stl`, `stencil_01_land.stl`
to `stencil_12_sea.stl` (none where a piece has no dot of that colour)
and all of those again in `stencils.zip`, the pictures, `earth.svg` (the dots as they
will show on the ball) and `puzzle_ball_cast.json`.

Nothing has been made: every number below is a choice or a guess.
"""
import importlib.util
import json
import math
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, apply, full, new_tab  # noqa: E402

_spec = importlib.util.spec_from_file_location("puzzle_ball", os.path.join(os.path.dirname(HERE), "puzzle-ball", "build.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
add, sub, mul, dot, cross, unit = base.add, base.sub, base.mul, base.dot, base.cross, base.unit

OUT = os.path.join(HERE, "out")

# The ball: the first puzzle ball's, with nothing inside it.
R = base.R                  # 48.5, a softball
SHELL = base.SHELL          # 20: a piece from its flat inside face to the sphere at its middle
RHO = base.RHO              # the flat faces' distance from the centre
EDGE = base.EDGE            # a flat face's edge
TOP = base.TOP

# The seam. Every edge has a knob on its first half and the same shape
# as a dent on its second, so the twelve are one shape and one mould.
GAP = 0.15                  # each outline drawn in by this at the flat face: 0.3 between neighbours there, 0.5 at the surface. A guess for print, silicone, cement and sealer together; cast three and see
KNOB_W = 8.5                # a knob's width along the edge, at the flat face (12.3 at the surface)
KNOB_AT = 7.55              # its middle from the edge's middle: leaves the wall flat for 6.6 between knob and dent, where the disc sits
KNOB_H = 2.9                # how far it stands out there (4.2 at the surface). A half circle would stand out 4.25 here and lock: every wall has to lean back from the piece's own axis, `least` in main
STEPS = 48                  # straight pieces to an edge

# The discs: one seat in the middle of each wall, a magnet in one side
# of a seam and a steel disc in the other.
DISC_D = 6.0                # 6 x 3 neodymium disc, and a 6 x 3 steel disc
DISC_T = 3.0
SEAT = (6.2, 3.3)           # the seat: diameter, and depth, 0.3 more than the disc for glue under it and the disc's face below the wall
DISC_R = 38.5               # the seat's middle from the ball's centre: half way up the wall
DISC_UNDER = 0.15           # the disc's face below the wall, in the model

# The mould: silicone poured over the master, which stands on its flat
# face on the floor inside the ring. The ring stays on as the mould's
# shell.
MOLD_WALL = 10.0            # silicone round the piece's widest and over its top
RING_T = 2.0                # the printed ring's wall
FLOOR_T = 2.0
LIP = (4.0, 3.0)            # the floor's lip round the ring: width and height
FIT = 0.2                   # ring in lip

# The stencils: a thin cap that lies in the mould's bottom, holes
# straight down through it.
STENCIL_T = 1.2
STENCIL_IN = 0.4            # its outline inside the piece's
DOT_D = 2.4                 # a hole
DOT_PITCH = 4.2             # between dots: 5 degrees of the earth on this ball
DOT_EDGE = 1.0              # stencil left between a hole and its edge
NOTCH_D = 4.0               # bitten out of the stencil's first corner, so both of a piece's stencils go in the same way round

CEMENT = ("Rapid Set Cement All, cured", 2.1)   # g/cm3, the maker's figure for the mixed mortar, rounded
PLA = ("PLA", 1.24)
STEEL = ("steel", 7.85)
NEODYMIUM = ("neodymium", 7.5)
LIFT = 30.0

# The earth, 5 degrees a letter, north at the top, 180 W at the left:
# Natural Earth's 1:110m land (public domain), a cell land when most of
# it is.
LAND = """
........................................................................
...................#####...#####........................................
...................#...#########.......#...............##...............
...........####..###.....#######..................#.##########..#.......
#..################..##..####..........####...##########################
...###############...##...##.........##################################.
....#....########....###..............#..#######################...##...
..........###############..........#.###########################........
...........############.............############################........
...........###########.............##.####..##.###############..#.......
...........##########.............##......##################.#..........
.............#######..............#####.#..#################............
..............###..#.............#############.#############............
...............#.................##########.####..#########.............
................##...............##############....##..##...............
.................................############......#....##..............
....................####..........############..........................
....................######............#######...........#.##............
....................#######...........######............#.#....#........
....................#########..........#####....................#.......
.....................#######...........#####..................#.........
......................######..........######.#...............####.......
......................######...........####..#.............#######......
......................####.............####................########.....
......................####..............##.................##..###......
.....................###........................................##......
.....................##.................................................
.....................##.................................................
.....................#..................................................
........................................................................
........................................................................
..............................................##....#############.......
......................##.........#####################################..
.....################.........#######################################...
......##################.############################################...
########################################################################
""".split()
COLOURS = {"land": "#3a9a3a", "sea": "#2f6fd0"}


def knob(x):
    """The seam across an edge, x along it from its middle: a round
    knob out of the piece on the first half, the same as a dent on the
    second, flat between and at the corners. A cosine's one arch: it
    leaves the wall and meets it again with no corner."""
    for side in (-1.0, 1.0):
        t = (x - side * KNOB_AT) / (KNOB_W / 2)
        if abs(t) < 1.0:
            return -side * KNOB_H * (1.0 + math.cos(math.pi * t)) / 2
    return 0.0


def drawn_in(pts, by):
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        n1 = (p1[1] - p0[1], p0[0] - p1[0])
        n2 = (p2[1] - p1[1], p1[0] - p2[0])
        l1, l2 = math.hypot(*n1), math.hypot(*n2)
        n1, n2 = (n1[0] / l1, n1[1] / l1), (n2[0] / l2, n2[1] / l2)
        k = by / (1.0 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((p1[0] - k * (n1[0] + n2[0]), p1[1] - k * (n1[1] + n2[1])))
    return out


def outline(verts, face):
    """The piece's outline on the plane z = RHO, anticlockwise, before
    any gap: each edge drawn in the plane that touches the sphere
    through the edge's middle, where half a turn about that middle
    carries the seam onto itself, and thrown onto the flat face along
    rays from the centre."""
    pts = []
    for i in range(5):
        a, b = verts[face[i]], verts[face[(i + 1) % 5]]
        mid = mul(add(a, b), 0.5)
        e = unit(sub(b, a))
        out = cross(e, unit(mid))
        length = math.sqrt(dot(sub(b, a), sub(b, a)))
        for k in range(STEPS):
            x = (k / STEPS - 0.5) * length
            p = add(add(mid, mul(e, x)), mul(out, knob(x)))
            pts.append((p[0] * RHO / p[2], p[1] * RHO / p[2]))
    return pts


def seats(verts, face):
    """The middle of each wall's seat on the piece's own wall, and the
    wall's normal out of the piece there, for the piece as drawn."""
    made = []
    for i in range(5):
        a, b = verts[face[i]], verts[face[(i + 1) % 5]]
        mid = mul(add(a, b), 0.5)
        n = unit(cross(sub(b, a), mid))
        at = mul(unit(mid), DISC_R)
        back = GAP * math.hypot(n[0], n[1]) * at[2] / RHO   # the outline is drawn in by GAP on the flat face; the wall is that much further back here
        made.append((sub(at, mul(n, back)), n))
    return made


def cylinder(at, n, d, depth, proud=0.0, sides=32):
    """A cylinder as a mesh: from `proud` outside the point `at` along
    `n` to `depth` the other way."""
    u = unit(cross(n, (0.0, 0.0, 1.0)))
    w = cross(n, u)
    verts, tris = [], []
    for end in (proud, -depth):
        c = add(at, mul(n, end))
        verts += [add(c, add(mul(u, d / 2 * math.cos(2 * math.pi * k / sides)), mul(w, d / 2 * math.sin(2 * math.pi * k / sides)))) for k in range(sides)]
    for k in range(sides):
        k2 = (k + 1) % sides
        tris += [[k, sides + k2, k2], [k, sides + k, sides + k2]]
        if 0 < k < sides - 1:
            tris += [[0, k, k2], [sides, sides + k2, sides + k]]
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", v)) for v in verts], "triangles": tris}


def part_is(p, f, name, material):
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": {"name": material[0], "density": material[1]}})


def wedge(p, pts, name):
    """The outline on the flat face lofted to itself, larger, above the
    ball."""
    lower = p.sketch("top", RHO, "outline on the flat face")
    p.polygon(lower, pts)
    upper = p.sketch("top", TOP, "outline above the ball")
    p.polygon(upper, [(x * TOP / RHO, y * TOP / RHO) for x, y in pts])
    return p.feature({"type": "add_loft", "sketch": lower, "sketch_b": upper, "op": "new", "name": name})


def ball(p, r, op, name):
    """A sphere about the origin, turned about x so that its poles are
    nowhere near the piece."""
    s = p.sketch("front", 0.0, name + "'s half section")
    p.draw(s, {"type": "add_arc", "center": {"x": 0, "y": 0}, "start": {"x": r, "y": 0}, "end": {"x": -r, "y": 0}})
    p.draw(s, {"type": "add_line", "a": {"x": -r, "y": 0}, "b": {"x": r, "y": 0}})
    p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "x_axis"}, "angle": 360, "op": op, "name": name})


def piece(p, pts, where):
    f = wedge(p, drawn_in(pts, GAP), "wedge")
    ball(p, R, "intersect", "dome")
    for n, (at, out) in enumerate(where, 1):
        tool = p.feature({**cylinder(at, out, SEAT[0], SEAT[1], proud=1.0), "name": f"seat {n}'s tool"})
        p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": f"seat {n}"})
    part_is(p, f, "puzzle piece", CEMENT)
    return f


def discs(p, where):
    """A magnet and a steel disc in each of the piece's seats, for the
    piece as drawn."""
    for name, material in (("magnet", NEODYMIUM), ("steel disc", STEEL)):
        for n, (at, out) in enumerate(where, 1):
            f = p.feature({**cylinder(sub(at, mul(out, DISC_UNDER)), out, DISC_D, DISC_T), "name": f"{name} {n}"})
            part_is(p, f, f"{name} {n}", material)


def mold(p, reach):
    """The ring the silicone is poured in and the floor it stands on,
    the master's flat face on the plane z = 0."""
    inner = reach + MOLD_WALL
    height = SHELL + MOLD_WALL
    outer = inner + RING_T + FIT + LIP[0]

    def turned(name, profile):                            # a profile in the plane y = 0, x from the axis and y up, turned about the axis
        s = p.sketch("front", 0.0, name)
        p.polygon(s, profile)
        return p.feature({"type": "add_revolve", "sketch": s, "axis": {"type": "y_axis"}, "angle": 360, "op": "new", "name": name})

    ring = turned("ring", [(inner, 0.0), (inner + RING_T, 0.0), (inner + RING_T, height), (inner, height)])
    part_is(p, ring, "mould ring", PLA)
    floor = turned("floor", [(0.0, -FLOOR_T), (outer, -FLOOR_T), (outer, LIP[1]), (outer - LIP[0], LIP[1]), (outer - LIP[0], 0.0), (0.0, 0.0)])
    part_is(p, floor, "mould floor", PLA)
    return inner, height, outer


def stencil(p, pts, dots, corner, name):
    """A cap of the ball's own curve inside the piece's outline, a hole
    straight down through it at every dot, a bite out of one corner."""
    f = wedge(p, drawn_in(pts, GAP + STENCIL_IN), "wedge")
    ball(p, R, "intersect", "outside")
    ball(p, R - STENCIL_T, "remove", "inside")
    s = p.sketch("top", TOP, "dots")
    p.apply(*[{"type": "sketch", "id": s, "op": {"type": "add_point", "pos": {"x": x, "y": y}}} for x, y in dots])
    p.hole(s, DOT_D, depth=TOP - RHO, name="holes")
    s = p.sketch("top", TOP, "corner")
    p.point(s, corner)
    p.hole(s, NOTCH_D, depth=TOP - RHO, name="notch")
    part_is(p, f, name, PLA)
    return f


def inside(pts, x, y, margin):
    """Whether (x, y) is inside the polygon and `margin` from its sides."""
    hit, n = False, len(pts)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - x1 - t * dx, y - y1 - t * dy) < margin:
            return False
    return hit


def earth(frames, pts):
    """The dots: a spiral of evenly spread points over the whole ball,
    each given to the piece whose stencil it falls well inside, in that
    piece's own frame, and called land or sea by the map. North is the
    first piece's middle, Greenwich toward its first corner."""
    count = int(4 * math.pi * R * R / (DOT_PITCH * DOT_PITCH * math.sqrt(3) / 2))
    edge = drawn_in(pts, GAP + STENCIL_IN)
    made = [{"land": [], "sea": []} for _ in frames]
    for k in range(count):
        z = 1 - (2 * k + 1) / count
        turn = k * math.pi * (3 - math.sqrt(5))
        v = (math.sqrt(1 - z * z) * math.cos(turn), math.sqrt(1 - z * z) * math.sin(turn), z)
        row = min(35, int((90 - math.degrees(math.asin(z))) / 5))
        col = int((math.degrees(math.atan2(v[1], v[0])) + 180) / 5) % 72
        what = "land" if LAND[row][col] == "#" else "sea"
        for n, (u, w, axis) in enumerate(frames):
            h = dot(v, axis)
            if h < 0.5:
                continue
            x, y = dot(v, u) * RHO / h, dot(v, w) * RHO / h     # on the flat face, where the outline is drawn
            if inside(edge, x, y, (DOT_D / 2 + DOT_EDGE) * RHO / (R * h)):
                made[n][what].append((dot(v, u) * R, dot(v, w) * R))
                break
    return made, count


def picture(path, frames, dots, pts):
    """The ball from three sides (over the Americas, Africa and east
    Asia, from 15 degrees north) with its dots and seams, as an SVG."""
    size, r = 520, 240
    views = (-90.0, 20.0, 125.0)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(views) * size} {size}" width="{len(views) * size}" height="{size}">',
           f'<rect width="{len(views) * size}" height="{size}" fill="white"/>']
    for side, lon in enumerate(views):
        lon, lat = math.radians(lon), math.radians(15.0)
        ez = (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))    # toward the eye
        ex = (-math.sin(lon), math.cos(lon), 0.0)                                           # east, to the right
        ey = cross(ez, ex)
        cx, cy = size / 2 + side * size, size / 2
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#c9c9c4"/>')
        for (u, w, axis), mine in zip(frames, dots):
            seam = []
            for x, y in pts:
                v = unit(add(add(mul(u, x), mul(w, y)), mul(axis, RHO)))
                seam.append((dot(v, ex), dot(v, ey), dot(v, ez)))
            for a, b in zip(seam, seam[1:] + seam[:1]):
                if a[2] > 0 and b[2] > 0:
                    out.append(f'<line x1="{cx + r * a[0]:.1f}" y1="{cy - r * a[1]:.1f}" x2="{cx + r * b[0]:.1f}" y2="{cy - r * b[1]:.1f}" stroke="#77776f" stroke-width="1"/>')
            for what, colour in COLOURS.items():
                for x, y in mine[what]:
                    v = add(add(mul(u, x), mul(w, y)), mul(axis, math.sqrt(R * R - x * x - y * y)))
                    a = (dot(v, ex) / R, dot(v, ey) / R, dot(v, ez) / R)
                    if a[2] > 0.05:
                        out.append(f'<ellipse cx="{cx + r * a[0]:.1f}" cy="{cy - r * a[1]:.1f}" rx="{r * DOT_D / 2 / R * a[2]:.1f}" ry="{r * DOT_D / 2 / R:.1f}" '
                                   f'transform="rotate({math.degrees(math.atan2(-a[1], a[0])):.0f} {cx + r * a[0]:.1f} {cy - r * a[1]:.1f})" fill="{colour}"/>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


def instance(studio, body, name, place):
    return {"type": "add_instance", "studio": studio, "body": body, "name": name, "fixed": True, "placement": place}


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_ball_cast.okpart")
    if os.path.exists(path):
        os.remove(path)
    verts, faces, frames = base.dodecahedron()
    pts = outline(verts, faces[0])
    least = base.draft(drawn_in(pts, GAP))
    steepest = math.degrees(math.atan(KNOB_H * math.pi / KNOB_W))
    print(f"the knob's sides are {steepest:.0f} deg from the edge at their steepest; every wall leans back {least:.1f} deg at least from the piece's own axis")
    assert least > 8.0, "a knob too steep to drop in: a wall that does not lean back from the piece's own axis"
    where = seats(verts, faces[0])
    reach = max(R * math.hypot(x, y) / math.sqrt(x * x + y * y + RHO * RHO) for x, y in pts)
    dots, spread = earth(frames, pts)
    corner = (verts[faces[0][0]][0] * R / base.CORE_R, verts[faces[0][0]][1] * R / base.CORE_R)
    # Which side of each seam has the magnet: the piece with the lower number.
    facing = []
    for n, f in enumerate(faces):
        facing.append([next(m for m, g in enumerate(faces) if m != n and f[i] in g and f[(i + 1) % 5] in g) for i in range(5)])

    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_ball_cast"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Puzzle ball to cast: twelve alike, a mould and an earth in dots"},
                               {"type": "rename_tab", "tab": 1, "name": "piece"},
                               {"type": "add_part_studio", "name": "magnet and steel"},
                               {"type": "add_part_studio", "name": "mould"},
                               {"type": "add_assembly", "name": "ball"},
                               {"type": "add_assembly", "name": "one out"},
                               {"type": "add_assembly", "name": "print piece"},
                               {"type": "add_assembly", "name": "pouring the mould"}]})
    volumes = {}

    def made(p):
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, (p.name, bad)
        for b in r["bodies"]:
            lo, hi = b["bounds"]
            volumes[b["name"]] = b["volume"]
            print(f"{p.name}: {b['name']}: x {lo['x']:.2f}..{hi['x']:.2f}, y {lo['y']:.2f}..{hi['y']:.2f}, z {lo['z']:.2f}..{hi['z']:.2f} mm, {b['volume'] / 1000:.2f} cm3", flush=True)
        return r

    p = Part(mcp, 1, "piece")
    piece(p, pts, where)
    assert len(made(p)["bodies"]) == 1
    p = Part(mcp, 2, "magnet and steel")
    discs(p, where)
    made(p)
    p = Part(mcp, 3, "mould")
    inner, height, outer = mold(p, reach)
    made(p)
    silicone = math.pi * inner * inner * height - (volumes["puzzle piece"] + 5 * math.pi * (SEAT[0] / 2) ** 2 * SEAT[1])

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    pairs = []
    for tab, out in ((4, None), (5, 0)):
        ops = []
        for n, frame in enumerate(frames):
            place = base.placement(frame, LIFT if n == out else 0.0)
            ops.append(instance(1, 0, f"piece {n + 1}", place))
            for i, m in enumerate(facing[n]):
                magnet = n < m
                ops.append(instance(2, i if magnet else 5 + i, f"{'magnet' if magnet else 'steel'} {n + 1}-{m + 1}", place))
                if tab == 4 and magnet:
                    pairs.append({"magnet": f"magnet {n + 1}-{m + 1}", "steel": f"steel {m + 1}-{n + 1}", "pieces": [n + 1, m + 1]})
        apply(mcp, ops, tab)
        r = full(mcp, tab)
        assert not r.get("errors"), r.get("errors")
    down = {"position": {"x": 0.0, "y": 0.0, "z": -RHO}, "rotation": still["rotation"]}
    apply(mcp, [instance(1, 0, "piece, flat face down", down)], 6)
    apply(mcp, [instance(1, 0, "master", down), instance(3, 0, "ring", still), instance(3, 1, "floor", still)], 7)
    print(mcp.call("export", {"tab": 6, "format": "stl", "path": os.path.join(OUT, "piece.stl")}))

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", 4, "0.5,-0.6,0.65")
    shot("one_out.png", 5, "0.5,-0.6,0.65")
    shot("piece.png", 1, "0.6,-0.6,0.5")
    shot("piece_top.png", 1, "top")
    shot("piece_under.png", 1, "0.5,-0.6,-0.6")
    shot("mold.png", 7, "0.5,-0.6,0.65")
    shot("mold_section.png", 7, "0,-1,0.15", section="y:0.5")

    # The mould's two prints, each a tab of its own to export from.
    for name, body, place in (("mold_ring", 0, still), ("mold_floor", 1, {"position": {"x": 0.0, "y": 0.0, "z": FLOOR_T}, "rotation": still["rotation"]})):
        t = new_tab(mcp, {"type": "add_assembly", "name": "print " + name.replace("_", " ").replace("mold", "mould")})
        apply(mcp, [instance(3, body, name.replace("_", " "), place)], t)
        print(mcp.call("export", {"tab": t, "format": "stl", "path": os.path.join(OUT, name + ".stl")}))

    stencils = []
    for n in range(12):
        row = {"piece": n + 1}
        for what in ("land", "sea"):
            name = f"stencil {n + 1} {what}"
            row[what] = len(dots[n][what])
            if not dots[n][what]:                         # a piece that is all sea has no land stencil
                continue
            t = new_tab(mcp, {"type": "add_part_studio", "name": name})
            p = Part(mcp, t, name)
            stencil(p, pts, dots[n][what], corner, name)
            assert len(made(p)["bodies"]) == 1, name
            p.export(os.path.join(OUT, f"stencil_{n + 1:02d}_{what}.stl"))
            if n == 2:
                p.screenshot(os.path.join(OUT, f"stencil_{what}.png"), view="0.4,-0.5,0.75")
        stencils.append(row)
    picture(os.path.join(OUT, "earth.svg"), frames, dots, drawn_in(pts, GAP))
    # All the stencils in one archive, the same bytes for the same
    # stencils: 25 MB of STL is 10 zipped, and only piece 3's pair is
    # committed loose.
    with zipfile.ZipFile(os.path.join(OUT, "stencils.zip"), "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(f for f in os.listdir(OUT) if f.startswith("stencil_") and f.endswith(".stl")):
            with open(os.path.join(OUT, name), "rb") as f:
                z.writestr(zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0)), f.read(), zipfile.ZIP_DEFLATED, 9)

    placed = sum(len(d["land"]) + len(d["sea"]) for d in dots)
    numbers = {
        "ball": {"r": R, "shell": SHELL, "rho": RHO, "edge": EDGE},
        "seam": {"gap": GAP, "knob_w": KNOB_W, "knob_at": KNOB_AT, "knob_h": KNOB_H, "steepest_deg": steepest, "least_draft_deg": least, "at_surface": R / math.sqrt(RHO * RHO + (EDGE / 2 / math.tan(math.pi / 5)) ** 2)},
        "disc": {"d": DISC_D, "t": DISC_T, "seat": SEAT[0], "seat_depth": SEAT[1], "r": DISC_R, "under": DISC_UNDER},
        "piece": {"volume": volumes["puzzle piece"], "grams": volumes["puzzle piece"] / 1000 * CEMENT[1], "reach": reach},
        "mold": {"inner_r": inner, "height": height, "outer_r": outer, "silicone_ml": silicone / 1000, "wall": MOLD_WALL},
        "stencil": {"t": STENCIL_T, "dot": DOT_D, "pitch": DOT_PITCH, "spread": spread, "placed": placed, "volume": {name: v for name, v in volumes.items() if name.startswith("stencil")}},
        "stencils": stencils,
        "pairs": pairs,
        "lift": LIFT,
        "placements": [base.placement(f) for f in frames],
        "frames": [[list(v) for v in f] for f in frames],
    }
    with open(os.path.join(OUT, "puzzle_ball_cast.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"piece {numbers['piece']['volume'] / 1000:.1f} cm3, {numbers['piece']['grams']:.0f} g in cement, {12 * numbers['piece']['grams']:.0f} g the ball; {silicone / 1000:.0f} ml of silicone for the mould")
    print(f"dots: {placed} of {spread} on the ball's spiral fall inside a stencil; land {sum(s['land'] for s in stencils)}, sea {sum(s['sea'] for s in stencils)}")
    mcp.close()


if __name__ == "__main__":
    main()
