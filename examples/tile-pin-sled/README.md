# A pin-router sled for the Spectre tile

The Missing Piece lid's tile, cut out by hand, all the way round, one
to one, six to a blank. It replaces the
[pantograph](../tile-pantograph/) as the hand method: there is no
linkage, only a printed sled and a pin over a bit. The fixture clamps
to an existing router table, and the bit is set once.

The owner's ideas (2026-12-17), after the
[dome router](../dome-router/): "Assume router is in table. Pin is in
arm above. An upside down sled ... could guide the piece all the way
around." Then, on seeing the channel run in from the edge: that it
could go on to more outlines, and a lift sheet so the bit is never
adjusted.

```sh
cargo build --release -p ok-mcp
python3 examples/tile-pin-sled/build.py          # nine minutes
cargo test -p ok-render --test tile_pin_sled     # what CI runs
```

![The whole fixture on a table: a plywood beam on a three-layer post at one end, the pin holder under its other end over the sled, a printed plate with a knob at each corner](out/machine.png)

Nothing here is built, and nothing is queued to print.

![The sled from above: a plate with a knob at each corner and six islands, each the tile's outline, three over three; a channel comes in from the right-hand edge to the bottom right island, and short ways join each island's channel to the next](out/sled_top.png)

## How it works

![A section through the pin and the bit: the pin from the holder above stands in the channel in the sled's top, against an island; straight below it the bit comes up through the table and the blank, its tip in a groove in the sled's underside](out/section.png)

- **The router hangs under a table**, its 3/32 in bit standing up
  through it.
- **A 3/32 in pin hangs from an arm**, dead over the bit.
- **The sled goes between them, blank side down.** The blank is taped
  to its underside and slides on the table. Sunk in its top are six
  islands, each the tile full size, on one channel.
- **The pin rides in the channel against an island**, so the bit,
  straight under the pin, goes round that tile.

A pin router's trouble is the end of the cut, when the piece comes
loose. Here the tiles and the waste are all taped to the sled, so
nothing comes loose until the sled is lifted off and the tape peeled.

Four more things follow from the lay-out:

- **The arm is never lifted.** The channel runs out to the plate's
  edge, so the sled slides onto the pin.
- **One channel, six tiles.** From the edge it goes round the first
  island, across to the second where the two are nearest, and so to
  the sixth. The way back out is the way in.
- **The bit is never in the open during the cut.** It comes in under
  the sled's edge and its tip runs in a groove in the underside.
- **A slip cuts waste, never the tile.** The channel is 1 mm wider
  than the pin. Off the island, the bit moves away from the tile. Go
  round again and it is gone.

## The bit is set once

The cut is two passes, and the bit is not touched between them.

| pass | on the table | the bit in the blank | the pin in its channel |
|---|---|---|---|
| first | a sheet of 1/8 in hardboard, a hole in it for the bit | 1.6 mm of the 4.0 | 7.2 of 8.5 mm |
| second | nothing | through, and 0.8 over | 4.0 |

The bit's height is set with the printed gauge: a bridge that stands
over the bit, its underside 4.76 mm off the table. Raise the bit until
it touches. After that the router can be locked for good.

## Why the pin is as thin as the bit

A pin fatter than the bit wants an island smaller than the tile, by
half the difference all round. The tile's necks are 2.6 mm wide. A
1/4 in pin over this bit would want the island drawn in 2 mm a side,
and it would be in pieces. So the pin is the bit's size, each island
is the tile, and nothing is offset. A good tile, or the
[tile gauge](../tile-gauge/)'s positive, sits on an island edge to
edge.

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
| the lift sheet | 1/8 in hardboard, 3.175 | callipers; `LIFT`. Anything from 2 to 3.5 mm does: the script checks the passes and the pin |
| the printer's shrink | 0.4 % across the bed, from one print of the tile gauge | hold a printed tile gauge positive on an island; `SCALE` |
| the tape | taken as no thickness | two layers of masking tape and glue are about 0.25 mm: the bit's tip has 0.7 mm of groove to spare |
| the table | a slab with a 25 mm hole, drawn to stand things on | the arm is clamped to yours however it clamps |

## Parts

| part | size | what it does |
|---|---|---|
| sled (print) | 190 x 150 x 13, knobs 16 more | six islands on one channel on top, the tip's groove underneath, four knobs to hold it by |
| setting block (print) | 25 across, 14 tall, a 2.53 bore | over the bit, the pin let down into it: brings the pin over the bit |
| height gauge (print) | a bridge 40 x 12, 4.76 under it | the bit is raised to touch it, once |
| pin holder (print) | 44 x 24 x 35 | under the beam's end on two screws in slots; the pin slides in it and an M4 screw from the side holds it |
| beam | 3/4 in plywood, 60 x 340 | the arm |
| post | three layers of 3/4 in plywood, 60 x 80 | lifts the beam 57 mm; clamped to the table with it |
| lift sheet | 1/8 in hardboard, bigger than the sled's travel, a hole for the bit | under the sled for the first pass |
| blank | 128 x 72 mm of the tile's stock | six tiles |
| runners | two offcuts of the same stock, 10 wide | taped under two edges so the sled rides level |

