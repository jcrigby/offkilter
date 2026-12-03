# Missing Piece lid: scroll saw method and master gauge brief

Date: 2026-12-03
Status: technique research. Nothing here is final until tested on the saw.
Purpose: hand-off notes for the Spectre repo. Geometry lives in the repo; this document only records decisions, requirements, and open questions.

## 1. Summary

- The Spectre lid tiles for the Missing Piece box will be cut by traditional scroll saw methods on a DeWalt 20-inch saw (DW788), replacing the DIY saw build.
- Generation 1 direction: one wood species, whole lid cut from a single blank, quiet straight grain.
- The tile shape is being fixed as a standard now, so tiles from any lid (including ruined ones) can go into a pool for later multi-wood generations.
- A 3D-printed master gauge is needed to check tiles against the standard. Requirements are in section 4.

## 2. Decisions and current leanings

| Topic | Current position | Notes |
|---|---|---|
| Saw | DeWalt 20-inch, bought used with stand | Replaces the DIY version. Focus is on deliverables, not tools. |
| Species count | One species for generation 1 | Contrast was only for visual appeal. More elaborate coloring is deferred to later generations. |
| Blank strategy | Whole lid from one blank | Earlier plan was 4 woods cut separately with grain oriented per piece. |
| Wood figure | Quiet, straight grain | Makes patch tiles, swapped tiles, and pooled tiles blend in. Dramatic figure saved for later. |
| Gap between tiles | 0.7 mm total, built into the design | Each tile is nominal minus 0.35 mm per edge. |
| Thickness | 3/16" or 1/4", undecided | To be decided by how the rotating top piece feels in the hand. |
| Tile standard | Fix one shape now | Enables the tile pool. See section 3. |

## 3. Standard tile specification

To make tiles interchangeable across lids and generations, these must be locked and versioned in the repo:

- **Scale:** tile edge length, fixed for all generations.
- **Edge curve:** the exact curved-edge profile, kept as a versioned file.
- **Gap:** 0.7 mm total between neighbors, so the standard tile is the nominal outline inset 0.35 mm per edge.
- **Thickness:** 3/16" or 1/4". Until decided, pool tiles at 1/4" and sand down later if needed.
- **Handedness:** which face is the show face. A flipped Spectre is the mirror tile and will not fit the tiling.
- **Version:** a version identifier for the standard, so pooled tiles can be traced to the spec they were checked against.

Consequence: tiles cut from a single blank share their cut wobble with their neighbors and only fit those neighbors. To enter the pool, a tile must be sanded to the standard and pass the gauge.

## 4. Master gauge requirements

A 3D-printed go/no-go gauge, generated from the repo geometry.

- **Go pocket:** the standard tile outline (nominal minus 0.35 mm per edge) plus a small fit clearance, starting value about 0.1 mm.
- **No-go pocket (optional):** a second pocket slightly undersized, to catch tiles sanded too far. A tile that rattles in the go pocket indicates the same thing.
- **Print compensation parameter:** printed pockets come out tight. Print, measure against calipers or a known-good tile, and feed the correction back as a parameter.
- **Push-out hole:** a finger hole through the pocket floor so a snug tile can be popped out.
- **Handedness mark:** "show face up" embossed in the pocket floor.
- **Thickness steps:** 3/16" and 1/4" ledges on one edge for a quick thickness check.
- **Version stamp:** the standard's version embossed on the gauge.
- **Material:** something dimensionally stable such as PETG or ASA.
- **Reference copy:** print two. One is the working gauge, one is kept untouched as the reference.

Related printed tooling, same geometry source:

- **Stack-sanding insert:** holds a stack of tiles so several can be sanded at once. When used, this insert becomes the accuracy reference for the tile shape, so it needs the same care and versioning as the gauge.
- **Sanding sticks:** printed or turned at the radii of the concave curves, since flat sanding would flatten them.

## 5. Cutting method

### Why a single blank

- Each shared edge is cut once, not twice.
- Any wobble lands identically on both neighbors, so the fit is automatic.
- Cutting tiles separately would require holding every edge to about ±0.35 mm of the line by hand.
- The kerf becomes the gap, and it comes out uniform.

### Blade and kerf

Approximate kerf by blade size (to be verified with test cuts):

| Blade | Approx. kerf |
|---|---|
| #5 | 0.4 mm |
| #7 | 0.45 mm |
| #9 | 0.5 mm |
| #12 | 0.6 mm |

- The original plan was the thinnest kerf plus sanding for cleanup. Recommendation is a #5 or #7 instead: the finest blades wander, follow the grain, and break, which makes them harder for a beginner.
- A #5 kerf leaves roughly 0.15 mm per edge of sanding allowance before reaching the 0.7 mm gap.
- The resulting gap is slightly tighter than 0.7 mm before sanding. Check this against the mechanism.

### Setup and technique

- Check the table is square to the blade with a test cut in thick scrap. Tilt makes pieces fit one way and bind the other.
- Slow feed. Spin the work on the blade at tight spots instead of forcing the turn.
- The curved-edge Spectre has no sharp inside corners, which suits the saw.
- After 20 years of sitting, the saw's arm linkage grease may have dried. Clean and regrease the pivot bearings if it knocks or vibrates.

### Risk and mitigations

The concern with a single blank: one mistake loses the whole layer, where separate stacks only lose one stack. Mitigations:

1. **Stack two or three blanks.** One session yields spare lids.
2. **Cut order.** Make the long through-cuts first to split the blank into clusters of a few tiles, then separate tiles within each cluster. A late mistake costs a cluster, not the lid.
3. **Patch tile.** Cut a replacement from the same board's offcut. The 0.7 mm gap gives room to fit it.
4. **Quiet grain.** All of the above work better with less dramatic figure, since replacements disappear.
5. **Tile pool.** With a standard shape, tiles from a ruined lid are inventory for a future multi-wood edition, not scrap.

## 6. Technique research plan

1. Practice steering on 1/4" ply. Baltic birch preferred. Note that glue lines dull blades and ply cuts differently from hardwood.
2. Stack-height test in the real species: cut the same curve at 1, 2, and 4 layers and measure top piece against bottom piece.
3. Count errors during practice that would be fatal under each method (single blank vs. separate tiles) to confirm the single-blank choice with data.
4. Cut one test stack at 3/16" and one at 1/4", and compare the feel of the rotating piece.
5. Test gang sanding with the printed insert. Hand-sand only the curves.
6. Test tumbling in walnut shells for a soft chamfer. Expectation: walnut shell burnishes more than it chamfers. If so, try adding abrasive media (sandpaper scraps or foam abrasive cubes). Watch for the Spectre's points rounding faster than its hollows.
7. Try a small chamfer or roundover on the top edge of the rotating piece only, for feel and as a subtle hint to the solver.
8. Try lightly softening all kerf edges so the hairlines read as shadow lines in a one-species lid.

## 7. Open questions

- Final thickness: 3/16" or 1/4".
- Final blade size, and whether the resulting gap suits the mechanism.
- Maximum stack height that stays square.
- Whether tumbling gives an acceptable chamfer, and with what media.
- Gauge fit clearance and print compensation values.
- Species for generation 1.
