# Puzzle ball to cast: twelve alike, one mould, an earth in dots

The puzzle ball for cement instead of wood. Twelve identical pieces
make a hollow ball the size of a softball; each is cast in one
silicone mould taken from one printed master, with dots of colour
dabbed into the mould through printed stencils first, so the colour is
in the casting's skin. The first picture to try is a cartoon earth:
green dots for land, blue for sea. Nothing has been made; every number
here is a choice or a guess.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-ball-cast/build.py       # the document, the STLs, pictures, numbers
    cargo test -p ok-render --test puzzle_ball_cast  # what CI runs

![the dots on the ball](out/earth.svg)

![one piece out](out/one_out.png)

## The piece

It is [`examples/puzzle-ball`](../puzzle-ball)'s wedge, with nothing
inside the ball: a flat pentagon inside, the sphere outside, 20 mm
between at the middle, walls on rays through the ball's centre.

Every edge has a round knob on its first half and the same shape as a
dent on its second, so all twelve are one shape, which fits any place
any of five ways round, and one mould makes them all. It is the dots
that say where a piece goes.

The knob is not a half circle. A piece goes in along its own radius,
like a cork, so every wall has to lean back from that radius, and a
knob's side that stands square to the edge does not: a half circle
8.5 wide would lock the pieces out of each other. This one is 8.5 wide
and 2.9 high at the flat face (12.3 by 4.2 at the surface), its sides
47° from the edge at their steepest, and every wall then leans back
8.6° at least. `KNOB_H` is the number to raise for a rounder knob; the
script refuses one that leaves less than 8°.

![the piece](out/piece.png)

In the middle of each wall, between knob and dent, is a seat for a
6 x 3 disc, square to the wall. The seat is in the master, so every
casting has it. In each of the thirty seams one piece gets a magnet
and the other a steel disc, glued in: put the ball together dry and
do one seam at a time, and there is nothing to keep track of and no
polarity to get wrong. In the model the piece with the lower number
has the magnet. The wedges cannot fall inward; the discs are all that
keeps a piece from falling out.

## The mould

Print `piece.stl` once, `mold_ring.stl` and `mold_floor.stl`. Stand
the master on its flat face in the middle of the floor (a dab of glue
or double-sided tape), set the ring in the floor's lip, seal round the
lip, and pour 124 ml of silicone: 10 mm round the piece's widest and
10 over its top.

![the mould, cut through](out/mold_section.png)

Turned over and the floor taken off, the mould's opening is the flat
face and the dome is its bottom. The opening is smaller than the
bottom: the piece is 60 across at the dome and 45 at the flat face.
So the silicone is slit down one side to let a casting out, and the
ring is what the question about a hard shell comes to: for a mould
this small and this thick, the ring it was poured in is the shell.
Push the silicone out of the ring to open the slit, push it back in
to close it; in the ring it cannot bulge or gape when the cement goes
in. A soft silicone (Shore 20 to 30) opens most easily.

## The dots

`out/stencils.zip` has two stencils a piece, `stencil_03_land.stl` and
`stencil_03_sea.stl` and so on (pieces 5 and 12 are all sea and have
one). A stencil is a cap 1.2 thick with the ball's own curve, 0.4
inside the piece's outline, with a 2.4 mm hole straight down at each
dot and a bite out of one corner. It lies in the bottom of the mould,
dome down, and both of a piece's stencils go in with the bite at the
same corner: mark that corner of the mould.

The dots are 1934 points spread evenly over the whole ball on a
spiral, 4.2 mm apart, which is 5° of the earth. The 1523 that fall
well inside a stencil are kept (447 land, 1076 sea); the rest are
within 2.2 mm of a seam and left out, so the seams show as bands with
no dots. North is the middle of piece 1 and Antarctica is piece 10.
The map is Natural Earth's 1:110m land, a letter to every 5°, in the
script as text: change the letters, or `COLOURS` and the two names, to
paint something else.

![the land stencil of piece 3](out/stencil_land.png)

A stencil is as wide as the dome and the mould's opening is not, so it
goes in with the mould out of its ring and opened at the slit, or it
is printed in something that bends.

## How far dots could go

`halftone.py` is a proof of the idea for one piece, not stencils to
print: a picture turned into screens of dots, and the piece drawn as
it would look, close up and from across a room.

A stencil here is a whole lattice of holes 1.8 mm apart, each hole as
big as the picture wants that pigment at that place, from 0.5 mm up
to a hole that leaves 0.5 of stencil before the next. One such stencil
cannot cover the face. So a pigment has three, each moved a third of
the way across the lattice from the last: their dots are then 1.04 mm
apart, and at full size, 1.2 mm, they overlap and close up into solid
colour and unbroken lines. Each pigment's three are moved off the
other pigments' too, and where dots of two pigments lap, the one
dabbed first shows: it is the one against the mould.

    python3 examples/puzzle-ball-cast/halftone.py        # out/halftone.png, out/halftone.json
    python3 examples/puzzle-ball-cast/halftone.py map    # out/halftone_map.png, out/halftone_map.json

### A printer's test picture

