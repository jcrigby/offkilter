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
    python3 examples/dome-router/build.py        # the document, the STLs, the cut list, the drawings and numbers (14 minutes)
    cargo test -p ok-render --test dome_router   # what CI runs

![cutting the dish](out/concave.png)

(The 3D views, `out/concave.png` and `out/convex.png`, are each set-up
at the end of its swing, 28 degrees. The document has a tab for each
set-up at -3, 14 and 28 degrees, and one for each print plate.)

## The wood: 1.5 mm

The printed piece carries the strength, and the wood is a veneer on
it. The wood only has to survive being cut and sanded. 1.5 mm leaves
over a millimetre after 0.3 of sanding, and is thick enough not to
chatter under a 1/8 in bit when it is held on the dome. Glue the face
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
where no pivot could: 50.4 mm under the turntable's top.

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
the upper pair (162.5 mm over the table) down to the carriage. For the
convex cut they **stand** on the lower pair (49.6 over the table) up to
the carriage, a longer set of links. With the links upright the ball
is 4.1 mm over the table for the dish's bottom and 12.7 for the dome's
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
| the work | the flat blank, in the platter's lip | the dished blank upside down on the printed dome of radius 60 |
| the sphere's centre | 62.5 mm over the table's top | 50.4 mm under it |
| the links | 58.41 mm between bearings (60 less the 1.59 ball), hanging | 63.09 (61.5 plus the ball), standing |
| the uprights' holes | 162.5 mm over the table, 60 apart | 49.6 over the table, 60 apart |
| the swing | -3 to 28 degrees from upright | the same |

Swinging 28 degrees carries the cut past the blank's rim (24.6
degrees for the dish, 24 for the dome). Swinging 3 degrees the other
way carries it past the axis, so the middle is cut and leaves no pip.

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
162.5 and 49.6 over the platter's top, which is 60 over the base. A
25 mm Forstner recess 8 deep in the base, under the axle, lets the
axle bolt's head turn.

**Printed** (PETG or PLA; the bearing pockets are 22.05, a press fit):

| plate | STL | parts |
|-------|-----|-------|
| links | `out/print_links.stl` | 4 concave links (58.41 between pockets) and 4 convex (63.09), 30 wide, 8 thick |
| carriage | `out/print_carriage.stl` | the clamp (a ring on the Colt's 69 bare round, two arms, a pinch boss at the front) and the two carriage plates, 96 x 53 x 8 |
| table | `out/print_table.stl` | the bearing housing, the platter (100 across, a lip round the blank, an M8 nut sunk in its top) and the dome form (50.5 across, radius 60) |

**Bought:**

| what | count | for |
|------|-------|-----|
| 608 bearings | 18 | 16 in the two sets of links, 2 in the housing |
| M8 x 40 bolts, nyloc nuts, washers | 4 | the uprights' pivots, through the upright, a washer, the link's bearing |
| M8 x 30 bolts, nyloc nuts, washers | 4 | the carriage's pivots |
| M8 x 70 bolt, nut, 2 washers | 1 | the turntable's axle, head down in the base's recess |
| M5 x 30 bolts, nuts | 5 | the clamp's arms into the plates' slots (4), the pinch (1) |
| wood screws | 4 + about 12 | the housing's flange to the base; the box |

**Putting it together.**

1. Press the 608s into the links and the housing.
2. The turntable: drop the axle bolt up through the housing, then a
   washer and the platter, and sink the nut in the platter's top. Do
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

1. **Cut the depth in passes by raising the bit.** Raising the bit
   in the collet raises the sphere it cuts: the dish comes out
   shallower and the dome thicker, the same radius either way. Take
   the first pass with the bit 3 mm short of its mark, the next 1.5
   short, and the last at the mark. Set the mark once, with a gauge
   block on the platter.
2. **Each pass:** hold the links at an angle and turn the table one
   full turn, then step the angle. A step of 0.75 degrees (0.8 mm at
   the face) leaves ridges 0.05 mm high from the 1/8 in ball, which
   sanding takes off. Or turn the table slowly while swinging the
   router back and forth.
3. **Concave first.** The flat blank sits in the platter's lip,
   with double-sided tape under it. The finished dish meets the
   blank's top at its rim.
4. **Then convex.** Change the links over. Tape the blank dish-down
   on the printed dome, which sits in the platter's lip, and cut the
   top down to the 1.5 mm face.
5. **Glue the face onto its piece, then trim it** by hand to the
   piece's outline.

## Getting it right

- **The centre must be on the turntable's axis.** This matters most.
  If it is off by e, the surface is not a sphere: the middle gets a
  pip or a pit, and the face is off true by up to about e. To check,
  set the
  links upright and lower a pointed bit onto a scrap on the turntable,
  then turn the table. A circle scratched rather than a point means
  the housing has to move by that circle's radius: along x on its
  slotted flange, or across x (the y way) on a shim under the flange's side.
- **The radius hardly matters.** Over a blank 50 mm across, a radius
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

## What the test checks

`crates/ok-render/tests/dome_router.rs` reads the document at each
set-up's three swing angles (-3, 14 and 28 degrees) and its print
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
  housing, the platter or the work. The links clear the plates, the
  uprights and each other.
- **The holes:** the bolts pass through the uprights' and the plates'
  holes and the bearings through the links' pockets, touching none of
  them, so the holes are where the geometry says.
- **The bit on the face:** it touches the face it cuts, and pushed
  0.3 mm further it takes the cap of its ball out of the wood.
- **The print plates:** every part flat on the bed, none touching
  another, each plate inside 250 x 250, and the links on the plate
  the same as the set-ups' links.
