# Dome router: the wood faces for the puzzle sphere

The jig that cuts the wood faces for the puzzle sphere's pieces
(`examples/puzzle-sphere`), one blank per piece. Each blank is
concave underneath, to sit on a printed piece's top (radius 60), and
convex on top (61.5, with 1.5 mm of wood). The model is the build: a
plywood frame, a printed turntable on two 608 bearings, printed links
and carriage, and the Colt in a printed clamp. Every part has its
holes, the plywood is in a cut list and the printed parts are on
three print plates.

    cargo build --release -p ok-mcp
    python3 examples/dome-router/build.py        # the document, the STLs, the cut list, the drawings and numbers (17 minutes)
    cargo test -p ok-render --test dome_router   # what CI runs

![cutting the dish](out/concave.png)

(The 3D views, `out/concave.png` and `out/convex.png`, are each set-up
at the end of its swing, 25.5 degrees. The document has a tab for each
set-up at -3, 14 and 25.5 degrees, and one for each print plate.)

## The wood: 1.5 mm

The printed piece carries the strength, and the wood is a veneer on
it. The wood only has to survive being cut and sanded. 1.5 mm leaves
over a millimetre after 0.3 of sanding, and is thick enough not to
chatter under a 1/8 in bit.  Glue the face
onto its piece before trimming it to the outline: the piece then
holds it while it is trimmed. Thinner wood would also work. The cost
of thicker wood is a bigger finished ball: with 1.5 mm it is 123
across.

## How it cuts a sphere

The blank sits on a turntable that spins about a vertical axis. The
router hangs over it on a **parallelogram**: two equal links on each
side, between pivots in the frame's uprights and pins on the router's
carriage. The two pivots in each upright sit side by side, and the
carriage's two pins the same distance apart. Swing the links and the carriage moves
without turning, so **the router stays upright at every angle**.

Every point of the carriage moves on an arc as long as the links,
including the centre of the bit's ball. The centre of that arc is not
a pivot. It is the point midway between the upright's pivots, moved by
the carriage's own offset from the ball (straight down 100 mm here).
Put that point on the turntable's axis, and the ball's centre sweeps
a sphere about it as the table turns.

A ball-nose bit held upright cuts a sphere one ball radius nearer
that centre than its ball's centre runs, or one radius further, on
any slope up to the bit's flank. So:

- **links the face's radius less the ball** cut the **concave** face;
- **links the face's radius plus the ball** cut the **convex** face.

The centre is a virtual point, so for the convex cut it can sit
where no pivot could: 50.5 mm under the pocket's floor.

The other way to do this was a router on a single swinging arm, its
bit pointing at the centre. It tilts the router through the whole
swing. For the concave cut its pivot would sit 60 mm over the blank,
inside the router's own body, so it would need a yoke. The
parallelogram keeps the router upright and puts its pivots wherever
they fit.

## The two set-ups

![changing over](out/changeover.svg)

**Changing over moves the links, not the router.** The router, its
clamp and the carriage are one unit bolted together, the ball always
100 mm under the middle of the carriage's two pivots. Each upright
has two pairs of holes. For the concave cut the links **hang** from
the upper pair (166.5 mm over the pocket's floor) down to the carriage. For the
convex cut they **stand** on the lower pair (49.5 over it) up to
the carriage, a longer set of links. With the links upright the ball
is 8.1 mm over the floor for the dish's bottom and 12.5 for the face's
top. The swing curves the other way for each: the ball runs round the
bottom of a circle for the dish and over the top of one for the dome.

To change over, take the four M8 bolts out of the uprights and the
four out of the carriage, put the other set of links on, and bolt
them back in at the other pair of holes. The router stays clamped.

The swing, for each set-up, the three angles drawn over each other:

![concave](out/concave.svg)
![convex](out/convex.svg)

| | concave (the underside) | convex (the top) |
|---|---|---|
| the face | radius 60, the printed piece's top | radius 61.5, with 1.5 mm of wood |
| the work | the square blank in the pocket | the same blank turned over in the same pocket, its piece glued in the dish |
| the sphere's centre | 66.5 mm over the pocket's floor | 50.5 mm under it |
| the links | 58.41 mm between bearings (60 less the 1.59 ball), hanging | 63.09 (61.5 plus the ball), standing |
| the uprights' holes | 166.5 mm over the floor, 60 apart | 49.5 over the floor, 60 apart |
| the swing | -3 to 25.5 degrees from upright, a pin stopping it at 26 | the same |

Swinging 25.5 degrees carries the cut past the dish's rim (24.6
degrees for the dish, 24 for the face). Swinging 3 degrees the other
way carries it past the axis, so the middle is cut and leaves no pip.

## The blanks, the pocket and the shims

The blanks are **60 mm squares**, 8 thick, all the same. The platter
has a square pocket 60.2 across that centres a blank on the
turntable's axis **either way up**: flat side down for the dish, and
turned over for the face, when it sits on the flat border the dish
leaves round itself (5 mm at the middle of each side). So one pocket
registers both cuts, and the face comes out concentric with the dish.

