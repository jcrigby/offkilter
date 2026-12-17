# Handoff: where the Spectre stick machines stand

Written on 2026-11-19 at the end of a session that had run for two
weeks, for whichever session picks the work up, and for the owner to
correct. It holds what was only in that conversation: what the owner
has bought and measured, what is waiting on whom, and things said in
chat that are written nowhere else. The designs themselves are in
their own READMEs and in `docs/DECISIONS.md`; this does not repeat
them. When something here goes stale, fix it or delete it.

[`HANDOFF-PIN-SLED.md`](HANDOFF-PIN-SLED.md) is a later session's:
the tile's pin-router sled, the dome router and the puzzle sphere
(2026-12-17).

## What is being built

A machine to mill the leaning half-ellipse Spectre tile round one
solid stick, 200 mm long, to be sliced into tiles for a box lid. Three
examples, each with a regression test in `crates/ok-render/tests/`:

| | what | state |
|---|---|---|
| `examples/rail-positioner` | two-axis positioner on the owner's two sets of 20 mm round rail, holding the Bosch Colt | drawn 2026-11-27 from catalogue sizes of the rail; the sled reads it |
| `examples/router-positioner` | the first positioner: three nested plywood boxes | superseded for the sled, kept: it holds the router's measurements, the mount and the liner |
| `examples/stick-sled` | the stick on a sled, a wheel on its own spindle, a screw feed, a Pico controller | automatic since 2026-11-19; a precheck table before any real stick; nothing ground on its rods since 2026-11-20 |
| `examples/tile-pantograph` | a hand-guided 3:1 pantograph for the same tile: straight-cut plywood, the rail as pivots, a printed 3x pattern | drawn 2026-11-30; the pattern plate and a roughing sleeve are STLs; nothing built |
| `examples/tile-pin-sled` | a hand-guided pin router for the lid's tile, one to one: a 3/32 in bit in a table, a pin over it, a printed sled with six tiles as islands on one channel, a lift sheet for the first pass so the bit is set once | drawn 2026-12-17, the owner's ideas (the sled, then six to a plate and the lift sheet); the sled, a setting block, a height gauge and a pin holder are STLs; nothing printed or built. The owner means to ship the curvy puzzle first and turned to this for it |
| `examples/stick-finish` | two printed sanding forms, two scraper blade templates, a captioned animation of the whole job | drawn; nothing printed |
| `examples/stick-billet` | the tiles' 3 mm pieces stacked on brass rods and milled by the sled in two stages: no sawing, face grain | planned and drawn 2026-11-19; the comb, far plate and drilling jig are STLs; nothing printed |

**Nothing has been built, and nothing is queued to print.** Every
holding and timing figure in the sled is an estimate until the
precheck has been run on a real machine.

## What the owner has, has ordered and has measured

| | |
|---|---|
| router | Bosch Colt, North American, 1/4 in collet. By the owner's callipers: 90 mm from the dial's housing to the chin; body 69 mm on the plastic, the aluminium ring (70.71) slightly proud; spindle flats 9.49 ("maybe it's not metric": 3/8 in is 9.525); 30 mm from the rim to the nut's face with a bit tightened; a shank bottoms 32 mm in from the tightened nut's face; 51 mm of bare round from the rim to the rubber grip |
| bits | Freud 04-110 (1/4 in straight, 2-7/8 in long) and Freud 72-405 (1/8 in tapered ball tip, 2-1/2 in long): ordered, the owner confirmed the specifications |
| abrasive | 3M 268L aluminium oxide microfinishing film, PSA, 8-1/2 x 11 in sheets: one each of 100, 80 and 60 micron |
| scraper | card scraper stock, to be scored with a grinder and shaped without overheating |
| plywood | **not bought yet.** The models take 1/2 in as 12.7 and 3/4 in as 19.05 |
| printer | Bambu Lab P1S; prints are asked for by a GitHub issue, `docs/PRINTING.md` |
| photographs | three of the router (side on the measuring sheet, rear, nose). They are **not in the repository**; the positioner's README records what was read off them |

The owner looked at buying a four-axis CNC instead (see below) and on
2026-11-19 decided to stay with this machine.

## Waiting on the owner

- **Plate clear, every time.** No print is asked for without the
  owner's yes for that print. Also standing since mid-November:
  "don't print anything yet because I have a few more ideas."
- **Plywood thicknesses**, when the sheets are bought: `PLY` and `T12`
  in `rail-positioner/build.py`, `T12` and `PLY` in
  `stick-sled/build.py`. Then regenerate both. The positioner writes
  a cut list; the sled does not yet, and a cutting plan per sheet has
  not been written (the owner spoke of 30 x 30 in sheets: confirm).
- **The bits, when they arrive:** overall lengths (73.0 and 63.5 mm)
  and the 72-405's tip (3.175). Constants `ROUGH_LONG`, `BIT_LONG`,
  `BIT`, `TAPER_L` in `stick-sled/plan.py`.
- **The film's thickness** by callipers: `FILM = 0.20` in
  `stick-finish/build.py` is assumed.
- **The scraper stock's thickness and width.** The blade holder, the
  owner's "hybrid micro scraper finger plane", is not drawn for want
  of them. The two blade templates are.
- **Whether parts for the earlier sled were already bought:** an 852 mm
  belt, a 20-tooth pulley, two KFL001 flange bearings, a toggle clamp.
  The automatic sled needs none of them (the clamp only if the lock is
  fitted). Its shopping list is under "To buy" in its README.

## Nothing is ground on the rods (2026-11-20)

