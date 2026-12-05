# Lid sizes: the Missing Piece lid on paper

The owner held the first printed tile (`examples/tile-gauge`, edge
10.56 mm, 51 mm across) and found it larger than they would like.
This is the cheap way to choose: each page of
[`out/lids.pdf`](out/lids.pdf) is one square lid at full size with the
leaning half-ellipse tile at one edge length. Print at 100 % on
Letter, check the dimensioned side with a ruler, cut the square out
and lay it on the box.

```sh
cargo build --release -p ok-mcp
python3 examples/lid-sizes/build.py          # needs pypdf, to join the pages
cargo test -p ok-render --test lid_sizes
```

![The 3.75 in lid at a 9 mm edge](out/lid_sizes.png)

| page | lid | tile edge, mm | tile across, mm | pieces in the square |
|---|---|---|---|---|
| 1 | 3.5 in (88.9) | 8.5 | 40.9 | 16 |
| 2 | 3.5 in | 9.5 | 45.7 | 15 |
| 3 | 3.5 in | 10.5 | 50.5 | 13 |
| 4 | 4 in (101.6) | 8.5 | 40.9 | 24 |
| 5 | 4 in | 9.5 | 45.7 | 20 |
| 6 | 4 in | 10.5 | 50.5 | 16 |
| 7 | 3.75 in (95.25) | 9 | 43.3 | 19 |

The first six are what the owner asked for; the seventh is "split the
difference", read as 3.75 in and 9 mm.

What the pages are and are not:

- The tile is the stick sled's: half-ellipse edges of bulge 0.4, a
  0.7 mm gap, inside corners rounded as a 1/8 in bit leaves them.
- The lid is shown trimmed to its square, so the pieces at the border
  are cut off, and "pieces" counts those part tiles too. With whole
  tiles past the trim line most of these overflow a Letter page.
- Where the tiling sits under the square is the default, not chosen
  for looks or for the fewest cut tiles. That choice comes after the
  size.

## The lid in three greys

