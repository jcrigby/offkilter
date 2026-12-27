"""The film's flat shots: title, captions and the algebra's drawings,
each a function of time returning an SVG, rasterised frame by frame
with Playwright's Chromium.

    python3 examples/puzzle-lock/video/flat.py <shot> [fps]     # frames to out/frames/<shot>/
    python3 examples/puzzle-lock/video/flat.py <shot> 0         # one frame, the middle, as look.png
    python3 examples/puzzle-lock/video/flat.py all
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "out", "frames")
W, H = 1280, 720
BEAT = 0.8
PAPER, INK, DIM, BLUE, OCHRE, SHADE, RED = "#f3eee4", "#1f1d1a", "#6e6861", "#1f6fb5", "#8a5a00", "#f1dfb9", "#c8321a"
SERIF = "font-family=\"'DejaVu Serif', Georgia, serif\""
SANS = "font-family=\"'DejaVu Sans', Helvetica, sans-serif\""


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def ramp(t, t0, t1):
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def page(body, background=PAPER):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{background}"/>{body}</svg>'


def text(x, y, s, size=28, fill=INK, anchor="middle", weight="normal", style="normal", opacity=1.0, font=SERIF, spacing=0):
    return (f'<text x="{x}" y="{y}" {font} font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" '
            f'font-style="{style}" opacity="{opacity:.3f}" letter-spacing="{spacing}">{s}</text>')


def card(lines, t, background=PAPER, ink=INK):
    """Lines of (text, size, style, when) fading in at their times,
    stacked round the middle."""
    total = sum(l[1] * 1.6 for l in lines)
    y = H / 2 - total / 2 + lines[0][1]
    out = []
    for s, size, style, when in lines:
        o = ramp(t, when, when + 0.9)
        out.append(text(W / 2, y + 12 * (1 - o), s, size, ink, style=("italic" if style == "i" else "normal"),
                        weight=("bold" if style == "b" else "normal"), opacity=o, spacing=(6 if style == "caps" else 0)))
        y += size * 1.6
    return page("".join(out), background)


# -- the shots ------------------------------------------------------------

def shot_1(t, T):
    return card([("WORM ALGEBRA", 64, "caps", 0.4), ("on mechanisms that push and will not be pushed", 30, "i", 2.2)], t, "#141312", PAPER)


def shot_5(t, T):
    return card([("AXIOM", 26, "caps", 0.2), ("Worms move racks.", 48, "n", 1.4), ("Racks move nothing.", 48, "n", 3.4)], t)


def shot_27(t, T):
    return card([("Open problem six.", 40, "n", 0.2), ("Purpose.", 40, "i", 1.4)], t, "#141312", PAPER)


def dot(x, y, r, fill, stroke=INK, width=2.5, opacity=1.0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity:.3f}"/>'


def square(x, y, r, fill, opacity=1.0):
    return f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="{fill}" stroke="{INK}" stroke-width="2.5" opacity="{opacity:.3f}"/>'


def line(a, b, u=1.0, stroke=INK, width=3, dash=None, opacity=1.0):
    x = a[0] + (b[0] - a[0]) * u
    y = a[1] + (b[1] - a[1]) * u
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{a[0]}" y1="{a[1]}" x2="{x:.1f}" y2="{y:.1f}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"{d} opacity="{opacity:.3f}"/>'


def shot_9(t, T):
    """Theorem 1: the graph of the two-rack design at its start. Racks
    are squares, worms circles; lines where teeth are in a thread; the
    groups ringed; the hands counted."""
    cx = W / 2
    racks = {"one": (cx - 200, 330), "two": (cx + 200, 330)}
    worms = {"A": (cx - 330, 190), "C": (cx - 330, 470), "S": (cx, 330), "B": (cx + 330, 190), "D": (cx + 330, 470)}
    edges = [("one", "A"), ("one", "S"), ("two", "B"), ("two", "D")]
    idle = [("one", "C"), ("two", "S")]
    out = [text(cx, 80, "THEOREM 1 · IT TAKES ALL", 24, DIM, spacing=4)]
    o = ramp(t, 0.3, 1.2)
    for n, (x, y) in racks.items():
        out.append(square(x, y, 26, "#d9b47a", o))
        out.append(text(x, y + 38, "rack " + n, 20, INK, opacity=o, font=SANS))
    o = ramp(t, 1.2, 2.2)
    for n, (x, y) in worms.items():
        out.append(dot(x, y, 24, "#9fc0d4" if n != "S" else "#e4a27f", opacity=o))
        out.append(text(x, y + 8, n, 22, INK, opacity=o, font=SANS, weight="bold"))
    for k, (r, w) in enumerate(edges):
        out.insert(1, line(racks[r], worms[w], ramp(t, 3.0 + 0.8 * k, 3.8 + 0.8 * k)))
    o = ramp(t, 6.5, 7.3)
    for r, w in idle:
        out.insert(1, line(racks[r], worms[w], 1.0, DIM, 2, "6 8", 0.5 * o))
    out.append(text(cx, 560, "a line where a worm has teeth in its thread; dashed, where it faces a bare zone", 20, DIM, opacity=o, font=SANS))
    o = ramp(t, 8.5, 9.5)
    for (x, y, rx, ry) in ((cx - 200, 300, 220, 180), (cx + 200, 330, 220, 190)):
        out.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" stroke="{OCHRE}" stroke-width="3" stroke-dasharray="10 7" opacity="{o:.3f}"/>')
    out.append(dot(worms["C"][0], worms["C"][1], 44, "none", OCHRE, 3, o))
    o = ramp(t, 12.5, 13.5)
    out.append(text(cx - 200, 140, "two worms: two hands", 24, OCHRE, opacity=o))
    out.append(text(cx + 200, 140, "two worms: two hands", 24, OCHRE, opacity=o))
    out.append(text(worms["C"][0], 540, "one worm, no rack:", 20, OCHRE, opacity=o))
    out.append(text(worms["C"][0], 566, "spins, pointlessly", 20, OCHRE, opacity=o, style="italic"))
    return page("".join(out))


def shot_14(t, T):
    """Theorem 4: hands against travel for It Takes Two; the area fills;
    the sum appears."""
    x0, x1, y0, y1 = 240, 1040, 560, 200
    sx = (x1 - x0) / 20.0
    sy = (y0 - y1) / 3.0
    out = [text(W / 2, 80, "THEOREM 4 · THE AREA RULE", 24, DIM, spacing=4)]
    o = ramp(t, 0.3, 1.2)
    out.append(line((x0, y0), (x1 + 20, y0), 1.0, INK, 2, opacity=o))
    out.append(line((x0, y0), (x0, y1 - 20), 1.0, INK, 2, opacity=o))
    for v in (0, 4, 8, 12, 16, 20):
        out.append(text(x0 + v * sx, y0 + 30, str(v), 20, DIM, opacity=o, font=SANS))
    for v in (1, 2, 3):
        out.append(text(x0 - 24, y0 - v * sy + 7, str(v), 20, DIM, anchor="end", opacity=o, font=SANS))
    out.append(text((x0 + x1) / 2, y0 + 58, "travel, mm", 22, DIM, opacity=o))
    out.append(text(x0 - 70, (y0 + y1) / 2, "hands", 22, DIM, opacity=o))
    fill = 16.0 * ramp(t, 2.0, 6.0)
    out.append(f'<rect x="{x0}" y="{y0 - 2 * sy}" width="{fill * sx:.1f}" height="{2 * sy}" fill="{SHADE}" stroke="{OCHRE}" stroke-width="3"/>')
    o = ramp(t, 6.5, 7.5)
    out.append(text(x0 + 8 * sx, y0 - sy + 10, "2 hands × 16 mm", 28, OCHRE, opacity=o))
    o = ramp(t, 9.0, 10.0)
    out.append(text(W / 2, 672, "area 32 mm·hands  ÷  lead 6.28 mm  =  5.1 turns of knob", 30, INK, opacity=o))
    o = ramp(t, 13.0, 14.0)
    out.append(text(W / 2, 708, "however they are shared out", 24, DIM, opacity=o, style="italic"))
    return page("".join(out))


# The configuration square of the two-rack design.
P = 2 * math.pi
SQ = {"ox": 300, "oy": 640, "s": 8.0}        # rack one along x, rack two up, mm to px


def sq(x, y):
    return SQ["ox"] + x * SQ["s"], SQ["oy"] - y * SQ["s"]


def square_drawing(t, axes=0.0, cells=0.0, shade=0.0, leaves=0.0, labels=0.0):
    out = []
    (ax, ay), (bx, by) = sq(0, 0), sq(60, 60)
    if axes > 0:
        out.append(f'<rect x="{ax}" y="{by}" width="{bx - ax}" height="{ay - by}" fill="none" stroke="{INK}" stroke-width="2.5" opacity="{axes:.3f}"/>')
        for v in (0, 30, 60):
            out.append(text(sq(v, 0)[0], ay + 32, str(v), 20, DIM, opacity=axes, font=SANS))
        for v in (0, 20, 60):
            out.append(text(ax - 16, sq(0, v)[1] + 7, str(v), 20, DIM, anchor="end", opacity=axes, font=SANS))
        out.append(text((ax + bx) / 2, ay + 70, "rack one, mm", 22, DIM, opacity=axes))
        out.append(f'<text transform="translate({ax - 60},{(ay + by) / 2}) rotate(-90)" {SERIF} font-size="22" fill="{DIM}" text-anchor="middle" opacity="{axes:.3f}">rack two, mm</text>')
        out.append(text(ax - 10, ay + 32, "shut", 20, INK, anchor="end", opacity=axes))
        out.append(text(bx + 12, by - 12, "open", 20, INK, anchor="start", opacity=axes))
    if shade > 0:
        (cx0, cy0), (cx1, cy1) = sq(0, 60), sq(30, 20)
        out.append(f'<rect x="{cx0}" y="{cy0}" width="{cx1 - cx0}" height="{cy1 - cy0}" fill="{SHADE}" opacity="{shade:.3f}"/>')
    if cells > 0:
        out.append(line(sq(30, 0), sq(30, 60), cells, INK, 1.5))
        out.append(line(sq(0, 20), sq(60, 20), cells, INK, 1.5))
    if leaves > 0:
        k = -4
        while k * P < 60:
            c = k * P
            a, b = max(0, 20 - c), min(30, 60 - c)
            if b > a:
                out.append(line(sq(a, a + c), sq(b, b + c), 1.0, OCHRE, 1.2, "5 4", leaves))
            for gx, gy in ((20 - c, 20), (30, 30 + c)):
                if 0 < gx <= 30 and 20 <= gy < 60:
                    x, y = sq(gx, gy)
                    out.append(dot(x, y, 5, PAPER, OCHRE, 2.5, leaves))
            k += 1
    if labels > 0:
        for (x, y, s) in ((15, 10, "A+S  ·  B+D"), (45, 10, "A+C  ·  B+D"), (45, 40, "A+C  ·  B+S")):
            px, py = sq(x, y)
            out.append(text(px, py, s, 20, INK, opacity=labels, font=SANS))
            out.append(text(px, py + 26, "two hands", 18, DIM, opacity=labels, style="italic"))
        px, py = sq(15, 42)
        out.append(text(px, py - 10, "A+S+B, tied", 20, OCHRE, opacity=labels, font=SANS))
        out.append(text(px, py + 16, "three hands, along the diagonal", 18, OCHRE, opacity=labels, style="italic"))
        out.append(text(px, py + 40, "in only at the gates", 18, OCHRE, opacity=labels, style="italic"))
    return out


def shot_19(t, T):
    out = [text(W / 2, 60, "THE CONFIGURATION SQUARE", 24, DIM, spacing=4)]
    out += square_drawing(t, axes=ramp(t, 0.3, 1.3), cells=ramp(t, 3.0, 4.0), shade=ramp(t, 6.5, 7.5), leaves=ramp(t, 9.5, 10.5), labels=ramp(t, 4.5, 5.5))
    return page("".join(out))


def path_point(u, path):
    """A point `u` (0..1) along a polyline of (x, y) in mm."""
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    lengths = [math.dist(a, b) for a, b in segs]
    total = sum(lengths)
    d = u * total
    for (a, b), L in zip(segs, lengths):
        if d <= L or (a, b) == segs[-1]:
            f = min(1.0, d / L) if L else 1.0
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        d -= L
    return path[-1]


def trail(path, u, stroke, width=5):
    pts = []
    n = 60
    for i in range(n + 1):
        v = u * i / n
        pts.append(path_point(v, path))
    return '<polyline points="' + " ".join(f"{sq(*p)[0]:.1f},{sq(*p)[1]:.1f}" for p in pts) + f'" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def shot_20(t, T):
    out = [text(W / 2, 60, "THE CONFIGURATION SQUARE", 24, DIM, spacing=4)]
    out += square_drawing(t, axes=1, cells=1, shade=1, leaves=1, labels=0.5)
    path = [(0, 0), (60, 0), (60, 60)]
    u = ramp(t, 0.8, T - 1.5)
    out.append(trail(path, u, BLUE))
    x, y = sq(*path_point(u, path))
    out.append(dot(x, y, 9, BLUE, BLUE))
    o = ramp(t, 0.2, 1.0)
    out.append(text(W - 240, 160, "hand number: 2", 28, BLUE, opacity=o))
    o = ramp(t, T - 2.0, T - 1.2)
    out.append(text(W - 240, 200, "rack one out first", 22, DIM, opacity=o, style="italic"))
    return page("".join(out))


def shot_21(t, T):
    out = [text(W / 2, 60, "THE CONFIGURATION SQUARE", 24, DIM, spacing=4)]
    out += square_drawing(t, axes=1, cells=1, shade=1, leaves=1, labels=0.5)
    path = [(0, 0), (0, 20)]
    u = ramp(t, 0.5, 2.2)
    out.append(trail(path, u, RED))
    x, y = sq(*path_point(u, path))
    out.append(dot(x, y, 9, RED, RED))
    o = ramp(t, 2.4, 3.0)
    out.append(text(W - 240, 160, "three hands", 28, RED, opacity=o))
    out.append(text(W - 240, 200, "find a friend", 22, DIM, opacity=o, style="italic"))
    return page("".join(out))


# -- section 10: knobs that push ---------------------------------------------
# The times in these shots are where the sentences start in their
# narration (ffmpeg's silencedetect on out/narr/NN.wav): change the
# words and they want measuring again.

WOOD, WOOD_LIGHT, END_GRAIN = "#3b2417", "#5c3b26", "#c9a77c"


def rect(x, y, w, h, fill, stroke=INK, width=2.5, opacity=1.0, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity:.3f}"/>'


def spin_marks(x, y, h, phase, opacity=1.0):
    """Teeth on a knob seen side on: stripes that slide as it turns."""
    out = []
    n = 7
    for k in range(n):
        u = ((k + phase) % n) / n
        yy = y - h / 2 + u * h
        out.append(line((x - 9, yy), (x + 9, yy), 1.0, INK, 1.5, opacity=opacity))
    return "".join(out)


def thread_marks(x0, x1, y, h, phase, opacity=1.0):
    """A worm's thread seen side on: slanted lines that drift as it turns."""
    out = []
    pitch = 26.0
    k = -1
    while True:
        xx = x0 + ((k + phase) * pitch)
        k += 1
        if xx > x1 + pitch:
            break
        a, b = (xx, y - h / 2), (xx + 10, y + h / 2)
        if a[0] < x0 or b[0] > x1:
            continue
        out.append(line(a, b, 1.0, INK, 2.5, opacity=opacity))
    return "".join(out)


