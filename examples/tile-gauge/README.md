# A positive and a negative of the Spectre tile, to measure the printer

The owner's lid tiles are to be scroll-sawn and checked in a printed
go/no-go gauge ([the brief](../../docs/briefs/missing-piece-scroll-saw.md)).
A printed outside comes out a little big and a printed hole a little
small, so before a gauge means anything the printer has to be
measured. This is that print, at the owner's asking on 2026-12-03:
the shape itself both ways round, with places a micrometer sits on.

```sh
cargo build --release -p ok-mcp
python3 examples/stick-sled/build.py        # the tile, which this reads
python3 examples/tile-gauge/build.py
cargo test -p ok-render --test tile_gauge   # what CI runs
```

![A plate with the tile's pocket through it and the tile lying in the pocket, two rectangular slots beside it, and an L-shaped block](out/tile_gauge.png)

Nothing here is printed. It is not the gauge and not the standard:
both come after this print's numbers.

## The three pieces

All 6.35 mm (1/4 in) thick, flat on the bed, no supports. Each is
cut with the print's number, `P2` for the second, and the plate with
`X->` along the side that lay along the bed's X and a name by each
slot: `S1` is 10 along X and 20 along Y, `S2` 20 along X and 10
along Y.
[`plate.stl`](out/plate.stl) is all three laid apart, 151 x 104 mm on
the bed, to print in one go. In PLA, which is what the print queue
slices for: the two numbers found are then PLA's, and the gauge is
printed in PLA too.

| piece | file | what it is |
|---|---|---|
| the positive | [`positive.stl`](out/positive.stl) | the tile as the [stick sled](../stick-sled/) has it: a 10.56 mm edge, each edge in by 0.35 for the 0.7 mm gap. Dots in its top mark where to measure |
| the negative | [`negative.stl`](out/negative.stl) | a plate 95 x 58 with the tile's pocket through it, 0.10 mm off the tile all round, and two slots 10 x 20, one each way |
| the L | [`l_gauge.stl`](out/l_gauge.stl) | two arms 40 long and 10 wide, one along X and one along Y, each cut with its letter |

## Measuring

Measure half way up the thickness, not at the bottom: the first
layers are squashed wider. Write down which way the pieces lay on
the bed; X and Y are not always alike.

**1. The L, with the micrometer.** Four sizes: 40 and 10 in X, 40
and 10 in Y. Two sizes each way tell two things apart. If a printed
size reads `e10` over at 10 mm and `e40` over at 40 mm, then

- the scale is off by `(e40 - e10) / 30` per millimetre, which is
  put right in the slicer (shrinkage);
- what is left, `e10` less ten times that, is the same on every
  size: half of it is what an outside grows a side. That is
  `COMP_OUT`.

**2. The tile, with the micrometer.** A curved edge has no flat to
measure across, but in three directions the tile's two outermost
points are straight across from each other, so flat anvils sit
square. **Each is the largest size near it, not the smallest:**
turned 2° either way the tile reads 0.03 mm less, and 6° reads 0.2
less. A micrometer's squeeze turns the tile toward the smaller
reading, so rock the tile a little and take the largest number, with
a light touch, or use callipers. Each pair has its dots beside both
places:

| dots | across, mm | the anvils' direction on the bed |
|---|---|---|
| one | 44.580 | 120.6° from X |
| two | 50.643 | 6.3° |
| three | 43.350 | 151.3° |

Each should read its size plus twice `COMP_OUT`, if the L was right
about the printer. If the tile reads differently from the L, the
printer treats curves differently from straight walls, and the
tile's own numbers are the ones to use.

**3. The thickness,** anywhere: 6.35.

**4. The slots.** A micrometer does not measure an inside. Use the
callipers' inside jaws on the 10 and the 20, each way; or put the
L's 10 mm arm in a 10 mm slot and find the feeler gauge that just
goes in beside it. What a hole is under, halved, is `COMP_IN`.

**5. The fit.** Put the tile in its pocket, dots up. Drawn, there is
0.10 mm all round. Then turn the tile over and try again: it should
not go in. The tile is one-handed, and this is the quickest way to
see it.

## The first print (2026-12-03, PLA, jcrigby/offkilter#149)

The owner's readings of the tile: 44.18, 50.40 and 43.11, which are
0.40, 0.24 and 0.24 under. That cannot yet be told apart from the
tile turning under the anvils, which this README first said it would
not do: the readings are what the drawn tile gives turned 10°, 6°
and 6°. The L's four sizes, which are flats and cannot turn, are the
ones that say what the printer does.

The L, by the owner's callipers:

| | drawn | read | |
|---|---|---|---|
| along X: the X arm's length | 40 | 39.90 | 0.10 under |
| along X: the Y arm's width | 10 | 9.96 | 0.04 under |
| along Y: the Y arm's length | 40 | 39.84 | 0.16 under |
| along Y: the X arm's width | 10 | 9.87 | 0.13 under |

So outsides print small, not big. Along X it is mostly shrinkage,
0.2 %, with 0.01 a side besides; along Y mostly a constant 0.06 a
side, with 0.1 % of shrinkage. Two sizes an axis, each read to 0.01
with callipers good to 0.02 or so, do not carry that split far: what
is safe to say is that a 45 mm outside comes out 0.11 under along X
and 0.17 along Y. The tile's readings were 0.24 to 0.40 under, so
about half of that was the tile turning.

The slots, by the callipers' inside jaws:

| | drawn | read | |
|---|---|---|---|
| along X: the slot long that way | 20 | 19.86 | 0.14 under |
| along X: the other's width | 10 | 9.95 | 0.05 under |
| along Y: the slot long that way | 20 | 19.83 | 0.17 under |
| along Y: the other's width | 10 | 9.81 | 0.19 under |

**The fit:** the tile drops into its pocket dots up and will not go
in turned over.

**What it comes to.** Outsides and holes are both small. A wall
printed too fat makes outsides big and holes small, so this is not
that: it is the whole print shrinking.

- Along X the four outside and inside sizes fit a shrinkage of 0.4 %
  with 0.015 mm a side over, which is nothing.
- Along Y they fit nothing simple: every size is 0.13 to 0.19 under,
  the 10s as much as the 40. Shrinkage would make the 10s a quarter
  of the 40. Not explained. Inside jaws read small on a printed
  slot, which may be part of it, but the X arm's outside width, 9.87,
  is not an inside.
- The tile and its pocket shrank together, so the fit came out as
  drawn. But both are about 0.15 to 0.2 mm small across the tile,
  and a pocket that much small takes up the whole 0.10 clearance: as
  a gauge it would turn away good tiles.

**The second print** is therefore drawn 0.4 % bigger across the bed
(`SCALE`), with `COMP_OUT` and `COMP_IN` still at nothing, and
labels at the owner's asking: `P2` on every piece, `X` and `Y` on
the L's arms, `X->` and the slots' names on the plate. Measured the same way, X should read true and Y
will show whether its 0.13 to 0.19 was real.

## Then

Put the numbers in `SCALE`, `COMP_OUT` and `COMP_IN` at the top of
`build.py` and run it again: everything is drawn that much bigger
across the bed, the tile that much smaller a side and the pocket and
slots that much bigger. Print again and the sizes
should read true. Those two numbers then go into the gauge.

## Where the numbers came from

| | | |
|---|---|---|
| the tile | the stick sled's `out/sled.json` | the leaning half ellipse, edge 10.56, bulge 0.4, gap 0.7, inside corners rounded to a 1/8 in bit |
| 6.35 thick | the brief | the thicker of the two thicknesses being chosen between |
| 0.10 fit | the brief | its starting value for the go pocket |
| the three pairs | found by `build.py` | every direction is tried in steps of 0.05°; these are the only three where the two points touched are opposite each other |

## What is not done

- **Lettering is single strokes,** digits and a few capitals, cut
  0.6 deep. The version stamp and "show face up" the brief asks for
  belong on the gauge, which is not drawn, and want more letters.
- **No push-out hole is needed:** the pocket goes right through.
- **The no-go pocket, the thickness steps, the stack-sanding insert
  and the sanding sticks** wait for the gauge.
- **Material:** PLA, the owner's choice on 2026-12-03, where the
  brief said PETG or ASA: the queue's template is PLA. The gauge has
  to be the same, since the two numbers belong to a material and a
  printer together. Keep PLA gauges out of a hot car.
