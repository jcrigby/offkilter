"""A jigsaw puzzle on a sphere: a hollow ball of interlocking shell
pieces with ordinary knobs, not a polyhedron's faces. One 72 degree
sector, from the equator to the pole, is designed once: rows of four
pieces that narrow as they climb, then a row of three, a row of two
and one piece whose point is the pole; the bottom two rows' eight
cells are joined, four and four, into two larger pieces. Five sectors
turn about the pole to make a hemisphere and the same five, turned
over, make the other, so the ball's 120 pieces are 12 shapes, ten of
each.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-sphere/build.py       # the document, the STLs, pictures and numbers
    cargo test -p ok-render --test puzzle_sphere  # what CI runs

Writes `out/puzzle_sphere.okpart` (the sector's pieces in place, the
same pieces laid flat for a print, and the ball as an assembly of 180
instances), `out/sector_plate.stl`, `out/pieces/<name>.stl`, the
pictures and `out/puzzle_sphere.json`.

Millimetres and degrees. The ball's centre is the origin, z through
the poles; longitude from +x toward +y, latitude up from the equator.
Every outline is drawn on the unit sphere and scaled to the shell's
two radii, so a piece's walls are radial and it goes in from outside.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")

# The ball
DIAMETER = 120.0            # outside; a guess at a size that sits in a hand, and what sets every piece's size
WALL = 2.5                  # the shell's thickness: a jigsaw piece's, and six layers at 0.2 on the long way through
SECTORS = 5                 # sectors round a hemisphere, as on the ball the owner photographed
ROWS = (4, 4, 4, 3, 2, 1)   # pieces across the sector, row by row from the equator to the pole
LATS = (0.0, 14.0, 28.0, 42.0, 56.0, 72.0, 90.0)   # the rows' edges, degrees of latitude: the last two rows taller, their pieces having less width for a knob

# The knobs: a round head on a waisted neck, every curve tangent to the next, the same size on every edge
HEAD_R = 2.3                # the head's radius: a quarter of a piece across, as on the owner's piece
NECK = 1.3                  # half the neck's width at its waist, a little over half the head, as on that piece
WAIST = 1.0                 # the radius of the hollows either side of the neck, from the edge round into the head
MIN_EDGE = 8.0              # an edge shorter than this, beside a T junction, gets no knob

# The pieces: the grid's cells above, laid out and given their knobs as one, and some of them joined
JOINS = (((0, 0), (0, 1), (1, 0), (1, 1)),        # the bottom two rows' eight cells as two pieces of four (the owner's, after the first sector printed: larger pieces)
         ((0, 2), (0, 3), (1, 2), (1, 3)))        # the knobs and sockets on their outsides as the cells had them, so rows 2 up are the pieces already printed

# The fit
GAP = 0.05                  # between neighbours, half taken from each: the 0.05 fit plate went together snug, three joints of four; 0.1 was a bit loose, 0 judged too tight
GAPS = (0.0, 0.05, 0.1)     # the fit plates' gaps, a plate of four pieces at each: 0.1 printed first was a bit loose, so tighter ones
STEP = 1.2                  # the longest piece of an outline on a plain edge
ARC = 12.0                  # degrees to a piece of a knob's head
FACET = 4.0                 # the longest edge of a facet inside a piece: 0.03 off the sphere at this diameter
PITCH = 32.0                # the fit plates' pieces, centre to centre
PLATE = 230.0               # the sector plate's rows of pieces no wider than this (the bed is 256)
SPACE = 4.0                 # between pieces on the sector plate
LEAN = 40.0                 # the most a piece's wall may lean out from upright as it lies on the bed: the slicer stops past 45
MATERIAL = ("PLA", 1.24)

# The labels, engraved in the top: two digits, the row counted from 0 at the equator and the piece from 1 ("12" is the second row's second piece)
PIXELS = (0.65, 0.55, 0.45) # the pixel font's square, largest first: a character is 3 x 5 of them, 0.65 half again a 0.4 nozzle's line
DEPTH = 0.6                 # into the top at the label's corner furthest from the crown; a flat cut, so deeper toward the crown
FLAT = 7.0                  # the label within this of the crown, where the dome falls 0.41 at most: the grooves 0.6 to 1.0 deep
MARGIN = 1.0                # from a groove to the piece's edge, at least
FONT = {                    # 3 x 5, top row first; every glyph's pixels joined along their sides, none only at a corner
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"),
    "3": ("111", "001", "111", "001", "111"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"),
}

RO = DIAMETER / 2
RI = RO - WALL
SECTOR = 360.0 / SECTORS
FOOT = NECK + WAIST         # half the knob's width where it leaves the edge
REACH = WAIST + math.sqrt((HEAD_R + WAIST) ** 2 - FOOT ** 2)    # the head's centre, out from the edge: where it touches both hollows


# -- vectors on the unit sphere ------------------------------------------

def sph(lon, lat):
    a, b = math.radians(lon), math.radians(lat)
    return (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))


def add(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2])


def sub(a, b):
    return add(a, b, -1.0)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def scale(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def dist(a, b):
    return math.sqrt(dot(sub(a, b), sub(a, b)))


def rot_z(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])


def flip_x(p):
    """Half a turn about x: what makes the southern hemisphere of the northern one."""
    return (p[0], -p[1], -p[2])


# -- the edges -----------------------------------------------------------

def knob():
    """The knob's profile, (along the edge, out from it): a hollow
    from the edge round to the head, over the head, and the other
    hollow back down to the edge."""
    t = math.atan2(REACH - WAIST, FOOT)                # from a hollow's centre toward the head's
    arc = lambda c, r, a0, a1: [(c[0] + r * math.cos(a0 + (a1 - a0) * k / n), c[1] + r * math.sin(a0 + (a1 - a0) * k / n))
                                for n in [max(2, math.ceil(math.degrees(abs(a1 - a0)) / ARC))] for k in range(n + 1)]
    left = arc((-FOOT, WAIST), WAIST, -math.pi / 2, t)
    head = arc((0.0, REACH), HEAD_R, math.pi + t, -t)
    return left + head[1:-1] + [(-u, v) for u, v in reversed(left)]


def edge(a, b, sign):
    """The outline from a to b, each (longitude, latitude), along a
    parallel or a meridian, with a knob at the middle standing to the
    left of the way from a to b for sign +1, to the right for -1, and
    none for 0. Points on the unit sphere, both ends included."""
    at = lambda t: sph(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    length = RO * (math.radians(abs(b[1] - a[1])) if a[0] == b[0] else math.radians(abs(b[0] - a[0])) * math.cos(math.radians(a[1])))
    n = max(1, math.ceil(length / STEP))
    if not sign:
        return [at(k / n) for k in range(n + 1)]
    c = at(0.5)
    t = unit(sub(at(0.5 + 1e-6), at(0.5 - 1e-6)))
    left = cross(c, t)
    half = FOOT / length                                # half the knob's foot, as a share of the edge
    n = max(1, math.ceil((length / 2 - FOOT) / STEP))
    before = [at((0.5 - half) * k / n) for k in range(n)]
    after = [at(1.0 - (0.5 - half) * k / n) for k in range(n)][::-1]
    head = [unit(add(add(c, t, u / RO), left, sign * v / RO)) for u, v in knob()]
    return before + head + after


def cuts(b):
    """The longitudes where the pieces' corners lie on the parallel under row b: its own and those of the row below."""
    if b == len(ROWS):
        return []
    lons = {round(SECTOR * i / ROWS[b], 9) for i in range(ROWS[b] + 1)}
    if b:
        lons |= {round(SECTOR * i / ROWS[b - 1], 9) for i in range(ROWS[b - 1] + 1)}
    return sorted(lons)