def shot_22(t, T):
    """Switches: a push-push spindle, side on. Out, the knob spins and
    the worm does not; pushed, the lug enters the socket and the worm
    turns the rack; pushed again, it springs out and the worm holds."""
    out = [text(W / 2, 80, "SWITCHES", 24, DIM, spacing=4)]
    o = ramp(t, 0.3, 1.2)
    y = 330
    push = ramp(t, 9.0, 9.7) - ramp(t, 11.8, 12.4)            # 0 out, 1 in
    dx = 60.0 * push
    spinning = 4.0 <= t
    driving = 9.7 <= t <= 11.8
    knob_phase = 1.8 * t if spinning else 0.0
    worm_phase = 1.8 * (min(t, 11.8) - 9.7) if t > 9.7 else 0.0
    # the housing wall with its bore, and the rack under the worm
    out.append(rect(520, y - 110, 30, 220, "#d8d2c6", DIM, 1.5, o))
    out.append(rect(520, y - 14, 30, 28, PAPER, DIM, 1.5, o))
    rack_x = 680 + 14.0 * worm_phase / 1.8
    out.append(rect(rack_x - 40, y + 52, 420, 34, SHADE, OCHRE, 2, o))
    for k in range(15):
        xx = rack_x - 30 + k * 26
        out.append(f'<polygon points="{xx},{y + 52} {xx + 8},{y + 38} {xx + 16},{y + 52}" fill="{SHADE}" stroke="{OCHRE}" stroke-width="2" opacity="{o:.3f}"/>')
    # the worm and its socket
    out.append(rect(640, y - 40, 340, 80, "#9fc0d4", INK, 2.5, o, rx=6))
    out.append(thread_marks(660, 960, y, 70, worm_phase, o))
    out.append(rect(640, y - 16, 34, 32, PAPER, INK, 2, o))
    # the spindle, the lug and the knob, which slide together
    out.append(rect(200 + dx, y - 9, 420, 18, "#b9b2a6", INK, 2, o))
    out.append(rect(600 + dx, y - 13, 40, 26, "#7d776e", INK, 2, o))
    out.append(rect(170 + dx, y - 70, 32, 140, "#9fc0d4", INK, 2.5, o, rx=4))
    out.append(spin_marks(186 + dx, y, 130, knob_phase, o))
    # what is said, as it is said
    out.append(text(186, y + 120, "out: spins, drives nothing", 22, DIM, style="italic", opacity=ramp(t, 4.0, 4.8) * (1 - ramp(t, 9.0, 9.4)) + ramp(t, 12.4, 13.0)))
    out.append(text(246, y + 120, "in: drives the worm", 22, BLUE, opacity=ramp(t, 9.4, 9.9) * (1 - ramp(t, 11.8, 12.2))))
    out.append(text(810, y - 70, "turned by nobody", 22, DIM, style="italic", opacity=ramp(t, 13.2, 14.0)))
    out.append(text(810, y + 140, "it holds", 34, OCHRE, opacity=ramp(t, 16.9, 17.6)))
    return page("".join(out))


