"""The puzzle ball with real jigsaw knobs: the softball-sized
dodecahedron of `examples/puzzle-ball`, hollow, no core. Each of its
thirty edges is straight on the inside and stays a plain wall for the
first eight millimetres out; from there one knob grows out of the wall,
no step anywhere, to a round head at the surface that is wider than its
neck, and between the knob and each corner the seam swells a little to
one side or the other. A knob with a neck locks, so the ball goes
together in one order: each edge's knob belongs to the later of its two
pieces, drops into the earlier one's socket along the later piece's own
radius, and then lies over the earlier piece and keeps it in. The
twelfth piece has five knobs and is the key. Beside every knob there is
a magnet in the flat of the wall, and beside every socket a steel disc
facing it: a magnet only ever meets steel, so none fight, and the shell
holds itself together. Twelve different pieces, each with one home.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-keyed/build.py       # the document, the STLs, pictures, numbers
    cargo test -p ok-render --test puzzle_ball_keyed  # what CI runs

Millimetres throughout. The ball's sizes and the dodecahedron are
`examples/puzzle-ball/build.py`'s; this script takes them from there.
Frame: the ball's centre is the origin, piece 1 at the bottom and piece
12 on top; every piece is drawn in its own studio about +z, its flat
inside face on z = RHO. Writes `out/puzzle_ball_keyed.okpart`,
`piece_01.stl` to `piece_12.stl` (each on its flat face), the pictures
the README shows and `puzzle_ball_keyed.json`.
"""
import importlib.util
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part, apply, full, new_tab  # noqa: E402

_spec = importlib.util.spec_from_file_location("puzzle_ball", os.path.join(os.path.dirname(HERE), "puzzle-ball", "build.py"))
ball = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ball)
R, RHO, EDGE, TOP, LIFT = ball.R, ball.RHO, ball.EDGE, ball.TOP, ball.LIFT
add, sub, mul, dot, cross, unit = ball.add, ball.sub, ball.mul, ball.dot, ball.cross, ball.unit

OUT = os.path.join(HERE, "out")

# The plain walls between knobs
GAP = 0.1                   # each piece's pentagon drawn in by this on the inside, as the plain ball's: 0.2 between neighbours there, 0.3 at the surface

# A knob, drawn in the plane that touches a sphere through its edge's
# middle (33.5 from the centre), where the inside edge is 25.6 long;
# at the ball's surface everything is 1.45 times this. A knob drops in
# along its owner's own axis only if every flank can be seen from the
# point where that axis, drawn from the knob's point in the plain
# wall, comes through this plane: about 3 behind the edge for a knob
# that starts 7 under the surface, 6.4 for one that starts on the
# inside edge. So the flanks are drawn along rays from a point a little
# further back, and spread as they go out; that spread is all the
# undercut there can be, and the higher a knob starts, the more.
KNOB_BACK = 4.6             # that point, behind the edge: the further back, the easier the knob drops in and the less it spreads
KNOB_NECK = 2.5             # sets the flanks' bearing; the neck comes out 6.5 across, 9.4 at the surface
KNOB_D = (6.8, 7.8)         # how far the head stands into the neighbour, from one edge to another: 9.8 to 11.3 at the surface
KNOB_ROUND = 2.4            # the head's roundness: 2 is half an ellipse standing on the neck, higher is squarer (and uglier)
KNOB_COVE = (0.9, 0.16)     # the cove where a flank leaves the edge: its height, and its width as a part of the knob's half-angle
KNOB_SHIFT = 2.0            # a knob sits up to this far either way from its edge's middle, so no two edges are alike
KNOB_LEAN = 0.2             # it leans up to this much of its own half-angle to one side
KNOB_SLANT = 0.2            # and its head is up to this much deeper at one side than the other
SWELL_OUT = (1.4, 2.4)      # between a corner and a knob the seam swells this far out of the knob's owner (2 to 3.5 at the surface): it goes in last, so only it has to clear
SWELL_IN = (0.7, 1.15)      # or this far into it (1 to 1.7): the knob's owner has to drop in past such a swell, and deeper is in its way
SWELL_ROOM = (1.6, 5.4)     # a swell keeps this far from its corner, and its middle this far at least from the knob's
SWELL_HALF = (2.6, 4.2)     # half a swell's length along the edge: no swell where there is less room than the first, none longer than the second
KNOB_STEP = 0.3             # the length of the straight pieces a knob's curve is drawn in (0.43 at the surface)
KNOB_START = 7.0            # how far under the ball's surface a knob starts to grow out of the plain wall (the wall is 15 deep there)
SOCKET_GAP = 0.2            # a socket's outline is its knob's, this much bigger (0.3 at the surface)
SOCKET_DROP = 0.7           # and its point is this far below the knob's, so the gap holds all the way down
SEED = 12                   # which thirty knobs

