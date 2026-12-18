# Handoff: the pin-router sled, the dome router and the puzzle sphere

Written on 2026-12-17 at the end of the session that drew
`examples/puzzle-sphere`, `examples/dome-router` (with its film and
Lean appendix) and `examples/tile-pin-sled`. The owner is taking the
pin sled on in the curvy tiles project, "because there may be hidden
context there especially about the piece shape". This file is for
that session. It holds what was only in this conversation; the
designs are in their READMEs and in `docs/DECISIONS.md`.
[`HANDOFF.md`](HANDOFF.md) is the Spectre stick machines' own.

## Read this first: what this session did not know

**The sled's tile is `examples/lid-sizes`' tile as this branch had
it**: a 6.9 mm edge, the leaning half ellipse (`ellipse`, bulge 0.4),
0.5 mm gap, inside corners rounded to 2.43 mm, 5/32 in thick. The
session read `docs/HANDOFF.md` and `docs/TO-VERIFY.md` and nothing
else about the lid. The owner said the curvy puzzle box issue is
"actually solved" and did not say how. If the piece's shape, size,
thickness or gap has moved since, change the constants at the top of
`examples/tile-pin-sled/build.py` and rebuild **before anything is
printed**: every island is the tile, one to one.

**Checked 2026-12-17 by the lid's session, after the merge: it has
not moved.** `examples/lid-sizes/build.py` still has `EDGE` 9 mm
scaled by 2 7/8 over 3 3/4 in (6.9 mm), `CURVE, BULGE = "ellipse",
0.4`, `GAP` 0.5, inside corners `BIT` 3.175 mm scaled the same
(2.43), `THICKNESS` 5/32 in; the sled's constants are the same
numbers. What the lid knows that the sled did not, none of which
changes an island:

- **The grain runs along the sled's x**, the long way of the blank
  and the way the channel comes in. The lid's neck study (its
  README, "The necks and the grain") puts the grain along
  `spectre_tile`'s own x, the tile as drawn, as the best way for the
  four thin necks; the sled takes the outline unturned. Laying the
  sled over the blank either face up keeps that, since the grain is
  a line, not a direction.
- **The face against the sled is the face that shows.** The Spectre
  is never turned over, so a tile only fits the lid one face up;
  seen from above, the island and the lid's tiles turn the same way.
  The 0.6 mm chamfer the lid puts on every tile's top edge (`EASE`)
  goes on that face, after.
- **Every piece is a whole tile.** The lid glues whole tiles over
  its border and trims them after; of the 24-lid plan's 464 tiles,
  30 are sawn in two before the glue-ups, after the sled. Three more
  a lid (the one in the drawer and the two that turn) are whole too.
  The two that turn get a 3/16 in axle hole, not on the sled.
- **Three shades**: the plan takes 155, 152 and 157 tiles of light,
  medium and dark stock, so a plate of six is cut from one shade.

**The gap, checked numerically (the owner: "My concern was about
the gap that we experimented with here. Want to verify that this
jig will create the same shape we validated").** The validated
shape is the tile of the 3.25 in lid print, jcrigby/offkilter#155
("It's fantastic now"): `spectre_tile` at 6.9 mm, 0.5 mm gap, inside
corners 2.43 mm. The sled's tile is that outline point for point
(466 points, none apart), and the 3/32 in bit swept along the
sled's path leaves it proud by at most 0.008 mm and cuts into it by
at most 0.004 mm. `the_sled_cuts_the_lids_own_tile` in
`crates/ok-render/tests/tile_pin_sled.rs` now fails if the lid's
tile moves and the sled does not. What the drawing cannot promise:

| error | what it does to the 0.5 mm gap between two sled-cut tiles |
|---|---|
| the printed island off by e a side | 0.5 - 2e. The mule's stage A: insides print about 0.12 mm a side tight (a 5.0 mm hole is a snug fit on a 4.76 pin) and the dovetail at no play still slid, so outsides are near true; `PRINT_OFF` allows 0.15, which would close the gap to 0.2 |
| the bit cutting wider than the pin by d | 0.5 + d (runout widens the cut) |
| the pin not over the bit | nothing: the tile is the same shape, cut a little off centre |
| the pin let away from the island into the slack | the tile is left fat there, never thin: the gap narrows locally |

**The physical check**, cheapest first: cut one tile from scrap on a
one-tile sled (`COLS, ROWS = 1, 1`), then set it in one of the two
empty places of the #155 print that are whole tiles (the third is
cut 4 % by the frame), and lay it on the loose tile printed beside
the lid. Those places are the validated shape with its 0.5 mm all
round, so the wood tile should sit in with the same gap as the
printed tiles beside it, and match the loose one edge for edge. If it is tight all
round, the island printed fat: draw `SCALE` or an offset down by
half what is missing and print again.