def shot_23(t, T):
    """Theorem 7: a rack with two worms; one knob in and turning, the
    other out. Hands are offered; the rack does not move."""
    cx, cy = W / 2, 330
    out = [text(W / 2, 80, "THEOREM 7 · NOBODY'S HAND", 24, DIM, spacing=4)]
    o = ramp(t, 1.5, 2.3)
    A, B = (cx - 250, cy), (cx + 250, cy)
    out.append(line((cx - 26, cy), A, 1.0, INK, 3, opacity=o))
    out.append(line((cx + 26, cy), B, 1.0, INK, 3, opacity=o))
    out.append(square(cx, cy, 26, "#d9b47a", o))
    out.append(text(cx, cy + 58, "rack", 20, INK, opacity=o, font=SANS))
    out.append(dot(A[0], A[1], 30, "#9fc0d4", opacity=o))
    out.append(text(A[0], A[1] + 9, "A", 24, INK, opacity=o, font=SANS, weight="bold"))
    out.append(text(A[0], A[1] + 66, "in", 20, BLUE, opacity=o, font=SANS))
    out.append(f'<circle cx="{B[0]}" cy="{B[1]}" r="30" fill="{PAPER}" stroke="{INK}" stroke-width="2.5" stroke-dasharray="6 5" opacity="{o:.3f}"/>')
    out.append(text(B[0], B[1] + 9, "B", 24, INK, opacity=o, font=SANS, weight="bold"))
    out.append(text(B[0], B[1] + 66, "out", 20, DIM, opacity=o, font=SANS))
    # hands offered to A, one after another
    for k, t0 in enumerate((5.1, 5.9, 6.7)):
        ok = ramp(t, t0, t0 + 0.4)
        out.append(text(A[0] - 120, cy - 60 + 34 * k, "+ a hand", 22, BLUE, anchor="end", opacity=ok, style="italic"))
    out.append(text(cx, cy - 60, "does not move", 26, RED, opacity=ramp(t, 6.0, 6.8)))
    out.append(text(B[0], cy + 130, "not a hand", 26, OCHRE, opacity=ramp(t, 7.6, 8.3)))
    out.append(text(B[0], cy + 166, "an obstacle with a handle", 22, OCHRE, style="italic", opacity=ramp(t, 11.6, 12.3)))
    return page("".join(out))


