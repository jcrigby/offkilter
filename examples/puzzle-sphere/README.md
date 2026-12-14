# Jigsaw puzzle on a sphere

A hollow ball of 120 interlocking shell pieces with ordinary jigsaw
knobs, after a puzzle ball the owner photographed: not a polyhedron's
faces, but a flat jigsaw's grid wrapped round the equator and thinned
out toward the poles. One 72 degree sector, equator to pole, is
designed once and used ten times, five round each hemisphere, so the
120 pieces are 12 shapes, ten of each.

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
| 1 and 2 | 0 to 28 | 2, each four cells joined | 37.4 x 29.3 |
| 3 | 28 to 42 | 4 | 15.4 x 14.7 |
| 4 | 42 to 56 | 3 | 16.5 x 14.7 |
| 5 | 56 to 72 | 2 | 16.5 x 16.8 |
| 6 | 72 to 90 | 1 | a triangle 23.3 at its foot, 18.8 up to the pole |

The grid underneath has rows of 4, 4, 4, 3, 2 and 1 cells, and the
knobs are placed on it as on a puzzle of 18 pieces a sector. After
the first sector printed (14 December 2026) the owner wanted larger
pieces, so the bottom two rows' eight cells are joined into two
pieces of four (`JOINS`): 01, 02, 11 and 12 of the old numbering are
now piece 01, and 03, 04, 13 and 14 are 02. A joined piece keeps every
knob and socket on its outside where the cells had them, two to an
edge, and loses the ones between its cells, so the rows above are the
same pieces as the ones already printed and fit the new ones.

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
gap, filled with facets no longer than 4 mm, at the outer radius, a
flat back, and a radial wall between. Radial walls mean a piece goes
in from outside and is wider outside than in, so it cannot fall
through.

The back is flat so a piece prints lying on it with no supports (the
print queue's slicer has none). It touches the inner sphere at the
outline's lowest point and is inside it everywhere else, so a piece
is the wall's 2.5 mm thick at that point and 3.8 to 4.1 mm in the
middle; a joined piece, spanning 36 by 28 degrees, is 7.6 mm in the
middle, and the flat backs make the ball 1.8 times the shell's
plastic where the 18 small pieces made it 1.4. A piece is in its own
cone from the ball's centre, so the extra takes nothing from a
neighbour; the inside of the ball is faceted instead of round, which
nobody sees. Lying on its back, a piece's wall leans out at most 14
degrees, 24 for a joined piece; the script refuses one past 40, the
slicer stopping at 45. If the joined pieces are too heavy, a back
following the inner sphere would want supports; flat is tried first.

## Measure these first

The fit plates and one sector have been printed; the gap is settled
from them. The other numbers below are guesses that a test print
should check, and all are constants at the top of
`build.py`.

| what | in the model | how to check |
|------|--------------|--------------|
| `GAP`, between neighbours | 0.05 mm, chosen from the fit plates | settled; see below |
| `WALL`, the shell | 2.5 mm | the owner's piece, with calipers |
| `DIAMETER` | 120 mm | the owner's ball, round its equator with a tape, over pi |
| `HEAD_R`, `NECK`, `WAIST` | 2.3, 1.3, 1.0 mm | the owner's piece: head and neck across, with calipers |
| `ROWS`, `LATS` | 4, 4, 4, 3, 2, 1 | count the owner's ball from equator to pole along one sector's side, and round the equator over five |

The owner's ball has more and smaller pieces than this one (the
photographs show about a dozen across the visible equator where this
has ten); `ROWS` and `LATS` take any row counts, and the knob search
and the thinness check then say whether the knobs still fit.

## Printing

Every printed piece has a two-digit number engraved in its top: the
row counted from 0 at the equator, then the piece counted from 1.

| row | pieces |
|-----|--------|
| 0 | 01 02, each the bottom two rows' cells joined |
| 2 | 21 22 23 24 |
| 3 | 31 32 33 |
| 4 | 41 42 |
| 5 | 51, the pole piece |

The number sits within 7 mm of the piece's crown, where the dome is
nearly flat, upright (its top toward the pole) unless a quarter turn
gave it more room. It is cut from a flat plane 0.6 mm under the dome
at the label's lowest corner, so every groove is at least 0.6 deep
and up to 1 mm toward the crown. The pixels are 0.65 mm, a character
2 x 3.3 mm. The wood goes over the top later, covering the numbers.
Row 1 has no pieces of its own now; the numbers above it are those of
the first sector printed, so its pieces 21 to 51 still go with the
new 01 and 02.

The fit plates: `out/fit_0.stl`, `out/fit_0.05.stl` and
`out/fit_0.1.stl`, pieces 01, 02, 11 and 12 (which meet each other on
four edges; the cells, before they were joined) at gaps of 0, 0.05
and 0.1 mm (`GAPS`), one plate a gap
so the sets cannot be mixed up. Printed on 13 December 2026 in PLA on
the P1S: 0.1 went together a bit loose; 0.05 went together snug at
three joints of four, 01 to 02 a little less tight (held flat on the
table; it is the joint whose pieces' middles are furthest apart on
the ball, 18 degrees, so the flat table opens it most); 0 was not
printed, the owner judging it would make the others too tight. `GAP`
is 0.05. (A first ladder of 0.1, 0.2 and 0.3 stopped at its first
plate.)

![a fit plate](out/fit_plate.png)

`out/sector_plate.stl` is one sector, 12 pieces on their backs in
two rows 4 mm apart (221 x 67 mm, 7.6 tall). The first sector, of 18
small pieces, printed on 14 December 2026 and went together. Two
copies test the seams one sector does not have: put them side by
side for the sector's side, or one turned over under the other for
the equator. Ten make the ball, 241 g of PLA. `out/pieces/` has each
piece alone, for a piece per colour.

![one sector on its backs](out/plate_side.png)

Not designed yet: anything inside to build the ball on. The owner's
ball holds itself up as it is assembled; a printed one with a looser
fit may want a ring or a stand for the first rows.

## What the test checks

`crates/ok-render/tests/puzzle_sphere.rs`: the 12 pieces regenerate
as closed solids with every corner on one of the shell's two spheres
and inside the sector by no more than a knob's reach; ten sectors
are more than the shell by the flat backs, less than twice; ten pairs
of neighbours, the two joined pieces, across a row, between rows, at
each T junction, at the pole, across the sector's side and across the
equator, have nothing in common; the assembly is 120 instances, 60 a
hemisphere, no two in one
place, 120 mm across each way; the plate's pieces lie on their whole
backs without touching, no wall leaning past 40 degrees; the fit
plate's four pieces are smaller at each wider gap; and each STL holds
the volume of its plate's bodies.
