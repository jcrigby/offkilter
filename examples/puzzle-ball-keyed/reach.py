"""What a three-axis router leaves on the puzzle ball's pieces, and
whether the pieces still go together with that left on: every piece
of `examples/puzzle-ball-keyed` (or of `examples/puzzle-ball-soccer`)
cut from a board in two set-ups with one ball-nose bit, the outside
face down and then the outside face up, the bit coming straight down
each time.

    python3 examples/puzzle-ball-keyed/build.py        # the pieces, first
    python3 examples/puzzle-ball-keyed/reach.py        # out/reach.json, out/reach.png
    python3 examples/puzzle-ball-keyed/reach.py examples/puzzle-ball-soccer

A piece is read from its STL as columns on a square grid: where a
vertical line goes into the wood and comes out of it. The bit is a
ball on a straight shank of its own diameter. From above it can come
down at any place until the ball or the shank touches the piece, and
the wood it cannot take away is what lies under the lowest the ball's
surface ever gets; the same from below; and wood that is under wood
both ways (an undercut either way up) stays as well. What is left is
then put where the piece sits in the ball and tried against each
neighbour as that neighbour is cut: anything of one inside the other
is wood to be pared off by hand, or a seam to be redrawn.

Not in it: the bit's holder (how far into the board each set-up has
to cut wood that the piece keeps is given, to choose a bit by: its
cutting length is that and half its diameter), the magnet holes, which lie square to the walls and
are drilled in a jig, how the piece is held, and tear-out. Needs
numpy and Pillow, which the example builds do not.
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))

BIT_D = 3.175               # the ball-nose bit: 1/8 inch, the smallest that is long enough in wood. A guess at a bit not yet bought
CELL = 0.1                  # the grid: what is left is known to about this
THIN = 0.05                 # wood left thinner than this is not counted: it is the grid's own roughness
FAR = 1.0e6


def read_stl(path):
    """A binary STL's triangles, (n, 3, 3)."""
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack("<I", data[80:84])[0]
    rec = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)
    return rec["v"].astype(np.float64)


def columns(tris, origin, shape):
    """Where the vertical line through each cell's middle goes through
    the mesh: for every cell its crossings, lowest first, as rows of
    one array padded with nan, and how many there are."""
    nx, ny = shape
    cells, heights = [], []
    for a, b, c in tris:
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-12:
            continue                                      # a wall seen edge on
        lo = np.floor((np.minimum(np.minimum(a, b), c)[:2] - origin) / CELL - 0.5).astype(int) + 1
        hi = np.floor((np.maximum(np.maximum(a, b), c)[:2] - origin) / CELL - 0.5).astype(int)
        lo, hi = np.maximum(lo, 0), np.minimum(hi, (nx - 1, ny - 1))
        if lo[0] > hi[0] or lo[1] > hi[1]:
            continue
        ix, iy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1), indexing="ij")
        x, y = origin[0] + (ix + 0.5) * CELL, origin[1] + (iy + 0.5) * CELL
        wa = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
        wb = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
        wc = 1.0 - wa - wb
        inside = (wa > 0) & (wb > 0) & (wc > 0)
        cells.append((ix[inside] * ny + iy[inside]).ravel())
        heights.append((wa * a[2] + wb * b[2] + wc * c[2])[inside].ravel())
    cells, heights = np.concatenate(cells), np.concatenate(heights)
    order = np.lexsort((heights, cells))
    cells, heights = cells[order], heights[order]
    count = np.bincount(cells, minlength=nx * ny)
    first = np.concatenate(([0], np.cumsum(count)[:-1]))
    rank = np.arange(len(cells)) - first[cells]
    crossings = np.full((nx * ny, count.max()), np.nan)
    crossings[cells, rank] = heights
    return crossings, count


def disc(radius):
    """The ball seen from above: the cells under it and how far its
    surface is above its lowest point over each."""
    k = int(radius / CELL)
    out = []
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            d2 = (i * i + j * j) * CELL * CELL
            if d2 <= radius * radius:
                out.append((i, j, radius - np.sqrt(radius * radius - d2)))
    return k, out


def swept(height, radius, floor):
    """From above: `height` is the top of the wood over each cell
    (`floor` where there is none). The lowest the bit's tip gets at
    each place, and under it the lowest its surface ever is: the top
    of what is left."""
    k, cells = disc(radius)
    pad = np.pad(height, k, constant_values=floor)
    nx, ny = height.shape
    tip = np.full(pad.shape, floor)
    for i, j, h in cells:                                 # the tip over (x, y) clears the wood under every part of the ball
        src = pad[max(i, 0):pad.shape[0] + min(i, 0), max(j, 0):pad.shape[1] + min(j, 0)]
        dst = tip[max(-i, 0):pad.shape[0] + min(-i, 0), max(-j, 0):pad.shape[1] + min(-j, 0)]
        np.maximum(dst, src - h, out=dst)
    left = np.full(pad.shape, FAR)
    for i, j, h in cells:
        src = tip[max(i, 0):pad.shape[0] + min(i, 0), max(j, 0):pad.shape[1] + min(j, 0)]
        dst = left[max(-i, 0):pad.shape[0] + min(-i, 0), max(-j, 0):pad.shape[1] + min(-j, 0)]
        np.minimum(dst, src + h, out=dst)
    return tip[k:k + nx, k:k + ny], left[k:k + nx, k:k + ny]


