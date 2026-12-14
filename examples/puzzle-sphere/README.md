# Jigsaw puzzle on a sphere

A hollow ball of 90 interlocking shell pieces with ordinary jigsaw
knobs, after a puzzle ball the owner photographed: not a polyhedron's
faces, but a flat jigsaw's grid wrapped round the equator and thinned
out toward the poles. One 72 degree sector, equator to pole, is
designed once and used ten times, five round each hemisphere, so the
90 pieces are 9 shapes, ten of each.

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
| 1 | 0 to 20 | 3 | 24.8 x 20.9 |
| 2 | 20 to 40 | 3 | 21.8 x 20.9 |
| 3 | 40 to 62 | 2 | 23.7 x 23.0 |
| 4 | 62 to 90 | 1 | a triangle 35.4 at its foot, 29.3 up to the pole |

The first sector printed (14 December 2026) had rows of 4, 4, 4, 3, 2
and 1, pieces about 18 x 15 mm. It went together, and the owner
wanted pieces about 1.5 times the size on the same 120 mm ball, so
the sector is half as many pieces, each about 1.5 times as wide and
as tall, and the knobs are 1.5 times theirs too.

Where three pieces meet two, the corners make T junctions and the
knobs sit off the middle of a piece; the edges too short for a knob
(under 12 mm, beside a T) have none. Five triangles meet at each
pole.

The sector's east side is its west side turned 72 degrees, so the
five fit each other. The southern hemisphere is the northern one
turned over (half a turn about the x axis), which sends longitude and
latitude to their negatives, so the equator's piece 1 meets the turned
copy's piece 3 and their knobs point opposite ways. With three to a
sector the middle piece meets its own turned copy, and no one knob
can point both ways: that edge has two, a third of the way along
pointing north and two thirds pointing south, an S that a half turn
about its middle leaves as it was. (Four to a sector, as first, paired
off with nothing left over.)

Every knob is the same size: a round head of 3.45 mm radius on a neck
3.9 wide at its waist, with a 1.5 mm hollow either side, every curve
tangent to the next. Which way each knob points starts from the
jigsaw's alternation; the script then turns knobs round, any but the
equator's, until no two sockets nearly meet (five turned, as it
stands: the S edge's sockets sit near the middle piece's sides), and
prints the thinnest place of each piece, 2.2 mm at the least.

Each piece is a mesh: its outline on the sphere, moved in by half the
gap, filled with facets no longer than 4 mm, at the outer radius, a
flat back, and a radial wall between. Radial walls mean a piece goes
in from outside and is wider outside than in, so it cannot fall
through.

The back is flat so a piece prints lying on it with no supports (the
print queue's slicer has none). It touches the inner sphere at the
outline's lowest point and is inside it everywhere else, so a piece
is the wall's 2.5 mm thick at that point and 5.1 to 6.0 mm in the
middle (the first print's smaller pieces were 3.8 to 4.3), which
makes the ball 1.8 times the shell's plastic. A piece is in its own cone from the ball's centre, so the
extra takes nothing from a neighbour; the inside of the ball is
faceted instead of round, which nobody sees. Lying on its back, a
piece's wall leans out at most 20 degrees; the script refuses one
past 40, the slicer stopping at 45.

## Measure these first

The fit plates and the first, smaller sector have been printed; the
gap is settled from them. The other numbers below are guesses that a
test print should check, and all are constants at the top of
`build.py`.

| what | in the model | how to check |
|------|--------------|--------------|
| `GAP`, between neighbours | 0.05 mm, chosen from the fit plates | settled; see below |
| `WALL`, the shell | 2.5 mm | the owner's piece, with calipers |
| `DIAMETER` | 120 mm | the owner's ball, round its equator with a tape, over pi |
| `HEAD_R`, `NECK`, `WAIST` | 3.45, 1.95, 1.5 mm | 1.5 times the owner's piece, with the pieces |
| `ROWS`, `LATS` | 3, 3, 2, 1 | the owner's choice of piece size; any counts work, an odd one at the equator taking an S edge |

`ROWS` and `LATS` take any row counts, and the knob search and the
thinness check then say whether the knobs still fit.

## Printing

Every printed piece has a two-digit number engraved in its top: the
row counted from 0 at the equator, then the piece counted from 1.

| row | pieces |
|-----|--------|
| 0 | 01 02 03 |
| 1 | 11 12 13 |
| 2 | 21 22 |
| 3 | 31, the pole piece |

The number sits within 7 mm of the piece's crown, where the dome is
nearly flat, upright (its top toward the pole) unless a quarter turn
gave it more room. It is cut from a flat plane 0.6 mm under the dome
at the label's lowest corner, so every groove is at least 0.6 deep
and up to 1 mm toward the crown. The pixels are 0.65 mm, a character
2 x 3.3 mm. The wood goes over the top later, covering the numbers.

The fit plates: `out/fit_0.stl`, `out/fit_0.05.stl` and
`out/fit_0.1.stl`, pieces 01, 02, 11 and 12 (now drawn at the new
size; the results below were the first, smaller pieces) (which meet each other on
four edges) at gaps of 0, 0.05 and 0.1 mm (`GAPS`), one plate a gap
so the sets cannot be mixed up. Printed on 13 December 2026 in PLA on
the P1S: 0.1 went together a bit loose; 0.05 went together snug at
three joints of four, 01 to 02 a little less tight (held flat on the
table; it is the joint whose pieces' middles are furthest apart on
the ball, 18 degrees, so the flat table opens it most); 0 was not
printed, the owner judging it would make the others too tight. `GAP`
is 0.05. (A first ladder of 0.1, 0.2 and 0.3 stopped at its first
plate.)

![a fit plate](out/fit_plate.png)

`out/sector_plate.stl` is one sector, 9 pieces on their backs in two
rows 4 mm apart. Two of them test the seams the
first sector does not have: put them side by side for the sector's
side, or one turned over under the other for the equator. Ten make
the ball, 238 g of PLA. `out/pieces/` has each piece alone, for a
piece per colour.

![one sector on its backs](out/plate_side.png)

Not designed yet: anything inside to build the ball on. The owner's
ball holds itself up as it is assembled; a printed one with a looser
fit may want a ring or a stand for the first rows.

## What the test checks

`crates/ok-render/tests/puzzle_sphere.rs`: the 9 pieces regenerate
as closed solids with every corner on one of the shell's two spheres
and inside the sector by no more than a knob's reach; ten sectors
are more than the shell by the flat backs, less than twice; eight pairs
of neighbours, across a row, between rows, at the T junctions, at the
pole, across the sector's side and across the equator (the S edge
with its own turned copy among them), have nothing in common; the
assembly is 90 instances, 45 a hemisphere, no two in one
place, 120 mm across each way; the plate's pieces lie on their whole
backs without touching, no wall leaning past 40 degrees; the fit
plate's four pieces are smaller at each wider gap; and each STL holds
the volume of its plate's bodies.
