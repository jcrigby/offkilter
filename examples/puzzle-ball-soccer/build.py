"""The keyed puzzle ball as a soccer ball: a truncated icosahedron,
twelve pentagons and twenty hexagons, 150 mm across, the size of a
mini ball. Everything else is `examples/puzzle-ball-keyed`'s, whose
script this one runs with another polyhedron and sizes to suit: a
hollow shell, a jigsaw knob on each of the ninety edges that belongs
to the later of its two pieces, one continuous seam from corner to
corner, a magnet beside every knob and a steel disc beside every
socket, one order of assembly from the bottom pentagon up, and the top
pentagon the key. Pentagons walnut, hexagons maple.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-soccer/build.py       # the document, the STLs, pictures, numbers
    cargo test -p ok-render --test puzzle_ball_soccer  # what CI runs

Millimetres. The softball-sized ball could not be cut this way: its
edges would be 20 mm at the surface and the knobs are 9 deep. So the
ball is as big as it has to be for the edges to be about what the
dodecahedron's were. Frame: the ball's centre is the origin, a
pentagon straight below (piece 1) and one straight above (piece 32).
Every piece is drawn in its own studio about +z with its flat inside
face down: a pentagon's is 55 from the centre, a hexagon's 53.6, since
a hexagon's middle is nearer the centre than a pentagon's.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("puzzle_ball_keyed", os.path.join(os.path.dirname(HERE), "puzzle-ball-keyed", "build.py"))
keyed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(keyed)
add, sub, mul, dot, cross, unit = keyed.add, keyed.sub, keyed.mul, keyed.dot, keyed.cross, keyed.unit

OUT = os.path.join(HERE, "out")

R = 75.0                    # the ball's radius: 150 across, a size 1 ball more or less
SHELL = 20.0                # through a pentagon's middle; a hexagon's is 21.4
PHI = (1 + math.sqrt(5)) / 2
PENTAGON = math.sqrt((125 + 41 * math.sqrt(5)) / 10) / 2     # how far a pentagon's plane is from the centre, in edges: 2.327
HEXAGON = math.sqrt(3) * (3 + math.sqrt(5)) / 4              # and a hexagon's: 2.267
EDGE = (R - SHELL) / PENTAGON                                # the inside edge: 23.6, and 30.9 at the surface
WOODS = {5: ("black walnut", 0.61), 6: ("hard maple", 0.70)}
DISC_R = 62.5               # the discs' middles from the centre: the walls run from 57.4 out, and the seams start 7 under the surface, at 68
PITCH = 92.0                # the print layout's grid


def truncated_icosahedron():
    """Its sixty corners with the edge EDGE long, its 32 faces as
    corners anticlockwise from outside, a pentagon on -z first and one
    on +z last among the pentagons' own axes, and each face's frame
    (u, w, normal) with how far its plane is from the centre."""
    # An icosahedron with a corner on each pole: every edge of it gives
    # two corners, a third of the way from each end.
    ring = math.atan(0.5)
    ico = [(0.0, 0.0, 1.0), (0.0, 0.0, -1.0)]
    for k in range(5):
        for lat, turn in ((ring, 0.0), (-ring, 36.0)):
            a = math.radians(72.0 * k + turn)
            ico.append((math.cos(lat) * math.cos(a), math.cos(lat) * math.sin(a), math.sin(lat)))
    side = min(math.dist(ico[0], q) for q in ico[1:])
    edges = [(i, j) for i in range(12) for j in range(12) if i != j and abs(math.dist(ico[i], ico[j]) - side) < 1e-9]
    scale = 3 * EDGE / side
    verts, index = [], {}
    for i, j in edges:
        index[(i, j)] = len(verts)                        # the corner on this edge nearer i
        verts.append(mul(add(mul(ico[i], 2 / 3), mul(ico[j], 1 / 3)), scale))
    faces = []
    for i in range(12):                                   # a pentagon where each corner was cut off
        faces.append([index[(i, j)] for a, j in edges if a == i])
    for i in range(12):                                   # a hexagon for each triangle
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if (i, j) in index and (j, k) in index and (i, k) in index:
                    faces.append([index[(i, j)], index[(j, i)], index[(j, k)], index[(k, j)], index[(k, i)], index[(i, k)]])
    frames, rho = [], []
    for f in faces:
        middle = mul([sum(verts[v][c] for v in f) for c in range(3)], 1 / len(f))
        n = unit(middle)
        u = unit(cross((0.3, 0.5, 0.8), n)) if abs(dot(unit((0.3, 0.5, 0.8)), n)) < 0.9 else unit(cross((1.0, 0.0, 0.0), n))
        w = cross(n, u)
        f.sort(key=lambda v: math.atan2(dot(sub(verts[v], middle), w), dot(sub(verts[v], middle), u)))    # anticlockwise from outside
        frames.append((u, w, n))
        rho.append(math.sqrt(dot(middle, middle)))
    return verts, faces, frames, rho


def main():
    verts, faces, frames, rho = truncated_icosahedron()
    assert len(verts) == 60 and sorted(len(f) for f in faces) == [5] * 12 + [6] * 20
    assert all(abs(r - EDGE * (PENTAGON if len(f) == 5 else HEXAGON)) < 1e-9 for f, r in zip(faces, rho))
    # The keyed ball's script, with this ball's sizes in place of the
    # dodecahedron's. The knob and the seam are drawn as they are
    # there, in the plane through an edge's middle: at the surface they
    # are 1.31 times that here, not 1.45.
    keyed.R, keyed.EDGE, keyed.TOP, keyed.R_OUT = R, EDGE, R + 2.0, R + 8.0
    keyed.DISC_R, keyed.PITCH = DISC_R, PITCH
    keyed.main(OUT=OUT, shape={
        "verts": verts, "faces": faces, "frames": frames, "rho": rho, "wood": [WOODS[len(f)] for f in faces],
        "stem": "puzzle_ball_soccer", "title": "Puzzle ball, soccer: thirty-two jigsaw pieces in one order",
        "part_in": ("sixteen in", 16), "columns": 6, "shell": SHELL})


if __name__ == "__main__":
    main()
