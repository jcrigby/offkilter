"""Racks with toothed and bare zones, worms that may touch more than one
rack: does a design open, by which knobs, and how many at once?

The rule everything follows from: a worm drives a rack and is not
driven by it. So a worm with teeth in its thread ties the rack to
itself (the rack moves a lead for each turn, or not at all), and a
worm facing a bare zone does nothing.

    racks    each slides along the same direction from 0 (shut) to its
             travel (open) and has faces; a face has toothed zones, as
             lengths along the rack
    worms    each has a threaded stretch at a fixed place and touches
             one face of one or more racks, with a sign: which way
             that rack goes when the worm turns forward

At any position, call a worm *engaged* with a rack when a toothed zone
of the face it touches overlaps its thread. Racks and worms joined
through engagements form groups. Within a group every rack's speed is
fixed, up to sign, by any one worm's, so:

- a group has one way to move, and every worm in it must turn for it:
  the number of worms is the number of hands;
- if the signs round a loop of racks and worms disagree the group
  cannot move at all;
- a rack with no worm engaged is loose: nothing holds it.

A move runs a group until a zone's end reaches a thread's end
somewhere (the group changes there) or a rack reaches a stop. Those
places are finitely many, so the positions a design can reach are a
graph, and the way through it that needs the fewest hands at once,
and then the fewest moves, is found by search.

The search stops a group only where something changes. With one rack
that loses nothing. With several, a solver may also stop a group part
way, to set one rack's place against another's before a shared worm
ties them, and the search does not try that: what it finds is a way
to open, and for several racks it can miss one.

Signs: a plain worm takes every rack in its thread the same way, at
the same rate, so the sign is the worm's hand for all it touches. A
sign that differs between two racks on one worm stands for a reversing
part between them (a pinion between two racks, say).

    python3 examples/puzzle-lock/zones.py

Writes out/zones.json: the worked designs below and what the search
found for each.
"""
import heapq
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
EPS = 1e-6


def engaged_for(thread, lo, hi):
    """The toothed zone, in the rack's own lengths, that sits in a worm's
    `thread` (from, to) while the rack is between `lo` and `hi` of its
    travel and not outside. A zone is in the thread from when its
    leading end reaches the thread's near end until its trailing end
    leaves the far one."""
    a, b = thread[1] - hi, thread[0] - lo
    assert b > a, "a worm this long is engaged for longer than that"
    return (a, b)


