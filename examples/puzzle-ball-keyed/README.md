# Puzzle ball, keyed: twelve jigsaw pieces that go in one order

The softball-sized ball of [`examples/puzzle-ball`](../puzzle-ball),
taken further on the owner's say: real jigsaw knobs with heads wider
than their necks, seams that wander between the corners and the knobs,
magnets in the walls instead of a core, and so a hollow shell of twelve
different pieces that goes together in one order and comes apart from
one piece, the key. Nothing has been made yet.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-keyed/build.py       # the document, the STLs, pictures, numbers
    cargo test -p ok-render --test puzzle_ball_keyed  # what CI runs

![the key out](out/key_out.png)

## How a knob with a neck can go in at all

A piece is a wedge and goes in along its own radius. A knob cut on
rays through the ball's centre, with a head wider than its neck, could
not: it would lock both ways. Here every knob is cut along lines from
one point in the plain wall, 7 mm under the surface, out through its
outline: plain wall below that point, the knob at the surface, and no
step between. Such a knob drops in along its owner's radius as long as
its whole outline can be seen from one place a little behind the edge,
so its flanks are drawn along rays from there and spread as they go.
That spread is the undercut, and it is all there can be: a knob that
starts lower in the wall is allowed less of it (starting on the inside
edge, about a millimetre a side at the surface, which read as square
tabs), one that starts higher more. `KNOB_START` and `KNOB_BACK` at
the top of `build.py` are that trade.

The knob drops into its socket but its neighbour cannot lift out from
under it. So each edge's knob belongs to the later of its two pieces:

| piece | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|-------|---|---|---|---|---|---|---|---|---|----|----|----|
| knobs (and magnets) | 0 | 1 | 2 | 2 | 2 | 3 | 2 | 3 | 3 | 3 | 4 | 5 |
| sockets (and steel discs) | 5 | 4 | 3 | 3 | 3 | 2 | 3 | 2 | 2 | 2 | 1 | 0 |

Piece 1 is the bottom, 2 to 6 the ring round it, 7 to 11 the ring
above, 12 the top. Any order that never puts a piece in before a
neighbour with a lower number works; taking it apart starts with 12,
the only piece nothing lies over.

An edge's seam is one curve from corner to corner, and both pieces are
cut from that same curve, each half the gap back from it, so there is
no step anywhere along it. It leaves each corner at a slope, out of
the knob's owner (10° to 24°) or into it (16° to 28°), bends, and
runs up into the knob's flank through a round cove, joining it 2.6 to
4.3 mm above the edge's line. Where it slopes in, the earlier piece
stands a little into the later one. Of the sixty corners' worth, 29
slope out and 31 in. The curve is drawn in straight pieces, short
where it bends (0.15 mm at the surface, one every 6° of turn) and up
to 0.65 mm where it runs straight.

## Curviness

`CURVINESS` at the top of `build.py` is the one number to turn: the
slopes at the corners and the height of the coves are multiplied by
it, and each seam is then eased back only as far as it must be for
the later piece still to drop in. 1 is what is in `out/`; 1.5 and 2
build too. Under 1 the script refuses: the seams then meet the walls
too flatly for the kernel's booleans.

    python3 examples/puzzle-ball-keyed/build.py 1.5 /tmp/ball-1.5   # that setting, into that folder; out/ is left alone

![three settings](curviness.png)

![six in](out/six_in.png)

## Cut from wood on a three-axis router

Nothing here needs a fifth axis for the seams. `reach.py` cuts every
piece, as its STL, from a board in two set-ups with one 3.175 mm
(1/8 inch) ball-nose bit coming straight down: the outside face on
the bed, then the outside face up. It works on a 0.1 mm grid and
writes `out/reach.json` and `out/reach.png`.

    python3 examples/puzzle-ball-keyed/reach.py
    python3 examples/puzzle-ball-keyed/reach.py examples/puzzle-ball-soccer

![what the bit leaves on the key](out/reach.png)

What it finds, for this ball:

- Every knob and swell faces the inside, so the set-up with the
  outside face down cuts all of them; the sockets are cut partly from
  each side. Wood shut in under wood both ways up, which no set-up
  could reach: 0.6 mm³ at most on a piece, 1.6 in all.
- What the round bit cannot take is a fillet in the valley at each
  knob's foot, where the knob's flank runs down into the plain wall:
  5 to 29 mm³ a piece, 205 in all. The knob narrows to a point 7 mm
  under the surface, so no bit is small enough for that valley all
  the way down.
- With sockets that were the knob's own shape that fillet stood where
  the socket's edge is: 18.7 mm³ over 29 of the 30 seams. So a
  socket now stands back from its knob below the surface
  (`SOCKET_RELIEF`): at the surface it is the seam's own curve, 60% of
  the way up from its point it is wider by 15% of how far the seam is
  from the socket's middle, which is 0.5 mm and more at a knob's foot.
  With that, 0.5 mm³ is left in a neighbour's way over 2 seams, 0.2 on
  the worst: a shaving a file takes, not a fit to redraw.
- Each set-up cuts 14 mm deep into the 20 mm board at most, so the
  bit wants 16 mm of cutting length, five diameters. That is a long
  bit for its width; it is the number to choose one by.

When a boolean will not take a piece with the full relief the script
makes it again with 70% of it and then 40% (pieces 4 and 7 have 70%);
the numbers above are for the pieces as built.

It does not know about the bit's holder, how a piece is held for the
second set-up, tear-out or short grain in a neck, and it leaves the
magnet holes out: they lie square to the walls, 58 to 73 degrees off
the bit, and are drilled in a jig or not at all (a steel ball and a
magnet in the flat inside face would be the same idea turned to face
the bit). A bit of another size is `BIT_D` in the script.

