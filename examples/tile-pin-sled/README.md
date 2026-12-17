# A pin-router sled for the Spectre tile

The Missing Piece lid's tile, cut out by hand, all the way round, one
to one. It replaces the [pantograph](../tile-pantograph/) as the hand
method: there is no linkage, only a printed sled and a pin over a bit.

The owner's idea (2026-12-17), after the
[dome router](../dome-router/): "Assume router is in table. Pin is in
arm above. An upside down sled ... could guide the piece all the way
around."

```sh
cargo build --release -p ok-mcp
python3 examples/tile-pin-sled/build.py          # a minute and a half
cargo test -p ok-render --test tile_pin_sled     # what CI runs
```

![The sled on a router table under a plywood arm: a square printed plate with four knobs, the tile's outline as an island in a channel in its top, a pin from the arm standing in the channel](out/close.png)

Nothing here is built, and nothing is queued to print.

![The whole fixture on a table: a plywood beam on a two-layer post at one end, the pin holder under its other end over the sled](out/machine.png)

The arm and its post clamp to an existing router table. Everything
that has to be accurate is in the three prints.

![The sled from above: a square plate, a knob at each corner, the tile's outline in the middle as an island with a channel round it, and a straight lead-in from the channel to the right-hand edge](out/sled_top.png)

## How it works

![A section through the pin and the bit: the pin from the holder above stands in the channel in the sled's top, against the island; straight below it the bit comes up through the table and the blank, its tip in a groove in the sled's underside](out/section.png)

- **The router hangs under a table**, its 3/32 in bit standing up
  through it.
- **A 3/32 in pin hangs from an arm**, dead over the bit.
- **The sled goes between them, blank side down.** The blank is taped
  to its underside and slides on the table. Sunk in its top is a
  channel round an island, and the island is the tile, full size.
- **The pin rides in the channel against the island**, so the bit,
  straight under the pin, goes round the tile.

A pin router's trouble is the end of the cut, when the piece comes
loose. Here the tile and the waste are both taped to the sled, so
nothing comes loose until the sled is lifted off and the tape peeled.

Three more things follow from the lay-out:

- **The bit is never in the open during the cut.** It comes in under
  the sled's edge along a lead-in and its tip runs in a groove in the
  underside.
- **A slip cuts waste, never the tile.** The channel is 1 mm wider
  than the pin. Off the island, the bit moves away from the tile. Go
  round again and it is gone.
- **The island can be checked against a tile.** It is the tile's own
  outline, so a good tile, or the [tile gauge](../tile-gauge/)'s
  positive, sits on it edge to edge.

## Why the pin is as thin as the bit

A pin fatter than the bit wants an island smaller than the tile, by
half the difference all round. The tile's necks are 2.6 mm wide. A
1/4 in pin over this bit would want the island drawn in 2 mm a side,
and it would be in pieces. So the pin is the bit's size, the island
is the tile, and nothing is offset.

## Why 3/32 in, and what 1/8 in would do

The lid's drawings round the tile's four inside corners to 2.43 mm
across: a 1/8 in bit, scaled down with the tile. A 3/32 in bit
(2.38 mm) is the widest that cuts them as drawn.

| bit | inside corners | the 0.5 mm gap there |
|---|---|---|
| 3/32 in | as drawn | 0.50 |
| 1/8 in | 0.28 mm proud | 0.22 |

A 1/8 in bit is stiffer and comes on a 1/4 in shank. Making it an
option means redrawing the lid's tile for it, with the outside corners
rounded to match. That is on the list in
[`docs/HANDOFF.md`](../../docs/HANDOFF.md), not done.

## Measure these first

| what | in the model | how to check |
|---|---|---|
| the bit | 3/32 in (2.381), on a 1/8 in shank. **Not bought.** The Colt needs a 1/8 in collet or a reducing sleeve | callipers; `BIT` |
| the pin | 3/32 in drill blank, the bit's own size or a hair under | callipers; `PIN` |
| the stock | 5/32 in (3.97) | callipers on the glued-up blank; `THICK` |
| the printer's shrink | 0.4 % across the bed, from one print of the tile gauge | hold a printed tile gauge positive on the island; `SCALE` |
| the tape | taken as no thickness | two layers of masking tape and glue are about 0.25 mm: the bit's tip has 0.7 mm of groove to spare |
| the table | a slab with a 25 mm hole, drawn to stand things on | the arm is clamped to yours however it clamps |

## Parts

| part | size | what it does |
|---|---|---|
| sled (print) | 110 x 110 x 10, knobs 18 more | the island and channel on top, the tip's groove underneath, four knobs to hold it by |
| setting block (print) | 25 across, 14 tall, a 2.53 bore | over the bit, the pin let down into it: brings the pin over the bit |
| pin holder (print) | 44 x 24 x 20 | under the beam's end on two screws in slots; the pin slides in it and an M4 screw from the side holds it |
| beam | 3/4 in plywood, 60 x 270 | the arm |
| post | two layers of 3/4 in plywood, 60 x 80 | lifts the beam 38 mm; clamped to the table with it |
| blank | 2 in square of the tile's stock | one tile |
| runners | two offcuts of the same stock, 10 wide | taped under two edges so the sled rides level |

## Using it

1. **Set the pin over the bit.** Router unplugged. Put the setting
   block over the bit. Loosen the holder's screws, let the pin down
   into the block's bore, tighten the screws, lift the pin and take
   the block away.
2. **Set the pin's depth**: 4 mm into the channel, 1 mm off its floor.
3. **Tape the blank under the sled.** Masking tape on the blank and
   on the sled, glue between. Centre it by eye: 3 mm either way is
   fine. Tape the two runners under the edges the same way.
4. **Set the bit's height** for the first pass: half the stock.
5. **Bring the sled in from the side** with the lead-in's mouth toward
   the pin, until the pin is against the island.
6. **Go round**, keeping the island against the pin, feeding against
   the bit's turning. Back out along the lead-in.
7. **Raise the bit** to 1/32 in over the stock and go round again.
8. **Lift the sled off and peel.**

## What the numbers say

- **With the pin against the island the bit is on the outline**
  everywhere, within 0.004 mm of the drawn path at 1771 places, and
  there is no point of the outline it cannot reach.
- **A pin off the bit's axis costs the tile that much.** 0.1 mm off,
  with the sled turned as it goes round, is up to 0.1 mm into the
  tile in one place and 0.1 left on it in another. If the sled were
  never turned, the error would only move the whole tile. So the
  setting block's fit is what the tile's accuracy rests on, with the
  print's.
- **The print is the pattern.** Whatever the island is off by, every
  tile is off by. The pantograph divided its pattern's error by
  three; this does not.

## To verify

These are in [`docs/TO-VERIFY.md`](../../docs/TO-VERIFY.md):

- whether tape holds a 33 mm tile against the bit, and peels off
  without breaking a neck;
- whether two passes are right for 5/32 in of three-ply;
- which face goes against the sled, and an upcut or a downcut bit;
- how close a printed island comes to the tile.

## Where the numbers came from

- The tile is `examples/lid-sizes`' own: a 6.9 mm edge, the leaning
  half ellipse, 0.5 mm gaps, 5/32 in thick.
- The printer's 0.4 % is the tile gauge's first print.
- Everything else (the plate, the grooves, the slack, the arm) is
  drawn here for the first time, and the test holds it together:
  clearances, the plate left between the two grooves, the holder
  passing the knobs however the sled is turned.