def mango_path(cx, cy, s=1.0):
    """A smooth asymmetric outline: fuller at one end, a slight hook."""
    pts = [(-230, 10), (-215, -95), (-90, -150), (60, -140), (190, -95), (245, -5), (205, 95), (70, 150), (-90, 140), (-205, 95)]
    pts = [(cx + x * s, cy + y * s) for x, y in pts]
    n = len(pts)
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} "
    for i in range(n):          # a closed Catmull-Rom spline through the points, as cubic Beziers
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C {c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} "
    return d + "Z"


def dowel(x, y, out_by, turning, t, opacity):
    """A dowel end seen from above the skin: flush, it is a ring of end
    grain; popped out, it stands proud with a shadow."""
    h = 16.0 * out_by
    parts = []
    if h > 0.5:
        parts.append(f'<ellipse cx="{x + h * 0.5:.1f}" cy="{y + h * 0.6:.1f}" rx="16" ry="12" fill="#000" opacity="{0.35 * opacity * out_by:.3f}"/>')
        parts.append(rect(x - 15, y - h, 30, h, END_GRAIN, INK, 1.5, opacity))
    parts.append(f'<ellipse cx="{x}" cy="{y - h:.1f}" rx="15" ry="11" fill="{END_GRAIN}" stroke="{INK}" stroke-width="1.5" opacity="{opacity:.3f}"/>')
    parts.append(f'<ellipse cx="{x}" cy="{y - h:.1f}" rx="7" ry="5" fill="none" stroke="#8a6a44" stroke-width="1" opacity="{opacity:.3f}"/>')
    if turning:
        a = (t * 4.0) % (2 * math.pi)
        parts.append(f'<path d="M {x + 24 * math.cos(a):.1f} {y - h + 18 * math.sin(a):.1f} A 24 18 0 0 1 {x + 24 * math.cos(a + 1.6):.1f} {y - h + 18 * math.sin(a + 1.6):.1f}" fill="none" stroke="{BLUE}" stroke-width="3" opacity="{opacity:.3f}"/>')
    return "".join(parts)


