# Puzzle ball: twelve pieces on a magnet core

A ball the size of a softball whose shell is a jigsaw: a dodecahedron
rounded to a sphere, each of its twelve pentagons a piece with a bump
and a dent on every edge, 20 mm thick, sitting on a twelve-faced core.
A steel pin in each piece's underside goes down a hole in the core to
a magnet. The pieces fit together; the magnets hold them there.
Meant for wood in the end; this model is sized to print first.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball/build.py       # the document, the STLs, pictures, the sheet, numbers
    cargo test -p ok-render --test puzzle_ball  # what CI runs

![one piece out](out/one_out.png)

## Why twelve, and why no necks

The owner's picture was a soccer ball. On a ball 97 mm across with a
20 mm shell, a soccer ball's 32 pieces have edges of 20 mm outside and
11 mm at the core: too small for a tab in wood. A dodecahedron's
twelve have edges of 36 mm outside and 26 at the core, a piece 58 mm
across. The soccer ball's pieces reach that size on a ball of about
175 mm.

A piece is a wedge and goes in along its own radius, like a cork. A
tab with a neck, cut on rays through the ball's centre, would lock
against its neighbour in every direction and no piece could go in. So
every edge is an S with no neck: `out/puzzle_ball.json` has the least
angle any wall leans back from the piece's own axis, 17.8°, and over
zero everywhere is what lets it lift out. The wedge also means the
fit needs no friction: the walls touch nothing until the piece is
home, and are free the moment it lifts.

Twelve pieces share thirty edges, so they cannot all have the same
number of bumps and dents (it would be two and a half each) unless
every edge has one of each. The S is that: a bump on the first half
of the edge and a dent on the second, the same curve after half a
turn about the edge's middle. All twelve pieces are then one shape,
which fits any place, any of five ways round.

The core is a dodecahedron with flat faces, not a ball, so a piece's
underside is flat: it starts as flat stock, prints on its underside
with no supports, and seats on a plane.

## Measure these first

Every number here is a choice or a guess; nothing has been made.

| what | in the model | how to check |
|------|--------------|--------------|
| the gap between pieces | each outline drawn in 0.1 at the core: 0.2 between neighbours there, 0.3 at the surface | print three pieces and the core; they should drop in under the magnet's pull and lift out with a fingernail |
| the S's depth | 3.0 at the core, 4.3 at the surface | by eye and by feel on the print: enough to find the piece's turn, not so much that the tabs' short grain breaks in wood |
| pin | 6 x 14 steel dowel, 8 in the piece, 6 down the core's hole | buy the pins first; set `PIN_D`, `PIN_L` and `PIN_HOLE` (6.1) to what they measure and a glued fit |
| magnet | 6 x 3 neodymium disc at the bottom of a 6.3 hole 9 deep | a piece weighs 20 g in maple; the pin should land on the magnet as the piece seats, not before (`CORE_HOLE_DEPTH`) |
| the ball | R 48.5, a 12 in softball | `R` and `SHELL` scale everything else |

## What it is

| part | size | what it does |
|------|------|--------------|
| piece, 12 alike | 58 across, 20 thick at the middle, 28.3 cm³ | a wedge from the core's face to the sphere, an S on each of five edges, a 6.1 hole 8 deep in the underside |
| core | a dodecahedron 57 across its faces, corners at 35.9 | a flat seat for every piece, a 6.3 hole 9 deep square into the middle of each face |
| pin, 12 | 6 x 14 steel dowel | glued in the piece, stands 6 out of its underside |
| magnet, 12 | 6 x 3 disc | glued at the bottom of each of the core's holes |

![the piece from below](out/piece_under.png)

![section](out/section.png)

Printing: `out/piece.stl` lies on its flat underside, dome up; the
walls lean out 32° from upright at most, so no supports. `out/core.stl`
sits on a face; the hole under it and the five round its lower half
want bridging or drilling out after.

In wood the piece is a two-sided job on three axes: the walls and the
pin's hole with the underside up (the walls open upward that way),
then turned over for the dome.

## The model

- `piece`: the outline on the plane of the core's face (z = 28.5) and
  the same outline, larger, on a plane above the ball, lofted into a
  wedge whose walls lie on rays through the centre; a sphere revolved
  about x intersects it to leave the dome; a hole up from the
  underside. Each edge's S is drawn in the plane touching the sphere
  through the edge's middle, where half a turn about that middle
  carries it onto itself, and thrown onto the face along rays from
  the centre, so the neighbour's wall is the same surface.
- `core`: the dodecahedron as a mesh, then a sketch on each face with
  a point at its origin (the centre's foot on the face, its middle)
  and a hole there.
- `pin and magnet`: both where they sit under the piece as drawn.
- `ball`: the core, and a piece, a pin and a magnet placed on each
  face. `one out`: the same with one piece and its pin 30 mm out
  along its radius.
- `print piece`, `print core`: each as it lies on the bed; the STLs
  come from these.
- Outputs in `out/`: `puzzle_ball.okpart`, `piece.stl`, `core.stl`,
  `ball.png`, `one_out.png`, `section.png`, `piece.png`,
  `piece_top.png`, `piece_under.png`, `core.png`, `piece.pdf` (top,
  front, section, iso at 1:1 on A3) and `puzzle_ball.json`.
- The test checks the piece from the core's face to the sphere and
  nothing beyond it; every wall's plane through the ball's centre and
  leaning back from the piece's axis; the outline the same after a
  fifth of a turn; the pin's hole; in the ball, every piece against
  the core and against each neighbour, and each pin and magnet, by
  the booleans (and that a piece turned a tenth of a turn is caught);
  the twelve filling 97 % of the sphere round the core; the one piece
  out along its own radius; and the STLs on the bed.

## Not in it yet

- Every edge is the same S, so this is a ball that goes together any
  way. A puzzle with one home for each piece wants thirty different
  edges; `outline` takes one curve and would take a list.
- No chamfer where the walls meet the dome; in wood that edge wants
  breaking.
- The soccer ball at 175 mm, once this one has shown what gap and
  what depth of S work.
