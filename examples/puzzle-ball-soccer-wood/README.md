# Puzzle ball, soccer, in walnut, maple and clear epoxy, lit from inside

The wood and epoxy ball (`../puzzle-ball-epoxy`) as a soccer ball,
8.5 inches across (215.9 mm): twelve plain pentagons and twenty plain
hexagons, each a block of walnut set in clear epoxy, a light inside
that shows in the bands between the blocks, and one curving line of
maple that runs through every piece once and comes back to where it
began. Two shapes, so two moulds. Nothing here has been made.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-soccer-wood/build.py

![the ball rendered](out/render.png)

That picture is `render.py` (Blender's `bpy`, not needed by the
build): a guess at polished clear resin and oiled wood over a warm
lamp, with the maple painted on the walnut where the strips would
be.

![one of each lifted off the core](out/one_out.png)

## The line of maple is the puzzle

The seams are straight, so any pentagon fits any pentagon's place and
any hexagon any hexagon's, either way round. What makes it a puzzle
is the line: put together right, it is one closed loop through all
thirty-two pieces.

- **It can be done.** A round trip through every piece once exists
  for any ball of pieces that meet three to a corner; `line` in
  `build.py` finds one for this ball and
  `out/puzzle_ball_soccer_wood.json` lists it (`line.order`, and for
  each piece the two sides it crosses).
- **Three kinds of block** are all it needs: 12 pentagons where it
  turns between two neighbouring sides, 16 hexagons where it turns
  between sides one apart, and 4 hexagons where it goes straight
  through.
- **Curvy.** The strip crosses each side at its middle, square to it,
  so the line runs on smoothly from piece to piece. Where it turns it
  is an arc about the point where the two sides' lines meet: 19 mm
  in radius in a pentagon (about its corner), 59 mm in a hexagon.
- **Only in the wood.** The strip is 6 mm wide and stops at the
  wood's edge, so the line is broken by the clear band at every seam.
- The loop the build chose is one answer. Other closed loops may be
  possible with the same thirty-two pieces; that has not been counted.

Making a curved strip is the hard part and is not drawn: a 19 mm
arc is too tight to bend 6 mm of maple cold. The likely ways are
thin laminations glued up round a form, or sawing the walnut and the
maple to the same template and gluing the three together.

## Hidden keys: false fits, one answer, no guessing needed

![the core with its notched holes](out/core.png)

Each piece has a round boss on its back, 24 mm across and
4 mm tall, with one to three lugs on it. Each face of the
core has a hole for the boss with three to five notches round its
rim. A piece seats where every one of its lugs finds a notch;
anywhere else it stands 4 mm proud. Assembled, none of it shows.

- **False fits.** Faces have more notches than their own piece needs,
  and pieces with fewer lugs are less fussy, so a typical piece seats
  on about four faces of its kind (`keys.seats_on` in the numbers
  lists them), sometimes in more than one turn.
- **One answer.** Only one arrangement seats all twelve pentagons and
  only one all twenty hexagons, each in one turn. Then the maple line
  closes.
- **No guessing needed.** With the bare core and the loose pieces in
  hand, the lugs and notches can be read. At every step either some
  piece has only one face left that will take it, or some face has
  only one piece left that fits it. Place that one, and the next
  follows. Six of the twenty hexagons and three of the twelve
  pentagons fit nowhere but home, which is where to start.

`keys.py` designs the sets by a seeded search and checks all three
properties; the regression test repeats the checks. How each piece
gets its own lugs from a shared mould (a keyed plug in the cap for
each casting) is not drawn.

## The two pieces

![one hexagon from six directions](out/six_views.png)

`six_views.py` draws that: from outside the ball, from inside, and
the four sides.

![the hexagon from above](out/hexagon_top.png)

![the hexagon cut through its middle](out/hexagon_section.png)

| | pentagon | hexagon |
|---|---|---|
| how many | 12 | 20 |
| the wood, across its flats | 52.3 mm | 68.5 mm |
| corner to corner | 62 mm | 77 mm |
| clear band at the surface, each side of a seam | 4.3 to 5.4 mm | 4.2 to 4.9 mm |
| shell at the middle | 20.0 mm | 22.3 mm |
| epoxy | 21 cm3 | 39 cm3 |
| weight | 41 g | 69 g |

- **The wood** is five eighths stock (15.9 mm, or three quarter
  planed down), a plain pentagon or hexagon with square edges and its
  corners rounded to 6 mm (`out/wood_pentagon.dxf`,
  `out/wood_hexagon.dxf`). At its inner face it is 1.5 mm inside
  the piece's wall.
- **The clear band.** The piece's walls lean out and the wood's edges
  do not, so the epoxy round each block widens from 1.5 mm at depth
  to 4 to 5 mm at the surface: 9 to 11 mm of clear from wood to wood,
  with the seam down its middle. That is where the light comes out.
  Square edges also lock the block in: it is no wider outside than
  in, and the epoxy grips it all round.
- **Casting** is the wood and epoxy ball's: each master
  (`out/master_pentagon.stl`, `out/master_hexagon.stl`) has a boss of
  the wood's shape, 0.15 mm smaller all round and 2 mm over the top
  of the ball, that leaves a socket in the silicone; the block is
  pushed in, the epoxy poured over its back in one go, and the wood
  shaped down to the sphere afterwards. That example's README has the
  pictures of the steps and what only a casting will tell. Clear
  epoxy shows every bubble and the wood's sealed back, and the seam
  faces want polishing or they will read as frosted lines.

## The whole ball

The ball is 2.2 kg: the pieces, a magnet in each, and a
251 g core. It takes 1026 ml of epoxy, before what is
lost in the cups, most of it behind the wood, which fills only the
outer 14 mm of a 20 mm shell.

The core is drawn as a hollow truncated icosahedron with a 2 mm
wall of clear plastic, so the light inside reaches the bands. Not
drawn, and to be worked out: the light itself and how it gets in
(a battery puck, or a lead up through the base); a small steel disc
on the core under each magnet, since clear plastic will not hold
one; and how the core is made. The base is the patches ball's at
this size.

## Files

- `out/puzzle_ball_soccer_wood.okpart`: the document (the two pieces,
  core, base, the two masters, the two moulds' ring, floor and cap;
  the ball on its base, one of each out, the masters on the plate).
  The maple strips are not bodies in it: the line is in the numbers
  and the render.
- `out/master_*.stl`, `out/mold_*_ring.stl`, `_floor.stl`, `_cap.stl`:
  what to print, for each kind.
- `out/wood_*.dxf`: the two blocks' flat ends.
- `out/*_body.stl`, `*_wood.stl`: the bodies, for the render.
- `crates/ok-render/tests/puzzle_ball_soccer_wood.rs` checks the
  numbers and that the line is one loop.