def shot_24(t, T):
    """Interlocks: the mango. The button, then a dowel, then the other,
    then both turned, and the drawer comes out with what it was for."""
    out = [text(W / 2, 70, "INTERLOCKS", 24, DIM, spacing=4)]
    o = ramp(t, 3.5, 4.4)
    cx, cy = 560, 330
    drawer = 90.0 * ramp(t, 15.4, 17.8)
    # the drawer, behind the skin, sliding out of the underside
    if drawer > 0.5:
        out.append(rect(cx - 110, cy + 80, 220, 60 + drawer, WOOD_LIGHT, INK, 2, o))
        out.append(rect(cx - 96, cy + 92 + drawer, 192, 38, "#2a1a10", INK, 1, o))
        out.append(f'<path d="{mango_path(cx, cy + 110 + drawer, 0.1)}" fill="#d9a441" stroke="{INK}" stroke-width="1" opacity="{o * ramp(t, 16.8, 17.6):.3f}"/>')
    out.append(f'<defs><linearGradient id="wood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{WOOD_LIGHT}"/><stop offset="1" stop-color="{WOOD}"/></linearGradient></defs>')
    out.append(f'<path d="{mango_path(cx, cy)}" fill="url(#wood)" stroke="{INK}" stroke-width="2.5" opacity="{o:.3f}"/>')
    for k in range(5):                               # grain
        yy = cy - 90 + 42 * k
        out.append(f'<path d="M {cx - 200} {yy + 8} Q {cx} {yy - 22} {cx + 200} {yy + 6}" fill="none" stroke="#6e4a30" stroke-width="1.2" opacity="{0.6 * o:.3f}"/>')
    out.append(f'<path d="M {cx - 112} {cy + 80} L {cx + 112} {cy + 80}" stroke="#6e4a30" stroke-width="1.2" stroke-dasharray="4 4" opacity="{o:.3f}"/>')
    # the button: a dot nobody notices, which flinches when pushed
    press = ramp(t, 5.3, 5.6) - ramp(t, 5.6, 5.9)
    bx, by = cx - 60, cy - 105
    out.append(f'<circle cx="{bx}" cy="{by}" r="{7 - 2 * press:.1f}" fill="{WOOD_LIGHT}" stroke="#7a5638" stroke-width="1.2" opacity="{o:.3f}"/>')
    out.append(f'<circle cx="{bx}" cy="{by}" r="{14 + 30 * ramp(t, 5.3, 6.3):.1f}" fill="none" stroke="{BLUE}" stroke-width="2" opacity="{o * (ramp(t, 5.3, 5.5) - ramp(t, 5.8, 6.4)):.3f}"/>')
    turning = 14.7 <= t <= 17.8
    out.append(dowel(cx - 190, cy + 5, ramp(t, 10.6, 11.2), turning, t, o))
    out.append(dowel(cx + 205, cy - 10, ramp(t, 13.1, 13.7), turning, t, o))
    out.append(text(bx, by - 26, "A", 20, PAPER, opacity=o, font=SANS, weight="bold"))
    out.append(text(cx - 190, cy + 62, "B", 20, PAPER, opacity=o, font=SANS, weight="bold"))
    out.append(text(cx + 205, cy + 47, "C", 20, PAPER, opacity=o, font=SANS, weight="bold"))
    out.append(text(bx, by - 52, "(nothing, visibly)", 20, DIM, style="italic", opacity=ramp(t, 6.9, 7.5) * (1 - ramp(t, 9.2, 9.8))))
    # the order, lit as it is done
    steps = [("push A", 5.3), ("push B", 10.6), ("push C", 13.1), ("turn B and C together", 14.7)]
    for k, (s, t0) in enumerate(steps):
        lit = ramp(t, t0, t0 + 0.4)
        out.append(text(940, 230 + 44 * k, f"{k + 1}  {s}", 24, INK if lit > 0.5 else DIM, anchor="start", opacity=o * (0.35 + 0.65 * lit)))
    o2 = ramp(t, 18.1, 18.9)
    out.append(text(W / 2, 630, "the second mango:  A,  B,  A again,  C,  turn", 26, OCHRE, opacity=o2))
    out.append(text(W / 2, 672, "nobody is told", 22, DIM, style="italic", opacity=ramp(t, 23.5, 24.1)))
    return page("".join(out))


def shot_25(t, T):
    return card([("THEOREM 8 · NO REGRETS, AGAIN", 24, "caps", 0.2),
                 ("", 14, "n", 0.0),
                 ("Every push can be pushed back.", 40, "n", 1.5),
                 ("A push changes only its own switch,", 28, "n", 4.1),
                 ("and no interlock reads its own switch.", 28, "n", 6.5),
                 ("∎", 28, "n", 9.4),
                 ("Only a ratchet knows which way it is going,", 26, "i", 13.1),
                 ("and ratchets are not in the algebra.", 26, "i", 16.2)], t)


# -- Appendix A: in Lean --------------------------------------------------

MONO = "font-family=\"'DejaVu Sans Mono', Menlo, monospace\""
PANEL, CODE, KEY, NOTE, NAME = "#1d1c1a", "#ece6da", "#7fb2e5", "#8f877c", "#e3b25c"
KEYWORDS = ("theorem", "def", "fun", "by", "obtain", "refine", "have", "simp", "only", "at", "omega", "Prop", "Int", "Type")


def code_line(x, y, s, size, opacity=1.0, highlight=(), dim=False):
    """One line of Lean, coloured: keywords blue, comments grey, the
    names in `highlight` amber."""
    import html
    import re
    if "--" in s and not s.lstrip().startswith("/--"):
        body, note = s.split("--", 1)
        note = "--" + note
    elif s.lstrip().startswith("/--"):
        body, note = "", s
    else:
        body, note = s, ""
    spans = []
    for tok in re.split(r"(\s+|[()⟨⟩,:])", body):
        if not tok:
            continue
        colour = NAME if tok in highlight else KEY if tok in KEYWORDS else (NOTE if dim else CODE)
        spans.append(f'<tspan fill="{colour}">{html.escape(tok)}</tspan>')
    if note:
        spans.append(f'<tspan fill="{NOTE}" font-style="italic">{html.escape(note)}</tspan>')
    return (f'<text x="{x}" y="{y}" {MONO} font-size="{size}" opacity="{opacity:.3f}" '
            f'xml:space="preserve">{"".join(spans)}</text>')


def code_panel(lines, t, x, y, w, size=21, highlight=(), lead=1.55):
    """A dark panel of (line, when) that fade in at their times."""
    h = len(lines) * size * lead + size * 1.6
    out = [rect(x, y, w, h, PANEL, stroke="none", rx=10)]
    for i, (s, when) in enumerate(lines):
        o = ramp(t, when, when + 0.6)
        out.append(code_line(x + 28, y + size * 1.5 + i * size * lead, s, size, o, highlight))
    return "".join(out), y + h


def shot_28(t, T):
    return card([("APPENDIX A", 24, "caps", 0.2),
                 ("", 14, "n", 0.0),
                 ("A theorem is not a theorem", 38, "n", 2.3),
                 ("until a machine has agreed with it.", 38, "n", 5.2),
                 ("", 14, "n", 0.0),
                 ("Lean 4 · core only · checked", 24, "i", 9.6)], t)


def shot_29(t, T):
    panel, bottom = code_panel([("/-- The axiom. Worms move racks. Racks move nothing. -/", 0.3),
                                ("def Obeys (eng : W → R → Prop) (m : Motion W R) : Prop :=", 2.9),
                                ("  ∀ w r, eng w r → m.slide r = m.turn w", 4.6)],
                               t, 110, 170, 1060, 23, highlight=("Obeys",))
    return page(text(W / 2, 110, "THE AXIOM, AS A DEFINITION", 22, DIM, spacing=6, opacity=ramp(t, 0.1, 0.8)) + panel
                + text(W / 2, bottom + 110, "A definition cannot be wrong.", 34, INK, opacity=ramp(t, 7.8, 8.6))
                + text(W / 2, bottom + 160, "Only useless.", 34, INK, style="italic", opacity=ramp(t, 10.5, 11.2)))