The owner cannot grind hardened rod ("I don't think I can grind the
hardened steel rods"), and the sled as first drawn wanted three
grinding jobs: a three-flat point on the tail spindle, a flat for the
disc's hub, a roughened end for the socket's epoxy. All three are
gone, in `examples/stick-sled`:

- **Tail:** the rod's plain end sits 8 mm into a 12 mm hole in the
  stick's end (in the billet, in the cap). It only centres and pushes.
- **Head:** two face-mount clamp collars (Ruland FHT-MCL-12-F: 12
  bore, 28 across, 11 wide, found by search, its tapped holes' circle
  not confirmed), one behind the socket and one on the disc. The
  socket bolts to its collar; no epoxy. The owner remembered an idea
  of a non-circular end for epoxy; it is in no file here, and the
  collar took its place.
- **Two jack screws** through the socket's floor, 19 mm either side
  of the axis, since one on the axis is where the rod is.
- The owner's understanding, confirmed in chat: every joint from the
  wheel to the wood must not slip, and the look for the wheel's mark
  sees only as far as the disc. The tail may turn freely.

## The billet, as decided in chat on 2026-11-19

The owner's idea, `examples/stick-billet`; its README and the last
entry in `docs/DECISIONS.md` have the design. Decided in chat:

- **Pieces 3 mm, solid wood.** The blank grown to **55 x 48** ("55 x
  48 is fine").
- **#6-32 brass rod everywhere**, the owner's "fine rod across the
  board", for the four first-stage rods and the three in the comb.
- **One corner rod moved in** toward the flute: the owner drew an
  arrow on the picture. It frees the flute for a finger.
- **The double-sided tape** the owner floated between pieces is not
  used: a rod through every piece holds it against turning, and tape
  would make taking the stack apart messier.
- The owner caught the first plan's error (rods left on islands of
  wood). Tabs fixed it.
- **Springy cauls**, the owner's idea (2026-11-20): the rods are at
  the corners and the tile in the middle, so the far plate is crowned
  0.3 mm and the cap has a paper shim, and the clamp goes down the
  middle. The owner asked for a three-sided crowned caul at the tail
  too; the comb's plate is that caul, but flat: a crown on it put
  26 MPa in a 4 mm print.
- **Tabs are 6 mm**, not 4: a holding model was asked for ("do you
  have a way of predicting if the tabs are strong enough?"), and at 4
  the tabs alone were at what wood takes across its grain.

`out/stage1.csv` and `out/stage2.csv` are tables the controller takes
as they are; each is copied to the Pico as `passes.csv` for its stage.
Every bite of both is within the sled's estimate of the belt's hold.

Open on the billet:

- Nothing designed is left open; nothing is built. `out/dry1.csv` and
  `dry2.csv` are a five-minute dry run before each stage, no bit in
  the collet, to see the collet nut pass the bigger blank and the comb.
- The comb's 0.15 mm fit on the finished edge is a guess: print its
  plate alone first and try it.
- **If the stack slips in stage 2: dummy pieces** (the owner's idea,
  2026-11-20, set aside as possibly over-engineering; not drawn).
  Full-size scrap pieces slipped into the stack at intervals after
  stage 1, each with three holes at the stage-2 rods and open slots,
  not holes, at the four old rods, so it slides in sideways with the
  nuts eased. Stage 2 mills each down to the tile and three tabs
  round the new rods. They would tie the three rods and fingers
  together along the stack. They cannot go in at stack-up: stage 1
  would mill their tabs off, the stage-2 rods being in what it cuts
  away. What it costs: the clamp is eased to get them in, when a
  piece can shift 0.08 mm in its holes; and the tiles between two
  dummies are still held sideways only by the fingers and the clamp.
- The holding figures (248 N in the middle, 2.5 times the heaviest
  turning) are from tables: the print's stiffness, friction 0.3, wood
  at 4 MPa across its grain. The owner can check them with a coupon:
  one piece cut to the first stage's shape, its four corners held,
  and a weight hung from the tile. 1.5 kg is the heaviest cut.
- To buy: about 1.3 m of #6-32 brass rod, seven small-pattern #6-32
  nuts (1/4 in across: a standard 5/16 nut does not fit the flute
  finger's plate), three #6-32 heat-set inserts, a #6-32 tap with its
  #36 drill, a #27 drill, a 12 mm brad-point drill, and 12 mm Baltic
  birch plywood for the cap.

## The rail, as decided in chat on 2026-11-26 and 27

The owner has **two sets of VEVOR 20 mm round rail, complete and
uncut**: each two 1000 mm shafts, four SK20 end supports and four
SC20UU blocks. They were bought for the router lift ("the original
pin router or something") and the duplicator example was drawn round
them.

- **Under the sled: tried and given up.** The owner asked whether the
  sled could ride on them. It was drawn and failed its own check: the
  shafts have to go under the sled, the stick is then 177 mm above
  them, and over a 600 mm span the stick leans about 0.030 mm under a
  finishing bite. The sled stays on its fences. The half-made build
  was not kept; the sums are in the sled's README, "Why the sled is
  not on the rail".
- **On the positioner: done**, `examples/rail-positioner`, at the
  owner's yes. All eight supports and blocks, two of the four shafts
  cut. The sled's table is the same rows.
- **The owner's callipers, 2026-11-30** (five photographs, not in
  the repository): a support 60.22 across its base, 19.99 thick,
  50.84 tall; a block 50.06 long and 40.67 tall. So 51 is a
  support's whole height and its shaft's centre is at 31, where both
  rail models had 51; a block's is taken as 21 (had 25). Both were
  rebuilt: the positioner came 48 mm narrower (259 x 392 x 398), and
  the pantograph's router link got a layer of packing under its
  supports. The sled's table is still the same rows.
- **The rock test passed** (the owner, 2026-11-30: a block on a
  clamped shaft, no play felt). `PLAY` stays 0.02 in both models as
  the worst case; the positioner's plungers are insurance.
- **The two centre heights, 31 and 21, are right** (the owner,
  2026-11-30). A block is 54 across its shaft and 50 along it: the owner
  first said 50 wide, the tracing below showed it is not square, and
  the owner agreed. Both models have 54. The owner then
  traced a block on the measuring sheet and marked its four threaded
  holes (photographs, 2026-11-30): they read 40 x 40 mm, centred. The
  tracing reads about 50 one way and 54 the other, which is how the 54 across
  was caught.
  The pantograph's bolt holes were then drawn (`out/holes.csv`,
  and a table of bolts in its README) on three sizes that are not
  confirmed: M6 (the owner has no bolts and did not know the
  thread), a support's holes 47 apart (read off a photograph; a
  catalogue says 45) and its foot 8 thick. Advice given: take a
  block and a support to the shop. The owner said to leave the positioner for now:
  the pantograph is the one being worked toward.
- A VEVOR compound cross-slide table was also looked at (the owner
  sent a link, which could not be opened from the session; its
  travels were never found). Set aside: a hand-feed dovetail table is
  the wrong thing for 300 m of power feed a billet.
- A Genmitsu 4th-axis rotary module (SainSmart; the owner sent two
  screenshots on 2026-11-27) was looked at as a ready-made headstock
  and tailstock, and set aside. By its listing: a 310 x 125 plate,
  14 to 124 mm between chuck and centre, a four-jaw chuck gripping 2
  to 50 mm, centre 50 mm over its plate, a NEMA 17 through a 10:1
  planetary gearbox, smallest move 0.1 deg, no accuracy stated. Too
  short for the 200 mm billet unless remounted, the chuck too small
  for the far plate's boss unless that is made smaller, and the
  gearbox's backlash the real objection: the sled's belt has none. A
  review the owner read said the same of the backlash.
- The owner also asked "maybe I should just build my own CNC?" and
  was told the sled and positioner are one; the goal given was tiles
  for a series of puzzle boxes, then more series. Thirty boxes of a
  hundred pieces is about 55 billets and 190 hours of machine time.

## The pantograph, as decided in chat on 2026-11-30

The owner had built nothing, was second-guessing the sled, and went
back over hand methods: a template and bearing bit (the pieces are too
small), a scroll saw on a stack of four, and a pantograph, which
another session had once suggested. The owner sent Matthias Wandel's
3-D pantograph plans.

- **Wandel's plans are not in the repository** and must not be put
  there: his notice asks that they not be posted. They were read from
  a scratch folder. What they showed: his design names the Bosch Colt
  as ideal, reduces 2:1 or 3:1, and at 3:1 the bit covers 200 x 90 mm.
- **`examples/tile-pantograph` is a different lay-out**, drawn at the
  owner's two asks: every wooden part a rectangle of glued-up Baltic
  birch, for a track saw and a mitre saw ("all I need is ripping with
  track saw and chopping with miter saw"), and the 20 mm rail as the
  pivots, which the owner thought might be a waste and is not.
- **It takes the rail from the rail positioner.** Both use all eight
  supports and blocks. Which gets built is the owner's to say; the
  advice given was the pantograph for a first box, the sled if thirty
  boxes by hand is too much.
- **Advice given and standing:** scroll-saw or pantograph a few tiles
  and lay them out with the 0.7 mm gap before building anything
  bigger. How accurate a tile has to be is not known, and it decides
  between hand work at about 0.1 to 0.2 mm and the sled at 0.005.
- Open on it: bolt holes, a fence for the blanks, a glide under the
  far end of arm 2, and letting the linkage down in steps for a stack.

## The scroll saw, as the owner brought it on 2026-12-03

The owner bought a used DeWalt 20 in scroll saw (DW788) with its
stand, and brought a brief written in another chat:
[`docs/briefs/missing-piece-scroll-saw.md`](briefs/missing-piece-scroll-saw.md),
filed as it came. Read it. In short:

- **The lid's tiles are to be scroll-sawn**, a whole lid from one
  blank of one quiet species, the kerf being the gap. The box is
  called the Missing Piece and has a rotating top piece.
- **The tile's shape is to be fixed as a versioned standard** (edge
  length, edge curve, 0.7 mm gap, handedness), so tiles from any lid
  can be pooled, and checked in a printed go/no-go gauge drawn from
  the repository's geometry. Thickness is 3/16 or 1/4 in, undecided.
- **The 0.7 mm gap is the design's, not a blade's** (the owner,
  2026-12-03): it looked good, and it leaves room for later puzzles
  that use tiles as buttons.
- **The experiments come first.** The owner asked for a plan that
  settles the open questions by a novice's own results at the saw:
  [`docs/briefs/missing-piece-experiments.md`](briefs/missing-piece-experiments.md).
  It needs three full-size paper patterns that are not drawn yet.
  The standard is fixed after the results, not before.
- **A calibration print is drawn, at the owner's asking**
  (`examples/tile-gauge`): the tile as a positive and as a pocket in
  a plate, an L and two slots, with micrometer places marked. It
  finds `COMP_OUT` and `COMP_IN` for the gauge. Sent to the printer
  on 2026-12-03 as one plate in PLA (the owner's choice: the queue
  slices for PLA), jcrigby/offkilter#149, 42 minutes and 22 g.
  Printed. The tile's three sizes read 44.18, 50.40 and 43.11
  (0.40, 0.24, 0.24 under). The three places are local maxima of
  the tile's width, so a micrometer's squeeze turns the tile to a
  smaller reading: the build's claim that it would sit square was
  wrong, and the README now says to take the largest reading. The
  two arms of the L are alike and want a mark for X in the next
  version. All the readings are in the example's README. Outsides and
  holes both came out small: 0.4 % of shrinkage along X, and along
  Y 0.13 to 0.19 under at every size, which is not explained. The
  tile drops in dots up and not turned over. The plate is redrawn
  0.4 % up (`SCALE`) with a dot on the L's X arm, for a second
  print: not sent, ask about the plate.
- **The tile feels too large** (the owner, 2026-12-03, with the
  printed 51 mm tile in hand). `examples/lid-sizes` draws the lid on
  paper at full size, one page a lid: 3.5 and 4 in at edges 8.5, 9.5
  and 10.5 mm, then, on "let's split the difference", 3.75 in at
  9 mm (the owner's message was cut short and read "3.75 lid p mm
  spread pieces": "spread" was the owner's word for the tile's size,
  so 9 mm pieces; they said so after). The owner then gave the
  method: tiles sawn one by one, not from one
  sheet, because a kerf cannot be the 0.7 gap without sanding; all
  from the same stock; the grain along each tile's longest size;
  assume a cut to the line makes a perfect tile. `out/tiles.pdf` is
  a pattern for that, drawn unasked on a misreading of "spread" as
  drawn apart, for 3.75 in at 9 mm, 25 tiles and spares. The owner
  then asked for it narrowest across the grain (41.5 by 30.5 mm,
  against 43.1 by 35.3 longest along) and for a grain check, which is
  in the example's README with a picture: two necks of 3.3 mm and
  two of 5.5 hold the lobes on and point four ways, so no grain
  direction suits all; this one leaves them at 35, 25, 45 and 15
  degrees to the grain, and the best by a rough rank is the grain
  112 degrees round from it. The owner then asked for that best layout on
  strips 1 3/4 in wide (2026-12-04), and the pattern is so drawn:
  tile 36.1 along the grain, 42.9 across, 0.77 mm of strip each
  side. The stock, as the owner has it in mind: no band saw; a
  3/4 in board ripped to 1 3/4 and split in two on the table saw
  (two 5/16 halves, 1/16 to clean off each; a bought 1x4 at 3 1/2 is
  1/8 too narrow for two strips), or, from a screenshot sent
  after, 8/4 quarter-sawn sapele (Woodworker's Source, 12.99 a board
  foot) with 1/4 in slices off its edge. Then 8/4 cherry from the same seller (9.99 a
  board foot, surfaced to 1 13/16 in, the owner read it off the
  listing): plain-sawn, so edge slices show quarter-sawn faces, where
  the quarter-sawn sapele's would show flat-sawn and lose the ribbon.
  The pattern's strips are now 1 13/16 in for it. Nothing bought
  that I know of. This
  answers the experiment plan's D2 by the owner's choice before any
  sawing, and the plan is not rewritten for it yet. Whether 3.75 in
  and 9 mm is the final size was not said in so many words. The second calibration
  print, the gauge and the saw's patterns all wait on it, since the
  plate is drawn at 10.56.
- **The stock may become the owner's own plywood** (2026-12-04,
  talked over, nothing made or bought). Solid stock was heading to
  1/4 in slices off 1 3/4 in squares or 8/4 cherry; then the owner
  proposed gluing up 1/16 in veneer, good wood on the face and
  poplar under it, and likes the striped edge as part of the piece.
  Their latest form is four layers, the outer two sanded to a final
  thickness. What I told them: four layers want the two middle ones
  parallel to each other and across the faces (0/90/90/0), which is
  balanced and puts half the thickness's long grain through every
  neck; alternated (0/90/0/90) it is not balanced and cups. With
  cross plies the grain layout and the strip width stop mattering,
  so the pattern in `examples/lid-sizes` would be re-laid for sheet.
  Not checked: who sells 1/16 in veneer in the woods wanted.
  How the owner means to make it (same day): veneer cut into
  strips with razor blades, no saw; the strips glued in stacks
  between cauls; each glued strip then sanded to thickness on a
  sled of their own design: paper on a flat bed between two rails,
  the strip in a fixture whose wings land on the rails at the final
  thickness. Not drawn; offered.