SIGNS = {}                  # the knobs `choose_signs` has turned from the pattern below: ("p", b, k) or ("m", j, i)


def parallel_sign(b, k, a, c):
    """Which way the knob on piece k of the parallel under row b
    stands: +1 north. On the equator they alternate, which is what
    lets the northern sector, turned over, be the southern one: the
    turn sends longitude and latitude to their negatives, so a knob
    north at 9 degrees must meet one south at 63, and so on."""
    lat = LATS[b]
    if RO * math.radians(c - a) * math.cos(math.radians(lat)) < MIN_EDGE:
        return 0
    if b == len(ROWS) - 1:
        return -1                                       # the pole piece's knobs point down, out of its point
    return (1 if (k + b) % 2 == 0 else -1) * SIGNS.get(("p", b, k), 1)


def meridian_sign(j, i):
    """Which way the knob on the meridian at the west of piece i of row j stands: +1 west."""
    return (1 if (i + j) % 2 == 0 else -1) * SIGNS.get(("m", j, i), 1)


def choose_signs():
    """Turns knobs round until no piece is thinner anywhere than a
    neck. Where a row of four meets a row of three a knob sits off the
    middle of its piece, and if it and the knob on the nearer side both
    point in, their sockets all but meet. The equator's knobs and the
    pole piece's stay as they are, and so do those of the rows of
    four, whose pieces keep a jigsaw's pattern: knobs on two opposite
    sides, sockets on the other two, turn about. One knob at a time, from the
    equator up, then two at a time, a turn kept when it makes the
    thinnest piece thicker (or, that being equal, the pieces thicker
    in sum)."""
    first = next(j for j in range(1, len(ROWS)) if ROWS[j] != ROWS[j - 1])    # the first row with fewer pieces
    free = [("p", b, k) for b in range(first, len(ROWS) - 1) for k in range(len(cuts(b)) - 1)
            if parallel_sign(b, k, cuts(b)[k], cuts(b)[k + 1])]
    free += [("m", j, i) for j, n in enumerate(ROWS) if j >= first for i in range(n)]
    full = 2 * NECK - GAP                              # a neck, less the gap: no piece can do better

    seen = {}

    def thinness(j, i):
        loop = inset(outline(j, i), GAP / 2)
        key = hash(tuple(loop))
        if key not in seen:
            seen[key] = min(full, narrowest(loop))
        return seen[key]

    def score():
        thin = [thinness(j, i) for j, n in enumerate(ROWS) for i in range(n)]
        return (round(min(thin), 6), round(sum(thin), 6))

    def turn(keys):
        for key in keys:
            if SIGNS.pop(key, 1) == 1:
                SIGNS[key] = -1

    best = score()
    if best[0] >= full - 1e-6:
        return best
    improved = True
    while improved and best[0] < full - 1e-6:
        improved = False
        tries = [(a,) for a in free] + [(a, b) for k, a in enumerate(free) for b in free[k + 1:]]
        for keys in tries:
            turn(keys)
            now = score()
            if now[0] > best[0] + 1e-6 or (now[0] > best[0] - 1e-6 and now[1] > best[1] + 1e-6):
                best, improved = now, True
                break
            turn(keys)
    return best


