"""Patches of colour that run across the seams: ridges in the mould's
floor fence the piece's face into cells, the ridges meet the seam
where a neighbour's do, and a plan says which pigment goes in which
cell of which piece, so that a patch begun on one piece carries on
over the next.

    python3 examples/puzzle-ball-cast/patches.py    # out/patches.png, out/patches_plan.png, out/patches.json

A proof of the idea, not yet in the document: nothing here cuts the
grooves into the printed piece.

How one mould still serves. The cells are the nearest-seed cells of
points on the ball, and the points are a few (SEEDS) carried round by
the sixty turns that take the dodecahedron onto itself. Every piece is
then fenced alike, whichever of its five ways round it sits, and a
ridge that reaches a seam finds its other half on the neighbour. The
turns do not include mirrors, so the fencing has a twist to it and no
straight axis. The colours are what differ from piece to piece: a slow
wandering value over the whole ball, cut into as many bands as there
are pigments, and a cell takes the band its seed falls in. Cells that
share a band and a border run together into a patch.

What it does not know: whether pigment stays where it is put. The
mould's floor is a dome, 10 mm lower in the middle than at a corner,
and at the edge it slopes near 40 degrees: a pigment thin enough to
pour runs over a ridge toward the middle. This is a paste, pressed or
brushed in.

Needs numpy and Pillow, which the example builds do not.
"""
import importlib.util
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("cast", os.path.join(HERE, "build.py"))
cast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cast)

SEEDS = 3                   # seeds in a sixtieth of the ball: 180 cells on it, the owner's choice for looking least regular with 2 mm ridges. 4 leaves regions of 44 mm2, 2 looks tidier, 1 is all spokes
TRIES = 300                 # seedings tried; the one whose smallest region on a piece is largest is kept
RIDGE = 2.0                 # a ridge's width in the mould, a groove's in the cast piece
SMALL = 12.0                # mm2: a region under this is awkward to fill
PX = 10                     # per mm in the plan
PIGMENTS = {"moss": "#6f8f4e", "ochre": "#c9973f", "rust": "#a5472c", "slate": "#51718c", "bone": "#e2d6b8"}
GROOVE = "#3b3a36"          # how a groove is drawn: in shadow, or grouted dark
WAVES = 7                   # slow waves summed into the wandering value
RNG = 11


def turns(frames):
    """The sixty turns of the dodecahedron, as matrices: face 0's
    frame onto each face's, each of its five ways round."""
    out = []
    for u, w, axis in frames:
        u, w, axis = np.array(u), np.array(w), np.array(axis)
        for k in range(5):
            a = 2 * math.pi * k / 5
            out.append(np.stack([u * math.cos(a) + w * math.sin(a), w * math.cos(a) - u * math.sin(a), axis], axis=1))
    return out


def cells_of(v, seeds):
    """For unit vectors `v` (n, 3): the nearest seed, and how far in mm
    on the ball's surface each is from that cell's border."""
    first = np.empty(len(v), dtype=int)
    border = np.empty(len(v))
    for at in range(0, len(v), 20000):
        d = v[at:at + 20000] @ seeds.T
        order = np.argpartition(-d, 1, axis=1)[:, :2]
        rows = np.arange(len(d))
        a, b = order[:, 0], order[:, 1]
        swap = d[rows, b] > d[rows, a]
        a, b = np.where(swap, b, a), np.where(swap, a, b)
        first[at:at + 20000] = a
        border[at:at + 20000] = cast.R * (d[rows, a] - d[rows, b]) / np.linalg.norm(seeds[a] - seeds[b], axis=1)
    return first, border


def piece_mask(pts, px):
    """The piece's outline on its flat face as a raster, and where the
    raster's corner is."""
    lo = min(min(p) for p in pts) - 1.0
    size = int((max(max(p) for p in pts) + 1.0 - lo) * px)
    image = Image.new("L", (size, size), 0)
    ImageDraw.Draw(image).polygon([((x - lo) * px, (y - lo) * px) for x, y in pts], fill=255)
    return np.asarray(image) > 0, lo


def which_piece(v, frames, mask, lo, px):
    """The piece each unit vector is on, or -1 in a gap."""
    out = np.full(len(v), -1)
    for j, (u, w, axis) in enumerate(frames):
        up = v @ np.array(axis)
        ok = up > 0.6
        x = cast.RHO * (v[ok] @ np.array(u)) / up[ok]
        y = cast.RHO * (v[ok] @ np.array(w)) / up[ok]
        col = np.clip(((x - lo) * px).astype(int), 0, mask.shape[1] - 1)
        row = np.clip(((y - lo) * px).astype(int), 0, mask.shape[0] - 1)
        hit = np.zeros(len(v), dtype=bool)
        hit[ok] = mask[row, col]
        out[hit & (out < 0)] = j
    return out


