"""The film's flat shots: the title, the puzzle ball, a section of a
face, the committed side elevations and the last card, each a function
of time returning an SVG, rasterised with Chromium through Playwright
(`raster.js`, Node).

    python3 examples/dome-router/video/flat.py <shot> [fps]     # frames to out/frames/<shot>/ (a still shot: still.png)
    python3 examples/dome-router/video/flat.py all
"""
import base64
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTER = os.path.dirname(HERE)
FRAMES = os.path.join(HERE, "out", "frames")
W, H = 1280, 720
BEAT = 0.8
PAPER, INK, DIM, WOOD, PRINT, BLUE, NIGHT = "#f3eee4", "#1f1d1a", "#6e6861", "#d2a46a", "#5f8f63", "#1f4fd8", "#141312"
SERIF = "font-family=\"'DejaVu Serif', Georgia, serif\""


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def ramp(t, t0, t1):
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def page(body, background=PAPER):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{background}"/>{body}</svg>'


def text(x, y, s, size=28, fill=INK, anchor="middle", style="normal", opacity=1.0, spacing=0):
    return (f'<text x="{x}" y="{y}" {SERIF} font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-style="{style}" opacity="{opacity:.3f}" letter-spacing="{spacing}">{s}</text>')


def card(lines, t, background=PAPER, ink=INK):
    total = sum(l[1] * 1.6 for l in lines)
    y = H / 2 - total / 2 + lines[0][1]
    out = []
    for s, size, style, when in lines:
        o = ramp(t, when, when + 0.9)
        out.append(text(W / 2, y + 12 * (1 - o), s, size, ink, style=("italic" if style == "i" else "normal"),
                        opacity=o, spacing=(6 if style == "caps" else 0)))
        y += size * 1.6
    return page("".join(out), background)


def picture(path, caption, width=None):
    """A committed picture on paper, fitted, with a caption under it."""
    data = open(path, "rb").read()
    kind = "svg+xml" if path.endswith(".svg") else "png"
    href = f"data:image/{kind};base64,{base64.b64encode(data).decode()}"
    w, h = (width or W - 160), H - 140
    body = f'<image href="{href}" x="{(W - w) / 2}" y="30" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'
    return page(body + text(W / 2, H - 46, caption, 22, DIM, style="italic"))


