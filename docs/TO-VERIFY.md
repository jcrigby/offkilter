# To be verified

Choices made for the Missing Piece lid that stand until something
made or cut says otherwise. The owner asked for this file
(2026-12-05). Each line says what was chosen, what would test it and
what changes if it fails. Move a line to the bottom with its result
when it is tested; `docs/HANDOFF.md` has the story behind each.

## Open

| what stands | chosen by | how it gets tested | if it fails |
|---|---|---|---|
| **1/2 in between lids on the grid** in the 24-lid plan (`MARGIN` in `examples/lid-sizes/build.py`), 1/4 in at the least once the lids are nudged | the owner, 2026-12-05: first "is 1/4 enough? ... let's make it 3/8 and verify that", then 1/2 in to go with a 1/8 in nudge | glue up a piece of an array and slice two lids apart where the margin is 1/4 in: is there kerf, and enough left on each side to trim to the square? | change `MARGIN` and rebuild; 3/8 in with a 1/16 in nudge saws 19 fewer tiles and leaves 95 slivers |
| **9 mm tile edge** (43 mm across) on the 3.75 in lid | the owner likes 3.75 in; 9 mm "needs a 3D print to validate" | print `examples/lid-sizes/out/lid_sample.stl` and hold it: the lid at full height with three tiles out and one of them loose | `CHOSEN` in `build.py` and `SIDE, EDGE` in `sample.py`; the lid pages at 8.5 and 9.5 are in `out/lids.pdf` |
| **Rounded-over top edges, 0.6 mm** | carried over from the line sample the owner found useful; the radius is not the owner's number | the same print | `ROUND` in `sample.py`; past about 0.6 the sample cannot be built at this edge (the tiling stops at a 1.14 mm gap) |
| **Solid wood, 1/4 in** | the owner, 2026-12-05: "let's go solid and we will switch to ply if we need to" | saw tiles and see whether the 3.3 mm necks survive sawing, sanding and handling | the owner's own plywood, 0/90/90/0 from 1/16 in veneer (HANDOFF) |
| **Grain turned for the necks** (tile 36.1 mm along the grain, 42.9 across) | a rough rank of mine, `effective` in `build.py`: no neck under 8 mm lies closer than it must to across the grain | the same sawing: which necks break, if any | the other layouts and their numbers are in `examples/lid-sizes/README.md` |
| **Seam tiles sawn once and split before the glue-ups** on the middle of the margin, 35 of them | the owner, 2026-12-05 | the first two arrays: do the parts go down in the right place without their other half to sit against, and do the small ones (three under 60 mm2) survive? | make those tiles once for each array instead: 37 more to saw |
| **Lids nudged up to 1/8 in from the grid** to leave fewer pieces under 60 mm2 (63, where the grid has 125); the margin runs 1/4 to 3/4 in | the idea and the 1/8 in are the owner's, 2026-12-05; the 60 mm2 is mine | the first array: is trimming to squares that are not on a grid a nuisance, and do the slivers that are left matter? | `NUDGE` and `TINY` in `build.py`; 0 is the plain grid |
| **Ocooch 1/4 x 4 x 24 in boards, 30 tiles a board** with 4.5 mm between tiles along and 5.3 across | the owner chose the boards, 2026-12-05; the spacing is mine, to make fifteen fit a row | a board in hand: is it 4 in wide, and is 4.5 mm enough to saw in and turn round? | `BOARD`, `ROWS`, `ALONG` in `build.py`; fourteen a row gives 7.4 mm and 28 a board |
| **Three greys with one gap in twelve alike both sides** | three shades were asked for; the tiling needs four to keep all neighbours apart | the owner's eye on `out/plan_grey.pdf`, and then real wood | a fourth shade leaves none alike |
| **The printer shrinks 0.4 % along X and 0.13 to 0.19 mm along Y** | one print, `examples/tile-gauge`, 2026-12-03 | the second calibration plate, drawn and not sent | `SCALE` in `examples/tile-gauge/build.py` |

## Verified

Nothing yet.
