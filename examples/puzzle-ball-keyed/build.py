"""The puzzle ball with real jigsaw knobs: the softball-sized
dodecahedron of `examples/puzzle-ball`, hollow, no core. Each of its
thirty edges is straight on the inside and stays a plain wall for the
first eight millimetres out; from there one knob grows out of the wall,
no step anywhere, to a round head at the surface that is wider than its
neck, and the seam either side of it is one curve with the knob's, from
corner to corner, sloping out or in. A knob with a neck locks, so the ball goes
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
KNOB_SHIFT = 2.0            # a knob sits up to this far either way from its edge's middle, so no two edges are alike
KNOB_LEAN = 0.2             # it leans up to this much of its own half-angle to one side
KNOB_SLANT = 0.2            # and its head is up to this much deeper at one side than the other
KNOB_STEP = (0.1, 0.45)     # the straight pieces the seam is drawn in: the shortest (where it bends) and the longest (0.15 and 0.65 at the surface)
KNOB_TURN = 6.0             # degrees the seam turns from one piece to the next, where the shortest allows
KNOB_START = 7.0            # how far under the ball's surface the seam starts to grow out of the plain wall (the wall is 15 deep there)
SOCKET_RELIEF = (0.15, 0.6) # a socket stands back from its knob below the surface, for the fillet a round bit leaves at the knob's foot (`reach.py`): by this share of how far the seam is from the socket's middle, most at this share of the way up from the socket's point to the surface
SOCKET_DROP = 0.7           # what is cut into a piece is cut from a point this far below the one its own knobs grow from, so the gap opens going down

# The rest of the seam. An edge's seam is one curve from near one
# corner to near the other, and both pieces are cut from it, each half
# the gap back from it: it leaves the corner at a slope, out of the
# knob's owner or into it, bends, and runs up into the knob's flank
# with no corner between. Where it slopes in it comes back out through
# the edge's own line on the way, and the earlier piece stands into
# the later one for that stretch.
CURVINESS = 1.0             # the one to turn, from 1 up: the slopes below times this, each then eased back as far as it must be for the later piece to drop in. Under 1 the seams meet the walls too flatly for the booleans
SEAM_END = 1.0              # the seam is the plain edge for this far from each corner (1.45 at the surface)
SEAM_OUT = (10.0, 24.0)     # degrees it leaves the corner at, sloping out of the knob's owner
SEAM_IN = (16.0, 28.0)      # or into it
SEAM_JOIN = (1.8, 3.0)      # how far up the knob's flank it joins: the higher, the rounder the cove at the knob's foot
SEAM_PULL = ((0.3, 0.5), (0.4, 0.6))    # how long it keeps its slope, as a part of the way to the knob: out, and in
SEAM_CLEAR = 0.05           # a cut ends this far clear of the swell beside it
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

R_OUT = R + 8.0             # the seams' meshes are drawn out to this radius, over the wedge's flat top; the sphere trims them with the rest
PITCH = 68.0                # the print layout's grid


def assembly_order(frames):
    """The faces in the order their pieces go in: from the bottom up,
    round each ring by azimuth. Piece 1 is the bottom, piece 12 the key
    on top."""
    return sorted(range(len(frames)), key=lambda k: (round(frames[k][2][2], 6), math.atan2(frames[k][2][1], frames[k][2][0])))


def edge_knobs(faces, curviness=CURVINESS):
    """What each of the thirty edges' seams does, keyed by its two
    corners: the knob (where along the edge, how deep, which way its
    head leans), and for the stretch between the knob and each corner,
    whether the seam slopes out of the knob's owner or into it, how
    steeply, and where it joins the knob's flank. Places along the edge
    are measured from its middle, the way the knob's owner goes round
    its own face; side -1 is the corner it comes from."""
    rng = random.Random(SEED)
    out = {}
    for f in faces:
        for i in range(len(f)):
            key = frozenset((f[i], f[(i + 1) % len(f)]))
            if key in out:
                continue
            knob = {"shift": rng.uniform(-KNOB_SHIFT, KNOB_SHIFT), "depth": rng.uniform(*KNOB_D),
                    "lean": rng.uniform(-KNOB_LEAN, KNOB_LEAN), "slant": rng.uniform(-KNOB_SLANT, KNOB_SLANT), "back": KNOB_BACK, "sides": {}}
            for side in (-1, 1):
                goes_out = rng.random() < 0.5
                knob["sides"][side] = {"out": goes_out, "angle": min(curviness * rng.uniform(*(SEAM_OUT if goes_out else SEAM_IN)), 60.0),
                                       "join": min(curviness, 1.5) * rng.uniform(*SEAM_JOIN), "pull": rng.uniform(*SEAM_PULL[0 if goes_out else 1])}
            out[key] = knob
    return out


def knob_outline(k):
    """The knob alone in its edge's plane: x along the edge from its
    middle, y into the neighbour. Drawn round the point KNOB_BACK
    behind the edge as a distance for every bearing, so nothing hides
    behind anything seen from there: a bulb that rises along one ray,
    goes round a head that is all curve and comes down along another.
    The rays spread, so the bulb is widest a third of the way up. Each
    point with how far it stands beyond the edge's line along its
    bearing."""
    half = math.atan(KNOB_NECK / k["back"])               # the flanks' bearing either side of the knob's middle
    n, pts = 800, []
    for i in range(n + 1):
        s = -math.cos(math.pi * i / n)
        bearing = half * (s + k["lean"])
        inside = max(0.0, 1.0 - abs(s) ** KNOB_ROUND) ** (1.0 / KNOB_ROUND)
        hump = k["depth"] * inside * (1.0 + k["slant"] * s)
        r = k["back"] / math.cos(bearing) + hump
        pts.append((k["shift"] + r * math.sin(bearing), r * math.cos(bearing) - k["back"], hump))
    return pts


def sampled(pts, turn=1.0):
    """A finely drawn curve in fewer straight pieces, more of them
    where it bends: a new piece starts when the curve has turned
    KNOB_TURN degrees (times `turn`) or run KNOB_STEP[1], and none is
    shorter than KNOB_STEP[0], which is as short as the booleans take."""
    out, run, bent, last = [pts[0]], 0.0, 0.0, None
    for a, b in zip(pts, pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if ln < 1e-12:
            continue
        way = math.atan2(b[1] - a[1], b[0] - a[0])
        if last is not None:
            bent += abs((way - last + math.pi) % (2 * math.pi) - math.pi)
        last = way
        run += ln
        if run >= KNOB_STEP[0] and (run >= KNOB_STEP[1] or bent >= math.radians(KNOB_TURN * turn)):
            out.append(b)
            run, bent = 0.0, 0.0
    if out[-1] != pts[-1]:
        if run < KNOB_STEP[0] and len(out) > 1:
            out.pop()
        out.append(pts[-1])
    return out


def seam_curve(k):
    """An edge's whole seam in its plane, the way the knob's owner
    goes round: from SEAM_END inside one corner to the same inside the
    other, one curve with no corner in it. Each end leaves the edge's
    line at its slope, out or in, and bends up into the knob's flank a
    little way up it."""
    knob = knob_outline(k)
    parts = {}
    for side in (-1, 1):
        how = k["sides"][side]
        mine = [q for q in (knob[:401] if side < 0 else knob[:399:-1])]      # from the foot up to the head's middle
        corner = (side * (EDGE / 2 - SEAM_END), 0.0)
        slope = math.radians(how["angle"]) * (1 if how["out"] else -1)
        # Sloping out, the steeper it leaves the corner the further up
        # the flank it joins: it stays out until it meets the knob and
        # does not come back down to the edge's line first.
        height = min(how["join"], 0.45 * k["depth"])
        if how["out"]:
            height = min(max(height, 0.7 * math.sin(slope) * how["pull"] * abs(mine[0][0] - corner[0])), 0.45 * k["depth"])
        at = next(i for i, q in enumerate(mine) if q[2] >= height)
        join = mine[at][:2]
        tx, ty = mine[at + 1][0] - mine[at - 1][0], mine[at + 1][1] - mine[at - 1][1]
        ln = math.hypot(tx, ty)
        tangent, back = (tx / ln, ty / ln), 0.75 * height
        rest = mine[at + 1:]
        reach = math.hypot(join[0] - corner[0], join[1] - corner[1]) * how["pull"]
        p1 = (corner[0] - side * math.cos(slope) * reach, math.sin(slope) * reach)
        p2 = (join[0] - tangent[0] * back, join[1] - tangent[1] * back)
        bend = []
        for i in range(401):
            t = i / 400
            w = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3)
            bend.append(tuple(w[0] * corner[c] + w[1] * p1[c] + w[2] * p2[c] + w[3] * join[c] for c in (0, 1)))
        parts[side] = bend + [q[:2] for q in rest]
    return sampled(parts[-1] + parts[1][-2::-1])


def knob_widths(k):
    """The neck's width and the head's, in the edge's plane: the
    narrowest the knob is below a third of its depth, and the widest
    above."""
    pts = knob_outline(k)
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


def crosses_itself(poly):
    """Whether any two sides of a closed outline cross."""
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = poly[j], poly[(j + 1) % n]
            if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]):
                continue
            if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
                return True
    return False


def ears(poly):
    """A simple polygon cut into triangles: index triples, anticlockwise."""
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    idx = list(range(len(poly)))
    if sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in idx) < 0:
        idx.reverse()
    tris = []
    for least in (1e-3, 1e-7):                            # the thin ones last
        i = 0
        stuck = 0
        while len(idx) > 3 and stuck < len(idx):
            a, b, c = idx[i - 1], idx[i % len(idx)], idx[(i + 1) % len(idx)]
            pa, pb, pc = poly[a], poly[b], poly[c]
            ok = turn(pa, pb, pc) > least
            if ok:
                for j in idx:
                    if j not in (a, b, c):
                        q = poly[j]
                        if turn(pa, pb, q) > -1e-10 and turn(pb, pc, q) > -1e-10 and turn(pc, pa, q) > -1e-10:
                            ok = False
                            break
            if ok:
                tris.append((a, b, c))
                idx.remove(b)
                stuck = 0
                i = max(i - 1, 0)
            else:
                stuck += 1
                i = (i + 1) % len(idx)
    assert len(idx) == 3, "a seam's outline crosses itself"
    tris.append(tuple(idx))
    return tris


def seam_solids(va, vb, corners, curve, shift, nudge=0, relief=0.0):
    """One piece's side of a seam, on the edge from corner `va` to
    corner `vb` of its own face (anticlockwise seen from outside), as
    closed meshes in the ball's frame. `curve` is the seam in that
    piece's own way round (y out of it), `corners` the edge's two as
    the piece's drawn-in pentagon has them, `shift` where the knob is
    along the edge. The piece's own curve is the seam moved half the
    gap back into it. Where that is outside the piece's flat wall the
    piece has a swell or a knob, to join on; where it is inside, room
    is cut for the neighbour's. Each is every straight line from one
    point in the wall's plane out through its stretch of the curve on
    the ball's surface, so the wall is plain below that point and the
    curve at the surface, with no step between, and since the
    stretches are parts of one curve they meet with no step either.
    A swell is closed a millimetre inside the piece and a cut a
    millimetre outside it. Returns (joined on, vertices, triangles,
    how many of the triangles are the seam's own face) for each.
    `nudge` starts each stretch from a point a hair lower and to one
    side and ends it a hair further on: the same curve at the surface, for when a boolean will not
    take the mesh as it is. `relief` is SOCKET_RELIEF's share: what is
    cut is then wider than the straight lines part of the way up, and
    the curve's own at the surface still."""
    mid = mul(add(va, vb), 0.5)
    e = unit(sub(vb, va))
    out = cross(e, unit(mid))                             # out of the piece, square to the radius
    at = lambda x, y: add(add(mid, mul(e, x)), mul(out, y))
    n_wall = wall(*corners)
    flat = -dot(n_wall, mid) / dot(n_wall, out)           # the piece's own wall in this plane: y = flat, half the gap back
    pts = [q for q in grown(curve, flat) if abs(q[1] - flat) > 0.03]
    spans, start = [], 0                                  # the seam's stretches to one side of the edge's line and the other
    for c in range(1, len(curve) + 1):
        if c == len(curve) or (curve[c][1] > 0) != (curve[start][1] > 0):
            spans.append((curve[start][0], curve[c - 1][0]))
            start = c
    solids, i = [], 0
    while i < len(pts):
        j = i
        proud = pts[i][1] > flat
        while j + 1 < len(pts) and (pts[j + 1][1] > flat) == proud:
            j += 1
        # Past each end of the stretch the outline goes on through the
        # wall's plane the way the curve does, so that what is joined
        # on and what is cut meet in the curve's own line; then away.
        ends = []
        for here, there, before in ((i, i - 1, i + 1), (j, j + 1, j - 1)):
            p = pts[here]
            q = pts[there] if 0 <= there < len(pts) else (2 * p[0] - pts[before][0], 2 * p[1] - pts[before][1])
            dx, dy = q[0] - p[0], q[1] - p[1]
            ln = math.hypot(dx, dy)
            dx, dy = dx / ln, dy / ln
            away = 1.0 if here == j else -1.0             # the curve's left, out of the piece, is this way round from (dx, dy)
            if proud:
                assert dy < -0.05, "a swell that does not come down to the wall"
                run = (p[1] - (flat - 0.06 - 0.02 * nudge)) / -dy
                through = (p[0] + dx * run, p[1] + dy * run)
                ends.append([through, (through[0], flat - 1.0)])
            else:
                assert dy > 0.05, "a cut that does not come up to the wall"
                run = ((flat + 0.06 + 0.02 * nudge) - p[1]) / dy
                clear = SEAM_CLEAR * (1 + 0.4 * nudge)
                through = (p[0] + dx * run - away * dy * clear, p[1] + dy * run + away * dx * clear)
                c, s = math.cos(math.radians(115.0)), away * math.sin(math.radians(115.0))    # turned back over the cut itself, away from the swell beside it
                up = min(1.5, 0.35 * math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]))
                ends.append([through, (through[0] + up * (dx * c - dy * s), through[1] + up * (dx * s + dy * c))])
        outline = [ends[0][1], ends[0][0]] + pts[i:j + 1] + ends[1]
        # The straight side that closes it, in short pieces: a long one
        # would be a chord far under the round top the outline is
        # carried out to.
        (x1, y1), (x0, y0) = outline[-1], outline[0]
        count = int(math.hypot(x1 - x0, y1 - y0) / 2.0) + 1
        outline += [(x1 + (x0 - x1) * c / count, y1 + (y0 - y1) * c / count) for c in range(1, count)]
        assert not crosses_itself(outline), "a seam's outline crosses itself"
        # Each stretch grows from its own point, in the plane half way
        # between the two pieces' walls and under its own middle (the
        # knob's under the knob's); a cut's is lower than a swell's, so
        # what is cut is the larger all the way down. The neighbour's
        # side of the same stretch starts from the same place.
        centre = (pts[i][0] + pts[j][0]) / 2
        lo, hi = next((lo, hi) for lo, hi in spans if lo - 0.5 <= centre <= hi + 0.5)
        under = shift if lo <= shift <= hi else (lo + hi) / 2
        point = mul(unit(at(under + 0.02 * nudge, 0.0)), R - KNOB_START - (0.0 if proud else SOCKET_DROP) - 0.015 * nudge)
        # The outline as it shows on the ball's surface, carried on
        # along the line from the point to just over the surface, and
        # from there straight out from the ball's centre: two stretches
        # apart on the ball then stay apart above it.
        ring, top, waist = [], [], []
        middle = mul(unit(point), R)                      # on the surface over the point: what the relief is measured from
        for x, y in outline:
            on_ball = mul(unit(at(x, y)), R)
            ray = unit(sub(on_ball, point))
            lean = dot(on_ball, ray)
            over = add(on_ball, mul(ray, math.sqrt(lean * lean + (R + 0.4) ** 2 - R ** 2) - lean))
            ring.append(over)
            top.append(mul(unit(over), R_OUT))
            if relief and not proud:
                t = SOCKET_RELIEF[1]
                waist.append(add(add(point, mul(sub(over, point), t)), mul(sub(on_ball, middle), relief)))
        n = len(ring)
        verts = [point] + ring + top + waist
        order = list(range(n))
        if sum(outline[a - 1][0] * outline[a][1] - outline[a][0] * outline[a - 1][1] for a in order) < 0:
            order.reverse()
        own = set(range(2, 2 + j - i + 1))
        sides = [(order[a - 1], order[a]) for a in range(n)]
        sides.sort(key=lambda ab: not (ab[0] in own and ab[1] in own))    # the seam's own face first
        if waist:
            w = 1 + 2 * n
            tris = [[0, w + b, w + a] for a, b in sides]
            for a, b in sides:
                tris += [[w + a, w + b, 1 + b], [w + a, 1 + b, 1 + a]]
        else:
            tris = [[0, 1 + b, 1 + a] for a, b in sides]
        for a, b in sides:
            tris += [[1 + a, 1 + b, 1 + n + b], [1 + a, 1 + n + b, 1 + n + a]]
        tris += [[1 + n + a, 1 + n + b, 1 + n + c] for a, b, c in ears(outline)]
        if sum(dot(verts[t[0]], cross(verts[t[1]], verts[t[2]])) for t in tris) < 0:
            tris = [[t[0], t[2], t[1]] for t in tris]
        solids.append((proud, verts, tris, j - i))
        i = j + 1
    return solids