def on_piece(frame, pts, px):
    """Unit vectors for a raster of one piece seen from outside, flat:
    the vectors, which of them are on the piece, the raster's size and
    half its width in mm."""
    half = max(math.hypot(x, y) * cast.R / math.sqrt(x * x + y * y + cast.RHO ** 2) for x, y in pts) + 1.0
    size = int(2 * half * px)
    ys, xs = np.mgrid[0:size, 0:size]
    x, y = (xs + 0.5) / px - half, half - (ys + 0.5) / px
    z = np.sqrt(np.clip(cast.R ** 2 - x * x - y * y, 1.0, None))
    u, w, axis = (np.array(a) for a in frame)
    v = (x[..., None] * u + y[..., None] * w + z[..., None] * axis).reshape(-1, 3) / cast.R
    return v, size, half


def main():
    out = os.environ.get("PATCHES_OUT", os.path.join(HERE, "out"))     # and PUZZLE_BALL_R for a ball of another size: puzzle-ball-patches uses both
    verts, faces, frames = cast.base.dodecahedron()
    pts = cast.drawn_in(cast.outline(verts, faces[0]), cast.GAP)
    group = turns(frames)
    mask, lo = piece_mask(pts, 20)
    rng = np.random.default_rng(RNG)

    # The seeding: a few points over face 0, carried round; the one
    # that leaves no small region on a piece.
    coarse, _, _ = on_piece(frames[0], pts, 2)
    coarse = coarse[which_piece(coarse, frames, mask, lo, 20) == 0]
    best = (-1.0, None)
    for _ in range(TRIES):
        a = rng.normal(size=(SEEDS, 3)) * 0.35 + np.array([0.0, 0.0, 1.0])
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        seeds = np.concatenate([a @ g.T for g in group])
        first, _ = cells_of(coarse, seeds)
        least = np.bincount(first).astype(float)
        least = least[least > 0].min() / 4.0
        if least > best[0]:
            best = (least, seeds)
    seeds = best[1]
    if os.environ.get("PATCHES_SEEDS"):                   # the points another run chose, so that a ball of another size is fenced the same
        with open(os.environ["PATCHES_SEEDS"]) as f:
            seeds = np.array(json.load(f)["seeds"])

    # The colours: a slow wandering value at each seed, cut into bands.
    value = sum(np.sin(2.4 * (seeds @ d) + p) for d, p in zip(rng.normal(size=(WAVES, 3)), rng.uniform(0, 6.28, WAVES)))
    names = list(PIGMENTS)
    band = np.searchsorted(np.quantile(value, np.linspace(0, 1, len(names) + 1)[1:-1]), value)
    rgb = np.array([[int(PIGMENTS[n][i:i + 2], 16) for i in (1, 3, 5)] for n in names])
    groove = np.array([int(GROOVE[i:i + 2], 16) for i in (1, 3, 5)])

    # Each piece, flat, from outside: its regions numbered the same on
    # every piece (by where their seeds lie in the piece's own frame).
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    plan, key, tiles, areas = [], None, [], None
    for j, frame in enumerate(frames):
        v, size, half = on_piece(frame, pts, PX)
        mine = which_piece(v, frames, mask, lo, 20) == j
        first, border = cells_of(v, seeds)
        here = np.unique(first[mine])
        local = np.stack([seeds[here] @ np.array(a) for a in frame], axis=1)
        if key is None:
            order = np.argsort(np.round(np.arctan2(local[:, 1], local[:, 0]), 3) + 10 * np.round(np.hypot(local[:, 0], local[:, 1]), 1))
            key = local[order]
            areas = [float((mine & (first == c) & (border > RIDGE / 2)).sum()) / PX ** 2 for c in here[order]]
        # A piece may sit any of five ways round in its frame's terms: take the turn that matches.
        number = None
        for k in range(5):
            a = 2 * math.pi * k / 5
            turned = np.stack([local[:, 0] * math.cos(a) - local[:, 1] * math.sin(a), local[:, 0] * math.sin(a) + local[:, 1] * math.cos(a), local[:, 2]], axis=1)
            d = np.linalg.norm(turned[:, None, :] - key[None, :, :], axis=2)
            if d.min(axis=1).max() < 1e-6:
                number = d.argmin(axis=1)
        assert number is not None and len(here) == len(key), "the pieces are not fenced alike"
        plan.append({int(n) + 1: names[band[c]] for n, c in zip(number, here)})
        picture = np.full((size * size, 3), 255)
        picture[mine] = rgb[band[first[mine]]]
        picture[mine & (border < RIDGE / 2)] = groove
        tile = Image.fromarray(picture.reshape(size, size, 3).astype(np.uint8)).transpose(Image.FLIP_LEFT_RIGHT)   # as the mould is seen, looking in
        pen = ImageDraw.Draw(tile)
        for n, c in zip(number, here):
            where = mine & (first == c) & (border > RIDGE / 2)
            if where.sum() > 60:
                rows, cols = np.divmod(np.flatnonzero(where), size)
                deep = np.argmax(border[where])
                pen.text((size - 1 - cols[deep], rows[deep]), str(n + 1), fill="black", font=small, anchor="mm")
        pen.text((6, 4), f"piece {j + 1}", fill="black", font=font)
        tiles.append(tile)
    size = tiles[0].size[0]
    sheet = Image.new("RGB", (4 * size, 3 * size + 50), "white")
    for j, tile in enumerate(tiles):
        sheet.paste(tile, ((j % 4) * size, (j // 4) * size))
    pen = ImageDraw.Draw(sheet)
    for n, name in enumerate(names):
        pen.rectangle((10 + n * 150, 3 * size + 14, 34 + n * 150, 3 * size + 38), fill=PIGMENTS[name])
        pen.text((42 + n * 150, 3 * size + 18), name, fill="black", font=font)
    pen.text((10 + len(names) * 150, 3 * size + 18), "each piece as its mould is seen, looking in (the mirror of the piece from outside)", fill="black", font=font)
    sheet.save(os.path.join(out, "patches_plan.png"))

    # The ball from three sides.
    side, r = 620, 290
    views = Image.new("RGB", (3 * side, side), "white")
    for n, lon in enumerate((-90.0, 20.0, 125.0)):
        lon, lat = math.radians(lon), math.radians(15.0)
        ez = np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])
        ex = np.array([-math.sin(lon), math.cos(lon), 0.0])
        ey = np.cross(ez, ex)
        ys, xs = np.mgrid[0:2 * side, 0:2 * side]
        x, y = (xs + 0.5 - side) / (2 * r), (side - ys - 0.5) / (2 * r)
        seen = x * x + y * y < 1.0
        z = np.sqrt(np.clip(1.0 - x * x - y * y, 0.0, None))
        v = (x[..., None] * ex + y[..., None] * ey + z[..., None] * ez).reshape(-1, 3)
        first, border = cells_of(v, seeds)
        piece = which_piece(v, frames, mask, lo, 20)
        picture = rgb[band[first]].astype(float)
        picture[border < RIDGE / 2] = groove
        picture[piece < 0] = (25, 25, 25)                                  # the seam
        picture *= (0.55 + 0.45 * z.reshape(-1, 1))
        picture[~seen.reshape(-1)] = 255
        big = Image.fromarray(picture.reshape(2 * side, 2 * side, 3).astype(np.uint8))
        views.paste(big.resize((side, side), Image.LANCZOS), (n * side, 0))
    views.save(os.path.join(out, "patches.png"))

    # Patches: cells of one pigment that touch, over the whole ball.
    root = list(range(len(seeds)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    sample = rng.normal(size=(400000, 3))
    sample /= np.linalg.norm(sample, axis=1, keepdims=True)
    d = sample @ seeds.T
    two = np.argpartition(-d, 1, axis=1)[:, :2]
    edge = np.abs(d[np.arange(len(d)), two[:, 0]] - d[np.arange(len(d)), two[:, 1]]) < 0.002
    for a, b in set(map(tuple, np.sort(two[edge], axis=1))):
        if band[a] == band[b]:
            root[find(a)] = find(b)
    patches = len({find(i) for i in range(len(seeds))})

    counts = {name: sum(1 for p in plan for v in p.values() if v == name) for name in names}
    with open(os.path.join(out, "patches.json"), "w") as f:
        json.dump({"seeds_in_a_sixtieth": SEEDS, "cells_on_the_ball": len(seeds), "patches_on_the_ball": patches, "ridge": RIDGE, "pigments": PIGMENTS,
                   "regions_on_a_piece": len(key), "region_areas_mm2": [round(a, 1) for a in areas], "regions_under_small": sum(1 for a in areas if a < SMALL), "small_mm2": SMALL,
                   "regions_filled_by_pigment": counts, "plan": [{"piece": j + 1, "regions": {str(k): v for k, v in sorted(p.items())}} for j, p in enumerate(plan)],
                   "seeds": [[round(float(c), 9) for c in s] for s in seeds], "seed_pigments": [names[b] for b in band]}, f, indent=1)
        f.write("\n")
    print(f"{len(seeds)} cells on the ball in {patches} patches; a piece has {len(key)} regions, of {min(areas):.0f} to {max(areas):.0f} mm2, {sum(1 for a in areas if a < SMALL)} under {SMALL:.0f}")
    print("regions to fill, by pigment: " + ", ".join(f"{name} {n}" for name, n in counts.items()))


if __name__ == "__main__":
    main()
