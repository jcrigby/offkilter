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

Switches and interlocks. A worm's knob may be on a push-push spindle, a
*switch*: the knob drives the worm only while its switch is on, and a
worm whose switch is off is not turned by anyone, so if it has teeth
in its thread it holds that rack as firmly as a worm left alone. A
switch with no worm is a plain button that only holds state. A push
toggles a switch, takes one hand, and is a move like any other. A
*interlock* on a switch is a list of conditions that must all hold for it
to be pushed: another switch on or off, or a rack between two places
along its travel (the rack was blocking it). An interlock that names a
rack's place adds that place to where a move stops, so a group can be
run there and left while the switch is pushed.

Interlocks do not spoil reversibility. A push changes only its own
switch, and an interlock may not read its own switch, so whatever
let a switch be pushed still holds once it has been, and it can be
pushed back. `reversible` checks this, and that every turn can be
undone, on every move from every position the search reaches.

Plungers. A worm may be turned by a *plunger* instead of a knob: a rack
the hand pushes, in mesh with a spur gear on the worm's shaft. A spur
gear drives both ways, so the plunger is in the worm's group like any
rack in its thread, and moves exactly as the worm turns. It is drawn
as one: a rack with a face toothed all along its travel and the worm
touching it. The hand on it is the worm's hand, so the count of hands
is unchanged, but the plunger has a travel, and its stops are the
worm's. A plunger's lengths are in its bolt's units: one that goes
3.6 mm for each millimetre of bolt is drawn at 1/3.6.

