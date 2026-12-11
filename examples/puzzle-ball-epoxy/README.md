# Puzzle ball in wood and epoxy

The patches ball (`../puzzle-ball-patches`, 4.5 inches, a steel core,
a magnet a piece) with the cement and its pigments swapped for epoxy
and wood: one pentagon of wood in each of the twelve pieces, under a
clear dome, the rest of the piece tinted epoxy. Nothing here has been
made.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-epoxy/build.py

![the ball rendered in four woods](out/render.png)

That picture is `render.py` (Blender's `bpy`, not needed by the
build): a guess at polished resin over oiled wood, not a photograph.

![the ball on its base](out/ball.png)

![one piece lifted off the core](out/one_out.png)

## The piece

![the piece cut through its middle](out/piece_section.png)

- **Curvy sides.** The seams are the first puzzle ball's S on every
  edge (`../puzzle-ball`), not the cast ball's knob. Every wall still
  leans back, 18.8 degrees at the least, so a piece drops in
  along its own radius and comes out of a one-part mould.
- **The wood stays inside the curves.** A flat regular pentagon,
  29.7 mm on a side (50.6 corner to corner) and 6 thick, square
  edges: five straight cuts, the same for all twelve
  (`out/wood.dxf`, 1:1). At its own depth it is 2.5 mm clear
  of the piece's wall at the nearest, so every wall and every S is
  solid epoxy and no end grain reaches a seam.
- **A clear lens over it.** A flat slab cannot follow a ball. Its
  five outer corners touch the sphere, and the space between its face
  and the sphere is clear epoxy, 5.9 mm deep over the wood's
  middle and nothing at the corners.
- **Tinted epoxy for the rest**: 25.8 cm3 a piece, with the
  magnet's seat in the flat face as on the patches ball.

A piece is 40 g; the ball with its core and magnets 658 g,
a little over half the cement one. Twelve pieces take 309 ml of
tinted epoxy and 66 ml of clear, before what is lost in the
cups.

## Four woods

Hard maple, cherry, walnut and padauk, three pieces of each, given
out so that no two pieces that share a seam share a wood (four is
the fewest a dodecahedron allows). `out/puzzle_ball_epoxy.json` lists
which piece gets which; any four boards will do.

## Casting, as planned

The mould is the patches ball's ring, floor and cap around the
printed master (`out/master.stl`, the piece's whole shape, smooth),
dome down in silicone.

1. Seal the wood on every face first (a coat of the same epoxy,
   cured), or it bleeds air into the lens for hours.
2. Set the wood face down in the mould. Its five corners rest on the
   silicone and centre it; the walls are 2.5 mm away all round.
3. Pour clear epoxy to the top of the wood's edge, slowly, at one
   corner, tilting so the air leaves by the far side. The lens fills
   from the gap round the wood. Let it gel.
4. Pour the tinted epoxy over it to the brim, set the cap (it leaves
   the magnet's seat and the piece's number).

What only a casting will tell: whether air stays trapped under a
flat face laid on a dished floor (the reason for the tilt, and the
first thing to try with one piece), whether the wood floats before
the clear gels (a walnut slab weighs less than the epoxy it
displaces: it may need a pin or a weight), and how well the line
between clear and tinted hides at the wood's edge. Epoxy also wants
a slower, thinner pour than cement to keep its heat down; 31 ml a
piece is small enough for most casting resins in one go.

## Files

- `out/puzzle_ball_epoxy.okpart`: the document (piece, magnet, core,
  base, mould, number plugs, master; the ball on its base, one piece
  out, the master on the plate).
- `out/master.stl`, `mold_ring.stl`, `mold_floor.stl`, `mold_cap.stl`,
  `number_plugs.stl`: what to print.
- `out/wood.dxf`: the pentagon. `out/core_flat.dxf`, `.svg`: the
  steel core's flat pattern, the patches ball's.
- `out/piece_body.stl`, `piece_wood.stl`, `piece_lens.stl`: the three
  bodies, for the render.
- `crates/ok-render/tests/puzzle_ball_epoxy.rs` checks the numbers.
