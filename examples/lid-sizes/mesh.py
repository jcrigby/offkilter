"""The two tiles on top as the lock: can they turn, nearly mesh, and mesh
only once pushed apart? Worked out on the real tile, and animated.

The owner's idea (2026-12-06), from seeing the two tiles glued on top
of the printed lid: both spin, but only 270 degrees or so; turned to a
certain point they look as if they could engage with each other, but
not quite; push them apart and there is clearance enough for them to
mesh; once they mesh the top can slide a bit; and once the top has
slid a drawer can pull out of a side.

Two Spectre tiles do mesh: a bump and the dent it meets are one
curve, so two tiles fit as they do where they are neighbours in the
tiling. Each tile here turns on a post through the lid. The posts
stand as far apart as the two tiles' posts would as neighbours. The
upper left tile's post is fixed; the other's rides in a short slot
along the line between them, away from the first, and (the owner's
second thought, the same day) can slide only while the bare floor
beside it, which looks fixed, is pressed: it is hinged and sprung,
as some puzzles' flat surfaces are. Only how far apart the posts are
matters to whether the tiles touch, so one post sliding the whole
way is the same question as two sliding half each. This script asks, of every way two neighbours can
lie (`--survey`), and then closely of the one chosen (`KIND`):

- with the posts at rest, how much of all the ways the two can be
  turned is free, and is it one region?
- is the meshed pose cut off from that region, so that turning alone
  never reaches it?
- how far apart must the posts be pushed to get in?

    cargo build --release -p ok-mcp
    python3 examples/lid-sizes/sample.py     # which tiles are out
    python3 examples/lid-sizes/mesh.py

Writes out/mesh.gif (the animation), out/mesh_map.png (every pair of
angles at rest, free or not) and out/mesh.json. Nothing here is a
mechanism yet: the slide and the drawer at the end of the animation
are only drawn to finish the story.
"""
import heapq
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from okmcp import Mcp, clip_to  # noqa: E402
from build import BEZEL, BIT, BULGE, CORNER, CURVE, EDGE, FIELD, GAP, facing, frame, rounded  # noqa: E402

OUT = os.path.join(HERE, "out")
KIND = (240.0, 4.50, 3.87)                      # the neighbours chosen: how far the second tile is turned from the first, and where it lies from it in the first's own frame, in tile edges. Of the 34 ways two tiles are neighbours this one leaves the most room to turn at rest (46 % of all pairs of angles, in one region) with the meshed pose cut off from it
STEP, SSTEP = 2, 0.25                           # the angles tried, degrees, and the pushes apart, mm
TRAVEL = 4.0                                    # how far apart the slots let the posts be pushed, both together
SWEEP = 270.0                                   # each tile's turn, stop to stop (the owner's "270 degrees or so")
POST = 3.175                                    # the posts: 1/8 in
WALL = 1.5                                      # wood left round a slot in the field's tile under it
FINE = (1, 0.125)                                # the way into the meshed pose is narrow, and is looked for in these steps
CLEAR = 0.05                                    # each tile is tested this much larger all round, so two that pass are 0.1 mm apart at the least: the meshed pose has the 0.5 mm gap
THIN = 2                                        # every this many of the outline's points are used to test for touching
SIZE, MS = 560, 70                              # the animation: pixels square, and milliseconds a frame


def rot(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return pts @ np.array([[c, s], [-s, c]])


def inside_many(q, poly):
    x, y = q[:, 0][:, None], q[:, 1][:, None]
    x0, y0 = poly[:, 0][None], poly[:, 1][None]
    x1, y1 = np.roll(poly[:, 0], -1)[None], np.roll(poly[:, 1], -1)[None]
    cut = ((y0 > y) != (y1 > y)) & (x < x0 + (y - y0) * (x1 - x0) / np.where(y1 == y0, 1e-30, y1 - y0))
    return cut.sum(1) % 2 == 1


def touch(P, Q):
    """Do two outlines cross, or lie one inside the other?"""
    a, b = P[:, None, :], np.roll(P, -1, 0)[:, None, :]
    c, d = Q[None, :, :], np.roll(Q, -1, 0)[None, :, :]
    cr = lambda u, v: u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]
    d1, d2, d3, d4 = cr(b - a, c - a), cr(b - a, d - a), cr(d - c, a - c), cr(d - c, b - c)
    if (((d1 > 0) != (d2 > 0)) & ((d3 > 0) != (d4 > 0))).any():
        return True
    return bool(inside_many(P[:1], Q)[0]) or bool(inside_many(Q[:1], P)[0])