A worm whose lead angle is over the friction angle *backdrives*: a
rack can turn it, so it needs no hand of its own. A group whose worms
all backdrive takes one hand, wherever it is put.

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
    face, sign), ...], "switch": name (optional: the push-push its knob
    is on), "plunger": rack (optional: the rack that is its plunger, which
it must also touch), "backdrives": True (optional: a rack can turn
it)}}. `goal`: the racks that must reach their travel.
    `switches`: {name: {"on": False (at the start), "interlock": [condition,
    ...]}}, a condition being {"switch": name, "on": bool} or {"rack":
    name, "from": a, "to": b}.

    A state is (the racks' places in `order`, the switches' states in
    `switch_order`)."""

    def __init__(self, name, racks, worms, goal=None, switches=None):
        self.name, self.racks, self.worms = name, racks, worms
        self.switches = switches or {}
        self.order = sorted(racks)
        self.switch_order = sorted(self.switches)
        self.goal = sorted(goal or racks)
        self.at = {r: [] for r in racks}               # per rack: (worm, face, sign)
        for w, d in worms.items():
            for r, face, sign in d["touches"]:
                self.at[r].append((w, face, sign))
            assert d.get("switch") is None or d["switch"] in self.switches, f"{w}: no switch {d['switch']}"
            assert d.get("plunger") is None or d["plunger"] in [t[0] for t in d["touches"]], f"{w}: does not touch its plunger"
        self.interlock_breaks = {r: set() for r in racks}   # places an interlock names: a move stops there
        for sw, d in self.switches.items():
            for c in d.get("interlock", []):
                if "rack" in c:
                    self.interlock_breaks[c["rack"]] |= {float(c["from"]), float(c["to"])}
                else:
                    assert c["switch"] in self.switches and c["switch"] != sw, f"{sw}: interlock on {c['switch']}"

    def start(self):
        return (tuple(0.0 for _ in self.order), tuple(bool(self.switches[s].get("on", False)) for s in self.switch_order))

    def is_on(self, state, sw):
        return state[1][self.switch_order.index(sw)]

    def met(self, state, c):
        """Does interlock condition `c` hold in `state`?"""
        if "switch" in c:
            return self.is_on(state, c["switch"]) == c["on"]
        x = state[0][self.order.index(c["rack"])]
        return c["from"] - 1e-9 <= x <= c["to"] + 1e-9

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
        out |= self.interlock_breaks[r]
        return sorted(x for x in out if -1e-9 <= x <= self.racks[r]["travel"] + 1e-9)

    def group(self, state, r0, d0):
        """The group that moves when rack r0 goes in direction d0 from
        `state`: ({rack: direction}, {worm: direction}), or a string
        saying why it cannot: "loose", "jammed", "stop", or "held" (a
        worm in the group has its knob's switch off, so nobody can turn
        it and it holds)."""
        x = dict(zip(self.order, state[0]))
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
                sw = self.worms[w].get("switch")
                if sw is not None and not self.is_on(state, sw):
                    return "held"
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

    def hands(self, worms):
        """Hands a group needs: one for each worm that holds (a worm that
        backdrives is turned by its racks), and at least one to move it."""
        return max(1, sum(1 for w in worms if not self.worms[w].get("backdrives")))

    def run(self, state, racks):
        """How far the group goes before something changes, and where
        that leaves every rack."""
        x = dict(zip(self.order, state[0]))
        far = float("inf")
        for r, d in racks.items():
            ahead = [b for b in self.breaks(r) if (b - x[r]) * d > 1e-9]
            far = min(far, min(abs(b - x[r]) for b in ahead))
        for r, d in racks.items():
            x[r] = round(x[r] + d * far, 9)
        return far, (tuple(x[r] for r in self.order), state[1])

    def moves(self, state):
        """Every distinct move from `state`, and the faults met looking."""
        out, faults, done = [], [], set()
        for r in self.order:
            for d in (1, -1):
                g = self.group(state, r, d)
                if isinstance(g, str):
                    if g in ("loose", "jammed"):
                        faults.append({"rack": r, "direction": d, "fault": g, "at": list(state[0])})
                    continue
                racks, worms = g
                key = (tuple(sorted(racks.items())), tuple(sorted(worms.items())))
                if key in done:
                    continue
                done.add(key)
                far, after = self.run(state, racks)
                out.append({"racks": racks, "worms": worms, "hands": self.hands(worms), "distance": far, "to": after})
        for i, sw in enumerate(self.switch_order):
            if all(self.met(state, c) for c in self.switches[sw].get("interlock", [])):
                flipped = tuple(not v if j == i else v for j, v in enumerate(state[1]))
                out.append({"push": sw, "worms": {sw: 1}, "hands": 1, "to": (state[0], flipped)})
        return out, faults

    def solve(self):
        """The way from all shut to the goal racks open that needs the
        fewest hands at once, and then the fewest moves; with it, every
        position reached and every fault found on the way."""
        start = self.start()
        done = lambda s: all(abs(s[0][self.order.index(r)] - self.racks[r]["travel"]) < 1e-9 for r in self.goal)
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
                most = max(most, m["hands"])
                cost = (max(hands, m["hands"]), steps + 1)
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
        edges, regret = self.reversible()
        return {
            "name": self.name,
            "opens": found is not None,
            "hands": best[found][0] if found else None,
            "most_hands_of_any_move": most,            # what a solver who takes the moves in a worse order can be asked for
            "moves": [self.say(m) for m in path],
            "positions_reached": len(best),
            "loose": sorted(list(f[3]) + [f[0]] for f in seen if f[2] == "loose"),
            "jammed": sorted(list(f[3]) + [f[0]] for f in seen if f[2] == "jammed"),
            "reversible": regret is None,              # every move from every position reached can be taken back
            "moves_checked_for_reversal": edges,
            "irreversible": regret,
        }

    def undoes(self, m, s):
        """Can move `m`, made from `s`, be taken back? A push, if the
        same switch can be pushed again. A turn, if from where it ended
        the same racks go back the other way with the same worms turning
        the other way, at least as far as they came: the search stops a
        move only where something changes, so the way back may run past
        `s` and is still the way back through it."""
        to = m["to"]
        if "push" in m:
            return any(n.get("push") == m["push"] and n["to"] == s for n in self.moves(to)[0])
        back = ({r: -d for r, d in m["racks"].items()}, {w: -d for w, d in m["worms"].items()})
        for r0, d0 in m["racks"].items():                # a rack whose teeth sit at a thread's end joins only when pushed into it
            if self.group(to, r0, -d0) == back and self.run(to, back[0])[0] >= m["distance"] - 1e-9:
                return True
        return False

    def reversible(self):
        """Every position reachable from the start, and whether every
        move from each can be taken back (`undoes`): (moves checked, the
        first that cannot be, or None)."""
        start = self.start()
        seen, todo, edges = {start}, [start], 0
        while todo:
            s = todo.pop()
            for m in self.moves(s)[0]:
                edges += 1
                if not self.undoes(m, s):
                    return edges, {"from": [list(s[0]), list(s[1])], "move": self.say(m)}
                if m["to"] not in seen:
                    seen.add(m["to"])
                    todo.append(m["to"])
        return edges, None

    def knob(self, w, turn, racks):
        """What worm w's input does when it turns `turn`: a knob turns, a
        plunger goes in or comes out."""
        d = self.worms[w]
        p = d.get("plunger")
        if p is not None:
            what = "in" if racks[p] > 0 else "out"
        else:
            what = "clockwise" if turn * d["knob"] > 0 else "anticlockwise"
        return what

    def say(self, m):
        if "push" in m:
            out = {"push": m["push"], "on": self.is_on(m["to"], m["push"]), "hands": 1, "to": dict(zip(self.order, m["to"][0]))}
        else:
            knobs = {w: self.knob(w, d, m["racks"]) for w, d in sorted(m["worms"].items())}
            out = {"knobs": knobs, "hands": m["hands"], "racks": {r: d * m["distance"] for r, d in sorted(m["racks"].items())},
                   "to": dict(zip(self.order, m["to"][0]))}
        if self.switches:
            out["switches"] = dict(zip(self.switch_order, m["to"][1]))
        return out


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


def mango():
    """The mango: a drawer on a rack with two worms, B and C, on it,
    each on a dowel that is a push-push and drives its worm only when
    popped out (on). A button A, a push-push with nothing behind it,
    unblocks dowel B; dowel B out unblocks dowel C. Push A, push B, push
    C, then turn B and C together."""
    z = [engaged_for(THREAD, -10.0, 26.0)]
    racks = {"drawer": {"travel": 16.0, "faces": {"left": z, "right": z}}}
    worms = {"B": {"thread": THREAD, "knob": 1, "touches": [("drawer", "left", 1)], "switch": "B"},
             "C": {"thread": THREAD, "knob": -1, "touches": [("drawer", "right", 1)], "switch": "C"}}
    switches = {"A": {"interlock": []},
                "B": {"interlock": [{"switch": "A", "on": True}]},
                "C": {"interlock": [{"switch": "B", "on": True}]}}
    return Design("the mango", racks, worms, switches=switches)


def mango_relock():
    """The mango with a hidden bit: dowel C is unblocked by B out and A
    pushed back off. Someone who pushes A once and leaves it, as the
    first version teaches, finds C dead."""
    d = mango()
    d.name = "the mango, relocked"
    d.switches["C"]["interlock"] = [{"switch": "B", "on": True}, {"switch": "A", "on": False}]
    return Design(d.name, d.racks, d.worms, switches=d.switches)


def rack_frees_a_pin():
    """An interlock on a rack's place: rack one, on worm A's plain knob, blocks
    the push-push P until it has moved 10 of its 20. P is the clutch of
    worm B, on rack two, the one to open. One hand at a time, in order."""
    z = [engaged_for(THREAD, -10.0, 30.0)]
    racks = {"one": {"travel": 20.0, "faces": {"north": z}}, "two": {"travel": 20.0, "faces": {"north": z}}}
    worms = {"A": {"thread": THREAD, "knob": 1, "touches": [("one", "north", 1)]},
             "B": {"thread": THREAD, "knob": 1, "touches": [("two", "north", 1)], "switch": "P"}}
    switches = {"P": {"interlock": [{"rack": "one", "from": 10.0, "to": 20.0}]}}
    return Design("a rack that frees a pin", racks, worms, goal=["two"], switches=switches)


STROKE = 6.0                # a plunger's travel, in the bolt's units: 22.6 mm of push in `plungers.py`


def plungers():
    """The reader's lock: a bolt in two worms, A and B, each turned by a
    plunger through a spur gear. Pressed alone, a plunger turns its worm
    against a bolt the other worm holds, so it does not go in. Pressed
    together, both go in, and stay level all the way (Theorem 2: they
    are racks of one group)."""
    z = [engaged_for(THREAD, -10.0, STROKE + 10.0)]
    pinion = [(-1000.0, 1000.0)]                       # a spur gear's teeth meet the plunger all along its travel
    racks = {"bolt": {"travel": STROKE, "faces": {"left": z, "right": z}},
             "plunger A": {"travel": STROKE, "faces": {"pinion": pinion}},
             "plunger B": {"travel": STROKE, "faces": {"pinion": pinion}}}
    worms = {"A": {"thread": THREAD, "knob": 1, "touches": [("bolt", "left", 1), ("plunger A", "pinion", 1)], "plunger": "plunger A"},
             "B": {"thread": THREAD, "knob": 1, "touches": [("bolt", "right", 1), ("plunger B", "pinion", 1)], "plunger": "plunger B"}}
    return Design("two plungers", racks, worms, goal=["bolt"])


def plungers_mirrored():
    """The same lock drawn as its own mirror image, with two worms of
    the same hand, because worms are bought in pairs. Plunger B's gear
    turns its worm the other way: pressing B asks the bolt to shut, and
    pressing A asks plunger B to come out past its stop."""
    d = plungers()
    d.name = "two plungers, mirrored"
    d.worms["B"]["touches"] = [("bolt", "right", 1), ("plunger B", "pinion", -1)]
    return Design(d.name, d.racks, d.worms, goal=["bolt"])


def plungers_that_slip():
    """The lock with steep worms (two starts, say, and a lead angle over
    the friction angle): each worm backdrives, so the bolt turns the
    other worm, and plunger B goes in when A is pressed. One hand."""
    d = plungers()
    d.name = "two plungers, steep worms"
    for w in d.worms.values():
        w["backdrives"] = True
    return Design(d.name, d.racks, d.worms, goal=["bolt"])


def main():
    os.makedirs(OUT, exist_ok=True)
    results = [d().solve() for d in (handover, handover_gap, shared, crossed, mango, mango_relock, rack_frees_a_pin,
                                       plungers, plungers_mirrored, plungers_that_slip)]
    for r in results:
        print(r["name"] + ":", "opens" if r["opens"] else "does not open", "| hands", r["hands"], "| at worst", r["most_hands_of_any_move"], "| positions", r["positions_reached"],
              "| loose", len(r["loose"]), "| jammed", len(r["jammed"]), "| reversible", r["reversible"], r["moves_checked_for_reversal"])
        for m in r["moves"]:
            what = f"push {m['push']} ({'on' if m['on'] else 'off'})" if "push" in m else ", ".join(f"{k} {v}" for k, v in m["knobs"].items())
            print("   ", what, "->", m["to"], m.get("switches", ""))
    with open(os.path.join(OUT, "zones.json"), "w") as f:
        json.dump({"thread": THREAD, "designs": results}, f, indent=1)


if __name__ == "__main__":
    main()
