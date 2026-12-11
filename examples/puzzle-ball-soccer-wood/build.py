"""The wood and epoxy puzzle ball as a soccer ball: twelve pentagons
and twenty hexagons, 8.5 inches across, a block of wood in each with
black epoxy round it. Two shapes, so two moulds.

- A truncated icosahedron, as `examples/puzzle-ball-soccer` draws it,
  with plain straight seams: every pentagon is one shape and every
  hexagon another, and each drops in along its own radius. The line
  of maple is the puzzle, so the seams need not be.
- The wood, its socket in the mould, the one pour and the shaping
  afterwards are `examples/puzzle-ball-epoxy`'s. The wood is a plain
  pentagon or hexagon with square edges and rounded corners, WOOD_IN
  inside the piece's wall at its inner face. The walls lean out and
  the wood's edges do not, so the band of epoxy round each block
  widens toward the ball's surface.
- The epoxy is clear and there is a light inside: the core is a clear
  shell, and the bands between the blocks glow.
- All walnut, and one line of maple that goes
  through every piece once and comes back to where it began: in each
  block a strip from the middle of one side to the middle of another,
  square to both, so the line runs on smoothly across every seam. In
  a block where it turns that is an arc of a circle about the point
  where the two sides' lines meet; where it goes straight through, a
  straight strip. The strips stop at the wood's edge, so the line is
  broken by the clear band at every seam. Such a round trip exists
  (the pieces' neighbourhoods are a triangulated ball's, which always
  has one); `line` picks one that needs only three kinds of block.
- A hollow clear core the shape of the ball's inside with the light
  in it, a magnet in each piece's flat face, and the patches ball's
  base, ring, floor and cap at this size. A magnet needs steel to
  hold to: a small steel disc on the core under each one, not drawn.
  Nor are the light, its way in, or the core's making.

- The line has a beginning and an end: a dot of maple in the middle
  of the bottom pentagon, where it starts, and another in the last
  piece, beside it, where it stops; so there is no question which
  way it runs. Each piece also has three digits for its back, the
  digits of pi in the line's order, each three written backwards
  (413, 951, 562, ...).
- Hidden keys (`keys.py`): a round boss on each piece's back with
  one to three lugs, and a hole in each face of the core with notches
  round its rim. A piece seats where all its lugs find notches, which
  is in about four places for a typical piece, but only one whole
  arrangement seats them all, and it can be found by looking at the
  lugs and notches, with no trial.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-soccer-wood/build.py

Millimetres. Each piece is drawn about +z with a corner toward +x and
its flat face down: a pentagon's at RHO[5] from the centre, a
hexagon's at RHO[6], a little nearer.
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.dirname(HERE)
sys.path.insert(0, EXAMPLES)
sys.path.insert(0, HERE)
from okmcp import Mcp, Part, apply, full  # noqa: E402


def load(name, folder):
    spec = importlib.util.spec_from_file_location(name, os.path.join(EXAMPLES, folder, "build.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


import keys  # noqa: E402  (beside this file)

ep = load("epoxy_build", "puzzle-ball-epoxy")             # the wood's outline and the prism; it loads the patches ball's build
soccer = load("soccer_build", "puzzle-ball-soccer")       # the truncated icosahedron
pb, cast, base = ep.pb, ep.cast, ep.base
add, sub, mul, dot, cross, unit = base.add, base.sub, base.mul, base.dot, base.cross, base.unit

OUT = os.path.join(HERE, "out")

BALL_D = 8.5 * 25.4         # the owner's jigsaw ball is this size: 215.9
R = BALL_D / 2
SHELL = 20.0                # through a pentagon's middle; a hexagon's is thicker
EDGE = (R - SHELL) / soccer.PENTAGON                      # the core's edge
RHO = {5: EDGE * soccer.PENTAGON, 6: EDGE * soccer.HEXAGON}
KIND = {5: "pentagon", 6: "hexagon"}
LOBE = 0.0                  # no S: the seams are straight
GAP = 0.15                  # each outline drawn in by this at the flat face
STEPS = 1                   # straight pieces to an edge
WOOD_T = 15.9               # five eighths, or three quarter planed down: the ball falls away 10 mm across a hexagon and the wood's far edge still wants epoxy round it, while a pentagon has only so much behind it before the magnet's seat
PROUD = 2.0                 # the block's flat end over the top of the ball, in the socket
WOOD_IN = 1.5               # epoxy between the wood and the piece's wall at the wood's inner face
SOCKET_FIT = 0.15
WOODS = {5: ("black walnut", 0.61, "#4a3324"), 6: ("black walnut", 0.61, "#4a3324")}
LINE = ("hard maple", 0.70, "#e3c9a0")
LINE_W = 6.0                # the strip's width: a quarter inch, near enough
DOT = 14.0                  # the dot of maple where the line starts and where it ends
PI = "314159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211"     # 96 digits: three a piece
BENDS = {(5, 1), (6, 2), (6, 3)}                          # the kinds of block the line may use: (sides, how many sides round from where it comes in to where it leaves)
EPOXY = ("casting epoxy, clear", 1.1)
CORNER = 6.0                # the radius on the wood's corners
ARC = 8                     # straight pieces to a rounded corner
CORE = ("clear PETG", 1.27)
CORE_T = 2.0                # the core's wall
BOSS = (24.0, 4.0)          # the key's boss on a piece's back: across, and how far it stands into the core
LUG = (3.0, 3.5)            # a lug: how far it stands out of the boss, and its width
KEY_FIT = 0.3               # the hole and its notches are this much larger all round
pb.MAGNET_AT = (20.5, 0.0)  # the magnet moves out toward a corner, clear of the boss and its lugs
TOP = R + 4.0               # the wedge is lofted to this height before the sphere trims it
LIFT = 50.0


def ball():
    """The truncated icosahedron with each face's frame turned so that
    its first corner is toward +x: one drawing then serves every face
    of its kind."""
    soccer.EDGE = EDGE
    verts, faces, frames, rho = soccer.truncated_icosahedron()
    turned = []
    for f, (_, _, n), r in zip(faces, frames, rho):
        u = unit(sub(verts[f[0]], mul(n, r)))
        turned.append((u, cross(n, u), n))
    return verts, faces, turned, rho


def neighbours(faces):
    """For each face, the face across each of its sides: side i runs
    from corner i to corner i + 1."""
    return [[next(j for j, g in enumerate(faces) if g is not f and {f[i], f[(i + 1) % len(f)]} <= set(g)) for i in range(len(f))] for f in faces]


def line(faces):
    """A round trip through every face once that turns, in each face,
    only in the ways BENDS allows: the first one a search in the
    faces' own order finds. Returns the faces in order and, for each
    face, the side the line comes in by and the side it leaves by."""
    across = neighbours(faces)

    def bend(f, a, c):
        d = abs(across[f].index(a) - across[f].index(c))
        return (len(faces[f]), min(d, len(faces[f]) - d))
    path, seen = [0], {0}

    def go():
        if len(path) == len(faces):
            return path[0] in across[path[-1]] and bend(path[-1], path[-2], path[0]) in BENDS and bend(path[0], path[-1], path[1]) in BENDS
        for j in across[path[-1]]:
            if j in seen or (len(path) >= 2 and bend(path[-1], path[-2], j) not in BENDS):
                continue
            path.append(j)
            seen.add(j)
            if go():
                return True
            path.pop()
            seen.discard(j)
        return False
    assert go(), "no round trip with these bends"
    sides = [None] * len(faces)
    for i, f in enumerate(path):
        sides[f] = (across[f].index(path[i - 1]), across[f].index(path[(i + 1) % len(path)]))
    return path, sides, across


def outline(verts, face, frame, rho):
    """`puzzle-ball`'s outline for a face of any number of sides, in
    the face's own frame on the plane z = rho."""
    u, w, n = frame
    pts = []
    for i in range(len(face)):
        a, b = verts[face[i]], verts[face[(i + 1) % len(face)]]
        mid = mul(add(a, b), 0.5)
        e = unit(sub(b, a))
        out = cross(e, unit(mid))
        length = math.dist(a, b)
        for k in range(STEPS):
            t = k / STEPS - 0.5
            p = add(add(mid, mul(e, t * length)), mul(out, -LOBE * base.lobe(2 * math.pi * t)))
            x, y, z = dot(p, u), dot(p, w), dot(p, n)
            pts.append((x * rho / z, y * rho / z))
    return cast.drawn_in(pts, GAP)


