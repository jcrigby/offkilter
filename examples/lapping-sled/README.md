# A lapping sled

Preliminary: nothing is built. Brings sawn veneer to one even thickness
by hand. The veneer lies finished face down on a flat board between two
steel rails. A stiff flat block with abrasive on the middle of its
underside rides the rails on its bare ends, and is pushed back and forth
until it stops cutting. The veneer is then as thick as the rails.

It is the companion of the veneer plane (`examples/veneer-plane`), which
saws the veneer a little thick. The rails are strips of the same sheet
metal as that example's shims.

```sh
cargo build --release -p ok-mcp
python3 examples/lapping-sled/build.py        # the document, pictures and numbers
cargo test -p ok-render --test lapping_sled   # what CI runs
```

![The block over the middle of a sheet](out/iso.png)

## How it works

- **The rails are the thickness.** Two strips of 16 gauge steel,
  0.060 in (1.52 mm): the veneer ends as thick as they are. Other
  thicknesses are other strips, or stacks of them.
- **The paper is on the middle of the block only.** It stops 5 mm short
  of each rail, so the block's bare ends ride the steel and the rails
  are not ground down with the work.
- **The paper's thickness cancels.** The paper stands below the block's
  face by its own thickness, which would make the veneer that much
  thinner than the rails. So a strip of the same paper goes under each
  rail. The same rule covers anything else in the stack: tape under the
  veneer means the same tape under the rails. Stick each strip to its
  rail's underside, grit down on the base, as the block's paper is
  stuck to the block with its grit on the wood, and screw the rail down
  through it. A rail and its strip are then one part, and a finer paper
  of another thickness is a second pair of rails.
- **The stops are thinner than the veneer.** A strip of 22 gauge steel
  at each end keeps the sheet from following the block either way, and
  the block passes over them.
- **The block runs right off the veneer at both ends**, so the ends of
  the sheet get as many passes as its middle.

![Across the sled](out/across.png)

The edge of the veneer, the paper over it, and a rail on its strip of
paper:

![The veneer's edge and a rail](out/edge.png)

## What the block is made of

The block rests on the two rails with a hand pushing down on its
middle, so it bows, and the middle of the sheet comes out thinner by the
bow. Under a firm 50 N push, for a 3/4 x 2 in bar:

| Block | Bows | Of the veneer |
|-------|------|---------------|
| Aluminium | 0.002 mm | 0.1 % |
| Hard maple | 0.009 mm | 0.6 % |
| MDF | 0.032 mm | 2 % |

Aluminium or a hardwood is stiff enough. MDF is the one to avoid, and
it is not only the bow: its face is not hard enough to stay flat on
steel rails.

## Measure these first

| What | In the model | How to check |
|------|--------------|--------------|
| The rails | 0.060 in (1.52 mm) | Calipers on the sheet. This is the veneer's final thickness. Cut both from one piece |
| The paper | 0.4 mm with its adhesive | It does not matter, as long as the strips under the rails are the same paper |
| The base | flat | A straightedge along and across. The veneer is only as even as the board |
| The block's face | flat | A straightedge. Flatten it on paper on glass before sticking the paper to it |
| The sawn veneer | 2.24 mm | Whatever the plane gives. Here 0.72 mm comes off |

## Parts

| Part | Size | What it does |
|------|------|--------------|
| Base | 3/4 plywood, 202 x 466 mm | What the veneer lies on |
| Rails, 2 | 16 gauge steel, 25 x 466 mm | What the block rides: the thickness |
| Paper under the rails, 2 | the block's own paper, 25 x 466 mm | Cancels the paper on the block |
| Stops, 2 | 22 gauge steel, 15 x 112 mm | At each end of the veneer, under the block's path |
| Block | 3/4 x 2 in bar, 200 mm, with a knob | Spans both rails |
| Paper | stick-on, 112 x 51 mm | On the middle of the block's underside |

Not drawn: the screws in the stops and rails (countersunk below the
rails' tops, or the block catches them).

## Using it

Plane the stock's face before each slice comes off the veneer plane, and
lay that face down here, so the lapping takes off only the sawn side.
Start at 80 grit and finish at 150 or finer; change the strips under the
rails if the finer paper is a different thickness. A scraper or a plane
with a board across its sole can ride the same rails and is faster in
cherry and walnut.

**A block and a pair of rails for each grit.** Each set carries its own
paper, on the block and under its rails, so nothing is peeled off to
change grit. Every set finishes at its rails' steel thickness, which
leaves the finer paper nothing to cut, so put one layer of masking tape
(about 0.1 mm; measure it) on top of the coarse set's rails. The coarse
set then stops that much thick and the fine set takes the scratches out
on the way down to size.

**Or one railed set, and the finer grits by hand.** The coarse set on
its rails does all the thicknessing. Finer paper takes off a few
hundredths of a millimetre at most, so a flat block without rails will
not change the thickness enough to measure; the risk is rounding the
sheet's edges and ends, so use a block wider than the sheet and keep it
flat. Simpler still, leave the fine sanding until the veneer is glued
down: only its thickness matters before then.

**The rails may not need screws.** Grit on plywood grips harder than a
smooth block on smooth steel, so a loose rail should stay put under the
block, and loose rails can be set closer for a narrow sheet. Try it
first. They must lie flat: a strip that curled when it was cut rocks
under the block. Draw a pencil line along each so a moved rail shows.
If they creep, pin each end with a brad set below the surface, not with
double-sided tape, whose thickness would not cancel.

Move the far stop to suit the sheet. For a sheet narrower than 4 in,
nothing changes; for a longer one, the base and rails get longer.

## Where the numbers came from

The 4 x 12 in sheet is what the veneer plane makes. The rail and stop
thicknesses are the nominal gauges of hardware-store steel sheet, listed
in the veneer plane's README. The paper's thickness is a guess. The bow
is a bar on two supports under a load at its middle.

The test places the block at the middle and both ends of its run and
checks nothing meets and that it runs off the veneer past each stop;
checks the paper's face is the rails' thickness above the base, that the
paper stops short of the rails and covers the veneer, and that the stops
are under it; and checks the bow for the three blocks.
