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
| **3 1/4 in lid, a 3/16 in frame, the tile scaled to a 6.9 mm edge** (33.2 mm across) in the 2 7/8 in window | the owner, 2026-12-05, after holding the print of the 3.75 in lid; the tile is "just scale it down" for now | print `examples/lid-sizes/out/lid_sample.stl` (redrawn, not sent) and hold it | `LID`, `BEZEL`, `EDGE` in `build.py` and `sample.py` |
| **The frame butt-joined from 1/4 in sticks, not mitred**: two sides 3 1/4 in, two ends 2 3/4 in between them; **then its window routed** 1/16 in wider all round, leaving 3/16 in sides and round corners, to look cut from one piece | the owner, the same day; butt-joined so a later lid's field and short ends can slide between the long sides | make one | `frame()`, `STICK`, `BEZEL` in `build.py` |
| **The frame 1/4 in tall, a 1/8 in floor let wholly into it, the field's tiles 1/8 in and flush with the frame** | the owner, 2026-12-05; they said the floor is inset 1/16 in *and* that the field is flush, which 1/8 in tiles cannot both do, and flush is my pick | the next print; the owner's word on which they meant | `INSET` in `build.py`: 1/16 in puts the field 1/16 in under the frame's top. The rabbet for the floor is not designed |
| **The three tiles out of the field 3/16 in**, two of them glued on top of the field and fastened through to the mechanism | the owner, the same day: thicker "to make them more substantial and easier to manipulate" | the next print, which has two standing on the field | `LOOSE` in `build.py`; where the two sit and how far they are turned (`PERCH` in `sample.py`) is my placing |
| **The window's corners 3/32 in round** (a 3/16 in bit), the field's 1.9 mm to keep the 0.5 mm gap | the radius is mine: the owner said "a rounded bit", saw 1/8 in and asked for "a bit tighter" | the owner's bit, and the next print | `CORNER` in `build.py`; the 1/4 in sticks leave wood for up to 0.21 in |
| **0.5 mm gaps everywhere**, between tiles and between the field and the frame | the owner, the same day (0.7 mm before) | the print for the look; sawn tiles for whether a scroll saw holds a line to it | `GAP` in both scripts. At 0.5 the gap is about a blade's kerf, which was the reason for sawing tiles one by one |
| **Three layers of 1/16 in veneer for the 3/16 in tiles** (the field's 1/8 in stock is not said: two veneers, or solid) | the owner, the same day; they went to Rockler for veneer to try the stack, the cutting, the glue-up and the sawing | that experiment: do the 2.58 mm necks survive sawing, sanding and handling (they are now 3.2 mm deep in the field and glued down), and which way should the middle layer's grain run? | a change to the tile's shape, which the owner is open to; solid 1/4 in was the choice before |
| **The tile's shape, only scaled**: necks of 2.58 mm | the owner: "open to modification to shape to deal with the skinny neck problem but for now just scale it down" | the same experiment | a wider gap or rounding does little (README, the necks); the shape itself would have to change |
| **Rounded-over top edges, 0.4 mm** | the first print's 0.6, scaled with the tile; neither radius is the owner's number | the next print | `ROUND` in `sample.py` |
| **Grain turned for the necks** (tile 27.9 mm along the grain, 32.9 across) | a rough rank of mine, `effective` in `build.py`: no neck under 8 mm lies closer than it must to across the grain | the same sawing: which necks break, if any | the other layouts and their numbers are in `examples/lid-sizes/README.md` |
| **Seam tiles sawn once and split before the glue-ups** on the middle of the margin, 30 of them | the owner, 2026-12-05 | the first two arrays: do the parts go down in the right place without their other half to sit against, and do the small ones (two under 35 mm2) survive? | make those tiles once for each array instead: 32 more to saw |
| **Lids nudged up to 1/8 in from the grid** to leave fewer pieces under a tenth of a tile, 35 mm2 (52, where the grid has 135); the margin runs 1/4 to 3/4 in | the idea and the 1/8 in are the owner's, 2026-12-05; the tenth is mine | the first array: is trimming to squares that are not on a grid a nuisance, and do the slivers that are left matter? | `NUDGE` and `TINY` in `build.py`; 0 is the plain grid |
| **The sawing pattern on a 4 x 24 in blank, 36 tiles** with 6.0 mm between tiles along and 11.9 across | a holdover of mine: the size was Ocooch's 1/4 in boards', which the veneer stack replaces | the owner's first glued-up blank: what size is it? | `BOARD`, `ROWS`, `ALONG` in `build.py`; two rows fit a 3 in blank with 3.5 mm between |
| **Three greys with one gap in twelve alike both sides** | three shades were asked for; the tiling needs four to keep all neighbours apart | the owner's eye on `out/plan_grey.pdf`, and then real wood | a fourth shade leaves none alike |
| **The printer shrinks 0.4 % along X and 0.13 to 0.19 mm along Y** | one print, `examples/tile-gauge`, 2026-12-03 | the second calibration plate, drawn and not sent | `SCALE` in `examples/tile-gauge/build.py` |

## Verified

| what was tested | how | result |
|---|---|---|
| 9 mm tile edge on a 3.75 in lid, 1/4 in thick, 0.7 mm gaps, no frame | printed (jcrigby/offkilter#154) and held overnight, 2026-12-05 | not kept: the owner wants a frame, a smaller lid and tile, thinner stock and narrower gaps (the first lines above) |
