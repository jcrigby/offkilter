"""What dots through stencils could show on one cast piece, if there
were as many stencils as it takes: a printer's test picture (a colour
wheel, patches, a grey ramp, a shaded ball) turned into dots of a few
pigments in several sizes, the dots shared out among stencils a
printer could make, and the piece drawn as it would then look, close
up and from across a room.

    python3 examples/puzzle-ball-cast/halftone.py    # out/halftone.png, out/halftone.json

A proof of the idea, not stencils to print: the piece is taken flat,
seen from outside, and nothing here is in the document.

What it assumes, all of it to be tried on a flat tile first:
- A dot is opaque and as big as its hole. Where two overlap, the one
  dabbed first shows: it is the one against the mould.
- Between dots the fill shows, and the fill is white.
- Colours mix by eye, side by side, not as inks do one over another.
  That is the whole difference from a printed page: cyan beside yellow
  is a pale grey green, not green.
- The largest hole is wider than the dots are apart, so that dots can
  cover the fill altogether.
- A stencil's holes are at least WEB apart. Dots of one
  colour closer than that go on different stencils.

Needs numpy and Pillow, which the example builds do not.
"""
import importlib.util
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("cast", os.path.join(HERE, "build.py"))
cast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cast)

WEB = 0.5                   # stencil left between two holes: one printed line and a little
FILL = "#efece3"            # white cement
PIGMENT = {"cyan": "#00a0dc", "magenta": "#d8127d", "yellow": "#ffe600", "black": "#1c1c1c",
           "red": "#d62b1f", "green": "#1f9a48", "blue": "#2b3f9e"}
CMYK = ("black", "cyan", "magenta", "yellow")             # in the order they are dabbed: dark first, so it is the dark dot that shows where two overlap
SEVEN = ("black", "blue", "red", "green", "cyan", "magenta", "yellow")
# name, pigments, between dots, the holes' sizes
WAYS = (("CMYK, one each, 2.4 holes 4.2 apart", CMYK, 4.2, (2.4,)),
        ("CMYK, 0.8 to 2.0 holes 1.7 apart", CMYK, 1.7, (0.8, 1.1, 1.4, 1.7, 2.0)),
        ("CMYK, 0.6 to 1.4 holes 1.2 apart", CMYK, 1.2, (0.6, 0.8, 1.0, 1.2, 1.4)),
        ("seven pigments, 0.6 to 1.4 holes 1.2 apart", SEVEN, 1.2, (0.6, 0.8, 1.0, 1.2, 1.4)))
PX = 12                     # picture: dots to the millimetre
FAR = 1.0                   # the blur that stands for looking from across a room, mm


