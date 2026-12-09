"""The owner's mechanism for the two tiles on top, animated: the plank moves the axle.

    python3 examples/lid-sizes/mech.py        # after mesh.py and movie.py

`mesh.py` had the second tile at the neighbours' distance at rest,
pushed away to make room and let back. The owner's proposal of
2026-12-09 turns that round, and this script follows it:

- The second tile's axle rests FAR (4 mm) further from the first.
  Out there the two spin nearly freely, and turned right they line up
  with that much air between them: "they look like they could engage
  but not quite".
- The one loose plank of the floor is pressed, which unlatches it, and
  slid. It carries the axle home, into mesh. Slid back, it carries the
  axle out again: that is the whole reset. No spring on the axle, no
  slide lock, and no wood held bent.
- The top then slides and the drawer comes out, as in `movie.py`.

Mine, to make it work, none of it agreed with the owner:

- Under the floor each post has a disc with one slot. A finger on the
  axle's carrier must enter the first disc's slot and a pin fixed to
  the box must enter the second's, so the carrier, and the plank that
  drives it, move only when both tiles are turned right. Otherwise 41 %
  of all pairs of angles would let the axle home unmeshed. Home, the
  discs are held and the wooden lobes carry nothing.
- The plank lies across the axle's travel, so it drives the carrier
  through a bell crank pivoted on the box (the owner, on seeing a
  slanted slot drawn: "Use a crank"), PLANK_SLIDE of plank for FAR of
  axle by the lengths of its two arms.

Checked here: every state drawn, with the whole outlines; that the
far position's turning region holds the meshed angles; the way home
and how far the tiles must be let wiggle on it (the slots' flare).
Not checked or designed: forces, the latch the press undoes, where
the plank's travel hides (the frame has no lip over the floor as
drawn in `build.py`), the top's bar and the drawer's lock.

Writes out/mech.gif and out/mech.json.
"""

import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from build import BEZEL, FIELD, GAP, frame  # noqa: E402
from mesh import KIND, SWEEP, Pair, neighbours, pole, rot, touch  # noqa: E402
from okmcp import Mcp, clip_to  # noqa: E402

OUT = os.path.join(HERE, "out")
FAR = 4.0                                       # where the axle rests, mm beyond the meshed distance: at 3 the meshed angles are still cut off from the rest, at 4 they are not
STEP, SSTEP = 2, 0.25                           # the turning, looked at in these steps
FINE = (1, 0.125)                               # the way home, in these
WIGGLE = 4                                      # degrees either side of meshed that the way home may use
DISC, OFFSET, PIN = 9.0, 4.5, 2.4               # the discs' radius, how far off the line of the posts their slots lie, and the finger's and pin's width
PLANK_SLIDE = 2.0                               # how far the plank slides to move the axle FAR
ARM = 6.0                                       # the crank's arm to the plank; its arm to the carrier is FAR / PLANK_SLIDE times as long
MS = 70


