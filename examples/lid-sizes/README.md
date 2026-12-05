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

## Thirty-six lids from one plan

[`out/plan.pdf`](out/plan.pdf): the owner's batch idea (2026-12-04)
mapped. Six by six lids of 3.75 in are laid on one continuous tiling,
1/4 in between them everywhere (`MARGIN`), and glued up as four
arrays of three by three. The tiling never repeats, so no two lids
are alike; and a tile on the line between two lids of one array is
glued whole across it and split by the saw that parts the lids, so
neither lid wastes its other half.

| | tiles |
|---|---|
| inside one lid | 349 |
| reach two or more lids of one array: the saw splits them | 205 |
| reach two arrays: sawn twice, one for each | 63 |
| reach four arrays, at the middle: sawn four times | 1 |
| in the plan | 618 |
| to saw (171, 171, 169 and 173 an array) | 684 |
| for 36 lids made singly | 900 |

That is 19.0 tiles a lid against 25. A tile that reaches two arrays
is not shared between them, since that would mean cutting it before
either array is glued and keeping its halves apart; it is made once
for each. The map is to scale, not full size.

[`out/plan_grey.pdf`](out/plan_grey.pdf) is the same 36 as a buyer
would see them: each lid cut off at its square, its gaps black and
its tiles in the three greys, columns A to F and rows 1 to 6. One
shading runs over the whole plan. Three shades cannot keep every
pair of neighbours apart, and on 618 tiles every shading cannot be
tried, so this one is annealed from seeded starts: 129 of the 1616
gaps (2.9 of 50.7 m) have the same shade both sides. Four shades
would leave none (`scheme` `four_map`).

Both maps and the grey lid are drawn from `spectre_layout`, the
tiling as flat outlines: the plan's 618 tiles take two seconds,
where building them as solids to export and trace back took eight
and a half minutes.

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
- The wood is strips 1/4 in thick and 1 13/16 in wide (46.04 mm),
  the grain along them: slices off the edge of an 8/4 cherry board,
  which the seller surfaces to 1 13/16 (the owner's choice,
  2026-12-04; no band saw, so no resawing). The dashed lines are the
  strips' edges: cut the paper along them and lay each on its strip.
  Six tiles to a strip of the page, four strips a sheet; a tile every
  43.1 mm, so the lid's 25 take 42 in of strip.
- The tile lies with the grain where its thin necks do best (below):
  36.1 mm along the grain and 42.9 across, which leaves 1.56 mm of
  strip each side.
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