def outline(j, i):
    """Piece i of row j: its outline anticlockwise seen from outside, on the unit sphere, with no gap."""
    n = ROWS[j]
    lon0, lon1 = SECTOR * i / n, SECTOR * (i + 1) / n
    lat0, lat1 = LATS[j], LATS[j + 1]

    def along(b):
        c = cuts(b)
        pts = []
        for k in range(len(c) - 1):
            if c[k] >= lon0 - 1e-9 and c[k + 1] <= lon1 + 1e-9:
                pts += edge((c[k], LATS[b]), (c[k + 1], LATS[b]), parallel_sign(b, k, c[k], c[k + 1]))[:-1]
        return pts

    def meridian(m):
        """South to north. The sector's east side is its west side turned one sector on."""
        if m == n:
            return [rot_z(p, SECTOR) for p in meridian(0)]
        return edge((SECTOR * m / n, lat0), (SECTOR * m / n, lat1), meridian_sign(j, m))

    south = along(j)
    east = meridian(i + 1)
    north = (along(j + 1) + [sph(lon1, lat1)])[::-1] if j + 1 < len(ROWS) else []
    west = meridian(i)[::-1]
    loop = south + east[:-1] + (north[:-1] if north else []) + west[:-1]
    return loop


def joined(cells):
    """The outline of cells joined into one piece: every cell's
    outline, less the edges two of them share (the one has the points
    the other has, the other way round), chained from the most
    south-westerly corner. Anticlockwise seen from outside."""
    key = lambda p: tuple(round(x, 9) for x in p)
    steps = []
    for j, i in cells:
        loop = outline(j, i)
        steps += [(loop[k], loop[(k + 1) % len(loop)]) for k in range(len(loop))]
    shared = {(key(a), key(b)) for a, b in steps} & {(key(b), key(a)) for a, b in steps}
    nxt = {}
    for a, b in steps:
        if (key(a), key(b)) not in shared:
            assert key(a) not in nxt, "the joined outline touches itself"
            nxt[key(a)] = (a, b)
    first = min(nxt.values(), key=lambda e: (round(math.asin(e[0][2]), 9), math.atan2(e[0][1], e[0][0])))[0]
    loop, p = [first], nxt.pop(key(first))[1]
    while key(p) != key(first):
        loop.append(p)
        p = nxt.pop(key(p))[1]
    assert not nxt, "the cells do not join into one piece"
    return loop


def pieces_of():
    """The pieces, as (name, label, cells): the joined ones first, then every cell not in one."""
    inside = {c for cells in JOINS for c in cells}
    rows = lambda cells: sorted({j for j, _ in cells})
    out = [(f"rows {rows(cells)[0] + 1}-{rows(cells)[-1] + 1} piece {k + 1}", f"{rows(cells)[0]}{k + 1}", cells)
           for k, cells in enumerate(JOINS)]
    out += [(name_of(j, i), f"{j}{i + 1}", ((j, i),)) for j, n in enumerate(ROWS) for i in range(n) if (j, i) not in inside]
    return out


def piece_outline(cells):
    return outline(*cells[0]) if len(cells) == 1 else joined(cells)


def inset(loop, by):
    """The outline moved in by `by` mm (on the outer sphere), each corner along its mitre."""
    out = []
    n = len(loop)
    for k, p in enumerate(loop):
        a, b = loop[k - 1], loop[(k + 1) % n]
        n1 = unit(cross(p, sub(p, a)))                 # left of the way in
        n2 = unit(cross(p, sub(b, p)))                 # left of the way out
        m = add(n1, n2)
        m = scale(m, min(2.0, 1.0 / max(1e-9, 1.0 + dot(n1, n2))))
        out.append(unit(add(p, m, by / RO)))
    return out


