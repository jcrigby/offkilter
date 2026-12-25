# Snap-together MFT layout rule

An experiment: a layout rule for a 96 mm dog-hole grid that prints in
short segments and snaps together end to end, like a folding rule that
cannot be read wrong. Each segment has a small marking hole every
96 mm. The question the first print answers is whether the spacing
stays true **across the joint**. The bench it is for is in
`examples/mft/README.md`.

```sh
cargo build --release -p ok-mcp
python3 examples/mft-rule/build.py        # the document, the STL, pictures, numbers
cargo test -p ok-render --test mft_rule   # what CI runs
```

![two segments snapped](out/snapped_top.png)

![one segment](out/segment.png)

## How it works

- **Every segment is the same.** A socket in one end, two prongs on the
  other, holes at 0 and 96 mm, and 48 mm from the last hole to each
  joint face. Print `out/segment.stl` twice.
- **A gauge hole beside each marking hole,** 1.2 mm, 10 mm along the
  rule toward the prongs, also 96 apart. It is for measuring and for
  setting dividers, not for marking: its cone centres a point.
- **The shoulders set the spacing.** The square faces either side of
  the prongs butt against the next segment's end. Nothing else decides
  the distance between hole 2 and hole 3.
- **The prongs only pull.** Each barb sits on a sloped catch while its
  prong is still bent 0.6 mm inward, so the two prongs press the
  shoulders together with no play. The barbs' back faces are 30
  degrees off square: they hold, and the joint still pulls apart by
  hand.
- **Across the rule,** the prongs' roots fit the socket's mouth with
  0.1 mm each side.
- **It is one outline extruded 5 mm,** so it prints flat with no
  supports, and the holes and joint faces are all cut by the same
  X and Y motion.

## Printing

Flat, as exported, the countersinks up. PETG; PLA is at the edge of
what the prongs' bend allows (about 1.3 % strain going in). No
supports, no brim under the prongs if it can be avoided: a brim or an
elephant's foot on the shoulders or the socket's face adds straight to
the spacing.

## Measured, and still to measure

**First print, 25 December 2026** (two segments, PLA, the printer's
default template, issue #182):

- A trusted steel rule, hole to hole, same edge to same edge, reads
  96: the printer's scale along the rule is right. The bar is 24 wide
  by the same rule and 23.85 by the calipers; a rule cannot show
  0.15, so the two agree, and the calipers are the only evidence that
  the walls print about 0.07 inside their line.
- Caliper tips in the gauge holes read the same on all three spans,
  the one across the joint included, so the joint adds nothing the
  calipers show. They read 95, not 96: jaws measure between their flat
  faces, and a tip seated in a hole centres about half its thickness
  from its face. The gauge holes compare spans; they do not give the
  pitch with caliper jaws. Dividers, or a pin gauge in each hole, would.
- `TRIM` stays 0. Still not measured to a tenth: if the calipers'
  23.85 is right and the shoulder and socket faces sit inside their
  lines as the side walls do, the joint span is about 0.15 short, and
  `TRIM` would be -0.15.
- The segments go together by laying one end over the other and
  dropping the prongs into the socket from above, with no force on
  anything. That is easier than pushing them end to end and spares
  the prongs, but it also says the barbs are not pressing on their
  catches: the 0.6 of preload in the model did not survive the print.
  Not yet checked: whether the joint has end play when pulled.

| What | In the model | How to check |
|---|---|---|
| Hole 1 to 2, hole 3 to 4 | 96.00 | Measured: 96 by steel rule, and equal to the joint span by calipers. |
| Hole 2 to 3, across the joint | 96.00 | Equal to the others by calipers. To a tenth: dividers set in one span, tried in the joint span. A difference goes in `TRIM`. |
| Marking hole | 2.0 | Prints under. Try the awl or pencil; change `HOLE`. |
| Gauge hole | 1.2 | May print closed below its cone; the cone alone still seats a point. Change `GAUGE`. |
| Snap | 1.7 N a prong when home | It should click, sit with no end play, and pull apart by hand. Loose: raise `SEATED`. Too stiff or a prong cracks: lower `BARB` or `PRONG_H`. |
| Straightness | holes on one line | Snap two on a flat table against a straightedge. |

## What it does not do yet

- **Nothing holds the joint up and down.** Flat on a bench it stays
  together; picked up by one end, only friction keeps the second
  segment from dropping out of the first. A roof over the socket would
  fix that and needs a bridge in the print.
- **No marks.** No numbers, no centreline notches at the edges.
- **Two holes a segment** is for the test. `HOLES = 2` fits a 256 mm
  bed along its side; three would need the diagonal.

## Parts

| Part | Size | What it does |
|---|---|---|
| Segment, printed, 2 | 219.6 x 24 x 5, 28 g | Two marking holes at 96 and two gauge holes; socket one end, prongs the other |

## Where the numbers came from

- 96 mm: the MFT grid.
- The snap: a prong as a cantilever 2.4 wide, 5 deep and 23 long in
  PETG at 2000 MPa, 2.8 N/mm at the barb. Hand calculation in
  `build.py`, written to `out/mft_rule.json`.
- Everything else: chosen in the chat on 25 December 2026.
