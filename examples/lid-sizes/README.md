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

![The 3 1/4 in lid: the field of tiles in its butt-joined frame](out/lid_sizes.png)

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
difference", read as 3.75 in and 9 mm. That seventh was printed
(below) and held, and the lid that came of it is the next section's;
the pages stay as they were chosen from.

What the pages are and are not:

- The tile is the stick sled's: half-ellipse edges of bulge 0.4, a
  0.7 mm gap, inside corners rounded as a 1/8 in bit leaves them.
- The lid is shown trimmed to its square, so the pieces at the border
  are cut off, and "pieces" counts those part tiles too. With whole
  tiles past the trim line most of these overflow a Letter page.
- Where the tiling sits under the square is the default, not chosen
  for looks or for the fewest cut tiles. That choice comes after the
  size.

## The lid as it stands

After a night with the print of the 3.75 in lid the owner changed it
(2026-12-05), and everything below this section is drawn for the
result:

| | |
|---|---|
| over all | 3 1/4 in (82.55 mm) square (`LID`) |
| frame, as glued up | 1/4 in sticks (`STICK`), not mitred: two sides the lid's whole 3 1/4 in, two ends of 2 3/4 in butted between them |
| frame, as routed | the window is then cut 1/16 in wider all round with a round bit, so the sides are 3/16 in (`BEZEL`), the window's corners are round and the frame looks cut from one piece |
| window | 2 7/8 in (73.025), corners 3/32 in round (`CORNER`: a 3/16 in bit. The number is mine; the owner said "a rounded bit", saw 1/8 in and asked for "a bit tighter") |
| gap | 0.5 mm everywhere: between tiles, and between the field and the frame (`GAP`) |
| field | 72.025 mm square with its corners rounded 1.88 to follow the window's: the window less the gap all round (`FIELD`) |
| tile | the printed lid's 9 mm one scaled by 2.875 / 3.75: edge 6.9 mm, 33.2 across, inside corners rounded 2.43 (`EDGE`, `BIT`) |
| frame's height | 1/4 in |
| every tile | 5/32 in (3.97 mm, `THICKNESS`): three layers of 1/16 in veneer glued up and sanded to halfway between 3/16 and 1/8 in |
| floor | 1/8 in (`FLOOR`), let 3/32 in up into the frame (`INSET`), its other 1/32 in below; bare wherever a tile is out |
| field's tiles | glued to the floor and flush with the frame's top |
| the three out of the field | the same 5/32 in, so they look like the field's (`LOOSE`). One is loose, in the hidden compartment (a ceramic one). Two are glued on top of the field as if set down there mid-puzzle; they are fastened through drilled holes to the mechanism, turn, and may hang over the edge of a hole |

For an hour the field's tiles were 1/8 in and the other three
3/16 in; drawn, the owner found the thin field under thick tiles
unappealing and made them all one thickness. The inset follows from
flush: 1/4 in of frame less 5/32 in of tile is 3/32 in. (The owner
had said "inset just 1/16" when the tiles were to be 1/8 in.)
Sanding 1/32 in off a three-veneer stack wants to come off both
faces alike, 1/64 in each, or the outer veneers end up unequal and
the stack can cup.
How the floor is let into the frame, a rabbet and how wide, is not
designed: the document's floor is the window's own shape.

The frame is butt-joined so that a later lid can have its field and
short ends slide between the long sides. The 1/4 in sticks are what
leaves wood for the round corners: the router takes 1/16 in off the
inner edges and a corner of up to 0.21 in radius stays inside what
was there. Each round corner is then part long side and part short
end, the joint crossing it 1/16 in in. (The first drawing of this
lid, the same day, had a plain 1/4 in frame, a 2 3/4 in window and a
6.6 mm tile.) The picture above is the
document's last tab: the 34 pieces of the trimmed field, slivers
and all, and the four sticks. The owner is open to changing the tile's shape for its thin
necks; for now it is only scaled, and the necks with it (below).

## The lid in three greys