## Using it

Once:

1. **Set the bit's height.** Stand the height gauge over the bit and
   raise the bit until it touches. Lock the router.
2. **Set the pin over the bit.** Router unplugged. Put the setting
   block over the bit. Loosen the holder's screws, let the pin down
   into the block's bore, tighten the screws, lift the pin and take
   the block away.
3. **Set the pin's depth**: 4 mm into the channel with the sled on
   the bare table. Tighten its screw.

For each blank:

4. **Tape the blank under the sled.** Masking tape on the blank and
   on the sled, glue between. Centre it by eye: 3 mm either way is
   fine. The two runners stay taped under the edges.
5. **Lay the lift sheet on the table.**
6. **Slide the sled on from the left**, the channel's mouth toward
   the pin, until the pin is against the first island.
7. **Go round each island in turn**, keeping it against the pin and
   feeding against the bit's turning; cross to the next where the
   channel does. After the sixth, come back the way you went in.
8. **Take the lift sheet away** and do it again.
9. **Lift the sled off and peel.**

## What the numbers say

- **With the pin against an island the bit is on the outline**
  everywhere, within 0.004 mm of the drawn path at 1771 places, and
  there is no point of the outline it cannot reach.
- **The ways between islands touch no tile.** Each joins two tiles
  where they are nearest, 8.4 mm apart at the least, and passes every
  other tile by more than a millimetre.
- **A pin off the bit's axis costs the tile that much.** 0.1 mm off,
  with the sled turned as it goes round, is up to 0.1 mm into the
  tile in one place and 0.1 left on it in another. If the sled were
  never turned, the error would only move the whole tile. So the
  setting block's fit is what the tile's accuracy rests on, with the
  print's.
- **The print is the pattern.** Whatever an island is off by, its
  tiles are off by. The pantograph divided its pattern's error by
  three; this does not. Six islands are six patterns: tiles from one
  plate are not copies of each other until the islands are checked.

## To verify

These are in [`docs/TO-VERIFY.md`](../../docs/TO-VERIFY.md):

- whether tape holds a 33 mm tile against the bit, and peels off
  without breaking a neck;
- whether two passes at these depths suit 5/32 in of three-ply;
- which face goes against the sled, and an upcut or a downcut bit;
- how close a printed island comes to the tile, and the six to each
  other.

The grain runs along x, the long way of the blank and the way the
channel comes in: `examples/lid-sizes` found the tile as
`spectre_tile` draws it, grain along its x, the best way for the
four thin necks, and the islands are that outline unturned. The face
taped to the sled is the face that shows in the lid: the tile is
never turned over, and seen from above an island turns the lid's
way. Neither is drawn on the sled.

## The machine pulled apart

![The pin-router sled pulled apart, every part named](out/exploded.png)

`exploded.py` draws it from `build.py`'s sizes (the owner asked,
2026-12-17, for "the same thing for the pin piece cutout router" as
the lid's exploded stack): top to bottom the arm, the pin holder and
pin, the sled, the blank with its runners, the lift sheet, the table
with the post, the setting block and the height gauge on it, and the
router under it. The router and the lift sheet are not in the model
and are drawn only to name them; the clamps are not drawn.

## The plate cut through

![The one-tile sled cut through square to the island's side: 13 mm of plate, the 8.5 mm pin channel (3.39 wide) in the top, the 1.5 mm tip groove (4.20 wide) in the underside, 3 mm between them; the pin against the island, the bit's tip 0.8 mm into the groove, the blank taped under](out/plate_section.png)

`plate_section.py` draws it. The sled prints the way it is used,
cutting face down: the face the blank is taped to is the bed's, the tip
groove is open at the bed, the 3 mm over it bridges 4.2 mm, and the
channel opens upward. No supports.

## The first print: one tile

![The one-tile sled](out/sled_one.png)

`one.py` writes [`out/sled_one.stl`](out/sled_one.stl): the same
island, channel, grooves and 0.4 % on a 130 x 110 mm plate, the
smallest whose knobs the pin holder still clears. It is for one
tile from scrap, to try the tape and the two passes, and to check
the gap: the tile should sit in an empty place of the 3.25 in lid
print (jcrigby/offkilter#155) with the same 0.5 mm all round as the
printed tiles beside it. The setting block, pin holder and height
gauge are `build.py`'s.

## Where the numbers came from

- The tile is `examples/lid-sizes`' own: a 6.9 mm edge, the leaning
  half ellipse, 0.5 mm gaps, 5/32 in thick.
- The printer's 0.4 % is the tile gauge's first print; its bed is
  256 mm, and six tiles make a 190 x 150 plate.
- Everything else (the plate, the grooves, the slack, the arm) is
  drawn here for the first time, and the test holds it together:
  clearances, the plate left between the two grooves, the holder
  passing the knobs however the sled is turned.
