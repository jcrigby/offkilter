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
| **Every tile 5/32 in**: three 1/16 in veneers sanded to halfway between 3/16 and 1/8 in | the owner, 2026-12-05, after seeing 1/8 in field tiles under 3/16 in ones | the Rockler veneer experiment: can a stack be sanded 1/32 in evenly, 1/64 in a face, and does it stay flat? | `THICKNESS` in `build.py` |
| **The frame 1/4 in tall, the field flush with it on a 1/8 in floor let 3/32 in into the frame** | flush and the 1/4 in are the owner's; the 3/32 in follows (they said 1/16 in when the tiles were 1/8 in), and it leaves 1/32 in of floor below the frame, which nobody has looked at | the next print for the top; the box's design for the bottom | `FLOOR`, `INSET` in `build.py`. The rabbet for the floor is not designed |
| **Two tiles glued on top**, fastened through to the mechanism, free to hang over a hole's edge: one in the upper left corner over the frame, the other close to it and over the frame too | the owner, the same day | the next print | how far each laps the frame (19 % and 11 % of its outline), the 1.5 mm between them and their turns (`PERCH`, `APART` in `sample.py`) are mine |
| **The window's corners 3/32 in round** (a 3/16 in bit), the field's 1.9 mm to keep the 0.5 mm gap | the radius is mine: the owner said "a rounded bit", saw 1/8 in and asked for "a bit tighter" | the owner's bit, and the next print | `CORNER` in `build.py`; the 1/4 in sticks leave wood for up to 0.21 in |
| **0.5 mm gaps everywhere**, between tiles and between the field and the frame | the owner, the same day (0.7 mm before) | the print for the look; sawn tiles for whether a scroll saw holds a line to it | `GAP` in both scripts. At 0.5 the gap is about a blade's kerf, which was the reason for sawing tiles one by one |
| **Three layers of 1/16 in veneer** | the owner, the same day; they went to Rockler for veneer to try the stack, the cutting, the glue-up and the sawing | that experiment: do the 2.58 mm necks survive sawing, sanding and handling (they are 4.0 mm deep, and in the field glued down), and which way should the middle layer's grain run? | a change to the tile's shape, which the owner is open to; solid 1/4 in was the choice before |
| **The tile's shape, only scaled**: necks of 2.58 mm | the owner: "open to modification to shape to deal with the skinny neck problem but for now just scale it down" | the same experiment | a wider gap or rounding does little (README, the necks); the shape itself would have to change |
| **The two tiles on top as a lock**: posts 25.7 mm apart in sprung slots, 270 degree stops, meshing only once pushed 3.1 mm apart | the idea is the owner's, 2026-12-06; the pairing, post position, stops and travel are worked out in `examples/lid-sizes/mesh.py` | two printed or sawn tiles on pins in slotted scrap: do they find the way in by feel, with real clearances? | `KIND`, `TRAVEL`, `SWEEP` in `mesh.py`; `--survey` lists the other 24 pairings |
| **Every tile's top edge chamfered 0.6 mm** | the owner asked for more than the 0.4 mm roundover, which did not show in the picture; the 0.6 is mine. It leaves 1.4 mm of flat top across the thinnest necks | the next print | `EASE` in `build.py` |
| **The frame chamfered 3/64 in** on its top outside edge and its four upright corners, and 0.6 mm on its top inside edge | the owner asked for "the top corners and the vertical corners", 2026-12-05; the sizes, and reading "top corners" as both top edges, are mine | the next print | `CHAMFER`, `EASE` in `build.py` |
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
