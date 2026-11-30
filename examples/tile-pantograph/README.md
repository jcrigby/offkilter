# A pantograph for the Spectre tile, from straight cuts

The [stick sled](../stick-sled/) mills the tile on four motors. This
cuts it by hand. A 3 to 1 reducing pantograph carries the owner's
Bosch Colt; a 3/8 in follower runs round a printed pattern of the
tile three times its size; and the 1/8 in bit cuts the tile out of a
3 mm blank, three tiles to a set-up.

Two things about it are the owner's asking:

- **Every wooden part is a rectangle** of glued-up 3/4 in Baltic
  birch, so a track saw's rip and a mitre saw's chop make all of it.
  The one bevel is a 45° rip, for the V the router lies in.
- **Every pivot is a length of the owner's 20 mm round rail** in its
  own end supports and ball-bushing blocks. They bolt to flat faces,
  so nothing in the wood is bored to a fit.

```sh
cargo build --release -p ok-mcp
python3 examples/stick-sled/build.py             # the tile, which this reads
python3 examples/tile-pantograph/build.py        # 7 seconds
cargo test -p ok-render --test tile_pantograph   # what CI runs
```

![The pantograph on its base: a post at the near corner, four beams joined by upright shafts, the router at the end of one beam over three small tiles, and the follower at the end of the longest beam on the middle one of three large pattern plates](out/pantograph.png)

