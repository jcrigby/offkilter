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

What is mine and nobody has judged (each is a constant in `build.py`):

- six to a plate, three over three, pitch 41 x 33 mm, all one way up;
- the plate, knobs, 1 mm of slack in the channel, 8.5 mm channel;
- the arm: a 60 x 340 beam on three layers of 3/4 in plywood;
- tape and glue to hold the blank; two runners of offcut;
- the lift sheet at 1/8 in (first pass 1.6 mm of 4.0);
- the sliding pin with an M4 screw from the side;
- the printer's 0.4 % drawn into the islands (`SCALE`).

Not drawn or not settled:

- **Which way the blank's grain runs** under the islands.
  `lid-sizes` turns the grain for the necks; the sled does not know.
- **The lift sheet** is a parts-table line, not a body.
- **The table** is a slab with a hole. The owner's real table, how
  the router mounts and how the arm clamps are not known.
- **Six islands are six patterns.** Nothing checks one against
  another but the tile gauge.
- **A first print could be smaller**: `COLS, ROWS = 1, 1` and a
  smaller `PLATE` makes a one-tile sled to try tape, passes and fit.
  Not offered to the owner yet; worth offering.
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
