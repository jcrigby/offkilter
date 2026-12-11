# Puzzle ball in patches

The cast puzzle ball (`../puzzle-ball-cast`) carried on, and larger:
4.5 inches across (114.3 mm) where that one is a softball's 97, the
wall still 20 thick. The same twelve identical pieces to cast in
cement from one silicone mould,
now coloured in patches fenced by grooves, held by one magnet each to
a core folded from sheet steel, and sitting in a small dished base.
Nothing here has been made. What has to be tried in cement first is
in [`../puzzle-ball-cast/TEST-PLAN.md`](../puzzle-ball-cast/TEST-PLAN.md).

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-patches/build.py

The size is `BALL_D` at the top of `build.py`; the other ball
examples stay at 97. The cells are the ones chosen for the cast ball,
redrawn at this size (the command is in `build.py`'s first lines).

![the ball rendered in its pigments](out/render.png)

That picture is `render.py` (Blender's `bpy`, not needed by the
build): the plan's swatches on the model, a guess at sealed mortar,
not a photograph of cement. Its first argument turns the view, for a
turntable later.

![the ball on its base](out/ball.png)

![one piece lifted off the core](out/one_out.png)

## The piece

![the piece from above](out/piece_top.png)

- 55 grooves in the dome, 2 mm wide and 1.5 deep, along the borders
  of the cells `../puzzle-ball-cast/patches.py` chose (180 on the
  ball, 20 regions to a piece, of 95 to 162 mm2). The printed piece is the master: its
  grooves are ridges in the silicone, which fence the mould's floor
  into pools, one pigment a pool, and grooves again in the cement.
  With a dark layer poured over the colour they are dark to the
  bottom.
- The script checks that the grooves are the same set after a fifth
  of a turn, which is what lets one mould make all twelve and makes a
  groove that reaches a seam the neighbour's groove too. The colours
  are what tell the pieces apart:
  [the plan](out/patches_plan.png).
- A groove's floor is straight in runs of 5 mm or less under a
  curved face, so it is up to 0.07 deeper between; and each
  groove is cut a hair deeper than the last, 0.07 at most, so that
  two floors never meet at a corner on one point, which the
  kernel's boolean cannot close.
- No magnets in the walls. One 8 x 3 disc in the flat inner face,
  14 from its middle toward the first corner, in a seat 8.2 x 3.3.
  Twelve magnets where the cast ball had thirty and thirty steel
  discs, and no poles to keep straight.
- 83 g; the ball 1.16 kg with its core.

![the piece from below, with the magnet's seat](out/piece_under.png)

## The core

![the core](out/core.png)

A dodecahedron of 1 mm mild steel, a face under each piece's flat
face: 36.95 from the middle to a face, 33.2 along an edge, 159 g. Every
face has a 14 mm hole, to reach in with an iron; the magnet lands on
the steel between the hole and the face's edge, 3 clear of the hole.
The pieces go on in any order and each holds itself.

![the flat pattern](out/core_flat.png)

`out/core_flat.dxf` (layers `CUT` and `FOLD`, millimetres) and
`out/core_flat.svg`, seen from outside, 236 x 238 mm:

- two flowers of six faces joined by one edge: 11 folds between
  faces, every one 63.4 degrees, all the same way;
- the other 19 edges are seams, each closed by a tab 5 mm deep on one
  of its two faces, folded the same 63.4 degrees to lie under the
  other face, and soldered there through the holes. `core.seams` in
  `out/puzzle_ball_patches.json` says which face has the tab;
- the faces are numbered in the SVG: face n is under piece n.

The pattern is drawn to the outside of the folded faces with sharp
folds. A real bend in 1 mm sheet takes up length: score the folds, or
ask whoever cuts it for their bend allowance and move the lines.

Paint, rust or bluing all let the magnet hold; the model leaves 0.2
between core and piece for it.

## The base

A round stand to cast in the same cement: 64 across at the top,
which is dished 8 deep to the ball's curve, 83 across at the foot,
20 high, with an ogee from the top out to the foot. 156 g. The ball
only rests in it. Those are the proportions the owner settled on at
97 mm (54, 70 and 17 there, after a 100 mm coaster was too big, half
the ball's diameter too small and 60 and 80 slightly too large),
scaled with the ball.

![the base](out/base.png)

## The mould's cap

![the cap, pegs and boss up](out/cap.png)

The piece's flat face is the open top of the mould. The cap lies on
the silicone there and

- makes that face flat, which the core needs;
- leaves the magnet's seat, by a boss 8.2 x 3.3;
- prints the piece's number, by a plug with the number raised 0.8 and
  mirrored, dropped in from behind (twelve plugs, one cap);
- goes on one way only: three pegs at 0, 120 and 200 degrees, and the
  mould's floor has the same three, so the silicone is cast with
  sockets for them. The number and the seat together show which of
  its five ways round a piece goes on the core;
- lets air and spare cement out of two 3 mm vents.

![the number plugs](out/plugs.png)

Cement grips a bare print: the cap wants a release (wax, tape, a
coat of the sealer), and boss and digits have no draft yet. Both are
in the test plan.

## Prints and patterns

| file | what |
|------|------|
| `out/piece.stl` | the master, flat face down |
| `out/mold_ring.stl`, `out/mold_floor.stl` | the silicone's ring, and its floor with the three pegs |
| `out/mold_cap.stl` | the cap, back down |
| `out/number_plugs.stl` | the twelve plugs in a row |
| `out/core_flat.dxf`, `.svg` | the core to cut and fold |

## Not in it yet

- A mould for the base.
- Plan B, a split mould (the silicone bottom a pad on its own tray, laid in
  a bowl with its neighbours while colour goes on across the seams):
  waiting on test 12 of the plan.
- Draft on the cap's boss and digits.
- The texture each piece was to have (see the cast ball's README).
- Anything learned from cement: groove depth, colour thickness, the
  magnet's hold through paint and a 0.3 gap.
- The knobs are the cast ball's own size (8.5 wide), on an edge a
  third longer: they could grow with the ball.