def narrowest(loop):
    """The thinnest place of an outline, mm on the outer sphere: the
    least distance between two points of it that are far apart the way
    round, which is a neck or the wall between two sockets."""
    n = len(loop)
    step = [dist(loop[k], loop[(k + 1) % n]) for k in range(n)]
    total = sum(step)
    run = [0.0]
    for s in step:
        run.append(run[-1] + s)
    best = math.inf
    for a in range(n):
        for b in range(a + 2, n):
            d = dist(loop[a], loop[b])
            way = run[b] - run[a]
            if min(way, total - way) > 3.0 * d:
                best = min(best, d)
    return best * RO


# -- a piece as a mesh ---------------------------------------------------

def triangulate(loop):
    """The piece's face on the unit sphere as triangles: the outline's
    points and as many inside as keep every facet's edges under FACET.
    The outline is flattened about its middle (a gnomonic projection,
    in which great circles are straight), clipped into ears, its long
    inside edges halved and the lot flipped to Delaunay, so the facets
    are fat. Returns the points (the outline's first, in order) and
    the triangles, anticlockwise seen from outside."""
    c = unit(tuple(sum(p[k] for p in loop) for k in range(3)))
    e1 = unit(cross((0.0, 0.0, 1.0), c))
    e2 = cross(c, e1)
    flat = lambda p: (dot(p, e1) / dot(p, c), dot(p, e2) / dot(p, c))
    pts = list(loop)
    uv = [flat(p) for p in pts]
    n = len(loop)
    area2 = lambda a, b, d: (uv[b][0] - uv[a][0]) * (uv[d][1] - uv[a][1]) - (uv[b][1] - uv[a][1]) * (uv[d][0] - uv[a][0])
    assert sum(uv[k - 1][0] * uv[k][1] - uv[k][0] * uv[k - 1][1] for k in range(n)) > 0, "outline is clockwise"

    # ears
    eps = 1e-12
    left = list(range(n))
    tris = []
    while len(left) > 3:
        best = None
        for k in range(len(left)):
            a, b, d = left[k - 1], left[k], left[(k + 1) % len(left)]
            s = area2(a, b, d)
            if s <= eps:
                continue
            if any(q not in (a, b, d) and area2(a, b, q) >= -eps and area2(b, d, q) >= -eps and area2(d, a, q) >= -eps for q in left):
                continue
            # the fattest ear: the one whose new edge is shortest for its area
            fat = s / (dist(pts[a], pts[d]) ** 2)
            if best is None or fat > best[0]:
                best = (fat, k)
        assert best, "no ear: the outline crosses itself"
        k = best[1]
        tris.append((left[k - 1], left[k], left[(k + 1) % len(left)]))
        del left[k]
    tris.append(tuple(left))

    tri = dict(enumerate(tris))
    half = {}
    for t, (a, b, d) in tri.items():
        half[(a, b)] = half[(b, d)] = half[(d, a)] = t
    count = [len(tri)]

    def put(a, b, d):
        t = count[0]
        count[0] += 1
        tri[t] = (a, b, d)
        half[(a, b)] = half[(b, d)] = half[(d, a)] = t

    def take(t):
        a, b, d = tri.pop(t)
        for e in ((a, b), (b, d), (d, a)):
            del half[e]

    def third(t, u, v):
        return next(q for q in tri[t] if q != u and q != v)

    def in_circle(a, b, d, q):
        ax, ay = uv[a][0] - uv[q][0], uv[a][1] - uv[q][1]
        bx, by = uv[b][0] - uv[q][0], uv[b][1] - uv[q][1]
        dx, dy = uv[d][0] - uv[q][0], uv[d][1] - uv[q][1]
        return ((ax * ax + ay * ay) * (bx * dy - by * dx) - (bx * bx + by * by) * (ax * dy - ay * dx)
                + (dx * dx + dy * dy) * (ax * by - ay * bx))

    def settle(stack):
        while stack:
            u, v = stack.pop()
            if (u, v) not in half or (v, u) not in half:
                continue
            c3, d3 = third(half[(u, v)], u, v), third(half[(v, u)], u, v)
            if in_circle(u, v, c3, d3) > 1e-14 and area2(c3, u, d3) > eps and area2(c3, d3, v) > eps:
                take(half[(u, v)])
                take(half[(v, u)])
                put(c3, u, d3)
                put(c3, d3, v)
                stack += [(u, d3), (d3, v), (v, c3), (c3, u)]

    settle([e for e in list(half)])
    limit = FACET / RO
    while True:
        longest = max(((dist(pts[u], pts[v]), u, v) for (u, v) in half if (v, u) in half and u < v), default=None)
        if not longest or longest[0] <= limit:
            break
        _, u, v = longest
        m = len(pts)
        pts.append(unit(add(pts[u], pts[v])))
        uv.append(flat(pts[m]))
        c3, d3 = third(half[(u, v)], u, v), third(half[(v, u)], u, v)
        take(half[(u, v)])
        take(half[(v, u)])
        put(u, m, c3)
        put(m, v, c3)
        put(v, m, d3)
        put(m, u, d3)
        settle([(u, c3), (c3, v), (v, d3), (d3, u), (m, c3), (m, d3)])
    return pts, list(tri.values())


