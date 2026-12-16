"""A puzzle ball the size of a softball: twelve identical pentagon
pieces, a dodecahedron rounded to a sphere, round a twelve-faced core.
Every edge is an S, a bump on its first half and a dent on its second,
so one piece fits all twelve places and any of five ways round. The
pieces are wedges that drop in along their own radius: the walls lie on
rays through the ball's centre and no tab has a neck, so nothing locks.
A steel pin in each piece's underside goes down a hole in the core to a
magnet, and that is what holds the ball together.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball/build.py       # the document, the STLs, pictures, the sheet, numbers
    cargo test -p ok-render --test puzzle_ball  # what CI runs

Millimetres throughout. Frame: the ball's centre is the origin; the
piece is drawn about +z, its flat underside on the plane z = RHO and a
corner toward +x. Writes `out/puzzle_ball.okpart`, `piece.stl` and
`core.stl` (each as it lies on the printer's bed), the pictures the
README shows, `piece.pdf` and `puzzle_ball.json`.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, apply, full  # noqa: E402

OUT = os.path.join(HERE, "out")

# The ball
R = float(os.environ.get("PUZZLE_BALL_R", 48.5))   # outer radius: a 12 in softball is 97 mm across. The variable is for an example that builds on this one at another size
SHELL = 20.0                # a piece's thickness at its middle; the owner's "maybe 2 centimetres"

# The S on every edge, drawn where the edge touches the core
LOBE = 3.0                  # how far the bump stands out of the straight edge there (4.3 at the ball's surface); a guess to print and feel
GAP = 0.1                   # each piece's outline drawn in by this at the core: 0.2 between neighbours there, 0.3 at the surface; a guess for a printed fit
STEPS = 24                  # straight pieces to an edge's S

# The pin and the magnet, both guesses at parts not yet bought
PIN_D = 6.0                 # a hardened steel dowel pin, 6 x 14 (DIN 6325)
PIN_L = 14.0
PIN_IN_PIECE = 8.0          # of it glued in the piece; the rest goes down the core's hole
PIN_HOLE = 6.1              # its hole in the piece: a glued fit in print or in wood
MAGNET_D = 6.0              # a neodymium disc, 6 x 3
MAGNET_T = 3.0
CORE_HOLE = 6.3             # the core's hole: the magnet glued at the bottom, the pin loose above it

WOOD = ("hard maple", 0.70)
STEEL = ("steel", 7.85)
NEODYMIUM = ("neodymium", 7.5)

# Derived: the regular dodecahedron whose faces the pieces stand on
RHO = R - SHELL                               # the core's inradius: centre to a face
EDGE = RHO / 1.1135163644                     # its edge
CORE_R = 1.4012585384 * EDGE                  # its corners, from the centre
CORE_HOLE_DEPTH = PIN_L - PIN_IN_PIECE + MAGNET_T
TOP = R + 2.0                                 # the wedge is lofted to this height before the sphere trims it
LIFT = 30.0                                   # how far one piece is drawn out in the `one out` picture
PHI = (1 + math.sqrt(5)) / 2


# -- vectors ----------------------------------------------------------------

def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a): return mul(a, 1.0 / math.sqrt(dot(a, a)))


def dodecahedron():
    """The core's 20 corners and 12 faces (corner indices, anticlockwise
    seen from outside), turned so that face 0 looks up +z with its
    first corner toward +x. Each face comes with its frame: the unit
    vector from its middle to its first corner, the one square to that
    in the face, and its normal."""
    raw = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for a in (-1 / PHI, 1 / PHI):
        for b in (-PHI, PHI):
            raw += [(0, a, b), (a, b, 0), (b, 0, a)]
    normals = []
    for a in (-1, 1):
        for b in (-PHI, PHI):
            normals += [unit((0, b, a)), unit((b, a, 0)), unit((a, 0, b))]
    inradius = max(dot(raw[0], n) for n in normals)
    k = RHO / inradius
    faces = []
    for n in normals:
        on = [i for i, v in enumerate(raw) if abs(dot(v, n) - inradius) < 1e-9]
        c = mul(n, inradius)
        u = unit(sub(raw[on[0]], c))
        w = cross(n, u)
        on.sort(key=lambda i: math.atan2(dot(sub(raw[i], c), w), dot(sub(raw[i], c), u)) % (2 * math.pi))
        faces.append(on)
    # Turn the whole solid so face 0's frame is the world's.
    n0 = normals[0]
    u0 = unit(sub(raw[faces[0][0]], mul(n0, inradius)))
    w0 = cross(n0, u0)
    turn = lambda v: (dot(v, u0), dot(v, w0), dot(v, n0))
    verts = [mul(turn(v), k) for v in raw]
    frames = []
    for f in faces:
        n = unit(cross(sub(verts[f[1]], verts[f[0]]), sub(verts[f[2]], verts[f[1]])))
        u = unit(sub(verts[f[0]], mul(n, RHO)))
        frames.append((u, cross(n, u), n))
    return verts, faces, frames


def placement(frame, lift=0.0):
    """The placement (rotation about x, then y, then z, in degrees)
    that carries the piece as drawn, about +z with a corner toward +x,
    onto a face with this frame, `lift` out along the face's normal."""
    u, w, n = frame
    m = [[u[i], w[i], n[i]] for i in range(3)]            # columns are where x, y and z go
    ry = -math.asin(max(-1.0, min(1.0, m[2][0])))
    rx = math.atan2(m[2][1], m[2][2])
    rz = math.atan2(m[1][0], m[0][0])
    # Check: Rz Ry Rx is m again.
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    back = [[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
            [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
            [-sy, cy * sx, cy * cx]]
    assert all(abs(back[i][j] - m[i][j]) < 1e-9 for i in range(3) for j in range(3)), "a face at gimbal lock"
    p = mul(n, lift)
    return {"position": {"x": p[0], "y": p[1], "z": p[2]},
            "rotation": {"x": math.degrees(rx), "y": math.degrees(ry), "z": math.degrees(rz)}}


def lobe(x):
    """The S along an edge, x from -pi to pi: odd about the middle, flat
    at both ends so the corners stay the pentagon's, its peaks (1 and
    -1) a sixth of the edge either side of the middle."""
    return (math.sin(x) + 0.5 * math.sin(2 * x)) / (0.75 * math.sqrt(3))


def outline(verts, face):
    """The piece's outline on the plane z = RHO, anticlockwise: each of
    the top face's edges as an S. The S is drawn in the plane that
    touches the sphere through the edge's middle, where turning the
    ball half round about that middle carries the curve onto itself,
    and then thrown onto the face along rays from the centre; so the
    neighbour's wall, its own edge drawn the same way, is this wall
    exactly. Then the whole outline is drawn in by GAP."""
    pts = []
    for i in range(5):
        a, b = verts[face[i]], verts[face[(i + 1) % 5]]
        mid = mul(add(a, b), 0.5)
        e = unit(sub(b, a))
        out = cross(e, unit(mid))                         # across the edge, away from this face, square to the radius
        length = math.sqrt(dot(sub(b, a), sub(b, a)))
        for k in range(STEPS):
            t = k / STEPS - 0.5
            p = add(add(mid, mul(e, t * length)), mul(out, -LOBE * lobe(2 * math.pi * t)))
            pts.append((p[0] * RHO / p[2], p[1] * RHO / p[2]))
    n = len(pts)
    drawn_in = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        n1 = (p1[1] - p0[1], p0[0] - p1[0])
        n2 = (p2[1] - p1[1], p1[0] - p2[0])
        l1, l2 = math.hypot(*n1), math.hypot(*n2)
        n1, n2 = (n1[0] / l1, n1[1] / l1), (n2[0] / l2, n2[1] / l2)
        k = GAP / (1.0 + n1[0] * n2[0] + n1[1] * n2[1])
        drawn_in.append((p1[0] - k * (n1[0] + n2[0]), p1[1] - k * (n1[1] + n2[1])))
    return drawn_in


def draft(pts):
    """The least angle, in degrees, by which a wall leans back from the
    piece's own axis: over zero everywhere means it lifts straight out."""
    least = 90.0
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        a3, b3 = (a[0], a[1], RHO), (b[0], b[1], RHO)
        n = unit(cross(sub(b3, a3), a3))                  # the wall's outward normal: the wall holds the centre
        least = min(least, math.degrees(math.asin(-n[2])))
    return least


def part_is(p, f, name, material):
    p.apply({"type": "rename_part", "source": f, "name": name},
            {"type": "set_part_material", "source": f, "material": {"name": material[0], "density": material[1]}})


# -- the parts --------------------------------------------------------------

def piece(p, pts):
    """A wedge lofted from the outline on the core's face to the same
    outline, larger, above the ball; the sphere trims its top to a
    dome; the pin's hole goes up from the underside."""
    lower = p.sketch("top", RHO, "outline on the core")
    p.polygon(lower, pts)
    upper = p.sketch("top", TOP, "outline above the ball")
    p.polygon(upper, [(x * TOP / RHO, y * TOP / RHO) for x, y in pts])
    f = p.feature({"type": "add_loft", "sketch": lower, "sketch_b": upper, "op": "new", "name": "wedge"})
    # The sphere, turned about x so its poles are nowhere near the piece.
    ball = p.sketch("front", 0.0, "the ball's half section")
    p.draw(ball, {"type": "add_arc", "center": {"x": 0, "y": 0}, "start": {"x": R, "y": 0}, "end": {"x": -R, "y": 0}})
    p.draw(ball, {"type": "add_line", "a": {"x": -R, "y": 0}, "b": {"x": R, "y": 0}})
    p.feature({"type": "add_revolve", "sketch": ball, "axis": {"type": "x_axis"}, "angle": 360, "op": "intersect", "name": "dome"})
    pin = p.sketch("top", RHO, "pin")
    p.point(pin, (0.0, 0.0))
    p.hole(pin, PIN_HOLE, depth=PIN_IN_PIECE, direction="normal", name="pin's hole")
    part_is(p, f, "puzzle piece", WOOD)


def core(p, verts, faces):
    """The core: the dodecahedron as a mesh, then a hole square into
    the middle of every face, the magnet's seat at its bottom."""
    tris = []
    for f in faces:
        tris += [[f[0], f[i], f[i + 1]] for i in range(1, 4)]
    m = p.feature({"type": "add_mesh", "vertices": [{"x": v[0], "y": v[1], "z": v[2]} for v in verts], "triangles": tris, "name": "core"})
    flats = [f for f in p.report()["bodies"][0]["faces"] if f["surface"] == "plane"]
    assert len(flats) == 12, f"{len(flats)} flat faces on the core"
    for n, face in enumerate(flats, 1):
        s = p.sketch_on(face["reference"], f"face {n}")
        p.point(s, (0.0, 0.0))                            # a face sketch's origin is the centre's foot on the face: its middle
        p.hole(s, CORE_HOLE, depth=CORE_HOLE_DEPTH, name=f"hole {n}")
    part_is(p, m, "core", WOOD)


def pin_and_magnet(p):
    """Both where they sit under the piece as drawn: the pin through
    the piece's underside, the magnet below it at the hole's bottom."""
    for name, d, z0, z1, material in (("pin 6 x 14", PIN_D, RHO - (PIN_L - PIN_IN_PIECE), RHO + PIN_IN_PIECE, STEEL),
                                      ("magnet 6 x 3", MAGNET_D, RHO - CORE_HOLE_DEPTH, RHO - CORE_HOLE_DEPTH + MAGNET_T, NEODYMIUM)):
        s = p.sketch("top", z0, name)
        p.circle(s, (0.0, 0.0), d / 2)
        part_is(p, p.extrude(s, z1 - z0, op="new", name=name), name, material)


def instance(studio, body, name, place):
    return {"type": "add_instance", "studio": studio, "body": body, "name": name, "fixed": True, "placement": place}


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_ball.okpart")
    if os.path.exists(path):
        os.remove(path)
    verts, faces, frames = dodecahedron()
    pts = outline(verts, faces[0])
    least = draft(pts)
    print(f"dodecahedron: inradius {RHO:g}, edge {EDGE:.2f}, corners at {CORE_R:.2f}; walls lean back {least:.1f} deg at least")
    assert least > 10.0, "a wall too near the piece's own axis to lift out"

    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_ball"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Puzzle ball: twelve pieces on a magnet core"},
                               {"type": "rename_tab", "tab": 1, "name": "piece"},
                               {"type": "add_part_studio", "name": "core"},
                               {"type": "add_part_studio", "name": "pin and magnet"},
                               {"type": "add_assembly", "name": "ball"},
                               {"type": "add_assembly", "name": "one out"},
                               {"type": "add_assembly", "name": "print piece"},
                               {"type": "add_assembly", "name": "print core"}]})
    volumes = {}
    for tab, build in ((1, lambda p: piece(p, pts)), (2, lambda p: core(p, verts, faces)), (3, pin_and_magnet)):
        p = Part(mcp, tab, str(tab))
        build(p)
        r = p.report()
        for b in r["bodies"]:
            lo, hi = b["bounds"]
            volumes[b["name"]] = b["volume"]
            print(f"tab {tab}: {b['name']}: x {lo['x']:.2f}..{hi['x']:.2f}, y {lo['y']:.2f}..{hi['y']:.2f}, z {lo['z']:.2f}..{hi['z']:.2f} mm, {b['volume'] / 1000:.2f} cm3")
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    for tab, out in ((4, None), (5, 0)):
        ops = [instance(2, 0, "core", still)]
        for n, frame in enumerate(frames):
            ops.append(instance(1, 0, f"piece {n + 1}", placement(frame, LIFT if n == out else 0.0)))
            ops.append(instance(3, 0, f"pin {n + 1}", placement(frame, LIFT if n == out else 0.0)))
            ops.append(instance(3, 1, f"magnet {n + 1}", placement(frame)))
        apply(mcp, ops, tab)
        r = full(mcp, tab)
        assert not r.get("errors"), r.get("errors")
    # The prints: the piece on its flat underside, dome up, its walls
    # leaning out no more than 32 degrees; the core on a face.
    apply(mcp, [instance(1, 0, "piece, underside down", {"position": {"x": 0.0, "y": 0.0, "z": -RHO}, "rotation": still["rotation"]})], 6)
    apply(mcp, [instance(2, 0, "core, on a face", {"position": {"x": 0.0, "y": 0.0, "z": RHO}, "rotation": still["rotation"]})], 7)
    print(mcp.call("export", {"tab": 6, "format": "stl", "path": os.path.join(OUT, "piece.stl")}))
    print(mcp.call("export", {"tab": 7, "format": "stl", "path": os.path.join(OUT, "core.stl")}))

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", 4, "0.5,-0.6,0.65")
    shot("one_out.png", 5, "0.5,-0.6,0.65")
    shot("section.png", 5, "0,-1,0.1", section="y:0.5")
    shot("piece.png", 1, "0.6,-0.6,0.5")
    shot("piece_top.png", 1, "top")
    shot("piece_under.png", 1, "0.5,-0.6,-0.6")
    shot("core.png", 2, "0.5,-0.6,0.65")
    print(mcp.call("export", {"tab": 1, "format": "pdf", "sheet": "A3", "scale": 1, "hidden": False, "views": ["top", "front", "section", "iso"],
                              "note": f"one of 12; ball R{R:g}, {SHELL:g} thick at the middle; walls on rays through the ball's centre; pin hole {PIN_HOLE:g} x {PIN_IN_PIECE:g} deep in the underside",
                              "path": os.path.join(OUT, "piece.pdf")}))

    core_solid = volumes["core"] + 12 * math.pi * (CORE_HOLE / 2) ** 2 * CORE_HOLE_DEPTH
    numbers = {
        "ball": {"r": R, "shell": SHELL, "rho": RHO, "edge": EDGE, "core_r": CORE_R},
        "edge": {"lobe": LOBE, "gap": GAP, "steps": STEPS, "least_draft_deg": least},
        "pin": {"d": PIN_D, "l": PIN_L, "in_piece": PIN_IN_PIECE, "hole": PIN_HOLE},
        "magnet": {"d": MAGNET_D, "t": MAGNET_T},
        "core": {"hole": CORE_HOLE, "hole_depth": CORE_HOLE_DEPTH, "volume": volumes["core"]},
        "piece": {"volume": volumes["puzzle piece"], "grams": volumes["puzzle piece"] / 1000 * WOOD[1]},
        "filled": 12 * volumes["puzzle piece"] / (4.0 / 3.0 * math.pi * R ** 3 - core_solid),
        "lift": LIFT,
        "placements": [placement(f) for f in frames],
    }
    with open(os.path.join(OUT, "puzzle_ball.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"piece {numbers['piece']['volume'] / 1000:.1f} cm3, {numbers['piece']['grams']:.0f} g in maple; the twelve fill {100 * numbers['filled']:.1f} % of the sphere round the core")
    mcp.close()


if __name__ == "__main__":
    main()