def shot_30(t, T):
    panel, bottom = code_panel([("-- a step is read with each rack at its lower end", 3.5),
                                ("def low (p q : R → Int) : R → Int := fun r => min (p r) (q r)", 4.6),
                                ("", 0.0),
                                ("theorem no_regrets (s : Step D p q t) : Step D q p (fun w => - t w) := by", 8.3),
                                ("  obtain ⟨hp, hq, unit, ax⟩ := s", 10.0),
                                ("  refine ⟨hq, hp, fun r => ⟨(unit r).2, (unit r).1⟩, fun w r e => ?_⟩", 10.4),
                                ("  have := ax w r (low_comm p q ▸ e)", 10.8),
                                ("  simp only [motion] at this ⊢; omega", 11.2)],
                               t, 70, 150, 1140, 20, highlight=("low", "low_comm", "no_regrets"))
    brace = ramp(t, 12.8, 13.4)
    y0, y1 = 150 + 20 * 1.5 + 4 * 20 * 1.55 - 18, 150 + 20 * 1.5 + 7 * 20 * 1.55 + 8
    return page(text(W / 2, 100, "WHAT A STEP IS", 22, DIM, spacing=6, opacity=ramp(t, 0.1, 0.8)) + panel
                + text(W / 2, bottom + 70, "min is symmetric: that is Theorem 3.", 30, INK, opacity=ramp(t, 8.3, 9.1))
                + line((1222, y0), (1222, y1), stroke=OCHRE, width=4, opacity=brace)
                + text(1210, bottom + 34, "four lines", 22, OCHRE, anchor="end", style="italic", opacity=brace))


ROWS = [("Lemma 1", "the lead cancels", "lead_cancels"),
        ("Theorem 1", "It Takes All", "it_takes_all"),
        ("Theorem 2", "Rigid Company", "rigid_company"),
        ("Theorem 3", "No Regrets", "no_regrets"),
        ("Theorem 4", "The Area Rule", "area_rule"),
        ("Theorem 5", "The Pitch Congruence", "pitch_congruence"),
        ("Theorem 6", "The Inchworm", "inchworm"),
        ("Theorem 7", "Nobody's Hand", "nobodys_hand"),
        ("Theorem 8", "No Regrets, Again", "no_regrets_again"),
        ("Section 9", "two racks, two hands", "hand_number_two"),
        ("The mango", "A, then B, then C", "mango_order"),
        ("The second mango", "the hidden bit", "hidden_bit")]


def shot_31(t, T):
    out = [text(W / 2, 62, "THE REST", 22, DIM, spacing=6, opacity=ramp(t, 0.1, 0.8))]
    focus = ramp(t, 5.6, 6.4)
    for i, (label, name, lean) in enumerate(ROWS):
        when = 1.3 + i * 0.32
        o = ramp(t, when, when + 0.4)
        y = 100 + i * 34
        last = i == len(ROWS) - 1
        fade = 1.0 - 0.55 * focus * (not last)
        ink = RED if last and focus > 0 else INK
        out.append(text(170, y, label, 22, DIM, anchor="start", opacity=o * fade))
        out.append(text(420, y, name, 22, ink, anchor="start", opacity=o * fade))
        out.append(text(740, y, lean, 21, BLUE if not last else ink, anchor="start", font=MONO, opacity=o * fade))
        out.append(text(1080, y, "✓", 26, "#2e7d32", opacity=ramp(t, when + 0.25, when + 0.5) * fade))
    out.append(rect(110, 500, 1060, 84, PANEL, stroke="none", rx=10, opacity=focus))
    out.append(code_line(140, 535, "theorem hidden_bit (r : Run secondMango (st 0 false false false) s l)",
                         19, focus, ("hidden_bit",)))
    out.append(code_line(140, 566, "    (moved : s.pos () ≠ 0) : 2 ≤ l.count .A", 19, ramp(t, 7.2, 8.0), ("hidden_bit",)))
    out.append(text(W / 2, 622, "wherever the drawer has moved, the button has been pushed at least twice", 22, INK,
                    style="italic", opacity=ramp(t, 7.6, 8.4)))
    stamp = ramp(t, 10.2, 10.7)
    out.append(f'<g opacity="{stamp:.3f}" transform="rotate(-8 1110 548)">'
               + rect(1010, 518, 200, 60, "none", stroke="#2e7d32", width=4, rx=6)
               + text(1110, 560, "CHECKED", 28, "#2e7d32", weight="bold", spacing=4) + "</g>")
    return page("".join(out))


def shot_32(t, T):
    term = [("$ lake build", 0.2), ("Build completed successfully (15 jobs).", 0.9),
            ("$ lake env lean Check.lean", 3.9),
            ("'WormAlgebra.Mango.hidden_bit' depends on axioms: [propext, Classical.choice, Quot.sound]", 4.5)]
    h = 4 * 20 * 1.6 + 30
    out = [rect(110, 70, 1060, h, PANEL, stroke="none", rx=10)]
    for i, (s, when) in enumerate(term):
        colour = "#9ccc65" if s.startswith("Build") else CODE
        out.append(text(140, 110 + i * 32, s, 18, colour, anchor="start", font=MONO,
                        opacity=ramp(t, when, when + 0.4)))
    tallies = [("≈ 770", "lines", 0.2), ("2", "seconds", 2.4), ("3", "axioms, none of them ours", 3.8),
               ("0", "sorry", 6.7), ("0", "regrets (Theorem 3)", 8.0)]
    for i, (n, what, when) in enumerate(tallies):
        o = ramp(t, when, when + 0.6)
        y = 330 + i * 70
        out.append(text(470, y, n, 46, RED if n == "0" else INK, anchor="end", opacity=o))
        out.append(text(500, y, what, 32, INK, anchor="start", style=("italic" if what == "sorry" else "normal"),
                        opacity=o, font=(MONO if what == "sorry" else SERIF)))
    return page("".join(out))