- **"New plan": Ocooch Hardwoods' scroll saw lumber** (the owner's
  link, 2026-12-04; nothing bought that I know of, and the owner did
  not say whether this replaces the home-made plywood or supplies
  it). Their "Project Ready" boards are solid wood, sanded both
  faces, 24 in long, exact widths (cherry and walnut 4, 5, 6, 8, 10,
  12 in), in 1/16, 1/8, 3/16, 1/4, 3/8, 1/2 and 3/4 in, poplar among
  some thirty species; they also list plywood and thick-cut veneer.
  Prices read from the species pages that day, 4 x 24 in boards:
  1/4 in cherry 4.15, walnut 5.53 (4.15 on sale), hard maple 4.20,
  poplar 4.00, mahogany 5.65; 1/16 in cherry 3.45, walnut 4.35,
  hard maple 3.50, poplar 2.90, mahogany 4.50; 1/8 in poplar 4.00.
  1/8, 3/16 and 1/4 cost the same. Shipping not read. So a lid's
  wood is about 4 to 6 dollars solid, and 10 to 13 as the owner's
  own four-layer plywood (a face and three of poplar). A
  1/4 x 4 x 24 board holds 28 tiles of the 9 mm tile in the
  best-neck layout, two rows of 14: one lid a board. The session
  moved to a cloud environment named `offkilter` that allows
  ocoochhardwoods.com, made to read that page.
