# The printed mule: stage 0 of the prototype tests, in stages of its own

The owner, 2026-12-10, on the optional printed mule in
[PROTOTYPES.md](PROTOTYPES.md): "I support the stage 0 effort. Make a
plan for that. Including doing it in stages."

A mule is the whole mechanism in plastic at full size, to find out
whether the logic works before any veneer is cut. This is the plan
for it. Stage A is exported (`mule.py`, `out/mule_a.stl`); nothing is
printed yet.

![Stage A's plate](out/mule_a.png)

## What plastic can and cannot tell us

| it can | it cannot |
|---|---|
| whether the flats pass the rail only when the tiles are meshed | whether a 1.16 mm lip in wood holds the lid |
| whether the top slides on the diagonal and stops where it should | how wood moves between a damp week and a dry one |
| whether the plank's foot and the drawer's rail lock and release | whether a veneer plank works as a spring, and for how long |
| whether the top stays open while the drawer is out | how glue behaves next to sliding faces |
| whether it can be put together in the order planned | what the finished thing looks like |
| whether a stranger can open it | |

So the mule replaces none of the wood tests. It decides whether they
are worth making as drawn.

## What the printer allows

From `docs/PRINTING.md`: a Bambu P1S, PLA, a 0.4 mm nozzle, 0.2 mm
layers, no supports, one plate and at most 8 hours and 500 g per
request, several parts on a plate as one STL laid out apart.

What follows from that for these parts:

- **Clearances have to be found, not assumed.** The model's 0.15 mm
  play at the dovetail is finer than a 0.4 mm nozzle holds. Stage A
  exists to find the play that works in print; the later stages are
  exported with it. The model for wood is not changed.
- **Everything prints flat side down with nothing hanging.** The
  dovetail's 20 degree lean is well inside what prints unsupported.
  Parts that are glued together in wood (a floor and its rails) are
  printed as one piece.
- **Captive parts mean split prints.** The loose plank lies between
  the fixed pieces and the sub floor, so the top prints as two plates
  that are joined after the plank is laid in.
- **Layers are 0.2 mm.** The 1/16 in layers (1.59 mm) print as 1.6;
  the 1/8 in ones (3.175) as 3.2. Close enough for the mule.

## What is needed besides the printer

| what | how many | for | if not to hand |
|---|---|---|---|
| 3/16 in steel dowel pin, about 12 mm long | 2 | the axles | printed pins, and then no magnets |
| 1/8 x 1/4 in magnet | 2 | drawing the axles home | stage B works without; the tiles are set by hand |
| CA glue | | pins into tiles, discs onto pins, the two top plates | |
| feeler gauges or strips of paper | | stage A | |

The pins and magnets are the same ones the real box uses, so buying
them now is not wasted.

## The stages

Each stage is one plate and one print request. Each ends with a
question answered and a decision, and the next stage is not exported
until then.

### Stage A: fit coupons

- **Question:** what play does this printer need for a sliding
  dovetail, a pin in a hole, an axle in a slot and a blade in a
  notch?
- **Print:** one small plate.
  - The dovetail as three short sets (two standing rails on a base,
    one hanging rail on a strip) at 0.15, 0.25 and 0.35 mm play a
    side.
  - A strip of holes for the 3/16 in pin from 4.7 to 5.0 mm in
    steps of 0.1: one size to glue in, one to turn in.
  - A slot gauge: the axle's slot at 5.0, 5.2 and 5.4 mm wide.
  - A 3/32 in wall with the angled notch, and the blade on a block,
    at two clearances.
- **As exported:** seven parts on 136 x 86 mm, 12 mm high, 22 cm3.
  Every fit has a label printed in it, a seven segment letter or
  figure 4.8 by 8 mm cut 0.6 mm into the top face, so an answer can
  be "C slides, hole 3 grips, slot 8, notch F":

  | Label | Fit | Size |
  |---|---|---|
  | A, C, E | dovetail, on the channel's floor and on its slider's rail | 0.15, 0.25, 0.35 mm of play a side |
  | 1 to 5 | hole for the pin | 4.8, 4.9, 5.0, 5.1, 5.2 mm (printed holes come out small) |
  | 7, 8, 9 | slot for the axle | 5.2, 5.4, 5.6 mm wide |
  | F, H | notch in the wall | 0.3, 0.5 mm larger than the rail all round |

  No B and no 6, which seven segments confuse with 8 and with a
  lower case b. The rail's diagonal travel is not guided here: stage
  D tries that.
- **A2, after the first answers:** a dovetail's play a side is also
  its lift, divided by the tangent of its lean. At 20 degrees, 0.15
  mm a side lets a slider rise 0.41 mm, 0.25 gives 0.69 and 0.35
  gives 0.96, which is what "quite loose" felt like. `out/mule_a2.stl`
  is a base and three sliders only, at no play, 0.05 and 0.10 mm a
  side: L, P and U. The same holds in wood, so the play the saw
  leaves matters more than it looked.

  ![The second plate](out/mule_a2.png)
- **You do:** try each; say which dovetail slides without rattling,
  which hole grips the pin and which lets it turn, which slot the pin
  runs in, and whether the blade clears.
- **Decides:** the printed play for every later stage. If even
  0.35 mm binds, the dovetail's angle or size changes for print
  before going on.

### Stage B: the lock's core

- **Question:** do the flats pass the rail only when the two tiles
  are meshed, and does the top then slide on the dovetail?
- **Print:** four kinds of part.
  - The sub sub floor with the two standing rails, the two stop
    rails and the keeper on it, as one piece.
  - The sub floor with the hanging rail under it and the two axle
    slots through it, printed rails up.
  - The two D discs.
  - The two tiles, each with its hole.
- **As exported** (`mule_b.py`, from the stack's plan): six parts on
  191 x 120 mm, 6 mm high, 32 cm3, at the fits stage A found: the
  dovetail at 0.05 mm a side (P), the axle's slots 5.1 mm, the pin
  holes 5.0 mm for glue (hole 3). The sub floor is printed turned
  over, hanging rail up. With no fixed pieces or planks the tiles sit
  on the sub floor, so each pin is cut to 8.4 mm, ends filed.

  ![Stage B](out/mule_b.png)
- **Assemble:** pins glued into the tiles, down through the slots,
  discs glued on from below with the flats set by holding the tiles
  meshed; then slide the sub floor onto the sub sub floor from the
  upper right.
- **You do:** with the tiles meshed, slide 4.5 mm down the diagonal.
  Then try twenty times to make it slide when it should not: one
  tile turned a few degrees, one pulled to the end of its slot, both.
  Try lifting the top straight off.
- **Decides:** whether the disc and rail geometry stands. This is
  the stage most likely to send the design back, and it is the
  cheapest place for that to happen. If it passes unmeshed or jams
  meshed, `FLAT_CLEAR` or `DISC` changes in `stack.py` and stage B is
  printed again.
- **Not in this stage:** the plank, the box, the drawer, the fixed
  pieces. The top will slide off the far end; that is expected.

### Stage C: the plank's bolt

- **Question:** is the top held until the plank is slid, and can the
  plank be pressed and slid with a finger?
- **Print:** the upper plate (the frame, the fixed pieces as one
  sheet with the bare places cut through, and the glued planks, as
  one piece, printed face down) and the loose plank with its tab and
  foot as one piece. The sub floor is printed again with the window
  and the tab's opening.
- **Assemble:** lay the loose plank in, glue the upper plate to the
  sub floor round it, then as stage B.
- **You do:** tiles meshed but plank home: the top must not slide.
  Plank slid 5 mm: it must. Then the other way round.
- **Decides:** the foot, the keeper and the tab's opening. A printed
  plank will not feel like veneer, so its press and spring-back are
  noted but not judged.

### Stage D: the box and the drawer

- **Question:** does the drawer stay shut until the top slides, stop
  on the tab, and hold the top open while it is out? Can it all be
  put together in the planned order?
- **Print:** the box (floor, three walls and the two inner walls, as
  one piece, printed open side up), the drawer (floor, back, both
  side walls and the full front, as one piece) and the drawer's
  rail. The sub sub floor is printed again with the rail's slot and
  with the tab under it.
- **Assemble, in the order the real one will be:** the top onto the
  sub sub floor; the drawer's rail glued up into the sub floor
  through its slot; the drawer into the box; the assembly lowered in
  and glued to the inner walls.
- **You do:** the whole solve, start to finish, then reset. Pull the
  drawer before the top is slid. Try to slide the top back with the
  drawer out. Grip the flush front by its edges. Put a tile in a
  cloth bag in the drawer and take it out.
- **Decides:** the notch, the rail's 0.8 mm, the pocket, the tab,
  whether the front needs to stand proud, and the 16 mm depth.

### Stage E: hand it to someone

- **Question:** can a person who has not seen it open it, and can
  one who has been shown do it again later?
- **Print:** nothing new, unless stage D's upper plate should be
  reprinted with the tile lines drawn in.
- **You do:** watch without helping. Note where they push first,
  what they find by accident, and how long it takes.
- **Decides:** nothing in the model directly. It tells us whether
  the diagonal slide and the plank are fair secrets.

## What each stage costs

Not yet known, and I would rather not guess. A print request marked
as a dry run slices the plate and reports its time and grams without
printing, and needs nothing from you. Each stage starts with one, so
the cost is known before the plate has to be cleared.

## Who does what, each stage

1. I export the stage's parts as one STL in print orientation, with a
   script beside `stack.py` so it can be regenerated when a number
   changes, push it, and send a dry run.
2. I tell you the time and grams and ask whether the plate is clear.
   Nothing is sent to the printer without your yes for that print.
3. The print request has to come from your account. If the session
   cannot open it as you, I write it out for you to paste.
4. You assemble it and answer the stage's questions, in any words.
5. I record the answers in the table below, change what they change,
   and export the next stage.

## The record

| stage | printed | what was found | changed because of it |
|---|---|---|---|
| A fit coupons | dry run 2026-12-10, with labels (jcrigby/offkilter#157): 52 min 30 s, 24.4 g, sliced without warnings. Sent to print 2026-12-10 (jcrigby/offkilter#158; the first send was unsure and nothing printed, the retry started). Printed: the owner's photograph of 2026-12-13 shows all seven parts off the plate, whole | | |
| A, the owner's answers | 2026-12-13: all three sliders enter; "All three a quite loose". Pin tests wait on the pin | | |
| A, pin holes | 2026-12-14, with a 3/16 in rod: hole 3 (5.0 mm) has to be pushed on, then "slides well with no wiggle", and brakes if racked; 4 (5.1) "goes on easily, but there's wiggle"; 5 (5.2) "a lot of wiggle". So this printer's holes come out about 0.2 mm small, and a running hole is drawn 5.0 to 5.05 mm. Hole 2 (4.9): on only by twisting and pushing hard ("I'm basically drilling the hole bigger"; a burr on the rod's end), then "slides with a lot of force. No wiggle at all": the press fit. Hole 1 (4.8): "not at all". Flicked with a finger, the strip turns about one turn on hole 3 and several on hole 4. Slots: the rod enters all three and slides the long way; 7 (5.2) "has a little bit of slop", 8 and 9 more, so stage B's slot is 5.1 mm. Notch: the rail would go in neither, "I think the test was printed backwards". It was: the block is turned over to be tried, which mirrors the rail's slant; my error, corrected on plate A2 | | |
| A2 dovetails only, tighter | exported: L, P, U at 0, 0.05, 0.10 mm a side (lift 0, 0.14, 0.27 mm) and the rail block again, its rail mirrored; dry run 2026-12-14 (jcrigby/offkilter#168): 35 min 48 s, 16.5 g. Sent to print 2026-12-14 (jcrigby/offkilter#169). The owner: L "goes in. And as you said, has no play"; P "goes in, has a little bit of play", and held vertical, once started, "it will fall out"; U "will fall out on its own if I hold it vertically". L: "I can slide L end to end by pushing it" (the message broke off there). So P, 0.05 mm a side, is the sliding fit for stage B and L the close one. Notch: the mirrored rail "goes into both F and H", so 0.3 mm all round (F) is the drawer's notch for stage D | | |
| B the lock's core | exported 2026-12-14 at stage A's fits; dry run (jcrigby/offkilter#173): 48 min 48 s, 29.7 g. "Clear to print": sent 2026-12-15 (jcrigby/offkilter#174), started | | |
| B the lock's core | | | |
| C the plank's bolt | | | |
| D the box and the drawer | | | |
| E a stranger | | | |