class Design:
    """`racks`: {name: {"travel": t, "faces": {face: [(a, b), ...]}}}.
    `worms`: {name: {"thread": (from, to), "knob": +1 or -1 (which way
    its knob turns for the worm to turn forward), "touches": [(rack,
    face, sign), ...]}}. `goal`: the racks that must reach their
    travel."""

    def __init__(self, name, racks, worms, goal=None):
        self.name, self.racks, self.worms = name, racks, worms
        self.order = sorted(racks)
        self.goal = sorted(goal or racks)
        self.at = {r: [] for r in racks}               # per rack: (worm, face, sign)
        for w, d in worms.items():
            for r, face, sign in d["touches"]:
                self.at[r].append((w, face, sign))

    def engaged(self, w, r, face, x):
        p, q = self.worms[w]["thread"]
        return any(a + x < q - 1e-9 and b + x > p + 1e-9 for a, b in self.racks[r]["faces"].get(face, []))

    def breaks(self, r):
        """Where along rack r's travel some zone's end meets a thread's."""
        out = {0.0, float(self.racks[r]["travel"])}
        for w, face, _ in self.at[r]:
            p, q = self.worms[w]["thread"]
            for a, b in self.racks[r]["faces"].get(face, []):
                out |= {p - b, q - a}
        return sorted(x for x in out if -1e-9 <= x <= self.racks[r]["travel"] + 1e-9)

    def group(self, state, r0, d0):
        """The group that moves when rack r0 goes in direction d0 from
        `state`: ({rack: direction}, {worm: direction}), or a string
        saying why it cannot: "loose", "jammed", or "stop"."""
        x = dict(zip(self.order, state))
        racks, worms, todo = {r0: d0}, {}, [r0]
        while todo:
            r = todo.pop()
            d = racks[r]
            if (d > 0 and x[r] >= self.racks[r]["travel"] - 1e-9) or (d < 0 and x[r] <= 1e-9):
                return "stop"
            for w, face, sign in self.at[r]:
                if not self.engaged(w, r, face, x[r] + EPS * d):
                    continue
                turn = d * sign
                if worms.setdefault(w, turn) != turn:
                    return "jammed"
                for r2, face2, sign2 in self.worms[w]["touches"]:
                    d2 = turn * sign2
                    # Is the other rack in this worm's thread, where it stands? One
                    # whose teeth end exactly at the thread's end is not: a worm
                    # moves what is in its thread and cannot reach for more.
                    if r2 == r or not self.engaged(w, r2, face2, x[r2]):
                        continue
                    if r2 in racks:
                        if racks[r2] != d2:
                            return "jammed"
                        continue
                    racks[r2] = d2
                    todo.append(r2)
        if not worms:
            return "loose"
        return racks, worms

    def run(self, state, racks):
        """How far the group goes before something changes, and where
        that leaves every rack."""
        x = dict(zip(self.order, state))
        far = float("inf")
        for r, d in racks.items():
            ahead = [b for b in self.breaks(r) if (b - x[r]) * d > 1e-9]
            far = min(far, min(abs(b - x[r]) for b in ahead))
        for r, d in racks.items():
            x[r] = round(x[r] + d * far, 9)
        return far, tuple(x[r] for r in self.order)

    def moves(self, state):
        """Every distinct move from `state`, and the faults met looking."""
        out, faults, done = [], [], set()
        for r in self.order:
            for d in (1, -1):
                g = self.group(state, r, d)
                if isinstance(g, str):
                    if g != "stop":
                        faults.append({"rack": r, "direction": d, "fault": g, "at": list(state)})
                    continue
                racks, worms = g
                key = (tuple(sorted(racks.items())), tuple(sorted(worms.items())))
                if key in done:
                    continue
                done.add(key)
                far, after = self.run(state, racks)
                out.append({"racks": racks, "worms": worms, "distance": far, "to": after})
        return out, faults

    def solve(self):
        """The way from all shut to the goal racks open that needs the
        fewest hands at once, and then the fewest moves; with it, every
        position reached and every fault found on the way."""
        start = tuple(0.0 for _ in self.order)
        done = lambda s: all(abs(s[self.order.index(r)] - self.racks[r]["travel"]) < 1e-9 for r in self.goal)
        best, came, faults, heap, n = {start: (0, 0)}, {}, [], [(0, 0, 0, start)], 0
        found, most = None, 0
        while heap:
            hands, steps, _, s = heapq.heappop(heap)
            if best[s] != (hands, steps):
                continue
            if done(s) and found is None:
                found = s
            ms, fs = self.moves(s)
            faults += fs
            for m in ms:
                most = max(most, len(m["worms"]))
                cost = (max(hands, len(m["worms"])), steps + 1)
                if m["to"] not in best or cost < best[m["to"]]:
                    best[m["to"]] = cost
                    came[m["to"]] = (s, m)
                    n += 1
                    heapq.heappush(heap, (cost[0], cost[1], n, m["to"]))
        path = []
        s = found
        while s is not None and s in came:
            s, m = came[s]
            path.append(m)
        path.reverse()
        seen = {(f["rack"], f["direction"], f["fault"], tuple(f["at"])) for f in faults}
        return {
            "name": self.name,
            "opens": found is not None,
            "hands": best[found][0] if found else None,
            "most_hands_of_any_move": most,            # what a solver who takes the moves in a worse order can be asked for
            "moves": [self.say(m) for m in path],
            "positions_reached": len(best),
            "loose": sorted(list(f[3]) + [f[0]] for f in seen if f[2] == "loose"),
            "jammed": sorted(list(f[3]) + [f[0]] for f in seen if f[2] == "jammed"),
        }

    def say(self, m):
        knobs = {w: ("clockwise" if d * self.worms[w]["knob"] > 0 else "anticlockwise") for w, d in sorted(m["worms"].items())}
        return {"knobs": knobs, "hands": len(knobs), "racks": {r: d * m["distance"] for r, d in sorted(m["racks"].items())},
                "to": dict(zip(self.order, m["to"]))}