def pole(full):
    """The point of the tile with the most wood round it, and how much: where its post goes."""
    lo, hi = full.min(0), full.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], 0.25), np.arange(lo[1], hi[1], 0.25))
    g = np.stack([gx.ravel(), gy.ravel()], 1)
    g = g[inside_many(g, full)]
    d = np.min(np.linalg.norm(g[:, None, :] - full[None, ::2, :], axis=2), axis=1)
    return g[np.argmax(d)], float(d.max())


class Pair:
    """Two tiles as neighbours: the first in its own frame, the second turned `dt` and moved `rel` from it; each on its post."""

    def __init__(self, full, fat, piv, dt, rel, step=None, sstep=None):
        self.step, self.sstep = step or STEP, sstep or SSTEP
        self.full, self.piv, self.dt, self.rel = full, piv, dt, np.array(rel)
        self.a = piv
        self.b = rot(piv[None], dt)[0] + self.rel
        self.apart = float(np.linalg.norm(self.b - self.a))
        self.u = (self.b - self.a) / self.apart
        self.thin = fat[::THIN]                 # what is tested: the tile drawn CLEAR larger all round
        self.n = 360 // self.step
        self.cache = {}
        self.window = None

    def pose(self, ta, tb, s, pts=None):
        """The two outlines with the tiles turned ta and tb degrees from meshed and the posts pushed s apart."""
        pts = self.full if pts is None else pts
        P = rot(pts - self.a, ta) + self.a - self.u * s / 2
        Q = rot(rot(pts, self.dt) + self.rel - self.b, tb) + self.b + self.u * s / 2
        return P, Q

    def hit(self, i, j, k):
        key = (i % self.n, j % self.n, k)
        if self.window is not None and not (self.window[0][key[0]] and self.window[1][key[1]]):
            return True
        if key not in self.cache:
            self.cache[key] = touch(*self.pose(key[0] * self.step, key[1] * self.step, k * self.sstep, self.thin))
        return self.cache[key]

    def rest(self, free=None):
        """Every pair of angles with the posts at rest: free or not, and the free ones gathered into regions."""
        n = self.n
        if free is None:
            free = np.array([[not self.hit(i, j, 0) for j in range(n)] for i in range(n)])
        lab, sizes = -np.ones((n, n), int), []
        for i in range(n):
            for j in range(n):
                if free[i, j] and lab[i, j] < 0:
                    stack, lab[i, j], count = [(i, j)], len(sizes), 0
                    while stack:
                        x, y = stack.pop()
                        count += 1
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            xx, yy = (x + dx) % n, (y + dy) % n
                            if free[xx, yy] and lab[xx, yy] < 0:
                                lab[xx, yy] = len(sizes)
                                stack.append((xx, yy))
                    sizes.append(count)
        return free, lab, sizes

    def way(self, start, goal, most):
        """From one state (i, j, k) to another by single steps, pushed apart as little as can be and then in as few steps: (the most push, the states)."""
        best, heap, came = {start: (start[2], 0)}, [(start[2], 0, start)], {}
        while heap:
            push, steps, at = heapq.heappop(heap)
            if (push, steps) > best.get(at, (1e9, 0)):
                continue
            if at == goal:
                out = [at]
                while out[-1] in came:
                    out.append(came[out[-1]])
                return push * self.sstep, out[::-1]
            i, j, k = at
            for di, dj, dk in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                to = ((i + di) % self.n, (j + dj) % self.n, k + dk)
                if 0 <= to[2] <= most and not self.hit(*to):
                    cost = (max(push, to[2]), steps + 1)
                    if cost < best.get(to, (1e9, 0)):
                        best[to], came[to] = cost, at
                        heapq.heappush(heap, (*cost, to))
        return None, []


def signed(i, n):
    """A cell's angle as degrees either side of meshed."""
    return (i * STEP + 180) % 360 - 180


