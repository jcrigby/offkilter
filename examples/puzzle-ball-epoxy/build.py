"""A puzzle ball in wood and epoxy: one curvy block of wood in each of
twelve pieces, the rest of the piece tinted epoxy cast in one pour in
the patches ball's silicone mould, and the wood shaped down to the
ball afterwards.

- The seams are the first puzzle ball's S on every edge
  (`examples/puzzle-ball`), not the cast ball's knob: curvy sides, and
  still a piece that drops in along its own radius.
- The wood is a flat-ended block of five eighths stock, the same in
  every piece, with a curvy outline of its own: the piece's S-curve
  outline drawn in by WOOD_IN at the block's inner face and smoothed
  until a flush-trim bit of BIT across can follow every hollow. One
  template (`out/wood.dxf`) routes all twelve. It touches nothing but
  its socket: every wall and every S is solid epoxy.
- The mould's floor has a socket: the printed master carries a
  boss of the wood's outline, a little smaller than the wood, standing PROUD over
  the top of the ball. The wood is pushed into the socket it leaves in
  the silicone and held by the squeeze; epoxy is poured over its back
  in one go.
- Out of the mould the wood stands proud of the ball, flat-ended. It
  is sanded, or turned on a spindle under a router, down to the
  sphere: the finished piece has wood at its surface and no lens.
- The core, the magnet in the flat face, the base, the mould's ring,
  floor, cap and number plugs are the patches ball's, at its size.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-epoxy/build.py
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, apply, full  # noqa: E402

_spec = importlib.util.spec_from_file_location("patches_build", os.path.join(os.path.dirname(HERE), "puzzle-ball-patches", "build.py"))
pb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pb)                # sets the ball's size (4.5 in) before it loads the others
cast, base = pb.cast, pb.base
add, sub, mul, dot, cross, unit = base.add, base.sub, base.mul, base.dot, base.cross, base.unit

OUT = os.path.join(HERE, "out")
R, RHO, SHELL = cast.R, cast.RHO, cast.SHELL

base.LOBE = 3.0 * R / 48.5  # the S's bump, grown with the ball from the 97 mm one's 3
base.GAP = 0.15             # the cast ball's gap, not the routed one's: silicone and resin both move
base.STEPS = 48

WOOD_T = 15.9               # the block: five eighths, or three quarter stock planed down. Thinner, and the wood's far edge, where the ball has fallen away, has too little epoxy round it
PROUD = 2.0                 # the block's flat end over the top of the ball, in the socket
BIT = 6.35                  # the flush-trim bit the wood is routed with: no hollow in its outline is tighter than this bit, and a little over
RAYS = 240                  # points round the wood's outline
SOCKET_FIT = 0.15           # the master's boss is this much smaller than the wood all round, so the silicone grips
WOOD_IN = 2.5               # epoxy between the wood and the piece's wall, at the least, at the slab's own depth
WOODS = (("hard maple", 0.70, "#e3c9a0"), ("cherry", 0.58, "#b5713f"), ("walnut", 0.61, "#5a3d2a"), ("padauk", 0.75, "#a8401f"))
EPOXY = ("casting epoxy, tinted", 1.1)


def prism(pts, z0, z1):
    """A prism on the polygon `pts` (anticlockwise, every point seen
    from the origin) from z0 up to z1, as a mesh."""
    n = len(pts)
    verts = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts] + [(0.0, 0.0, z0), (0.0, 0.0, z1)]
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [[i, j, j + n], [i, j + n, i + n], [2 * n, j, i], [2 * n + 1, i + n, j + n]]
    return {"type": "add_mesh", "vertices": [dict(zip("xyz", v)) for v in verts], "triangles": tris}


def from_wall(pts, x, y):
    """How far (x, y) is from the nearest side of the polygon."""
    best = 1e9
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return best


def hollows(shape):
    """The tightest hollow in the outline: the least radius of a
    circle through three neighbouring points where the outline turns
    outward."""
    least = 1e9
    for a, b, c in zip(shape[-1:] + shape[:-1], shape, shape[1:] + shape[:1]):
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if cross < -1e-9:
            least = min(least, math.dist(a, b) * math.dist(b, c) * math.dist(a, c) / (2 * abs(cross)))
    return least


def wood_outline(pts, z0, clear, rho=None):
    """The wood's outline: along each of RAYS rays from the piece's
    axis, as far out as stays `clear` from the wall at the block's
    inner face (where the piece is narrowest for it); then smoothed
    round and round until a bit of BIT across can follow every hollow,
    and drawn in until it is `clear` again."""
    k = z0 / (rho or RHO)                                 # `rho` for a piece whose flat face is not this ball's
    wall = [(x * k, y * k) for x, y in pts]
    rays = [(math.cos(2 * math.pi * i / RAYS), math.sin(2 * math.pi * i / RAYS)) for i in range(RAYS)]
    reach = []
    for ux, uy in rays:
        lo, hi = 0.0, 60.0
        for _ in range(30):
            r = (lo + hi) / 2
            lo, hi = (r, hi) if cast.inside(wall, r * ux, r * uy, clear) else (lo, r)
        reach.append(lo)
    shape = lambda rs: [(r * ux, r * uy) for r, (ux, uy) in zip(rs, rays)]
    for _ in range(400):
        if hollows(shape(reach)) > 0.6 * BIT:             # the bit's radius and a fifth over
            break
        reach = [(reach[i - 1] + 2 * reach[i] + reach[(i + 1) % RAYS]) / 4 for i in range(RAYS)]
    least = min(from_wall(wall, x, y) for x, y in shape(reach))
    reach = [r - max(0.0, clear - least) for r in reach]
    return shape(reach), wall


def under_the_sphere(p, f, name):
    cast.ball(p, R, "new", name + "'s sphere")
    sphere = next(x["id"] for x in reversed(p.report()["features"]) if x["name"] == name + "'s sphere")
    p.feature({"type": "add_boolean", "op": "intersect", "targets": [f], "tools": [sphere], "name": name + " under the sphere"})


def piece(p, pts, shape, z0, z1):
    """Two bodies, as finished: the tinted epoxy, and the wood shaped
    down to the sphere."""
    f = cast.wedge(p, pts, "wedge")
    cast.ball(p, R, "intersect", "dome")
    at = (pb.MAGNET_AT[0], pb.MAGNET_AT[1], RHO)
    tool = p.feature({**pb.cylinder(at, (0.0, 0.0, -1.0), pb.SEAT[0], pb.SEAT[1], proud=1.0), "name": "magnet seat's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "magnet seat"})
    tool = p.feature({**prism(shape, z0, z1 + 1.0), "name": "window's tool"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [tool], "name": "window"})
    cast.part_is(p, f, "epoxy body", EPOXY)
    wood = p.feature({**prism(shape, z0, z1), "name": "wood"})
    under_the_sphere(p, wood, "wood")
    cast.part_is(p, wood, "wood", WOODS[0][:2])


def blank(p, shape, z0, z1):
    """The wood as it leaves the mould: flat-ended, proud of the ball."""
    wood = p.feature({**prism(shape, z0, z1), "name": "block"})
    cast.part_is(p, wood, "wood block", WOODS[0][:2])


def master(p, pts, boss, z0, z1):
    """What is printed: the piece's whole shape with the socket's boss
    on its dome, two bodies that overlap and are printed as one."""
    f = cast.wedge(p, pts, "wedge")
    cast.ball(p, R, "intersect", "dome")
    cast.part_is(p, f, "master", cast.PLA)
    b = p.feature({**prism(boss, z0, z1), "name": "boss"})
    cast.part_is(p, b, "socket's boss", cast.PLA)


def silicone(p, pts, boss, z0, z1, inner, height):
    """The mould itself: the ring's fill of silicone with the master
    and its boss taken out, in the piece's own frame (the master's flat
    face at RHO)."""
    w = cast.wedge(p, pts, "master's wedge")
    cast.ball(p, R, "intersect", "master's dome")
    f = p.feature({**pb.cylinder((0.0, 0.0, RHO), (0.0, 0.0, -1.0), 2 * inner, height, sides=96), "name": "block of silicone"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [w], "name": "the master out"})
    b = p.feature({**prism(boss, z0, z1), "name": "boss"})
    p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [b], "name": "socket"})
    cast.part_is(p, f, "silicone mould", ("silicone", 1.1))


def four_woods(faces):
    """A wood for each face so that no two that share an edge match."""
    touch = [[g for g in range(12) if g != f and len(set(faces[f]) & set(faces[g])) == 2] for f in range(12)]
    given = []

    def go(f):
        if f == 12:
            return True
        for w in sorted(range(4), key=lambda w: given.count(w)):      # the least used first, so the four come out three each
            if all(given[g] != w for g in touch[f] if g < f):
                given.append(w)
                if go(f + 1):
                    return True
                given.pop()
        return False
    assert go(0)
    return given


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_ball_epoxy.okpart")
    if os.path.exists(path):
        os.remove(path)
    verts, faces, frames = base.dodecahedron()
    pts = base.outline(verts, faces[0])
    least = base.draft(pts)
    print(f"every wall leans back {least:.1f} deg at least from the piece's own axis", flush=True)
    assert least > 5.0, "an S too deep to drop in"
    z1 = R + PROUD
    z0 = z1 - WOOD_T
    shape, wall = wood_outline(pts, z0, WOOD_IN)
    boss, _ = wood_outline(pts, z0, WOOD_IN + SOCKET_FIT)
    clear = min(from_wall(wall, x, y) for x, y in shape)
    far, near = max(math.hypot(x, y) for x, y in shape), min(math.hypot(x, y) for x, y in shape)
    across = max(math.dist(a, b) for a in shape for b in shape)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1])) / 2
    rim, mid = math.sqrt(R * R - far * far), math.sqrt(R * R - near * near)     # the sphere's height at the wood's farthest and nearest edge
    print(f"the wood: {across:.1f} across at the most, {2 * near:.1f} at the waist, {area / 100:.1f} cm2, {WOOD_T} thick, {clear:.2f} from the wall at the nearest, its tightest hollow {hollows(shape):.1f} in radius; "
          f"in the socket {z1 - mid:.1f} to {z1 - rim:.1f}, in the epoxy {mid - z0:.1f} to {rim - z0:.1f}", flush=True)
    assert rim - z0 > 3.0, "too little of the edge in the epoxy"
    woods = four_woods(faces)
    reach = max(R * math.hypot(x, y) / math.sqrt(x * x + y * y + RHO * RHO) for x, y in pts)
    core_edge = base.EDGE * (RHO - pb.CORE_GAP) / RHO
    poly, folds, tabs, seams = pb.flat_pattern(faces, frames, core_edge)
    sheet = pb.write_pattern(os.path.join(OUT, "core_flat"), poly, folds, tabs)
    # The wood to cut, at 1:1.
    flat = [(round(x, 4), round(y, 4)) for x, y in shape]
    with open(os.path.join(OUT, "wood.dxf"), "w") as f:
        rows = ["0", "SECTION", "2", "ENTITIES"]
        for a, b in zip(flat, flat[1:] + flat[:1]):
            rows += ["0", "LINE", "8", "CUT", "10", f"{a[0]:.4f}", "20", f"{a[1]:.4f}", "11", f"{b[0]:.4f}", "21", f"{b[1]:.4f}"]
        f.write("\n".join(rows + ["0", "ENDSEC", "0", "EOF"]) + "\n")

    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_ball_epoxy"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Puzzle ball in wood and epoxy: a block of wood in every piece"},
                               {"type": "rename_tab", "tab": 1, "name": "piece"},
                               {"type": "add_part_studio", "name": "magnet"},
                               {"type": "add_part_studio", "name": "core"},
                               {"type": "add_part_studio", "name": "base"},
                               {"type": "add_part_studio", "name": "mould"},
                               {"type": "add_part_studio", "name": "number plugs"},
                               {"type": "add_part_studio", "name": "master"},
                               {"type": "add_part_studio", "name": "as cast"},
                               {"type": "add_assembly", "name": "ball on its base"},
                               {"type": "add_assembly", "name": "one out"},
                               {"type": "add_assembly", "name": "print master"},
                               {"type": "add_part_studio", "name": "silicone"},
                               {"type": "add_assembly", "name": "step 1, the mould"},
                               {"type": "add_assembly", "name": "step 2, the wood pushed in"},
                               {"type": "add_assembly", "name": "step 3, the epoxy poured"}]})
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
    piece(p, pts, shape, z0, z1)
    names = [b["name"] for b in made(p)["bodies"]]
    assert sorted(names) == ["epoxy body", "wood"], names
    p = Part(mcp, 2, "magnet")
    pb.magnet(p)
    made(p)
    p = Part(mcp, 3, "core")
    pb.core(p, verts, faces, frames)
    made(p)
    p = Part(mcp, 4, "base")
    mouth = pb.stand(p)
    cast.part_is(p, next(x["id"] for x in p.report()["features"] if x["name"] == "base"), "base", EPOXY)
    made(p)
    p = Part(mcp, 5, "mould")
    inner, height, outer = pb.mould(p, reach)
    order = [b["name"] for b in made(p)["bodies"]]
    p = Part(mcp, 6, "number plugs")
    pb.plugs(p)
    made(p)
    p = Part(mcp, 7, "master")
    master(p, pts, boss, z0, z1)
    made(p)
    p = Part(mcp, 8, "as cast")
    blank(p, shape, z0, z1)
    made(p)
    p = Part(mcp, 12, "silicone")
    silicone(p, pts, boss, z0, z1, inner, height)
    made(p)

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    for tab, out in ((9, None), (10, 0)):
        ops = [pb.instance(3, 0, "core", still), pb.instance(4, 0, "base", still)]
        for n, frame in enumerate(frames):
            place = base.placement(frame, cast.LIFT if n == out else 0.0)
            ops += [pb.instance(1, names.index(b), f"{b} {n + 1}", place) for b in ("epoxy body", "wood")]
            ops.append(pb.instance(2, 0, f"magnet {n + 1}", place))
        apply(mcp, ops, tab)
        r = full(mcp, tab)
        assert not r.get("errors"), r.get("errors")
    down = {"position": {"x": 0.0, "y": 0.0, "z": -RHO}, "rotation": still["rotation"]}
    apply(mcp, [pb.instance(7, 0, "master, flat face down", down), pb.instance(7, 1, "boss", down)], 11)
    print(mcp.call("export", {"tab": 11, "format": "stl", "path": os.path.join(OUT, "master.stl")}))
    for body, name in (("epoxy body", "body"), ("wood", "wood")):
        print(mcp.call("export", {"tab": 1, "format": "stl", "body": body, "path": os.path.join(OUT, f"piece_{name}.stl")}))
    for body, name in (("mould ring", "mold_ring"), ("mould floor", "mold_floor"), ("mould cap", "mold_cap")):
        print(mcp.call("export", {"tab": 5, "format": "stl", "body": body, "path": os.path.join(OUT, name + ".stl")}))
    print(mcp.call("export", {"tab": 6, "format": "stl", "path": os.path.join(OUT, "number_plugs.stl")}))

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", 9, "0.5,-0.6,0.45")
    shot("ball_section.png", 9, "0,-1,0.1", section="y:0.5")
    shot("one_out.png", 10, "0.5,-0.6,0.65")
    shot("piece.png", 1, "0.6,-0.6,0.5")
    shot("piece_top.png", 1, "top")
    shot("piece_section.png", 1, "0,-1,0.2", section="y:0.5")
    shot("master.png", 7, "0.6,-0.6,0.5")
    # The steps, the mould turned over as it is used: its opening up.
    over = {"position": {"x": 0.0, "y": 0.0, "z": RHO + height}, "rotation": {"x": 180.0, "y": 0.0, "z": 0.0}}
    steps = ([pb.instance(12, 0, "silicone mould", over)],
             [pb.instance(8, 0, "wood block", over)],
             [pb.instance(1, names.index("epoxy body"), "epoxy", over)])
    for n in range(3):
        apply(mcp, [i for step in steps[:n + 1] for i in step], 13 + n)
        r = full(mcp, 13 + n)
        assert not r.get("errors"), r.get("errors")
        shot(f"step_{n + 1}.png", 13 + n, "0.3,-1,0.75", section="y:0.5")
        shot(f"step_{n + 1}_whole.png", 13 + n, "0.5,-0.6,0.8")
    mcp.close()

    wood_g = [volumes["wood"] * WOODS[w][1] / 1000 for w in woods]
    body_g = volumes["epoxy body"] * EPOXY[1] / 1000
    core_g = volumes["core"] * cast.STEEL[1] / 1000
    magnet_g = volumes["magnet"] * cast.NEODYMIUM[1] / 1000
    numbers = {
        "ball": {"diameter": 2 * R, "outer_radius": R, "pieces": 12, "shell": SHELL, "flat_face_from_centre": RHO, "gap": base.GAP},
        "seam": {"lobe": base.LOBE, "least_draft_deg": least},
        "wood": {"across": across, "farthest_edge": far, "nearest_edge": near, "area_cm2": area / 100, "points": RAYS, "bit": BIT, "tightest_hollow": hollows(shape), "thickness": WOOD_T, "clear_of_the_wall": clear, "inner_face_from_centre": z0, "flat_end_from_centre": z1, "proud": PROUD, "socket_fit": SOCKET_FIT,
                 "in_the_socket": [z1 - mid, z1 - rim], "in_the_epoxy": [mid - z0, rim - z0], "block_cm3": volumes["wood block"] / 1000,
                 "volume_cm3": volumes["wood"] / 1000, "by_piece": [WOODS[w][0] for w in woods], "colours": {name: colour for name, _, colour in WOODS}},
        "body": {"volume_cm3": volumes["epoxy body"] / 1000},
        "piece": {"grams": body_g + sum(wood_g) / 12, "epoxy_ml": volumes["epoxy body"] / 1000},
        "magnet": {"disc": list(pb.DISC), "seat": list(pb.SEAT), "at": list(pb.MAGNET_AT), "count": 12},
        "core": {"sheet": pb.CORE_T, "edge": core_edge, "face_from_centre": RHO - pb.CORE_GAP, "grams": core_g, "folds": len(folds), "tabs": len(tabs), "flat": {"width": sheet[0], "height": sheet[1]}},
        "base": {"grams": volumes["base"] * EPOXY[1] / 1000, "dish_mouth_radius": mouth},
        "mould": {"ring_inside_diameter": 2 * inner, "ring_height": height, "floor_diameter": 2 * outer, "bodies": order},
        "weights": {"epoxy": 12 * body_g, "wood": sum(wood_g), "ball": 12 * (body_g + magnet_g) + sum(wood_g) + core_g},
        "epoxy_ml": {"tinted": 12 * volumes["epoxy body"] / 1000},
    }
    with open(os.path.join(OUT, "puzzle_ball_epoxy.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(f"a piece is {numbers['piece']['grams']:.0f} g; the ball {numbers['weights']['ball']:.0f} g; epoxy {numbers['epoxy_ml']['tinted']:.0f} ml")


if __name__ == "__main__":
    main()