def seam_draft(solids, axis, owner=True):
    """The least angle, in degrees, by which a piece's side of a seam
    leans back from `axis`: the piece's own, if it is the one that
    drops in (`owner`), and otherwise its neighbour's, which drops in
    past it. Over zero and it goes in."""
    least = 90.0
    for proud, verts, tris, count in solids:
        for t in tris[:count]:
            n = unit(cross(sub(verts[t[1]], verts[t[0]]), sub(verts[t[2]], verts[t[0]])))
            lean = dot(n, axis) * (1.0 if proud else -1.0) * (-1.0 if owner else 1.0)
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


def piece(p, frame, edges, corners, rho, nudge=(0, 1.0)):
    """One piece in its own frame: the plain wedge on a straight
    pentagon, the plain ball's with flat walls; a disc's hole square into
    each wall; the stretches of its seams that stand out of its walls
    joined on, the dome, then the stretches inside its walls cut.
    `corners` are its pentagon's, drawn in by GAP, in the ball's
    frame, `rho` how far its flat face is from the ball's centre;
    `nudge` is `seam_solids`' and the share of the sockets' relief."""
    u, w, n = frame
    local = lambda v: (dot(v, u), dot(v, w), dot(v, n))
    pent = [local(c)[:2] for c in corners]
    # The wedge as a mesh, so that its walls are flat faces a sketch
    # can go on (a loft's are ruled): the pentagon on the inside face,
    # the same pentagon larger above the ball, five walls between.
    m = len(pent)
    ring = [(x, y, rho) for x, y in pent] + [(x * TOP / rho, y * TOP / rho, TOP) for x, y in pent]
    tris = [[0, i + 1, i] for i in range(1, m - 1)] + [[m, m + i, m + i + 1] for i in range(1, m - 1)]
    for i in range(m):
        j = (i + 1) % m
        tris += [[i, j, j + m], [i, j + m, i + m]]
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

    def joined(op, name, solid):
        p.feature({"type": "add_boolean", "op": op, "targets": [f], "tools": [mesh(name, *solid(nudge))], "name": ("add " if op == "union" else "cut ") + name})

    for _, lobes, _, _, _ in edges:
        for name, solid, add_it in lobes:
            if add_it:
                joined("union", name, solid)
    sphere = p.sketch("front", 0.0, "the ball's half section")
    p.draw(sphere, {"type": "add_arc", "center": {"x": 0, "y": 0}, "start": {"x": R, "y": 0}, "end": {"x": -R, "y": 0}})
    p.draw(sphere, {"type": "add_line", "a": {"x": -R, "y": 0}, "b": {"x": R, "y": 0}})
    p.feature({"type": "add_revolve", "sketch": sphere, "axis": {"type": "x_axis"}, "angle": 360, "op": "intersect", "name": "dome"})
    for _, lobes, _, _, _ in edges:
        for name, solid, add_it in lobes:
            if not add_it:
                joined("subtract", name, solid)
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