def neighbours(mcp):
    """The ways two whole tiles lie as neighbours in the tiling: {(turn, x, y)}: (how many, the gap's length they share, turn, offset)."""
    r = json.loads(mcp.call("spectre_layout", {"width": 200, "height": 200, "edge": EDGE, "gap": GAP, "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": True}))
    ps = r["pieces"]
    full = rot(np.array(ps[0]["outline"]) - np.array(ps[0]["at"]), -ps[0]["turn"])
    f = json.loads(mcp.call("spectre_layout", {"width": 200, "height": 200, "edge": EDGE, "gap": GAP - 2 * CLEAR, "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": True}))["pieces"][0]
    assert f["tile"] == ps[0]["tile"]
    fat = rot(np.array(f["outline"]) - np.array(f["at"]), -f["turn"])
    kinds = {}
    for (i, j), mm in facing([[tuple(q) for q in p["outline"]] for p in ps], GAP + 0.15).items():
        for a, b in ((i, j), (j, i)):
            dt = (ps[b]["turn"] - ps[a]["turn"]) % 360
            rel = rot(np.array([ps[b]["at"]]) - np.array(ps[a]["at"]), -ps[a]["turn"])[0]
            key = (round(dt) % 360, round(rel[0] / EDGE, 1), round(rel[1] / EDGE, 1))
            kinds.setdefault(key, [0, mm, dt, rel])[0] += 1
    return full, fat, kinds


def survey(full, fat, piv, kinds):
    global STEP, SSTEP
    STEP, SSTEP = 4, 0.5
    print("turn, offset in edges | posts apart | free at rest | largest region | meshed pose in it | push to get in")
    for key, (count, mm, dt, rel) in sorted(kinds.items(), key=lambda kv: -kv[1][1]):
        pair = Pair(full, fat, piv, dt, rel)
        if pair.hit(0, 0, 0):
            continue
        free, lab, sizes = pair.rest()
        big = int(np.argmax(sizes))
        push = None
        if lab[0, 0] != big:
            goal = min(((i, j, 0) for i in range(pair.n) for j in range(pair.n) if lab[i, j] == big), key=lambda q: max(abs(signed(q[0], pair.n)), abs(signed(q[1], pair.n))))
            push, _ = pair.way((0, 0, 0), goal, int(8 / SSTEP))
        print(f"{key} x{count}, {mm:.1f} mm shared | {pair.apart:.1f} | {free.mean():.0%} | {sizes[big] / free.size:.0%} | {lab[0, 0] == big} | {push}", flush=True)


def place(pair, mcp, removed):
    """Where on the lid the two posts go: the first as near the upper left corner as it can be with
    both tiles' whole sweep on the lid and each slot in the wood of one glued tile of the field."""
    r = json.loads(mcp.call("spectre_layout", {"width": FIELD, "height": FIELD, "edge": EDGE, "gap": GAP, "curve": CURVE, "bulge": BULGE, "bit": BIT, "whole": False, "scrap": 0.0}))
    corners = rounded(0.0, FIELD, CORNER - GAP)
    field = []
    for q in r["pieces"]:
        o = clip_to([tuple(v) for v in q["outline"]], corners)
        if len(o) > 2:
            field.append({"tile": q["tile"], "outline": np.array(o), "out": q["tile"] in removed})
    reach = float(np.linalg.norm(pair.full - pair.piv, axis=1).max())
    lo, hi = -GAP - BEZEL, FIELD + GAP + BEZEL
    need = POST / 2 + WALL

    def seat(p, along, length):
        """The glued tile a slot from p lies in, `length` long the way `along`, with wood all round it, or None."""
        ends = np.array([p, p + along * length / 2, p + along * length])
        for f in field:
            if not f["out"] and inside_many(ends, f["outline"]).all():
                d = min(np.min(np.linalg.norm(f["outline"] - e, axis=1)) for e in ends)
                return f if d >= need else None
        return None

    best = None
    for turn in range(0, 360, 15):
        along = rot(pair.u[None], turn)[0]
        for x in np.arange(lo + reach, hi - reach, 0.5):
            for y in np.arange(lo + reach, hi - reach, 0.5):
                a = np.array([x, y])
                b = a + along * pair.apart
                far = b + along * TRAVEL
                if min(min(b), min(far)) < lo + reach or max(max(b), max(far)) > hi - reach:
                    continue
                score = math.hypot(x - lo, y - hi)
                if best is not None and score >= best[0]:
                    continue
                # The first post is fixed; the second slides away from it.
                if seat(a, along, 0.0) is not None and seat(b, along, TRAVEL) is not None:
                    best = (score, turn, a, b)
    if best is None:
        raise RuntimeError("no place on the lid for the two posts")
    # The bare floor: how near the sliding post's slot is to it, and the
    # side of the lid it would hinge on, the one farther from that post.
    bare = np.concatenate([f["outline"] for f in field if f["out"]])
    b, far = best[3], best[3] + rot(pair.u[None], best[1])[0] * TRAVEL
    to_floor = float(min(np.min(np.linalg.norm(bare - q, axis=1)) for q in (b, (b + far) / 2, far)))
    sides = {"below": abs(b[1] - bare[:, 1].min()), "right": abs(bare[:, 0].max() - b[0])}
    hinge = max(sides, key=sides.get)
    return field, best[1], best[2], best[3], reach, to_floor, hinge, bare


