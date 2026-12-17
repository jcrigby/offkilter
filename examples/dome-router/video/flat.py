"""The film's flat shots: the title, the puzzle ball, a section of a
face, the committed side elevations, Appendix A's Lean and the last cards, each a function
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
    w, h = (width or W - 160), H - 190
    body = f'<image href="{href}" x="{(W - w) / 2}" y="30" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'
    return page(body + text(W / 2, H - 116, caption, 22, DIM, style="italic"))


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
            text(cx, H - 116, "the wood carries nothing; the plastic carries everything", 26, DIM, style="italic", opacity=o3),
            text(W - 30, 30, "to scale, 14 px a millimetre", 16, DIM, anchor="end")]
    return page("".join(body))


def shot_6(t, T):
    return picture(os.path.join(ROUTER, "out", "concave.svg"), "the concave set-up, three swings drawn over each other: the centre is on the axis, and nothing is there")


def shot_9(t, T):
    return picture(os.path.join(ROUTER, "out", "changeover.svg"), "the same router unit, the links moved to the other pair of holes")


# -- Appendix A: in Lean (the Worm Algebra film's panels) ------------------

MONO = "font-family=\"'DejaVu Sans Mono', Menlo, monospace\""
PANEL, CODE, KEY, NOTE, NAME = "#1d1c1a", "#ece6da", "#7fb2e5", "#8f877c", "#e3b25c"
RED, GREEN, OCHRE = "#b3261e", "#2e7d32", "#b8860b"
KEYWORDS = ("theorem", "def", "structure", "where", "example", "let", "fun", "by", "rw", "simp", "only", "omega",
            "decide", "Prop", "Int", "Pt", "∀", "∧", "≠")
LEAN = os.path.join(ROUTER, "lean")


def rect(x, y, w, h, fill, stroke="none", width=1, rx=0, opacity=1.0):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}" opacity="{opacity:.3f}"/>')


def mono(x, y, s, size, fill, anchor="start", opacity=1.0):
    import html
    return (f'<text x="{x}" y="{y}" {MONO} font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'opacity="{opacity:.3f}" xml:space="preserve">{html.escape(s)}</text>')


def code_line(x, y, s, size, opacity=1.0, highlight=()):
    """One line of Lean, coloured: keywords blue, comments grey, the
    names in `highlight` amber."""
    import html
    import re
    if s.lstrip().startswith(("/--", "--")):
        body, note = "", s
    elif " -- " in s:
        body, note = s.split(" -- ", 1)
        note = " -- " + note
    else:
        body, note = s, ""
    spans = []
    for tok in re.split(r"(\s+|[()⟨⟩,:.])", body):
        if tok:
            colour = NAME if tok in highlight else KEY if tok in KEYWORDS else CODE
            spans.append(f'<tspan fill="{colour}">{html.escape(tok)}</tspan>')
    if note:
        spans.append(f'<tspan fill="{NOTE}" font-style="italic">{html.escape(note)}</tspan>')
    return (f'<text x="{x}" y="{y}" {MONO} font-size="{size}" opacity="{opacity:.3f}" '
            f'xml:space="preserve">{"".join(spans)}</text>')


def code_panel(lines, t, x, y, w, size=21, highlight=(), lead=1.55):
    """A dark panel of (line, when) that fade in at their times."""
    h = len(lines) * size * lead + size * 1.6
    out = [rect(x, y, w, h, PANEL, rx=10)]
    for i, (s, when) in enumerate(lines):
        out.append(code_line(x + 28, y + size * 1.5 + i * size * lead, s, size, ramp(t, when, when + 0.6), highlight))
    return "".join(out), y + h


def heading(s, t, y=96):
    return text(W / 2, y, s, 22, DIM, spacing=6, opacity=ramp(t, 0.1, 0.8))


def lean_lines():
    n = 0
    for root, _, files in os.walk(LEAN):
        if ".lake" not in root:
            n += sum(sum(1 for _ in open(os.path.join(root, f))) for f in files if f.endswith(".lean"))
    return n


def shot_17(t, T):
    return card([("APPENDIX A", 24, "caps", 0.2),
                 ("", 14, "n", 0.0),
                 ("A jig is not a jig", 38, "n", 2.0),
                 ("until a machine has agreed with it.", 38, "n", 4.6),
                 ("", 14, "n", 0.0),
                 ("Lean 4 · core only · checked", 24, "i", 10.3)], t)


def shot_18(t, T):
    panel, bottom = code_panel([
        ("theorem never_turns (m : Linkage) (u : Pt) :", 3.3),
        ("    m.pin₂ u - m.pin₁ u = m.p₂ - m.p₁", 3.6),
        ("", 0.0),
        ("theorem sweeps_a_sphere (m : Linkage) (t : Turn m.centre) (u : Pt) :", 7.4),
        ("    dist2 m.centre (t.f (m.ball u)) = norm2 u", 7.7),
        ("", 0.0),
        ("structure Turn (c : Pt) where   -- a turntable: no sines", 13.9),
        ("  f : Pt → Pt", 15.9),
        ("  height : ∀ p, (f p).z = p.z", 16.4),
        ("  radius : ∀ p, axial c (f p) = axial c p", 17.4)],
        t, 90, 140, 1100, 21, highlight=("never_turns", "sweeps_a_sphere", "Turn"))
    return page(heading("THE PARALLELOGRAM, AS A THEOREM", t) + panel
                + text(W / 2, bottom + 62, "however the links swing, however the table has turned", 26, INK,
                       style="italic", opacity=ramp(t, 12.0, 12.8)))


def shot_19(t, T):
    panel, bottom = code_panel([
        ("example : let c : Pt := ⟨1000, 0, 665400⟩   -- 0.1 mm off the axis", 1.7),
        ("    let ball : Pt := ⟨1000, 0, 665400 - 584125⟩", 2.6),
        ("    dist2 c ball = 584125 * 584125 ∧", 3.6),
        ("    dist2 c ⟨-ball.x, -ball.y, ball.z⟩ ≠ 584125 * 584125 := by   -- a half turn", 5.0),
        ("  decide", 9.5)],
        t, 90, 130, 1100, 21)
    # the same, drawn 200 times too big: the sphere about c, and the ball carried round the axis
    cx, cy, r, off = W / 2, bottom + 150, 80, 40
    o = ramp(t, 7.0, 7.8)
    body = (f'<line x1="{cx}" y1="{bottom + 40}" x2="{cx}" y2="{H - 130}" stroke="{DIM}" stroke-dasharray="6 6"/>'
            + text(cx, H - 108, "the table's axis", 18, DIM, style="italic")
            + f'<circle cx="{cx + off}" cy="{cy}" r="{r}" fill="none" stroke="{BLUE}" stroke-width="2"/>'
            + f'<circle cx="{cx + off}" cy="{cy}" r="4" fill="{BLUE}"/>'
            + text(cx + off + 14, cy - 10, "c", 20, BLUE, anchor="start")
            + f'<circle cx="{cx + off}" cy="{cy + r}" r="7" fill="{INK}"/>'
            + f'<circle cx="{cx - off}" cy="{cy + r}" r="7" fill="{RED}" opacity="{o:.3f}"/>'
            + text(cx - off - 16, cy + r + 6, "after a half turn: off the sphere", 20, RED, anchor="end", style="italic", opacity=o)
            + text(cx + 210, cy - 40, "0.1 mm, not to scale", 18, DIM, anchor="start", style="italic"))
    stamp = ramp(t, 9.6, 10.1)
    return page(heading("AND ONLY THEN", t) + panel + body
                + f'<g opacity="{stamp:.3f}" transform="rotate(-8 1060 560)">'
                + rect(960, 530, 200, 60, "none", stroke=GREEN, width=4, rx=6)
                + text(1060, 572, "CHECKED", 28, GREEN, spacing=4) + "</g>")


def shot_20(t, T):
    panel, bottom = code_panel([
        ("/-- A bit set wrong counts twice. -/", 3.6),
        ("theorem the_bit_counts_twice (e : Int) : wood e 2 2 = 15000 - 2 * e", 4.0),
        ("   -- e: how much further the bit stands out than it should; 0.0001 mm", 5.7)],
        t, 90, 130, 1100, 21, highlight=("the_bit_counts_twice",))
    # the wood against the error: 1.5 mm at none, none at 0.75
    x0, y0, sx, sy = 420, 560, 520, 180
    o = ramp(t, 8.7, 9.6)
    plot = (f'<line x1="{x0}" y1="{y0}" x2="{x0 + sx + 30}" y2="{y0}" stroke="{INK}"/>'
            f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 - sy - 30}" stroke="{INK}"/>'
            + text(x0 - 12, y0 - sy + 6, "1.5", 20, INK, anchor="end")
            + text(x0 - 12, y0 + 6, "0", 20, INK, anchor="end")
            + text(x0 - 20, y0 - sy / 2, "wood", 20, DIM, anchor="end", style="italic")
            + text(x0 + sx, y0 + 30, "0.75", 20, INK)
            + text(x0 + sx / 2, y0 + 30, "the bit, too far out (mm)", 20, DIM, style="italic")
            + f'<line x1="{x0}" y1="{y0 - sy}" x2="{x0 + sx * o}" y2="{y0 - sy * (1 - o)}" stroke="{RED}" stroke-width="4"/>')
    note = text(W / 2, H - 100, "so: a gauge block, and the bit set once", 26, INK, style="italic", opacity=ramp(t, 12.5, 13.3))
    return page(heading("SOMETHING THE FILM HAD NOT SAID", t) + panel + plot + note)


ROWS = [("the parallelogram", "never_turns", 1.3),
        ("the sphere", "sweeps_a_sphere", 1.6),
        ("the changeover", "the_router_is_never_moved", 1.9),
        ("R 60 and R 61.5", "concave_sixty", 2.5),
        ("the wood", "the_wood_is_one_and_a_half", 2.8),
        ("the shims", "one_more_shim", 3.4),
        ("the square", "either_way_up", 4.2),
        ("dish and face concentric", "dish_and_face_concentric", 4.5),
        ("the stop at 26°", "—", 13.5)]


def shot_21(t, T):
    out = [heading("THE REST", t, 62)]
    for i, (what, name, when) in enumerate(ROWS):
        o = ramp(t, when, when + 0.4)
        y = 104 + i * 34
        stop = name == "—"
        out.append(text(190, y, what, 22, DIM, anchor="start", opacity=o))
        out.append(mono(500, y, name if not stop else "not proved: it needs a sine", 19, RED if stop else BLUE, opacity=o))
        out.append(text(1090, y, "✗" if stop else "✓", 26, RED if stop else GREEN, opacity=ramp(t, when + 0.25, when + 0.5)))
    out.append(text(W / 2, 104 + len(ROWS) * 34 + 8, "measured instead: crates/ok-render/tests/dome_router.rs", 19, DIM,
                    style="italic", opacity=ramp(t, 17.0, 17.6)))
    tallies = [(f"{lean_lines()}", "lines", 5.8), ("1", "second", 7.5), ("3", "axioms, none of them ours", 9.1),
               ("0", "sorry", 12.0)]
    for i, (n, what, when) in enumerate(tallies):
        o = ramp(t, when, when + 0.6)
        x = 150 + i * 270
        out.append(text(x + 60, 560, n, 46, RED if n == "0" else INK, opacity=o))
        out.append(text(x + 60, 600, what, 20, INK, style="italic", opacity=o))
    return page("".join(out))


def shot_22(t, T):
    return card([("Nothing in this film has been built.", 36, "n", 0.1),
                 ("Nearly all of it has been proved.", 36, "n", 2.8)], t, NIGHT, PAPER)


def shot_23(t, T):
    return card([("Open problem one.", 40, "n", 0.2), ("Dust.", 40, "i", 1.0)], t, NIGHT, PAPER)


SHOTS = {1: (shot_1, False), 2: (shot_2, True), 3: (shot_3, False), 6: (shot_6, True), 9: (shot_9, True),
         17: (shot_17, False), 18: (shot_18, False), 19: (shot_19, False), 20: (shot_20, False),
         21: (shot_21, False), 22: (shot_22, False), 23: (shot_23, False)}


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