def main(curviness=CURVINESS, OUT=OUT, shape=None):
    """`build.py 1.6 /some/folder` builds the ball with that curviness
    into that folder, to look at, and leaves `out/` alone. `shape` is
    another polyhedron to make the ball of (`examples/puzzle-ball-soccer`
    passes one, having set this module's sizes to suit): its corners on
    the hollow's flat faces, its faces as corners anticlockwise from
    outside, a frame (u, w, normal) and the flat's distance from the
    centre for each face, a wood for each, and what to call the files."""
    assert curviness >= 1.0, "CURVINESS under 1: the seams meet the walls too flatly for the booleans"
    if shape is None:
        verts, faces, frames = ball.dodecahedron()
        shape = {"verts": verts, "faces": faces, "frames": frames, "rho": [RHO] * 12, "wood": [ball.WOOD] * 12, "stem": "puzzle_ball_keyed",
                 "title": "Puzzle ball, keyed: twelve jigsaw pieces in one order", "part_in": ("six in", 6), "columns": 4, "shell": ball.SHELL}
    verts, faces, frames, rhos = shape["verts"], shape["faces"], shape["frames"], shape["rho"]
    count = len(faces)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, shape["stem"] + ".okpart")
    if os.path.exists(path):
        os.remove(path)
    order = assembly_order(frames)                        # order[n] is the face of piece n + 1
    turn = {face: n for n, face in enumerate(order)}
    knobs = edge_knobs(faces, curviness)

    # Every edge's seam, eased until the later piece drops in past it:
    # the knob is the later piece's, and both sides of the seam have to
    # lean back from that piece's axis.
    drawn_in = {}
    for face in range(count):
        inset = 1.0 - GAP / (EDGE / (2 * math.tan(math.pi / len(faces[face]))))
        middle = mul(frames[face][2], rhos[face])
        drawn_in[face] = [add(middle, mul(sub(verts[v], middle), inset)) for v in faces[face]]
    around = lambda face: [(i, (i + 1) % len(faces[face])) for i in range(len(faces[face]))]
    sides_of = lambda face, a, b: next((drawn_in[face][i], drawn_in[face][j]) for i, j in around(face) if (faces[face][i], faces[face][j]) == (a, b))
    seams, least, eased = {}, 90.0, 0
    for key, k in knobs.items():
        late, early = sorted((j for j in range(count) if key <= set(faces[j])), key=lambda j: -turn[j])
        a, b = next((faces[late][i], faces[late][j]) for i, j in around(late) if {faces[late][i], faces[late][j]} == set(key))
        k["toward"] = verts[b]
        def cut():
            try:
                curve = seam_curve(k)
                mirrored = [(-x, -y) for x, y in reversed(curve)]
                mine = seam_solids(verts[a], verts[b], sides_of(late, a, b), curve, k["shift"])
                theirs = seam_solids(verts[b], verts[a], sides_of(early, b, a), mirrored, -k["shift"])
                return min(seam_draft(mine, frames[late][2]), seam_draft(theirs, frames[late][2], owner=False)), mine, theirs, curve, mirrored
            except AssertionError:                        # a curve that cannot be cut at all
                return -90.0, None, None, None, None

        def ease(what, by):
            if what == 0:
                k["back"] += 0.15 * by                    # the knob's flanks spread a little less
            else:
                k["sides"][what]["angle"] *= 0.9 ** by
                k["sides"][what]["join"] *= 0.95 ** by

        for _ in range(60):
            d, mine, theirs, curve, mirrored = cut()
            if d > 3.2:
                break
            # Whichever of the three helps most: one side's slope or the knob's spread.
            eased += 1
            tries = []
            for what in (-1, 1, 0):
                ease(what, 1)
                tries.append((cut()[0], what))
                ease(what, -1)
            if max(tries)[0] < -80:                       # nothing can be cut yet: both slopes
                ease(-1, 1)
                ease(1, 1)
            else:
                ease(max(tries)[1], 1)
        assert mine, "a seam that cannot be cut however it is eased"
        least = min(least, d)
        again = lambda args: (lambda nudge, share: seam_solids(*args, nudge=nudge, relief=SOCKET_RELIEF[0] * share))
        seams[key] = {late: (mine, again((verts[a], verts[b], sides_of(late, a, b), curve, k["shift"]))),
                      early: (theirs, again((verts[b], verts[a], sides_of(early, b, a), mirrored, -k["shift"])))}

    # Each piece's five edges: its own knob where the neighbour went in
    # before it, the neighbour's socket where it goes in after; and a
    # disc's seat in every wall, a magnet's beside a knob and a steel
    # disc's beside a socket.
    plan, pairs = [], []
    for n, face in enumerate(order):
        f, edges, own = faces[face], [], 0
        corners = drawn_in[face]
        for i, i2 in around(face):
            a, b = f[i], f[i2]
            other = next(j for j in range(count) if j != face and a in faces[j] and b in faces[j])
            k = knobs[frozenset((a, b))]
            mine = turn[other] < n                        # the knob is this piece's
            name = f"knob into piece {turn[other] + 1}" if mine else f"socket for piece {turn[other] + 1}"
            first, again = seams[frozenset((a, b))][face]
            made = [(f"{'seam into' if proud else 'room for'} piece {turn[other] + 1}, {c + 1}", (lambda nudge, c=c, again=again: again(*nudge)[c][1:3]), proud)
                    for c, (proud, _, _, _) in enumerate(first)]
            if mine:
                own += 1
                pairs.append({"magnet": f"magnet {n + 1}-{turn[other] + 1}", "steel": f"steel {turn[other] + 1}-{n + 1}", "knob": n + 1, "socket": turn[other] + 1})
            seat, out = disc_seat(verts[a], verts[b], k, (corners[i], corners[i2]))
            edges.append((name, made, mine, seat, out))
        plan.append((face, edges, own, corners))
    slopes = [how["out"] for k in knobs.values() for how in k["sides"].values()]
    print(f"knobs: {[own for _, _, own, _ in plan]} by piece; the seams slope out of the knob's owner at {sum(slopes)} corners and into it at {len(slopes) - sum(slopes)}")
    print(f"both sides of every seam lean back {least:.1f} deg at least from the later piece's axis ({eased} easings)")
    assert least > 3.0, "a seam the later piece will not drop in past"

    mcp = Mcp(path)
    mcp.call("create_document", {"name": shape["stem"]})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": shape["title"]},
                               {"type": "rename_tab", "tab": 1, "name": "piece 1"}]})
    tabs = [1] + [new_tab(mcp, {"type": "add_part_studio", "name": f"piece {n + 1}"}) for n in range(1, count)]
    volumes, reliefs = [], []
    for n, (face, edges, own, corners) in enumerate(plan):
        p = Part(mcp, tabs[n], f"piece {n + 1}")
        # The booleans now and then fail on a mesh they should take,
        # or leave a cut unfinished: the piece is then made again with
        # less of its sockets' relief, and then with every stretch of
        # its seams from a point a hair away.
        for nudge in [(hair, share) for hair in range(6) for share in (1.0, 0.7, 0.4)]:
            try:
                f = piece(p, frames[face], edges, corners, rhos[face], nudge)
                if len(p.report()["bodies"]) == 1:
                    break
                failed = AssertionError(f"piece {n + 1}: {len(p.report()['bodies'])} bodies")
            except RuntimeError as e:
                failed = e
            print(f"piece {n + 1}, again: {str(failed)[:120]}", flush=True)
            for x in reversed([x["id"] for x in p.report()["features"]]):
                p.mcp.call("apply", {"ops": [{"type": "delete_feature", "id": x}], "tab": p.tab})
        else:
            raise failed
        reliefs.append(SOCKET_RELIEF[0] * nudge[1])
        ball.part_is(p, f, f"puzzle piece {n + 1}", shape["wood"][face])
        r = p.report()
        bad = [x["name"] for x in r["features"] if x.get("error")]
        assert not bad, (n + 1, bad)
        assert len(r["bodies"]) == 1, f"piece {n + 1}: {len(r['bodies'])} bodies"
        b = r["bodies"][0]
        volumes.append(b["volume"])
        print(f"piece {n + 1}: {own} knobs and magnets, {len(faces[face]) - own} sockets and steel discs, {b['volume'] / 1000:.2f} cm3")
    bits_tab = new_tab(mcp, {"type": "add_part_studio", "name": "magnet and steel"})
    discs(Part(mcp, bits_tab, "magnet and steel"))

    still = {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}
    inst = ball.instance

    def built(name, pieces, key_out=False):
        tab = new_tab(mcp, {"type": "add_assembly", "name": name})
        ops = []
        for n, (face, edges, _, _) in enumerate(plan[:pieces]):
            lift = LIFT if key_out and n == count - 1 else 0.0
            ops.append(inst(tabs[n], 0, f"piece {n + 1}", ball.placement(frames[face], lift)))
            for ename, _, mine, seat, out in edges:
                other = ename.split()[-1]
                ops.append(inst(bits_tab, 0 if mine else 1, f"{'magnet' if mine else 'steel'} {n + 1}-{other}", seated(seat, out, mul(frames[face][2], lift))))
        apply(mcp, ops, tab)
        assert not full(mcp, tab).get("errors")
        return tab

    whole, key_out, half = built("ball", count), built("key out", count, key_out=True), built(*shape["part_in"])
    layout = new_tab(mcp, {"type": "add_assembly", "name": "print"})
    apply(mcp, [inst(tabs[n], 0, f"piece {n + 1}", {"position": {"x": PITCH * (n % shape["columns"]), "y": -PITCH * (n // shape["columns"]), "z": -rhos[plan[n][0]]}, "rotation": still["rotation"]})
                for n in range(count)], layout)
    for n in range(count):
        mcp.call("export", {"tab": layout, "format": "stl", "body": f"piece {n + 1}", "path": os.path.join(OUT, f"piece_{n + 1:02d}.stl")})

    shot = lambda name, tab, view, **more: mcp.call("screenshot", {"tab": tab, "view": view, "width": 1200, "height": 1200, "path": os.path.join(OUT, name), **more})
    shot("ball.png", whole, "0.5,-0.6,0.65")
    shot("key_out.png", key_out, "0.5,-0.6,0.65")
    shot(shape["part_in"][0].replace(" ", "_") + ".png", half, "0.5,-0.6,0.65")
    shot("section.png", key_out, "0,-1,0.1", section="y:0.5")
    shot("key.png", tabs[-1], "0.6,-0.6,0.5")
    shot("key_under.png", tabs[-1], "0.5,-0.6,-0.6")
    shot("first.png", tabs[0], "0.6,-0.6,0.5")
    shot("print.png", layout, "top")

    widths = [knob_widths(k) for k in knobs.values()]
    numbers = {
        "ball": {"r": R, "rho": rhos[plan[0][0]], "edge": EDGE, "shell": shape["shell"], "pieces": count, "edges": len(knobs)},
        "seam": {"curviness": curviness, "end": SEAM_END, "slopes_out": sum(slopes), "slopes_in": len(slopes) - sum(slopes), "step": KNOB_STEP},
        "knob": {"back": KNOB_BACK, "start": KNOB_START, "least_draft_deg": least, "socket_drop": SOCKET_DROP, "socket_relief": SOCKET_RELIEF[0],
                 "neck": [min(w[0] for w in widths), max(w[0] for w in widths)], "head": [min(w[1] for w in widths), max(w[1] for w in widths)],
                 "least_spread": min(w[1] - w[0] for w in widths), "at_surface": R / math.sqrt(dot(mul(add(verts[faces[0][0]], verts[faces[0][1]]), 0.5), mul(add(verts[faces[0][0]], verts[faces[0][1]]), 0.5)))},
        "lift": LIFT,
        "pitch": PITCH,
        "columns": shape["columns"],
        "disc": {"d": DISC_D, "t": DISC_T, "hole": DISC_HOLE[0], "hole_depth": DISC_HOLE[1], "r": DISC_R},
        "pairs": pairs,
        "pieces": [{"face": face, "sides": len(faces[face]), "rho": rhos[face], "knobs": own, "volume": volumes[n], "relief": reliefs[n], "axis": list(frames[face][2]), "frame": [list(v) for v in frames[face]],
                    "holes": [{"at": list(seat), "out": list(out)} for _, _, _, seat, out in edges]} for n, (face, edges, own, _) in enumerate(plan)],
    }
    with open(os.path.join(OUT, shape["stem"] + ".json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    if len(sys.argv) == 3:
        main(float(sys.argv[1]), sys.argv[2])
    else:
        main()