class Piece:
    """One piece as it is cut: on its flat inside face, z up through
    the outside. `top` and `bottom` bound what is left in each column
    after both set-ups; `wood` is how much of the column the piece
    itself fills, `spare` the small boxes of wood that are left and
    are not the piece, `shut` which of them have the piece both over
    and under them."""

    def __init__(self, tris, radius, holes=()):
        lo, hi = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
        margin = 2 * radius + 4 * CELL
        self.origin = lo[:2] - margin - 0.0137            # off the mesh's own lines
        self.shape = tuple(np.ceil((hi[:2] - lo[:2] + 2 * margin) / CELL).astype(int))
        self.z = (lo[2], hi[2])
        crossings, count = columns(tris, self.origin, self.shape)
        self.odd = int((count % 2 == 1).sum())
        count = count - count % 2                         # a line that only grazes: its last crossing dropped
        solid = count > 0
        flat = crossings.reshape(-1, crossings.shape[1])
        rows = np.arange(len(flat))
        under = np.where(solid, flat[rows, 0], FAR)
        over = np.where(solid, flat[rows, np.maximum(count - 1, 0)], -FAR)
        wood = np.zeros(len(flat))
        for c in range(0, crossings.shape[1] - 1, 2):
            pair = (count > c + 1)
            wood += np.where(pair, np.nan_to_num(flat[:, c + 1] - flat[:, c]), 0.0)
        self.solid = solid.reshape(self.shape)
        self.under, self.over, self.wood = under.reshape(self.shape), over.reshape(self.shape), wood.reshape(self.shape)
        self.crossings, self.count = crossings, count
        # Outside up: the bit from above. Outside down: the same, the
        # piece turned over.
        floor = lo[2] - 3 * radius
        tip, self.top = swept(np.where(self.solid, self.over, floor), radius, floor)
        self.reach_up = float(hi[2] - self.top[self.solid].min())     # the lowest the bit's surface goes where there is wood under it
        roof = -(hi[2] + 3 * radius)
        tip, bottom = swept(np.where(self.solid, -self.under, roof), radius, roof)
        self.bottom = -bottom
        self.reach_down = float(self.bottom[self.solid].max() - lo[2])
        # What stands after both set-ups and is not the piece, as small
        # boxes; the magnet holes, which no set-up here drills, left out.
        ii, jj = np.nonzero(np.minimum(self.top, hi[2]) - np.maximum(self.bottom, lo[2]) - self.wood > THIN)
        pts, shut = [], []
        for i, j in zip(ii, jj):
            zs = np.arange(self.bottom[i, j] + CELL / 2, self.top[i, j], CELL)
            cr = crossings[i * self.shape[1] + j, :count[i * self.shape[1] + j]]
            at = np.searchsorted(cr, zs)
            air = at % 2 == 0
            pts.append(np.stack([np.full(air.sum(), self.origin[0] + (i + 0.5) * CELL), np.full(air.sum(), self.origin[1] + (j + 0.5) * CELL), zs[air]], axis=1))
            shut.append((at[air] > 0) & (at[air] < len(cr)))
        pts, shut = np.concatenate(pts), np.concatenate(shut)
        keep = np.ones(len(pts), dtype=bool)
        for at, out, r, depth in holes:
            rel = pts - at
            along = -(rel @ out)
            off = np.linalg.norm(rel + np.outer(along, out), axis=1)
            keep &= ~((along > -0.5) & (along < depth + 2 * CELL) & (off < r + 2 * CELL))
        self.spare, self.shut = pts[keep], shut[keep]
        self.left = np.zeros(self.shape)
        np.add.at(self.left, (np.floor((self.spare[:, 0] - self.origin[0]) / CELL).astype(int), np.floor((self.spare[:, 1] - self.origin[1]) / CELL).astype(int)), CELL)
        self.left[self.left < THIN] = 0.0

    def cut(self, x, y, z):
        """Whether each point is in the piece as it is cut."""
        i = np.floor((x - self.origin[0]) / CELL).astype(int)
        j = np.floor((y - self.origin[1]) / CELL).astype(int)
        ok = (i >= 0) & (i < self.shape[0]) & (j >= 0) & (j < self.shape[1])
        i, j = np.clip(i, 0, self.shape[0] - 1), np.clip(j, 0, self.shape[1] - 1)
        return ok & (z > self.bottom[i, j]) & (z < self.top[i, j])