def arcpath(cx, cy, r, a0, a1, n=80):
    pts = [(cx + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), cy - r * math.cos(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return pts


def shot_1(t, T):
    return card([("THE DOME ROUTER", 64, "caps", 0.4), ("on cutting a sphere with a machine that will not tilt", 30, "i", 2.0)], t, NIGHT, PAPER)


def shot_2(t, T):
    return picture(os.path.join(ROUTER, "..", "puzzle-sphere", "out", "sphere.png"), "the puzzle sphere: ninety printed pieces, radius sixty", width=560)


def shot_3(t, T):
    """A piece with its face in section, to scale: the piece's top R 60,
    its flat back, the wood on it to R 61.5."""
    k, span = 14.0, 20.0                     # px a mm; the piece's half angle
    cx, cy = W / 2, 320.0 + 61.5 * k          # the ball's centre, below the frame
    P = lambda r, a: (cx + r * k * math.sin(math.radians(a)), cy - r * k * math.cos(math.radians(a)))
    arc = lambda r, a0, a1: [P(r, a0 + (a1 - a0) * i / 80) for i in range(81)]
    back = 54.03
    edge = lambda a: (cx + back * k * math.tan(math.radians(a)), cy - back * k)
    piece = arc(60.0, -span, span) + [edge(span), edge(-span)]
    wood = arc(61.5, -span - 2, span + 2) + arc(60.0, span + 2, -span - 2)
    pts = lambda p: " ".join(f"{x:.1f},{y:.1f}" for x, y in p)
    o1, o2, o3 = ramp(t, 0.3, 1.3), ramp(t, 5.2, 6.2), ramp(t, 10.5, 11.5)
    top60, top615 = P(60.0, 0), P(61.5, 0)
    right60, right615 = P(60.0, span + 2), P(61.5, span + 2)
    lead = lambda a, b: f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{DIM}" stroke-width="1.5"/>'
    body = [text(cx, 110, "concave underneath, convex on top", 30, DIM, style="italic", opacity=ramp(t, 0.8, 1.8)),
            f'<polygon points="{pts(piece)}" fill="{PRINT}" opacity="{o1:.3f}"/>',
            text(cx, top60[1] + 46, "the printed piece", 24, PAPER, opacity=o1),
            text(cx, cy - back * k + 34, "its flat back", 20, DIM, style="italic", opacity=o1),
            f'<g opacity="{o1:.3f}">' + lead(right60, (right60[0] + 120, right60[1] + 30)) + "</g>",
            text(right60[0] + 128, right60[1] + 38, "R 60", 28, INK, anchor="start", opacity=o1),
            f'<polygon points="{pts(wood)}" fill="{WOOD}" opacity="{o2:.3f}"/>',
            f'<g opacity="{o2:.3f}">' + lead(right615, (right615[0] + 120, right615[1] - 40)) + "</g>",
            text(right615[0] + 128, right615[1] - 34, "R 61.5", 28, INK, anchor="start", opacity=o2),
            f'<g opacity="{o2:.3f}">' + lead((top615[0] - 160, top615[1] + 10), (top615[0] - 240, top615[1] - 40)) + "</g>",
            text(top615[0] - 250, top615[1] - 48, "the wood, 1.5 mm", 26, INK, anchor="end", opacity=o2),
            text(cx, H - 70, "the wood carries nothing; the plastic carries everything", 26, DIM, style="italic", opacity=o3),
            text(W - 30, H - 24, "to scale, 14 px a millimetre", 16, DIM, anchor="end")]
    return page("".join(body))


def shot_6(t, T):
    return picture(os.path.join(ROUTER, "out", "concave.svg"), "the concave set-up, three swings drawn over each other: the centre is on the axis, and nothing is there")


def shot_9(t, T):
    return picture(os.path.join(ROUTER, "out", "changeover.svg"), "the same router unit, the links moved to the other pair of holes")


def shot_15(t, T):
    return card([("Open problem one.", 40, "n", 0.2), ("Dust.", 40, "i", 1.0)], t, NIGHT, PAPER)


SHOTS = {1: (shot_1, False), 2: (shot_2, True), 3: (shot_3, False), 6: (shot_6, True), 9: (shot_9, True), 15: (shot_15, False)}


def seconds(shot):
    d = json.load(open(os.path.join(HERE, "out", "narration.json")))["seconds"]
    return d[str(shot)] + BEAT


def raster(svgs, pngs):
    tmp = tempfile.mkdtemp()
    jobs = []
    for k, (svg, png) in enumerate(zip(svgs, pngs)):
        p = os.path.join(tmp, f"{k:05d}.svg")
        open(p, "w").write(svg)
        jobs.append([p, png])
    json.dump(jobs, open(os.path.join(tmp, "jobs.json"), "w"))
    env = dict(os.environ)
    env.setdefault("NODE_PATH", subprocess.check_output(["npm", "root", "-g"], text=True).strip())
    subprocess.run(["node", os.path.join(HERE, "raster.js"), os.path.join(tmp, "jobs.json")], check=True, env=env)
    shutil.rmtree(tmp)


def render(shot, fps=12):
    draw, still = SHOTS[shot]
    T = seconds(shot)
    folder = os.path.join(FRAMES, f"{shot:02d}")
    os.makedirs(folder, exist_ok=True)
    if still:
        raster([draw(T / 2, T)], [os.path.join(folder, "still.png")])
    else:
        n = int(math.ceil(T * fps))
        raster([draw(i / fps, T) for i in range(n)], [os.path.join(folder, f"{i:05d}.png") for i in range(n)])
    print(f"shot {shot}: {'still' if still else 'frames'}")


if __name__ == "__main__":
    for s in (SHOTS if sys.argv[1] == "all" else [int(sys.argv[1])]):
        render(s, *(int(a) for a in sys.argv[2:]))