![a test picture in dots, four ways](out/halftone.png)

| way | stencils | holes | of the face covered |
|-----|----------|-------|---------------------|
| cyan, magenta, yellow, black; one stencil each | 4 | 1248 | 77% |
| the same four; three each | 12 | 3629 | 90% |
| those and red, green, blue; three each | 21 | 3782 | 89% |
| the seven; three each, lattice 1.5 | 21 | 5300 | 90% |

- One stencil a pigment is pale whatever is done: its dots cannot
  touch, and the fill shows through everywhere.
- Three a pigment is where it turns into a picture: solid patches,
  an even wheel, the ball round and shaded.
- Four pigments still do not give a printer's colours. A printer lays
  one clear ink over another; these dots are opaque and sit side by
  side, and the eye averages them. Cyan beside yellow is a greyish
  green and nothing is a strong red, green or blue. A pigment of each
  of those fixes it, at three more stencils each: the ball is orange
  with seven pigments and pink with four.

### An old map on parchment

Piece 3 (north-east Africa, Arabia, the Mediterranean) with a stamp's
palette in place of a printer's: the fill itself tinted to parchment,
so that parchment costs no dots at all, and four pigments that are the
map's own colours: sepia for the coast and the lines, ochre for land,
a faded green for sea, rust for the tropic. The coast is Natural
Earth's at one degree (`land_1deg.txt`), 0.85 mm on this ball.

![an old map in dots and in flat colour, four ways](out/halftone_map.png)

| way | stencils | holes | of the face covered |
|-----|----------|-------|---------------------|
| sepia alone; three stencils | 3 | 2067 | 71% |
| sepia, rust and sea flat; holes as large as each area allows | 17 | 785 | 31% |
| sepia, rust, sea, ochre; three each | 12 | 2593 | 80% |
| the same four; three each, lattice 1.5 | 12 | 3681 | 83% |

- With three stencils a pigment the coast is one unbroken line, the
  sea is solid, and the lines of latitude and the tropic can be
  followed: it reads as the map close up as well as from across a
  room.
- Flat colour is the other way to spend a stencil: no screen, each
  place one pigment or none, and each pigment's places covered with
  round holes as large as they allow, up to 8 mm, the gaps between
  them with smaller. It is the cleanest picture of the five, with no
  ochre (the land is the parchment) and without the faint lines. It
  takes a third of the holes, 785: 426 for the coast, 262 for the sea,
  97 for the tropic. But only 40 of them are 2 mm or more and 644 are
  under 1 mm. The big holes fill the open sea at once; a coast under a millimetre
  wide and the fringe of sea beside it are small holes however it is
  done. And round holes that fill an area must lap, so they cannot
  share a stencil: 6 stencils for sepia, 4 for rust, 7 for sea.
- What that says is that a round hole is the wrong opening for flat
  colour. One stencil a pigment with the area itself cut out (the sea
  as one opening, the coast as a slot with a bridge every few
  millimetres) is three stencils and three swipes of paste, and is
  the thing to draw next.
- Sepia alone on three stencils is an engraving, and the cheapest
  thing here that is worth making.
- The finer lattice gains a little and asks for holes of 0.5 to 1.0,
  which is a resin printer's or a laser's work; 1.8 is a filament
  printer's.

All of it hangs on what the script assumes: a dot that is opaque, as
big as its hole and where the hole is, and of two that overlap the
first dabbed on top. Twelve stencils have to go into the mould one
after another to within a fraction of a millimetre for the offsets to
mean anything; the stencil's fit in the mould is what to prove first.

## Patches instead of pictures

Detail from dots is shelved. What the mould can do without it: ridges
in its floor (grooves in the printed piece, so ridges in the silicone
and grooves again in the cement) that fence the face into cells, each
cell pressed full of one pigment. The ridges run out to the seam and
meet the neighbour's there, and a plan says which pigment goes in
which cell of which piece, so a patch of colour begun on one piece
carries on across the next.

    python3 examples/puzzle-ball-cast/patches.py    # out/patches.png, out/patches_plan.png, out/patches.json

![the ball in patches, from three sides](out/patches.png)