def main(folder):
    out = os.path.join(folder, "out")
    stem = next(f[:-7] for f in sorted(os.listdir(out)) if f.endswith(".okpart"))
    with open(os.path.join(out, stem + ".json")) as f:
        numbers = json.load(f)
    radius = BIT_D / 2
    pieces, rows = [], []
    for n, about in enumerate(numbers["pieces"]):
        tris = read_stl(os.path.join(out, f"piece_{n + 1:02d}.stl"))
        tris[:, :, 0] -= numbers["pitch"] * (n % numbers["columns"])      # back from its place on the print layout
        tris[:, :, 1] += numbers["pitch"] * (n // numbers["columns"])
        u, w, axis = (np.array(v) for v in about["frame"])
        own = lambda v: np.array([v @ u, v @ w, v @ axis - about["rho"]])
        holes = [(own(np.array(h["at"])), own(np.array(h["out"])) + (0, 0, about["rho"]), numbers["disc"]["hole"] / 2, numbers["disc"]["hole_depth"]) for h in about["holes"]]
        p = Piece(tris, radius, holes)
        pieces.append(p)
        rows.append({"piece": n + 1, "left_mm3": len(p.spare) * CELL ** 3, "thickest": float(p.left.max()),
                     "hidden_mm3": int(p.shut.sum()) * CELL ** 3, "reach_outside_up": p.reach_up, "reach_outside_down": p.reach_down,
                     "grazed": p.odd})
        print(f"piece {n + 1}: {rows[-1]['left_mm3']:.1f} mm3 left, {rows[-1]['thickest']:.2f} at the deepest, {rows[-1]['hidden_mm3']:.1f} mm3 of it under wood either way up;"
              f" cut {p.reach_up:.1f} deep from the outside and {p.reach_down:.1f} from the inside", flush=True)

    # In the ball: what is left on one piece against its neighbour as cut.
    def placed(n, pts, back=False):
        u, w, axis = (np.array(v) for v in numbers["pieces"][n]["frame"])
        rho = numbers["pieces"][n]["rho"]
        if back:
            return np.stack([pts @ u, pts @ w, pts @ axis - rho], axis=1)
        return np.outer(pts[:, 0], u) + np.outer(pts[:, 1], w) + np.outer(pts[:, 2] + rho, axis)

    spare = [p.spare for p in pieces]
    fits, worst = [], 0.0
    for pair in numbers["pairs"]:
        a, b = pair["knob"] - 1, pair["socket"] - 1
        clash = 0.0
        for one, other in ((a, b), (b, a)):
            if len(spare[one]):
                q = placed(other, placed(one, spare[one]), back=True)
                clash += float(pieces[other].cut(q[:, 0], q[:, 1], q[:, 2]).sum()) * CELL ** 3
        fits.append({"knob": a + 1, "socket": b + 1, "clash_mm3": clash})
        worst = max(worst, clash)
    clashing = [f for f in fits if f["clash_mm3"] > 0.05]
    print(f"{len(clashing)} of {len(fits)} seams have wood left on one piece where the other is: {sum(f['clash_mm3'] for f in fits):.1f} mm3 in all, {worst:.2f} on the worst")

    result = {"bit": BIT_D, "cell": CELL, "thin": THIN, "pieces": rows, "seams": fits,
              "left_mm3": sum(r["left_mm3"] for r in rows), "thickest": max(r["thickest"] for r in rows),
              "hidden_mm3": sum(r["hidden_mm3"] for r in rows),
              "reach_outside_up": max(r["reach_outside_up"] for r in rows), "reach_outside_down": max(r["reach_outside_down"] for r in rows),
              "clash_mm3": sum(f["clash_mm3"] for f in fits), "clashing_seams": len(clashing)}
    with open(os.path.join(out, "reach.json"), "w") as f:
        json.dump(result, f, indent=1)
        f.write("\n")

    # The picture: the key from outside, what is left on it in red, the
    # deeper the red the thicker.
    p = pieces[-1]
    shade = np.where(p.solid, 205 - 60 * (p.over - p.z[0]) / (p.z[1] - p.z[0]), 255).astype(np.uint8)
    rgb = np.stack([shade, shade, shade], axis=2)
    much = np.clip(p.left / 0.6, 0, 1)
    rgb[..., 0] = np.where(p.left > 0, 255, rgb[..., 0])
    rgb[..., 1] = np.where(p.left > 0, (200 * (1 - much)).astype(np.uint8), rgb[..., 1])
    rgb[..., 2] = np.where(p.left > 0, (200 * (1 - much)).astype(np.uint8), rgb[..., 2])
    image = Image.fromarray(np.transpose(rgb, (1, 0, 2))[::-1]).resize((p.shape[0] * 2, p.shape[1] * 2), Image.NEAREST)
    ImageDraw.Draw(image).text((12, 10), f"piece {len(pieces)} from outside: left by a {BIT_D} mm ball-nose bit after both set-ups (red, full at 0.6 mm)", fill=(0, 0, 0))
    image.save(os.path.join(out, "reach.png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE)