def shot_33(t, T):
    return card([("Nothing in this film has been built.", 36, "n", 0.2),
                 ("All of it has been proved.", 36, "n", 2.7),
                 ("", 14, "n", 0.0),
                 ("Purpose remains open.", 36, "i", 4.8)], t, "#141312", PAPER)


# -- Erratum: notation ----------------------------------------------------

def cham_font():
    """Noto Sans Cham, for ꩜, embedded in the frame; `setup.sh` fetches
    it. Without it Chromium falls back to Unifont, which has ꩜ in
    bitmap."""
    import base64
    tools = os.environ.get("FILM_TOOLS", os.path.expanduser("~/.cache/worm-film"))
    path = os.path.join(tools, "fonts", "NotoSansCham-Regular.ttf")
    if not os.path.exists(path):
        return ""
    data = base64.b64encode(open(path, "rb").read()).decode()
    return f"<style>@font-face{{font-family:'Noto Sans Cham';src:url(data:font/ttf;base64,{data})}}</style>"


GLYPH = "font-family=\"'Noto Sans Cham', FreeSerif, 'DejaVu Sans', 'Noto Color Emoji', serif\""
CHAM = None


def shot_34(t, T):
    global CHAM
    if CHAM is None:
        CHAM = cham_font()
    out = [CHAM, text(W / 2, 80, "ERRATUM", 24, DIM, spacing=6, opacity=ramp(t, 0.2, 0.9)),
           text(W / 2, 140, "The paper had no notation.", 32, INK, opacity=ramp(t, 1.8, 2.6)),
           text(W / 2, 184, "This was a glaring hole.", 28, INK, style="italic", opacity=ramp(t, 5.2, 5.9))]
    cards = [("꩜", "a worm", "CHAM PUNCTUATION SPIRAL", 6.9),
             ("⧢", "a rack", "SHUFFLE PRODUCT", 10.3),
             ("✌", "two hands", "VICTORY HAND", 12.4),
             ("🥭", "the mango", "MANGO", 14.8)]
    for i, (g, what, name, when) in enumerate(cards):
        o = ramp(t, when, when + 0.6)
        x = 220 + i * 280
        out.append(f'<text x="{x}" y="{330 + 10 * (1 - o):.1f}" {GLYPH} font-size="104" fill="{INK}" '
                   f'text-anchor="middle" opacity="{o:.3f}">{g}</text>')
        out.append(text(x, 382, what, 24, INK, opacity=o))
        out.append(text(x, 410, name, 13, DIM, opacity=o, font=SANS, spacing=1))
    o = ramp(t, 16.4, 17.2)
    out.append(f'<text x="{W / 2}" y="505" {GLYPH} font-size="54" fill="{INK}" text-anchor="middle" '
               f'opacity="{o:.3f}">꩜ ⋔ ⧢  ⟹  ⇝⧢ = ↻꩜</text>')
    out.append(text(W / 2, 552, "✓  Notation.lean", 22, "#2e7d32", font=MONO, opacity=ramp(t, 19.3, 19.9)))
    out.append(text(W / 2, 604, "Nobody can type any of them.", 28, INK, style="italic", opacity=ramp(t, 22.0, 22.7)))
    return page("".join(out))


