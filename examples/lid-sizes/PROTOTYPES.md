# Prototype tests for the Missing Piece box, one component at a time

The owner asked for this (2026-12-10): "a plan for prototype testing of
individual components so we don't get surprised later". Nothing in the
mechanism has been made yet. Every number below is from `stack.py`
(`out/stack.json`) or `propose.py` (`out/proposal.json`) and is
computed, not measured.

Each test is small, uses scrap, and answers one question. Write the
result in the last column of the record at the end; when a test
fails, the "if it fails" line says which constant changes, and the
drawings are regenerated from that.

## What is most likely to surprise us

Ranked by how small the margin is against how much wood moves and how
accurately it can be sawn.

1. **Tolerances that are tighter than hand work.** The dovetail has
   0.15 mm of play a side, the discs' flats clear the rail by 0.4 mm,
   and the two tiles have to be within 2.3 degrees of meshed for the
   flats to pass. A scroll-sawn line wanders more than 0.15 mm.
2. **Wood movement.** Solid wood changes about 0.1 to 0.3 % across the
   grain for each 1 % change in its moisture. Across the 75 mm sub sub
   floor that is 0.1 to 0.2 mm per 1 %, and a house swings several
   per cent between winter and summer: more than the play in the
   dovetail and comparable to the drawer rail's 0.8 mm. Plywood and
   cross-laid veneer move far less, which may decide the materials.
3. **The 1.16 mm dovetail lip** in 1/8 in stock is all that holds the
   lid on.
4. **Glue where things must slide.** The rails, the tab and the
   drawer's rail are all glued next to sliding faces.
5. **Feel.** Whether the magnets snap, whether the plank can be
   pressed and slid with one finger, whether a flush drawer front can
   be gripped at all.

## Stage 0: a printed mule of the whole stack (optional, fastest)

