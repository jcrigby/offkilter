# Puzzle ball in wood and epoxy

The patches ball (`../puzzle-ball-patches`, 4.5 inches, a steel core,
a magnet a piece) with the cement and its pigments swapped for epoxy
and wood: one curvy block of wood in each of the twelve pieces, the
rest of the piece tinted epoxy, cast in one pour and the wood shaped
down to the ball afterwards. Nothing here has been made.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-epoxy/build.py

![the ball rendered in four woods](out/render.png)

That picture is `render.py` (Blender's `bpy`, not needed by the
build): a guess at polished resin and oiled wood, not a photograph.

![the ball on its base](out/ball.png)

![one piece lifted off the core](out/one_out.png)

## The piece

![the finished piece from above](out/piece_top.png)

![the finished piece cut through its middle](out/piece_section.png)

- **Curvy sides.** The seams are the first puzzle ball's S on every
  edge (`../puzzle-ball`), not the cast ball's knob. Every wall still
  leans back, 18.8 degrees at the least, so a piece drops in
  along its own radius and comes out of a one-part mould.
- **The wood follows the curves, inside them.** Its outline is the
  piece's own S-curve outline drawn in 2.5 mm at the block's inner
  face, so it touches nothing but its socket and every wall and every
  S is solid epoxy. It is 59 mm across at the most and 40 at
  the waist, 20.5 cm2, cut from five eighths stock (15.9 mm, or
  three quarter planed down). At the ball's surface the band of epoxy
  round it is wider, about 5 mm, because the walls lean out.
- **One template routs all twelve.** `out/wood.dxf` is the outline at
  1:1, for a template and a quarter inch flush-trim bit (6.35 mm): the
  outline is smoothed until its tightest hollow is 3.9 mm in
  radius, a little more than the bit's 3.2. The outline has no
  mirror symmetry, so the block goes in one way up.
- **Tinted epoxy for the rest**: 18.7 cm3 a piece, with the
  magnet's seat in the flat face as on the patches ball.

A piece is 35 g; the ball with its core and magnets 592 g,
about half the cement one. Twelve pieces take 224 ml of epoxy,
before what is lost in the cups.

## Casting: a socket, one pour

The printed master (`out/master.stl`) is the piece's whole shape
with a boss of the wood's outline on its dome, 0.15 mm smaller than
the wood all round and standing 2 mm over the top of the ball.
Silicone poured over it in the patches ball's ring comes out with a
socket in its floor.

![the mould alone, cut in half](out/step_1.png)

![the wood pushed into its socket](out/step_2.png)

![the epoxy poured](out/step_3.png)

1. The mould, its opening up. The socket is 5.7 mm deep where the
   wood's edge is nearest the middle and 10.5 where it is farthest.
2. The block pushed in to the socket's floor. The silicone, a little
   small for it, grips its edges and seals them. 10.2 mm of the
   block's edge is left standing in the cavity at the nearest, 5.4
   at the farthest, and its whole back.
3. Epoxy to the brim, over the block's back; the cap goes on (it
   leaves the magnet's seat and the piece's number).

Out of the mould the wood stands proud of the ball, flat-ended:
2 mm at its middle, up to 10.5 at its edge.

What only a casting will tell: whether the squeeze alone holds a
block that wants to float (the wood is lighter than the epoxy; a
tighter `SOCKET_FIT` or a deeper `PROUD` are the two knobs), whether
epoxy creeps down the socket's wall along the grain, and whether
unsealed wood bleeds air into the pour (a sealing coat on the back
and edges first is the usual cure).

## Shaping, as an idea

The wood comes down to the sphere by sanding, or by turning the
whole ball on a spindle under a router on a sled, as spheres are
routed. Nothing is drawn for that yet. What it would need:

- **A shaping core** in place of the steel one: magnets will not
  hold a piece against a cutter, so each piece wants a mechanical
  hold from inside (a screw into a cast-in insert, or the magnet's
  seat used as a dowel hole with turner's tape on the flat face).
- **Somewhere for the spindle to leave the ball.** Through two
  opposite faces it takes the place of two pieces, which are then
  shaped in a second setup on another axis; through two opposite
  corners it clips three pieces each end.
- **An allowance.** A cutter set to the ball's exact size only
  touches the wood. To true the epoxy as well, the master would be
  printed a little over size.

## Four woods

Hard maple, cherry, walnut and padauk, three pieces of each, given
out so that no two pieces that share a seam share a wood (four is
the fewest a dodecahedron allows). `out/puzzle_ball_epoxy.json` lists
which piece gets which; any four boards will do.

## Files

- `out/puzzle_ball_epoxy.okpart`: the document (piece, magnet, core,
  base, mould, number plugs, master, the block as cast, the
  silicone; the ball on its base, one piece out, the master on the
  plate, the three steps).
- `out/master.stl`, `mold_ring.stl`, `mold_floor.stl`, `mold_cap.stl`,
  `number_plugs.stl`: what to print.
- `out/wood.dxf`: the wood's outline, for the template. `out/core_flat.dxf`, `.svg`: the
  steel core's flat pattern, the patches ball's.
- `out/piece_body.stl`, `piece_wood.stl`: the two bodies, for the
  render.
- `crates/ok-render/tests/puzzle_ball_epoxy.rs` checks the numbers.
