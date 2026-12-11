# Puzzle ball, soccer, in walnut, maple and black epoxy

The wood and epoxy ball (`../puzzle-ball-epoxy`) as a soccer ball,
8.5 inches across (215.9 mm): twelve plain pentagons and twenty plain
hexagons, each a block of walnut with a thin line of black epoxy
round it, and one curving line of maple that runs through every piece
once and comes back to where it began. Two shapes, so two moulds.
Nothing here has been made.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-soccer-wood/build.py

![the ball rendered](out/render.png)

That picture is `render.py` (Blender's `bpy`, not needed by the
build): a guess at polished black resin and oiled wood, with the
maple painted on the walnut where the strips would be.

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
  is an arc about the point where the two sides' lines meet: 22 mm
  in radius in a pentagon (about its corner), 70 mm in a hexagon.
- **Only in the wood.** The strip is 6 mm wide and stops at the
  wood's edge, so the line is broken by the black at every seam.
- The loop the build chose is one answer. Other closed loops may be
  possible with the same thirty-two pieces; that has not been counted.

Making a curved strip is the hard part and is not drawn: a 22 mm
arc is too tight to bend 6 mm of maple cold. The likely ways are
thin laminations glued up round a form, or sawing the walnut and the
maple to the same template and gluing the three together.

## The two pieces

![one hexagon from six directions](out/six_views.png)

`six_views.py` draws that: from outside the ball, from inside, and
the four sides.

![the hexagon from above](out/hexagon_top.png)

![the hexagon cut through its middle](out/hexagon_section.png)

| | pentagon | hexagon |
|---|---|---|
| how many | 12 | 20 |
| the wood's side, at its flat end | 44.8 mm | 46.5 mm |
| corner to corner | 76 mm | 93 mm |
| bevel on every edge | 16.4 degrees | 20.8 degrees |
| shell at the middle | 20.0 mm | 22.3 mm |
| epoxy | 18 cm3 | 36 cm3 |
| weight | 40 g | 68 g |

- **The wood** is five eighths stock (15.9 mm, or three quarter
  planed down), a plain pentagon or hexagon (`out/wood_pentagon.dxf`,
  `out/wood_hexagon.dxf`: the flat end, the wider face) with every
  edge bevelled to the lean of the piece's walls, one tilt of the saw
  for each kind. The wider face goes into the mould's socket.
- **The black line.** Because the wood's edge leans with the wall,
  the epoxy is 1.4 mm wide on each side of a seam from the wood's
  inner face to the ball's surface: about 3 mm from wood to wood.
- **Casting** is the wood and epoxy ball's: each master
  (`out/master_pentagon.stl`, `out/master_hexagon.stl`) has a boss of
  the wood's shape, 0.15 mm smaller all round and 2 mm over the top
  of the ball, that leaves a socket in the silicone; the block is
  pushed in, the epoxy poured over its back in one go, and the wood
  shaped down to the sphere afterwards. That example's README has the
  pictures of the steps and what only a casting will tell. One thing
  is new here: the block is widest at its flat end, so nothing but
  the glue line holds it from coming out of the epoxy outward.

## The whole ball

The ball is 2.7 kg: the pieces, a magnet in each, and a
786 g core. It takes 943 ml of epoxy, before what is
lost in the cups, most of it behind the wood, which fills only the
outer 14 mm of a 20 mm shell.

The core is drawn as a hollow truncated icosahedron of 1 mm steel.
How it is made (folded from a flat pattern as the patches ball's is,
or in two halves) is not drawn. The base is the patches ball's at
this size, in the same epoxy.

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
