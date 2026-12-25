# MFT-style bench top, add-ons and connector dogs: design notes

Notes for a small Paulk-style multifunction bench: a dog-hole top cut
from a scrap of birch plywood, add-on tops that layer onto it, and
printed connector dogs to hold them. This is what a design chat worked
out between 23 and 25 December 2026, written down so the next session
starts from it. **There is no `build.py` yet**: nothing here is an
offkilter document, and no regression test checks these numbers. The
checklist in `examples/README.md` is still to do.

The grid is metric and the shop works in inches, so every dimension is
given in mm with the inch figure rounded to the nearest 1/16. Use the
inches to picture and rough-cut parts. Place holes from the template or
a metric tape: 96 mm is 3-25/32 in, and stepping off 3-3/4 in ten times
drifts about 1/4 in.

## 1. The grid

- **Holes:** 20 mm, on a 96 mm square grid. 96 is 3 x 32, so the grid
  sits on the 32 mm cabinet system.
- **What matters is accuracy, not the 96.** The grid is the bench's
  built-in square: dogs in one row give a straight fence line, dogs in a
  perpendicular row put a track at 90 degrees to it. Hole-to-hole error
  wants to stay near 0.1 mm and must not accumulate.
- **The perimeter rows are set in.** On the downloaded Paulk plans the
  outer row on every side sits 32 mm from the edge and so 64 mm from the
  next row (96 - 32). This is the "32 off" the videos mention. It is an
  edge margin, not a hole-to-hole pitch.
- **The edge of the top is a grid line.** A full 96 mm step from the
  last field hole lands on the edge, so something flush with the edge is
  at a known position relative to every hole.
- **Every side is a multiple of 96:** 32 + 64 + field + 64 + 32.
  Paulk's own benches agree: the Smart Bench is reported at 864 x 1824
  and the Big Bench is listed at 2400 x 1152.

## 2. The prototype top

Cut from a 2 x 4 ft sheet of birch plywood with one corner already
used, so about 2 x 3 ft of good material.

| | mm | in |
|---|---|---|
| Finished top | 864 x 576 | 34 x 22-11/16 |
| Holes | 10 x 7 = 70 | |
| Minimum blank | 890 x 600 | 35 x 23-5/8 |

Hole centres from the finished edges:

| Axis | mm |
|---|---|
| Long (10) | 32, 96, 192, 288, 384, 480, 576, 672, 768, 832 |
| Short (7) | 32, 96, 192, 288, 384, 480, 544 |

In inches, the same positions: 1-1/4, 3-3/4, 7-9/16, 11-5/16, 15-1/8,
18-7/8, 22-11/16, 26-7/16, 30-1/4, 32-3/4 along the long axis, and the
short axis ends 18-7/8, 21-7/16.

If the good area is shorter, drop one field row per 96 mm lost:
768 x 576 (9 x 7) or 672 x 576 (8 x 7).

**Order of work:** lay out, bore all the holes, then cut the four edges
with the track saw. Because the holes come first, they define the
edges: reference each cut off dogs in the perimeter row, not off the
sheet's rough edge. The cut line is 32 mm outside the perimeter hole
centres, which is 22 mm (7/8 in) from the dog face. Start the first
hole at least 45 mm in from both rough edges.

A full-size paper pattern for this top exists as a 9-page 11 x 17 PDF
(cover plus 8 sheets, 4 across by 2 down, seams placed between hole
columns). It is a layout and rough-bore guide only; paper stretches.

## 3. Making the holes

- **Template plus bearing bit,** as Ron Paulk does, not a router base.
  The template indexes off holes already cut, with dogs through its own
  holes. Index off two holes, not one, to stop error accumulating and
  lock out rotation.
- **Rough bore first** with a 5/8 in Forstner all the way through,
  against a backer board. That leaves about 2 mm a side for the router.
  11/16 in also works; 3/4 in leaves under 0.5 mm, too little.
- **Bit:** the cutter must be under 5/8 in to enter the rough hole.
  With the template on top that means a 1/2 in diameter top-bearing
  pattern bit, which comes on a 1/4 in shank, about 1 in cut length.
  Top-bearing bits on a 1/2 in shank are 3/4 in or larger and will not
  enter. A 1/2 in shank flush-trim bit (bearing at the tip) only works
  with the template underneath.
- **Rout clockwise** round the inside of each hole and finish with one
  continuous light lap.
- **Template material:** MDF can be hardened with thin CA glue. Flood
  the hole wall, let it cure without accelerator, and make the final
  cut after hardening so the reference wall is cut in hard material.
  Baltic birch or phenolic-faced ply holds an edge better.
- **Printed template:** a 256 mm bed fits a 3 x 3 block of holes at
  96 mm. Walked across the top on dogs, that could be the whole jig.
- **Ruled out:** a printed template stacked over an MDF carrier. A 1 in
  cutter cannot reach through both and the top.

## 4. Add-on tops

Paulk's add-ons (router table, wings) lie **on top of** the bench,
overlapping it, with their holes over the bench's holes and a connector
dog through both layers. The add-on surface is one plywood thickness
above the bench. His add-on dimensions are in paid plans and were not
found, so the rules below are ours.

Every bench built to section 1 has rows at 32 and 96 mm from each edge
and a 96 mm field, so an add-on made to these rules fits the prototype
and a later full-size bench:

- **Width:** a multiple of 96 (384, 576, 864).
- **Holes across the width:** at 96, 192, ... from one side, stopping
  96 short of the other. The add-on's sides then land on grid lines.