THREAD = (0.0, 12.0)        # a worm two turns long, at the same place along every rack


def handover():
    """One cross rack, four worms, 90 of travel in three stretches of
    30. Two knobs at a time: A and B, then C takes over from A, then D
    from B."""
    z = lambda lo, hi: [engaged_for(THREAD, lo, hi)]
    racks = {"rack": {"travel": 90.0, "faces": {"north": z(-20, 30), "east": z(-20, 60), "south": z(30, 110), "west": z(60, 110)}}}
    worms = {"A": {"thread": THREAD, "knob": 1, "touches": [("rack", "north", 1)]},
             "B": {"thread": THREAD, "knob": 1, "touches": [("rack", "east", 1)]},
             "C": {"thread": THREAD, "knob": -1, "touches": [("rack", "south", 1)]},
             "D": {"thread": THREAD, "knob": -1, "touches": [("rack", "west", 1)]}}
    return Design("handover", racks, worms)


def handover_gap():
    """The same with C arriving 4 late: for that stretch B holds the
    rack alone, and one hand moves it."""
    d = handover()
    d.name = "handover, with a gap"
    d.racks["rack"]["faces"]["south"] = [engaged_for(THREAD, 34, 110)]
    return d


def shared():
    """Two cross racks side by side and a worm S between them that
    touches both. Rack one: A all the way, S for its first 30, C after.
    Rack two: B all the way, D for its first 20, S after. While both
    racks have teeth in S, S moves both, and A and B must turn with it:
    three hands. Taking rack one past 30 first leaves S to rack two."""
    z = lambda lo, hi: [engaged_for(THREAD, lo, hi)]
    racks = {"one": {"travel": 60.0, "faces": {"north": z(-20, 80), "east": z(-20, 30), "south": z(30, 80)}},
             "two": {"travel": 60.0, "faces": {"north": z(-20, 80), "west": z(20, 80), "south": z(-20, 20)}}}
    worms = {"A": {"thread": THREAD, "knob": 1, "touches": [("one", "north", 1)]},
             "C": {"thread": THREAD, "knob": 1, "touches": [("one", "south", 1)]},
             "S": {"thread": THREAD, "knob": 1, "touches": [("one", "east", 1), ("two", "west", 1)]},
             "B": {"thread": THREAD, "knob": 1, "touches": [("two", "north", 1)]},
             "D": {"thread": THREAD, "knob": 1, "touches": [("two", "south", 1)]}}
    return Design("a shared worm", racks, worms)


def crossed():
    """The shared worm again, but rack two is also tied to rack one by a
    second shared worm T that takes them opposite ways (through a
    reversing part: a plain worm cannot). While both S and T have teeth
    of both racks, nothing can move."""
    d = shared()
    d.name = "two shared worms that disagree"
    z = lambda lo, hi: [engaged_for(THREAD, lo, hi)]
    d.racks["one"]["faces"]["west"] = z(-20, 80)
    d.racks["two"]["faces"]["east"] = z(-20, 80)
    d.racks["two"]["faces"]["west"] = z(-20, 80)
    d.racks["one"]["faces"]["east"] = z(-20, 80)
    d.worms["T"] = {"thread": THREAD, "knob": 1, "touches": [("one", "west", 1), ("two", "east", -1)]}
    return Design(d.name, d.racks, d.worms)


def main():
    os.makedirs(OUT, exist_ok=True)
    results = [d().solve() for d in (handover, handover_gap, shared, crossed)]
    for r in results:
        print(r["name"] + ":", "opens" if r["opens"] else "does not open", "| hands", r["hands"], "| at worst", r["most_hands_of_any_move"], "| positions", r["positions_reached"],
              "| loose", len(r["loose"]), "| jammed", len(r["jammed"]))
        for m in r["moves"]:
            print("   ", ", ".join(f"{k} {v}" for k, v in m["knobs"].items()), "->", m["to"])
    with open(os.path.join(OUT, "zones.json"), "w") as f:
        json.dump({"thread": THREAD, "designs": results}, f, indent=1)


if __name__ == "__main__":
    main()