The stack is a solid model now (`build.py`'s last tab). Printing the
mechanism layer, the sub floor and the sub sub floor in plastic, with
printed stand-ins for the tiles, would show in an afternoon whether
the logic works: the mesh, the flats and the rail, the slide, the
drawer's lock and its staying open. Plastic says nothing about wood's
strength, movement or glue, so it replaces none of the tests below;
it finds geometry mistakes before any veneer is cut.

Needs: STLs exported from the stack tab (not done), and the plate
confirmed clear, as `docs/PRINTING.md` requires for every print.

The owner supports doing this, in stages of its own. The plan is
[MULE.md](MULE.md): fit coupons, the lock's core, the plank's bolt,
the box and drawer, then handing it to a stranger.

## Stage 1: coupons, each on its own

These do not depend on each other and can be made in any order.

### 1. The dovetail

- **Question:** does a 20 degree dovetail in 1/8 in stock hold the lid
  down, slide freely, and stay that way?
- **Make:** three strips 60 mm long from 1/8 in stock. One 8.0 mm at
  its wide face and 5.7 mm at the other; two at least 3.85 mm at
  their narrow face, with one edge leaning 20 degrees to match. Glue
  the two to a scrap 8.3 mm apart at their feet (0.15 mm play a side)
  and the one to a second scrap. Make it twice: once in solid
  hardwood, once in 1/8 in plywood.
- **Also answers:** how the 20 degrees gets cut at all (scroll saw
  table tilted, a sanding block on a ramp, or a small dovetail bit,
  which would make it 14 degrees or whatever the bit is).
- **Measure:** hang weight from the upper scrap until it lets go, or
  to 3 kg; the force to slide it; the side-to-side rattle with a
  feeler gauge.
- **Pass:** holds 2 kg without the lip crushing or the glue line
  failing; slides under its own weight when tilted; rattle under
  0.3 mm.
- **Then:** leave both versions a week somewhere damp (a bathroom)
  and a week somewhere dry (near a heater) and try the slide again.
- **If it fails:** `SLOPE` up for more lip (30 degrees gives 1.8 mm);
  `MECH` thicker; `PLAY` wider; the rails in plywood.

### 2. A tile on its axle

- **Question:** does a 3/16 in steel pin glued 3.2 mm into a 5/32 in
  tile stay put when the tile is turned and pulled, and does anything
  show on the tile's face?
- **Make:** two real tiles from the three-layer veneer stock, each
  with a 3/16 in hole stopped 0.8 mm short of the face. Pins 12 mm
  long. One with epoxy, one with thick CA.
- **Measure:** twist the tile against the held pin by hand, hard; pull
  it straight off with pliers on the pin; look at the face in raking
  light for a dimple or a glue shadow.
- **Pass:** neither lets go by hand; the face is clean.
- **If it fails:** the hole deeper with a veneer cap over it; a
  stepped axle with a shoulder (the owner's idea of 2026-12-09); a
  knurl or cross-scratches on the pin.

### 3. A slot and its magnet

- **Question:** does a 1/8 x 1/4 in magnet in the floor pull a steel
  axle home from 1.6 mm away, with a snap that can be felt, and let
  go to a fingertip?
- **Make:** a 1/8 in scrap (two 1/16 in layers glued, as the floor
  is) with a slot 5.2 mm wide and 1.75 mm of travel, and a pocket for
  the magnet lying on its side at the home end, 0.5 mm of wood
  between it and the axle. A tile on a pin from test 2 in the slot.
- **Measure:** from the far end of the slot, does it return by itself
  with the scrap flat, and tilted against it; pull-off force with a
  luggage scale or by feel. `propose.py` computes 0.88 N at home and
  0.12 N at 1.75 mm.
- **Pass:** returns by itself from anywhere in the slot when flat;
  holds against a 30 degree tilt; pulls off with one fingertip.
- **If it fails:** `WEB` thinner; a longer or 3/16 in magnet; a
  second magnet; a thin veneer between only.
- **Also look at:** whether a 0.5 mm web survives being cut, and
  whether the magnet has to be glued or stays by fit.

### 4. The plank as a spring

- **Question:** does a 12 mm plank of 1/16 in veneer, free for 45 mm,
  dip 1.9 mm under a fingertip, slide 5 mm under its neighbour, and
  come back up, hundreds of times?
- **Make:** a strip glued over a window in a scrap, butted against a
  second glued strip, with a pocket under that one. Grain along the
  strip. Make a second with a small chamfer on the pressed end's top
  edge and under the neighbour's end.
- **Measure:** press force (2.5 N computed, 22 N/mm2 of a 30 N/mm2
  allowance); whether it catches on the way under and on the way
  back; then 200 presses and slides, and leave it slid overnight:
  does the end still come up flush?
- **Pass:** one finger does it without looking; flush within 0.1 mm
  after 200 cycles and a night bent.
- **If it fails:** `LEAF` longer; a thinner plank; a hinged flap with
  a spring in place of the bend.

### 5. The foot and its keeper

- **Question:** does a 5 mm square foot glued under the plank's tab
  stand a hard push on the lid without shearing or tipping the plank?
- **Make:** onto test 4's strip, a tab under it and a foot under the
  tab, against a block glued to the scrap below.
- **Measure:** push the upper scrap toward the block as if forcing
  the lid, about 5 kg.
- **Pass:** nothing lets go and the plank does not lift.
- **If it fails:** `FOOT` larger; the foot let into the tab.

### 6. The drawer's notch and rail

- **Question:** does a blade 2.4 mm thick clear a 3/32 in wall by
  moving 4.5 mm on the diagonal, and does the wall then run past it?
- **Make:** a strip of 3/32 in stock 80 mm long standing on edge,
  with a notch 5.6 mm deep across its top, cut at 45 degrees. A
  block with a blade (2.4 mm by 8.5 mm, ends at 45 degrees) hanging
  5 mm, guided so it moves only on the diagonal: test 1's dovetail
  set at 45 degrees to the strip does this.
- **Measure:** with the blade home, pull the strip: it must not
  move. Slide the block 4.5 mm; the strip must now pull freely its
  whole length, and the block must not slide back until the notch is
  opposite again. Feeler gauge between blade and wall (0.8 mm
  computed).
- **Pass:** locked, free, and held open, each without fiddling.
- **If it fails:** `BLADE` thinner; `TOP` longer (and `BOLT` with
  it); the wall thinned only at the notch.

## Stage 2: things that only show when parts meet

### 7. Two tiles meshing over two slots

- **Question:** with real sawn tiles, 0.5 mm apart, do the two pull
  apart 1.6 mm each, turn in, and snap into mesh?
- **Needs:** tests 2 and 3.
- **Make:** two slots at the lid's own spacing and angle (the axles
  25.7 mm apart) on one scrap, the two tiles on their pins, the
  fixed tiles round them left out.
- **Measure:** can it be done with two fingers; does it ever stick
  half meshed; how far out of square do the tiles sit once home
  (this is what test 8 has to live with).
- **Pass:** meshes every time; the two sit within a degree of the
  same place each time.
- **If it fails:** `HALF` longer; the gap between tiles wider at
  these two.

### 8. The D discs and the rail

- **Question:** do the flats pass the rail only when the tiles are
  meshed, given real play?
- **Needs:** test 7, with a disc on the lower end of each pin.
- **Make:** discs 22 mm across with a flat 4.2 mm from the centre;
  a rail 16 mm wide on a base that slides under the scrap on the
  diagonal. Make the rail's width adjustable with paper shims.
- **Measure:** meshed, does it slide 4.5 mm; with either tile turned
  3 degrees out, or either pulled to the end of its slot, is it
  stopped. The flats have 0.4 mm to spare and 2.3 degrees either
  way.
- **Pass:** never slides when it should not, in twenty tries at
  getting it wrong; always slides when meshed.
- **If it fails:** `FLAT_CLEAR` wider if it jams meshed; narrower if
  it passes unmeshed; a larger `DISC` for a finer angle.
- **This is the test most likely to send us back to the drawing.**

### 9. The drawer in its channel

- **Question:** does a drawer with 0.3 mm a side run freely, stop on
  the tab, and open by its flush front?
- **Make:** a plain open-topped box with two inner walls and a lid of
  scrap carrying the tab; the drawer with its full-face front.
  16 mm deep inside.
- **Measure:** can the front be gripped by its edges at all when it
  is flush with the box (this may want a shadow gap or the front a
  hair proud); pull hard against the tab; does a tile in a cloth bag
  go in and come out easily.
- **Pass:** opens with thumb and finger; the tab survives a yank;
  the bag does not catch.
- **If it fails:** the front proud or with a finger notch; `DEPTH`,
  `INNER`; a larger tab.

## Stage 3: one whole lid in cheap wood

Only once every test above has passed. The full stack in plywood or
whatever is to hand, the field as a plain sheet with only the two
turning tiles real. It checks what no coupon can:

- **The order of assembly.** Everything above the sub sub floor
  slides on with the tiles held meshed; the drawer's rail is glued in
  from below; the drawer goes in the box; the assembly is lowered in
  and glued. Do it dry first.
- **Glue squeeze-out** at the rails and the drawer's rail. Wax the
  faces that must slide before gluing.
- **Tolerances adding up** across all six layers at once.
- **What is seen:** the 3.2 mm the lid overhangs the box when slid,
  the notch on the drawer's wall when it is right out, any line at
  the plank's pressed end.
- **Whether a stranger can open it,** and whether one who has been
  shown can do it again a week later.

## The record

| # | test | made | result | changed because of it |
|---|---|---|---|---|
| 0 | printed mule | | | |
| 1 | dovetail, hardwood | | | |
| 1 | dovetail, plywood | | | |
| 1 | dovetail after damp and dry | | | |
| 2 | tile on axle | | | |
| 3 | slot and magnet | | | |
| 4 | plank as a spring | | | |
| 5 | foot and keeper | | | |
| 6 | drawer's notch and rail | | | |
| 7 | two tiles meshing | | | |
| 8 | D discs and rail | | | |
| 9 | drawer in its channel | | | |
| 10 | whole lid in cheap wood | | | |

`docs/TO-VERIFY.md` keeps the longer list of every choice that
stands untested, including the lid's size, the frame and the sawing
plan; this file is only the mechanism.