[`out/lid_grey.pdf`](out/lid_grey.pdf): the 3.75 in lid at 9 mm as it
would look, at full size, the 0.7 mm gaps black and the tiles light,
medium and dark grey (the owner's asking, 2026-12-04). It is drawn
from the 25 whole tiles (`spectre_layout`) and cut off at the square, so the small
corners of tiles along the border are there; the lid pages above are
drawn from the trimmed lid's bodies, which leave the smallest of
those out. Three shades cannot keep every pair of neighbours apart
on this lid: the script tries every shading and keeps the one with
the least length of gap alike on both sides, which leaves two gaps
so (23 and 12 mm of them).

## Twenty-four lids from one plan

[`out/plan.pdf`](out/plan.pdf): the owner's batch idea (2026-12-04)
mapped. Six lids across and four down, of 3.75 in, are laid on one
continuous tiling (`PLAN`), 1/2 in between them on the grid
(`MARGIN`: the owner's, 2026-12-05, to be checked by slicing one,
[`docs/TO-VERIFY.md`](../../docs/TO-VERIFY.md)), and glued up as four
arrays of six, three lids across and two down (`ARRAY`). Six because
the owner thinks of selling twenty numbered boxes in tranches of
five, made from material enough for twenty-four (2026-12-05): one
lid over in each array. Earlier drawings were of 36 lids, as four
arrays of nine and then three of twelve. The tiling never repeats,
so no two lids are alike; and a tile on the line between two lids of
one array is glued whole across it and split by the saw that parts
the lids, so neither lid wastes its other half.

| | tiles |
|---|---|
| inside one lid | 323 |
| reach two or more lids of one array: the saw splits them | 100 |
| cross a seam between two arrays: sawn once, split in two | 34 |
| cross into all four arrays, at the middle: split in four | 1 |
| to saw | 458 |
| for 24 lids made singly | 600 |

That is 19.1 tiles a lid against 25. A tile that crosses from one
array into another is sawn once and split before the glue-ups, a
part for each array (the owner's thought, 2026-12-05); the first
drawings made such a tile once for each array. The split is on the
red line down the middle of the margin between the arrays, where
both sides are trimmed off anyway, so the margin is room enough for
the cut. The map names the 35 split tiles S1 to S35 and its second
page lists them: the shade, and for each part its array, the lids it
lies in and its size. Three of the 72 parts are under 60 mm2, a
tenth of a tile; they still reach into a lid. The parts placed come
to 122 to 126 an array. Blocks of three by two have the least seam.
The whole plan takes 154, 153 and 151 tiles of the three shades. The
map is to scale, not full size.

**The lids are not quite on a grid.** Each may sit up to 1/8 in
(`NUDGE`) either way from its place, wherever its square cuts the
fewest tiles down to under 60 mm2 (`TINY`), the nearest such place
to the grid; the owner's thought again. Every place in steps of
1/64 in is tried, a lid at a time, since a lid's partial tiles are
its own. 22 of the 24 move, and the lids hold 63 such slivers where
the plain grid has 125. The margin between two lids is then anything
from 1/4 to 3/4 in, and the squares to trim to are the ones the map
draws, not a regular grid: their offsets are in `lid_sizes.json`
under `plan.at`. `NUDGE = 0` is the plain grid.

| margin on the grid | nudge | least margin | slivers under 60 mm2 | tiles to saw | split | split parts under 60 mm2 |
|---|---|---|---|---|---|---|
| 3/8 in | none | 3/8 in | 138 | 441 | 43 | 11 of 88 |
| 3/8 in | 1/16 in | 1/4 in | 95 | 439 | 44 | 12 of 90 |
| 1/2 in | 1/8 in | 1/4 in | 63 | 458 | 35 | 3 of 72 |

The last is the plan as drawn: the wider margin puts more tiles
wholly in the waste between lids, 19 more to saw, and fewer across
the seams.

[`out/plan_grey.pdf`](out/plan_grey.pdf) is the same 24 as a buyer
would see them: each lid cut off at its square, its gaps black and
its tiles in the three greys, columns A to F and rows 1 to 4. One
shading runs over the whole plan. Three shades cannot keep every
pair of neighbours apart, and on 458 tiles every shading cannot be
tried, so this one is annealed from seeded starts: 91 of the 1188
gaps (2.0 of 37.2 m) have the same shade both sides. Four shades
would leave none (`scheme` `four_map`).

Both maps and the grey lid are drawn from `spectre_layout`, the
tiling as flat outlines: the plan's tiles take two seconds,
where building them as solids to export and trace back took eight
and a half minutes.

## A print to hold

![The sample: the lid's tiles as pads with their top edges rounded, and one loose tile](out/lid_sample.png)

`sample.py` writes [`out/lid_sample.stl`](out/lid_sample.stl): the
3.75 in lid at 9 mm with every tile a pad the wood's 1/4 in high on a
1.5 mm base, its top edges rounded over 0.6 mm, three tiles taken
out to show what is under them, and one of the three beside the lid
to turn over in the fingers. The owner asked for it (2026-12-05) to
settle the 9 mm edge, and for the rounding, which the earlier line
sample (`examples/spectre-cauls/gap_sample.py --round`) had shown to
be a fair picture of eased tiles. A first drawing had the pads 3 mm
high, as that sample's were, which would have made the gaps half as
deep as they will be. The plate is 147 x 99 mm and 8.15 high.

Which three is the owner's rule: start at the lower right corner and
take the nearest tiles that are at least six tenths of a tile
(`TAKE`, `COMPLETE`). They are two whole tiles and one the lid's
edge cuts 4 % off, side by side; the one printed beside the lid is
the nearest that is whole. The lid itself has one piece missing and
two loose, so three out is also how it will be met. The tiles come
out of the exported mesh, not the model: each pad is its own closed
shell inside its tile's outline, and the script reads the STL back
through the kernel, which refuses a mesh that does not close.

The roundover is built the way that sample's was, a layer at a time,
each the tile eroded to where the circle stands at that height. The
tiling will not build a gap past 1.14 mm at this edge (the erosion
crosses itself), so the top layer stands 0.22 mm in where the circle
wants 0.27: a twentieth of a millimetre, less than a 0.4 mm nozzle
draws. The loose tile's layers are outlines from `spectre_layout`,
which keeps every erosion in one place. Nothing is scaled for the
printer's 0.4 % of shrinkage: this is for the eye and the hand.

## The tiles drawn apart, to saw one by one

[`out/tiles.pdf`](out/tiles.pdf), for the 3.75 in lid at 9 mm
(`CHOSEN` in the script). The owner's reasoning (2026-12-03): sawn
from one sheet, the gap between two tiles is the blade's kerf, about
0.4 to 0.5 mm, and cannot be the design's 0.7 without sanding every
edge. Sawn one by one, each tile is cut to its own line and the gap
is the drawing's. All from the same stock; since the tiles sit in the
lid turned every which way, the grain of neighbours never lines up.

- Every tile is the same shape the same way up (the Spectre is one
  tile, never turned over), so the pattern is one outline many times.
  The bar at the top is 100 mm, to check the print, and shows the
  grain's way.
- The wood is Ocooch's boards, 1/4 in thick, 4 in wide and 24 long,
  the grain along them (the owner, 2026-12-05; before that the
  pattern was on 1 13/16 in strips sliced off 8/4 cherry). Two rows
  of tiles run along a board, fifteen in a row: 30 tiles a board.
- A page is upright and holds two dashed boxes. Each box is the
  board's full 4 in width and 8 in of its length, so three boxes
  laid end to end cover a board; the tiles stop half a gap short of a
  box's ends, so the spacing carries on across the joins. Cut the
  paper on the dashed lines. The boxes' ends are 6 mm from the
  paper's edge: a printer that cannot print that close loses only
  those two lines, not a tile.
- The tile lies with the grain where its thin necks do best (below):
  36.1 mm along the grain and 42.9 across. That leaves 4.5 mm
  between tiles along the board and 5.3 mm at each edge and between
  the rows, to saw in and turn round.
- 25 are numbered: the whole tiles that reach the 3.75 in square.
  Only 19 pieces show inside it; the tiles at the border overhang and
  are trimmed after the glue-up. The rest of the second sheet are
  spares.
- The line is 0.15 mm wide and is the tile's edge, already half the
  gap inside the tiling's own line. Saw the line away: a cut 0.1 mm
  outside it all round makes the gap 0.5, and 0.1 inside makes it
  0.9.
- The pattern is the saw's only if the top face is the one papered:
  a tile turned over does not fit.

## The necks and the grain

![The tile's necks, each with its width and its angle to the grain](out/necks.png)

Wood splits along the grain, so a neck is weakest when the grain
runs along the line across it (0 degrees in the picture) and
strongest when the grain runs through it (90). The script finds the
necks from the outline. At a 9 mm edge:

| neck | to the grain, as drawn | narrowest across the grain |
|---|---|---|
| 3.3 mm | 77 | 35 |
| 3.3 mm | 43 | 25 |
| 5.5 mm | 53 | 45 |
| 5.5 mm | 23 | 15 |
| 5.9 mm | 21 | 89 |
| 10.7 mm | 43 | 69 |
| 12.9 mm | 11 | 79 |

- The four thin necks are where the lobes hang on, and they point
  four ways, so no way of laying the tile on the board suits them
  all. Counting each thin neck as its width times the sine of its
  angle, a rough rank and not a strength, the worst neck is 2.1 mm
  as drawn, which is the best there is; 1.4 with the tile narrowest
  across the grain (41.5 by 30.5 mm, the pattern before this one);
  1.0 with its longest size along the grain (43.1 by 35.3); and next
  to nothing at the worst, which includes the smallest rectangle
  round the tile (38.0 by 32.2): there a 5.5 mm neck has the grain
  dead along its break.
- The tile's size is a weak lever on the necks. The thinnest neck by
  edge length, with the same gap and rounding: 3.1 mm at 8.5, 3.3 at
  9, 3.5 at 9.5, 3.8 at 10, 4.0 at 10.56, 4.2 at 11, 4.7 at 12. The
  angles to the grain do not change with size.
- None of this is a measured strength. Experiment E in
  `docs/briefs/missing-piece-experiments.md` breaks a tile by hand.
