# Garage Door Scissor-Jack Brace

A triangular 2×4 and 3/4 in plywood reaction brace anchored to a concrete
garage floor so a Harbor Freight Haul-Master 1-1/2 ton scissor jack (#66907)
can push a dented garage door back out from the inside.

Built for a 9 ft wide, five-panel stamped-steel pan door (18 in tall per panel)
with inward bends on the left side at the lower two panel seams:

- **18 in seam** (between panel 1 and panel 2)
- **36 in seam** (between panel 2 and panel 3)

Both seams sit directly in front of truss nodes: a horizontal mid-strut carries
the 18 in push straight into the diagonal, and the 43.4° diagonal meets the
T-section upright right behind the 36 in push. Two removable 3/8 × 5-1/2 in
concrete screw anchors hold the 48 in sill down against uplift and shear, then
unscrew cleanly when the job is done.

![Pushing the 36 in seam](out/push_36_iso.png)

## Build and check

```sh
cargo build --release -p ok-mcp
python3 examples/door-brace/build.py
cargo test -p ok-render --test door_brace -- --nocapture
```

`build.py` writes the CAD document ([out/door_brace.okpart](out/door_brace.okpart)),
key geometry & load numbers ([out/door_brace.json](out/door_brace.json)),
complete cut list ([out/parts.csv](out/parts.csv)), an A3 shop drawing
([out/door_brace.pdf](out/door_brace.pdf)), separate Scale 1:5 detail view
sheets for the jack-foot cleats ([out/cleats_detail.pdf](out/cleats_detail.pdf))
and spreader/saddle pocket ([out/saddle_detail.pdf](out/saddle_detail.pdf)),
and the views below.

![Section through centerline at 36 in seam](out/section_y0.png)

![Side view pushing the 18 in seam](out/push_18_side.png)

## Detail views: cleats and saddle

- **Jack-foot cleats** ([out/cleats_detail.pdf](out/cleats_detail.pdf)): two
  `1-1/2 × 1-1/2 × 3-1/2 in` ripped 2×4 blocks screwed across the front of the
  upright face plate, spaced **`5.5 in` apart** vertically (centered on 18 in
  and 36 in). The jack's `5.25 in` stamped-steel base rests on the bottom
  **shelf cleat** hands-free while the top **keeper cleat** stops the base from
  walking upward as you crank.
- **Spreader bar & saddle keepers**
  ([out/saddle_detail.pdf](out/saddle_detail.pdf)): an `18 in` flat 2×4 bridges
  across the two proud brown interlock rails (keeping all load off the thin
  recessed pan skin). Two **`1/2 in` plywood keeper blocks** (`2-1/2 × 3-1/2 in`)
  glued and screwed on the back of the spreader bar **`2.0 in` apart** trap the
  jack's `1.75 in` wide saddle left-to-right so it cannot kick sideways, while
  staying thin enough (`1/2 in` < `5/8 in` saddle depth) that the wider scissor
  arms clear cleanly behind them.

![Jack-foot cleats detail](out/cleats_detail.png)

![Spreader and saddle keepers detail](out/saddle_detail.png)

![Top view of saddle captured between 1/2 in ply keepers](out/saddle_top.png)

## Geometry and load path

- **Frame coordinates**: `x = 0` is the inside face of the proud rolled-steel
  interlock rail (`+x` into the garage), `y = 0` is the brace centerline, and
  `z = 0` is the concrete slab.
- **Stand-off (`10.5 in`)**: with the 1-1/2 in flat 2×4 spreader bar against the
  rail, a flush door leaves **`9.00 in`** for the jack. The Haul-Master #66907
  closes to `3.75 in` and opens to `15.125 in`, so one brace placement clears
  an inward dent up to **`5.25 in`** deep and pushes up to **`6.125 in`** past
  flush to overcome steel springback.
- **Hands-free pockets**: pairs of 1-1/2 × 1-1/2 × 3-1/2 in cleats on the
  upright face plate form `5.5 in` vertical pockets centered at `18 in` and
  `36 in` so the jack base stays put while you crank. Two 1/2 in plywood
  saddle-keeper blocks on the back of the spreader bar capture the jack saddle
  while clearing the wider scissor arms behind it.
- **Anchors (`37.5 in` apart)**: front anchor at `x = 18.25 in` (7-3/4 in behind
  the sill nose), rear anchor at `x = 55.75 in` (2-3/4 in from the tail).
  Through the 1-1/2 in sill and 1-1/2 in hold-down / heel-stop blocks (3 in of
  wood), a **3/8 × 5-1/2 in Simpson Titen HD** embeds **`2.50 in`** into the
  concrete (`>= 2.25 in` minimum).
- **Forces at 1,000 lbf push**:
  - Front anchor uplift: **1,036 lbf** (36 in seam) / **518 lbf** (18 in seam)
  - Diagonal strut compression: **1,377 lbf** (43.4° brace, ~52.7 in long)

## Measure these first

Dimensions assumed in `build.py` — check on your door and jack before cutting
or drilling:

| Item | Assumed in `build.py` | Check on site |
|---|---|---|
| Seam 1–2 height | `18.0 in` | Floor to centerline of proud interlock rail |
| Seam 2–3 height | `36.0 in` | Floor to centerline of proud interlock rail |
| Max inward dent | `<= 5.0 in` | If deeper than `5.25 in`, slide brace back `2–3 in` |
| Scissor jack foot | `5.25 in` long | Cleats are `5.50 in` apart; widen if foot is longer |
| Scissor jack saddle | `1.75 × 2.0 in`, `5/8 in` tall | Keeper gap is `2.00 in`; keepers are `1/2 in` ply |
| Concrete slab | `>= 4 in` thick | Minimum `2.50 in` hole depth (+ 1/2 in over-drill for dust) |
| Left track clearance | `>= 9 in` from rail end | 18 in spreader bar clears the vertical track & hinges |

## Cut list and hardware

Everything builds from **three 8-ft 2×4s**, roughly **3 sq ft of 3/4 in
plywood** (plus two scraps of **1/2 in plywood**), and hardware-store fasteners.
See [out/parts.csv](out/parts.csv) for machine-readable rows.

| Qty | Part | Material & size | Notes |
|---:|---|---|---|
| 1 | Bottom sill | 2×4 × 48 in | Flat on slab; `7/16 in` bores at `7.75 in` and `45.25 in` from front end |
| 1 | Upright face plate | 2×4 × 39 in | Flat on front of web; holds jack-pocket cleats |
| 1 | Upright web | 2×4 × 39 in | On edge behind face plate; glue + screw into T-section |
| 1 | Diagonal strut | 2×4 × ~52.7 in | On edge, mitered `43.4°` both ends from top web (`38.5 in`) to heel stop |
| 1 | Mid strut (18 in) | 2×4 × ~18.4 in | Horizontal on edge at `z = 18 in`, mitered on diagonal end |
| 2 | Anchor / heel blocks | 1-1/2 × 1-1/2 × 5-1/2 in | Ripped 2×4; sit on sill flush with web, `7/16 in` bore centered |
| 4 | Jack cradle cleats | 1-1/2 × 1-1/2 × 3-1/2 in | Ripped 2×4; pair per seam (`5.5 in` clear) centered on 18 in and 36 in |
| 1 | Door spreader bar | 2×4 × 18 in | Flat against proud brown interlock rail; pad face with scrap ply or cloth |
| 2 | Front base gusset | 3/4 ply, ~9 × 11-1/2 in | Notched L-shape resting on sill (`z = 1.5`), wrench clearance over front anchor |
| 2 | Top node gusset | 3/4 ply, ~13-1/2 × 11-1/2 in | Both sides of 36 in node (web + diagonal) |
| 2 | Mid front gusset | 3/4 ply, 10 × 8 in | Both sides of 18 in node (web + mid-strut) |
| 2 | Mid diagonal gusset | 3/4 ply, ~10 × 7 in | Both sides where mid-strut meets diagonal |
| 2 | Rear heel gusset | 3/4 ply, 15 × 8-1/2 in | Rests on sill (`z = 1.5`), sandwiches diagonal toe + rear heel stop |
| 2 | Saddle keeper blocks | 1/2 ply, 2-1/2 × 3-1/2 in | Glued/screwed on back of spreader `2.0 in` apart to capture jack saddle |
| 2 | Concrete anchors | 3/8 × 5-1/2 in Simpson Titen HD | Removable concrete screw anchors + `1-1/2 in` fender washers |
| ~60 | Structural screws | #10 × 2-1/2 in | Plus PVA wood glue on every gusset and T-upright joint |

## Assembly and safe use

1. **Glue and screw the T-upright** first (face plate flat onto web), square it
   onto the sill flush with the front edge (`x = 10.5 in`), and fit the
   diagonal, mid-strut, and two ripped anchor blocks.
2. **Sandwich every node with paired 3/4 in plywood gussets** (glue + screws
   from both sides). Keep the front and rear anchor pockets open on top so a
   socket fits straight down onto the Titen HD hex heads and fender washers.
3. **Disconnect the garage door opener** (pull the red release cord) so nobody
   can trigger the door while braced. **Never loosen or touch the torsion
   springs, center spring bracket, or bottom lift cables.**
4. **Set the brace square to the door** with the upright face `10.5 in` behind
   the un-dented plane of the brown interlock rail, directly behind the deepest
   part of the inward crease (clear of hinges and the left track).
5. **Drill and anchor**: drill `3/8 in` holes `3 in` deep into the concrete
   (1/2 in deeper than the `2.5 in` embedment for dust), blow/vacuum the dust
   out thoroughly, and drive both `3/8 × 5-1/2 in` Titen HD screws with
   `1-1/2 in` fender washers snug.
6. **Push only on the proud interlock rails**, never on the thin recessed steel
   pan skin. Work back and forth between the `18 in` and `36 in` seams in small
   increments — pushing slightly past flush as needed for steel springback —
   until both rails line up cleanly and the door rolls smoothly by hand.
7. **Reinforce the repaired panels**: a kinked uninsulated pan rail loses much
   of its original bending stiffness. Before removing the brace (or right after),
   bolt a standard galvanized garage-door reinforcing strut (U-bar, ~\$25 at a
   home center, cut to 9 ft) across the inside of panels 2 and 3 so the seams
   stay straight under wind and opener loads.
8. **Remove the anchors**: unscrew both Titen HD bolts with a ratchet/impact and
   fill the two 3/8 in holes with concrete crack filler or masonry caulk.