**The piece is glued in before the convex cut.** Its flat back hangs
up to 0.5 mm below the blank's underside, so the shims are square
frames with a hole the dish's size, and the pocket's floor has a 2 mm
recess under it. Where the piece sits in the dish hardly matters: the
face is a sphere about the same centre wherever it is, and the cut
reaches 6 mm past the largest piece.

**The shims set the depth.** Raising the work makes both cuts deeper:
the dish deeper, the face thinner. The links, holes and bit are set
for the last pass, on both 2 mm shims. Each pass adds a shim: none,
one, two.

**The pins stop the swing at 26 degrees.** Past the dish's rim the
convex cut runs down toward the pocket's walls; at 25.5 the ball is
still 1.3 mm inside them and 0.8 over the shims. The convex cut stops
there and leaves a thin wall of waste at the middle of each side,
which breaks or trims off with the rest. Two M8s through each
upright, one for each set-up, stop the -x link there. Each stays in
for both set-ups, clear of the other's links.

## Building it

**Plywood** (`out/cutlist.csv`, 3/4 in, modelled as 19.05):

| part | count | size |
|------|-------|------|
| base | 1 | 220 x 270 |
| upright | 2 | 122 x 247.5 |
| back | 1 | 180 x 247.5 |

The back stands between the uprights on the -x side and squares
them. Glue and screw the box. Then **drill the uprights' four pivot
holes (8.5) with the two uprights clamped together**, so both sides
match. The holes are 30 mm either side of the turntable's axis, at
166.5 and 49.5 over the pocket's floor, which is 60 over the base.
Two more holes, for the stop pins, are 24.2 mm toward +x of the -x
pivot and 6.3 inward (down for the upper pair, up for the lower). A
25 mm Forstner recess 8 deep in the base, under the axle, lets the
axle bolt's head turn.

**Printed** (PETG or PLA; the bearing pockets are 22.05, a press fit):