# The magnets: one in the flat of the wall beside every knob, a steel
# disc facing it beside every socket. A magnet only ever meets steel,
# so no two fight, whichever way round they are glued in. Guesses at
# parts not yet bought.
DISC_D = 6.0                # both discs: a 6 x 3 neodymium magnet, and 3 mm sawn off a 6 mm steel pin
DISC_T = 3.0
DISC_HOLE = (6.1, 3.1)      # their holes, square into the wall: diameter and depth
DISC_R = 38.5               # the discs' middles, from the ball's centre: low in the wall, under where the knobs start
DISC_ALONG = 6.5            # and along the edge from its middle, on the side the knob is not shifted to (7.6 at that radius)
STEEL = ("steel", 7.85)
NEODYMIUM = ("neodymium", 7.5)

R_OUT = R + 8.0             # the knobs are drawn out to this radius; the sphere trims them with the rest
PITCH = 68.0                # the print layout's grid


def assembly_order(frames):
    """The faces in the order their pieces go in: from the bottom up,
    round each ring by azimuth. Piece 1 is the bottom, piece 12 the key
    on top."""
    return sorted(range(12), key=lambda k: (round(frames[k][2][2], 6), math.atan2(frames[k][2][1], frames[k][2][0])))


def edge_knobs(faces):
    """What grows out of each of the thirty edges, keyed by its two
    corners: a knob (where along the edge, how deep, which way its
    head leans), and between the knob and each corner, where there is
    room, a low swell of the seam to one side or the other. Places
    along the edge are measured from its middle, the way the knob's
    owner goes round its own face."""
    rng = random.Random(SEED)
    out = {}
    for f in faces:
        for i in range(5):
            key = frozenset((f[i], f[(i + 1) % 5]))
            if key in out:
                continue
            knob = {"kind": "knob", "shift": rng.uniform(-KNOB_SHIFT, KNOB_SHIFT), "depth": rng.uniform(*KNOB_D),
                    "lean": rng.uniform(-KNOB_LEAN, KNOB_LEAN), "slant": rng.uniform(-KNOB_SLANT, KNOB_SLANT), "owner": 1}
            lobes = [knob]
            for side in (-1.0, 1.0):
                near = knob["shift"] * side + SWELL_ROOM[1]              # from the edge's middle, toward this corner
                far = EDGE / 2 - SWELL_ROOM[0]
                half = min((far - near) / 2 + 1.0, SWELL_HALF[1])        # a swell may run a millimetre in under the knob's cove
                owner = rng.choice((-1, 1))
                depth = rng.uniform(*(SWELL_OUT if owner > 0 else SWELL_IN))
                if half >= SWELL_HALF[0]:
                    lobes.append({"kind": "swell", "shift": side * (far - half), "half": half, "depth": min(depth, 0.6 * half), "owner": owner})
            out[key] = lobes
    return out