def main():
    scene = json.load(open(os.path.join(OUT, "mesh_scene.json")))
    solve = json.load(open(os.path.join(OUT, "solve.json")))
    mcp = Mcp(os.path.join(OUT, "mech.okpart"))    # only the layout tools are called: no document is written
    full, fat, kinds = neighbours(mcp)
    mcp.close()
    piv, _ = pole(full)
    key = min(kinds, key=lambda k: abs(k[0] - KIND[0]) + abs(k[1] - KIND[1]) + abs(k[2] - KIND[2]))
    _, _, dt, rel = kinds[key]
    pair = Pair(full, fat, piv, dt, rel, STEP, SSTEP)
    n, kfar = pair.n, int(FAR / SSTEP)
    signed = lambda i: (i + n // 2) % n - n // 2
    # The far position: every pair of angles, within the stops.
    stop = np.array([abs(signed(i)) * STEP <= SWEEP / 2 for i in range(n)])
    free = np.array([[bool(stop[i] and stop[j]) and not pair.hit(i, j, kfar) for j in range(n)] for i in range(n)])
    near_free = float(np.mean([[not pair.hit(i, j, 0) for j in range(0, n, 2)] for i in range(0, n, 2)]))
    lab = -np.ones((n, n), int)
    sizes = []
    for i in range(n):
        for j in range(n):
            if free[i, j] and lab[i, j] < 0:
                queue = [(i, j)]
                lab[i, j] = len(sizes)
                for a, b in queue:
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        t = ((a + da) % n, (b + db) % n)
                        if free[t] and lab[t] < 0:
                            lab[t] = len(sizes)
                            queue.append(t)
                sizes.append(len(queue))
    home = int(lab[0, 0])
    assert home >= 0 and sizes[home] == max(sizes), "turned right is not in the far position's main region"
    region = lab == home

    def walk(start, goal):
        seen, queue = {start: None}, [start]
        for at in queue:
            if at == goal:
                break
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                to = ((at[0] + da) % n, (at[1] + db) % n)
                if region[to] and to not in seen:
                    seen[to] = at
                    queue.append(to)
        out = [goal]
        while seen[out[-1]] is not None:
            out.append(seen[out[-1]])
        return out[::-1]

    def run(fixed, first):
        """The longest stretch one tile turns through with the other parked at `fixed`: its cells, in order."""
        row = [region[k, fixed] if first else region[fixed, k] for k in range(n)]
        best, count = (0, 0), 0
        for k in range(2 * n):
            count = count + 1 if row[k % n] else 0
            best = max(best, (min(count, n), k))
        return [((best[1] - c) % n, fixed) if first else (fixed, (best[1] - c) % n) for c in range(best[0])][::-1]
    a_run = max((run(j, True) for j in range(0, n, 5)), key=len)
    b_run = max((run(i, False) for i in range(0, n, 5)), key=len)
    # The way home from turned right and far to meshed, on the fine grid, the angles kept within the wiggle.
    fine = Pair(full, fat, piv, dt, rel, *FINE)
    top = int(FAR / FINE[1])
    start, goal = (0, 0, top), (0, 0, 0)
    seen, queue = {start: None}, [start]
    for at in queue:
        if at == goal:
            break
        for d in ((0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)):
            to = (at[0] + d[0], at[1] + d[1], at[2] + d[2])
            if abs(to[0]) <= WIGGLE and abs(to[1]) <= WIGGLE and 0 <= to[2] <= top and to not in seen and not fine.hit(to[0] % fine.n, to[1] % fine.n, to[2]):
                seen[to] = at
                queue.append(to)
    assert goal in seen, "no way home within the wiggle"
    way = [goal]
    while seen[way[-1]] is not None:
        way.append(seen[way[-1]])
    way = way[::-1]
    wiggle = max(max(abs(q[0]), abs(q[1])) for q in way) * FINE[0]
    straight = not any(fine.hit(0, 0, k) for k in range(top + 1))

    # The states: (first tile's degrees from meshed, second's, mm from home, plank 0..1 slid, note).
    states = []
    deg = lambda q: (signed(q[0]) * STEP, signed(q[1]) * STEP)

    def add(cells, note, every=2):
        for q in cells[::every] + ([cells[-1]] if (len(cells) - 1) % every else []):
            states.append((*deg(q), FAR, 0.0, 0, note))

    def hold(count, note, **change):
        for f in range(count):
            q = states[-1]
            t = (f + 1) / count
            states.append((q[0], q[1], change.get("s", (q[2], q[2]))[0] + (change.get("s", (q[2], q[2]))[1] - change.get("s", (q[2], q[2]))[0]) * t, q[3], change.get("mark", 0), note))
    add(a_run, f"The axle rests {FAR:g} mm out: one tile turns {len(a_run) * STEP}\N{DEGREE SIGN} with the other parked", 3)
    add(walk(a_run[-1], b_run[0]), "Both turn nearly freely out here", 3)
    add(b_run, f"The other turns {len(b_run) * STEP}\N{DEGREE SIGN}", 3)
    to_home = walk(b_run[-1], (0, 0))
    cut = max(1, len(to_home) - 14)
    add(to_home[:cut], "Turned toward each other...", 2)
    hold(6, "Try the plank now: pressed, it will not slide. The discs under the floor block the axle", mark=1)
    hold(12, "Try the plank now: pressed, it will not slide. The discs under the floor block the axle", s=(FAR, FAR - 0.35), mark=2)
    hold(6, "Try the plank now: pressed, it will not slide. The discs under the floor block the axle", s=(FAR - 0.35, FAR), mark=1)
    add(to_home[cut - 1:], "Turned toward each other...", 1)
    hold(16, f"Turned right: they line up, {FAR:g} mm of air between them. Both slots face their pins")
    hold(8, "Press the plank to unlatch it...", mark=1)
    for q in way[::2] + [way[-1]]:
        states.append((q[0] * FINE[0], q[1] * FINE[0], q[2] * FINE[1], 1.0 - q[2] / top, 1, f"...and slide it {PLANK_SLIDE:g} mm: it carries the axle {FAR:g} mm home, into mesh"))
    hold(16, "Meshed. The discs are held, so neither tile can turn; the plank stays where it was slid")
    n_solved = len(states)
    # Every state is checked with the whole outlines.
    for ta, tb, s, *_ in states:
        assert not touch(*pair.pose(ta, tb, s)), (ta, tb, s)

    # On the lid, in the field's millimetres.
    turn, at_a, at_b = scene["turn"], np.array(scene["at_a"]), np.array(scene["at_b"])
    along = rot(pair.u[None], turn)[0]
    side = np.array([-along[1], along[0]])
    lo, hi, w0, w1 = -GAP - BEZEL, FIELD + GAP + BEZEL, -GAP, FIELD + GAP
    r2 = math.sqrt(2)
    d = np.array([1.0, 1.0]) / r2                # along the planks
    t_of = lambda p: ((w1 - p[..., 0]) + (p[..., 1] - w0)) / r2
    xy = lambda t, s: np.array([w0 + (s - t) / r2 + (w1 - w0) / 2, w0 + (s + t) / r2 - (w1 - w0) / 2])
    t_lo, t_hi = solve["band"]
    out_tiles = set(solve["out"])
    field = [(f["tile"] in out_tiles, np.array(f["outline"])) for f in scene["field"]]
    # The crank. Its pivot is fixed to the box; one arm reaches a pin under the plank and the
    # other a pin on the carrier, each pin in a slot along its arm. At mid travel each arm is
    # square to what it moves, so the two pins' travels are as the arms' lengths, exactly.
    pin_far = at_b + along * (FAR + (float(t_of(at_b + along * FAR)) - (t_lo + t_hi) / 2) / abs(float(t_of(along) - t_of(np.zeros(2)))))
    arm_out, arm_in = ARM * FAR / PLANK_SLIDE, ARM
    e_out, e_in = np.array([-along[1], along[0]]), np.array([d[1], -d[0]])       # turned a quarter back from the way each pin goes home
    pivot = pin_far - along * FAR / 2 - e_out * arm_out
    plank_pin = pivot + e_in * arm_in - d * PLANK_SLIDE / 2             # under the plank, with the plank not yet slid
    between = math.degrees(math.acos(float(np.dot(e_in, e_out))))
    swing = 2 * math.degrees(math.atan(PLANK_SLIDE / 2 / arm_in))
    assert abs(float(np.dot(pin_far - along * FAR / 2 - pivot, along))) < 1e-9 and abs(float(np.dot(plank_pin + d * PLANK_SLIDE / 2 - pivot, d))) < 1e-9
    assert t_lo < float(t_of(plank_pin)) < t_hi and t_lo < float(t_of(plank_pin + d * PLANK_SLIDE)) < t_hi, "the plank's pin is not under the plank"
    chord = math.sqrt(DISC ** 2 - OFFSET ** 2)
    pin_b = at_b - along * (chord - FAR) - side * OFFSET          # fixed to the box: at the second disc's rim when the axle is out, FAR deep in its slot at home

    def band(shift):
        """The loose plank, cut to the window, slid `shift` along itself."""
        pts = [tuple(xy(t, s) + d * shift) for t, s in ((t_lo + 0.15, -200), (t_lo + 0.15, 200), (t_hi - 0.15, 200), (t_hi - 0.15, -200))]
        return np.array(clip_to(pts, [(w0, w0), (w1, w0), (w1, w1), (w0, w1)]))
    frames = []

    def draw(state, shift=0.0, pull=0.0):
        ta, tb, s, slid, mark, note = state
        fig = plt.figure(figsize=(11.2, 6.4), dpi=80)
        move = np.array([-shift, 0.0])
        post_b = at_b + along * s
        A = rot(pair.full - pair.a, ta + turn) + at_a
        B = rot(rot(pair.full, pair.dt) + pair.rel - pair.b, tb + turn) + post_b
        plank = band(PLANK_SLIDE * slid)
        for col, title in enumerate(("What is seen", "Under the floor")):
            ax = fig.add_axes([0.01 + 0.495 * col, 0.14, 0.485, 0.80])
            ax.set_xlim(lo - 10, hi + 26)
            ax.set_ylim(lo - 8, hi + 8)
            ax.set_aspect("equal")
            ax.axis("off")
            ax.text((lo + hi) / 2, hi + 3.5, title, ha="center", fontsize=11, color="#333")
            if shift or pull:
                ax.fill([hi - 14 + pull, hi + pull, hi + pull, hi - 14 + pull], [lo + 5, lo + 5, hi - 5, hi - 5], color="#8a5a34", ec="#3a2414", lw=0.8, zorder=0)
                ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#5a3c22", ec="#2a1a0c", lw=0.8, zorder=1)
            ax.fill(*(np.array([[lo, lo], [hi, lo], [hi, hi], [lo, hi]]) + move).T, color="#d9c39a" if col == 0 else "#f3efe6", zorder=2)
            # The floor's planks, the loose one marked.
            for k in range(-8, 9):
                e = np.array([xy(t_lo + k * 12.0, -200), xy(t_lo + k * 12.0, 200)]) + move
                line = ax.plot(e[:, 0], e[:, 1], color="#a58a5c" if col == 0 else "#ddd6c6", lw=0.6, zorder=2.1)[0]
                line.set_clip_path(plt.Rectangle((w0 + move[0], w0), w1 - w0, w1 - w0, transform=ax.transData))
            tone = ("#b79a66" if mark == 0 else "#8f7446" if mark == 1 else "#c0392b") if col == 0 else "#e7d3a4"
            ax.fill(*(plank + move).T, color=tone, ec="#6b5230", lw=0.8, zorder=2.2)
            for g in (-22.0, -6.0, 9.0, 24.0):                      # marks on the plank, to see it slide
                e = np.array([xy((t_lo + t_hi) / 2 - 2.5, 62 + g), xy((t_lo + t_hi) / 2 + 2.5, 62 + g)]) + d * PLANK_SLIDE * slid + move
                ax.plot(e[:, 0], e[:, 1], color="#6b5230", lw=0.8, zorder=2.3)
            for is_out, o in field:
                if col == 0 and not is_out:
                    ax.fill(*(o + move).T, color="#ecd9b4", ec="#8a6a40", lw=0.4, zorder=3)
                elif col == 1:
                    ax.plot(*(np.vstack([o, o[:1]]) + move).T, color="#cfc8ba", lw=0.4, zorder=3)
            if col == 1:
                # The discs, the carrier with its finger, the box's pin, and the crank.
                # The crank: two arms from its pivot, each drawn a little past its pin.
                pin = pin_far - along * (FAR - s)
                under = plank_pin + d * PLANK_SLIDE * slid
                for tip in (pin, under):
                    e = np.array([pivot, pivot + (tip - pivot) * (1 + 2.5 / np.linalg.norm(tip - pivot))]) + move
                    ax.plot(e[:, 0], e[:, 1], color="#2e9b45", lw=4.4, solid_capstyle="round", zorder=6.5)
                ax.add_patch(Circle(pivot + move, 1.5, color="#1f3d1c", zorder=7.5))
                ax.add_patch(Circle(under + move, PIN / 2 + 0.3, color="#7a4a14", zorder=7))
                for c, turned, sign in ((at_a, ta, 1.0), (post_b, tb, -1.0)):
                    ax.add_patch(Circle(c + move, DISC, color="#9fb7c9", ec="#35556e", lw=1.0, zorder=5))
                    # Its slot: a chord FAR deep and a little flared, open toward the other post.
                    way_in = rot((along * sign)[None], turned)[0]
                    off = rot((side * (1.0 if sign > 0 else -1.0))[None], turned)[0] * OFFSET
                    p0, p1 = c + off + way_in * (chord - FAR - 0.6), c + off + way_in * (chord + 0.8)
                    ax.plot(*(np.array([p0, p1]) + move).T, color="#f3efe6", lw=PIN * 2.0, solid_capstyle="butt", zorder=5.1)
                # The carrier: from the second post out to the plank's pin, and its finger toward the first disc.
                ax.plot(*(np.array([post_b - along * 3.0, pin]) + move).T, color="#c98a3a", lw=5.0, alpha=0.9, solid_capstyle="round", zorder=6)
                tip = at_a + side * OFFSET + along * (chord + 0.3 - FAR + s)
                arm = [post_b + side * OFFSET - along * 3.0, tip]
                ax.plot(*(np.array([post_b - along * 3.0, post_b + side * OFFSET - along * 3.0]) + move).T, color="#c98a3a", lw=3.0, zorder=6)
                ax.plot(*(np.array(arm) + move).T, color="#c98a3a", lw=PIN * 1.6, solid_capstyle="butt", zorder=6)
                ax.add_patch(Circle(pin + move, PIN / 2 + 0.3, color="#7a4a14", zorder=7))
                ax.add_patch(Circle(pin_b + move, PIN / 2 + 0.3, color="#35556e", zorder=7))
                e = np.array([at_b - along * 1.0, at_b + along * (FAR + 1.0)]) + move
                ax.plot(e[:, 0], e[:, 1], color="#bdb5a4", lw=5.5, solid_capstyle="round", zorder=3.5)
            for _, pts, _ in frame():
                ax.fill(*(np.array(pts) + move).T, color="#6b3f22" if col == 0 else "#e2d8c6", ec="#3a2414" if col == 0 else "#b5aa94", lw=0.6, zorder=8)
            for pts, post, colour in ((A, at_a, "#b5622f"), (B, post_b, "#e6c98f")):
                if col == 0:
                    ax.fill(*(pts + move).T, color=colour, ec="#3a1e08", lw=1.0, alpha=0.95, zorder=9)
                else:
                    ax.plot(*(np.vstack([pts, pts[:1]]) + move).T, color="#8a6a40", lw=0.8, ls=(0, (3, 2)), zorder=9)
                ax.add_patch(Circle(post + move, 1.6, color="#3a2414", zorder=10))
        fig.text(0.5, 0.075, note, ha="center", va="center", fontsize=11.5, color="#222")
        fig.text(0.5, 0.03, f"axle {s:.2f} mm from home, plank slid {PLANK_SLIDE * slid:.2f} mm", ha="center", va="center", fontsize=8.5, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").quantize(64, dither=Image.Dither.NONE))
        plt.close(fig)
    for st in states:
        draw(st)
    last = states[-1]
    for t in range(1, 11):
        draw((*last[:5], "Now the top slides (its bar and the drawer's lock are not designed: drawn to finish the story)"), shift=6.0 * t / 10)
    for t in range(1, 13):
        draw((*last[:5], "...and the drawer comes out"), shift=6.0, pull=22.0 * t / 12)
    for _ in range(10):
        frames.append(frames[-1])
    # The reset: the same, backwards.
    for t in range(11, -1, -1):
        draw((*last[:5], "To reset: the drawer in, the top back..."), shift=6.0, pull=22.0 * t / 12)
    for t in range(9, -1, -1):
        draw((*last[:5], "To reset: the drawer in, the top back..."), shift=6.0 * t / 10)
    for q in way[::-2] + [way[0]]:
        draw((q[0] * FINE[0], q[1] * FINE[0], q[2] * FINE[1], 1.0 - q[2] / top, 1, "...and the plank slid back: it carries the axle out again. Nothing else to undo"))
    back = walk((0, 0), b_run[len(b_run) // 2])
    for q in back[::3]:
        draw((*deg(q), FAR, 0.0, 0, "The tiles turn freely again"))
    for _ in range(12):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "mech.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    numbers = {"far": FAR, "free_far": float(free.mean()), "region": sizes[home] / free.size, "regions": len(sizes), "free_near": near_free, "sweep": SWEEP,
               "swing": [len(a_run) * STEP, len(b_run) * STEP], "home": [[q[0] * FINE[0], q[1] * FINE[0], q[2] * FINE[1]] for q in way], "wiggle": wiggle, "straight": straight,
               "disc": DISC, "offset": OFFSET, "pin": PIN, "plank_slide": PLANK_SLIDE, "ratio": FAR / PLANK_SLIDE, "arms": [arm_in, arm_out], "arms_apart": between, "crank_swing": swing,
               "solved_at": n_solved, "frames": len(frames), "ms": MS}
    with open(os.path.join(OUT, "mech.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(f"axle {FAR:g} mm out: {free.mean():.0%} of all pairs of angles free within the stops, {sizes[home] / free.size:.0%} in the region that holds turned-right; swings {len(a_run) * STEP} and {len(b_run) * STEP}")
    print(f"the way home: {len(way)} steps, {'straight' if straight else 'not straight'}, wiggle {wiggle}\N{DEGREE SIGN}; near, {near_free:.0%} of pairs are free unmeshed")
    print(f"plank {PLANK_SLIDE:g} mm for {FAR:g} of axle, by a crank with arms {arm_in:g} and {arm_out:g} mm, {between:.0f}\N{DEGREE SIGN} apart, swinging {swing:.0f}\N{DEGREE SIGN}; {len(frames)} frames")


if __name__ == "__main__":
    main()