- **Lids in batches from one plan** (the owner's idea, 2026-12-04,
  not drawn): a 6 x 6 plan of lids cut from one continuous tiling,
  margins between lids, the tiles on a boundary split and shared by
  the two lids, glued up as four 3 x 3 arrays; every lid unique
  (the tiling never repeats), and less waste. Counted with
  `add_spectre` at 9 mm, 3.75 in lids, 1/8 in margins: 25 whole
  tiles for a lid on its own, 161 for a 3 x 3 array (17.9 a lid),
  586 for the whole 6 x 6 (16.3 a lid). The owner then said wider
  margins help, that a tile shared between two arrays would have to
  be split before glue-up, and asked for the 36 mapped with one gap
  everywhere and such tiles made two, three or four times instead:
  `examples/lid-sizes/out/plan.pdf`, at a 1/4 in margin I chose
  (618 tiles in the plan, 684 to saw, 19.0 a lid; 63 made twice and
  one four times). The owner also asked for a 2D option, so a plan
  like this need not be built as solids, then for it to be built:
  `spectre_layout` in `ok-mcp` (docs/MCP.md), which the example now
  uses. And for the 36 drawn as the customer's lids in three greys,
  without the duplicate-tile colours: `out/plan_grey.pdf`; about one
  gap in twelve has the same grey both sides, which three shades
  cannot avoid. (Those counts are at the 1/4 in margin; it is 3/8
  now, see below.)
  The owner's answers (2026-12-05):
  - **Some tiles are glued and some are not.** The "missing" piece is
    nowhere on the lid: a ceramic one is in the hidden compartment.
    Two others are loose: they sit on top of the assembled part of
    the puzzle and are linked into its workings. The rest are glued
    down. Which two, and what they are linked to, has not been said;
    the plan's maps draw all tiles alike.
  - **The margin is 3/8 in**, to be verified by slicing one ("is 1/4
    enough? ... let's make it 3/8 and verify that"). `MARGIN` is so
    set: 644 tiles in the plan, 700 to saw, 19.4 a lid, 53 made twice.
  - **3.75 in is liked; 9 mm waits on a print.** The owner asked for
    a 3D print to validate the 9, with the top edges rounded as the
    earlier line sample's were (`spectre-cauls/gap_sample.py
    --round`), which they found a useful picture of rounded-over
    tiles. `examples/lid-sizes/sample.py` draws it:
    `out/lid_sample.stl`. The first drawing had 3 mm pads (dry run
    jcrigby/offkilter#152: 1 h 19 min, 35.9 g); the owner asked why,
    and then for full-height tiles with three taken out to show the
    layer under them and one of the three printed beside the lid,
    the three being the nearest to the lower right corner that are
    over 60 % of a tile. So drawn; its dry run
    (jcrigby/offkilter#153) is 1 h 34 min and 43.8 g.
    The owner said the plate was clear and it was sent the same day,
    jcrigby/offkilter#154; the printer took it. What the owner makes
    of the 9 mm tile in the hand is the next thing to hear. The plate
    needs clearing again before any other print.
  - **The print was held and the lid changed (2026-12-05, the
    evening's print, the next morning's verdict).** Everything in
    this list computed for 3.75 in, 9 mm, 0.7 mm and 1/4 in solid is
    superseded: the counts, the pattern, the sample and **every wood
    order below** (they are for 1/4 in boards; the stock is now
    veneer). The owner's words: "it needs a bezel/frame 1/4 inch not
    mitered, two sides full length, the other two butt joined. This
    design allows a future version to have the field and short ends
    to slide between the long sides"; "it needs to be smaller, 1/2
    inch alone to allow for the bezel and another half inch to make
    the over all size 3-1/4"; "pieces scale to match above changes
    and independent of that the piece thickness becomes 3/16 and
    made from three layers of 1/16 veneer"; "I'm open to
    modification to shape to deal with the skinny neck problem but
    for now just scale it down to fit in the 3 and a quarter
    window"; then "All gaps .5 mm between pieces and between field
    and bezel".
    - That was drawn (1/4 in frame, 2 3/4 in window, 6.6 mm tile)
      and the owner, seeing it: "Lovely, one change is obvious. The
      bezel width needs to be 3/16. Detail- let's make it appear to
      be fabricated from 1/4 the a window is cut from it and the
      resulting sides become 3/16. The window is routed with a
      rounded bit so the field has rounded corners".
    - As drawn now (`examples/lid-sizes`, README "The lid as it
      stands"): 3 1/4 in over all; the frame glued up from 1/4 in
      sticks, butt-joined as said, and its window then routed
      1/16 in wider all round, so 3/16 in sides, a 2 7/8 in window
      with round corners, and the look of one piece; 72.025 mm
      field with its corners rounded to keep the gap; tile edge
      9 x 2.875 / 3.75 = 6.9 mm with its inside corners scaled too;
      3/16 in thick. **My readings, not confirmed:** the lid stays
      3 1/4 in over all and the window grows (the other reading
      keeps the 2 3/4 in window and a 3 1/8 in lid); the tile grows
      with the window; the corner radius is 3/32 in, a 3/16 in bit
      (the owner said "a rounded bit", saw 1/8 in drawn and said
      "Make the corner radius a bit tighter"); and the frame is
      still four sticks, routed after the glue-up, not truly one
      piece of 1/4 in stock.
    - The thinnest necks are now 2.58 mm (3.3 before) in 4.76 mm of
      stock. Shape changes for them are welcome later, not drawn.
    - The owner went to the local Rockler the same day for 1/16 in
      veneer, to try the three-layer stack: cutting it, the glue-up
      and the sawing. Not said: the species, the size of blank that
      makes, or which way the middle layer's grain runs. The sawing
      pattern is still on a 4 x 24 in blank for want of a size.
    - With a 0.5 mm gap the scroll saw's kerf (0.4 to 0.5 mm) is the
      gap, near enough, which was the reason for sawing tiles one by
      one from the same stock. Whether that reopens stack or sheet
      sawing has not been raised with the owner.
    - `out/lid_sample.stl` is redrawn for the new lid, frame and
      all, and at the owner's asking with no flange past the frame
      and the frame 1/4 in tall ("I think the production box frame
      will be 1/4 in tall so that allows for the 3/16 tall pieces to
      rest on a floor"): the base is that 1/16 in floor (120 x 83 mm
      plate, 6.35 high), and was not sent as it then stood (it
      went later, much changed: see the last line of this list).
    - **How the lid is built, said later the same day.** The field's
      tiles "are actually just 1/8 inch", glued to a 1/8 in floor
      that is let into the 1/4 in frame. The owner said the floor is
      "inset just 1/16" and that the pieces "come up ... flush with
      the frame"; with 1/8 in tiles that is one or the other, and it
      is drawn flush, the floor wholly in the frame (`INSET`). I put
      the question; it was not answered before they went on. Then
      the caveat: of the three "loose" pieces one is truly loose, in
      the hidden compartment; "the other 2 are glued on top of the
      glued in pieces, so that it looks like you're putting together
      a puzzle ... they're attached through drilled holes into the
      mechanism inside the box. The exposed floor is completely
      empty." Those three are 3/16 in, "more substantial and easier
      to manipulate". And: a piece that rotates "could actually
      cantilever a bit over the edge of the hole down to the floor".
      So three tiles are out of the field and the floor shows bare
      there; which three, and where the two sit, is not said. The
      sample has the three nearest the lower right corner out, two
      of them standing on the field clear of the holes (so the print
      needs no support) and one beside it.
    - **Then one thickness for every tile.** Seeing that drawn:
      "it's visually unappealing to see that the assembled pieces
      are not as thick as the loose pieces ... make them from 3
      layers of 1/16 inch veneer, but then we sand them halfway
      between 3/16 and 1/8, whatever that is, and then have the
      assembled pieces and the loose pieces all that thickness."
      That is 5/32 in (3.97 mm). To keep the field flush with the
      1/4 in frame the 1/8 in floor now goes 3/32 in into it and
      stands 1/32 in below; that consequence is mine and the owner
      has not seen it put that way. The sample is 120 x 83 mm on
      the plate and 10.3 mm high; its base is the floor only as far
      as it is inside the frame.
    - **Then the two on top moved, and chamfers.** "position the
      loose piece in upper left hand corner to overlap the frame and
      then push the other loose piece closer to it and over lapping
      the frame also"; "chamfer the corners of the frame, the top
      corners and the vertical corners, and increase the fake
      chamfer, the stepped chamfer ... on the pieces ... because I
      couldn't see it at all in the image." Drawn: the two tiles as
      said; 0.6 mm on every tile's top edge; 3/64 in on the frame's
      top outside edge and upright corners. All the sizes are mine.
      The old roundover could not be made bigger from the tiling
      (it refuses the gap), so `sample.py` now steps the chamfers
      itself and writes them into the STL.
    - **Sent to the printer** once the owner said "Bed clear so
      print when ready": jcrigby/offkilter#155, sliced to 1 h 8 min
      and 31.7 g, and the printer took it (2026-12-05). The owner's
      The plate needs clearing again before any other print.
    - **The verdict (2026-12-06): "It's fantastic now i just need
      get good at scrolling".** So the lid as printed stands.
    - **A mechanism idea from seeing the two tiles on top**, the
      owner's, not designed or drawn: both tiles spin freely but
      only about 270 degrees; turned to a certain point they look
      as if they could engage with each other "but not quite"; push
      them apart and there is clearance enough for them to mesh;
      once they mesh the top can slide a bit; once the top has slid
      a drawer can pull out of a side. My notes back to the owner,
      none of them agreed: the tile's bump and dent are one curve,
      so two tiles do nest, at the spacing and angles they have as
      neighbours in the tiling, and that pose can be the key; the
      pivots would ride in short slots sprung together, the slots
      hidden under the tiles; the real gate (a bar through notched
      discs on the posts under the floor) should do the locking,
      not the wooden lobes; and the tiles now lap the frame, which
      matters if the field slides against it.
    - **Worked out and animated at the owner's asking**
      (`examples/lid-sizes/mesh.py`, `out/mesh.gif`; README "The
      two tiles on top as the lock"). It holds up: of the 25 ways
      two tiles are neighbours, one puts the posts 25.7 mm apart
      and leaves the tiles a large region to turn in at rest (each
      swings 246 or 270 degrees with the other parked), with the
      meshed pose cut off from it and reached only by pushing the
      posts 3.1 mm apart. The nearest turning alone gets is 26 and
      28 degrees short. The way in is narrow (0.1 mm to spare as
      computed), so it is a thing to try with two real tiles on
      pins before anything is built on it. The script takes four
      minutes. The posts' place on the lid is its own,
      further in than the print's two tiles; `sample.py` is not
      changed. The slide and the drawer are only staged, in the
      movie below.
    - **The owner's refinement, the same day**: "Ive seen puzzles
      where part of the mechanism is what appears to be a flat
      fixed surface will actually push in. Not straight in but
      spring loaded hinges in. Imagine the upper left piece has no
      slot so it can spin but the post is fixed. The other piece
      closer the the bare floor can only slide in you push the
      spring loaded floor next to it". `mesh.py` and the GIF now
      show that: post A fixed, post B in a 4 mm slot running away
      from A toward the bare floor (it ends 5.1 mm short of it),
      the floor drawn dark while held down. The numbers did not
      change, since only the posts' distance matters. Mine and
      unconfirmed: that the whole bare floor is one flap, that it
      hinges on the right-hand frame side, that it re-locks the
      tile when let go once meshed. No hinge, spring or catch is
      designed.
    - **"Is there a flap floor that works for all the unique
      versions on the map"** (the owner, 2026-12-06). Measured over
      the 24 lids of the plan, in a scratch script, nothing
      committed: not as one shape. With the print's rule (the three
      tiles of 60 % or more nearest the lower right corner) the
      bare floors share 1 mm2; taking the three nearest the centre
      instead, 17 mm2; one tile over any chosen point, 5 mm2. The
      bare floor is 777 to 1067 mm2 and lies somewhere in x 19..72,
      y 0..62 of the 72 mm field. With the posts where `mesh.py`
      puts them, the slot's distance to the bare floor runs 0.1 to
      15.1 mm by lid (median 8.2; it runs into the bare floor in
      3), the fixed post's hole lands on a gap between glued tiles
      in 14 lids and the slot in 18. (Corrected 2026-12-08: I had
      first measured with the posts 5.3 mm out of place each way,
      taking `on_lid` for lid coordinates when it is the field's,
      and wrote 15.9, 11 and 21. The figures along the diagonal,
      the planks' and the nudge's, did not depend on it.) What I put to the
      owner, not agreed: make the mechanism the same under every
      floor and the flap's top unique, the offcut sawn from that
      lid's own floor along the bare outline and glued to a
      standard hinged plate; and choose each lid's three tiles to
      suit the sliding tile, not by the corner rule.
    - **The owner's answer**: "I believe the two pieces can have a
      fixed location" (they can: they stand on the tiling, not in
      it) and "a square flap that is about 1.4 of the puzzle and
      always the bottom right quarter might work" (read as 1/4).
      Measured the same way, taking out in each lid the three tiles
      of 60 % or more with the most area over the square, and
      letting glued tiles that straddle the seam stay on the fixed
      floor and overhang the flap, which drops away under them.
      For a 36 mm square (a quarter of the field): the straight
      seam shows across bare floor for 12 to 48 mm of its 72
      (median 28); 59 to 71 % of the flap is bare; every lid has
      small cut pieces in the corner that lie wholly on the flap
      (up to 325 mm2), to ride on it or be left out; 9 straddling
      tiles over 8 lids have under 30 % of themselves on fixed
      floor to be glued by. At 44 mm the seam shows 2 to 25 mm
      (median 12) but 16 tiles over 12 lids are poorly held. The
      sliding post's slot ends 1.2 mm from a 36 mm flap's edge (not
      the 6.5 mm from its corner first written: the same slip) in
      every lid. Not decided: the flap's size, whether a seam
      showing is acceptable, what becomes of the corner pieces.
    - **The owner's way out of the showing seam**: "We could make it
      work by making the floor look like planks and fake and real
      seems look the same. Many puzzle boxes have veins the look
      like joints but they are decoys". So the floor is scored with
      decoy joints and the flap's real seam is one of them; a seam
      showing no longer counts against a flap size. Mine, not
      agreed: a square flap has two edges at right angles, so
      parallel planks leave one edge as plank ends lined up across
      several planks; a grid of square panels (36 mm, or 18 mm)
      puts both edges on lines that run the whole floor. The decoy
      lines want the same width and depth as the real gap, so cut
      them with the same blade. Nothing drawn yet.
    - **Then**: "The planks could be staggered like wood flooring.
      Also the planks could go diagonal since I think that would
      lend to just one plank being flappable". It does: planks
      running lower left to upper right lie across the sliding
      piece's slot, and one whole plank from frame to frame has
      only its two long edges as seams, both plank joints, its ends
      at the frame; the staggered butt joints are all decoys.
      Measured over the 24 lids as before (three tiles with the
      most area over the plank taken out), for a plank whose near
      edge is 3 mm from the slot's end: 12 mm wide (988 mm2, about
      82 long) is 46 to 64 % bare, median 58 %, with 16 small
      overhanging pieces over 14 lids under 30 % on fixed floor;
      15 mm, 22 over 18 lids; 18 mm, 20 over 14. More weakly held
      pieces than the quarter square's 9, since a long plank passes
      under more of the cut pieces along the frame. Not decided:
      plank width, which plank, the hinge edge, and whether those
      pieces ride on the flap, are left out or are held some other
      way. Nothing drawn yet.
    - **"Can we expand the map to allow for more candidates and
      reject the ones that don't qualify?"** (the owner). Measured
      in scratch scripts, nothing committed, with "qualifies"
      meaning: under the 12 mm plank, no glued piece with under
      30 % of itself on fixed floor and none wholly on the flap.
      On a map four times the size (12 x 8 lids, sixteen arrays,
      a different patch of the tiling) 49 of 96 qualify, but only
      3 of the 16 arrays have five good lids, so throwing out
      whole arrays is dear. Cheaper: the plan already lets each
      lid move 1/8 in each way to cut fewer tiny pieces; asking
      first that the lid qualify, then for the fewest tiny pieces,
      takes the present 24 from 6 qualifying to 21, and the tiny
      pieces from 53 to 69 (counted on a 0.4 mm raster). The three
      that still fail have one weak piece each and are in three
      different arrays, each of which has its one lid over. A
      15 mm plank qualifies far fewer (12 of 96 on the big map).
      Not done: `build.py`'s `plan` does not yet place lids this
      way, and what "qualifies" means is mine.
    - **The flap is a wood spring, not a hinge** (the owner): "It
      does not need to be a hinge and the floor can be two layers
      the the plank layer on top. The non flappy end of the plank
      is glued like normal and a window is routed into the subfloor
      under the end that needs to bend. So it is a wood spring."
      My arithmetic, not a test: a plank 12 mm wide of 1/16 in
      veneer, grain along it (E taken as 10 GPa), as a cantilever
      pressed 1.5 mm at its tip: 40 mm free, 22 MPa at the root and
      2.8 N; 25 mm free, 57 MPa and 11.6 N, too near what wood
      takes; 60 mm free, 10 MPa and 0.8 N. Follows from it: only
      the free length has to be clear of glued pieces, which eases
      "qualifies"; the free length's two long edges are sawn
      through and the decoys scored to match; the sliding piece's
      slot is beside the middle of the plank, where a cantilever
      moves about a third of what its tip does, so where the catch
      takes its motion from is open. Not said by the owner: the two
      layers' thicknesses (1/16 in each would keep the 1/8 in
      floor). The owner's answer to where the catch takes
      its motion: "Pressing the plank could indirectly allow the
      piece to slide", so through a link under the floor, not the
      plank itself against the post. No link is designed.
    - **Research on mechanisms**, asked for by the owner ("It seems
      modern boxes use rare earth magnets a lot but I'm open to
      anything"): `examples/lid-sizes/MECHANISMS.md`. The session's
      network allowed searches but not the pages, so it rests on
      search summaries and says so. Its suggestions (a tongue or a
      magnet-held pin under the plank, notched discs on the posts
      for the top's slide, a sliding key for the drawer, nothing
      worked by gravity) are mine and not agreed.
    - **The movie** (the owner, 2026-12-08): "Add the planks and
      add sides of 4 of the same planks and do a photo realistic
      blender movie the the solve". `examples/lid-sizes/movie.py`
      (Blender 5.3 as the `bpy` Python module, Cycles on the CPU)
      writes `out/solve.mp4`: the lid on a box, in procedural
      wood, through `mesh.py`'s own states (`out/mesh_scene.json`),
      then the top sliding and a drawer coming out with the third
      tile in it. My readings, none confirmed: "sides of 4 of the
      same planks" as each side four 12 mm planks high, so a box
      48 mm tall, walls 3/16 in; the floor's planks 12 mm wide,
      the spring plank's near edge 3 mm from the slot's end, glued
      for 40 % of its length and free for 60 % (57 mm), pressed
      1.5 mm; the three tiles out are the three with the most area
      over that plank (518, 519, 521 on this lid), not the print's
      corner rule; one cut piece (339) lies wholly on the free end
      and rides down with it; the drawer is the middle two planks
      of the right-hand side; the top slides 6 mm away from it. A
      round stick presses the plank, there being no hand. Staging
      only: no mechanism is under the floor, `build.py`'s lid still
      has a one-piece floor, and the movie's frame and tile edges
      are plain bevels. Rendering took 1 h 47 min on
      four cores at 960 x 540. On seeing it: "Change the side
      planks to same wood as the frame. Change the height to 3
      planks instead of 4. Do a single frame render." Done in
      `movie.py` (`ROWS = 3`, 36 mm tall; the drawer is now the
      middle plank alone, which is mine) and `out/solve.png` is
      that one frame at 1280 x 720. `out/solve.mp4` is still the
      four-plank box: not re-rendered, as only a frame was asked
      for. Then: "Show two frames, beginning and end and change
      the view to show more of the side, perhaps a 20 degree
      change": the camera is 20 degrees lower throughout (27
      degrees above level, 22 at the end), and the two frames are
      `out/solve_start.png` and `out/solve.png`. Then: "the camera
      angle of the first image from a higher angle" and "Make the
      three planks about 2/3 of the current width": the opening
      view is 38 degrees above level, the end still 22, and the
      sides' planks are 8 mm (`SIDE_PLANK`), so the box is 24 mm
      tall and the drawer's front 8 mm, which the 3.97 mm tile on
      a thin tray clears by about 0.3 mm: too little to build.
      The floor's planks stay 12 mm. Then: "Add a 4th plank and
      have the drawer use two of them": four 8 mm planks, 32 mm
      tall, the drawer's front the middle two (16 mm), which the
      tile clears easily. Then "Now re-render the full movie":
      `out/solve.mp4` is the current box and camera, 517 frames in
      2 h 14 min.
    - **The owner's first proposal for the mechanism** (2026-12-09),
      in their words: "The axle of the piece that slides is spring
      loaded to want to slide but some prevents it let's call that
      the slide lock. When the plank is depressed the slide lock is
      released and the piece slides allowing the interlock. The
      plank remains depressed. The two pieces are inter locked so
      they align with rails that allow the top to slide. Sliding
      the top releases a drawer lock. Optional- the drawer pops
      open when its lock is released. Reset: Pushing the drawer
      back in resets the drawer lock. The top slid back allows the
      pieces to rotate. Rotating both pieces or one not sure resets
      the sliding piece and releases the plank lock. Done".
      What I measured against it (scratch, `mesh.py`'s pair at 4
      degree steps) and put back, none of it agreed: the tiles
      mesh at the near distance, so "slides allowing the interlock"
      wants the rest position to be the far one and the spring to
      draw the second post toward the first, the reverse of
      `mesh.py` and the movie, where it is pushed away and comes
      back. Held 4 mm out, 85 % of all pairs of angles are free in
      one region that includes the meshed angles (41 % at the near
      distance, where meshed is cut off; 3 mm out is not enough),
      so the tiles spin nearly freely and line up with 4 mm of air
      between them. The way home is within 3 degrees of straight
      over its last 0.75 mm. But 41 % of angle pairs are also free
      at the near distance, so a slide released at the wrong angles
      goes home unmeshed: the slide needs gating on both angles
      (notched discs), which can be the same parts as the "rails".
      Whether turning a meshed tile cams the other back out against
      its spring is not known: `mesh.py` has a path out but says
      nothing of forces. A wood plank held bent while the box sits
      solved may take a set.
      Asked "Do you have fixes for the gaps?", what I offered, not
      agreed and not drawn: (1) gating: a notched disc on each post
      under the floor; the sliding carrier has a finger that must
      enter the fixed post's notch, and a fixed pin must enter the
      sliding post's notch, so the carrier goes home only with both
      angles right, mouths flared for the 3 degree wiggle; pressed
      early, the carrier waits on the discs' rims and clicks home
      when the tiles are turned right; home, the discs are pinned
      and the wooden lobes carry nothing. (2) reset: pull the
      second tile out by hand until the slide lock clicks, since
      pinned discs cannot be turned; or, to reset by turning as
      the owner has it, V-sided notches as cams, their profile
      worked out from the study so the lobes always clear, with
      the top's bar in its own square slots. (3) the plank: let it
      only trip a sprung pawl and come straight back up, so the
      wood is never held bent; this drops "the plank remains
      depressed".
      The owner, thinking aloud ("I'm just blathering"): "The
      simple version is: Slide top back to original position. That
      now longer keeps the drawer lock disengaged so pushing
      drawer it keeps it in. Perhaps if the plank mechanism
      involved slide and press the the opposite restores. Once
      the plank is back the axle is back where it needs to be."
      My reading, put back to them: the plank drives the axle both
      ways (press to unlatch it, slide it and the axle goes home;
      slide it back and the axle comes out), which needs no spring
      on the axle, no slide lock and no reset by turning, and
      keeps no wood bent; the plank then slides in a groove and is
      not glued at one end, its travel has to hide under the
      frame, and since it lies across the axle's travel it drives
      it through a slanted slot or a crank. Nothing decided.
      The owner: "Yes that's what I mean, animate it".
      `examples/lid-sizes/mech.py` and `out/mech.gif` (README "The
      owner's mechanism"): the axle rests 4 mm out, the plank
      carries it home and back, and two slotted discs under the
      floor let the plank slide only with both tiles turned right.
      On seeing a slanted slot drive the carrier: "Use a crank
      instead of the slanted slot"; it is now a bell crank pivoted
      on the box, arms 6 and 12 mm, 79 degrees apart.
      The far position as home, the discs, the 2 mm of plank for
      4 mm of axle and the crank's sizes are my choices, shown to
      the owner in the animation and not yet answered. `mesh.py`,
      `mesh.gif` and the Blender movie still show the earlier way
      round (pushed away and let back) and want redoing if this
      stands.
    - **The owner steps back** (2026-12-09), after asking which
      way the pieces move to engage (closer: they mesh with the
      posts 25.67 mm apart; resting 4 mm out was my change, never
      explicitly agreed): "We have options this is good. The
      current mechanism seems complicated. The complicated linkage
      seems wrong. My intuition is that starting from basics: An
      axle going through two orthogonal slots is fixed. If one
      slot is a T then sliding that slot to align the top of its T
      with the other slot makes to parallel slots so the axle can
      now slide". My reading, put back to them and not confirmed:
      the floor has a slot along the axle's travel; the plank has
      a T, its stem along the plank (which lies nearly square to
      the axle's travel, 101 degrees); with the axle in the stem
      it cannot move; slide the plank a stem's length and the T's
      bar lines up with the floor's slot, and the axle is free to
      be moved by hand. The plank frees the axle and does not
      drive it: no crank, no carrier, no spring. It can only slide
      back with the axle at the stem again, so it stays slid while
      the piece is away. It suits the first way round (rest at the
      meshing distance, push apart, turn in, come back), where the
      tiles themselves are the gate and no discs are needed for
      the slide; the top's slide still needs to know the tiles are
      meshed. It asks that the plank pass under the second piece,
      in a channel under the glued tiles there. `mech.py` is the
      cranked version and is not changed.
      Then: "The plank's T slot is actually in a separate tab
      glued so it is under the floor it actually has the T slot
      and is wider that the plank so it helps secure the plank in
      the floor. On the other end of the plank it buts up to the
      next plank and that is where one presses to allow it to
      slide under its neighbor". My reading, not confirmed: a tab
      glued under the plank, in the subfloor's layer, wider than
      the plank, so it both holds the plank down and reaches
      sideways to the axle with the T; the plank need not pass
      under the second piece after all. The far end of the plank
      is a real butt joint among the decoys: flush, it is the
      latch, end against end; pressed down past the neighbour's
      underside, the plank slides under it, which also hides the
      travel at that end. What I raised: the plank is bent the
      whole time it is slid (a scarfed joint would need less
      dip); a gap the length of the slide opens at the plank's
      other end, which wants to lie under glued tiles; the
      subfloor needs a pocket under the neighbour and for the
      tab.
      Then: "Yes animate it". `tslot.py` and `out/tslot.gif` do,
      on the first way round, from `mesh.py`'s states. Mine, not
      the owner's: stem 4 mm, slot 3.6 mm, tab 28 x 21 mm, the
      plank a 66 mm length pressed 5 mm from its butted end, its
      other end under glued tiles. The owner has not said which
      of the three (push apart with a hinged floor, the cranked
      plank, the T slot) stands.
      Then the owner asked what lets the top slide in the final
      orientation ("Slots on another layer beneath the
      subfloor?"). I offered an off-centre pin in a groove on the
      box; the owner: "Pin sounds fragile and fidley". I offered
      a D disc on each axle and a rail on the box. The owner:
      "I'm thinking a larger diameter axle is a good thing to a
      point", then "Go with 3/16 and draw the D discs and rail".
      `tslot.py` has both. Mine: discs 22 mm, flat 5.2 mm from the
      axle, rail 10 mm, the second rail on the far side of the
      second disc (added because that disc moves away from the
      first rail when pushed; the owner has not seen it argued),
      stem 5.5 mm, travel trimmed to 3.5 mm. The axles must now
      be glued to the tiles and turn in the floor, the first one
      too. `mesh.py` and `movie.py` still draw 1/8 in posts and
      4 mm of travel.
      The owner then proposed a stepped axle (3/16 in stub in the
      tile, larger below); measured, the second axle's body is
      capped near 5.3 mm by the tile having to hide the floor's
      slot (6.3 mm of tile round the axle, 0.2 mm of margin at
      3/16 in), and the owner saw the slot nearly showing in the
      drawing. Then: "Does the second slot need 2 or three degrees
      of freedom? ... if the plank was oriented differently the
      slot slide and the plank slide could be parallel and no T
      needed". I took it one step on: the axle through the plank
      itself. The owner offered a tab offset from the plank, or a
      linkage; asked which mattered more, 45 degree planks or no
      slot showing: "Hiding the visible slot". `ride.py` and
      `out/ride.gif` draw that. Mine: planks at 56 degrees, the
      plank 43 mm (22 back, 21 on), pressed 5 mm from its end,
      the pocket, no keel. The stepped axle is not drawn; with no
      slot to hide it is now open for both tiles. On seeing it:
      "This looks like a winner." So `ride.py` is the standing
      mechanism, until a scrap test says otherwise; `mesh.py`'s
      hinged floor, `mech.py` and `tslot.py` are the ones that
      lost, kept for the record. Not yet carried over: `movie.py`
      and `mesh.gif` (45 degree planks, 1/8 in posts), and
      `build.py`'s lid, whose floor is still one piece.
      CORRECTION, same day, mine: `ride.py` is wrong as drawn.
      The two tiles sit on top of the field; I dropped the field
      tiles under them (515, 523) as if they were the movers, so
      the drawing shows floor where there are glued tiles. The
      axle still has to come up through a field tile, in a slot
      the top tile hides by 0.2 mm at 3/16 in. The owner's
      "winner" was said of the wrong drawing and has to be asked
      again. Found when the owner asked "do the pieces engage the
      same as they would if they were placed in the field" (they
      do: 0.5 mm apart, two edges shared, one of the tiling's 25
      neighbour relations).
      Offered three ways to hide the slot through the field tile;
      the owner instead: "A completely different idea: Allow the
      two tiles some degree of freedom need to rotate and engage.
      Perhaps lined up slots. Plank mechanism is still there but
      not connected to the pieces. Pushing the plank simply
      releases a lock. So the pieces must be engaged and the plank
      must be pushed to slide the top." My reading of "lined up
      slots", not confirmed: both tiles slide on the line between
      them, half the push each. Then: "Yes draw it with a spring".
      `bolt.py` and `out/bolt.gif`. Mine: 1.75 mm slots, the
      spring straight between the axles, a rail behind each disc,
      the plank's 5 mm slide, the foot and the keeper block. This
      is the latest of five drawings; the owner has not yet seen
      or judged it.
      Then: "Do some research on springs vs rare earth magnets and
      propose a design. Likewise do the plank latch and the drawer
      while you are at it." Done in MECHANISMS.md ("Springs or
      magnets", "The proposal"), `propose.py`, `out/proposal.png`,
      and `bolt.py` redrawn to it. All of it mine and unjudged:
      magnets and steel axles in place of the spring the owner
      asked to see drawn; the plank a 45 mm leaf with its tab at
      the far end and no return; the drawer locked by a tongue in
      an L groove, pushed out by a compression spring, and leaving
      by a side square to the top's slide (the movie has it along
      the slide, which a fixed tongue cannot hold). Web pages
      again could not be opened, only searched.
      Asked magnets or the spring for the tiles: "I'm good with
      magnets". That settles the tiles (magnets, steel axles).
      The owner has not spoken to the plank as a leaf, the
      drawer's tongue and spring, or the drawer changing side.
      Then, of the drawer and more: "The top slides not in X or Y
      but half way in between. This is inspired by the impossible
      dove tail puzzles ... most people will try to slide the top
      straight or side to side but it actually is at a 45"; and
      "The drawer does not pop out. You push it from the opposite
      end". That drops the drawer's spring and its change of side.
      Then: "I had completely neglected what keeps the lid on";
      I offered buttons (a dowel with a disc on its end) in a
      two-layer deck; "Draw your mushrooms buttons". `deck.py`,
      `out/deck.gif`. Mine: the diagonal being the planks' (the
      only one the rail can take), the top going down it and the
      plank up, 4.5 mm of 5, where the buttons are, the tongue's
      notch.
      On building it, the owner: "Perhaps a side could be a stop
      and that would allow the lid and deck to be completely
      assembled the the last side glued on?" I answered that on a
      diagonal the slots leave by two sides, that the rail and
      discs block slots from beyond them unless one runs down the
      rail, and that a wall is too far off to be the stop, and
      offered plugs. "Yes redraw it with the plugs". `deck.py` now
      opens with the lid sliding into the finished deck. Mine: the
      rail widened to 14 mm with a shared slot, the plugs as
      sticks slid in from the edge, the keeper as one of them, no
      plug for the far button. Not thought through: that the tile
      discs are also under the deck's upper layer and so also
      hold the lid, which loads the tiles' glue unless they are
      given more play than the buttons.
      **Then the owner reset it** (2026-12-10): "Reset- we don't
      need buttons", and the stack from the top: rotating pieces;
      fixed pieces ("what I have called the deck": the owner's
      "deck" is the field layer, not my two-layer plate, which is
      gone); plank layer; sub floor; "Mechanism layer where the D
      shaped disks slide along a rail"; "That rail is glued to
      another sub sub floor"; "Add a sliding dovetail made of three
      dovetail rails one glued to bottom of sub floor and mating 2
      glued to sub sub floor"; "Everything above sub sub floor will
      slide apart until the assembly is lowered into the box".
      `stack.py`, `out/stack.gif`; `deck.py` is superseded. Mine,
      and told to the owner but not answered: the two standing
      dovetail rails doubling as the discs' rail (no other lane
      through the middle), the hanging rail in two lengths, entry
      from the upper right, the walls as stops with the sub floor
      3.5 mm short on two sides, the tongue glued in from below
      (which stops the stack sliding apart before it is boxed),
      20 degrees and every size. The tile discs now carry none of
      the lid's hold-down; the dovetail does.
      **The drawer, by voice the same day**: it "is not full
      width"; outside its side walls "there's another wall", and
      those "are in fact what the sub floor gets glued to" (I read
      sub sub floor: the fixed one). "The sub floor sits into the
      box. The top sits on top of the box." "It can have multiple
      false backs. The actual back ... there's a tab from the sub
      floor that keeps it from coming out too far"; the false back
      has "an angled slot" and "a rail in that slot that keeps it
      from moving at all" until "that rail is displaced". Then: "if
      the drawer front went all the way to the edges, then we
      wouldn't have to push from the back to open it". Drawn in
      `stack.py`'s bottom strip. Mine, told and unanswered: one
      false back only (the back is closed now), the rail's shape
      and place, 0.4 mm of clearance once displaced (tight), the
      tab at 40 mm, the drawer in before the sub sub floor is
      glued. The pushed-through drawer and its tongue are gone.
      On nothing stopping the top being slid back while the drawer
      is out (the drawer then stops against the rail until the top
      is slid again), the owner: "Maybe that last thing is ok?" A
      tentative yes; left undesigned.
      Then: "Make the false back 3/32". Done (`FALSE`): the rail
      now clears it by 0.8 mm, not 0.4.
      Then: could the notch also keep the top from sliding back
      while the drawer is out? I said not in a false back, which
      leaves the rail behind, and offered a notch in a side wall
      (rail goes sideways into a pocket in the fixed wall; the
      wall's top then runs beside it) or a fence behind the false
      back (costs cavity and travel). The owner: "whichever one is
      less complicated, as long as the drawer is large enough to
      hold one piece. And it can't be tight, because we may put
      that piece in a little satin bag if we do a deluxe version
      of this puzzle." Drawn: the side wall, 3/32 in, no false
      back; the drawer 73 x 59 mm inside for a 25 x 28 mm piece.
      A deluxe version with a satin bag is new and only mentioned.
      The owner also asked whether to revisit my old remark that a
      scarfed joint at the plank's pressed end would need less dip
      than the butt; my answer is in the chat, nothing drawn.
      **Agreed** by the owner, 2026-12-10: "The dovetail doubling
      as the rail is fine".
      Then: "Carry the stack into build.py". Done as a last tab of
      the document, 66 bodies made from a `plan` that `stack.py`
      now writes into `out/stack.json` (so `build.py` is run again
      after `stack.py` on a bare tree). To make it fit the real
      frame I changed `stack.py`: the sub floor ends inside the
      frame's window at the upper and right sides, and the box's
      wall there is the frame's width, 3/16 in, not 3 mm; the
      drawer came out 62.2 mm wide, 73 x 57 inside. Mine, untold
      until the chat reply: that, the opening in the sub floor for
      the plank's tab (the animation never drew one), rails with
      square ends. Not in the model: magnets, box, drawer.
      Then: "Finish what is not finished", "Make a plan for
      prototype testing of individual components so we don't get
      surprised later", "Push all to main". Finished: the box, the
      drawer and the magnets are in the model (80 bodies; box and
      lid 40.3 mm high; the drawer 16 mm deep inside, my guess).
      The plan is `examples/lid-sizes/PROTOTYPES.md`: ten tests in
      three stages and an optional printed mule, none made yet.
      Not redone, on purpose: `movie.py`'s two-hour Blender render
      and `mesh.gif`, which are marked in the README as the
      earlier picture. Not done: STLs of the stack's parts for the
      printed mule (and the plate must be confirmed clear first).
      On the mule, the owner: "I support the stage 0 effort. Make
      a plan for that. Including doing it in stages."
      `examples/lid-sizes/MULE.md`: stages A (fit coupons, to
      find the play this printer needs) to E (a stranger), one
      plate each, a dry run first, nothing exported yet. Next
      step when the owner says go: a script for stage A's STL.
      "Go." `mule.py` writes `out/mule_a.stl`: a base with three
      dovetail channels and three sliders (0.15, 0.25, 0.35 mm),
      a strip of pin holes and slots, the notched wall and the
      rail on a block. A dry-run print request follows; the real
      print waits on the owner saying the plate is clear.
      Then: "Are there labels printed in the piece to easy our
      communication?" There were not (only small holes and cut
      corners); now each fit has a letter or figure cut into it
      (A C E plays, 1 to 5 holes, 7 to 9 slots, F H notches; the
      table is in MULE.md). "Plate clear, print it": issue 158.
      The first send came back unsure (bambu-send exit 2) with the
      printer idle; "It's idle, plate clear, retry", and the retry
      started the print (52 min, 24 g). Waiting on the owner's
      answers from the parts: which of A C E, 1 to 5, 7 to 9, F H.
      2026-12-13: a photograph of the seven printed parts, with no
      words. All whole; the letters on the sliders and the figures
      on the strip read, the F and H on the wall's foot look rough
      (my reading of the photograph). No fit has been reported yet.
      "Ok I dont have the steel pin yet" (so holes and slots wait,
      or use a 3/16 in drill shank). Then a second photograph, no
      words: all three sliders are in their channels, seen from
      the end, so none is too tight to enter; one end slider sits
      skewed in plan, which I read as the loosest, E. Which slides
      without rattling has not been said.
      "All three a quite loose". Mine: the lean turns play a side
      into 2.7 times as much lift (0.41 mm at A), so a second
      plate, `mule_a2.stl`, tries 0, 0.05 and 0.10 mm (L, P, U).
      Not printed; the plate must be confirmed clear again.
      "The wood is just table." A 1/4 in rod turned out to be a
      3/16 one after all. 2026-12-14, the holes: "I have to push
      it onto 3, but after I get it on, it slides well with no
      wiggle. If I rack it at all, it acts as a brake and it
      doesn't slide. 4, it goes on easily, but there's wiggle.
      And 5, there's a lot of wiggle." Mine: draw a running hole
      at 5.0 to 5.05 mm on this printer. Slots 7 to 9 and notch
      F or H are not reported; A2 still waits on the plate.
      Hole 2: "I can get it onto 2 if I twist it around and push
      hard. I'm basically drilling the hole bigger, I think. I
      think there's a burr on the end that's resisting. Once I
      get it on, it slides with a lot of force. No wiggle at
      all." Hole 1: "not at all, obviously." Mine: 4.9 is the
      press fit, 5.05 the running fit; file the rod's ends.
      Spinning: "After I get it on 3, if I flip it with my
      finger, it will rotate about a turn. 4 will rotate several
      turns." Mine: 5.05 stands for the tiles, between the two.
      Slots: "7 through 9, it goes on all of them. It slides the
      long way, fine. 7 has a little bit of slop, the back and
      forth, and 8 and 9 have even more." Mine: the slot is drawn
      5.1 mm for stage B, narrower than any on the strip. The
      notch: "I think the test was printed backwards. Because I
      can't get it to work." Right: the block is turned over to
      be tried and that mirrors the rail's slant (the box itself
      is not affected). The mirrored block is on plate A2 now.
      "It is now clear." A2 sent and started (issue 169). Waiting
      on: which of L P U, and whether the rail enters F or H.
      "[L] goes in. And as you said, has no play. P goes in, has a
      little bit of play. It won't, if I hold it vertical and get
      it started, it will fall out. And then U will fall out on
      its own if I hold it vertically." (The message began "all
      goes in", which I read as "L goes in".) Mine: P, 0.05 mm a
      side, for stage B's dovetail. "I can slide L end to end by
      pushing it and" (cut off). Notch: "It goes into both F and
      H." Stage A is answered: running hole 5.05 (press 4.9),
      slot 5.1, dovetail 0.05 a side, notch 0.3 all round.
      MULE.md says the next stage is exported once the last one
      is answered, so `mule_b.py` writes stage B (the lock's core)
      at those fits; pins cut to 8.4 mm. "Clear to print":
      sent 2026-12-15 (issue 174), started. Waiting on the
      owner's assembly and the stage's question.
      2026-12-17: "It's done printing but now I have new work for
      you": the pin sled (docs/HANDOFF-PIN-SLED.md). Stage B is
      printed, not assembled or tried.
    - The 24-lid plan is recounted for the 72.025 mm field at the
      same 1/2 in margin and 1/8 in nudge: 464 tiles to saw (19.3 a
      lid), 30 split. The frames are 48 long sticks and 48 short
      ones, 1/4 in wide, of the same stock, for 24 lids; nothing
      draws or counts stock for them yet.
  - **Solid wood, plywood if it has to be.** Which solid (Ocooch's
    1/4 in boards or 1/4 in slices of 8/4 cherry) was not said; the
    sawing pattern is still on 1 13/16 in strips.
  - **A wood order for all 36 lids, worked out at the owner's asking**
    (2026-12-05, "assume this geometry is final"; nothing ordered
    that I know of). The plan saws 235, 233 and 232 tiles of the
    three shades; a 4 x 24 in board holds 28 in the best-neck layout,
    so 10 boards a species (280, a fifth spare). Ocooch's prices that
    day, 4 x 24 in: walnut 1/16 4.35, 1/8 to 1/4 5.53; bloodwood 6.60
    and 7.80; hard maple 3.50 and 4.20; basswood 2.90 and 4.05.
    4 in is the cheapest width per inch in every species (6 in costs
    8 to 9 % more an inch, 8 in 21 to 28 %); bloodwood's 3 and 8 in
    were out of stock. Solid 1/4 in in walnut, bloodwood and maple:
    175.30. Three layers of one species (1/16, 1/8 turned across,
    1/16): 464.30. A 1/16 face on 1/8 and 1/16 basswood: 353.00.
    Shipping and tax not read: Ocooch's shipping page gives no
    rates, only that UPS is charged at their cost by weight and
    destination and is quoted in the cart for a zip code (which a
    session cannot do: it needs the owner's zip and a cart). The
    solid order weighs about 20 lb by the woods' densities, mine.
  - **Woodworkers Source has 1/4 in strips too** (the owner's
    screenshots, 2026-12-05): "pre-cut thin boards" in cherry, hard
    maple and walnut, 1 3/4 or 3 1/2 in wide, 12, 18 or 36 in long,
    packs of 4, 10 or 20, free shipping. Cherry at 1 3/4 in: 36 in
    long 29, 45 and 69 dollars a pack; 18 in 25, 35, 59; 12 in 19 and
    29. Maple (from 19) and walnut (from 24) were out of stock until
    2026-12-11 and their other prices were not shown. A 36 in strip
    holds 21 tiles, so a pack of 20 is 420, one species with most of
    another batch over; a pack of 10 is 210, short of the 233. The
    tile is 42.9 mm across in a 44.45 mm strip, 0.77 a side, if
    1 3/4 is what arrives; 3 1/2 in holds two rows with 3 mm to
    share, which is not enough to saw in.
  - **How they might be sold** (the owner, 2026-12-05, "one plan",
    not settled): a limited issue of 30 numbered boxes in tranches of
    10, orders taken when the first 10 are ready to ship, since
    nobody knows how they will sell. The plan as drawn is 36 lids in
    four arrays of nine, which does not divide into tens; three
    arrays of twelve (2 x 6 lids) would be ten to sell and two over
    in each. The owner asked for that and it is drawn (`ARRAY` in
    `lid-sizes/build.py`): rows 1-2, 3-4 and 5-6 of the map, 231, 233
    and 230 tiles an array, 694 to saw, 50 made twice, and 73 to 82
    of each shade an array. The wood order above was counted at 700
    and stands: ten boards a species.
    **Then twenty boxes** (the same day): 20 numbered, four tranches
    of five, from material for 24. The plan is now 6 x 4 lids in four
    arrays of 3 x 2 (`PLAN`, `ARRAY`), five to sell and one over in
    each: 441 tiles, 486 to saw, about 121 an array; 167, 158 and 161
    of the three shades, so seven Ocooch boards a species (196), not
    ten: 122.71 in walnut, bloodwood and maple, 97.16 with cherry for
    bloodwood. One Woodworkers Source pack of ten 36 in strips (210
    tiles, 45 dollars in cherry) now covers a species.
    **The sawing pattern is for Ocooch's 4 x 24 in boards now**, at
    the owner's asking: two rows of fifteen, 30 a board (not 28),
    4.5 mm between tiles along and 5.3 across; a page is two boxes
    of 4 x 8 in and three boxes cover a board. Six boards a species
    is then 180 tiles and seven 210, against 158 to 167 wanted.
    **Pre-splitting the seam tiles** (the owner's thought, the same
    day, "with some careful organization and a slightly wider gap"):
    saw a tile that crosses two arrays once and split it before the
    glue-ups, a part for each. That would save the 45 second copies
    (441 to saw, not 486). I answered that the 3/8 in margin already
    holds the split cut, so no wider gap is needed, and that the cost
    is keeping 43 marked part-tiles until their tranche is built.
    The owner asked for it drawn: `plan.pdf` now counts 441 to saw,
    names the 43 split tiles S1 to S43 with the split lines in red,
    and lists on a second page each part's array, lids and size.
    Eleven of the 88 parts are under 60 mm2. By shade the plan is
    149, 144 and 148 tiles, so six Ocooch boards a species (180) is
    a fifth spare and five (150) is none.
    **Lids nudged on the map** (the owner's next thought, "to reduce
    tiny partials"; built as an option, `NUDGE` in `build.py`): each
    lid may sit up to 1/16 in either way from the grid, where its
    square leaves the fewest pieces under 60 mm2. 21 lids move; 95
    such pieces in the 24 lids where the grid has 138. The margin
    then runs from 1/4 to 1/2 in, and the trim squares are the map's,
    not a grid. The counts above shift a little with it: 439 tiles
    to saw, 44 split, 146, 145 and 148 by shade. The 1/16 in and the
    60 mm2 are mine. The owner then asked for a 1/8 in nudge on a
    1/2 in margin, which is the plan now: 63 slivers (the grid at
    that margin has 125), 458 tiles to saw, 35 split with only 3 of
    their 72 parts under 60 mm2; 154, 153 and 151 by shade, so six
    Ocooch boards a species still (180). Margins run 1/4 to 3/4 in.
    **The wood order for that plan**, at the owner's asking, Ocooch's
    prices of 2026-12-05, all 4 x 24 in, six boards or blanks a
    species (180 tiles at 30 a board, 17 to 19 % over the 154, 153
    and 151 wanted): solid 1/4 in, 18 boards, 105.18 in walnut,
    bloodwood and hard maple (33.18, 46.80, 25.20), or 83.28 with
    cherry for bloodwood; three layers of one species, 36 boards of
    1/16 and 18 of 1/8, 278.58; a 1/16 face on basswood, 18 faces
    and 18 each of 1/8 and 1/16 basswood, 211.80. About 12 lb for
    the solid order; shipping only from their cart. Seven a species
    (210, a third over) is 122.71 solid. This replaces the 36-lid
    order further up. Nothing ordered that I know of.
    **Other sellers, looked for as a sanity check** (web search
    snippets only, 2026-12-05, not their pages): Cherry Tree Toys
    1/4 x 4 x 24 walnut 8.95 and cherry 5.95; Rockler walnut
    1/4 x 3 x 24 14.99 and 1/4 x 5 x 24 21.99, maple 1/4 x 5 x 24
    11.99 on sale; Wood-Hawk walnut 1/4 x 3 x 24 22.32 for two, with
    reviews of thin spots and saw marks; Woodcraft's 2 sq ft packs
    of 1/4 in about 45; KJP (Canada) hard maple 1/4 x 3 x 24 6.95.
    Nobody found sells 1/4 x 4 x 24 bloodwood by the board. None is
    under Ocooch's 5.53, 4.15 and 4.20.
    **A variety pack the owner linked** (lumbernboards.com, read
    2026-12-05; the host was added to the `offkilter` environment's
    allowed list for it): 18 boards of 3/4 x 2 x 18 in, six each of
    walnut, cherry and hard maple, 50 dollars shipped. Split in two
    on the table saw and sanded to 1/4 in that is 12 strips a
    species, 11 tiles a strip, 132 a species: short of the 151 to
    154 the plan wants, so two packs, 100 dollars and 36 boards to
    resaw, against Ocooch's 83.28 plus shipping with no sawing.
    **Ocooch's shipping, from the owner's cart** (2026-12-05): a
    20 lb box of seconds is 27 dollars by UPS Ground to the owner.
    The 18-board order is about 12 lb, so 27 is its ceiling: about
    132 all told with bloodwood, 110 with cherry. The seconds are
    Ocooch's mystery boxes: "Thin Seconds", 20 lb of pieces under
    3/8 in thick, 3 to 8 in wide, 8 to 24 long, four or more
    domestic species, 22.50 on sale and shown out of stock when I
    read the page. Whether the owner means to buy one was not said.
  Things said and not yet tried are listed in `docs/TO-VERIFY.md`,
  which the owner asked for.
- **Nothing else in the brief is drawn yet**: no gauge, no stack-sanding insert,
  no paper pattern for the saw, no version file.
- **Not said:** what becomes of the pantograph and the sled. The
  brief says the saw replaces "the DIY saw build" and that the focus
  is on deliverables, not tools. Ask before working on either.
- **Raised with the owner and not answered:** a tile sawn from a
  shared blank with a 0.4 mm kerf is 0.15 mm a side over the standard
  and must be sanded all round to pass the gauge; whether the
  standard keeps the 1/8 in bit's rounding at the inside corners,
  which the saw does not need; and that the 4.5 mm necks are short
  grain somewhere on every tile cut from one face-grain blank.

## Open, and not asked for yet

- **A 1/8 in bit as an option for the lid's tile** (the owner,
  2026-12-17: "put on a todo list that we should visit a change that
  makes an 1/8 inch bit an option"). The lid's tile is drawn with its
  four inside corners rounded to 2.43 mm, a 1/8 in bit scaled down
  with the tile (`BIT` in `examples/lid-sizes/build.py`), so a real
  1/8 in bit cannot cut it: it leaves 0.28 mm more in each inside
  corner, and the 0.5 mm gap is 0.22 there against a neighbour's
  sharp corner. `examples/tile-pin-sled` therefore takes a 3/32 in
  bit. The drawing code already has what the change needs:
  `spectre_tile` (and `add_spectre`) take `bit`, the inside corners'
  rounding, and `round`, a radius for the ten outside corners ("half
  the bit gives the knobs the template-routed pieces have"). To
  visit: draw the lid with `bit` 3.175 unscaled and the outside
  corners rounded to match (the gap is even at a radius of the bit's
  less the gap), look at it, and if the owner likes it make the bit a
  choice in `lid-sizes` and in the pin sled. Not started.
- **Thrust collars on the sled's two rods** (talked over 2026-11-20,
  not drawn, not asked for). The jack screws' push goes endways along
  both rods, and all that resists it is the pillow blocks' set screws
  on round hardened rod. A clamp collar on each rod, hard against its
  bearing, would take the thrust properly: the same Ruland collar the
  socket and the disc have, or a plain one. It would matter most if
  the billet's four rods were ever dropped and the sled's squeeze
  alone had to hold the pieces; the owner asked whether the rods were
  needed and chose to keep them.
- **An angle chip on the head rod** (talked over 2026-11-20, not
  drawn, not asked for; figures from memory, no datasheet read). The
  stick's angle is counted in motor steps from the home fin and
  looked for again twice a stick; nothing reads it in between. A
  magnetic absolute encoder (AS5048A, 14-bit over SPI, or AS5600,
  12-bit over I2C) facing a diametric magnet on the rod's end would
  let the controller compare angle with steps at every row, and would
  see a slip at the disc's collar, which the fin cannot. It would not
  see the socket's collar, the socket or the billet. Its resolution
  is fine (0.02 deg) but its accuracy out of the box is half a degree
  to a degree, so it wants one slow turn against the steps as a
  table. The magnet must stand a few millimetres off the steel rod in
  a printed holder, centred within about 0.25 mm; the board would
  stand on a bracket from the sled's bottom, facing the rod's end
  from outside the wheel. The optical choices were a bought 2000-line
  incremental encoder (8000 counts, 0.045 deg) or a printed slotted
  disc, which is too coarse at about 0.15 deg.

- **The sled's printed parts are drawn as envelopes.** The wheel is a
  plain cylinder with no belt teeth; the disc, the wheel and the
  socket have no bolt holes, inserts or screw holes; and the build
  exports no STL for any of them. Before one can be printed it has to
  be drawn for printing. The files that are ready to print:
  `router-positioner/out/liner.stl`,
  `stick-finish/out/form_bump.stl`, `form_flute.stl`,
  `template_bump.stl`, `template_flute.stl`.
- **Fewer passes, finished by the forms** (roadmap, unchecked):
  `stick-finish/whole.py` plans and draws it, 204 detail rows for the
  table's 323; the sled's own table is not made that way yet. The
  0.4 mm ridge is a guess until a form has been along a stick.
- **A lock that works itself.** The lock is drawn and left off; fitted
  as drawn it is a hand toggle clamp again. No actuator is drawn.
- **Not drawn:** the router's mains on a relay (its switch is a
  hand's), the cable that follows the sled, the belt as a body.
- **Not written:** how to measure whether the positioner's two travels
  are square, which the sled's README says is the largest error left.
- **The fourteen corners of the tile.** The two forms cover 169 of the
  outline's 205 mm; the corners are the other 36. By a scratch
  calculation, not tested and not in the repository, they fall into
  five kinds with 5, 4, 2, 2 and 1 members. `shapes()` in
  `stick-finish/build.py` finds the stretches the edges share, which
  is where to start again.
- **"Show me the segments on the spectre shape itself"** was asked,
  interrupted and replaced by the captioned animation. The coloured
  line inside the tile's edge in `whole.gif` is the nearest thing
  drawn.
- `examples/stick-sled-hinged` and `examples/stick-mill` are parked
  predecessors. Their tests still run. Nobody has asked for them to go.

## Said in chat and written nowhere else

**The four-axis CNC that would do this job**, should the machine fail.
Every pass is a straight line along the stick with the other axes
still, so an indexed rotary axis on a small three-axis router is
enough. Worked back from the plan's numbers:

| | minimum |
|---|---|
| X, along the stick | 200 mm clear of chuck and tailstock |
| Y, across | 50 mm: the bit works up to 19 mm either side of the axis |
| Z | 60 mm of travel, and the collet nut able to rise 80 mm above the rotary axis (72 if retracts are made sideways) |
| rotary | 75 mm swing, 220 mm from chuck face to tail centre, a tailstock; 0.02° steps; 0.05° accuracy and backlash (0.1° would match the plan's own ridge); about 2 N m holding |
| spindle | 1/4 in collet, 10 000 to 25 000 rpm; 300 W was a round figure, and the estimate in the sled's README puts the roughing cut at tens of watts |
| the rest | 0.05 mm repeatability; the rotary axis parallel to X within 0.05 mm in 200; a controller with four axes, indexed moves only |

The pass table converts row for row (turn to A, depth to Z, height to
Y); the converter is not written. The 49 x 42 blank with its axis
1.5 mm off centre will not sit in a self-centring chuck: the printed
socket as an adapter, or a re-plan for a square blank.

Machines looked at on 2026-11-19, from search summaries and one
maker's posts, none confirmed to meet all of that: Makera Carvera Air
with its fourth axis (harmonic drive, 0.01°, 92 x 200 mm, the only
one that publishes an accuracy; unknown: how high the nut rises over
the rotary axis, and whether it takes a 73 mm bit); Sienci LongMill
MK3 with the Vortex (only the closed-loop Vortex in 4th-axis mode on
the SuperLongBoard keeps Y, and the Colt's 70.7 mm body does not fit
a 65 mm mount); Onefinity Elite with the Revolution (an 80 mm
four-jaw chuck of unknown kind, 160 mm of Z).

**Pass counts.** With the table as it is: 573 passes, 2 h 37 min by
the controller's own pauses. With the reduced plan drawn in
`whole.py`: 250 coarse and 204 detail, 454.

**Mistakes made and corrected in that session**, in case they come
round again:

- The tile's edges are never mirrored: every edge is the same leaning
  half-ellipse, a whole number of twelfths of a turn apart. A form
  fits one way round. "Turn the tool end for end" was wrong.
- How far a bit must stand out of the collet nut is set by the nut
  passing the uncut blank, 39.8 mm, not by the cut itself (37 was
  wrong).
- An animation made from the sled's own table shows a finished tile
  and nothing to sand: its ridges are 0.05 mm.
- A 20-tooth pulley 148 mm from the wheel has 4.8 teeth in the belt.
- Amana 46282 is a 1/16 in ball, not 1/8.
- A section of the sled's README was written and not applied before a
  push. Grep the README for the old design's words before committing.

## Working on these examples

Regenerate in this order after a change; each reads the one before:

```sh
cargo build --release -p ok-mcp
python3 examples/rail-positioner/build.py       # 8 s; the sled reads its out/positioner.json
python3 examples/stick-sled/build.py            # 11 s
python3 examples/stick-sled/calibrate.py study  # out/calibration.json, which the test reads
python3 examples/stick-sled/animate.py          # 19 s; only if the cutting rows changed
python3 examples/stick-finish/build.py          # only if the tile's outline changed
python3 examples/stick-finish/whole.py          # 16 s; only if the cutting rows changed
python3 examples/stick-billet/build.py          # 1 min; whenever the sled's tile or table changed
python3 examples/stick-billet/animate.py        # 25 s
scripts/check.sh --quick                        # three minutes: fmt, clippy, the ok-render suite
```

- `scripts/check.sh --quick` prints FAILED for fmt whenever it has
  reformatted a file. Run `cargo fmt --all -- --check`; if that is
  clean, the reformatted file only wants committing.
- In `okmcp.Part`, an `op="add"` is united with every body it touches,
  not only the last one drawn. Bodies that must stay apart are each
  drawn `new`, and anything added to is drawn before its neighbours
  (the sled's travel drive and travel nut are ordered for this).
- The sled's numbers are in `out/sled.json` under `sled`, `turn`,
  `travel`, `hold`, `lock` and `precheck`. There is no `index` any
  more.
- The controller's program runs on a computer with `--sim`. Long moves
  are counted and not stepped unless something sets `STEPS` to listen
  to the pins; `HOME` and `CONTACT` stand in for switches and the
  probe. `build.py` has examples of each.
- sienci.com refuses automated page reads, and Makera's product pages
  carry their specifications in script: search results were the only
  way in.

In that session the owner had each increment pushed to `main` as well
as to the session's branch, once `scripts/check.sh` had passed
(`--quick` for changes under `examples/` and `crates/ok-render/tests/`
only), with no pull request. A new session should ask once whether
that still stands before pushing to `main`.

## For `docs/HISTORY.md`

That file is measured from a transcript, and this session's will not
outlive it. From its timestamps: first message 2026-11-05 23:54 UTC,
last 2026-11-19 21:41 UTC; 334 hours of wall clock, 41 hours active
by the same rule (pauses over 25 minutes removed); about 245 messages
from the owner; 94 commits. `HISTORY.md` itself has not been brought
up to date and still describes the first session only.
