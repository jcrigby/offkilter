# Puzzle ball, soccer, in wood and black epoxy

The wood and epoxy ball (`../puzzle-ball-epoxy`) as a soccer ball,
8.5 inches across (215.9 mm): twelve pentagons in walnut and twenty
hexagons in maple, each a block of wood with black epoxy round it.
Two shapes, so two moulds. Nothing here has been made.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-soccer-wood/build.py

![the ball rendered](out/render.png)

That picture is `render.py` (Blender's `bpy`, not needed by the
build): a guess at polished black resin and oiled wood.

![one of each lifted off the core](out/one_out.png)

## The two pieces

![the hexagon from above](out/hexagon_top.png)

![the hexagon cut through its middle](out/hexagon_section.png)

A truncated icosahedron, as `../puzzle-ball-soccer` draws it. Every
one of its ninety edges is the first puzzle ball's S, the same seen
from either side, so all twelve pentagons are one shape and all twenty
hexagons another, and any pentagon goes in any pentagon's place. Each
drops in along its own radius: the walls lean back 8.7 degrees at
the least on a pentagon and 12.4 on a hexagon.

| | pentagon | hexagon |
|---|---|---|
| how many | 12 | 20 |
| wood | black walnut | hard maple |
| the wood's outline | 63 mm across, 44 at the waist, 24 cm2 | 81 mm across, 60 at the waist, 40 cm2 |
| shell at the middle | 20.0 mm | 22.3 mm |
| epoxy | 22 cm3 | 39 cm3 |
| weight | 41 g | 73 g |

- **The wood** is five eighths stock (15.9 mm, or three quarter
  planed down), routed to `out/wood_pentagon.dxf` and
  `out/wood_hexagon.dxf` with a quarter inch flush-trim bit: one
  template for each kind. At its inner face it is 1.5 mm inside
  the piece's wall.
- **The black line.** At the ball's surface the epoxy is 3.1 to
  4.8 mm wide on each side of a seam, so 6 to 10 mm from wood to
  wood. It is wider than the 1.5 mm at depth because the walls lean
  out and the wood's sides are square. To make it narrower the wood's
  edge would be bevelled to follow the wall (a bevel-trim bit of about
  20 degrees); that is not drawn.
- **Casting** is the wood and epoxy ball's: each master
  (`out/master_pentagon.stl`, `out/master_hexagon.stl`) has a boss of
  the wood's outline, 0.15 mm smaller all round and 2 mm over the top
  of the ball, that leaves a socket in the silicone; the block is
  pushed in, the epoxy poured over its back in one go, and the wood
  shaped down to the sphere afterwards. That example's README has the
  pictures of the steps and what only a casting will tell.

## The whole ball

The ball is 2.8 kg: the pieces, a magnet in each, and a
786 g core. It takes 1037 ml of epoxy, before what is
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
- `out/master_*.stl`, `out/mold_*_ring.stl`, `_floor.stl`, `_cap.stl`:
  what to print, for each kind.
- `out/wood_*.dxf`: the two outlines, for the templates.
- `out/*_body.stl`, `*_wood.stl`: the bodies, for the render.
- `crates/ok-render/tests/puzzle_ball_soccer_wood.rs` checks the
  numbers.