## The pin sled, as it stands

| | |
|---|---|
| what | `examples/tile-pin-sled`: a 3/32 in bit up through a router table, a 3/32 in pin on a plywood arm over it, a printed sled between |
| sled | 190 x 150 x 13 mm, six islands three over three on one channel from the right-hand edge; `out/sled.stl` |
| other prints | `setting_block.stl` (pin over bit), `height_gauge.stl` (bit height, once), `pin_holder.stl` |
| passes | two, the bit never moved: on a 1/8 in hardboard lift sheet, then without it |
| state | drawn and tested (7 tests); **nothing printed, nothing built, nothing bought** |
| build | nine minutes; the committed document is 16 MB, the repository's largest |

How it came about, in the owner's words, all 2026-12-17:

- "Assume router is in table. Pin is in arm above. An upside down
  sled the can hold the piece by the printed plastic part could guide
  the piece all the way around." (Said of the puzzle sphere's pieces.)
- "We have actually solved the curvy puzzle box issue. This same
  scheme can cut those pieces out and they have two advantages: They
  are all the same shape. They have no beveled edge."
- "Since I'm supposed to be shipping the curvy puzzle first let's
  shift to it."
- On the first drawing: "this is a dedicated pin routing fixture the
  can just be clamped to an existing router table!"
- On the lead-in channel: "you don't need to raise the arm to get the
  piece in ... that same channel could go to multiple other outlines
  ... we could actually print 3 or 6 or whatever the size makes sense
  given my printer."
- On the lift sheet: "that means we don't need to adjust the bits. So
  just a dirt simple hard mounted router table, and you adjust the
  bit once with a gauge, or maybe you don't even do that."

What the session worked out, and the owner has seen:

- **The pin cannot be fatter than the bit.** The tile's necks are
  2.6 mm; an offset pattern would be in pieces. The owner did not
  comment.
