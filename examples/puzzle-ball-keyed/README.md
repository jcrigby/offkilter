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

Between a knob and each corner the seam swells to one side or the
other: up to 3.5 mm out of the knob's owner, or up to 1.7 mm into it
(the owner has to drop in past those, and deeper would be in its way).

![six in](out/six_in.png)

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
| the gap round a knob | 0.3 at the surface, the socket's point 0.7 below the knob's | the same three: the knobs should drop in without being pressed |
| how little the knobs lean back | 3.5° at least from their owner's radius | if a knob binds on the way in, raise `KNOB_BACK` (less spread) or `SOCKET_GAP` |
| magnet and steel | 6 x 3 each in a 6.1 hole 3.1 deep, square to the wall | buy them first and set `DISC_D`, `DISC_T` and `DISC_HOLE`; the steel can be 3 mm sawn off a 6 mm pin |
| the pull | one 6 x 3 magnet on steel through 0.3 mm of air per edge | whether five hold the key against a shake; two magnets an edge fit if not |
| neck and head | 9.4 and 12 across at the surface, 10 to 11 deep | in wood, whether the neck stands the short grain; it is 9 wide at the surface but tapers to nothing 7 mm down |

## What it is

| part | size | what it does |
|------|------|--------------|
| pieces 1 to 12, all different | 58 across the pentagon, 20 thick, 26.9 to 29.9 cm³ | a wedge with a flat inside face and a domed outside; knobs, sockets and swells on its five edges; a disc's hole in each wall |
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
  sketch on that wall; the piece's own knobs and swells, each a closed
  mesh of lines from one point through its outline, joined on; the
  sphere, which trims them with the wedge; then the room for each
  neighbour's knob and swells cut, each a little bigger than what
  goes in it and from a point a little lower.
- `magnet and steel`: the two discs.
- `ball`: the twelve and their sixty discs, placed. `key out`: the
  same with piece 12 and its magnets 30 mm out along its radius.
  `six in`: the first six.
- `print`: the twelve on a grid, each on its flat face; the STLs come
  from here.
- Outputs in `out/`: `puzzle_ball_keyed.okpart`, the twelve STLs,
  `ball.png`, `key_out.png`, `six_in.png`, `section.png`, `key.png`,
  `key_under.png`, `first.png`, `print.png` and
  `puzzle_ball_keyed.json`.
- The test checks each piece as one closed body from the flat face to
  the sphere with the volume the script wrote and the knob counts
  above; in the ball, no two neighbours sharing anything, by the
  boolean; each piece, at four heights on its way in, with no corner
  inside any piece that went in before it, nor any of theirs inside
  it; every piece but the twelfth, drawn 2 mm out, running into a
  later neighbour's knob; each magnet and steel disc clear of both
  pieces, face to face across the gap and square to the wall; the key
  out along its radius; and the STLs on the bed. The way in is checked
  by corners, not by a boolean: the kernel's boolean fails on two
  bodies whose walls nearly touch along a knob.

## Not in it yet

- Where a swell starts and ends, the seam has a jog of about 0.2 mm:
  the meshes stop short of running along the wall's own plane, which
  the booleans do not survive.
- No chamfers, and nothing to pull the key out by: a finger hole, or
  a magnet on a stick.
- The undersides of the knobs' heads have not been printed; they are
  the part of this most likely to want changing.
