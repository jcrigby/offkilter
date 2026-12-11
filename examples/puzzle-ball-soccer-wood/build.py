"""The wood and epoxy puzzle ball as a soccer ball: twelve pentagons
and twenty hexagons, 8.5 inches across, a block of wood in each with
black epoxy round it. Two shapes, so two moulds.

- A truncated icosahedron, as `examples/puzzle-ball-soccer` draws it.
  Every one of its ninety edges is the first puzzle ball's S, the same
  from both sides, so every pentagon is one shape and every hexagon
  another, and each drops in along its own radius.
- The wood, its socket in the mould, the one pour and the shaping
  afterwards are `examples/puzzle-ball-epoxy`'s. The wood follows its
  piece's outline WOOD_IN inside the wall at its inner face: narrower
  than on that ball, and on a ball this size the walls lean less, so
  the black line between two woods is about half as wide for pieces
  half as big again.
- Pentagons walnut, hexagons maple, the epoxy black.
- A hollow steel core the shape of the ball's inside, a magnet in each
  piece's flat face, and the patches ball's base, ring, floor and cap
  at this size. The core's flat pattern is not drawn.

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
from okmcp import Mcp, Part, apply, full  # noqa: E402


def load(name, folder):
    spec = importlib.util.spec_from_file_location(name, os.path.join(EXAMPLES, folder, "build.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
LOBE = 4.5                  # the S, out of the straight edge at its peaks, in the plane through the edge's middle
GAP = 0.15                  # each outline drawn in by this at the flat face
STEPS = 40                  # straight pieces to an edge's S
WOOD_T = 15.9               # five eighths, or three quarter planed down: the ball falls away 10 mm across a hexagon and the wood's far edge still wants epoxy round it, while a pentagon has only so much behind it before the magnet's seat
PROUD = 2.0                 # the block's flat end over the top of the ball, in the socket
WOOD_IN = 1.5               # epoxy between the wood and the piece's wall at the wood's inner face
SOCKET_FIT = 0.15
WOODS = {5: ("black walnut", 0.61, "#4a3324"), 6: ("hard maple", 0.70, "#e3c9a0")}
EPOXY = ("casting epoxy, black", 1.1)
CORE_T = 1.0                # the core's sheet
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


def piece(p, pts, rho, shape, z0, z1, wood):
    """Two bodies, as finished: the black epoxy, and the wood shaped
    down to the sphere."""
    f = wedge(p, pts, rho, "wedge")
    cast.ball(p, R, "intersect", "dome")
    at = (pb.MAGNET_AT[0], pb.MAGNET_AT[1], rho)
    tool = p.feature({**pb.cylinder(at, (0.0, 0.0, -1.0), pb.SEAT[0], pb.SEAT[1], proud=1.0), "name": "magnet seat's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "magnet seat"})
    tool = p.feature({**ep.prism(shape, z0, z1 + 1.0), "name": "window's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "window"})
    cast.part_is(p, f, "epoxy body", EPOXY)
    w = p.feature({**ep.prism(shape, z0, z1), "name": "wood"})
    under_the_sphere(p, w, "wood")
    cast.part_is(p, w, "wood", wood[:2])
    at = (pb.MAGNET_AT[0], pb.MAGNET_AT[1], rho + pb.SEAT[1] - pb.DISC[1])
    m = p.feature({**pb.cylinder(at, (0.0, 0.0, 1.0), pb.DISC[0], 0.0, proud=pb.DISC[1]), "name": "magnet"})
    cast.part_is(p, m, "magnet", cast.NEODYMIUM)


def master(p, pts, rho, boss, z0, z1):
    """What is printed for a mould: the piece's whole shape and the
    socket's boss on its dome, two bodies that overlap and print as
    one."""
    f = wedge(p, pts, rho, "wedge")
    cast.ball(p, R, "intersect", "dome")
    cast.part_is(p, f, "master", cast.PLA)
    b = p.feature({**ep.prism(boss, z0, z1), "name": "boss"})
    cast.part_is(p, b, "socket's boss", cast.PLA)


def shell(verts, faces, k):
    """The polyhedron, its corners `k` times as far from the centre, as
    a mesh."""
    tris = [[f[0], f[i], f[i + 1]] for f in faces for i in range(1, len(f) - 1)]
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", mul(v, k))) for v in verts], "triangles": tris}


def core(p, verts, faces):
    """A hollow steel truncated icosahedron, its faces CORE_GAP inside
    the pieces' flat faces."""
    k = (RHO[5] - pb.CORE_GAP) / RHO[5]
    f = p.feature({**shell(verts, faces, k), "name": "outside"})
    tool = p.feature({**shell(verts, faces, k - CORE_T / RHO[5]), "name": "inside"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "hollow"})
    cast.part_is(p, f, "core", cast.STEEL)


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
        shape, wall = ep.wood_outline(pts, z0, WOOD_IN, RHO[sides])
        boss, _ = ep.wood_outline(pts, z0, WOOD_IN + SOCKET_FIT, RHO[sides])
        clear = min(ep.from_wall(wall, x, y) for x, y in shape)
        far, near = max(math.hypot(x, y) for x, y in shape), min(math.hypot(x, y) for x, y in shape)
        across = max(math.dist(a, b) for a in shape for b in shape)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1])) / 2
        rim, mid = math.sqrt(R * R - far * far), math.sqrt(R * R - near * near)
        # The black line: from the wood's edge out to the piece's wall, along the sphere, at each point of the wood's outline.
        band = []
        for x, y in shape:
            on = math.sqrt(R * R - x * x - y * y)         # the wood's edge on the sphere
            band.append(ep.from_wall([(a * on / z0, b * on / z0) for a, b in wall], x, y))
        print(f"{KIND[sides]}: walls lean back {least:.1f} deg at least; the wood {across:.1f} across, {2 * near:.1f} at the waist, {area / 100:.1f} cm2, {clear:.2f} from the wall inside, "
              f"its tightest hollow {ep.hollows(shape):.1f}; in the socket {z1 - mid:.1f} to {z1 - rim:.1f}, in the epoxy {mid - z0:.1f} to {rim - z0:.1f}; "
              f"the epoxy at the surface {min(band):.1f} to {max(band):.1f} wide a side", flush=True)
        assert rim - z0 > 3.0, "too little of the edge in the epoxy"
        write_dxf(os.path.join(OUT, f"wood_{KIND[sides]}.dxf"), shape)
        kinds[sides] = {"pts": pts, "shape": shape, "boss": boss, "least": least, "clear": clear, "far": far, "near": near, "across": across, "area": area,
                        "socket": [z1 - mid, z1 - rim], "held": [mid - z0, rim - z0], "band": [min(band), max(band)], "hollow": ep.hollows(shape)}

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
                               {"type": "add_assembly", "name": "print hexagon master"}]})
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
        piece(p, kinds[sides]["pts"], RHO[sides], kinds[sides]["shape"], z0, z1, WOODS[sides])
        names[sides] = made(p)
        assert sorted(names[sides]) == ["epoxy body", "magnet", "wood"], names[sides]
    p = Part(mcp, 3, "core")
    core(p, verts, faces)
    made(p)
    p = Part(mcp, 4, "base")
    mouth = stand(p)
    made(p)
    moulds = {}
    for tab, sides in ((5, 5), (6, 6)):
        p = Part(mcp, tab, f"{KIND[sides]} master")
        master(p, kinds[sides]["pts"], RHO[sides], kinds[sides]["boss"], z0, z1)
        made(p)
    for tab, sides in ((7, 5), (8, 6)):
        p = Part(mcp, tab, f"{KIND[sides]} mould")
        inner, height, outer = mould(p, kinds[sides]["pts"], RHO[sides])
        moulds[sides] = {"ring_inside_diameter": 2 * inner, "ring_height": height, "floor_diameter": 2 * outer, "bodies": made(p)}

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    top = max(range(32), key=lambda i: frames[i][2][2] + (0.0 if len(faces[i]) == 5 else -9.0))      # the pentagon nearest the top
    beside = max((i for i in range(32) if len(faces[i]) == 6), key=lambda i: dot(frames[i][2], unit((0.5, -0.6, 0.6))))
    for tab, out in ((9, ()), (10, (top, beside))):
        ops = [pb.instance(3, 0, "core", still), pb.instance(4, 0, "base", still)]
        for n, (f, frame) in enumerate(zip(faces, frames)):
            place = base.placement(frame, LIFT if n in out else 0.0)
            studio = 1 if len(f) == 5 else 2
            ops += [pb.instance(studio, names[len(f)].index(b), f"{b} {n + 1}", place) for b in ("epoxy body", "wood", "magnet")]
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
    mcp.close()

    count = {5: 12, 6: 20}
    magnet_g = volumes[("pentagon", "magnet")] * cast.NEODYMIUM[1] / 1000
    core_g = volumes[("core", "core")] * cast.STEEL[1] / 1000
    numbers = {
        "ball": {"diameter": BALL_D, "outer_radius": R, "pieces": 32, "shell": SHELL, "gap": GAP, "lobe": LOBE, "edge": EDGE},
        "wood": {"thickness": WOOD_T, "proud": PROUD, "inner_face_from_centre": z0, "flat_end_from_centre": z1, "clear_of_the_wall": WOOD_IN, "socket_fit": SOCKET_FIT, "bit": ep.BIT, "points": ep.RAYS},
        "magnet": {"disc": list(pb.DISC), "seat": list(pb.SEAT), "at": list(pb.MAGNET_AT), "count": 32},
        "core": {"sheet": CORE_T, "grams": core_g, "gap": pb.CORE_GAP},
        "base": {"grams": volumes[("base", "base")] * EPOXY[1] / 1000, "dish_mouth_radius": mouth},
        "faces": [KIND[len(f)] for f in faces],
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
                         "wood": {"name": WOODS[sides][0], "colour": WOODS[sides][2], "across": k["across"], "farthest_edge": k["far"], "nearest_edge": k["near"], "area_cm2": k["area"] / 100,
                                  "clear_of_the_wall": k["clear"], "tightest_hollow": k["hollow"], "in_the_socket": k["socket"], "in_the_epoxy": k["held"], "volume_cm3": wood / 1000},
                         "epoxy_at_the_surface": k["band"], "epoxy_cm3": body / 1000, "grams": grams, "mould": moulds[sides]}
    numbers["weights"] = {"ball": ball_g, "core": core_g}
    numbers["epoxy_ml"] = epoxy_ml
    with open(os.path.join(OUT, "puzzle_ball_soccer_wood.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"pentagon {numbers['pentagon']['grams']:.0f} g, hexagon {numbers['hexagon']['grams']:.0f} g; the ball {ball_g:.0f} g with a {core_g:.0f} g core; epoxy {epoxy_ml:.0f} ml")


if __name__ == "__main__":
    main()
