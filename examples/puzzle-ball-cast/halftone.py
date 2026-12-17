"""What dots through stencils could show on one cast piece, if there
were as many stencils as it takes: a picture turned into screens of
dots, the piece drawn as it would then look, close up and from across
a room.

    python3 examples/puzzle-ball-cast/halftone.py        # a printer's test picture: out/halftone.png, .json
    python3 examples/puzzle-ball-cast/halftone.py map    # an old map on parchment: out/halftone_map.png, .json

A proof of the idea, not stencils to print: the piece is taken flat,
seen from outside, and nothing here is in the document.

The screens. A stencil is a whole six-sided lattice of holes, one
size of lattice for all of them, each hole as big as the picture
wants that pigment there, up to a hole that leaves WEB of stencil
before the next. One stencil can never cover the face. So a pigment
has three, each moved a third of the way across the lattice from the
last: their dots then sit 0.58 of the lattice apart, and at full size
they overlap and close up into solid colour and unbroken lines. Each
pigment's set is moved off the other pigments' as well, so their dots
lap over one another, and the order they are dabbed in settles what
shows.

What it assumes, all of it to be tried on a flat tile first:
- A dot is opaque and as big as its hole. Where two overlap, the one
  dabbed first shows: it is the one against the mould. So a pigment
  dabbed later is asked for more than its share, to allow for what
  the earlier ones hide.
- For flat colour (the map's second way) there is no lattice: a place
  is the fill or one pigment, and a pigment's places are covered with
  holes as large as they allow, up to LARGEST, small ones only along
  lines and in corners.
- Between dots the fill shows: white cement for the test picture,
  cement tinted to parchment for the map.
- Colours mix by eye, side by side, not as inks do one over another.
  That is the whole difference from a printed page: cyan beside yellow
  is a pale grey green, not green. So the map's pigments are the
  colours the map has, as a stamp's are, not a printer's four.

Needs numpy and Pillow, which the example builds do not.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("cast", os.path.join(HERE, "build.py"))
cast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cast)

WEB = 0.5                   # stencil left between two holes: one printed line and a little
PX = 12                     # picture: dots to the millimetre
FAR = 1.0                   # the blur that stands for looking from across a room, mm
EXTENT = 31.0               # the picture is this far each way from the piece's middle, mm

WHITE = "#efece3"           # white cement
PIGMENT = {"cyan": "#00a0dc", "magenta": "#d8127d", "yellow": "#ffe600", "black": "#1c1c1c",
           "red": "#d62b1f", "green": "#1f9a48", "blue": "#2b3f9e",
           # The map's: iron oxides and a little green, as a cement pigment maker sells them.
           "sepia": "#4a3320", "ochre": "#c2924a", "sea": "#7c9f98", "rust": "#9c3b24"}
CMYK = ("black", "cyan", "magenta", "yellow")             # in the order they are dabbed: dark first, so it is the dark dot that shows where two overlap
SEVEN = ("black", "blue", "red", "green", "cyan", "magenta", "yellow")
PARCHMENT = "#e4d2a6"       # the map's fill: cement tinted with a little yellow oxide
MAP_PIECE = 3               # the piece the map is tried on: north-east Africa, Arabia and the Mediterranean
SMALLEST = 0.5              # no hole under this: a filament printer will not make it
LARGEST = 8.0               # the largest hole of a flat colour: more and a stencil has little left to hold it together
COARSE = 4                  # the flat colours are worked out on a grid this fine, to the millimetre
# The ways to try: name, pigments, the lattice, stencils to a pigment;
# or, for flat colour, the largest hole and "flat".
JOBS = {
    "test": {"file": "halftone", "fill": WHITE, "ways": (
        ("CMYK, one stencil each, 1.8 lattice", CMYK, 1.8, 1),
        ("CMYK, three each, 1.8 lattice", CMYK, 1.8, 3),
        ("seven pigments, three each, 1.8 lattice", SEVEN, 1.8, 3),
        ("seven pigments, three each, 1.5 lattice", SEVEN, 1.5, 3))},
    "map": {"file": "halftone_map", "fill": PARCHMENT, "ways": (
        ("sepia alone, three stencils, 1.8 lattice", ("sepia",), 1.8, 3),
        ("sepia, rust and sea flat, holes as large as each area allows", ("sepia", "rust", "sea"), LARGEST, "flat"),
        ("sepia, rust, sea, ochre, three each, 1.8 lattice", ("sepia", "rust", "sea", "ochre"), 1.8, 3),
        ("sepia, rust, sea, ochre, three each, 1.5 lattice", ("sepia", "rust", "sea", "ochre"), 1.5, 3))},
}


def linear(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return (np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255.0 + 0.5).astype(np.uint8)


def hexed(s):
    return linear([int(s[i:i + 2], 16) for i in (1, 3, 5)])


def blurred(a, mm):
    """`a` blurred by a bell `mm` wide (its sigma), edges held."""
    sigma = mm * PX
    k = np.exp(-0.5 * (np.arange(-int(3 * sigma), int(3 * sigma) + 1) / sigma) ** 2)
    k /= k.sum()
    pad = [(len(k) // 2,) * 2, (len(k) // 2,) * 2] + [(0, 0)] * (a.ndim - 2)
    out = np.pad(a, pad, mode="edge")
    out = sum(w * out[n:n + a.shape[0]] for n, w in enumerate(k))
    return sum(w * out[:, n:n + a.shape[1]] for n, w in enumerate(k))


def test_picture(x, y):
    """A printer's test picture, in linear RGB, at points in
    millimetres from the piece's middle: a colour wheel paling to white
    at its middle, a ball lit from one side on it, seven patches above
    and a grey ramp below."""
    r, a = np.hypot(x, y), np.arctan2(y, x)
    h = (a / (2 * np.pi)) % 1.0
    s = np.clip(r / 20.0, 0.0, 1.0)
    k = (h * 6.0)[..., None] + np.array([5.0, 3.0, 1.0])
    rgb = 1.0 - s[..., None] * np.clip(np.minimum(k % 6.0, 4.0 - k % 6.0), 0.0, 1.0)
    out = linear(rgb * 255.0)
    bx, by, br = x + 9.0, y + 3.0, 7.0
    d = np.hypot(bx, by) / br
    on = d < 1.0
    nz = np.sqrt(np.clip(1.0 - d * d, 0.0, 1.0))
    light = np.clip((-0.5 * bx / br + 0.5 * by / br + 0.7 * nz), 0.05, 1.0)
    out[on] = (linear([235, 120, 30]) * light[..., None])[on]
    for n, name in enumerate(("cyan", "magenta", "yellow", "black", "red", "green", "blue")):
        box = (np.abs(x - (n - 3) * 5.2) < 2.4) & (np.abs(y - 21.0) < 2.4)
        out[box] = hexed(PIGMENT[name])
    band = (np.abs(y + 21.0) < 2.4) & (np.abs(x) < 17.0)
    out[band] = (np.clip((x + 17.0) / 34.0, 0.0, 1.0)[..., None] ** 2.2 * np.ones(3))[band]
    return out


def map_picture(x, y, axis, parts=False):
    """An old map of the part of the earth this piece covers, north
    up: parchment, the land a shade of ochre, the sea a faded green
    with a darker band along the shore, the coast drawn in sepia, a
    line every fifteen degrees and the tropic in rust, and the
    parchment's own stains. The land is Natural Earth's 1:110m (public
    domain) at one degree, `land_1deg.txt`. With `parts`, what each
    place is instead of its colour: "" for the land, or the pigment a
    flat version gives it (the sea, the coast, the tropic; the faint
    lines are left out)."""
    with open(os.path.join(HERE, "land_1deg.txt")) as f:
        land = np.array([[c == "#" for c in row] for row in f.read().split()])
    east = np.array(cast.unit(cast.cross((0.0, 0.0, 1.0), axis)))
    north = np.cross(axis, east)
    z = np.sqrt(np.clip(cast.R ** 2 - x * x - y * y, 0.0, None))
    v = (x[..., None] * east + y[..., None] * north + z[..., None] * np.array(axis)) / cast.R
    lat = np.degrees(np.arcsin(np.clip(v[..., 2], -1.0, 1.0)))
    lon = np.degrees(np.arctan2(v[..., 1], v[..., 0]))
    is_land = land[np.clip((90.0 - lat).astype(int), 0, 179), ((lon + 180.0).astype(int)) % 360].astype(float)
    soft = blurred(is_land, 0.55)                         # a degree is 0.85 mm here: round the steps off
    shore = blurred(is_land, 1.6)
    out = np.empty(x.shape + (3,))
    out[:] = hexed(PARCHMENT)
    mix = lambda base, name, share: base * (1 - share[..., None]) + hexed(PIGMENT[name]) * share[..., None]
    ones = np.ones(x.shape)
    out = np.where((soft > 0.5)[..., None], mix(out, "ochre", 0.45 * ones), mix(out, "sea", 0.35 + 0.45 * np.clip(shore * 2.2, 0.0, 1.0)))
    # Stains: slow, the same every run.
    stain = 0.5 + 0.25 * np.sin(x * 0.21 + 1.3) * np.sin(y * 0.17 - 0.4) + 0.25 * np.sin((x + y) * 0.09 + 2.0)
    out = mix(out, "sepia", 0.10 * np.clip(stain, 0.0, 1.0))
    # The lines: every fifteen degrees in sepia, the tropic of Cancer in rust.
    near = lambda value, every, width: np.abs((value + every / 2) % every - every / 2) < width
    grid = near(lat, 15.0, 0.22) | near(lon, 15.0, 0.22 / np.clip(np.cos(np.radians(lat)), 0.2, 1.0))
    out = np.where(grid[..., None], mix(out, "sepia", 0.55 * ones), out)
    out = np.where((np.abs(lat - 23.44) < 0.3)[..., None], mix(out, "rust", 0.85 * ones), out)
    coast = np.abs(soft - 0.5) < 0.17
    if parts:
        tropic = np.abs(lat - 23.44) < 0.3
        return np.where(coast, "sepia", np.where(tropic, "rust", np.where(soft > 0.5, "", "sea")))
    return np.where(coast[..., None], hexed(PIGMENT["sepia"]), out)


def nearest_mix(want, colours):
    """The shares of up to three of `colours` whose mix, side by side,
    is nearest `want`: the nearest point of each triangle of them (or
    of the one line, with two), the best of those. Returns a share for
    every colour."""
    n = len(colours)
    if n == 2:
        ab = colours[1] - colours[0]
        t = min(1.0, max(0.0, float((want - colours[0]) @ ab / (ab @ ab))))
        return np.array([1 - t, t])
    best = (1e9, None)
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


def covered_by(d, apart):
    """How much of the face dots `d` across cover when they sit on a
    six-sided lattice `apart` from each other: their own area, less
    what neighbours share once they touch."""
    r, cell = d / 2, apart * apart * math.sqrt(3) / 2
    if d <= apart:
        return math.pi * r * r / cell
    if d >= apart * 2 / math.sqrt(3):
        return 1.0
    lens = 2 * r * r * math.acos(apart / d) - apart / 2 * math.sqrt(d * d - apart * apart)
    return min(1.0, (math.pi * r * r - 3 * lens) / cell)


def screens_for(way, fill, target, shape):
    """The stencils, in the order they are dabbed: (pigment, its dots
    as x, y, hole). Every stencil is the whole lattice; a pigment's
    second and third are moved a third of the way along the lattice's
    long diagonal, and each pigment's set a little off the last's."""
    _, names, lattice, each = way
    see = np.sqrt(np.array([0.45, 0.75, 0.3]))            # green counts most to the eye, blue least
    colours = np.array([hexed(fill)] + [hexed(PIGMENT[name]) for name in names]) * see
    apart = lattice / math.sqrt(each)                     # between a pigment's dots, all its stencils together
    largest = lattice - WEB
    full = covered_by(largest, apart)
    row_h = lattice * math.sqrt(3) / 2
    size = target.shape[0]
    sheets = []
    for m, name in enumerate(names):
        for k in range(each):
            ox = k * lattice / 2 + m * apart * 0.31
            oy = k * row_h / 3 + m * apart * 0.23
            dots = []
            for j in range(-2, int(2 * EXTENT / row_h) + 3):
                for i in range(-2, int(2 * EXTENT / lattice) + 3):
                    x = -EXTENT + (i + (0.5 if j % 2 else 0.0)) * lattice + ox
                    y = EXTENT - j * row_h - oy
                    if not shape(x, y, largest / 2 + 0.4):
                        continue
                    px = np.clip(((x + apart * 0.25 * np.array([0.0, 1.0, -1.0, 0.0, 0.0]) + EXTENT) * PX).astype(int), 0, size - 1)
                    py = np.clip(((EXTENT - y + apart * 0.25 * np.array([0.0, 0.0, 0.0, 1.0, -1.0])) * PX).astype(int), 0, size - 1)
                    shares = nearest_mix(target[py, px].mean(axis=0) * see, colours)
                    # What is left showing once the pigments before this one are down.
                    left = 1.0 - sum(min(full, shares[1 + e]) for e in range(m))
                    want = min(full, shares[1 + m] / max(left, 0.05))
                    lo, hi = 0.0, largest
                    for _ in range(24):
                        mid = (lo + hi) / 2
                        lo, hi = (mid, hi) if covered_by(mid, apart) < want else (lo, mid)
                    if hi >= SMALLEST:
                        dots.append((x, y, hi))
                    elif want > covered_by(SMALLEST, apart) / 2:
                        dots.append((x, y, SMALLEST))
            if dots:
                sheets.append((name, dots))
    return sheets


def far_from_out(inside):
    """How far each place of a grid is from the nearest that is not
    `inside`, in places; nothing for those that are not."""
    n, m = inside.shape
    big = n + m
    rows = np.arange(n)[:, None]
    last = np.maximum.accumulate(np.where(~inside, rows, -big), axis=0)
    nxt = np.minimum.accumulate(np.where(~inside, rows, 2 * big)[::-1], axis=0)[::-1]
    g = np.minimum(rows - last, nxt - rows).astype(float) ** 2
    g = np.pad(g, ((0, 0), (1, 1)))                       # off the grid is out
    reach = int(LARGEST * COARSE) + 2
    best = np.full((n, m + 2), float(big * big))
    for k in range(-reach, reach + 1):
        best = np.minimum(best, np.roll(g, k, axis=1) + k * k)
    return np.sqrt(best[:, 1:-1])


def flat_for(way, parts, mask):
    """Flat colour: `parts` says which pigment each place is (or "",
    left to the fill), and each pigment's places are
    covered with round holes as large as the place allows, the largest
    first, the gaps between them with smaller. Holes of one pigment may
    lap; those that would leave less than WEB between them go on
    different stencils. Returns the stencils in the order they are
    dabbed."""
    _, names, largest, _ = way
    step = PX // COARSE
    small = parts[step // 2::step, step // 2::step]
    label = sum((m + 1) * (small == name) for m, name in enumerate(names))
    edge = far_from_out(mask[step // 2::step, step // 2::step]) / COARSE - 0.4     # room to the stencil's own edge
    n = label.shape[0]
    ys, xs = np.mgrid[0:n, 0:n]
    sheets = []
    for m, name in enumerate(names):
        mine = (label == m + 1) & (edge > SMALLEST / 2)
        room = np.minimum(far_from_out(mine) / COARSE, edge)
        left = mine.copy()
        holes = []
        while left.any():
            open_ = far_from_out(left)
            at = np.unravel_index(np.argmax(open_), open_.shape)
            if open_[at] / COARSE < 0.2:                  # only slivers left
                break
            r = min(largest / 2, max(SMALLEST / 2, room[at] + 0.12))
            holes.append(((at[1] + 0.5) / COARSE - EXTENT, EXTENT - (at[0] + 0.5) / COARSE, 2 * r))
            left &= (xs - at[1]) ** 2 + (ys - at[0]) ** 2 > max(1.0, (r * COARSE) ** 2)
        # Which holes cannot share a stencil; then the holes with most
        # such neighbours first, each on the first stencil free of them.
        near = [[k for k, (a, b, e) in enumerate(holes) if k != h and math.hypot(x - a, y - b) - (d + e) / 2 < WEB] for h, (x, y, d) in enumerate(holes)]
        on = [-1] * len(holes)
        for h in sorted(range(len(holes)), key=lambda h: -len(near[h])):
            taken = {on[k] for k in near[h]}
            on[h] = next(k for k in range(99) if k not in taken)
        sheets += [(name, [holes[h] for h in range(len(holes)) if on[h] == k]) for k in range(max(on, default=-1) + 1)]
    return sheets


def drawn(sheets, fill, size):
    """The piece as cast: the fill, and the dots, the first dabbed on
    top."""
    big = Image.new("RGB", (2 * size, 2 * size), tuple(int(v) for v in srgb(hexed(fill))))
    pen = ImageDraw.Draw(big)
    for name, dots in reversed(sheets):
        colour = tuple(int(v) for v in srgb(hexed(PIGMENT[name])))
        for x, y, d in dots:
            cx, cy = (x + EXTENT) * PX * 2, (EXTENT - y) * PX * 2
            pen.ellipse((cx - d * PX, cy - d * PX, cx + d * PX, cy + d * PX), fill=colour)
    return linear(np.asarray(big.resize((size, size), Image.LANCZOS)))


def main(which="test"):
    job = JOBS[which]
    out = os.path.join(HERE, "out")
    verts, faces, frames = cast.base.dodecahedron()
    flat = cast.drawn_in(cast.outline(verts, faces[0]), cast.GAP + cast.STENCIL_IN)
    edge = [(x * cast.R / math.sqrt(x * x + y * y + cast.RHO ** 2), y * cast.R / math.sqrt(x * x + y * y + cast.RHO ** 2)) for x, y in flat]   # as seen from outside
    size = int(2 * EXTENT * PX)
    ys, xs = np.mgrid[0:size, 0:size]
    xs, ys = (xs + 0.5) / PX - EXTENT, EXTENT - (ys + 0.5) / PX
    if which == "map":
        # Seen with north up: the piece's outline turned to match.
        u, w, axis = frames[MAP_PIECE - 1]
        east = cast.unit(cast.cross((0.0, 0.0, 1.0), axis))
        north = cast.cross(axis, east)
        edge = [(x * cast.dot(u, east) + y * cast.dot(w, east), x * cast.dot(u, north) + y * cast.dot(w, north)) for x, y in edge]
        target = map_picture(xs, ys, axis)
    else:
        target = test_picture(xs, ys)
    shape = lambda x, y, margin: cast.inside(edge, x, y, margin)
    image = Image.new("L", (size, size), 0)
    ImageDraw.Draw(image).polygon([((x + EXTENT) * PX, (EXTENT - y) * PX) for x, y in edge], fill=255)
    mask = np.asarray(image) > 0

    panels, rows = [("the picture", target)], []
    wanted = blurred(target, FAR)
    for way in job["ways"]:
        sheets = flat_for(way, map_picture(xs, ys, axis, parts=True), mask) if way[3] == "flat" else screens_for(way, job["fill"], target, shape)
        got = drawn(sheets, job["fill"], size)
        off = np.sqrt(((blurred(got, FAR) - wanted) ** 2).sum(axis=2))[mask].mean()
        bare = (np.abs(got - hexed(job["fill"])).sum(axis=2) < 0.02)[mask].mean()
        holes = [d for _, dots in sheets for _, _, d in dots]
        rows.append({"way": way[0], "pigments": list(way[1]), "lattice": way[2], "stencils_each": way[3], "stencils": len(sheets), "stencils_by_pigment": {name: sum(1 for k, _ in sheets if k == name) for name in way[1]}, "dots": len(holes),
                     "holes": [min(holes), max(holes)], "most_holes_in_one": max(len(d) for _, d in sheets), "covered": float(1 - bare), "off": float(off)})
        if way[3] == "flat":
            print("  " + ", ".join(f"{name}: {sum(1 for k, _ in sheets if k == name)} stencils, {sum(len(d) for k, d in sheets if k == name)} holes" for name in way[1])
                  + f"; {sum(1 for d in holes if d >= 2.0)} holes of 2 mm and over, {sum(1 for d in holes if d < 1.0)} under 1")
        print(f"{way[0]}: {len(sheets)} stencils, {len(holes)} holes of {min(holes):.2f} to {max(holes):.2f}, {100 * (1 - bare):.0f} % of the face covered; off the picture by {off:.3f} from afar")
        panels.append((f"{len(sheets)} stencils: {way[0]}", got))

    pad, head = 16, 30
    sheet = Image.new("RGB", (len(panels) * (size + pad) + pad, 2 * (size + pad) + head + pad), "white")
    pen = ImageDraw.Draw(sheet)
    for n, (name, rgb) in enumerate(panels):
        for row, picture in enumerate((rgb, blurred(rgb, FAR))):
            shown = np.where(mask[..., None], picture, np.ones(3))
            sheet.paste(Image.fromarray(srgb(shown)), (pad + n * (size + pad), head + row * (size + pad)))
        pen.text((pad + n * (size + pad), 10), name, fill=(0, 0, 0))
    pen.text((pad, head + 2 * size + pad + 2), f"above: close up. below: from across a room (blurred {FAR:g} mm). One piece, 60 mm across, seen flat from outside.", fill=(0, 0, 0))
    sheet.save(os.path.join(out, job["file"] + ".png"), optimize=True)
    with open(os.path.join(out, job["file"] + ".json"), "w") as f:
        json.dump({"web": WEB, "fill": job["fill"], "pigments": {n: PIGMENT[n] for way in job["ways"] for n in way[1]}, "far_mm": FAR, "ways": rows}, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "test")