def worm_above(x, y, w, h, slant, opacity=1.0, fill="#a9c0d0"):
    """A worm seen from above: a bar with its thread's lines across it,
    leaning `slant` (px over its height; the sign is the hand)."""
    out = [rect(x - w / 2, y - h / 2, w, h, fill, opacity=opacity, rx=4)]
    n = int(w // 22)
    for k in range(n):
        m = abs(slant) / 2 + 8
        xx = x - w / 2 + m + k * (w - 2 * m) / (n - 1)
        out.append(line((xx - slant / 2, y - h / 2 + 3), (xx + slant / 2, y + h / 2 - 3), 1.0, INK, 2.2, opacity=opacity))
    return "".join(out)


def arrow_flat(a, b, colour=RED, width=4, opacity=1.0):
    """A straight arrow from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    head = [(b[0] - 14 * ux + 7 * uy, b[1] - 14 * uy - 7 * ux), b, (b[0] - 14 * ux - 7 * uy, b[1] - 14 * uy + 7 * ux)]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in head)
    return (line(a, (b[0] - 10 * ux, b[1] - 10 * uy), 1.0, colour, width, opacity=opacity)
            + f'<polygon points="{pts}" fill="{colour}" opacity="{opacity:.3f}"/>')


def shot_38(t, T):
    """Section 11's two warnings: the mirror, and steep worms."""
    out = [text(W / 2, 62, "TWO WARNINGS", 24, DIM, spacing=6, opacity=ramp(t, 0.2, 0.9)),
           line((W / 2, 100), (W / 2, 540), 1.0, DIM, 1.5, opacity=0.5 * ramp(t, 0.6, 1.4))]
    # 1. The mirror. A worm either side of the bolt, seen from above; the
    # lower is the upper's reflection, so its thread leans the other way,
    # until it is replaced by the one that was bought.
    lx, o = 320, ramp(t, 1.4, 2.2)
    bought = ramp(t, 6.6, 7.6)                       # "worms are bought in pairs"
    out.append(text(lx, 128, "1.  Do not draw its mirror image", 26, INK, opacity=o))
    out.append(rect(lx - 170, 285, 340, 50, "#dcc091", opacity=o, rx=3))
    out.append(text(lx, 303, "bolt", 17, DIM, opacity=o, style="italic"))
    out.append(worm_above(lx, 240, 220, 40, 16, o))
    out.append(worm_above(lx, 380, 220, 40, -16 + 32 * bought, o))
    out.append(line((lx - 230, 310), (lx + 230, 310), 1.0, BLUE, 1.5, dash="7 7", opacity=o * (1 - bought)))
    out.append(text(lx + 236, 304, "mirror", 15, BLUE, anchor="end", opacity=o * (1 - bought), font=SANS))
    out.append(text(lx, 206, "right-handed", 17, DIM, opacity=ramp(t, 4.6, 5.3), font=SANS))
    out.append(text(lx, 428, "left-handed", 17, DIM, opacity=ramp(t, 4.6, 5.3) * (1 - bought), font=SANS))
    out.append(text(lx, 428, "right-handed: they are bought in pairs", 17, INK, opacity=bought, font=SANS))
    jam = ramp(t, 7.8, 8.5)
    out.append(arrow_flat((lx - 150, 272), (lx - 60, 272), opacity=jam))
    out.append(arrow_flat((lx - 60, 348), (lx - 150, 348), opacity=jam))
    out.append(text(lx, 486, "one worm says open, the other says shut", 20, RED, opacity=jam, style="italic"))
    # 2. Steep worms. Plunger A is pushed; the bolt goes; plunger B is
    # drawn in by itself.
    rx, o = 960, ramp(t, 9.0, 9.8)
    go = ramp(t, 11.5, 13.6)
    out.append(text(rx, 128, "2.  Do not make the worms steep", 26, INK, opacity=o))
    out.append(rect(rx - 150 + 26 * go, 285, 300, 50, "#dcc091", opacity=o, rx=3))
    out.append(worm_above(rx - 30, 240, 180, 40, 34, o))
    out.append(worm_above(rx - 30, 380, 180, 40, 34, o))
    for sign, name in ((-1, "A"), (1, "B")):
        y0 = 310 + sign * (160 - 30 * go)             # the plunger's outer end
        out.append(rect(rx + 90, min(y0, y0 - sign * 70), 20, 70, "#c7623c", opacity=o, rx=3))
        out.append(f'<text x="{rx + 124}" y="{y0 - sign * 30 + 8:.1f}" {GLYPH} font-size="26" fill="{INK}" opacity="{o:.3f}">⫯{name}</text>')
    out.append(arrow_flat((rx + 74, 154 + 30 * go), (rx + 74, 200 + 30 * go), opacity=o * ramp(t, 10.6, 11.2)))
    out.append(text(rx + 124, 458, "by itself", 18, RED, anchor="start", opacity=ramp(t, 12.6, 13.4), style="italic"))
    said, seen = ramp(t, 14.9, 15.6), ramp(t, 18.1, 18.6)
    out.append(text(rx - 200, 480, "predicted:  it pops out", 20, DIM, anchor="start", opacity=said))
    out.append(line((rx - 202, 474), (rx + 22, 474), seen, RED, 2.5, opacity=seen))
    out.append(text(rx - 200, 514, "observed:  it is drawn in", 20, INK, anchor="start", opacity=seen))
    out.append(f'<text x="{rx + 50}" y="518" {GLYPH} font-size="30" fill="{INK}" opacity="{seen:.3f}">☝</text>')
    out.append(text(W / 2, 580, "✓ zones.py      ✓ plungers.py", 20, "#2e7d32", font=MONO, opacity=ramp(t, 19.7, 20.4)))
    return page("".join(out))


SHOTS = {1: shot_1, 5: shot_5, 9: shot_9, 14: shot_14, 19: shot_19, 20: shot_20, 21: shot_21,
         22: shot_22, 23: shot_23, 24: shot_24, 25: shot_25, 27: shot_27,
         28: shot_28, 29: shot_29, 30: shot_30, 31: shot_31, 32: shot_32, 33: shot_33,
         34: shot_34, 38: shot_38}


def durations():
    with open(os.path.join(HERE, "out", "narration.json")) as f:
        return {int(k): v + BEAT for k, v in json.load(f)["seconds"].items()}


def render(shots, fps=24):
    from playwright.sync_api import sync_playwright
    d = durations()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("PW_CHROMIUM") or None)
        pg = browser.new_page(viewport={"width": W, "height": H})
        for shot in shots:
            T = d[shot]
            out = os.path.join(FRAMES, f"{shot:02d}")
            os.makedirs(out, exist_ok=True)
            frames = [(T / 2.0, os.path.join(out, "look.png"))] if fps == 0 else [(i / fps, os.path.join(out, f"{i:05d}.png")) for i in range(round(T * fps))]
            for t, path in frames:
                if os.path.exists(path):
                    continue
                pg.set_content(f'<html><body style="margin:0;background:{PAPER}">{SHOTS[shot](t, T)}</body></html>')
                pg.screenshot(path=path)
            print(f"shot {shot}: {len(frames)} frames")
        browser.close()


def chips():
    """The notation labels of `notation.py`, one transparent PNG each,
    for `make.py cut` to lay over the frames: the symbols large on a
    dark ground, what they mean small beside them."""
    import html
    from playwright.sync_api import sync_playwright
    from notation import NOTATION
    out = os.path.join(HERE, "out", "chips")
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("PW_CHROMIUM") or None)
        pg = browser.new_page(viewport={"width": W, "height": 200}, device_scale_factor=1)
        for shot, labels in NOTATION.items():
            for i, (_, symbols, gloss) in enumerate(labels):
                big = html.escape(symbols)
                for g in "꩜⧢☝✌🥭":               # small in their fonts: brought up to the rest
                    big = big.replace(g, f'<span style="font-size:1.35em;line-height:1">{g}</span>')
                pg.set_content(
                    f'<html><head>{cham_font()}</head><body style="margin:0;background:transparent">'
                    f'<div id="c" style="display:inline-flex;align-items:center;gap:14px;height:46px;padding:0 16px;'
                    f'background:rgba(29,28,26,0.82);border-radius:8px">'
                    f'<span style="font-family:\'DejaVu Serif\', \'Noto Sans Cham\', FreeSerif, \'DejaVu Sans\', \'Noto Color Emoji\', serif;'
                    f'font-size:30px;color:{PAPER}">{big}</span>'
                    f'<span style="font-family:\'DejaVu Serif\', serif;font-style:italic;font-size:16px;color:#c9c1b4">'
                    f'{html.escape(gloss)}</span></div></body></html>')
                pg.locator("#c").screenshot(path=os.path.join(out, f"{shot:02d}_{i}.png"), omit_background=True)
        browser.close()
    print(f"chips: {sum(len(v) for v in NOTATION.values())} in {out}")


if __name__ == "__main__":
    if sys.argv[1] == "chips":
        chips()
        sys.exit()
    which = sys.argv[1]
    fps = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    render(sorted(SHOTS) if which == "all" else [int(which)], fps)