def middle(loop):
    return unit(tuple(sum(p[k] for p in loop) for k in range(3)))


def back(loop):
    """How far from the ball's centre a piece's flat back lies: where
    the plane square to its middle touches the inner sphere at the
    outline's lowest point, so the back is inside the shell everywhere
    and the wall is WALL thick at that point."""
    c = middle(loop)
    return min(dot(p, c) for p in loop) * RI


def shell(loop, turn=lambda p: p):
    """The piece as a closed mesh: its face at the outer radius, a
    flat back, and a radial wall round the outline between the two.
    The back is flat so the piece lies on the bed with nothing over
    thin air (the print queue's slicer has no supports, and a shell
    curved inside as well as out would be a shallow dome over the
    bed); it is inside the ball, where nobody sees it. Each piece is
    in its own cone from the ball's centre, so thickening it inward
    takes nothing from a neighbour."""
    pts, tris = triangulate(loop)
    n, m = len(loop), len(pts)
    c, h = middle(loop), back(loop)
    vertices = [turn(scale(p, RO)) for p in pts] + [turn(scale(p, h / dot(p, c))) for p in pts]
    triangles = [list(t) for t in tris] + [[t[0] + m, t[2] + m, t[1] + m] for t in tris]
    for k in range(n):
        k1 = (k + 1) % n
        triangles += [[k, k + m, k1 + m], [k, k1 + m, k1]]
    return vertices, triangles


def mesh_volume(vertices, triangles):
    return sum(dot(vertices[a], cross(vertices[b], vertices[c])) for a, b, c in triangles) / 6.0


def flat_pose(loop):
    """A turn that lays the piece face up on the bed: its middle along
    +z, north away from the viewer, then dropped until it rests."""
    c = middle(loop)
    e1 = unit(cross((0.0, 0.0, 1.0), c))
    e2 = cross(c, e1)
    low = back(loop)
    return lambda p: (dot(p, e1), dot(p, e2), dot(p, c) - low)


def lean(loop):
    """The most the piece's wall leans out from upright, degrees, as it lies on its back."""
    c = middle(loop)
    return max(math.degrees(math.acos(min(1.0, dot(p, c)))) for p in loop)