## The magnets

A 6 x 3 magnet sits in the flat of the wall beside every knob and a
6 x 3 steel disc faces it beside the socket, low in the wall under
where the knobs start, 0.3 mm apart across the gap. A magnet only ever
meets steel, so it does not matter which way round any is glued in.
The key has five magnets and nothing else holding it; every other
piece is also held by the knobs lying over it. There is no core: the
inside is an empty dodecahedron 57 mm across its faces.

## Measure these first

| what | in the model | how to check |
|------|--------------|--------------|
| the gap between plain walls | 0.2 inside, 0.3 at the surface | print pieces 1, 2 and 3: they should close under the magnets and part by hand |
| the gap along a seam | the plain walls' own at the surface; what is cut starts from a point 0.7 below what stands into it, so it opens going down | the same three: the knobs should drop in without being pressed |
| how little the seams lean back | 6.1° at least from the later piece's radius, on both sides of every seam | if a knob binds on the way in, raise `KNOB_BACK` (less spread) or `SOCKET_DROP` |
| magnet and steel | 6 x 3 each in a 6.1 hole 3.1 deep, square to the wall | buy them first and set `DISC_D`, `DISC_T` and `DISC_HOLE`; the steel can be 3 mm sawn off a 6 mm pin |
| the pull | one 6 x 3 magnet on steel through 0.3 mm of air per edge | whether five hold the key against a shake; two magnets an edge fit if not |
| neck and head | 9.2 and 11 to 12 across at the surface, 10 to 11 deep | in wood, whether the neck stands the short grain; it is 9 wide at the surface but tapers to nothing 7 mm down |

## What it is

| part | size | what it does |
|------|------|--------------|
| pieces 1 to 12, all different | 58 across the pentagon, 20 thick, 27.0 to 29.7 cm³ | a wedge with a flat inside face and a domed outside; a knob or a socket in each of its five edges and a curved seam either side of it; a disc's hole in each wall |
| magnet, 30 | 6 x 3 neodymium disc | beside each knob |
| steel disc, 30 | 6 x 3 | beside each socket |

Printing: `out/piece_01.stl` to `piece_12.stl`, each on its flat
inside face. The plain walls lean out 32° from upright; the undersides
of the knobs lean out further, about 55° at their tips, which most
printers manage on a part this size; the sockets' walls lean back the
same way and need nothing. `out/print.png` is the twelve laid out.

In wood this is harder than the plain ball: a socket's walls follow
its neighbour's radius, 63° from the piece's own, so each socket is
cut with the piece tilted, and the disc holes are square to the walls.

## The model

- `piece 1` to `piece 12`: the plain wedge between two pentagons,
  the plain ball's but as a mesh so its walls are flat faces; a hole square into each wall from a
  sketch on that wall; then each edge's seam, moved half the gap back
  into the piece and split where it passes through the piece's own
  wall. Each stretch outside the wall (a knob, a swell) is a closed
  mesh of lines from one point through that stretch, joined on; the
  sphere trims them with the wedge; each stretch inside the wall is
  the same kind of mesh from a point a little lower, cut. The
  stretches are parts of one curve, so they meet in its own line.
  Above the ball each mesh goes straight out from the centre, so two
  at one corner do not run into each other before the sphere trims
  them. If a boolean fails on a piece all the same, the script makes
  that piece again from points a hair away, up to eight times.
- `magnet and steel`: the two discs.
- `ball`: the twelve and their sixty discs, placed. `key out`: the
  same with piece 12 and its magnets 30 mm out along its radius.
  `six in`: the first six.
- `print`: the twelve on a grid, each on its flat face; the STLs come
  from here.
- Outputs in `out/`: `puzzle_ball_keyed.okpart`, the twelve STLs,
  `ball.png`, `key_out.png`, `six_in.png`, `section.png`, `key.png`,
  `key_under.png`, `first.png`, `print.png` and
  `puzzle_ball_keyed.json`; `reach.json` and `reach.png` from
  `reach.py`, which needs numpy and Pillow.
- The test checks each piece as one closed body from the flat face to
  the sphere with the volume the script wrote and the knob counts
  above; in the ball, no two neighbours sharing anything, by the
  boolean; each piece, at four heights on its way in, with no corner
  inside any piece that went in before it, nor any of theirs inside
  it; every piece but the twelfth, drawn 2 mm out, running into a
  later neighbour's knob; each magnet and steel disc clear of both
  pieces, face to face across the gap and square to the wall; the key
  out along its radius; the STLs on the bed; and `reach.json` as being
  of these pieces, with next to nothing left in a neighbour's way. The way in is checked
  by corners, not by a boolean: the kernel's boolean fails on two
  bodies whose walls nearly touch along a knob.

The same script makes [`examples/puzzle-ball-soccer`](../puzzle-ball-soccer),
which hands it a truncated icosahedron in place of the dodecahedron.

## Not in it yet

- At the ball's surface the seam is one curve. Under it, a stretch
  that is joined on and the cut beside it start from different points
  in the wall, so a sliver of plain wall up to 0.07 mm wide is left
  between them (`SEAM_CLEAR`): they cannot share an edge exactly, which
  the booleans do not survive. It cannot be seen or felt.
- The seam is the plain edge for 1.45 mm at each corner and turns into
  its slope there at a corner of its own, not a curve.
- `reach.py`'s cut has not been made: no bit bought, no board cut.
- No chamfers, and nothing to pull the key out by: a finger hole, or
  a magnet on a stick.
- The undersides of the knobs' heads have not been printed; they are
  the part of this most likely to want changing.