def linear(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return (np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255.0 + 0.5).astype(np.uint8)


def hexed(s):
    return linear([int(s[i:i + 2], 16) for i in (1, 3, 5)])


def test_picture(x, y):
    """The picture to copy, in linear RGB, at points in millimetres
    from the piece's middle: a colour wheel paling to white at its
    middle, a ball lit from one side on it, seven patches above and a
    grey ramp below."""
    r, a = np.hypot(x, y), np.arctan2(y, x)
    h = (a / (2 * np.pi)) % 1.0
    s = np.clip(r / 20.0, 0.0, 1.0)
    k = (h * 6.0)[..., None] + np.array([5.0, 3.0, 1.0])
    rgb = 1.0 - s[..., None] * np.clip(np.minimum(k % 6.0, 4.0 - k % 6.0), 0.0, 1.0)
    out = linear(rgb * 255.0)
    # The ball: orange, lit from the upper left, with its shadow side dark.
    bx, by, br = x + 9.0, y + 3.0, 7.0
    d = np.hypot(bx, by) / br
    on = d < 1.0
    nz = np.sqrt(np.clip(1.0 - d * d, 0.0, 1.0))
    light = np.clip((-0.5 * bx / br + 0.5 * by / br + 0.7 * nz), 0.05, 1.0)
    out[on] = (linear([235, 120, 30]) * light[..., None])[on]
    # Patches above: C M Y K R G B.
    for n, name in enumerate(("cyan", "magenta", "yellow", "black", "red", "green", "blue")):
        box = (np.abs(x - (n - 3) * 5.2) < 2.4) & (np.abs(y - 21.0) < 2.4)
        out[box] = hexed(PIGMENT[name])
    # A ramp below, black to white.
    band = (np.abs(y + 21.0) < 2.4) & (np.abs(x) < 17.0)
    out[band] = (np.clip((x + 17.0) / 34.0, 0.0, 1.0)[..., None] ** 2.2 * np.ones(3))[band]
    return out


def nearest_mix(want, colours):
    """The shares of three of `colours` whose mix, side by side, is
    nearest `want`: the nearest point of each triangle of them, the
    best of those. Returns a share for every colour."""
    best = (1e9, None)
    n = len(colours)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, c = colours[i], colours[j], colours[k]
                # Ericson's closest point on a triangle, as shares of its corners.
                ab, ac, ap = b - a, c - a, want - a
                d1, d2 = ab @ ap, ac @ ap
                bp = want - b
                d3, d4 = ab @ bp, ac @ bp
                cp = want - c
                d5, d6 = ab @ cp, ac @ cp
                vc, vb, va = d1 * d4 - d3 * d2, d5 * d2 - d1 * d6, d3 * d6 - d5 * d4
                if d1 <= 0 and d2 <= 0:
                    w = (1.0, 0.0, 0.0)
                elif d3 >= 0 and d4 <= d3:
                    w = (0.0, 1.0, 0.0)
                elif d6 >= 0 and d5 <= d6:
                    w = (0.0, 0.0, 1.0)
                elif vc <= 0 and d1 >= 0 and d3 <= 0:
                    t = d1 / (d1 - d3)
                    w = (1 - t, t, 0.0)
                elif vb <= 0 and d2 >= 0 and d6 <= 0:
                    t = d2 / (d2 - d6)
                    w = (1 - t, 0.0, t)
                elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
                    t = (d4 - d3) / ((d4 - d3) + (d5 - d6))
                    w = (0.0, 1 - t, t)
                else:
                    w = (va / (va + vb + vc), vb / (va + vb + vc), vc / (va + vb + vc))
                at = w[0] * a + w[1] * b + w[2] * c
                off = float((at - want) @ (at - want))
                if off < best[0] - 1e-12:
                    best = (off, (i, j, k, w))
    i, j, k, w = best[1]
    shares = np.zeros(n)
    shares[[i, j, k]] = w
    return shares


def dots_for(way, shape, extent):
    """One dot or none at each place of a six-sided lattice. What the
    picture has at a place is first written as shares of the fill and
    of pigments that mix to it, or as near as these pigments come; the
    fill's share sets how big the dot is, and the pigments' shares,
    with what earlier places were owed, which pigment it is. Each dot
    comes with the one of three sheets its place on the lattice would
    put it on, no two neighbours on the same."""
    _, names, pitch, sizes = way
    row_h = pitch * math.sqrt(3) / 2
    cell = pitch * row_h
    see = np.sqrt(np.array([0.45, 0.75, 0.3]))            # green counts most to the eye, blue least
    colours = np.array([hexed(FILL)] + [hexed(PIGMENT[name]) for name in names]) * see
    covers = [min(1.0, math.pi * d * d / 4 / cell) for d in sizes]
    rows = int(2 * extent / row_h) + 1
    cols = int(2 * extent / pitch) + 1
    owed = np.zeros((rows + 1, cols + 2, len(names)))
    made = []
    for j in range(rows):
        step = 1 if j % 2 == 0 else -1
        for i in (range(cols) if step > 0 else range(cols - 1, -1, -1)):
            x = -extent + (i + (0.5 if j % 2 else 0.0)) * pitch
            y = extent - j * row_h
            if not shape(x, y, max(sizes) / 2 + 0.4):
                continue
            px = x + pitch * 0.3 * np.array([0.0, 1.0, -1.0, 0.0, 0.0])
            py = y + pitch * 0.3 * np.array([0.0, 0.0, 0.0, 1.0, -1.0])
            shares = nearest_mix(test_picture(px, py).mean(axis=0) * see, colours)
            inked = 1.0 - shares[0]
            size = min(range(len(sizes)), key=lambda n: abs(covers[n] - inked))
            if inked < covers[0] / 2:
                continue
            want = shares[1:] / inked + owed[j, i + 1]
            pick = int(np.argmax(want))
            miss = want.copy()
            miss[pick] -= 1.0
            if 0 <= i + step < cols:
                owed[j, i + step + 1] += miss * 0.5
            owed[j + 1, i + 1] += miss * 0.3
            if 0 <= i - step < cols:
                owed[j + 1, i - step + 1] += miss * 0.2
            made.append((x, y, sizes[size], names[pick], (i - (j - (j & 1)) // 2 - j) % 3))
    return made


def stencils_for(made, names):
    """Each pigment's dots shared out among as few stencils as keep
    WEB between any two holes of one stencil. Returns the stencils in
    the order they are used: (pigment, its dots)."""
    out = []
    for name in names:
        mine = [m for m in made if m[3] == name]
        if not mine:
            continue
        tries = []
        for by_place in (False, True):
            tries.append(shared(mine, by_place))
        sheet = min(tries, key=max)
        for k in range(max(sheet) + 1):
            out.append((name, [mine[n] for n in range(len(mine)) if sheet[n] == k]))
    return out


def shared(mine, by_place):
    """A sheet for each of one pigment's dots: the lowest free, or the
    one its place on the lattice gives it when that is free."""
    if True:
        sheet = [-1] * len(mine)
        grid = {}
        for n, (x, y, d, _, _) in enumerate(mine):
            grid.setdefault((int(x // 3), int(y // 3)), []).append(n)
        for n, (x, y, d, _, third) in enumerate(mine):
            taken = set()
            for gx in range(int(x // 3) - 1, int(x // 3) + 2):
                for gy in range(int(y // 3) - 1, int(y // 3) + 2):
                    for m in grid.get((gx, gy), ()):
                        if sheet[m] >= 0 and math.hypot(mine[m][0] - x, mine[m][1] - y) - (mine[m][2] + d) / 2 < WEB:
                            taken.add(sheet[m])
            sheet[n] = third if by_place and third not in taken else next(k for k in range(99) if k not in taken)
        return sheet


def drawn(sheets, mask, extent):
    """The piece as cast: the fill, and the dots, the first dabbed on
    top."""
    size = mask.shape[0]
    big = Image.new("RGB", (2 * size, 2 * size), tuple(int(v) for v in srgb(hexed(FILL))))
    pen = ImageDraw.Draw(big)
    for name, dots in reversed(sheets):
        colour = tuple(int(v) for v in srgb(hexed(PIGMENT[name])))
        for x, y, d, _, _ in dots:
            cx, cy = (x + extent) * PX * 2, (extent - y) * PX * 2
            pen.ellipse((cx - d * PX, cy - d * PX, cx + d * PX, cy + d * PX), fill=colour)
    return linear(np.asarray(big.resize((size, size), Image.LANCZOS)))


def far(rgb):
    """Seen from across a room: blurred, in light, not in numbers."""
    sigma = FAR * PX
    k = np.exp(-0.5 * (np.arange(-int(3 * sigma), int(3 * sigma) + 1) / sigma) ** 2)
    k /= k.sum()
    out = np.pad(rgb, ((len(k) // 2,) * 2, (len(k) // 2,) * 2, (0, 0)), mode="edge")
    out = sum(w * out[n:n + rgb.shape[0]] for n, w in enumerate(k))
    return sum(w * out[:, n:n + rgb.shape[1]] for n, w in enumerate(k))


def main():
    out = os.path.join(HERE, "out")
    verts, faces, _ = cast.base.dodecahedron()
    flat = cast.drawn_in(cast.outline(verts, faces[0]), cast.GAP + cast.STENCIL_IN)
    edge = [(x * cast.R / math.sqrt(x * x + y * y + cast.RHO ** 2), y * cast.R / math.sqrt(x * x + y * y + cast.RHO ** 2)) for x, y in flat]   # as seen from outside
    extent = 31.0
    size = int(2 * extent * PX)
    shape = lambda x, y, margin: cast.inside(edge, x, y, margin)
    image = Image.new("L", (size, size), 0)
    ImageDraw.Draw(image).polygon([((x + extent) * PX, (extent - y) * PX) for x, y in edge], fill=255)
    mask = np.asarray(image) > 0
    ys, xs = np.mgrid[0:size, 0:size]
    target = test_picture((xs + 0.5) / PX - extent, extent - (ys + 0.5) / PX)
    paper = np.ones(3)

    panels, rows = [("the picture", target)], []
    wanted = far(target)
    for way in WAYS:
        made = dots_for(way, shape, extent)
        sheets = stencils_for(made, way[1])
        got = drawn(sheets, mask, extent)
        off = np.sqrt(((far(got) - wanted) ** 2).sum(axis=2))[mask].mean()
        covered = sum(math.pi * d * d / 4 for _, _, d, _, _ in made) / (mask.sum() / PX / PX)
        per = {name: sum(1 for n, _ in sheets if n == name) for name in way[1]}
        rows.append({"way": way[0], "pigments": list(way[1]), "pitch": way[2], "holes": list(way[3]), "dots": len(made), "stencils": len(sheets), "stencils_by_pigment": per,
                     "most_holes_in_one": max(len(d) for _, d in sheets), "covered": covered, "off": float(off)})
        print(f"{way[0]}: {len(made)} dots on {len(sheets)} stencils {per}, {100 * covered:.0f} % of the face covered; off the picture by {off:.3f} from afar")
        panels.append((f"{len(sheets)} stencils: {way[0]}", got))

    pad, head = 16, 30
    sheet = Image.new("RGB", (len(panels) * (size + pad) + pad, 2 * (size + pad) + head + pad), "white")
    pen = ImageDraw.Draw(sheet)
    for n, (name, rgb) in enumerate(panels):
        for row, picture in enumerate((rgb, far(rgb))):
            shown = np.where(mask[..., None], picture, paper)
            sheet.paste(Image.fromarray(srgb(shown)), (pad + n * (size + pad), head + row * (size + pad)))
        pen.text((pad + n * (size + pad), 10), name, fill=(0, 0, 0))
    pen.text((pad, head + 2 * size + pad + 2), f"above: close up. below: from across a room (blurred {FAR:g} mm). One piece, 60 mm across, seen flat from outside.", fill=(0, 0, 0))
    sheet.save(os.path.join(out, "halftone.png"), optimize=True)
    with open(os.path.join(out, "halftone.json"), "w") as f:
        json.dump({"web": WEB, "fill": FILL, "pigments": PIGMENT, "far_mm": FAR, "ways": rows}, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
