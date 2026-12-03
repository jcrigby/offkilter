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

## The tiles drawn apart, to saw one by one

[`out/tiles.pdf`](out/tiles.pdf), for the 3.75 in lid at 9 mm
(`CHOSEN` in the script). The owner's reasoning (2026-12-03): sawn
from one sheet, the gap between two tiles is the blade's kerf, about
0.4 to 0.5 mm, and cannot be the design's 0.7 without sanding every
edge. Sawn one by one, each tile is cut to its own line and the gap
is the drawing's. All from the same stock, the grain along each
tile's longest size; since the tiles sit in the lid turned every
which way, the grain of neighbours never lines up.

- Every tile is the same shape the same way up (the Spectre is one
  tile, never turned over), so the pattern is one outline many times:
  43.06 mm long, 35.25 across the grain, 7 mm apart, 20 to a Letter
  sheet on its side. The bar at the top is 100 mm, to check the
  print, and shows the grain's way: lay it along the board.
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
- Not checked: which of the tile's necks lie across the grain when
  it runs this way. Experiment E in
  `docs/briefs/missing-piece-experiments.md` finds out by breaking one.
