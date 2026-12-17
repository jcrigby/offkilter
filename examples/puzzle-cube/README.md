# The puzzle cube, a subset: two racks, four push-push spindles

A module for worm puzzles, at printed scale. A cube houses racks that
go all the way through it and worms that drive them; the knobs are
push-push spindles on its faces; and what a knob does depends on which
parts are in the cube, so one housing serves many editions. This is
the smallest edition with every kind of part in it:

- **two racks at right angles**, one in each of two layers, each a
  16 mm bar with toothed zones on two sides, out of the cube by 20 mm
  each end shut and sliding 16 mm to open;
- **a parallel spindle** for each rack, carrying a worm on the rack's
  near side directly;
- **an orthogonal spindle** for each rack, through the next face
  round, turning a second worm on the rack's far side through a pair
  of 1:1 bevel gears;
- **a push-push clutch** on every spindle: pushed in, a hex lug on
  its end sits in a socket in the worm's sleeve and the knob drives
  the worm; pushed again it springs out and the knob spins free. A
  heart cam in a cartridge on the face remembers which.

Both worms on a rack must turn together to move it (It Takes Two), so
fully populated each rack is two hands, and a knob that has not been
pushed in is no hand at all: the puzzle has a hidden bit per knob
before anyone turns anything.

```sh
cargo build --release -p ok-mcp
python3 examples/puzzle-cube/build.py
cargo test -p ok-render --test puzzle_cube
```

![shut](out/shut.png)

The housing is three printed plates: a layer each with its pockets
open at the top and closed by the plate above, and a lid, held by
four M3 screws down the corners. Every moving part drops into its
pocket from above. Layer X (the upper plate) has the rack along x;
layer Y is the same layout turned a quarter turn, in the lower plate.

| spindle | face | at (x, y, z) | drives |
|---|---|---|---|
| X parallel | −x | (−50, −19.5, 16) | rack X's near worm, directly |
| X orthogonal | +y | (38, 50, 16) | rack X's far worm, through the bevels |
| Y parallel | +y | (−19.5, 50, −16) | rack Y's near worm, directly |
| Y orthogonal | +x | (50, −38, −16) | rack Y's far worm, through the bevels |

![section](out/section.png)

## The clutch and the heart cam

A spindle is a 6.5 mm shaft with a knob (a gear, for the grip) at
the outer end and a 6 mm hex lug at the inner. It runs through a
cartridge block screwed to the face and a 7.2 mm bore in the wall,
and ends in front of a 6.4 mm hex socket in the worm's sleeve. Out,
the lug is 1.3 mm short of the socket; in, 4.7 mm into it. The
stroke is 6 mm.

The sleeve is captured in the housing at both ends, so the rack's
push on the worm goes into the housing and not into the spindle: the
hex carries torque only, with float. That is what keeps the worm
self-locking whatever the clutch is doing.

In the cartridge a carrier rides on the spindle between a collar and
a cross pin, so it slides with the spindle and does not turn with
it. A heart-shaped groove in the carrier's top holds a wire follower
fixed in the block. A push drives the follower (relative to the
carrier) up the first leg of the heart; the spring brings it back
only as far as the notch, a stroke in, where it rests; the next push
takes the second leg; the spring then runs it home. The groove's
floor steps down half a millimetre on entering each leg and ramps
back up along the return, so the follower can go round the loop one
way only. The groove is 2 mm wide for 1.6 mm wire, 1.6 mm deep at
the start and 3.1 at the deepest step, over a 16 mm tall carrier
with 1.4 mm left above the bore.

## What the kernel was asked

| check | rows | result |
|---|---|---|
| rack and worm in step, shut, open and between | 8 | nothing shared |
| one worm turned alone | 4 | the turned worm clear, the other in the way |
| the bevels turning through a tooth | 4 | nothing shared |
| the lug in its socket, and out | 4 | nothing shared; 4.7 mm in, 1.3 mm clear out |
| each moving part of a layer against the housing, shut and open | 12 | nothing shared |
| the rack against the cartridge block beside its exit, shut and open | 2 | nothing shared |
| the carrier in its block, out and in | 2 | nothing shared |

The worm numbers are It Takes Two's: module 2, 16 mm pitch diameter,
lead angle 7.1° against a friction angle of 11.3° for dry PETG.

## Measure these first

| what | in the model | check |
|---|---|---|
| rack in its tunnel | 16 mm bar, 0.3 clearance a side | the printed rack slides its full travel by hand, no rock |
| worm to rack centre distance | 19.5 mm | the worm turns the rack with no bind and 0.4 mm of play |
| hex lug in socket | 6.0 in 6.4 across flats | the lug enters by hand and carries torque without rounding |
| lug through the wall bore | 6.93 across corners in 7.2 | the spindle goes in from outside |
| follower in the groove | 1.6 wire in 2.0 | the carrier clicks in and out with the spring alone |
| bevel mesh | module 1.25, 13 teeth, apex at 38 | the orthogonal knob turns the worm with no tight spot |

## Parts

| part | size | what it does |
|---|---|---|
| housing | 100 × 100 × 68, three plates | the module; one print each |
| rack × 2 | 16 × 16 × 140, zones 42.5 long | the bolts; the zones are the program |
| worm P × 2 | thread 26, socket boss 12, journal 10 | the direct worm |
| worm O × 2 | thread 26, shaft 8, bevel on the end | the worm the bevels turn |
| sleeve O × 2 | bevel, 16 mm thrust collar, 12 mm sleeve, socket | the orthogonal spindle's partner |
| spindle × 4 | 6.5 × 52, knob 28.5 across | the knob |
| carrier × 4 | 12 × 14 × 16 | the heart cam |
| block × 4 | 32 × 22 × 26, two M3 | the cartridge on the face |
| follower wire × 4, spring × 4, cross pin × 4, M3 × 12 | bought | |

## What is not drawn

The spring is a tube standing for an 11 × 9.5 compression spring; the
follower is a straight wire, which wants a bend outside the block to
keep it; the cross pin is a 2 mm pin. Nothing has been printed.