[`out/lid_grey.pdf`](out/lid_grey.pdf): the lid as it
would look, at full size, the frame's four sticks with their joints,
the 0.5 mm gaps black and the tiles light,
medium and dark grey (the owner's asking, 2026-12-04). It is drawn
from the 25 whole tiles (`spectre_layout`) and cut off at the square, so the small
corners of tiles along the border are there; the lid pages above are
drawn from the trimmed lid's bodies, which leave the smallest of
those out. Three shades cannot keep every pair of neighbours apart
on this lid: the script tries every shading and keeps the one with
the least length of gap alike on both sides, which leaves two gaps
so (18 and 10 mm of them).

## Twenty-four lids from one plan

[`out/plan.pdf`](out/plan.pdf): the owner's batch idea (2026-12-04)
mapped. Six lids across and four down, each a 72.025 mm field, are laid on one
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
| inside one lid | 349 |
| reach two or more lids of one array: the saw splits them | 85 |
| cross a seam between two arrays: sawn once, split in two | 29 |
| cross into all four arrays, at the middle: split in four | 1 |
| to saw | 464 |
| for 24 lids made singly | 600 |

That is 19.3 tiles a lid against 25: a little less shared than when
the lids were 3.75 in (19.1), since the fields are smaller against
the same margin. The frames are not in the plan; they are sticks.
The plan's fields are squares: their corners are rounded after the
lids are parted. A tile that crosses from one
array into another is sawn once and split before the glue-ups, a
part for each array (the owner's thought, 2026-12-05); the first
drawings made such a tile once for each array. The split is on the
red line down the middle of the margin between the arrays, where
both sides are trimmed off anyway, so the margin is room enough for
the cut. The map names the 30 split tiles S1 to S30 and its second
page lists them: the shade, and for each part its array, the lids it
lies in and its size. Two of the 62 parts are under 35 mm2, a
tenth of a tile; they still reach into a lid. (A tile where the four
arrays meet can have wood in the lids of only three, its fourth
quarter offcut; the list would show three parts for it.) The parts placed come
to 123 to 126 an array. Blocks of three by two have the least seam.
The whole plan takes 155, 152 and 157 tiles of the three shades. The
map is to scale, not full size.

**The lids are not quite on a grid.** Each may sit up to 1/8 in
(`NUDGE`) either way from its place, wherever its square cuts the
fewest tiles down to under 35 mm2 (`TINY`, a tenth of a tile), the nearest such place
to the grid; the owner's thought again. Every place in steps of
1/64 in is tried, a lid at a time, since a lid's partial tiles are
its own. 23 of the 24 move, and the lids hold 52 such slivers where
the plain grid has 135. The margin between two lids is then anything
from 1/4 to 3/4 in, and the squares to trim to are the ones the map
draws, not a regular grid: their offsets are in `lid_sizes.json`
under `plan.at`. `NUDGE = 0` is the plain grid.

For the 3.75 in lid at 9 mm, before the change, the choices came
out so (slivers there are under 60 mm2):

| margin on the grid | nudge | least margin | slivers | tiles to saw | split | split parts that are slivers |
|---|---|---|---|---|---|---|
| 3/8 in | none | 3/8 in | 138 | 441 | 43 | 11 of 88 |
| 3/8 in | 1/16 in | 1/4 in | 95 | 439 | 44 | 12 of 90 |
| 1/2 in | 1/8 in | 1/4 in | 63 | 458 | 35 | 3 of 72 |

The last, 1/2 in and 1/8 in, is what the plan is still drawn with.
It has not been tried again against the others at the new size.

[`out/plan_grey.pdf`](out/plan_grey.pdf) is the same 24 as a buyer
would see them: each lid cut off at its square, its gaps black and
its tiles in the three greys, columns A to F and rows 1 to 4. One
shading runs over the whole plan. Three shades cannot keep every
pair of neighbours apart, and on 464 tiles every shading cannot be
tried, so this one is annealed from seeded starts: 89 of the 1205
gaps (1.6 of 28.9 m) have the same shade both sides. Four shades
would leave none (`scheme` `four_map`).

Both maps and the grey lid are drawn from `spectre_layout`, the
tiling as flat outlines: the plan's tiles take two seconds,
where building them as solids to export and trace back took eight
and a half minutes.

## A print to hold

![The sample: the lid's tiles as pads with their top edges rounded, and one loose tile](out/lid_sample.png)

`sample.py` writes [`out/lid_sample.stl`](out/lid_sample.stl): the
lid as it stands, with its routed frame and rounded corners, every tile of the field a pad
5/32 in high on a
3/32 in base that is the floor as far as it is inside the frame, so the print is the lid's own
3 1/4 in square and the frame's 1/4 in tall, with nothing past the
frame (the owner's asking; a 2 mm flange on a 1.5 mm base before),
two more tiles glued on top, one in the upper left corner over the
frame and the other close beside it, over the frame too (the owner's
placing; the millimetres and turns in `PERCH` are mine), every tile's
top edge chamfered 0.6 mm, the frame's top outside edge and its four
upright corners chamfered 3/64 in, three tiles taken
out to show what is under them, and one of the three beside the lid
to turn over in the fingers. This one has not been printed. The
first was of the 3.75 in lid at 9 mm, 1/4 in high and rounded 0.6,
without a frame (jcrigby/offkilter#154); the owner held it and
changed the lid as above. They had asked for it (2026-12-05) to
settle the 9 mm edge, and for the rounding, which the earlier line
sample (`examples/spectre-cauls/gap_sample.py --round`) had shown to
be a fair picture of eased tiles. A first drawing had the pads 3 mm
high, as that sample's were, which would have made the gaps half as
deep as they will be. The plate is now 120 x 83 mm and 10.3 high, the frame 6.35.
The frame's four sticks are separate bodies that touch, so a slicer
will print them as one: the joints show in the drawing, not the print.

Which three is the owner's rule: start at the lower right corner and
take the nearest tiles that are at least six tenths of a tile
(`TAKE`, `COMPLETE`). They are two whole tiles and one the lid's
edge cuts 4 % off, side by side; the one printed beside the lid is
the nearest that is whole. The lid itself has one piece missing and
two loose, so three out is also how it will be met. The tiles come
out of the exported mesh, not the model: each pad is its own closed
shell inside its tile's outline, and the script reads the STL back
through the kernel, which refuses a mesh that does not close.

The chamfers are stepped at the printer's 0.2 mm layer. The first
print's edges were a 0.6 mm roundover built from the tiling itself,
each layer the tile at a wider gap; but the tiling refuses a gap
past 0.87 mm at this edge, which is 0.19 mm of step at the most, and
the 0.4 mm roundover drawn for this lid did not show at all (the
owner's remark). So the steps are now the script's own: each tile's
outline moved in corner by corner (`shrunk`), cut into triangles
(`ears`) and written into the STL as closed shells on top of the
kernel's pads; the frame's are `frame()` drawn smaller outside and
wider in its window. A sliver too thin to step back keeps a plain
edge. The chamfers on the frame are in the document only as its
upright corners; the top ones are the print's. Nothing is scaled for the
printer's 0.4 % of shrinkage: this is for the eye and the hand.

## The two tiles on top as the lock

![The two tiles turning, nearly meshing, pushed apart, and meshed](out/mesh.gif)

The owner's idea on seeing the print (2026-12-06): both tiles on top
spin, but only 270 degrees or so; turned to a certain point they
look as if they could engage, but not quite; push them apart and
there is room for them to mesh; once they mesh the top can slide a
little; once it has slid a drawer can come out of a side.
`mesh.py` works the first three out on the real tile and animates
them. The slide and the drawer at the end are drawn only to finish
the story.

Two Spectre tiles do mesh, since a bump and the dent it meets are
one curve: they fit as neighbours in the tiling do. Each tile turns
on a 1/8 in post through the lid, at the point of the tile with the
most wood round it (6.3 mm). The posts stand as far apart as two
neighbours' posts would. The upper left tile's post is fixed. The
other's rides in a slot along the line between them, sprung toward
the first, and (the owner's second idea) it can slide only while the
bare floor beside it is pressed: the floor where the three tiles are
out looks fixed but is a flap, hinged and sprung. Let go once the
tiles have meshed, it holds the second tile where it is. Only the
distance between the posts decides whether the tiles touch, so one
post sliding 3.1 mm is the same study as two sliding half each.

There are 25 ways two tiles lie as neighbours (`--survey`). Most
put the posts 17 to 21 mm apart, where tiles that reach 18.8 mm
from their posts can hardly turn at all: under a tenth of all pairs
of angles are free. The one chosen (`KIND`) shares two edges,
18.3 mm of gap, and puts the posts 25.7 mm apart:

| | |
|---|---|
| free at rest, of all pairs of angles | 41 %; 30 % once each tile has 270 degree stops, all of it one region |
| one tile's swing with the other parked | 246 degrees, and the other's the full 270 |
| the meshed pose | on its own: turning alone never reaches it, and once in it the tiles cannot turn out |
| nearest to meshed by turning | 26 and 28 degrees short, where the lobes touch |
| push to get in | 3.1 mm between the posts, of a 4 mm slot travel |
| the way in | 115 steps of 1 degree or 1/8 mm; it is a narrow passage, the last of it the fit itself |

![Every pair of angles with the posts at rest](out/mesh_map.png)

The stops are set where they leave the most room (`stops` in
`mesh.json`). On the lid the posts are put as near the upper left
corner as keeps both tiles' whole sweep on the lid, the fixed post
and the whole slot each in the wood of one glued tile. The slot runs
toward the bare floor and stops 5.1 mm short of it (`to_floor`); the
sliding tile already hangs over the floor's edge. The animation
hinges the flap on the frame side farther from that tile, which is a
guess. That is further in than the two tiles of
the print, which lap the frame's corner; `sample.py` has not been
moved to it.

What this does not say:

- Tiles are tested 0.05 mm larger all round, so the way in has
  0.1 mm to spare where the meshed pose has its 0.5 mm gap. Sawn
  tiles will not be that true. The meshing is for the eye and the
  fingers; what frees the slide should be under the floor (a bar
  through notched discs on the posts, say), not the wooden lobes.
- With the stops, "spin freely" is 246 and 270 degrees one at a
  time; together they get in each other's way, as the map shows.
- What other makers use for such locks (magnets, wood springs,
  sliding keys, notched discs) and what might suit the three gates
  here is in [MECHANISMS.md](MECHANISMS.md): research, not design.
- Springs, the slot, stops, the slide and the drawer are not designed.
  Nor is the flap: its hinge, its spring, how far it drops, the
  tongue or catch by which it holds the sliding post, or how its
  seam hides. The seam would follow the three tiles' outline, which
  is a gap between tiles anyway, and the frame on one side.

## The owner's mechanism: the plank moves the axle

`mech.py` animates the owner's proposal of 2026-12-09, which turns
`mesh.py`'s lock round. Left, what is seen; right, under the floor.

![The mechanism](out/mech.gif)

- The second tile's axle rests 4 mm further out than the meshed
  distance. Out there each tile turns its whole 270 degrees, all of it
  one region, and turned right the two line up with 4 mm of air between
  them. (At 3 mm the meshed angles are still cut off.)
- The loose plank is pressed, which unlatches it, and slid 2 mm. It
  carries the axle the 4 mm home, into mesh; the tiles have to be let
  wiggle 3 degrees on the way. Slid back, it carries the axle out
  again, and that is the whole reset: no spring on the axle, no lock
  on the slide, no wood held bent.
- Under the floor each post has a disc with one slot. A finger on the
  axle's carrier must enter the first disc's slot and a pin fixed to
  the box the second's, so the plank slides only with both tiles
  turned right. Without them the axle could go home unmeshed: 41 % of
  all pairs of angles are free at home. The discs are mine, not the
  owner's.

The plank drives the carrier through a bell crank pivoted on the box
(green): a 6 mm arm to a pin under the plank and a 12 mm arm to a pin
on the carrier, 79 degrees apart, swinging 19 degrees. Each pin rides
in a slot along its arm, and each arm is square to its pin's travel
at the middle of the swing, so 2 mm of plank is 4 mm of axle exactly.
A slanted slot in the plank was drawn first; the owner asked for the
crank.

Not designed, and said so in the script: the latch the press undoes;
where the plank's 2 mm hides, since the frame has no lip over the
floor as drawn; the top's bar and the drawer's lock. `movie.py` and
`mesh.gif` still show the earlier way round.

## The T slot in a tab under the plank

![The T slot under the plank](out/tslot.gif)

The owner found the crank complicated and went back to basics: an
axle through two slots that cross cannot move; make one of them a T
and slide it until the T's bar lies along the other slot, and the
axle can. `tslot.py` draws that on the first way round (`mesh.py`'s:
the tiles rest at the meshing distance and the second is pushed
3.1 mm away to turn them in), with 3/16 in axles, so nothing drives the axle; the plank
only frees it, and the tiles themselves are the gate.

The T is cut in a tab glued under the plank, in the subfloor's
layer, 28 × 22.5 mm, wider than the 12 mm plank so that it also holds
the plank down in the floor. The plank is one 68 mm length of its
diagonal row. Its far end butts against the next plank, a real joint
among the decoys: flush, the two ends stop each other; pressed 5 mm
from that end, on bare floor, it dips below its neighbour and slides
5.5 mm under it. Its other end lies under glued tiles, which cover the
gap the slide opens. While the axle is out in the bar the plank
cannot go back; once the tiles are meshed and the axle is home it
can, and then the axle is held again.

The stem stands at 101° to the axle's slot, not 90°, because the
planks' diagonal and the line between the posts are where they are;
it holds all the same.

What lets the top slide is in the third panel. Each axle is glued to
its tile and carries, under the subfloor, a 22 mm disc with a flat
sawn 5.2 mm from the axle. A 10 mm rail fixed to the box runs between
the two axles along the top's slide, with a bite out of it for each
disc to turn in. A disc leaves its bite only with its flat to the
rail, which is one angle in the whole turn, give or take 2.4°. The
second axle moves away from that rail when pushed, so a second rail
stands on its far side and that disc runs in a channel between the
two: pushed out more than 0.5 mm it is caught there. Of the studied
solve's 309 states the top could slide in the last 21, the tiles
within 2° of meshed and the axle within 0.7 mm of home. Once slid,
the flats ride the rail and the tiles cannot turn.

The 3/16 in axle leaves 4 mm of tile round it. For it the T's stem
is 5.5 mm and the floor's slot is trimmed to 3.5 mm of travel (the
solve uses 3.1), so that the slot stays under the tile however it is
turned. `mesh.py` and `movie.py` still draw 1/8 in.

The sizes are mine. Not designed: the pockets in the subfloor for the
tab and under the neighbour, the plank being bent all the while it is
slid, how the rails are fixed to the box under a top that slides, and
the drawer's lock.

## The second tile on a plank of its own: no slot showing

The owner, on seeing it: "This looks like a winner."

**Wrong as drawn, found 2026-12-09 after the owner called it a
winner.** The two tiles are on top of the field, not on the floor:
under the second tile and along most of the plank lie glued field
tiles (the row is bare only from 13 to 21 mm past the axle).
`ride.py` left those field tiles out, which is why it shows the
plank as the floor under the tile and counts the seam as partly
seen. With them in: the plank has to slide under field tiles glued
to its neighbours, and the axle comes up through a field tile, which
needs a slot, hidden by the top tile with the same 0.2 mm to spare
at 3/16 in as before. So "no slot showing" does not hold yet. What
survives: the plank along the axle's line, the axle fixed in it, the
butted end pressed on bare floor as the lock. The same is true of
the "floor's slot" in `tslot.py` and `mesh.py`: it is a slot through
the field tile under the top one.


![The tile rides its plank](out/ride.gif)

The 3/16 in axle left the floor's slot hidden by 0.2 mm, and the
owner saw that the second axle needs only to turn and to slide along
one line, so a plank laid along that line could carry it: "Hiding the
visible slot" came before keeping the planks at 45°. `ride.py` draws
that. The planks run at 56° to the frame, along the line through the
two posts. The second axle goes through a round hole in a 43 mm
plank and rides with it; the plank is the floor under the tile.
Nothing that is seen is slotted, and the axle's size is no longer
limited by what the tile hides.

The plank's leading end butts the next plank on bare floor, 21 mm
past the axle. Flush, it cannot slide, so the axle cannot: the joint
is the lock. Pressed 5 mm back from that end it dips below its
neighbour, and plank and tile slide under it together. Home again,
the end comes up flush. There is no T, no tab and no slot to line up.

Under the planks the subfloor has a slot for the axle, which the
plank always covers, and a pocket under the neighbour for the dipped
end. The tile above and the D disc below clamp the plank to the
subfloor. The discs and rails are the same as in the T slot version.

What it costs. A seam opens behind the plank, between the two tiles,
as wide as the push. The subfloor is whole under it, so it is a
groove 1/16 in deep and not a hole; over the solve the tiles cover
82 % of it at worst and 90 % on average. The planks are no longer on
the diagonal. The tile tilts a little while the plank's end is down.

The sizes are mine. Not designed: whether a 1/16 in plank end springs
back up by itself, a keel to hold the plank's ends down (it needs a
third layer), how the rails are fixed to the box, and the drawer's
lock.

## Two locks: the tiles mesh freely, the plank is a bolt

![Two locks](out/bolt.gif)

The owner's "completely different idea", after the plank drawing
turned out wrong: let the tiles have what freedom they need to turn
and engage, "perhaps lined up slots"; keep the plank, "but not
connected to the pieces. Pushing the plank simply releases a lock. So
the pieces must be engaged and the plank must be pushed to slide the
top." And: "draw it with a spring". `bolt.py` draws that.

The tiles. Both slide, each in a slot 1.75 mm long on the line
between them, so each gives half of the 3.1 mm the mesh needs. The
owner asked for a spring; after the comparison below, what is drawn
is a magnet in the floor at the home end of each slot, drawing a
steel axle home. The slots are through the field
tiles under the two. Half as long, they reach 4.3 mm from the axle
under 6.3 mm of tile, so at 3/16 in they are hidden with 2 mm to
spare where the single slot had 0.2. Each axle carries its D disc;
the top can move only with both flats to the middle rail and both
axles home, and since both discs now move away from that rail when
pushed, each has a second rail behind it.

The plank. The planks are at 45° again, and the loose one is where
`tslot.py` cut it: pressed 5 mm from its butted end on bare floor,
it slides 5 mm under its neighbour. A tab glued under its far end,
45 mm from the press and wider than the plank, carries a 5 mm foot down beside a keeper block on the box,
2.6 mm of the foot standing against the block. Slid, the foot is
3.5 mm higher and clear. Nothing else hangs on the plank.

The top slides only with both, in either order; the animation shows
the plank alone doing nothing, then the tiles alone doing nothing,
then both. Once the top has moved, the flats ride the rail and the
foot rides over the keeper, so neither can be undone until it is
home.

The split of the push, every size, the keeper and the foot are mine.

### Springs or magnets, the plank's latch and the drawer

![The plank in section and the drawer in plan](out/proposal.png)

Asked for by the owner; the reading and the whole proposal are in
[MECHANISMS.md](MECHANISMS.md), the numbers in `propose.py`. In
short: a magnet for a hold at the end of a short travel, a spring
for a push over a long one.

| job | travel | proposed | why |
|---|---|---|---|
| the tiles home | 1.6 mm each | a 1/8 x 1/4 in magnet at each slot's home end, steel axles | 0.9 N at home, 0.1 N apart: firm when meshed, free while turned; a spring pulls hardest when apart |
| the plank's end up | 1.9 mm | the plank itself, 45 mm free | 22 N/mm2 in the veneer, a 2.5 N press; magnets set to repel if it takes a set |
| the plank's latch | 5 mm | the butt joint, and a foot against a keeper | nothing to make; slid, it stays under its neighbour |
| the drawer's lock | 6 mm | a tongue under the top in an L-shaped groove in the drawer | wood only; the drawer must leave by a side square to the top's slide |
| the drawer out | 10 mm | a compression spring, 1.2 N shut | a magnet pair has no push left at 10 mm |

Not designed: the pockets in the subfloor, how the rails, keeper and
tongue pass the box's top, and where the drawer's side goes now that
it cannot be the one the top slides toward.

## The top on the diagonal, buttons to hold it, the drawer pushed through

**Superseded 2026-12-10** by the stack below: the owner dropped the buttons, the deck and the plugs for a sliding dovetail.

![The diagonal slide](out/deck.gif)

Three more of the owner's ideas, on top of the two locks. The top
"slides not in X or Y but half way in between", after the impossible
dovetail: most people will try it straight or side to side. The
drawer "does not pop out. You push it from the opposite end". And,
having "completely neglected what keeps the lid on", the mushroom
buttons I offered. `deck.py` draws all three.

The diagonal is the planks' own, and only that one will do. The
rail must pass between the two tiles' discs; the line between the
axles is at 101° to the planks' diagonal, so a rail on it passes
nearly square between them, where on the other diagonal it would run
along that line. Pushed out, an axle now moves almost straight away
from the rail, and 2.7 mm of bite is left.

A button is a 3/16 in dowel glued under the lid with a 9 mm disc on
its end. Under the lid the box has a deck in two 1.6 mm layers: the
upper has a narrow slot for the dowel, the lower a wide one for the
disc. The disc is under the upper layer, so the lid cannot lift; the
slots are parallel, so it moves only on the diagonal; their ends stop
it. The rails, the discs' bites and the keeper are cut in the same
deck.

How it goes together is the owner's: "Perhaps a side could be a stop
and that would allow the lid and deck to be completely assembled the
the last side glued on?" With one change he agreed to. Every slot
runs out to the deck's edge, down the diagonal. The deck is finished
first; the lid, with its tiles, discs, plank and buttons on it,
slides in from the lower left corner; then a plug, a stick that fills
the slot up to where the button's travel ends, is slid into each slot
from the edge and glued. The plugs are the stops, a wall being too
far along the slot to be one. The keeper behind the plank's foot is
such a plug too, since the foot comes in past where it stands. The
animation opens with this.

The rail and discs lie right across the deck, so no slot from beyond
them can reach that edge, except down the middle of the rail. So the
rail is 14 mm wide, with 2.1 mm left each side of the slot, and two
buttons share it, one each side of the discs: (46, 68) and (7, 29)
in the field's millimetres. The far one gets no plug, the near one
being in the way. The other two the script finds, among the places
with a clear run to the edge: (8, 8) and (68, 8). The lid's middle
is 16 mm inside the four.

The plank slides 5 mm up the diagonal and the top 4.5 mm down it. The
plank's foot stands against a keeper on its lower side; slid, it has
backed away, and the top can follow it that far.

The drawer runs through the box, flush at both ends, with no spring.
A tongue under the lid sits in a notch across the top edge of the
drawer's wall, cut on the diagonal. The top's slide takes the tongue
down the notch into a groove along the drawer, and the drawer can be
pushed either way. While it is out, the tongue is in the groove and
the top cannot go back. Because the tongue moves on the diagonal, the
drawer may leave by any side, so it stays where the movie has it.

The lid and deck are then one finished unit, working on the bench,
that is glued onto the box last.

Every size is mine. Not designed: the box below the deck, what keeps
the drawer from dropping out when the box is tipped, the order of
gluing.

## The stack, reset: no buttons, a sliding dovetail

![The stack on its dovetail](out/stack.gif)

The owner, 2026-12-10, on the buttons: "Reset- we don't need buttons",
and the stack from the top, in their names:

| layer | thick | |
|---|---|---|
| rotating pieces | 5/32 in | the two tiles that turn, each glued to a steel axle |
| fixed pieces | 5/32 in | the field and its frame ("what I have called the deck") |
| plank layer | 1/16 in | the diagonal planks, one of them the bolt |
| sub floor | 1/16 in | slots for the axles, the window for the plank's tab |
| mechanism layer | 1/8 in | the D discs, the rail they slide along, the dovetail |
| sub sub floor | 1/8 in | the rail is glued to it; it is glued into the box |

"Add a sliding dovetail made of three dovetail rails one glued to
bottom of sub floor and mating 2 glued to sub sub floor", and
"Everything above sub sub floor will slide apart until the assembly is
lowered into the box". `stack.py` draws that, 17.5 mm high in all.
`deck.py` and its buttons, deck and plugs are superseded.

Where the drawing goes past the owner's words, and so is mine:

- **The two dovetail rails on the sub sub floor are the rail**
  (agreed by the owner: "The dovetail doubling as the rail is fine"). Their
  outer faces are what the discs' flats face, and the third rail,
  under the sub floor, runs between them. The owner listed a rail and
  a dovetail. Everything in the mechanism layer lies along the
  diagonal, and across it the lanes are taken from corner to corner:
  a stop rail, a disc, the rail, a disc, a stop rail, the plank's
  foot, the drawer's rail. The rail's lane is the only one through
  the middle. A separate dovetail fits only in the lower right
  corner, about 30 mm long and 50 mm off centre.
- The rail under the sub floor is in two lengths, one each side of
  the discs, which turn through its lane. Each has at least 18 mm
  under a lip on each side at home, 16 slid.
- The dovetail's faces lean 20 degrees, which in 1/8 in is a lip of
  1.16 mm. The hanging rail is 8 mm at its wide face and 5.7 where it
  is glued; the standing rails are glued on 3.85 mm each.
- The upper stack slides on from the upper right, down the diagonal,
  because the plank's foot must arrive at its keeper, not pass it.
  The two tiles are held meshed as it goes on, so the flats pass the
  rail.
- The box's walls are the stops: the sub floor is against the upper
  wall at home and has the top's 4.5 mm to spare at the lower and
  left ones. Those two walls are 3 mm; the upper one is as wide as
  the frame above it (3/16 in), so that the sub floor stays inside
  the frame's window, which it is let 1/32 in up into.

#### The stack pulled apart

![Every part of the stack, the box and the drawer, pulled apart and named](out/stack_exploded.png)

`exploded.py` draws it from `out/stack.json`'s plan (the owner asked,
2026-12-17, "Show me an expanded stack that calls out the parts"):
each layer lifted clear, what is glued to a layer moving with it, the
axles as dashed lines, the drawer pulled out. The rails' leaning faces
are drawn upright; it names the parts, the solids tab sizes them.

## The drawer: narrower than the box, a notch in its side wall, a full front

The owner, the same day. The drawer "is not full width": outside its
own side walls "there's another wall", and those outer walls "are in
fact what the sub floor gets glued to". "The sub floor sits into the
box. The top sits on top of the box." There is "a tab from the sub
floor that keeps it from coming out too far", and "an angled slot"
with "a rail in that slot that keeps it from moving at all" until
"that rail is displaced". And: "if the drawer front went all the way
to the edges, then we wouldn't have to push from the back to open it".

The owner first put the angled slot in a false back behind the real
one, and had it made 3/32 in. Then asked whether the notch could also
keep the top from sliding back while the drawer is out. A false back
cannot: it moves away from the rail with the drawer. Two ways were
offered, a notch in a side wall or a fence behind the false back, and
the owner chose "whichever one is less complicated, as long as the
drawer is large enough to hold one piece. And it can't be tight,
because we may put that piece in a little satin bag if we do a deluxe
version". That is the side wall, with no false back at all.

As drawn, in the strip along the bottom of the animation:

- The drawer is 62.2 mm wide in a box 74.8 mm inside, between two
  fixed walls of 6 mm. I read "sub floor gets glued to" as the sub sub
  floor, the layer that is fixed; the sub floor above it slides.
- The front is the box's whole face and is pulled by its edges. The
  box's back is closed.
- One side wall is 3/32 in thick with a notch on the diagonal in its
  top edge. The rail hangs 5 mm below the sub sub floor from the sub
  floor, through a slot; it is 2.4 mm thick across the drawer, its
  ends on the diagonal. The top's 4.5 mm slide moves it 3.2 mm
  sideways, out of the notch and **0.8 mm clear** of the wall, into a
  pocket in the fixed wall that leaves 2.6 mm of it.
- With the drawer out, the unbroken top of that wall is beside the
  rail, so the top cannot slide back until the drawer is home. The
  rail is at x 48.4 so that this holds for the whole travel. The
  notch does come out into view on the wall's top edge when the
  drawer is right out.
- The drawer's back meets a tab fixed under the sub sub floor after
  40 mm.
- Inside, the drawer is 73 by 57 mm; a piece lies in 25 by 28 mm. So
  one piece in a bag has room, and 40 mm of opening to come out by.
- The drawer goes into the box before the sub sub floor is glued
  down, and the tab then keeps it in for good. The rail is glued up
  into the sub floor from below once the stack is together; from then
  on the stack does not slide apart even out of the box.

The drawer's depth is 16 mm inside, a guess at a piece in a bag.
To try on scrap ([PROTOTYPES.md](PROTOTYPES.md) has each test): whether a 1.16 mm lip in 1/8 in stock holds a lid
being pulled, and in which wood; whether 0.8 mm clears in wood.

### The stack as solids

![The stack from above](out/stack_iso.png)
![The stack cut through](out/stack_cut.png)

`build.py` now ends with a tab that makes the stack solid: 80 bodies
from `stack.py`'s plan, at home and meshed. The 31 fixed pieces and
the frame's four sticks, the fixed pieces slotted for the axles; ten
glued planks and the loose one; the sub floor with its slots, the
window under the plank and the opening for the plank's tab; the two
magnets in pockets through both; the three dovetail rails with their
leaning faces (the hanging one in two lengths, each standing one cut
in two by a disc's bite), the two stop rails, the keeper, the plank's
foot and the two D discs; the sub sub floor with the slot for the
drawer's rail, and that rail through it; the two rotating pieces on
their axles. Under it the box: floor, three walls, the two inner
walls the sub sub floor is glued to (one with the rail's pocket) and
the tab; and the drawer: floor, back, the notched wall, the far wall
and the front that is the box's whole face.

The six layers are 17.46 mm; box and lid together are 40.3 mm high
and 82.55 mm square. The drawer is 73 by 57 mm and 16 mm deep inside.
The 16 is mine, a guess at a piece in a bag with room for a
fingertip.

The plank layer and the sub floor together are the old 1/8 in floor,
so the framed lid above it is unchanged. Still not in the model: the
play between parts that slide (they are drawn touching above and
below, 0.15 mm apart at the dovetail's faces). A magnet is drawn as
the square pocket it lies in. An axle is drawn butted on its disc; in
wood it goes through.

What to make and try before any of this is cut in good wood is in
[PROTOTYPES.md](PROTOTYPES.md).

The order on a bare tree, since `stack.py` needs the solve and the
solve needs the lid: `build.py`, `sample.py`, `mesh.py`, `movie.py`,
`stack.py`, then `build.py` again for this tab. With `out/stack.json`
there, as committed, one run of `build.py` does it.

## The solve as a movie

**An earlier picture, kept as it was.** This render is of the lid
before the stack: a one-piece floor, 1/8 in posts, a plank that frees
the second tile, a drawer in one side. It was staging, with no
mechanism under the floor, and takes over two hours to render, so it
has not been redone; `stack.py`'s animation above is the current
design. `mesh.py`'s study of the two tiles still holds, with 3/16 in
axles where it draws 1/8 in posts.

`movie.py` stages the whole solve in Blender and writes
[out/solve.mp4](out/solve.mp4): the two tiles turning through
`mesh.py`'s own states, the plank pressed, the slide, the mesh, then
the top sliding and a drawer coming out with the third tile in it.

![The first frame](out/solve_start.png)
![The last frame](out/solve.png)

It needs Blender as a Python module (`pip install bpy`; 5.3 here) and
`out/mesh_scene.json`, which `mesh.py` writes. About two hours and a quarter
on four cores at 960 x 540.

What it adds to the lid, all of it to make the picture and none of it
designed (`out/solve.json` has the numbers):

- The floor as diagonal planks 12 mm wide, laid like flooring. The
  staggered butt joints are decoys. One plank runs whole from frame to
  frame and is a wood spring: glued for 40 % of its length, free for
  the rest, pressed 1.5 mm at the tip. Its near edge is 3 mm from the
  end of the sliding post's slot.
- The three tiles out are the three with the most area over that
  plank, so the free end is two thirds bare.
- The box: four sides, each four 8 mm planks high (32 mm) in the
  frame's wood, and a drawer that is the middle two planks of one
  side. (Four 12 mm planks in the floor's wood at first; the owner
  changed it on seeing that render.)

There is no mechanism under the floor: the plank goes down and the
tile slides because the script says so. A stick presses the plank,
there being no hand. `build.py`'s lid still has a one-piece floor.

## The tiles drawn apart, to saw one by one

[`out/tiles.pdf`](out/tiles.pdf), for the lid as it stands. The
owner's reasoning (2026-12-03, when the gap was 0.7 mm): sawn
from one sheet, the gap between two tiles is the blade's kerf, about
0.4 to 0.5 mm, and cannot be the design's without sanding every
edge. At 0.5 mm the kerf is nearly the gap, which may reopen sawing
from one sheet; nobody has said so yet. Sawn one by one, each tile is cut to its own line and the gap
is the drawing's. All from the same stock; since the tiles sit in the
lid turned every which way, the grain of neighbours never lines up.

- Every tile is the same shape the same way up (the Spectre is one
  tile, never turned over), so the pattern is one outline many times.
  The bar at the top is 100 mm, to check the print, and shows the
  grain's way.
- The stock is now the owner's own: three 1/16 in veneers glued up.
  How big a blank that makes is not known yet, so the pattern is
  still drawn for 4 in by 24 (`BOARD`), as Ocooch's 1/4 in boards
  were. Two rows of tiles run along it, eighteen in a row: 36 tiles.
  A third row does not fit 4 in; two rows would
  fit a 3 in blank with 3.5 mm between.
- A page is upright and holds two dashed boxes. Each box is the
  board's full 4 in width and 8 in of its length, so three boxes
  laid end to end cover a board; the tiles stop half a gap short of a
  box's ends, so the spacing carries on across the joins. Cut the
  paper on the dashed lines. The boxes' ends are 6 mm from the
  paper's edge: a printer that cannot print that close loses only
  those two lines, not a tile.
- The tile lies with the grain where its thin necks do best (below):
  27.9 mm along the grain and 32.9 across. That leaves 6.0 mm
  between tiles along the board and 11.9 mm at each edge and between
  the rows, to saw in and turn round. With three layers the grain
  that counts is the face veneers'; a cross-grained middle layer
  would make the rank below matter less.
- 25 are numbered: the whole tiles that reach the field.
  Only 34 pieces and slivers show inside it; the tiles at the border overhang and
  are trimmed after the glue-up. The rest of the second sheet are
  spares.
- The line is 0.15 mm wide and is the tile's edge, already half the
  gap inside the tiling's own line. Saw the line away: a cut 0.1 mm
  outside it all round makes the gap 0.3, and 0.1 inside makes it
  0.7.
- The pattern is the saw's only if the top face is the one papered:
  a tile turned over does not fit.

## The necks and the grain

![The tile's necks, each with its width and its angle to the grain](out/necks.png)

Wood splits along the grain, so a neck is weakest when the grain
runs along the line across it (0 degrees in the picture) and
strongest when the grain runs through it (90). The script finds the
necks from the outline. At the 6.9 mm edge, with the 9 mm tile's
beside them (the first print's):

| neck | at 9 mm | to the grain, as drawn |
|---|---|---|
| 2.6 mm | 3.3 | 78 |
| 2.6 mm | 3.3 | 42 |
| 4.3 mm | 5.5 | 53 |
| 4.3 mm | 5.5 | 23 |
| 4.5 mm | 5.9 | 22 |
| 8.2 mm | 10.7 | 44 |
| 9.9 mm | 12.9 | 15 |

The two thinnest are 2.58 mm in 3.97 mm of stock: about half as
wide as they are deep. This is the skinny neck the owner means. The
three-layer stock is the first answer to it; a change of shape is
the second, and not drawn.

- The four thin necks are where the lobes hang on, and they point
  four ways, so no way of laying the tile on the board suits them
  all. Counting each thin neck as its width times the sine of its
  angle, a rough rank and not a strength, the worst neck is 1.65 mm
  as drawn, which is the best there is, and next to nothing at the
  worst. (At 9 mm: 2.1 as drawn; 1.4 with the tile narrowest across
  the grain; 1.0 with its longest size along it.)
- The tile's size is a weak lever on the necks. The thinnest neck by
  edge length, with the same gap and rounding: 3.1 mm at 8.5, 3.3 at
  9, 3.5 at 9.5, 3.8 at 10, 4.0 at 10.56, 4.2 at 11, 4.7 at 12. The
  angles to the grain do not change with size.
- None of this is a measured strength. Experiment E in
  `docs/briefs/missing-piece-experiments.md` breaks a tile by hand.
