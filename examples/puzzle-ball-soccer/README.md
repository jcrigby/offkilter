# Puzzle ball, soccer: thirty-two jigsaw pieces that go in one order

[`examples/puzzle-ball-keyed`](../puzzle-ball-keyed) on a soccer
ball's pattern, the truncated icosahedron: twelve pentagons and twenty
hexagons, 150 mm across. A hollow shell 20 mm thick, a jigsaw knob on
each of the ninety edges, each seam one curve from corner to corner, a
magnet beside every knob and a steel disc beside every socket, and one
order of assembly from the bottom pentagon up, the top pentagon the
key. Pentagons in walnut, hexagons in maple. Nothing has been made yet.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-soccer/build.py       # the document, the STLs, pictures, numbers (5 minutes)
    cargo test -p ok-render --test puzzle_ball_soccer  # what CI runs

![the key out](out/key_out.png)

The pictures colour the pieces only to tell them apart; the woods are
on the parts.

## Why it is this big

A soccer ball's pattern has 32 faces where the dodecahedron has 12, so
on the softball-sized ball its edges would be 20 mm long at the
surface, and a knob here is 9 mm deep and 10 across its head. At
150 mm the edges are 31 mm at the surface, a little under the
dodecahedron ball's, and the knobs are the same ones. `R` at the top
of `build.py` is the ball's radius; the knob does not scale with it.

## How it is made

`build.py` builds the polyhedron and hands it to the keyed ball's
script, with the sizes that depend on the ball changed (radius, inside
edge, where the discs sit, the print grid). How a knob with a neck
drops in, why each belongs to the later piece, the seams, the
curviness setting and the magnets are all described in
[the keyed ball's README](../puzzle-ball-keyed/README.md).

What is different here:

- A hexagon's middle is nearer the ball's centre than a pentagon's, so
  with every piece flat inside, a pentagon is 20 mm thick and a
  hexagon 21.4.
- A piece's walls lean less from its own axis (17° on a pentagon, 21°
  on a hexagon, where the dodecahedron's lean 32°), so the place a
  knob's outline has to be seen from is nearer the edge and the seams
  have less room: the script eased the slopes twelve times, and the least
  any side of a seam leans back from the later piece's axis is 3.4°.

| pieces, in order | what | knobs each |
|------------------|------|------------|
| 1 | the bottom pentagon | 0 |
| 2 to 6 | the hexagons round it | 1, 2, 2, 2, 3 |
| 7 to 11 | pentagons | 2 |
| 12 to 21 | the ten hexagons round the middle | 3 |
| 22 to 26 | pentagons | 3 |
| 27 to 31 | the hexagons round the top | 3, 4, 4, 4, 5 |
| 32 | the top pentagon, the key | 5 |

Any order that never puts a piece in before a neighbour with a lower
number works.

![sixteen in](out/sixteen_in.png)

## Cut from wood on a three-axis router

The keyed ball's `reach.py` cuts these the same way, each piece from
both faces with a 3.175 mm ball-nose bit
(`python3 examples/puzzle-ball-keyed/reach.py examples/puzzle-ball-soccer`,
`out/reach.json`, `out/reach.png`):

- The bit leaves 14 to 32 mm³ at the knobs' feet of each piece, 653
  in all.
- Before the sockets stood back below the surface, 61 mm³ of that was
  where a neighbour is, over 89 of the 90 seams. With the relief it is
  2.1 mm³ over 14 seams, 0.25 on the worst.
- 53 mm³ in all, 12 on the worst piece, is wood under wood both ways
  up: part of a socket's relief that neither set-up reaches. None of
  it is in a neighbour's way beyond the 2.1 above.
- The outside set-up cuts 12 mm deep at most and the inside one 17,
  in a board 21.4 thick: 19 mm of cutting length.

Twelve pieces were built with 70% of the relief, the booleans not
taking the whole of it.

![what the bit leaves on the key](out/reach.png)

## Measure these first

The keyed ball's table applies unchanged: the gaps, the magnets and
the neck are the same numbers. Print pieces 1, 2 and 3 first; they
meet at one corner and show whether the knobs drop in and the magnets
hold.

## What it is

| part | size | what it does |
|------|------|--------------|
| pentagons, 12, all different | 32.5 across the flats inside, 20 thick, 21.8 to 24.2 cm³ (13 to 15 g in walnut) | a wedge with a flat inside face and a domed outside; a knob or a socket in each edge, a disc's hole in each wall |
| hexagons, 20, all different | 41 across the flats inside, 21.4 thick, 35.6 to 37.3 cm³ (25 to 26 g in maple) | the same with six edges |
| magnet, 90 | 6 x 3 neodymium disc | beside each knob |
| steel disc, 90 | 6 x 3 | beside each socket |

Printing: `out/piece_01.stl` to `piece_32.stl`, each on its flat
inside face. `out/print.png` is the 32 laid out.

## The model

- `piece 1` to `piece 32`, `magnet and steel`, `ball`, `key out`
  (piece 32 and its magnets 30 mm out along its radius), `sixteen in`
  and `print`, as the keyed ball's.
- Outputs in `out/`: `puzzle_ball_soccer.okpart`, the 32 STLs,
  `ball.png`, `key_out.png`, `sixteen_in.png`, `section.png`,
  `key.png`, `key_under.png`, `first.png`, `print.png` and
  `puzzle_ball_soccer.json`; `reach.json` and `reach.png` from the
  keyed ball's `reach.py`.
- The test checks twelve five-sided and twenty six-sided pieces, each
  one closed body from its flat face to the sphere with the volume the
  script wrote, ninety knobs in all; no two neighbours sharing
  anything in the ball; each piece, at four heights on its way in,
  with no corner inside any neighbour that went in before it; every
  piece but the last, drawn 2 mm out, running into a later neighbour's
  knob; each magnet and steel disc clear of both pieces, face to face
  across the gap and square to the wall; the key out along its radius;
  and the STLs on the bed. The kernel's boolean fails on some pairs of
  pieces whose walls nearly touch along a knob; those pairs are
  checked in place by corners, as the way in is.

## Not in it yet

- Everything the keyed ball's README lists.
- The pictures do not show the two woods.
- Twelve of the pieces needed a second try or more: the script
  makes a piece again with less of its sockets' relief, and then from
  points a hair away, when a boolean fails on it.