- **Overlap, light duty:** 128 mm, catching the bench rows at 32 and 96.
- **Overlap, heavy duty:** 224 mm, adding the row at 192.
- **Rows in the overlap,** from the add-on's inner end: 32, 128, 192.
  That is the bench's edge pattern mirrored (96 then 64).

A loaded wing cantilevered off a 576 x 864 bench can tip it.

## 5. Sheet-breakdown set

For halving a 4 x 8 sheet on the prototype: one cut beam across the
bench and two end extensions. All three lie on the bench, so their tops
are level, the sheet rests only on them, and the blade never reaches
the bench.

**Cut beam, 192 x 1344 (7-9/16 x 52-15/16 in)**

- Crosses the middle of the 864 side, 384 mm past the bench each side.
- Two hole lines 48 mm in from each long edge; trough on the centreline,
  about 12 wide x 6 deep (1/2 x 1/4 in), 48 mm from either hole line.
- Holes at 480, 576, 672, 768, 864 mm from either end: ten in all, four
  dogs needed (both lines at 480 and 864).
- On a later 864-wide bench (9 x 96, odd) the beam sits 48 mm off
  centre. Continuing both lines at 96 mm from 96 to 1248 lets it mount
  on any bench.
- The track sits on the sheet, not the beam, so 3-3/4 in of beam each
  side of the trough is enough for full sheets. For stock narrower than
  the track, a 384 mm wide beam with the trough 96 mm from one edge
  gives the track-side scrap something to sit on.

**End extensions, 384 x 800 (15-1/8 x 31-1/2 in), two**

- Overlap 224 mm, project 576 mm.
- Nine required holes: rows at 32, 128, 192 from the inner end, columns
  at 96, 192, 288 from a side. Four dogs: the outer columns of the 32
  and 192 rows.
- Optional rows continuing the bench grid on the projecting part: 320,
  416, 512, 608, 704 from the inner end.
- A flat panel projecting 576 mm will sag under a sheet: rib it or add a
  drop leg.

**Result:** 2016 mm (79-3/8 in) of support, 212 mm of sheet overhang
at each end, and each cut half balanced about 400 mm inside the end of
its extension. About 0.87 m2 (9.5 sq ft) of plywood beyond the top.

## 6. Connector dogs

**Bought ones (TSO):** the Smart Connect has a 28 mm body for two 15 mm
panels, an M8 knob underneath and a chamfered lip, so its holes need
only a chamfer. The Power-Loc clamps from above with a 5 mm hex key, in
15 to 29 mm and 27 to 44 mm ranges.

**Printed one.** The model is a 3D Builds design in Claude ("MFT
connector dog"), not an offkilter document yet.

| Part | Size | Note |
|---|---|---|
| Sleeve, printed | 19.8 dia | Locates the two holes only |
| Screw | M6 x 45 button head | About 2 x ply thickness + 9 |
| Fender washers, 2 | 30 x 1.5 | Carry the clamp load |
| Recess in the add-on | 35 dia x 5.5 deep | 1-3/8 in Forstner |
| Knob, printed | 46 x 14 | Holds the M6 nut |
| Filler plug, printed | 34.6 head, 5.5 thick | Fills an unused recess flush |
| Stepped dog, printed | 20 post, 18 tall | Shoulder fills the recess |

- **Why a recess and not a chamfer:** three versions with a printed head
  were tested at a 1500 N sustained clamp load against a safety factor
  of 2 and all failed by layers pulling apart (0.55 to 0.96). With steel
  washers the plastic carries no clamp load.
- **Only add-on holes get the recess.** Bench holes stay plain. A
  recessed hole still takes an ordinary dog.
- **Material:** PETG by default. ABS or PLA would work since the
  plastic is not in tension.
- **Printing:** no supports. Sleeve on end, 4 walls, 100% infill; knob
  nut-pocket up, 4 walls, 40%. The stepped dog's shoulder underside is
  a steep cone and may need supports.
- **Not verified:** the final sleeve, knob, plug and stepped dog have no
  stress test. The 19.8 mm fit and the nut pocket are sized by hand.
  Nothing has been built.

## 7. Reference dogs

- Most "20 mm" dogs measure 19.90. TSO's Close Fit is 19.99.
- Bought 23 December: a pair of Pomya aluminium dogs. The long knurled
  body goes in the hole (long enough for two layers), and the stub
  above the collar fits a track saw track's slot, so the track registers
  on the hole grid with no clips. Knurling makes them a poor diameter
  gauge and will wear plywood holes.

## Measure these first

| What | Assumed | How to check |
|---|---|---|
| Birch plywood thickness | 18 mm per layer | Calipers; sets screw length and recess |
| Routed hole diameter | 20.0 | Calipers on a test hole in scrap |
| Printed sleeve fit | 19.8 | Print one, try it in a real hole |
| Dog body diameter | 19.9 to 20.0 | Calipers, several readings |
| Track slot to kerf, Makita | unknown | Fixes where a dog-registered cut lands, so a trough can be placed for it |
| Dog stub height above table | unknown | Tallest stock a dog-registered track can cut |
| Hardware | M6 | Or switch the model to 1/4-20 |

## Where the numbers came from

- Grid, 32 mm edge margin and 864 mm width: the downloaded Paulk plans
  and photos of a finished top.
- Bench sizes: an owner's measurement of the Smart Bench and the
  listing for the Big Bench.
- Dog dimensions and fits: TSO Products' pages for the Smart Connect,
  Power-Loc and Chamfer dogs.
- Everything in sections 4 to 6: derived in the chat from the grid
  rule, not taken from Paulk.