def glyphs(text, pix, turn=0):
    """`text` in the pixel font as closed outlines, pixels `pix` mm,
    centred on the origin, then turned `turn` degrees (0 or a quarter
    turn either way).
    Each outline runs with the groove on its left; the holes inside a
    glyph (the eye of a 6) run the other way and are counted, since
    their islands are left uncut. Returns the outlines and the count."""
    cells = set()
    for i, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    cells.add((4 * i + c, 4 - r))
    # every pixel side with the groove on one side and the back on the other, the groove on its left
    nxt = {}
    for x, y in cells:
        for (a, b), out in ((((x, y), (x + 1, y)), (x, y - 1)), (((x + 1, y), (x + 1, y + 1)), (x + 1, y)),
                            (((x + 1, y + 1), (x, y + 1)), (x, y + 1)), (((x, y + 1), (x, y)), (x - 1, y))):
            if out not in cells:
                nxt[a] = b
    loops = []
    while nxt:
        start = next(iter(nxt))
        loop, q = [start], nxt.pop(start)
        while q != start:
            loop.append(q)
            q = nxt.pop(q)
        keep = [loop[k] for k in range(len(loop))
                if (loop[k][0] - loop[k - 1][0]) * (loop[(k + 1) % len(loop)][1] - loop[k][1])
                != (loop[k][1] - loop[k - 1][1]) * (loop[(k + 1) % len(loop)][0] - loop[k][0])]
        loops.append(keep)
    area = lambda lp: sum(lp[k - 1][0] * lp[k][1] - lp[k][0] * lp[k - 1][1] for k in range(len(lp))) / 2
    holes = sum(1 for lp in loops if area(lp) < 0)
    xs = [q[0] for lp in loops for q in lp]
    ys = [q[1] for lp in loops for q in lp]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    c, s_ = round(math.cos(math.radians(turn))), round(math.sin(math.radians(turn)))
    out = [[(pix * (c * (x - cx) - s_ * (y - cy)), pix * (s_ * (x - cx) + c * (y - cy))) for x, y in lp] for lp in loops]
    return out, holes


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / max(1e-12, ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def inside2(p, poly):
    c = False
    for k in range(len(poly)):
        a, b = poly[k - 1], poly[k]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def place_label(text, poly, crown):
    """Where the label goes on a piece's top, seen from above: within
    FLAT of the crown (the dome's highest point), the place and quarter
    turn, upright first, that keeps it furthest from the edge, at the
    largest pixel that keeps MARGIN. Returns its outlines, their holes,
    the clearance, the pixel, the turn, and how far the dome falls
    below the crown at the label's furthest corner."""
    for pix in PIXELS:
        best = None
        for turn in (0, 90, -90):
            loops, holes = glyphs(text, pix, turn)
            pts = [q for lp in loops for a, b in zip(lp, lp[1:] + lp[:1])
                   for q in (a, ((2 * a[0] + b[0]) / 3, (2 * a[1] + b[1]) / 3), ((a[0] + 2 * b[0]) / 3, (a[1] + 2 * b[1]) / 3))]
            for gx in range(-20, 21):
                for gy in range(-20, 21):
                    at = (crown[0] + FLAT * gx / 20, crown[1] + FLAT * gy / 20)
                    moved = [(at[0] + x, at[1] + y) for x, y in pts]
                    far = max(math.hypot(q[0] - crown[0], q[1] - crown[1]) for q in moved)
                    if far > FLAT or not all(inside2(q, poly) for q in moved):
                        continue
                    room = min(seg_dist(q, poly[k - 1], poly[k]) for q in moved for k in range(len(poly)))
                    score = room - (0.3 if turn else 0.0)            # upright unless turning buys a third of a millimetre
                    if room >= MARGIN and (best is None or score > best[0]):
                        sag = RO - math.sqrt(RO * RO - far * far)
                        best = (score, [[(at[0] + x, at[1] + y) for x, y in lp] for lp in loops], holes, room, pix, turn, sag)
        if best:
            return best[1:]
    raise SystemExit(f"no room for the label {text!r}")


def engrave(part, labels, name):
    """Each label cut down into its piece's top from a sketch DEPTH
    under the dome at the label's corner furthest from the crown, so
    every groove is at least DEPTH deep: (outlines, holes, the height
    of that corner) a label. The
    sketch's regions come largest first; the last `holes` of them are
    the islands in the glyphs' eyes (a 0 or a 6), left uncut. No two
    outlines touch, which keeps the region finder out of trouble:
    overlapping slots, as stroke fonts are drawn, made it fail."""
    for k, (loops, holes, top) in enumerate(labels):
        s = part.sketch("top", round(top - DEPTH, 4), f"{name} {k + 1}")
        for lp in loops:
            part.polygon(s, [(round(x, 4), round(y, 4)) for x, y in lp])
        regions = next(q["regions"] for q in part.report()["sketches"] if q["feature"] == s)
        part.extrude(s, DEPTH + 1.0, profiles=list(range(regions - holes)), op="remove", name=f"{name} {k + 1}")


def groove_area(loops):
    """The area a label's grooves take from the back: its outlines' signed areas, the eyes' islands counting against."""
    return sum(sum(lp[k - 1][0] * lp[k][1] - lp[k][0] * lp[k - 1][1] for k in range(len(lp))) / 2 for lp in loops)


def top_outline(loop, at):
    """The piece's top seen from above as it lies on the plate: the outline at the outer radius as `flat_pose` lays it, moved to `at`."""
    pose = flat_pose(loop)
    return [(pose(scale(p, RO))[0] + at[0], pose(scale(p, RO))[1] + at[1]) for p in loop]


def picture(path, loops, eye, size=900):
    """The ball as a flat drawing, seen from far off along `eye`:
    every piece that faces the viewer as a filled outline, its hue
    from its longitude and its shade from its latitude, a colour to a
    piece, as on a ball whose pieces are each made in one colour."""
    d = unit(eye)
    e1 = unit(cross((0.0, 0.0, 1.0), d))
    e2 = cross(d, e1)
    k = size * 0.47
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">',
           f'<rect width="{size}" height="{size}" fill="#ffffff"/>',
           f'<circle cx="{size / 2}" cy="{size / 2}" r="{k:.1f}" fill="#2a2a2a"/>']
    seen = []
    for loop in loops:
        c = unit(tuple(sum(p[q] for p in loop) for q in range(3)))
        if dot(c, d) > 0.02:
            seen.append((dot(c, d), c, loop))
    for _, c, loop in sorted(seen, key=lambda s: s[0]):
        pts = []
        for p in loop:
            x, y = dot(p, e1), dot(p, e2)
            if dot(p, d) < 0.0:                         # round the limb: held on the ball's edge
                r = math.hypot(x, y)
                x, y = x / r, y / r
            pts.append(f"{size / 2 + k * x:.1f},{size / 2 - k * y:.1f}")
        hue = math.degrees(math.atan2(c[1], c[0])) % 360.0
        lat = math.asin(c[2])
        light = 52.0 - 26.0 * math.sin(lat) if lat > 0 else 52.0 - 34.0 * math.sin(lat)
        out.append(f'<polygon points="{" ".join(pts)}" fill="hsl({hue:.0f},85%,{light:.0f}%)"/>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


def name_of(j, i):
    return f"row {j + 1} piece {i + 1}"


def instance(studio, body, name, rx=0.0, rz=0.0):
    return {"type": "add_instance", "studio": studio, "body": body, "name": name, "fixed": True,
            "placement": {"position": {"x": 0.0, "y": 0.0, "z": 0.0}, "rotation": {"x": rx, "y": 0.0, "z": rz}}}


def main():
    os.makedirs(os.path.join(OUT, "pieces"), exist_ok=True)
    path = os.path.join(OUT, "puzzle_sphere.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "puzzle_sphere"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Jigsaw puzzle on a sphere"},
                               {"type": "rename_tab", "tab": 1, "name": "sector"},
                               {"type": "add_part_studio", "name": "plate"},
                               {"type": "add_assembly", "name": "sphere"},
                               *[{"type": "add_part_studio", "name": f"fit {gap:g}"} for gap in GAPS]]})
    sector, plate = Part(mcp, 1, "sector"), Part(mcp, 2, "plate")
    fit_tabs = [Part(mcp, 4 + g, f"fit {gap:g}") for g, gap in enumerate(GAPS)]
    r3 = lambda v: {"x": round(v[0], 6), "y": round(v[1], 6), "z": round(v[2], 6)}

    thinnest, _ = choose_signs()
    print(f"knobs turned from the alternating pattern: {sorted(SIGNS)}; thinnest place {thinnest:.2f} mm")
    pieces, loops, labels = [], [], []
    shelf = [0.0, 0.0, 0.0]                        # the plate filled in rows from the top left: x, y, the row's depth
    for name, label, cells in pieces_of():
        plain = piece_outline(cells)
        loop = inset(plain, GAP / 2)
        thin = narrowest(loop)
        tilt = lean(loop)
        loops.append(loop)
        vertices, triangles = shell(loop)
        volume = mesh_volume(vertices, triangles)
        density = {"name": MATERIAL[0], "density": MATERIAL[1]}
        f = sector.feature({"type": "add_mesh", "vertices": [r3(v) for v in vertices], "triangles": triangles, "name": name})
        sector.apply({"type": "rename_part", "source": f, "name": name}, {"type": "set_part_material", "source": f, "material": density})
        pose = flat_pose(loop)
        foot = top_outline(loop, (0.0, 0.0))
        xs, ys = [q[0] for q in foot], [q[1] for q in foot]
        if shelf[0] and shelf[0] + max(xs) - min(xs) > PLATE:
            shelf[:] = [0.0, shelf[1] - shelf[2] - SPACE, 0.0]
        at = (shelf[0] - min(xs), shelf[1] - max(ys))
        shelf[0] += max(xs) - min(xs) + SPACE
        shelf[2] = max(shelf[2], max(ys) - min(ys))
        laid, _ = shell(loop, lambda p: add(pose(p), (at[0], at[1], 0.0)))
        top = RO - back(loop)
        segs, holes, room, tall, turn, sag = place_label(label, top_outline(loop, at), at)
        labels.append((segs, holes, top - sag))
        f = plate.feature({"type": "add_mesh", "vertices": [r3(v) for v in laid], "triangles": triangles, "name": name})
        plate.apply({"type": "rename_part", "source": f, "name": name}, {"type": "set_part_material", "source": f, "material": density})
        c = unit(tuple(sum(p[q] for p in loop) for q in range(3)))
        pieces.append({"name": name, "cells": [[j + 1, i + 1] for j, i in cells], "volume": volume, "narrowest": thin, "lean": tilt,
                       "label": label, "label_room": room, "label_height": tall, "label_turn": turn, "label_area": groove_area(segs),
                       "label_sag": sag, "label_crown": [at[0], at[1], top],
                       "back": back(loop), "plate_triangles": len(triangles),
                       "outline_points": len(loop), "triangles": len(triangles),
                       "centre": [math.degrees(math.atan2(c[1], c[0])), math.degrees(math.asin(c[2]))]})
        print(f"{name}: {volume / 1000:.3f} cm3, {len(loop)} points round, {len(triangles)} triangles, thinnest {thin:.2f} mm, "
              f"{RO - back(loop):.1f} thick at the middle, the wall leaning {tilt:.0f} deg on the bed")
        assert thin > 1.5, f"{name} is {thin:.2f} mm at its thinnest"
        assert tilt < LEAN, f"{name}'s wall leans {tilt:.0f} deg on the bed"

    # The fit plates: the first two pieces of the first two rows, which
    # meet each other on four edges, a plate of the four at each gap.
    fits, fit_labels = [], [[] for _ in GAPS]
    for g, gap in enumerate(GAPS):
        fit = fit_tabs[g]
        for k, (j, i) in enumerate(((1, 0), (1, 1), (0, 0), (0, 1))):
            loop = inset(outline(j, i), gap / 2)
            pose = flat_pose(loop)
            at = ((k % 2) * PITCH, -(k // 2) * PITCH)
            laid, triangles = shell(loop, lambda p: add(pose(p), (at[0], at[1], 0.0)))
            name = f"gap {gap:g}, {name_of(j, i)}"
            label = f"{j}{i + 1}"
            top = RO - back(loop)
            segs, holes, room, tall, turn, sag = place_label(label, top_outline(loop, at), at)
            fit_labels[g].append((segs, holes, top - sag))
            f = fit.feature({"type": "add_mesh", "vertices": [r3(v) for v in laid], "triangles": triangles, "name": name})
            fit.apply({"type": "rename_part", "source": f, "name": name})
            fits.append({"name": name, "gap": gap, "tab": f"fit {gap:g}", "row": j + 1, "piece": i + 1, "volume": mesh_volume(laid, triangles),
                         "label": label, "label_room": room, "label_height": tall, "label_turn": turn,
                         "label_area": groove_area(segs), "label_sag": sag,
                         "label_crown": [at[0], at[1], top],
                         "triangles": len(triangles)})

    for p in pieces:
        print(f"{p['name']}: label {p['label']} at {p['label_height']:.2f} pixels, turned {p['label_turn']}, {p['label_room']:.1f} from the edge")
    for p in fits:
        print(f"{p['name']}: label {p['label']!r} at {p['label_height']:.2f} pixels, turned {p['label_turn']}, {p['label_room']:.1f} from the edge")
    engrave(plate, labels, "label")
    for fit, these in zip(fit_tabs, fit_labels):
        engrave(fit, these, "label")
    for p, count in ((sector, len(pieces)), (plate, len(pieces))) + tuple((fit, 4) for fit in fit_tabs):
        r = p.report()
        bad = [f["name"] for f in r["features"] if f.get("error")]
        assert not bad, bad
        assert len(r["bodies"]) == count, len(r["bodies"])

    # The ball: the sector five times round, and the same turned over.
    ops = []
    for s in range(SECTORS):
        for half, rx in (("north", 0.0), ("south", 180.0)):
            for k, p in enumerate(pieces):
                ops.append(instance(1, k, f"{half} {s + 1}, {p['name']}", rx=rx, rz=s * SECTOR))
    mcp.call("apply", {"ops": ops, "tab": 3})

    whole = 4.0 / 3.0 * math.pi * (RO ** 3 - RI ** 3)
    made = 2 * SECTORS * sum(p["volume"] for p in pieces)
    print(f"{2 * SECTORS * len(pieces)} pieces of {len(pieces)} shapes; the shell is {whole / 1000:.2f} cm3, the pieces {made / 1000:.2f} cm3 "
          f"(the backs are flat); {made / 1000 * MATERIAL[1]:.0f} g of {MATERIAL[0]}")

    print(mcp.call("export", {"tab": 2, "format": "stl", "path": os.path.join(OUT, "sector_plate.stl")}))
    for g, gap in enumerate(GAPS):
        print(mcp.call("export", {"tab": 4 + g, "format": "stl", "path": os.path.join(OUT, f"fit_{gap:g}.stl")}))
    for p in pieces:
        mcp.call("export", {"tab": 2, "format": "stl", "body": p["name"],
                            "path": os.path.join(OUT, "pieces", p["name"].replace(" ", "_") + ".stl")})
    shot = lambda tab, view, name, w=1400, h=1400, **more: mcp.call(
        "screenshot", {"tab": tab, "view": view, "width": w, "height": h, "path": os.path.join(OUT, name), **more})
    shot(3, "0.75,-0.55,0.45", "sphere.png")
    shot(1, "0.8,0.6,0.45", "sector.png")
    shot(2, "top", "plate.png", 1600, 900)
    shot(4, "0.2,-0.5,1", "fit_plate.png", 1200, 900)
    shot(2, "0.3,-1,0.35", "plate_side.png", 1600, 900)
    shot(3, "0.75,-0.55,0.45", "sphere_cut.png", section="y:0")
    ball = [[turn(rot_z(p, s * SECTOR)) for p in loop] for s in range(SECTORS) for turn in (lambda p: p, flip_x) for loop in loops]
    # flip_x after the turn about z is the same set of pieces as the assembly's (z turn after the flip), counted the other way round
    picture(os.path.join(OUT, "sphere.svg"), ball, (0.75, -0.55, 0.45))
    picture(os.path.join(OUT, "pole.svg"), ball, (0.12, -0.1, 1.0))
    picture(os.path.join(OUT, "equator.svg"), ball, (1.0, -0.3, 0.0))

    numbers = {"diameter": DIAMETER, "wall": WALL, "sectors": SECTORS, "rows": list(ROWS), "lats": list(LATS), "gap": GAP,
               "head_r": HEAD_R, "neck": NECK, "waist": WAIST, "reach": REACH, "facet": FACET, "pitch": PITCH, "joins": [[[j + 1, i + 1] for j, i in cells] for cells in JOINS],
               "gaps": list(GAPS), "lean": LEAN, "pixels": list(PIXELS), "depth": DEPTH, "flat": FLAT, "margin": MARGIN,
               "shell_volume": whole, "pieces_volume": made, "pieces": pieces, "fits": fits}
    with open(os.path.join(OUT, "puzzle_sphere.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    mcp.close()


if __name__ == "__main__":
    main()