| plate | STL | parts |
|-------|-----|-------|
| links | `out/print_links.stl` | 4 concave links (58.41 between pockets) and 4 convex (63.09), 30 wide, 8 thick |
| carriage | `out/print_carriage.stl` | the clamp (a ring on the Colt's 69 bare round, two arms, a pinch boss at the front) and the two carriage plates, 96 x 53 x 8 |
| table | `out/print_table.stl` | the bearing housing, the platter (100 across, the pocket with 7 mm walls, the recess, an M8 nut sunk under it) two 2 mm shim frames, and the two setting blocks (a 60 mm square, 3 thick, its pad 12 across: 6.54 high to set the bit for the dish, 10.96 to check the face's) |

**Bought:**

| what | count | for |
|------|-------|-----|
| 608 bearings | 18 | 16 in the two sets of links, 2 in the housing |
| M8 x 40 bolts, nyloc nuts, washers | 4 | the uprights' pivots, through the upright, a washer, the link's bearing |
| M8 x 30 bolts, nyloc nuts, washers | 4 | the carriage's pivots |
| M8 x 55 bolt, nut, washer | 1 | the turntable's axle, head down in the base's recess |
| M8 x 30 bolts, nuts | 4 | the stop pins, through the uprights |
| M5 x 30 bolts, nuts | 5 | the clamp's arms into the plates' slots (4), the pinch (1) |
| wood screws | 4 + about 12 | the housing's flange to the base; the box |

**Putting it together.**

1. Press the 608s into the links and the housing.
2. The turntable: drop the axle bolt up through the housing, then a
   washer and the platter, and do the nut up in its pocket under the
   floor's recess. Do
   it up snug: the nut pulls the bearings' inner races together, which
   takes up their play. Screw the housing's flange down through its
   slots, loosely for now.
3. The router: clamp the Colt's bare round in the ring, with the
   collet nut 30 mm under the body's rim. Bolt the arms to the
   carriage plates through the slots, which set the ball 100 mm under
   the plates' holes (±8 for the bit's stick-out).
4. Hang the carriage on one set of links. Use a washer between each
   link and the plate or upright it turns against.
5. **Set the axis** (see below), then tighten the flange screws.

## Using it

Adjust once, then cut the whole batch at that setting:

1. **Set the bit once, with the setting block.** Concave links on,
   shims out. Drop the concave block (`gauge concave`, a 60 mm square
   like a blank, so the pocket centres it) into the pocket: its pad
   stands 6.54 over the floor, where the ball's bottom must be with
   the links upright. Loosen the collet, let the bit down onto the
   pad, rock the links a little either way (the pad is the bottom of
   the ball's swing, so it should only ever just touch), and lock the
   collet. Take the block out. The bit is then never touched again,
   for either cut. Measure the pad with callipers before using a new
   block, and sand it to 6.54: a bit standing e too far out makes the
   dish deeper and the face lower, so the wood comes out 2e thinner
   (`lean/`, `the_bit_counts_twice`); 0.75 mm leaves none.
2. **Dish every blank, a shim at a time.** With no shims, cut every
   blank; then put one shim in and cut them all again; then the
   second. Each pass takes about 2 mm. Tape holds each blank to the
   top of the stack; tape between the shims too. The tape adds the
   same to every blank, so it doesn't matter.
3. **Each pass:** hold the links at an angle and turn the table one
   full turn, then step the angle, out to the stop. A step of 0.75
   degrees (0.8 mm at the face) leaves ridges 0.05 mm high from the
   1/8 in ball, which sanding takes off. Or turn the table slowly
   while swinging the router back and forth.
4. **Glue a piece into each dish.** Roughly centred is enough.
5. **Change the links over** (the eight bolts), then **check with the
   convex block** (`gauge convex`, its pad 10.96 over the floor),
   shims out, links upright: the ball should just touch the pad (and
   not swung: this pad is the top of the ball's swing, and it would dig
   in). It
   sets nothing; it says whether the right links went into the right
   holes before a batch is cut. If it is off, find out why, and leave
   the bit alone. Then cut every face the same way: no shims, one,
   two. The last pass leaves 1.5 mm of wood.
6. **Trim each face** by hand to its piece's outline.

## Getting it right

- **The centre must be on the turntable's axis.** This matters most.
  If it is off by e, the surface is not a sphere: the middle gets a
  pip or a pit, and the face is off true by up to about e. To check,
  set the
  links upright and lower a pointed bit onto a scrap on the turntable,
  then turn the table. A circle scratched rather than a point means
  the housing has to move by that circle's radius: along x on its
  slotted flange, or across x (the y way) on a shim under the flange's side.
- **The radius hardly matters.** Over a dish 50 mm across, a radius
  1 mm off leaves a gap of 0.03 mm under the edge of a piece's face.
- **The links must be equal**, and the uprights' holes the same
  distance apart as the carriage plates': the links come off one
  print, and drill the uprights together.
- **The links must be upright when the ball is over the axis.** That
  is what puts the swing's centre on the axis, and it is the check
  above.

## Measure these first

| what | in the model | how to check |
|------|--------------|--------------|
| `PLY`, the plywood | 19.05 mm | callipers: the uprights' spacing in y follows it |
| `BARE_D`, the Colt's bare round | 69 mm, the clamp's bore 69.2 | the owner's callipers (docs/HANDOFF.md); print the clamp first and try it |
| `BALL`, the bit's tip | 1.5875 mm | the Freud 72-405's tip, by callipers when it is in hand |
| `BIT_OUT`, the bit out of the nut | 31.5 mm | 63.5 long, 32 in the collet; the clamp's slots take ±8 |
| `NUT_D`, the collet nut | 22 mm | callipers |
| `BLANK_T`, the stock | 8 mm | 5.5 for the dish, 1.5 for the face and a millimetre to spare |
| `BLANK`, the blanks' side | 60 mm | cut them all at one fence setting; the pocket is 60.2 |
| `PIECE_BACK`, the deepest piece's back | 54.03 from the ball's centre | from `examples/puzzle-sphere`; it sets the recess |

## What the test checks

`crates/ok-render/tests/dome_router.rs` reads the document at each
set-up's three swing angles (-3, 14 and 25.5 degrees) and its print
plates:

- **The linkage**, read off the bolts: the uprights' pivots and the
  carriage's are 60 apart side by side, every link is the set-up's
  length, and the middle of the uprights' pivots is straight over the
  turntable's axis, at the height of that set-up's holes.
- **The router:** upright, its axis the bit's, the ball 100 mm under
  the carriage's pivots.
- **The ball:** on the sphere of the links' length about the centre,
  the face's radius less or more its own.
- **The swing:** it crosses the axis, and carries the cut past the
  blank's rim.
- **Clearances:** nothing that swings (router, nut, bit, clamp,
  plates, links) touches the base, the back, the uprights, the
  housing, the platter, the shims, the stop pins or the work. The links clear the plates, the
  uprights and each other.
- **The holes:** the bolts pass through the uprights' and the plates'
  holes and the bearings through the links' pockets, touching none of
  them, so the holes are where the geometry says.
- **The bit on the face:** it touches the face it cuts, and pushed
  0.3 mm further it takes the cap of its ball out of the wood.
- **The print plates:** every part flat on the bed, none touching
  another, each plate inside 250 x 250, and the links on the plate
  the same as the set-ups' links.
- **The blank and the stop:** the square blank centred on the axis
  either way up on the full stack, and with the shims out the piece
  still clear of the pocket's floor; each set-up's stop pin meets the
  link between 25.5 and 26.5 degrees.

## The film and the proof

`video/` makes a narrated, subtitled film of the jig from this
document's bodies (`video/README.md`). Its Appendix A is `lean/`: the
parallelogram, the sphere, the changeover, the radii, the shims and the
square pocket, proved in core Lean 4. The stop is measured by the
regression test instead; it needs sines.