def draft(pts, rho):
    least = 90.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n = unit(cross(sub((b[0], b[1], rho), (a[0], a[1], rho)), (a[0], a[1], rho)))
        least = min(least, math.degrees(math.asin(-n[2])))
    return least


def block(pts, rho, inset, z):
    """The piece's section at the height z drawn in by `inset`, its
    corners rounded to CORNER: the wood's outline, anticlockwise."""
    ring = cast.drawn_in([(x * z / rho, y * z / rho) for x, y in pts], inset)
    n = len(ring)
    t = CORNER * math.tan(math.pi / n)                    # from a corner back along each side to where the round begins
    out = []
    for i, c in enumerate(ring):
        a, b = ring[i - 1], ring[(i + 1) % n]
        to_a, to_b = [(q[0] - c[0], q[1] - c[1]) for q in (a, b)]
        la, lb = math.hypot(*to_a), math.hypot(*to_b)
        start = (c[0] + to_a[0] * t / la, c[1] + to_a[1] * t / la)
        end = (c[0] + to_b[0] * t / lb, c[1] + to_b[1] * t / lb)
        inward = math.hypot(*c)
        o = (c[0] - c[0] / inward * CORNER / math.cos(math.pi / n), c[1] - c[1] / inward * CORNER / math.cos(math.pi / n))
        a0 = math.atan2(start[1] - o[1], start[0] - o[0])
        sweep = math.remainder(math.atan2(end[1] - o[1], end[0] - o[0]) - a0, 2 * math.pi)
        out += [(o[0] + CORNER * math.cos(a0 + sweep * k / ARC), o[1] + CORNER * math.sin(a0 + sweep * k / ARC)) for k in range(ARC + 1)]
    return out