def knob_curve(k):
    """The knob's outline in its edge's plane: x along the edge from
    its middle, y into the neighbour. Drawn round the point KNOB_BACK
    behind the edge as a distance for every bearing, so nothing hides
    behind anything seen from there: the edge's own line, a cove up
    out of it, then a bulb that rises along one ray, goes round a head
    that is all curve and comes down along another. The rays spread,
    so the bulb is widest a third of the way up."""
    if k["kind"] == "swell":                              # a low hump, flat into the edge at both ends
        count = max(8, round(2 * k["half"] / KNOB_STEP))
        return [(k["shift"] + k["half"] * (2 * i / count - 1), k["depth"] * math.cos(math.pi * (2 * i / count - 1) / 2) ** 2) for i in range(count + 1)]
    half = math.atan(KNOB_NECK / KNOB_BACK)               # the flanks' bearing either side of the knob's middle
    cove_h, cove_w = KNOB_COVE
    n = 200
    left = [-1.0 - 0.9 * (1.0 - i / (n // 2)) ** 2 for i in range(n // 2)]          # bearings in half-angles, closer together toward the flank
    ss = left + [-math.cos(math.pi * i / n) for i in range(n + 1)] + [-s for s in reversed(left)]
    pts = []
    for s in ss:
        bearing = half * (s + k["lean"])
        inside = max(0.0, 1.0 - abs(s) ** KNOB_ROUND) ** (1.0 / KNOB_ROUND)
        hump = k["depth"] * inside * (1.0 + k["slant"] * s) + cove_h * math.exp(-abs(abs(s) - 1.0) / cove_w)
        r = KNOB_BACK / math.cos(bearing) + hump
        pts.append((k["shift"] + r * math.sin(bearing), r * math.cos(bearing) - KNOB_BACK))
    # The same curve in pieces of one length, so none is too short for
    # the booleans.
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    even, j = [], 0
    count = round(run[-1] / KNOB_STEP)
    for i in range(count + 1):
        at = run[-1] * i / count
        while j + 2 < len(run) and run[j + 1] < at:
            j += 1
        t = (at - run[j]) / (run[j + 1] - run[j])
        even.append((pts[j][0] + t * (pts[j + 1][0] - pts[j][0]), pts[j][1] + t * (pts[j + 1][1] - pts[j][1])))
    return even


def knob_widths(k):
    """The neck's width and the head's, in the edge's plane: the
    narrowest the knob is below a third of its depth, and the widest
    above."""
    pts = knob_curve(k)
    third = k["depth"] / 3
    span = lambda keep: (min(p[0] for p in pts if keep(p) and p[0] > k["shift"]), max(p[0] for p in pts if keep(p)),
                         max(p[0] for p in pts if keep(p) and p[0] < k["shift"]), min(p[0] for p in pts if keep(p)))
    low = span(lambda p: 1.2 < p[1] < third)
    high = span(lambda p: p[1] > third)
    return low[0] - low[2], high[1] - high[3]


def grown(pts, by):
    """The outline moved out by `by`, square to itself."""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty)
        out.append((p[0] - by * ty / ln, p[1] + by * tx / ln))
    return out


def knob_solid(va, vb, k, socket=False):
    """The knob on the edge from corner `va` to corner `vb` of its
    owner's face (anticlockwise seen from outside), as a closed mesh in
    the ball's frame: every straight line from one point in the plain
    wall out through the knob's outline, so the wall is plain below
    that point and the knob at the surface, with no step between. The outline
    is closed a millimetre inside the owner and capped beyond the ball.
    With `socket`, the same a little bigger and from a point a little
    lower: what the neighbour has cut out of it."""
    mid = mul(add(va, vb), 0.5)
    e = unit(sub(vb, va))
    out = cross(e, unit(mid))                             # into the neighbour, square to the radius
    pts = knob_curve(k)
    proud = [i for i, q in enumerate(pts) if q[1] > (0.3 if k["kind"] == "knob" else 0.15)]    # where the outline stands clear of the plain wall
    if socket:
        pts = grown(pts, SOCKET_GAP)
    pts = pts[proud[0]:proud[-1] + 1]
    if socket:                                            # and clear of the step where the knob's outline leaves the wall
        pts = [(pts[0][0] - SOCKET_GAP, pts[0][1])] + pts + [(pts[-1][0] + SOCKET_GAP, pts[-1][1])]
    # Closed a millimetre inside the owner, straight down from where it
    # leaves the wall: nothing of it skims along the wall's own plane.
    pts = [(pts[0][0], -1.0)] + pts + [(pts[-1][0], -1.0)]
    at = lambda x, y: add(add(mid, mul(e, x)), mul(out, y))
    point = mul(unit(at(k["shift"], 0.0)), R - KNOB_START - (SOCKET_DROP if socket else 0.0))    # in the plain wall
    ring = []
    for x, y in pts:
        on_ball = mul(unit(at(x, y)), R)                  # the outline as it shows on the ball's surface
        ray = sub(on_ball, point)
        ring.append(add(on_ball, mul(unit(ray), R_OUT - R)))    # and carried on out along the line from the point
    cap = mul(unit(at(k["shift"], min(1.5, 0.6 * k["depth"]))), R_OUT + 14.0)
    verts = [point, cap] + ring
    tris = []
    n = len(ring)
    for j in range(n):
        a, b = 2 + j, 2 + (j + 1) % n
        tris += [[0, b, a], [1, a, b]]
    volume = sum(dot(verts[t[0]], cross(verts[t[1]], verts[t[2]])) for t in tris) / 6.0
    if volume < 0:
        tris = [[t[0], t[2], t[1]] for t in tris]
    return verts, tris


def knob_draft(verts, tris, axis, owner=True):
    """The least angle, in degrees, by which a knob's or a swell's
    flanks lean back from its owner's axis: over zero and it drops in.
    With `owner` false, the same for the piece it stands into, whose
    wall is the other side of the same surface, along that piece's
    axis."""
    least = 90.0
    for t in tris:
        if t[0] != 0 or min(t[1], t[2]) < 3 or max(t[1], t[2]) > len(verts) - 2:
            continue                                      # only the flanks: not the cap, not the closing inside the owner
        n = unit(cross(sub(verts[t[1]], verts[t[0]]), sub(verts[t[2]], verts[t[0]])))
        lean = -dot(n, axis) if owner else dot(n, axis)
        least = min(least, math.degrees(math.asin(max(-1.0, min(1.0, lean)))))
    return least


def wall(va, vb):
    """A piece's wall on the edge from corner `va` to corner `vb` of its
    own face: the unit normal out of the piece. The wall is the plane
    through the ball's centre and the pentagon's edge as the piece has
    it, drawn in by GAP."""
    return unit(cross(sub(vb, va), mul(add(va, vb), 0.5)))


def disc_seat(va, vb, k, piece_corners):
    """Where a disc sits in a piece's wall on the edge between corners
    `va` and `vb` (either way round; the place is the same for both
    pieces): its outer face's middle, on the piece's own wall, and the
    wall's normal out of the piece. `piece_corners` are the edge's two
    corners as the piece's drawn-in pentagon has them, in the order of
    its own face."""
    mid = mul(add(va, vb), 0.5)
    lo, hi = sorted((va, vb))                             # one direction along the edge for both pieces
    e = unit(sub(hi, lo))
    side = -1.0 if k["shift"] >= 0 else 1.0
    key_e = e if dot(e, sub(k["toward"], mid)) > 0 else mul(e, -1.0)    # the direction the knob's shift is measured in
    nominal = mul(unit(add(mid, mul(key_e, side * DISC_ALONG))), DISC_R)
    n = wall(*piece_corners)
    return sub(nominal, mul(n, dot(n, nominal))), n


def piece(p, frame, edges, corners):
    """One piece in its own frame: the plain wedge on a straight
    pentagon, the plain ball's with flat walls; a disc's hole square into
    each wall; each of its own knobs added and each neighbour's socket
    cut; then the dome. `corners` are its pentagon's, drawn in by GAP,
    in the ball's frame."""
    u, w, n = frame
    local = lambda v: (dot(v, u), dot(v, w), dot(v, n))
    pent = [local(c)[:2] for c in corners]
    # The wedge as a mesh, so that its walls are flat faces a sketch
    # can go on (a loft's are ruled): the pentagon on the inside face,
    # the same pentagon larger above the ball, five walls between.
    ring = [(x, y, RHO) for x, y in pent] + [(x * TOP / RHO, y * TOP / RHO, TOP) for x, y in pent]
    tris = [[0, 2, 1], [0, 3, 2], [0, 4, 3], [5, 6, 7], [5, 7, 8], [5, 8, 9]]
    for i in range(5):
        j = (i + 1) % 5
        tris += [[i, j, j + 5], [i, j + 5, i + 5]]
    f = p.feature({"type": "add_mesh", "vertices": [dict(zip("xyz", v)) for v in ring], "triangles": tris, "name": "wedge"})
    flats = [x for x in p.report()["bodies"][0]["faces"] if x["surface"] == "plane"]
    for name, _, mine, seat, out in edges:
        want = local(out)
        face = max(flats, key=lambda x: x["normal"]["x"] * want[0] + x["normal"]["y"] * want[1] + x["normal"]["z"] * want[2])
        s = p.sketch_on(face["reference"], "disc " + name)
        p.point(s, p.plane_point(s, local(seat)))
        p.hole(s, DISC_HOLE[0], depth=DISC_HOLE[1], name=("magnet's hole, " if mine else "steel's hole, ") + name)
    # The piece's own knobs and swells are joined on first, so that the
    # sphere trims them with the wedge; the room for the neighbours' is
    # cut after it. (Cut before the sphere, a socket can leave a chip
    # of the wedge above the ball as a body of its own.)
    mesh = lambda name, verts, tris: p.feature({"type": "add_mesh", "vertices": [dict(zip("xyz", local(v))) for v in verts], "triangles": tris, "name": name})
    for _, lobes, _, _, _ in edges:
        for name, solid, add_it in lobes:
            if add_it:
                p.feature({"type": "add_boolean", "op": "union", "targets": [f], "tools": [mesh(name, *solid)], "name": "add " + name})
    sphere = p.sketch("front", 0.0, "the ball's half section")
    p.draw(sphere, {"type": "add_arc", "center": {"x": 0, "y": 0}, "start": {"x": R, "y": 0}, "end": {"x": -R, "y": 0}})
    p.draw(sphere, {"type": "add_line", "a": {"x": -R, "y": 0}, "b": {"x": R, "y": 0}})
    p.feature({"type": "add_revolve", "sketch": sphere, "axis": {"type": "x_axis"}, "angle": 360, "op": "intersect", "name": "dome"})
    for _, lobes, _, _, _ in edges:
        for name, solid, add_it in lobes:
            if not add_it:
                p.feature({"type": "add_boolean", "op": "subtract", "targets": [f], "tools": [mesh(name, *solid)], "name": "cut " + name})
    return f


def discs(p):
    """The magnet and the steel disc, each with its outer face on the
    plane z = 0 and its body below."""
    for name, material in (("magnet 6 x 3", NEODYMIUM), ("steel disc 6 x 3", STEEL)):
        s = p.sketch("top", -DISC_T, name)
        p.circle(s, (0.0, 0.0), DISC_D / 2)
        ball.part_is(p, p.extrude(s, DISC_T, op="new", name=name), name, material)


def seated(seat, n, moved=(0.0, 0.0, 0.0)):
    """The placement that puts a disc, drawn with its outer face up on
    z = 0, in its hole: that face just under the wall, looking out
    along the wall's normal `n`."""
    side = unit(cross(n, (0.0, 0.0, 1.0)) if abs(n[2]) < 0.9 else cross(n, (1.0, 0.0, 0.0)))
    place = ball.placement((side, cross(n, side), n))
    at = add(sub(seat, mul(n, (DISC_HOLE[1] - DISC_T) / 2)), moved)
    place["position"] = {"x": at[0], "y": at[1], "z": at[2]}
    return place


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "puzzle_ball_keyed.okpart")
    if os.path.exists(path):
        os.remove(path)
    verts, faces, frames = ball.dodecahedron()
    order = assembly_order(frames)                        # order[n] is the face of piece n + 1
    turn = {face: n for n, face in enumerate(order)}
    knobs = edge_knobs(faces)

    # Each piece's five edges: its own knob where the neighbour went in
    # before it, the neighbour's socket where it goes in after; and a
    # disc's seat in every wall, a magnet's beside a knob and a steel
    # disc's beside a socket.
    inset = 1.0 - GAP / (EDGE / (2 * math.tan(math.pi / 5)))
    plan, least, least_swell, pairs, swells = [], 90.0, 90.0, [], 0
    for n, face in enumerate(order):
        f, edges, own = faces[face], [], 0
        middle = mul(frames[face][2], RHO)
        corners = [add(middle, mul(sub(verts[v], middle), inset)) for v in f]
        for i in range(5):
            a, b = f[i], f[(i + 1) % 5]
            other = next(j for j in range(12) if j != face and a in faces[j] and b in faces[j])
            lobes = knobs[frozenset((a, b))]
            mine = turn[other] < n                        # the knob is this piece's
            later = (a, b) if mine else (b, a)            # the edge, the way the knob's owner goes round
            lobes[0]["toward"] = verts[later[1]]
            name = f"knob into piece {turn[other] + 1}" if mine else f"socket for piece {turn[other] + 1}"
            made = []
            for k in lobes:
                # Each in its own owner's way round: the knob's owner's, or for a
                # swell that is the earlier piece's, the other way with its place mirrored.
                way, kk = (later, k) if k["owner"] > 0 else ((later[1], later[0]), dict(k, shift=-k["shift"]))
                its = mine == (k["owner"] > 0)            # this lobe is this piece's
                solid = knob_solid(verts[way[0]], verts[way[1]], kk, socket=not its)
                what = "knob" if k["kind"] == "knob" else "swell"
                made.append((f"{what} into piece {turn[other] + 1}" if its else f"room for piece {turn[other] + 1}'s {what}", solid, its))
                if its:
                    d = knob_draft(*solid, frames[face][2])
                    if k["kind"] == "knob":
                        least = min(least, d)
                    else:                                 # a swell has to let the later piece drop in: its own, or past the earlier one's
                        least_swell = min(least_swell, d if mine else knob_draft(*solid, frames[other][2], owner=False))
                        swells += 1
            if mine:
                own += 1
                pairs.append({"magnet": f"magnet {n + 1}-{turn[other] + 1}", "steel": f"steel {turn[other] + 1}-{n + 1}", "knob": n + 1, "socket": turn[other] + 1})
            seat, out = disc_seat(verts[a], verts[b], lobes[0], (corners[i], corners[(i + 1) % 5]))
            edges.append((name, made, mine, seat, out))
        plan.append((face, edges, own, corners))
    print(f"knobs: {[own for _, _, own, _ in plan]} by piece; their flanks lean back {least:.1f} deg at least from the owner's axis")
    print(f"swells: {swells}; their flanks lean back {least_swell:.1f} deg at least from the axis of the piece that goes in second")
    assert least > 3.0, "a knob that will not drop in"
    assert least_swell > 5.0, "a swell that is in a piece's way"

    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_ball_keyed"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Puzzle ball, keyed: twelve jigsaw pieces in one order"},
                               {"type": "rename_tab", "tab": 1, "name": "piece 1"}]})
    tabs = [1] + [new_tab(mcp, {"type": "add_part_studio", "name": f"piece {n + 1}"}) for n in range(1, 12)]
    volumes = []
    for n, (face, edges, own, corners) in enumerate(plan):
        p = Part(mcp, tabs[n], f"piece {n + 1}")
        f = piece(p, frames[face], edges, corners)
        ball.part_is(p, f, f"puzzle piece {n + 1}", ball.WOOD)
        r = p.report()
        bad = [x["name"] for x in r["features"] if x.get("error")]
        assert not bad, (n + 1, bad)
        assert len(r["bodies"]) == 1, f"piece {n + 1}: {len(r['bodies'])} bodies"
        b = r["bodies"][0]
        volumes.append(b["volume"])
        print(f"piece {n + 1}: {own} knobs and magnets, {5 - own} sockets and steel discs, {b['volume'] / 1000:.2f} cm3")
    bits_tab = new_tab(mcp, {"type": "add_part_studio", "name": "magnet and steel"})
    discs(Part(mcp, bits_tab, "magnet and steel"))

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    inst = ball.instance

    def built(name, pieces, key_out=False):
        tab = new_tab(mcp, {"type": "add_assembly", "name": name})
        ops = []
        for n, (face, edges, _, _) in enumerate(plan[:pieces]):
            lift = LIFT if key_out and n == 11 else 0.0
            ops.append(inst(tabs[n], 0, f"piece {n + 1}", ball.placement(frames[face], lift)))
            for ename, _, mine, seat, out in edges:
                other = ename.split()[-1]
                ops.append(inst(bits_tab, 0 if mine else 1, f"{'magnet' if mine else 'steel'} {n + 1}-{other}", seated(seat, out, mul(frames[face][2], lift))))
        apply(mcp, ops, tab)
        assert not full(mcp, tab).get("errors")
        return tab

    whole, key_out, half = built("ball", 12), built("key out", 12, key_out=True), built("six in", 6)
    layout = new_tab(mcp, {"type": "add_assembly", "name": "print"})
    apply(mcp, [inst(tabs[n], 0, f"piece {n + 1}", {"position": {"x": PITCH * (n % 4), "y": -PITCH * (n // 4), "z": -RHO}, "rotation": still["rotation"]})
                for n in range(12)], layout)
    for n in range(12):
        mcp.call("export", {"tab": layout, "format": "stl", "body": f"piece {n + 1}", "path": os.path.join(OUT, f"piece_{n + 1:02d}.stl")})

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", whole, "0.5,-0.6,0.65")
    shot("key_out.png", key_out, "0.5,-0.6,0.65")
    shot("six_in.png", half, "0.5,-0.6,0.65")
    shot("section.png", key_out, "0,-1,0.1", section="y:0.5")
    shot("key.png", tabs[11], "0.6,-0.6,0.5")
    shot("key_under.png", tabs[11], "0.5,-0.6,-0.6")
    shot("first.png", tabs[0], "0.6,-0.6,0.5")
    shot("print.png", layout, "top")

    widths = [knob_widths(k[0]) for k in knobs.values()]
    numbers = {
        "ball": {"r": R, "rho": RHO, "edge": EDGE, "shell": ball.SHELL},
        "swells": swells, "swell_least_draft_deg": least_swell,
        "knob": {"back": KNOB_BACK, "start": KNOB_START, "least_draft_deg": least, "socket_gap": SOCKET_GAP, "socket_drop": SOCKET_DROP,
                 "neck": [min(w[0] for w in widths), max(w[0] for w in widths)], "head": [min(w[1] for w in widths), max(w[1] for w in widths)],
                 "least_spread": min(w[1] - w[0] for w in widths), "at_surface": R / math.sqrt(RHO ** 2 + (EDGE * math.tan(0.3 * math.pi) / 2) ** 2)},
        "lift": LIFT,
        "pitch": PITCH,
        "disc": {"d": DISC_D, "t": DISC_T, "hole": DISC_HOLE[0], "hole_depth": DISC_HOLE[1], "r": DISC_R},
        "pairs": pairs,
        "pieces": [{"face": face, "knobs": own, "volume": volumes[n], "axis": list(frames[face][2])} for n, (face, _, own, _) in enumerate(plan)],
    }
    with open(os.path.join(OUT, "puzzle_ball_keyed.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
