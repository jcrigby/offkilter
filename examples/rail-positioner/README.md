# A two-axis router positioner on round rail

The [first router positioner](../router-positioner/) holds the
owner's Bosch Colt on its side and places it along the bit and up and
down, as three plywood boxes sliding one inside the next. This does
the same job on the owner's two sets of 20 mm round rail, which were
bought for the router lift and never cut. Each set is two shafts,
four end supports and four ball-bushing blocks, and each makes one
axis.

The [stick sled](../stick-sled/) uses this one. What the sled takes
from it is the first positioner's to the tenth of a millimetre, so
the sled's cutting table did not change.

```sh
cargo build --release -p ok-mcp
python3 examples/rail-positioner/build.py
cargo test -p ok-render --test rail_positioner   # what CI runs
```

| at home: drawn back, down | run right out, and up |
|---|---|
| ![The positioner from the bit's side: a plywood wall with two upright shafts on it, a plate on four blocks on those, two level shafts on the plate, and a second plate on four blocks on those with the router in a block](out/positioner.png) | ![The same with the router's plate run forward along the level shafts and the whole of it raised on the upright ones](out/positioner-run-out.png) |

Nothing here is built. The rail's outside sizes are the owner's
callipers' (2026-11-30); the height of a shaft's centre in a support
and in a block is still a catalogue's.
[Measure these first](#measure-these-first) says which to check.

## How it goes together

Everything stacks sideways off one wall, which stands beside the
router:

1. **The wall**, 3/4 in plywood, on a foot with two braces.
2. **Two upright shafts** on the wall, each in two supports. A plate
   rides up and down on them on four blocks. That is the height.
3. **Two level shafts** on that plate, one above the other, pointing
   at the work. A second plate, the cradle, rides along them on four
   blocks. That is the depth.
4. **The router** is clamped to the cradle in the block the first
   positioner drew for it: two layers of 3/4 in bored for the body,
   split by a saw kerf and pinched by two bolts, with the same
   printed liner on the plastic behind the ring
   ([`liner.stl`](../router-positioner/out/liner.stl)).

Each axis has its screw in the gap beside its shafts: the depth's
between the two level shafts, level with the bit, and the height's
half way between the two upright ones. The screws, nuts, bearings and
motors are the first positioner's: M8 rod, a brass coupling nut caged
with a little play, a thrust bearing and collars at a bulkhead, a
rigid coupling and a NEMA 17. The controller's steps are for that
pitch.

| from above | from the bit's side |
|---|---|
| ![From above: the wall at the top, the upright shafts end on, the height plate, the level shafts and the cradle with the router lying along them](out/top.png) | ![From in front: the wall on one side, the plates stacked off it, the router's block with the bit toward the viewer](out/front.png) |

## What came out

| | mm |
|---|---|
| the module, along the work x deep x tall | 259 x 392 x 398 |
| the first positioner | 238 x 496 x 533 |
| its reach along the work on the far side of the bit from the wall | 49: the router's block. The first reached 119 |
| level shafts, two | 280 long |
| upright shafts, two | 284 long |
| from the bit's axis sideways: the cradle plate, the level shafts, the height plate, the upright shafts, the wall | 49, 89, 120, 160, 191 |
| the bit's axis over the base | 103.65 at home, 183.65 at the top |
| the height plate over the base at home | 8.6 |

**The rail on hand is exactly enough.**

| | needed | on hand |
|---|---|---|
| end supports, SK20 | 8 | 8 |
| blocks, SC20UU | 8 | 8 |
| shaft | 2 x 280 and 2 x 284 | 4 x 1000 |

Two of the four shafts are cut, each into a 280, a 284 and 436 left
over. The other two stay whole. The shafts are hardened: cut them
with an abrasive wheel.

## Why rail here

The rail was tried under the stick sled first and given up: there it
spans 600 mm and carries the stick 177 mm above it, and it bends too
much ([the sled's README has the sums](../stick-sled/#why-the-sled-is-not-on-the-rail)).
Here it spans 235 mm, and bending falls with the cube of the span.

| | |
|---|---|
| a push of 15 N sideways at the bit's tip, which is the sled's heaviest cut rounded up | the level shafts let the tip move 0.0039 mm at most |
| what the sled is held to elsewhere | 0.005 mm |

That takes each shaft as propped at its two supports, not clamped,
which is the soft side of what a support does. It leaves out the
upright shafts, the plates and the wall.

It also replaces the fiddliest joinery in the machine. The first
positioner is three nested boxes with gibs, bearing strips and
printed clips to hold panels square. This is three flat plates and a
braced wall, with bought parts bolted to their faces.

## Play, and what takes it up

A ball bushing has a little clearance on its shaft and cannot be
adjusted. The bit's tip is 106 mm in front of the nearest block, so
play in the level bushings is magnified about three times there:
0.02 mm of play would be 0.06 mm at the tip, if nothing took it up.

Two things take it up:

- **The router's weight.** It hangs to one side of both pairs of
  shafts, so every bushing is pressed one way. On each level bushing
  that is about 8 N.
- **Three sprung ball plungers** in the cradle's nut block, pushing
  off the height plate's face with 60 N each. They add 45 N to each
  level bushing, the same way round on all four.

Together every level bushing is pressed 36 N or more. The heaviest
cut takes 15 N from the worst-placed one, so they stay pressed 2.4
times over. With two plungers it was 1.4. The plungers are not drawn.

**Whether your bushings have play at all is the thing to find out
first.** Clamp a shaft in two supports, slide a block on, and try to
rock it. If nothing can be felt, the plungers are insurance. If it
rocks, measure how much at the block's end with a feeler or a dial
indicator and put it in `PLAY`.

## Measure these first

| what | in the model | how to check |
|---|---|---|
| a support: across its base, thick along the shaft, and tall | 60.2, 20.0 and 50.8, `SK` | measured, 2026-11-30 |
| a support: base to the shaft's centre | 31, `SK` | not measured: a catalogue's, and it agrees with the 50.8. Callipers from the base to the bore's near side, plus 10. Every sideways size in the module follows from it |
| a block: long along the shaft, and tall | 50.1 and 40.7, `BLK` | measured, 2026-11-30 |
| a block: across, and mounting face to the shaft's centre | 54 and 21, `BLK` | not measured: a catalogue's. Callipers from the face to the bore's near side, plus 10 |
| a support's and a block's bolt holes | not drawn | measure before drilling the plates |
| play in a bushing | 0.02 mm, `PLAY` | the rock test above: the owner felt none, 2026-11-30. The 0.02 stays as the worst case, and the plungers are insurance |
| a plunger's push | 60 N, `PLUNGER_N` | the maker's sheet: heavy M8 ball plungers run from about 30 to 70 N |
| the router and its cradle | 2.3 kg, `ROUTER_KG` and 0.8 | a kitchen scale |
| the plywood | 19.05 and 12.7 | callipers on the sheets, as everywhere here |

The first drawing took a support's base-to-centre height as 51 mm.
The callipers say 51 is the whole support, so the centre is at 31,
and everything came 20 mm nearer the wall at each of the two layers.
A plate on its blocks now passes 1.2 mm over the tops of the
supports on the same shafts, which is how the two parts are made to
go together.

## What the sled takes from it

`out/positioner.json` carries what the sled's build reads:

| | | |
|---|---|---|
| `nut_behind` | 65.9 mm | with the depth at home, the collet nut's face behind the module's face. The first positioner's |
| `home_up` | 103.65 mm | the bit's axis over the base with the height at home. The first positioner's |
| `travel` | 80 and 80 mm | as before |
| `screw.pitch` | 1.25 mm | as before, so the controller's steps stand |
| `reach`, `depth`, `top` | | how far it reaches, for the sled's base and what passes it |
| `envelope` | 25 boxes | its plates, supports, blocks and motors, which the sled draws where a row puts them |

The module's face is a plane, not a panel: the front faces of the two
front supports and the front edges of the height plate and the wall.
Nothing but the router's nose comes in front of it. Run right out,
the collet nut's face is 14 mm in front.

## What is not done

- **It reverses a decision.** The first positioner's
  [brief](../router-positioner/BRIEF.md) chose nested boxes and set
  rods and bushings aside as "workable, but replaced". The owner
  chose the rail on 2026-11-27, having it in hand.
- **Bolt holes, the plungers and the home switches are not drawn.**
  The parts are plates, boxes and cylinders.
- **The wall and the plates are taken as stiff.** The bending sum is
  the level shafts' only.
- **It is tight at the bottom.** At home the height plate is 8.7 mm
  over the base and the upright shafts' lower supports 1.6 mm.
- **The first positioner's cut list, clips and mount pictures are
  still its own.** [`out/cutlist.csv`](out/cutlist.csv) here lists
  this one's plywood and shaft.