def wedge(p, pts, rho, name):
    lower = p.sketch("top", rho, "outline on the flat face")
    p.polygon(lower, pts)
    upper = p.sketch("top", TOP, "outline above the ball")
    p.polygon(upper, [(x * TOP / rho, y * TOP / rho) for x, y in pts])
    return p.feature({"type": "add_loft", "sketch": lower, "sketch_b": upper, "op": "new", "name": name})


def under_the_sphere(p, f, name):
    cast.ball(p, R, "new", name + "'s sphere")
    sphere = next(x["id"] for x in reversed(p.report()["features"]) if x["name"] == name + "'s sphere")
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [f], "tools": [sphere], "name": name + " under the sphere"})


def piece(p, pts, rho, z0, z1, wood):
    """Two bodies, as finished: the black epoxy, and the wood shaped
    down to the sphere."""
    f = wedge(p, pts, rho, "wedge")
    cast.ball(p, R, "intersect", "dome")
    at = (pb.MAGNET_AT[0], pb.MAGNET_AT[1], rho)
    tool = p.feature({**pb.cylinder(at, (0.0, 0.0, -1.0), pb.SEAT[0], pb.SEAT[1], proud=1.0), "name": "magnet seat's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "magnet seat"})
    tool = p.feature({**ep.prism(block(pts, rho, WOOD_IN, z0), z0, z1 + 1.0), "name": "window's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "window"})
    cast.part_is(p, f, "epoxy body", EPOXY)
    w = p.feature({**ep.prism(block(pts, rho, WOOD_IN, z0), z0, z1), "name": "wood"})
    under_the_sphere(p, w, "wood")
    cast.part_is(p, w, "wood", wood[:2])
    at = (pb.MAGNET_AT[0], pb.MAGNET_AT[1], rho + pb.SEAT[1] - pb.DISC[1])
    m = p.feature({**pb.cylinder(at, (0.0, 0.0, 1.0), pb.DISC[0], 0.0, proud=pb.DISC[1]), "name": "magnet"})
    cast.part_is(p, m, "magnet", cast.NEODYMIUM)


def master(p, pts, rho, z0, z1):
    """What is printed for a mould: the piece's whole shape and the
    socket's boss on its dome, two bodies that overlap and print as
    one."""
    f = wedge(p, pts, rho, "wedge")
    cast.ball(p, R, "intersect", "dome")
    cast.part_is(p, f, "master", cast.PLA)
    b = p.feature({**ep.prism(block(pts, rho, WOOD_IN + SOCKET_FIT, z0), z0, z1), "name": "boss"})
    cast.part_is(p, b, "socket's boss", cast.PLA)


def rim(sides, slots, across, out, width, grow=0.0):
    """A circle `across` with a square-sided bump at each of `slots`
    (places round it, keys.SLOTS[sides] to the turn, the first toward
    +x), standing `out` and `width` wide; all of it `grow` larger.
    Anticlockwise, every point seen from the middle."""
    r0, r1, half = across / 2 + grow, across / 2 + out + grow, width / 2 + grow
    n = keys.SLOTS[sides]
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        if k in slots:
            for r, side in ((r0, -1), (r1, -1), (r1, 1), (r0, 1)):
                b = a + side * math.asin(half / r)
                pts.append((r * math.cos(b), r * math.sin(b)))
        else:
            pts.append((r0 * math.cos(a), r0 * math.sin(a)))
        b = a + math.pi / n                              # and a point between places, to keep the circle round
        pts.append((r0 * math.cos(b), r0 * math.sin(b)))
    return pts


def keyed(p, sides, lugs, rho, name):
    """A piece's boss and lugs, standing out of its flat face toward
    the ball's middle."""
    f = p.feature({**ep.prism(rim(sides, lugs, BOSS[0], LUG[0], LUG[1]), rho - BOSS[1], rho), "name": name})
    cast.part_is(p, f, name, EPOXY)


def shell(verts, faces, k):
    """The polyhedron, its corners `k` times as far from the centre, as
    a mesh."""
    tris = [[f[0], f[i], f[i + 1]] for f in faces for i in range(1, len(f) - 1)]
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", mul(v, k))) for v in verts], "triangles": tris}


def core(p, verts, faces, frames, notches):
    """A hollow clear truncated icosahedron, its faces CORE_GAP inside
    the pieces' flat faces, with a notched hole through each face."""
    k = (RHO[5] - pb.CORE_GAP) / RHO[5]
    f = p.feature({**shell(verts, faces, k), "name": "outside"})
    tool = p.feature({**shell(verts, faces, k - CORE_T / RHO[5]), "name": "inside"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "hollow"})
    for n, (face, (u, w, axis)) in enumerate(zip(faces, frames)):
        sides = len(face)
        tool = ep.prism(rim(sides, notches[n], BOSS[0], LUG[0], LUG[1], KEY_FIT), RHO[sides] - pb.CORE_GAP - CORE_T - 3.0, RHO[sides] + 1.0)
        tool["vertices"] = [dict(zip("xyz", add(add(mul(u, v["x"]), mul(w, v["y"])), mul(axis, v["z"])))) for v in tool["vertices"]]
        t = p.feature({**tool, "name": f"hole {n + 1}'s tool"})
        p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [t], "name": f"hole {n + 1}"})
    cast.part_is(p, f, "core", CORE)


def stand(p):
    """The patches ball's base at this ball's size."""
    k = R / pb.R
    kept = {name: getattr(pb, name) for name in ("R", "DISH", "BASE_TOP", "BASE_FOOT", "BASE_UNDER")}
    for name, v in kept.items():
        setattr(pb, name, v * k)
    try:
        mouth = pb.stand(p)
    finally:
        for name, v in kept.items():
            setattr(pb, name, v)
    cast.part_is(p, next(x["id"] for x in p.report()["features"] if x["name"] == "base"), "base", EPOXY)
    return mouth


def mould(p, pts, rho):
    """The patches ball's ring, floor and cap round this piece."""
    reach = max(R * math.hypot(x, y) / math.sqrt(x * x + y * y + rho * rho) for x, y in pts)
    kept, pb.SHELL = pb.SHELL, R - rho
    try:
        inner, height, outer = pb.mould(p, reach)
    finally:
        pb.SHELL = kept
    return inner, height, outer


def write_dxf(path, shape):
    rows = ["0", "SECTION", "2", "ENTITIES"]
    flat = [(round(x, 4), round(y, 4)) for x, y in shape]
    for a, b in zip(flat, flat[1:] + flat[:1]):
        rows += ["0", "LINE", "8", "CUT", "10", f"{a[0]:.4f}", "20", f"{a[1]:.4f}", "11", f"{b[0]:.4f}", "21", f"{b[1]:.4f}"]
    with open(path, "w") as f:
        f.write("\n".join(rows + ["0", "ENDSEC", "0", "EOF"]) + "\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_ball_soccer_wood.okpart")
    if os.path.exists(path):
        os.remove(path)
    verts, faces, frames, rho = ball()
    assert all(abs(r - RHO[len(f)]) < 1e-9 for f, r in zip(faces, rho))
    z1 = R + PROUD
    z0 = z1 - WOOD_T
    order, ways, beside = line(faces)
    for f, frame in enumerate(frames):                    # side i's middle is at (i + 1/2) of a turn's n-th from the first corner, in the piece's own frame
        for i, g in enumerate(beside[f]):
            a = math.atan2(dot(frames[g][2], frame[1]), dot(frames[g][2], frame[0]))
            assert abs(math.remainder(a - 2 * math.pi * (i + 0.5) / len(faces[f]), 2 * math.pi)) < 1e-9
    # The keys: the pentagons are faces 1 to 12 and the hexagons 13 to 32, each kind designed by itself.
    lugs, notches, seatings = [None] * 32, [None] * 32, [None] * 32
    for sides in (5, 6):
        own = [i for i, f in enumerate(faces) if len(f) == sides]
        ls, ns = keys.design(sides, len(own))
        seats = keys.fits([frozenset(x) for x in ls], [frozenset(x) for x in ns], sides)
        assert keys.arrangements(seats, len(own)) == 1
        thought = keys.think(seats, len(own))
        assert len(thought) == len(own)
        for k, i in enumerate(own):
            lugs[i], notches[i] = ls[k], ns[k]
            seatings[i] = sorted({own[f] + 1 for f, _ in seats[k]})
        print(f"keys, {KIND[sides]}s: a piece seats on {sum(len({f for f, _ in x}) for x in seats) / len(own):.1f} faces on average, {sum(len(x) for x in seats)} seatings counting turns, one arrangement; "
              f"by looking: {' '.join(str(own[q] + 1) for q, _, _ in thought)}", flush=True)
    # The round trip is cut where it would close: the line starts at a dot in the first piece and stops at a dot in the last.
    ways[order[0]] = (None, ways[order[0]][1])
    ways[order[-1]] = (ways[order[-1]][0], None)
    digits = [None] * 32
    for i, f in enumerate(order):
        digits[f] = PI[3 * i:3 * i + 3][::-1]
    assert len(set(digits)) == 32
    blanks = {}
    for f, (a, c) in enumerate(ways):
        if a is None or c is None:
            key = f"{KIND[len(faces[f])]}, {'start' if a is None else 'end'}"
        else:
            d = abs(a - c)
            key = f"{KIND[len(faces[f])]}, {360 * min(d, len(faces[f]) - d) // len(faces[f])} degrees"
        blanks[key] = blanks.get(key, 0) + 1
    print("the line:", " ".join(str(f + 1) for f in order), "and there it stops;", ", ".join(f"{n} x {k}" for k, n in sorted(blanks.items())), flush=True)
    kinds = {}
    for sides in (5, 6):
        n = next(i for i, f in enumerate(faces) if len(f) == sides)
        pts = outline(verts, faces[n], frames[n], RHO[sides])
        for m, f in enumerate(faces):                     # one drawing serves every face of the kind
            if len(f) == sides:
                other = outline(verts, f, frames[m], RHO[sides])
                assert max(math.dist(a, b) for a, b in zip(pts, other)) < 1e-6, (sides, m)
        least = draft(pts, RHO[sides])
        assert least > 5.0, "an S too deep to drop in"
        assert z0 > RHO[sides] + pb.SEAT[1] + 1.0, "the wood into the magnet's seat"
        shape = block(pts, RHO[sides], WOOD_IN, z0)
        wall = [(x * z0 / RHO[sides], y * z0 / RHO[sides]) for x, y in pts]
        clear = min(ep.from_wall(wall, x, y) for x, y in shape)
        far = max(math.hypot(x, y) for x, y in shape)
        near = ep.from_wall(shape, 0.0, 0.0)              # a side's middle from the axis
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1])) / 2
        rim, mid = math.sqrt(R * R - far * far), math.sqrt(R * R - near * near)
        band = []
        for x, y in shape:                                # the clear band at the surface: from the wood's edge on the sphere out to the wall there
            on = math.sqrt(R * R - x * x - y * y)
            band.append(ep.from_wall([(a * on / RHO[sides], b * on / RHO[sides]) for a, b in pts], x, y))
        print(f"{KIND[sides]}: the wood {2 * near:.1f} across its flats, {2 * far:.1f} corner to corner, {area / 100:.1f} cm2, {clear:.2f} from the wall at its inner face; "
              f"in the socket {z1 - mid:.1f} to {z1 - rim:.1f}, in the epoxy {mid - z0:.1f} to {rim - z0:.1f}; the epoxy at the surface {min(band):.1f} to {max(band):.1f} wide a side", flush=True)
        assert rim - z0 > 3.0, "too little of the edge in the epoxy"
        write_dxf(os.path.join(OUT, f"wood_{KIND[sides]}.dxf"), shape)
        kinds[sides] = {"pts": pts, "least": least, "clear": clear, "far": far, "near": near, "area": area,
                        "socket": [z1 - mid, z1 - rim], "held": [mid - z0, rim - z0], "band": [min(band), max(band)]}

    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_ball_soccer_wood"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Puzzle ball, soccer, in wood and black epoxy"},
                               {"type": "rename_tab", "tab": 1, "name": "pentagon"},
                               {"type": "add_part_studio", "name": "hexagon"},
                               {"type": "add_part_studio", "name": "core"},
                               {"type": "add_part_studio", "name": "base"},
                               {"type": "add_part_studio", "name": "pentagon master"},
                               {"type": "add_part_studio", "name": "hexagon master"},
                               {"type": "add_part_studio", "name": "pentagon mould"},
                               {"type": "add_part_studio", "name": "hexagon mould"},
                               {"type": "add_assembly", "name": "ball on its base"},
                               {"type": "add_assembly", "name": "one of each out"},
                               {"type": "add_assembly", "name": "print pentagon master"},
                               {"type": "add_assembly", "name": "print hexagon master"},
                               {"type": "add_part_studio", "name": "keys"}]})
    volumes = {}

    def made(p):
        r = p.report()
        bad = [(f["name"], f.get("error")) for f in r["features"] if f.get("error")]
        assert not bad, (p.name, bad)
        for b in r["bodies"]:
            lo, hi = b["bounds"]
            volumes[(p.name, b["name"])] = b["volume"]
            print(f"{p.name}: {b['name']}: x {lo['x']:.2f}..{hi['x']:.2f}, y {lo['y']:.2f}..{hi['y']:.2f}, z {lo['z']:.2f}..{hi['z']:.2f} mm, {b['volume'] / 1000:.2f} cm3", flush=True)
        return [b["name"] for b in r["bodies"]]

    names = {}
    for tab, sides in ((1, 5), (2, 6)):
        p = Part(mcp, tab, KIND[sides])
        piece(p, kinds[sides]["pts"], RHO[sides], z0, z1, WOODS[sides])
        names[sides] = made(p)
        assert sorted(names[sides]) == ["epoxy body", "magnet", "wood"], names[sides]
    p = Part(mcp, 3, "core")
    core(p, verts, faces, frames, notches)
    made(p)
    p = Part(mcp, 4, "base")
    mouth = stand(p)
    made(p)
    p = Part(mcp, 13, "keys")
    for n, f in enumerate(faces):
        keyed(p, len(f), lugs[n], RHO[len(f)], f"key {n + 1}")
    key_names = made(p)
    moulds = {}
    for tab, sides in ((5, 5), (6, 6)):
        p = Part(mcp, tab, f"{KIND[sides]} master")
        master(p, kinds[sides]["pts"], RHO[sides], z0, z1)
        made(p)
    for tab, sides in ((7, 5), (8, 6)):
        p = Part(mcp, tab, f"{KIND[sides]} mould")
        inner, height, outer = mould(p, kinds[sides]["pts"], RHO[sides])
        moulds[sides] = {"ring_inside_diameter": 2 * inner, "ring_height": height, "floor_diameter": 2 * outer, "bodies": made(p)}

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    top = max(range(32), key=lambda i: frames[i][2][2] + (0.0 if len(faces[i]) == 5 else -9.0))      # the pentagon nearest the top
    second = max((i for i in range(32) if len(faces[i]) == 6), key=lambda i: dot(frames[i][2], unit((0.5, -0.6, 0.6))))
    for tab, out in ((9, ()), (10, (top, second))):
        ops = [pb.instance(3, 0, "core", still), pb.instance(4, 0, "base", still)]
        for n, (f, frame) in enumerate(zip(faces, frames)):
            place = base.placement(frame, LIFT if n in out else 0.0)
            studio = 1 if len(f) == 5 else 2
            ops += [pb.instance(studio, names[len(f)].index(b), f"{b} {n + 1}", place) for b in ("epoxy body", "wood", "magnet")]
            ops.append(pb.instance(13, key_names.index(f"key {n + 1}"), f"key {n + 1}", place))
        apply(mcp, ops, tab)
        r = full(mcp, tab)
        assert not r.get("errors"), r.get("errors")
    for tab, sides in ((11, 5), (12, 6)):
        down = {"position": {"x": 0.0, "y": 0.0, "z": -RHO[sides]}, "rotation": still["rotation"]}
        apply(mcp, [pb.instance(tab - 6, 0, "master, flat face down", down), pb.instance(tab - 6, 1, "boss", down)], tab)
        print(mcp.call("export", {"tab": tab, "format": "stl", "path": os.path.join(OUT, f"master_{KIND[sides]}.stl")}))
    for tab, sides in ((1, 5), (2, 6)):
        for body, name in (("epoxy body", "body"), ("wood", "wood")):
            print(mcp.call("export", {"tab": tab, "format": "stl", "body": body, "path": os.path.join(OUT, f"{KIND[sides]}_{name}.stl")}))
    for tab, sides in ((7, 5), (8, 6)):
        for body, name in (("mould ring", "ring"), ("mould floor", "floor"), ("mould cap", "cap")):
            print(mcp.call("export", {"tab": tab, "format": "stl", "body": body, "path": os.path.join(OUT, f"mold_{KIND[sides]}_{name}.stl")}))

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", 9, "0.5,-0.6,0.45")
    shot("ball_section.png", 9, "0,-1,0.1", section="y:0.5")
    shot("one_out.png", 10, "0.5,-0.6,0.6")
    shot("pentagon_top.png", 1, "top")
    shot("hexagon_top.png", 2, "top")
    shot("hexagon_section.png", 2, "0,-1,0.2", section="y:0.5")
    shot("master_hexagon.png", 6, "0.6,-0.6,0.5")
    shot("core.png", 3, "0.5,-0.6,0.45")
    mcp.close()

    count = {5: 12, 6: 20}
    magnet_g = volumes[("pentagon", "magnet")] * cast.NEODYMIUM[1] / 1000
    core_g = volumes[("core", "core")] * CORE[1] / 1000
    numbers = {
        "ball": {"diameter": BALL_D, "outer_radius": R, "pieces": 32, "shell": SHELL, "gap": GAP, "lobe": LOBE, "edge": EDGE},
        "wood": {"thickness": WOOD_T, "proud": PROUD, "inner_face_from_centre": z0, "flat_end_from_centre": z1, "clear_of_the_wall": WOOD_IN, "socket_fit": SOCKET_FIT, "corner_radius": CORNER},
        "magnet": {"disc": list(pb.DISC), "seat": list(pb.SEAT), "at": list(pb.MAGNET_AT), "count": 32},
        "core": {"wall": CORE_T, "material": CORE[0], "density": CORE[1], "grams": core_g, "gap": pb.CORE_GAP},
        "base": {"grams": volumes[("base", "base")] * EPOXY[1] / 1000, "dish_mouth_radius": mouth},
        "faces": [KIND[len(f)] for f in faces],
        "keys": {"boss": list(BOSS), "lug": list(LUG), "fit": KEY_FIT, "slots": {KIND[k]: v for k, v in keys.SLOTS.items()}, "lugs": lugs, "notches": notches, "seats_on": seatings},
        "neighbours": [[g + 1 for g in row] for row in beside],
        "line": {"arc_radius": {key: kinds[5 if key.startswith("pentagon") else 6]["near"] * math.tan(math.radians(int(key.split(", ")[1].split()[0]) / 2)) for key in blanks if "degrees" in key and "180" not in key},
                 "dot": DOT, "digits": digits,
                 "wood": LINE[0], "colour": LINE[2], "width": LINE_W, "order": [f + 1 for f in order], "sides": [list(w) for w in ways], "blanks": blanks},
    }
    ball_g = core_g + 32 * magnet_g
    epoxy_ml = 0.0
    for sides in (5, 6):
        k, name = kinds[sides], KIND[sides]
        body, wood = volumes[(name, "epoxy body")], volumes[(name, "wood")]
        grams = body * EPOXY[1] / 1000 + wood * WOODS[sides][1] / 1000
        ball_g += count[sides] * (grams)
        epoxy_ml += count[sides] * body / 1000
        numbers[name] = {"count": count[sides], "flat_face_from_centre": RHO[sides], "least_draft_deg": k["least"],
                         "wood": {"name": WOODS[sides][0], "colour": WOODS[sides][2], "side_middle_from_axis": k["near"], "across_flats": 2 * k["near"], "corner_to_corner": 2 * k["far"], "clear_of_the_wall": k["clear"], "area_cm2": k["area"] / 100,
                                  "in_the_socket": k["socket"], "in_the_epoxy": k["held"], "volume_cm3": wood / 1000},
                         "epoxy_at_the_surface": k["band"], "epoxy_cm3": body / 1000, "grams": grams, "mould": moulds[sides]}
    numbers["weights"] = {"ball": ball_g, "core": core_g}
    numbers["epoxy_ml"] = epoxy_ml
    with open(os.path.join(OUT, "puzzle_ball_soccer_wood.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"pentagon {numbers['pentagon']['grams']:.0f} g, hexagon {numbers['hexagon']['grams']:.0f} g; the ball {ball_g:.0f} g with a {core_g:.0f} g core; epoxy {epoxy_ml:.0f} ml")


if __name__ == "__main__":
    main()