def main():
    os.makedirs(OUT, exist_ok=True)
    mcp = Mcp(os.path.join(OUT, "mesh.okpart"))    # only the layout tools are called: no document is written
    full, fat, kinds = neighbours(mcp)
    piv, wood = pole(full)
    if "--survey" in sys.argv:
        survey(full, fat, piv, kinds)
        mcp.close()
        return
    key = min(kinds, key=lambda k: abs(k[0] - KIND[0]) + abs(k[1] - KIND[1]) + abs(k[2] - KIND[2]))
    assert abs(key[0] - KIND[0]) + abs(key[1] - KIND[1]) + abs(key[2] - KIND[2]) < 0.3, key
    count, shared, dt, rel = kinds[key]
    pair = Pair(full, fat, piv, dt, rel)
    n, most = pair.n, int(TRAVEL / SSTEP)
    assert not pair.hit(0, 0, 0), "the meshed pose touches"
    # At rest, any angles.
    free, lab, sizes = pair.rest()
    big = int(np.argmax(sizes))
    assert lab[0, 0] != big, "turning alone reaches the meshed pose"
    open_all = float(free.mean())
    # The nearest the two can be turned toward meshed without a push:
    # "they look as if they could engage, but not quite".
    near = min(((i, j) for i in range(n) for j in range(n) if lab[i, j] == big), key=lambda q: (max(abs(signed(q[0], n)), abs(signed(q[1], n))), abs(signed(q[0], n)) + abs(signed(q[1], n))))
    almost = (signed(near[0], n), signed(near[1], n))
    # Each tile's stops: SWEEP wide, with meshed and nearly meshed
    # between them, and set where they leave the two the most room.
    within = lambda m, k: abs((k * STEP - m + 180) % 360 - 180) <= SWEEP / 2
    fits = lambda m, a: abs((0 - m + 180) % 360 - 180) <= SWEEP / 2 - 10 and abs((a - m + 180) % 360 - 180) <= SWEEP / 2 - 10
    best = None
    for ma in range(-180, 180, 15):
        for mb in range(-180, 180, 15):
            if fits(ma, almost[0]) and fits(mb, almost[1]):
                mask = np.array([within(ma, k) for k in range(n)])[:, None] & np.array([within(mb, k) for k in range(n)])[None, :]
                _, lab2, sizes2 = pair.rest(free & mask)
                if best is None or sizes2[lab2[near]] > best[0]:
                    best = (sizes2[lab2[near]], ma, mb)
    mids = (float(best[1]), float(best[2]))
    pair.window = [np.array([within(m, k) for k in range(n)]) for m in mids]
    free, lab, sizes = pair.rest()
    big = int(lab[near])
    assert lab[0, 0] != big and sizes[big] == max(sizes), "the stops cut the turning region up"
    home = sizes[lab[0, 0]]
    fine = Pair(full, fat, piv, dt, rel, *FINE)
    fine.window = [np.array([abs((k * FINE[0] - m + 180) % 360 - 180) <= SWEEP / 2 for k in range(fine.n)]) for m in mids]
    up = STEP // FINE[0]
    push, back = fine.way((0, 0, 0), (near[0] * up, near[1] * up, 0), int(TRAVEL / FINE[1]))
    assert push is not None, "no way in within the slots' travel"
    into = back[::-1]
    # One tile turned with the other parked: the widest swing each has.
    def swing(rows):
        best = (0, 0, 0)
        for fixed, row in enumerate(rows):
            run = 0
            for k, v in enumerate(list(row) * 2):
                run = run + 1 if v else 0
                best = max(best, (min(run, n), fixed, k % n))
        return best
    swing_a = swing([lab[:, j] == big for j in range(n)])       # (cells, B's cell, A's last cell)
    swing_b = swing([lab[i, :] == big for i in range(n)])
    # The animation's states, cell by cell: A swung with B parked, B
    # swung with A parked, both turned to nearly meshed, stopped
    # there, pushed apart and in, meshed.
    def walk(start, goal):
        """Through the turning region at rest, from one pair of angles to another."""
        seen, queue = {start: None}, [start]
        for at in queue:
            if at == goal:
                break
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                to = ((at[0] + di) % n, (at[1] + dj) % n)
                if lab[to] == big and to not in seen:
                    seen[to] = at
                    queue.append(to)
        out = [goal]
        while seen[out[-1]] is not None:
            out.append(seen[out[-1]])
        return out[::-1]
    a_end, b_park = swing_a[2], swing_a[1]
    a_run = [((a_end - k) % n, b_park) for k in range(swing_a[0])]       # A from one end of its swing to the other
    b_end, a_park = swing_b[2], swing_b[1]
    b_run = [(a_park, (b_end - k) % n) for k in range(swing_b[0])]
    states, notes = [], []
    def add(cells, note, every=1, unit=(STEP, 0.0)):
        """States as (first tile's degrees from meshed, second's, mm pushed apart)."""
        for q in cells[::every] + ([cells[-1]] if (len(cells) - 1) % every else []):
            states.append((q[0] * unit[0], q[1] * unit[0], q[2] * unit[1] if len(q) > 2 else 0.0))
            notes.append(note)
    def hold(note, frames):
        for _ in range(frames):
            states.append(states[-1])
            notes.append(note)
    PRESS = "Press the bare floor beside it: it hinges down on a spring, and lets that tile slide"
    add(a_run[::-1], f"One tile turns {swing_a[0] * STEP}\N{DEGREE SIGN} with the other parked", 3)
    add(walk(a_run[0], b_run[-1]), "Both turn freely, to a point", 3)
    add(b_run[::-1], f"The other turns {swing_b[0] * STEP}\N{DEGREE SIGN}", 3)
    add(walk(b_run[0], near), "Turned toward each other: they look as if they would mesh", 2)
    hold(f"...but not quite: {max(abs(almost[0]), abs(almost[1]))}\N{DEGREE SIGN} short, and they touch", 14)
    hold(PRESS, 16)
    add(into, f"Floor held down: slid {push:g} mm away, there is room to turn in", 2, FINE)
    hold("Meshed, the floor let go: the tile cannot slide, and neither can turn", 16)
    # Every state drawn is checked again with the whole outline.
    for ta, tb, sp in states:
        assert not touch(*pair.pose(ta, tb, sp)), (ta, tb, sp)
    # On the lid.
    removed = [q["tile"] for q in json.load(open(os.path.join(OUT, "lid_sample.json")))["removed"]]
    field, turn, at_a, at_b, reach, to_floor, hinge, bare = place(pair, mcp, removed)
    mcp.close()
    to_lid = lambda pts: rot(pts - pair.a, turn) + at_a
    lo, hi = -GAP - BEZEL, FIELD + GAP + BEZEL
    along = rot(pair.u[None], turn)[0]
    slide, drawer = 6.0, 22.0                   # drawn only: how far the top slides and the drawer comes out
    frames = []
    def draw(state, note, shift=0.0, pull=0.0, red=False):
        ta, tb, sp = state
        down = note == PRESS or note.startswith("Floor held down")
        fig = plt.figure(figsize=(SIZE / 100, SIZE / 100), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(lo - 16, hi + 16)
        ax.set_ylim(lo - 30, hi + 12)
        ax.set_aspect("equal")
        ax.axis("off")
        # The box under the lid, and its drawer, once they matter.
        if shift or pull:
            ax.fill([lo, hi, hi, lo], [lo - pull, lo - pull, lo - pull + 14, lo - pull + 14], color="#b08a5a", ec="#5a4020", lw=0.8, zorder=0)
            ax.fill([lo, hi, hi, lo], [lo, lo, hi, hi], color="#6b5236", ec="#3a2a14", lw=0.8, zorder=1)
        dx = np.array([shift, 0.0])
        ax.fill([lo + shift, hi + shift, hi + shift, lo + shift], [lo, lo, hi, hi], color="#2a2118", zorder=2)
        for _, pts, _ in frame():
            q = np.array(pts) + dx
            ax.fill(q[:, 0], q[:, 1], color="#c9a678", ec="#5a4020", lw=0.6, zorder=3)
        for f in field:
            if not f["out"]:
                q = f["outline"] + dx
                ax.fill(q[:, 0], q[:, 1], color="#e2c79c", ec="#8a6a40", lw=0.4, zorder=3)
        # The bare floor where the three tiles are out: one hinged flap, darker while it is held down.
        for f in field:
            if f["out"]:
                q = f["outline"] + dx
                tone = "#4a3826" if down else "#8a6c48"
                ax.fill(q[:, 0], q[:, 1], color=tone, ec=tone, lw=3.0, zorder=2.5)
        if hinge == "below":
            ax.plot([bare[:, 0].min() + shift, bare[:, 0].max() + shift], [bare[:, 1].min()] * 2, color="#f4e6c8", lw=1.2, ls=(0, (4, 3)), zorder=4)
        else:
            ax.plot([bare[:, 0].max() + shift] * 2, [bare[:, 1].min(), bare[:, 1].max()], color="#f4e6c8", lw=1.2, ls=(0, (4, 3)), zorder=4)
        # The second post's slot; the first post is fixed.
        q = np.array([at_b, at_b + along * TRAVEL]) + dx
        ax.plot(q[:, 0], q[:, 1], color="#3a2a14", lw=POST * 1.6, solid_capstyle="round", zorder=4)
        P, Q = pair.pose(ta, tb, sp)
        for pts, post, moved in ((P, pair.a, 0.0), (Q, pair.b, sp)):
            q = to_lid(pts + pair.u * sp / 2) + dx          # drawn with the first tile's post where it is
            ax.fill(q[:, 0], q[:, 1], color="#c0392b" if red else "#9a5b2e", ec="#3a1e08", lw=1.0, alpha=0.93, zorder=5)
            c = to_lid((post + pair.u * moved)[None])[0] + dx
            ax.add_patch(plt.Circle(c, POST / 2, color="#f4e6c8", ec="#3a1e08", lw=0.6, zorder=6))
        ax.text((lo + hi) / 2, lo - 22, note, ha="center", va="center", fontsize=10.5, color="#222")
        ax.text((lo + hi) / 2, lo - 28, f"posts {pair.apart + sp:.2f} mm apart", ha="center", va="center", fontsize=8, color="#666")
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB").copy())
        plt.close(fig)
    for k, (state, note) in enumerate(zip(states, notes)):
        if "not quite" in note and notes[k - 1] != note:
            # One step further in, which touches: shown red, twice.
            further = (state[0] - int(np.sign(almost[0])) * 2 * STEP, state[1] - int(np.sign(almost[1])) * 2 * STEP, 0.0)
            for _ in range(3):
                draw(state, note)
                draw(further, note, red=True)
        draw(state, note)
    for t in range(1, 11):
        draw(states[-1], "Meshed, the top slides a little (not designed: drawn to finish the story)", shift=slide * t / 10)
    for t in range(1, 13):
        draw(states[-1], "...and a drawer comes out of a side (not designed either)", shift=slide, pull=drawer * t / 12)
    for _ in range(14):
        frames.append(frames[-1])
    frames[0].save(os.path.join(OUT, "mesh.gif"), save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=True)
    # Every pair of angles at rest.
    fig, ax = plt.subplots(figsize=(6.4, 6.0), dpi=110)
    shown = np.where(lab == big, 2, np.where(lab >= 0, 1, 0))
    order = [(k + n // 2) % n for k in range(n)]
    ax.imshow(shown[np.ix_(order, order)].T, origin="lower", extent=(-180, 180, -180, 180), cmap=matplotlib.colors.ListedColormap(["#d8d2c8", "#e8b84a", "#7fb07a"]), interpolation="nearest")
    ax.plot([0], [0], "o", color="#c0392b", ms=7)
    ax.annotate("meshed", (0, 0), textcoords="offset points", xytext=(8, 8), fontsize=9, color="#c0392b")
    ax.plot([almost[0]], [almost[1]], "o", color="#1e3a5a", ms=6)
    ax.annotate("nearly", almost, textcoords="offset points", xytext=(8, -12), fontsize=9, color="#1e3a5a")
    ax.set_xlabel("first tile, degrees from meshed")
    ax.set_ylabel("second tile, degrees from meshed")
    ax.set_title(f"Posts at rest, {pair.apart:.1f} mm apart: green, the two can be turned so and to any other green;\n"
                 "amber, free but cut off; grey, they touch or a stop is in the way", fontsize=8)
    fig.savefig(os.path.join(OUT, "mesh_map.png"), bbox_inches="tight")
    plt.close(fig)
    numbers = {"kind": list(key), "turn": dt, "offset": [float(v) for v in rel], "neighbours": count, "shared": shared, "kinds": len(kinds),
               "post": [float(v) for v in piv], "wood": wood, "reach": reach, "apart": pair.apart, "step": STEP, "sstep": SSTEP,
               "free_any": open_all, "free": float(free.mean()), "region": sizes[big] / free.size, "home": home, "regions": len(sizes),
               "almost": list(almost), "stops": [[m - SWEEP / 2, m + SWEEP / 2] for m in mids], "sweep": SWEEP,
               "swing": [swing_a[0] * STEP, swing_b[0] * STEP], "push": push, "travel": TRAVEL, "post_d": POST,
               "into": [[(i * FINE[0] + 180) % 360 - 180, (j * FINE[0] + 180) % 360 - 180, k * FINE[1]] for i, j, k in into],
               "on_lid": {"turn": turn, "a": [float(v) for v in at_a], "b": [float(v) for v in at_b], "slides": "b", "to_floor": to_floor, "hinge": hinge}, "frames": len(frames), "ms": MS}
    with open(os.path.join(OUT, "mesh.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    # What movie.py needs to stage the same solve in three dimensions:
    # the field's pieces, the tile about its post, and every state.
    r3 = lambda v: [round(float(x), 3) for x in v]
    scene = {"field": [{"tile": f["tile"], "outline": [r3(q) for q in f["outline"]]} for f in field],
             "tile": [r3(q) for q in pair.full], "a": r3(pair.a), "b": r3(pair.b), "u": [float(v) for v in pair.u], "dt": dt, "rel": [float(v) for v in rel],
             "turn": turn, "at_a": r3(at_a), "at_b": r3(at_b), "travel": TRAVEL, "post_d": POST, "almost": list(almost),
             "states": [r3(q) for q in states], "notes": notes}
    with open(os.path.join(OUT, "mesh_scene.json"), "w") as f:
        json.dump(scene, f, separators=(",", ":"))
    print(f"neighbours {key} ({count} in the patch, {shared:.1f} mm of gap shared): posts {pair.apart:.2f} apart, {wood:.2f} of wood round each, the tile reaching {reach:.2f} from its post")
    print(f"at rest {open_all:.0%} of all pairs of angles are free; with {SWEEP:g}\N{DEGREE SIGN} stops {free.mean():.0%}, {sizes[big] / free.size:.0%} in one region of {len(sizes)}; meshed is alone in {home} cell(s)")
    print(f"nearly meshed at {almost}; swings {swing_a[0] * STEP} and {swing_b[0] * STEP}; push {push:g} of {TRAVEL:g} mm; the way in is {len(into)} steps")
    print(f"on the lid: posts at {np.round(at_a, 1)} (fixed) and {np.round(at_b, 1)} (slides), turned {turn}; its slot {to_floor:.1f} from the bare floor, which hinges {hinge}; {len(frames)} frames")


if __name__ == "__main__":
    main()