![the plan: each piece's cells and their pigments](out/patches_plan.png)

- One mould still makes all twelve. The cells are the nearest-point
  cells of 180 points on the ball: three points carried round by the
  sixty turns that take the dodecahedron onto itself. Every piece is
  fenced alike, whichever of its five ways round it goes in, and a
  ridge that reaches a seam always finds its other half.
- The colours are what differ. A slow wandering value over the whole
  ball is cut into five bands, one a pigment, and a cell takes the
  band its middle falls in: 180 cells run together into 44 patches.
- A piece has 20 regions to fill, of 61 to 110 mm2 between ridges
  2 mm wide (the three points were chosen, out of 300 tries, to leave
  no slivers at the seam): 240 fillings for the ball, against tens of
  thousands of dots. The first try was four points and 1 mm ridges,
  25 regions of 57 to 92 mm2, which looked too small to fill; the
  second two points, 15 regions of 103 to 121, which the owner found
  too regular beside the first. Four points with 2 mm ridges leave
  regions of 44 mm2. One point, 10 regions a piece, is all long
  spokes from the corners and no longer looks grown.
- The plan shows each piece as its mould is seen looking in, which is
  the mirror of the piece from outside, with the regions numbered the
  same on every piece.
- The pieces now go together one way only, each in its own place and
  the right way round: the colours are the puzzle.

What the script does not know is whether pigment stays where it is
put. The mould's floor is a dome, 10 mm lower in the middle than at a
corner and sloping near 40 degrees at the edge, so anything thin
enough to pour runs over a ridge toward the middle: this wants a
paste, pressed or brushed in, and that is the first thing to try in a
mould. The grooves it leaves in the cement can stay as shadow lines
or be grouted dark; or a dark layer poured over the colour shows in
them with no grout at all, which is the plan. The grooves are cut
into the piece, with a steel core, a base and a cap for the mould, in
[`../puzzle-ball-patches`](../puzzle-ball-patches).

What has to be tried in cement before any of it is worth cutting
(whether the layers bond, whether a filled cell runs, whether a
retarder is wanted) is in [TEST-PLAN.md](TEST-PLAN.md).

## Measure these first

| what | in the model | how to check |
|------|--------------|--------------|
| the gap between pieces | each outline drawn in 0.15: 0.3 between neighbours at the flat face, 0.5 at the surface | cast three and seal them; they should drop in and lift out. Print, silicone, cement and sealer all move this |
| the knob | 8.5 wide, 2.9 high at the flat face; walls lean back 8.6° at least | if cast pieces bind going in, lower `KNOB_H`; if the knob looks too flat, raise it until the script refuses |
| the seat | 6.2 across, 3.3 deep for a 6 x 3 disc | the disc's face must be below the wall with glue under it; the faces are 0.6 apart in the model |
| whether the discs hold | one magnet to one steel disc across 0.6 mm, five seams a piece, a piece 59 g | hang one cast piece from the underside of two others before gluing all sixty |
| dot and hole | 2.4 mm holes 4.2 apart | on a flat tile of silicone first: what the colour does when it is dabbed through a hole and when the cement is poured over it |
| the mould's wall | 10 mm of silicone, 124 ml | whether it opens at the slit far enough to let a casting out without tearing |

Things to find out on the flat tile before the dome: silicone sheds
water, so pigment in water alone will bead and may run to the lowest
point of a domed mould; it may need to dry to a film before the pour,
or want a little cement in it after all. And the fill is grey, so
green and blue will sit on grey between the dots unless the fill is
white.

## What it is

| part | size | what it does |
|------|------|--------------|
| piece, 12 alike | 60 across, 20 thick, 28.0 cm³, 59 g cast | a wedge from its flat face to the sphere, a knob and a dent on each edge, a seat in each wall |
| magnet, 30 | 6 x 3 neodymium disc | in one side of every seam |
| steel disc, 30 | 6 x 3 | in the other |
| mould ring | 80.5 inside, 30 high, 2 wall | what the silicone is poured in, and its shell after |
| mould floor | 93 across, a lip 3 high | holds the master and the ring while the silicone sets |
| stencil, 22 | a cap 1.2 thick, up to 127 holes | one colour's dots for one piece |

The ball is 705 g of cement.

## The model

- `piece`: the wedge lofted from the outline on the flat face to the
  same outline above the ball, the sphere, and five seats cut with a
  cylinder each.
- `magnet and steel`: a magnet and a steel disc in each of the piece's
  five seats, to place with it.
- `mould`: the ring and the floor, each a profile turned about the
  piece's axis.
- `ball`, `one out`: the twelve and their sixty discs; piece 1 and its
  discs 30 mm out. `print piece`, `pouring the mould`, `print mould
  ring`, `print mould floor`.
- `stencil 1 land` to `stencil 12 sea`: the cap and its holes.
- Outputs in `out/`: `puzzle_ball_cast.okpart`, `piece.stl`,
  `mold_ring.stl`, `mold_floor.stl`, `stencils.zip` (every stencil;
  only piece 3's two are committed loose, the rest are written beside
  them by the script and ignored by git), `earth.svg`, the pictures and
  `puzzle_ball_cast.json`.
- The test checks the piece as one closed body from the flat face to
  the sphere with every wall leaning back 8° and more, itself after a
  fifth of a turn; the twelve in the ball sharing nothing; in each of
  the thirty seams a magnet and a steel disc face to face, square to
  one line, clear of both pieces and each in its own; the ring round
  the master with the silicone the script wrote; and every stencil one
  thin cap under the sphere, inside the piece's outline, with its
  dots.

## Not in it yet

- No texture on the dome. It is to be different on every piece, which
  one mould cannot give: twelve masters, or one mould with a textured
  insert in its bottom that changes.
- No rounding of the seam's edge at the surface; cement chips at a
  sharp edge. Sand the master's edge before the silicone.
- The stencils' holes go straight down, not square to the dome, so
  near the rim they are 2.4 by 3 on the surface.
- Whether a cast knob 2.9 mm high survives handling, and all of the
  table above.