Nothing here is built. The rail's outside sizes are the owner's
callipers' (2026-11-30), as in the
[rail positioner](../rail-positioner/);
[Measure these first](#measure-these-first) says what each size rests on.

Matthias Wandel's 3-D pantograph is what showed that a pantograph
suits this job and this router. His plans are his and are not in
this repository; this is a different lay-out, worked out here from
the linkage itself.

## How it works

![The same from above: the post at the bottom, arm 1 running up to the left, arm 2 from its end out to the follower on the middle pattern at the top, and the router link and the fourth link closing a parallelogram, the router over the work](out/top.png)

A reducing pantograph is two arms and a parallelogram.

- **Arm 1** runs from the fixed pivot on the post to the elbow.
- **Arm 2** runs from the elbow out to the follower.
- **The router link** is pinned to arm 1 a third of the way along it.
- **The fourth link** is pinned to arm 2 a third of the way along it,
  and to the router link's far end. It keeps the router link parallel
  to arm 2.

The far end of the router link is then always a third of the way from
the fixed pivot to the end of arm 2. A pin cannot go through a
router, so the router is clamped 80 mm further along its link, and
the follower is put three times that, 240 mm, further along arm 2.
The two links are parallel, so the bit is still exactly a third of
the way from the pivot to the follower. The build tries 237 places
round the three patterns and the test another 564: the bit is off by
less than a millionth of a millimetre at every one.

**The links ride at two heights,** so that they pass over each other:

| | height over the table | carries |
|---|---|---|
| low: the router link, arm 2, and the post | 92 to 172 mm | the shafts, in end supports |
| high: arm 1 and the fourth link | 174 to 296 mm | the blocks that ride those shafts |

Laid out so, the nearest any link comes to another, anywhere round
the three patterns, is 16.5 mm: the fourth link's block and the
router. The build checks every place, and checks that its check can
tell: with two beams put on the wrong side, it finds the router link
4 mm into the post.

## The rail as pivots

A pantograph's weak places are slop and droop at its pivots. A 20 mm
ground shaft in ball bushings is a stiff hinge with very little play,
and its parts bolt to flat faces.

| | needed | on hand |
|---|---|---|
| end supports, SK20 | 8 | 8 |
| blocks, SC20UU | 8 | 8 |
| shaft | 204, 222, 222, 84 and 84 mm: 817 in all | 4000 |

- **Five pivots, eight of each.** The three that carry weight have a
  pair of supports and a pair of blocks: the fixed pivot, the elbow,
  and the router link's pivot on arm 1. The fourth link's two pivots
  have one of each: that link only steers.
- **Nothing slides, and something has to stop it.** A block rests on
  the support under it, on a printed spacer 12 mm tall. Arm 1 carries the two
  low links by a shaft collar on top of each of their shafts.
- **This takes the rail from the rail positioner.** Both cannot be
  built from the same two sets.

## What to cut

All 3/4 in Baltic birch. `out/cutlist.csv` has the same.

| part | layers | long x wide, mm | |
|---|---|---|---|
| arm 1 | 2 | 370 x 122 | rip, chop, glue face to face |
| arm 2 | 2 | 610 x 80 | the same |
| router link | 2 | 265 x 80 | the same |
| packing | 1 | 175 x 80 | glued to the router link's face at its pivot end, under its two supports |
| fourth link | 1 | 264 x 70 | rip, chop |
| post | 4 | 172 x 90 | glued up; it stands on its end on the base |
| follower block | 4 | 50 x 80 | glued up, then one 3/8 in hole |
| V stick | 2 | 200 x 38 | glued to a square stick, ripped corner to corner at 45°, and two wedges 38 long chopped off it |
| keeper bar | 1 | 140 x 38 | two bolt holes |
| spoilboard | 1 | 213 x 80 | under the blanks |
| base | 1 | 850 x 700 | any flat sheet |

**The router lies in a V,** not in a hole. The two wedges are glued
to the router link's face with their corners together, the router's
body lies in the V they make, and the keeper bar across the front
holds it in with two bolts. A 70.71 mm body in a square V has its
axis 50.0 mm from the V's corner. A support stands its shaft only
31 mm off its base, so the router link's two supports sit on the
packing, one more layer of plywood: 31 and 19.05 put the pivots
50.05 mm off the face. The bit is then 0.05 mm aside of the line of
the link's pivots, and the follower's hole 0.15 mm: drill it 31 mm
from arm 2's face, on the line of arm 2's shafts, 540 mm from the
elbow's.

## Bolts and holes

Every bolt hole is drawn, and [`out/holes.csv`](out/holes.csv) gives
each one from its beam's end and up from its foot.

- **A block's four holes are threaded,** 40 x 40 mm apart. A bolt
  comes through the plywood from the far side and into the block,
  with a washer under its head and no nut.
- **A support's two holes are plain.** A bolt goes down through the
  foot and the plywood to a washer and a nut on the far side. The
  post is 76 mm deep, so its two supports take lag screws.
- **A beam on blocks stands 10 mm above and below them,** so no hole
  is at its edge. That is why arm 1 is 122 tall and the fourth link
  70, and why a block rests on a 12 mm spacer.

| where | holes | drill | takes |
|---|---|---|---|
| arm 1: six blocks | 24 | 6.6 mm, through 38 | M6 x 50, a washer each |
| fourth link: two blocks | 8 | 6.6 mm, through 19 | M6 x 30, a washer each |
| arm 2: three supports | 6 | 6.6 mm, through 38 | M6 x 60, two washers and a nut each |
| router link and its packing: three supports | 6 | 6.6 mm, through 57 | M6 x 80, two washers and a nut each |
| post: two supports | 4 | 4.5 mm pilot, 45 deep | 1/4 in x 2 in lag screws, a washer each |

A head or a nut stands up to 10 mm off a beam's far face. The sweep
round the three patterns counts them, and the nearest pass is still
16.5 mm.

**Three of these sizes are not confirmed.** M6 is what such parts
usually take, and the owner had no bolt to try. A support's holes
read 47 mm apart off a photograph, good to a millimetre, where a
catalogue says 45. Its foot is taken as 8 mm thick. Take a block and
a support to the shop, and drill the supports' holes through the
supports themselves, clamped in place: then the 45 or 47 does not
matter.

## What to print

| | | |
|---|---|---|
| [`pattern.stl`](out/pattern.stl), three | a plate 200 mm square, 3 thick, with the tile at three times its size standing 8 mm off it | fits a 256 mm bed. Screw the three side by side to the base, 480 mm from the fixed pivot |
| [`sleeve.stl`](out/sleeve.stl) | a sleeve for the follower, 1 mm wall | for a first, roughing round: it leaves 0.33 mm on the tile for the second |
| five spacers | rings 12 mm tall, 20 mm bore, one under the lowest block at each pivot | not drawn |

![One pattern plate: a square plate with the tile's shape standing off it](out/pattern.png)

The pattern is the tile exactly three times over, with no allowance.
The follower is three times the bit, so nothing has to be offset, and
the tile's inside corners, which have the bit's radius, have the
follower's radius on the pattern.

## Using it

1. Tape three blanks, about 60 mm square and 3 mm thick, to the
   spoilboard at the three places a third of the way out to the
   patterns: double-sided tape, or painter's tape and CA glue.
2. Put the sleeve on the follower and run once round each pattern.
3. Take the sleeve off and run round again.

The bit is set half a millimetre into the spoilboard. It comes onto a
blank from its edge, so nothing plunges.

**Keep both hands on the follower's end of arm 2.** Three to one
means a push on the follower is three times as hard at the bit, which
is 1/8 in across, and the bit is in the open.

## How true

Each at its worst, by the build's sums:

| | at the bit |
|---|---|
| play in five pivots, 0.02 mm each | 0.10 mm. Play is not divided by three |
| a printed pattern 0.15 mm off | 0.05 mm |
| the follower's rod, 87 mm long, bent by a 10 N push | 0.009 mm |
| in all | about 0.16 mm, and likely half that |

That is some thirty times what the stick sled is drawn to. Whether it
is enough is what cutting a few tiles will say: they are set with a
0.7 mm gap.

## Measure these first

| what | in the model | how to check |
|---|---|---|
| a support: across, thick, and tall | 60.2, 20.0 and 50.8, `SK` | measured, 2026-11-30 |
| a support: base to the shaft's centre | 31 mm, `SK` | confirmed by the owner, 2026-11-30. The packing and the follower's hole follow from it |
| a block: long along the shaft, and tall | 50.1 and 40.7, `BLK` | measured, 2026-11-30 |
| a block: mounting face to the shaft's centre | 21 mm, `BLK` | confirmed by the owner, 2026-11-30 |
| a block: across | 54 mm, `BLK` | off the owner's tracing of a block on the measuring sheet, 2026-11-30, and a catalogue's |
| play in a bushing | 0.02 mm, `PLAY` | a block rocked on a clamped shaft: the owner felt none, 2026-11-30. The 0.02 stays as the worst case |
| a block's holes | 40 x 40 mm | off the owner's tracing of a block on the measuring sheet, 2026-11-30 |
| a support's holes, its foot, and the bolt | 47 apart, 8 thick, M6 | not confirmed: see [Bolts and holes](#bolts-and-holes) |
| the router's body | 70.71 mm | the owner's callipers already |
| the plywood | 19.05 mm | callipers on the sheet: a beam is two of it |

## To buy

A 3/8 in steel rod, 200 mm or so, its end rounded and polished. Two
20 mm shaft collars. The bolts in [Bolts and holes](#bolts-and-holes):
24 of M6 x 50, 8 of M6 x 30, 6 of M6 x 60, 6 of M6 x 80, 56 washers,
12 nuts, four lag screws and their washers, and a few over. Two long
bolts for the keeper bar, which are not sized. Tape.

## What is not done

- **The keeper bar's two bolt holes are not drawn,** nor the spacers
  under the blocks. Bolts, heads and nuts are not drawn either: the
  check takes each as a box 10 mm off the beam.
- **Nothing holds the blanks but tape,** and there is no fence to
  put them in the same three places each time.
- **It is heavy to push.** The rail's parts and the beams are some
  kilograms of moving weight, more than a pantograph on wooden pins.
- **The far end of arm 2 is not carried.** The whole linkage hangs
  from the post. If it droops, a glide under the follower block,
  running on the base, is the fix.
- **One round at full depth is assumed** for 3 mm. Deeper stock, or a
  stack of blanks, wants the linkage let down in steps, which is not
  drawn.
