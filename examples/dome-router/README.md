# Dome router: the wood faces for the puzzle sphere

A schematic of the jig that cuts the wood faces for the puzzle
sphere's pieces (`examples/puzzle-sphere`), one blank per piece.
Each blank is concave underneath, to sit on a printed piece's top
(radius 60), and convex on top (60 plus the wood's thickness). The
geometry is worked out and checked. The parts are boxes and
cylinders, not yet drawn for building.

    cargo build --release -p ok-mcp
    python3 examples/dome-router/build.py        # the document, pictures, the schematic and numbers
    cargo test -p ok-render --test dome_router   # what CI runs

![cutting the convex face](out/convex.png)

(The 3D views, `out/concave.png` and `out/convex.png`, are each set-up
at the end of its swing, 28 degrees.)

## How it cuts a sphere

The blank sits on a turntable that spins about a vertical axis. The
router hangs over it on a **parallelogram**: two equal links on each
side, between pivots on a post and pins on the router's carriage. The
two pivots on the post sit side by side, and the carriage's two pins
the same distance apart. Swing the links and the carriage moves
without turning, so **the router stays upright at every angle**.

Every point of the carriage moves on an arc as long as the links,
including the centre of the bit's ball. The centre of that arc is not
a pivot. It is the point midway between the post's pivots, moved by
the carriage's own offset from the ball (straight down 100 mm here).
Put that point on the turntable's axis, and the ball's centre sweeps
a sphere about it as the table turns.

A ball-nose bit held upright cuts a sphere one ball radius nearer
that centre than its ball's centre runs, or one radius further, on
any slope up to the bit's flank. So:

- **links the face's radius less the ball** cut the **concave** face;
- **links the face's radius plus the ball** cut the **convex** face.

The centre is a virtual point, so for the convex cut it can sit
where no pivot could: 49 mm under the turntable's top.

The other way to do this was a router on a single swinging arm, its
bit pointing at the centre. It tilts the router through the whole
swing. For the concave cut its pivot would sit 60 mm over the blank,
inside the router's own body, so it would need a yoke. The
parallelogram keeps the router upright and puts its pivots wherever
they fit.

## The two set-ups

![changing over](out/changeover.svg)

**Changing over moves the post's head and the links, not the router.**
The router, its clamp and the carriage are one unit bolted together,
the ball always 100 mm under the middle of the carriage's two pins.
For the concave cut the post's head sits high (pivots 164.5 mm over
the table) and the links **hang** from it down to the carriage. For
the convex cut the head comes down 113.6 mm (pivots 50.9 over the
table) and the links **stand** on it, up to the carriage. With the links
upright the ball is 6.1 mm over the table for the dish's bottom and
14.5 for the dome's top, so the router unit sits 8.4 mm higher for the
convex cut, and its swing curves the other way: the ball
runs round the bottom of a circle for the dish and over the top of one
for the dome.

In practice the post is two uprights (one each side of the turntable,
outside the carriage), each with a head that bolts on at either of two
heights. The links unpin from the head and the carriage, turn over,
and pin back in at their other carriage hole.

The swing, for each set-up, the three angles drawn over each other:

![concave](out/concave.svg)
![convex](out/convex.svg)

| | concave (the underside) | convex (the top) |
|---|---|---|
| the face | radius 60, the printed piece's top | radius 62, with 2 mm of wood |
| the work | the flat blank, taped to the turntable | the dished blank upside down on a printed dome of radius 60 |
| the sphere's centre | 64.5 mm over the table's top | 49.1 mm under it |
| the links | 58.41 mm (60 less the 1.59 ball), hanging | 63.59 mm (62 plus the ball), standing |
| the post's pivots | 164.5 mm over the table, 60 apart | 50.9 mm over the table, 60 apart |
| the swing | -3 to 28 degrees from upright | the same |

Each link needs two holes at the carriage end, 5.17 mm apart, or one
set of links for each face. The post takes its pivot head at either
of two heights. Swinging 28 degrees carries the cut past the blank's
rim (24.6 degrees for the dish, 23.8 for the dome). Swinging 3 degrees
the other way carries it past the axis, so the middle is cut and
leaves no pip.