- **3/32 in, not 1/8 in.** A 1/8 in bit leaves the four inside
  corners 0.28 mm proud (gap 0.22 there). The owner's answer: "put on
  a todo list that we should visit a change that makes an 1/8 inch
  bit an option", and that the drawing code for it exists
  (`spectre_tile`'s `bit` and `round`). It is the first item under
  "Open, and not asked for yet" in `HANDOFF.md`. **Not started.**
- A 3/32 in bit is on a 1/8 in shank: the Colt needs a 1/8 in collet
  or a sleeve. Said in the README; the owner has not answered.
- The owner asked (2026-12-18) "What kind of bit do I need". My
  answer, nothing bought: a solid carbide spiral, 3/32 in cutting
  diameter, 1/8 in shank, a short flute (1/4 to 5/16 in; it needs
  only 4.8 mm over the table, and short is stiff). Upcut first: in a
  table it leaves the face against the sled, the show face, clean
  and sends chips down; but it pulls the blank away from the sled, so
  the tape is the test. A downcut pushes the blank into the sled and
  fuzzes the show face. Both cost little; try both on the scrap.
- 2026-12-18 the owner showed a listing: single-flute upcut carbide,
  1/8 in shank, 3/32 in cut, 1/4 in cutting length, 2 in long. It
  matches. Once it is in hand, measure its cut and the pin with
  calipers: the bit must not be wider than the pin (any excess adds
  to the gap). Not yet said whether it was bought.
- 2026-12-18 "I need help finding that collet". Searched: no 1/8 in
  collet for the Colt PR20EVS turned up (its listed collet,
  2610008122, is 1/4 in). Suggested a 1/4 to 1/8 in steel reducer
  sleeve (Amana RB-102, or Rockler's) in the 1/4 in collet, the
  shank fully home. Runout from a sleeve widens the cut by twice
  itself and adds to the gap, so cut a test slot and measure it.
- The owner showed a slotted steel 1/4 to 1/8 in sleeve (2 pack);
  fine. Then "Now back to the bit, it is 2 inches long". Reach, my
  sum: 1/4 in of flute, 1-3/4 in of shank; a 1 in sleeve sits wholly
  in the Colt's collet (a shank bottoms 32 mm in). Tip 4.76 over the
  table, shank 19 to 25 mm in the sleeve: the collet nut's face must
  come within about 21 to 27 mm of the table's top at full raise.
  The owner's table and plate are not measured; asked them to
  measure that.

What is mine and nobody has judged (each is a constant in `build.py`):

- six to a plate, three over three, pitch 41 x 33 mm, all one way up;
- the plate, knobs, 1 mm of slack in the channel, 8.5 mm channel;
- the arm: a 60 x 340 beam on three layers of 3/4 in plywood;
- tape and glue to hold the blank; two runners of offcut;
- the lift sheet at 1/8 in (first pass 1.6 mm of 4.0);
- the sliding pin with an M4 screw from the side;
- the printer's 0.4 % drawn into the islands (`SCALE`).

Not drawn or not settled:

- **Which way the blank's grain runs** under the islands: settled
  above, along x. Not drawn on the sled itself.
- **The lift sheet** is a parts-table line, not a body. The owner
  asked (2026-12-17) "Should the lift sheet fit between the
  runners?" No: it goes under the runners and the blank alike, or
  the sled tips and the first pass is not 1/8 in shallower all over.
  It stays fixed to the table while the sled slides on it, so it must
  reach past the sled's swing round the bit every way: 218.6 mm for
  the six-tile sled (450 mm square), 152 mm for the one-tile one
  (about 310). It needs a hole for the bit, which stands 4.8 mm over
  the table and so 1.6 mm through the sheet: drill it, say 12 mm,
  before laying the sheet over the bit. Sizes mine; the exploded
  drawing shows it so.
- **The table** is a slab with a hole. The owner's real table, how
  the router mounts and how the arm clamps are not known.
- **Six islands are six patterns.** Nothing checks one against
  another but the tile gauge.
- **A first print, one tile**: offered 2026-12-17 and taken ("Yes
  you are in charge"). `one.py` writes `out/sled_one.stl`, the same
  island on a 130 x 110 plate, the smallest the knobs allow while
  the pin holder clears them. `build.py`'s tile order now runs over
  any number of rows (the same order for two).
  Dry run 2026-12-17 (jcrigby/offkilter#180): 1 h 31 min, 74.9 g.
  Sent 2026-12-18 on "Plate clear, print it" (jcrigby/offkilter#181,
  printed: 1 h 30 min, 74.9 g). Bit (3/32 single-flute upcut, 1/8
  shank), sleeve and a 3/32 brass rod for the pin chosen, not in hand.
- `docs/TO-VERIFY.md` has three rows for it.

To print any of it: `docs/PRINTING.md`, and ask whether the plate is
clear, every time.

## The dome router and the puzzle sphere

| | state |
|---|---|
| `examples/puzzle-sphere` | 90 pieces of 9 shapes on a 120 mm ball. Printed: fit plates (the gap settled at 0.05 mm), then a sector plate of the larger pieces (jcrigby/offkilter#172). The owner: "They are a bear to get together", then a photograph with a trick for it |
| `examples/dome-router` | the jig for the wood faces: drawn, with print plates, a cut list, setting blocks. Nothing printed or built |
| its film | `examples/dome-router/video`: 4 min 56 s, subtitled, 23 shots; the calibration step is shots 12 and 13. The mp4 is not committed (`.gitignore`); it was sent to the owner |
| its proof | `examples/dome-router/lean`: Lean 4.37, core only, no `sorry` |

Open on these:

- **A print of the dome router's carriage plate was offered and the
  owner has not said the plate is clear.** Do not print it without
  that.
- **Trimming the sphere's wood faces to the pieces** is the pin
  sled's idea applied back: nine sleds, one a shape, each piece held
  by a screw into its hidden inside face (a pilot hole added to the
  print), the wood cut flush at the glue line with a straight bit.
  The owner: "I am fine with the wood faces having a gap since it is
  the plastic backs that are holding the sphere together." So no
  tapered bit. The piece's tightest inside curve is 1.5 mm (the
  hollows by each neck): a bit of 3 mm or less. **Proposed in chat,
  not drawn.**
- The owner's friend Ed asked what tolerance the pieces print to; the
  answer given was from the fit plates (0.05 mm gap).

## Working on these

- `python3 examples/tile-pin-sled/build.py` takes nine minutes. Each
  channel is three features (all pockets, all ways, all islands): a
  feature an island ran past ten minutes and was stopped.
- `offset()` in that script grows an outline in plain Python. It is
  good to a hundredth and is used for walls that touch nothing and
  for the path the test checks. `spectre_tile` refuses a negative
  `gap`, which would have done it in the kernel.
- An `add` joins every body it touches: in the machine tab the sled
  is drawn before the blank, and the bit and pin after the grooves.
- `python3 examples/dome-router/build.py` takes 17 minutes.
- `cargo test -p ok-render --test <name> -- --test-threads=2`: the
  dome router's test was killed for memory with more.
- The film's tools (Blender's Python, Piper, the voice) were in
  `~/.cache/dome-film` on the session's container and are gone with
  it. `examples/dome-router/video/setup.sh` puts them
  back; the narration takes are committed as FLAC, so a re-cut needs
  only the frames.
