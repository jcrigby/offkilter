# Jigsaw puzzle on a sphere

A hollow ball of 180 interlocking shell pieces with ordinary jigsaw
knobs, after a puzzle ball the owner photographed: not a polyhedron's
faces, but a flat jigsaw's grid wrapped round the equator and thinned
out toward the poles. One 72 degree sector, equator to pole, is
designed once and used ten times, five round each hemisphere, so the
180 pieces are 18 shapes, ten of each.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-sphere/build.py       # the document, the STLs, pictures and numbers
    cargo test -p ok-render --test puzzle_sphere  # what CI runs

![the ball](out/sphere.svg)

![from over the pole](out/pole.svg)

The colours are the drawing's, a hue to a longitude and a shade to a
latitude, one colour to a piece: what a ball printed piece by piece
from a shelf of filaments would look like. The model itself has no
colours.

## How the sector is laid out

| row | latitude | pieces | a piece, across x up (mm) |
|-----|----------|--------|---------------------------|
| 1 | 0 to 14 | 4 | 18.7 x 14.7 |
| 2 | 14 to 28 | 4 | 17.6 x 14.7 |
| 3 | 28 to 42 | 4 | 15.4 x 14.7 |
| 4 | 42 to 56 | 3 | 16.5 x 14.7 |
| 5 | 56 to 72 | 2 | 16.5 x 16.8 |
| 6 | 72 to 90 | 1 | a triangle 23.3 at its foot, 18.8 up to the pole |

The rows of four are a plain jigsaw: every piece has knobs on two
opposite sides and sockets on the other two, turn about, as on the
piece the owner took out of the ball. Where four pieces meet three,
and three meet two, the corners make T junctions and the knobs sit
off the middle of a piece; the edges too short for a knob (under
8 mm, beside a T) have none. Five triangles meet at each pole.

The sector's east side is its west side turned 72 degrees, so the
five fit each other. The southern hemisphere is the northern one
turned over (half a turn about the x axis), which sends longitude and
latitude to their negatives: the equator's knobs alternate north and
south so that the turned copy meets them knob to socket.

Every knob is the same size: a round head of 2.3 mm radius on a neck
2.6 wide at its waist, with a 1 mm hollow either side, every curve
tangent to the next. Which way each knob points starts from the
jigsaw's alternation; in the three rows nearest the pole the script
then turns knobs round until no two sockets nearly meet (three knobs
turned, as it stands), and prints the thinnest place of each piece.

Each piece is a mesh: its outline on the sphere, moved in by half the
gap, filled with facets no longer than 4 mm, at the outer and inner
radius, with a radial wall between. Radial walls mean a piece goes in
from outside and is wider outside than in, so it cannot fall through.

## Measure these first

Nothing here has been printed. Every number below is a guess that a
test print should check, and all are constants at the top of
`build.py`.

| what | in the model | how to check |
|------|--------------|--------------|
| `GAP`, between neighbours | 0.15 mm | print two neighbours from row 1; they should push together by hand and hold |
| `WALL`, the shell | 2.5 mm | the owner's piece, with calipers |
| `DIAMETER` | 120 mm | the owner's ball, round its equator with a tape, over pi |
| `HEAD_R`, `NECK`, `WAIST` | 2.3, 1.3, 1.0 mm | the owner's piece: head and neck across, with calipers |
| `ROWS`, `LATS` | 4, 4, 4, 3, 2, 1 | count the owner's ball from equator to pole along one sector's side, and round the equator over five |

The owner's ball has more and smaller pieces than this one (the
photographs show about a dozen across the visible equator where this
has ten); `ROWS` and `LATS` take any row counts, and the knob search
and the thinness check then say whether the knobs still fit.

## Printing

`out/sector_plate.stl` is one sector, 18 pieces face up on a 6 x 3
grid 32 mm apart (192 x 96 mm); print it ten times, or one colour to
a plate. `out/pieces/` has each piece alone, for a piece per colour.
A piece lies as a shallow dome, its rim on the bed and its crown up
to 2 mm clear of it: that underside is a bridge a slicer may want
supports for, and whether it needs them is the first thing to find
out. 130 g of PLA for the ball.

Not designed yet: anything inside to build the ball on. The owner's
ball holds itself up as it is assembled; a printed one with a looser
fit may want a ring or a stand for the first rows.

## What the test checks

`crates/ok-render/tests/puzzle_sphere.rs`: the 18 pieces regenerate
as closed solids with every corner on one of the shell's two spheres
and inside the sector by no more than a knob's reach; ten sectors
make up the shell's volume less the gap (3.3 % short); eight pairs
of neighbours, across a row, between rows, at each T junction, at the
pole, across the sector's side and across the equator, have nothing in
common; the assembly is 180 instances, 90 a hemisphere, no two in one
place, 120 mm across each way; and the plate's pieces rest on the bed
without touching.