## Using it

1. **Cut the depth in passes.** Stand both post heads on spacers. That
   lifts the sphere's centre, so the dish comes out shallower and the
   dome comes out higher. Take a spacer out after each pass. The last
   pass is with none.
2. **Each pass:** hold the links at an angle and turn the table one
   full turn, then step the angle. A step of 0.75 degrees (0.8 mm at
   the face) leaves ridges 0.05 mm high from the 1/8 in ball, which
   sanding takes off. Or turn the table slowly while swinging the
   router back and forth.
3. **Concave first.** The flat blank is taped to the turntable. The
   finished dish meets the blank's top at its rim.
4. **Then convex.** Tape the blank dish-down on the printed dome
   (`FORM_D` 56 across, radius 60) and cut the top down to the
   2 mm face.
5. **Trim by hand** to the piece's outline, as planned.

## Getting it right

- **The centre must be on the turntable's axis.** This matters most.
  If it is off by e, the surface is not a sphere: the middle gets a
  pip or a pit, and the face is off true by up to about e. To check,
  set the
  links upright and lower a pointed bit onto a scrap on the turntable,
  then turn the table. A circle scratched rather than a point means
  the post has to move by that circle's radius.
- **The radius hardly matters.** Over a blank 50 mm across, a radius
  1 mm off leaves a gap of 0.03 mm under the edge of a piece's face.
- **The links must be equal**, and the post's pivots the same distance
  apart as the carriage's pins: drill each matched pair together.
- **The links must be upright when the ball is over the axis.** That
  is what puts the swing's centre on the axis, and it is the check
  above.

## Measure these first

| what | in the model | how to check |
|------|--------------|--------------|
| `WOOD`, the face's thickness | 2.0 mm | the owner's choice: the ball grows by twice it |
| `BLANK_T`, the stock | 10 mm | 5.5 for the dish, 2 for the face and some to hold: 8 may do |
| `BALL`, the bit's tip | 1.5875 mm | the Freud 72-405's tip, by callipers when it is in hand |
| `BIT_OUT`, the bit out of the nut | 31.5 mm | 63.5 long, 32 in the collet |
| `NUT_D`, the collet nut | 22 mm | callipers |
| `KZ`, the carriage's pins over the ball | 100 mm | wherever the clamp goes on the Colt's bare round: it sets the post's pivot heights |

## Parts

| part | size | what it does |
|------|------|--------------|
| base | 140 x 222 x 12 | carries the posts and the turntable's bearing |
| turntable | 100 across, 12 thick, on a bearing column | spins the work about its axis |
| posts, two | a 24 x 12 column with a head 84 wide | the pivots, 60 apart, at either set-up's height |
| links, four | 14 x 5, 58.41 or 63.59 between centres | the parallelogram, two a side |
| carriage plates, two | 84 wide, inside the links | the pins, 60 apart, 100 over the ball |
| clamp | a ring 92 across on the Colt's 70.71 body, with an arm each side | holds the router upright on the carriage |
| printed dome | 56 across, radius 60, 4 mm foot | holds the dished blank for the convex cut |
| pins | M8 | the eight pivots |

## What the test checks

`crates/ok-render/tests/dome_router.rs` reads the document at each
set-up's three swing angles (-3, 14 and 28 degrees):

- **The linkage:** the post's pivots and the carriage's pins are 60
  apart side by side, every link is the set-up's length, and the
  middle of the post's pivots is straight over the turntable's axis.
- **The router:** upright, its axis the bit's, the ball 100 mm under
  the carriage's pins.
- **The ball:** on the sphere of the links' length about the centre,
  the face's radius less or more its own.
- **The swing:** it crosses the axis, and carries the cut past the
  blank's rim.
- **Clearances:** nothing that swings (router, nut, clamp, arms,
  plates, links, bit) touches the base, the turntable, the posts or
  the work, and the links clear the plates and each other.
- **The bit on the face:** it touches the face it cuts, and pushed
  0.3 mm further it takes the cap of its ball out of the wood.
