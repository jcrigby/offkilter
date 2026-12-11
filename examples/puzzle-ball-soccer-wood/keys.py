"""The hidden keys of the soccer ball: which lugs each piece carries on
the boss on its back, and which notches each face of the core has
round its hole.

A piece seats on a face, in a given turn, when every one of its lugs
finds a notch. Faces have more notches than their own piece needs and
pieces differ in how many lugs they carry, so most pieces seat in
several wrong places too: false fits. The sets are chosen so that

- only one whole arrangement seats all the pieces, each in one turn,
- and someone who looks at the lugs and the notches can find it with
  no trial: at every step some piece has only one face left that will
  take it, or some face only one piece.

`design(sides, count)` is a seeded search; `fits`, `think` and
`arrangements` are the checks, and the regression test repeats them.
"""
import random

SLOTS = {5: 10, 6: 12}      # places round the hole's rim for a notch: every 36 degrees on a pentagon, every 30 on a hexagon
TARGET = 4.0                # medium: the faces a piece seats on, on average, its own among them
MOST_NOTCHES = {5: 6, 6: 7}


def turned(lugs, sides, turn):
    """The lugs after the piece is turned `turn` sides round."""
    step = SLOTS[sides] // sides
    return frozenset((s + step * turn) % SLOTS[sides] for s in lugs)


def fits(lugs, notches, sides):
    """For each piece, the (face, turn) pairs it seats in."""
    return [[(f, t) for f, n in enumerate(notches) for t in range(sides) if turned(l, sides, t) <= n] for l in lugs]


def think(seats, count):
    """Solve by looking: place a piece that has one face left, or fill
    a face that one piece is left for, until nothing more follows.
    Returns the order found, as (piece, face, why), complete or not."""
    faces_of = [{f for f, _ in s} for s in seats]
    pieces, faces, order = set(range(count)), set(range(count)), []
    while pieces:
        step = None
        for p in sorted(pieces):
            left = faces_of[p] & faces
            if len(left) == 1:
                step = (p, next(iter(left)), "the piece has one face left")
                break
        if step is None:
            for f in sorted(faces):
                takers = [p for p in pieces if f in faces_of[p]]
                if len(takers) == 1:
                    step = (takers[0], f, "the face has one piece left")
                    break
        if step is None:
            break
        order.append(step)
        pieces.discard(step[0])
        faces.discard(step[1])
    return order


def arrangements(seats, count, limit=2):
    """How many ways all the pieces seat at once, turns counted, up to
    `limit`."""
    found = [0]

    def go(p, used):
        if found[0] >= limit:
            return
        if p == count:
            found[0] += 1
            return
        for f, _ in seats[p]:
            if f not in used:
                go(p + 1, used | {f})
    go(0, frozenset())
    return found[0]


def design(sides, count, seed=7):
    """Lugs and notches for `count` pieces of this many sides. Starts
    from three lugs a piece that fit nowhere but home, then loosens:
    takes a lug off a piece or adds a notch to a face, keeping every
    change that leaves the puzzle solvable by looking, until a piece
    seats on TARGET faces on average."""
    rng = random.Random(seed * 100 + sides)
    slots = SLOTS[sides]

    def good(lugs, notches):
        seats = fits(lugs, notches, sides)
        if any(sum(1 for f, _ in s if f == p) != 1 for p, s in enumerate(seats)):
            return None                                   # at home in one turn only
        order = think(seats, count)
        if len(order) != count or any(p != f for p, f, _ in order):
            return None
        return sum(len({f for f, _ in s}) for s in seats) / count
    while True:
        lugs = [frozenset(rng.sample(range(slots), 3)) for _ in range(count)]
        notches = list(lugs)
        if good(lugs, notches) is not None:
            break
    score = good(lugs, notches)
    for _ in range(20000):
        if score >= TARGET:
            break
        i = rng.randrange(count)
        new_l, new_n = list(lugs), list(notches)
        if rng.random() < 0.35 and len(lugs[i]) > 1:
            new_l[i] = lugs[i] - {rng.choice(sorted(lugs[i]))}
        elif len(notches[i]) < MOST_NOTCHES[sides]:
            new_n[i] = notches[i] | {rng.randrange(slots)}
        else:
            continue
        s = good(new_l, new_n)
        if s is not None and s >= score:
            lugs, notches, score = new_l, new_n, s
    assert score >= TARGET, score
    return [sorted(l) for l in lugs], [sorted(n) for n in notches]


if __name__ == "__main__":
    for sides, count in ((5, 12), (6, 20)):
        lugs, notches = design(sides, count)
        seats = fits([frozenset(l) for l in lugs], [frozenset(n) for n in notches], sides)
        homes = [len({f for f, _ in s}) for s in seats]
        print(sides, "sides:", "faces a piece seats on", homes, "mean", sum(homes) / count, "seatings with turns", sum(len(s) for s in seats),
              "arrangements", arrangements(seats, count), "lugs", [len(l) for l in lugs], "notches", [len(n) for n in notches])
        print("  thought through:", [(p + 1, why[4:9]) for p, f, why in think(seats, count)])
