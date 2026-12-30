# Low-profile MFT bench dog cam clamp

A single-hand cam clamp for the 20 mm, 96 mm-grid Paulk/MFT bench
(`examples/mft/`): drop it into any two adjacent holes along a row or
column, swing the handle behind the clamp, and a flat sliding jaw pushes
up to **13.3 mm** straight along the grid on a captive 45° dovetail rail.
Every part of the clamp stays **16.8 mm** or lower above the bench—**1.2 mm**
below an 18 mm (3/4 in) birch plywood workpiece—so a Makita or Festool track
saw rail, a hand plane, or a sanding block passes clear over the top of it.

    cargo build --release -p ok-mcp
    python3 examples/dog-clamp/build.py         # the document, STL plate, pictures, sheets and numbers
    cargo test -p ok-render --test dog_clamp    # what CI runs

![clamped on the MFT bench](out/in_use.png)

## Why a logarithmic spiral on twin dogs

- **Twin dogs at 96 mm pitch:** a single round bench dog turns in its hole
  under load; spanning two adjacent MFT holes puts the clamping reaction
  into pure shear across both 19.8 mm posts with zero rotation or racking.
- **Straight sliding jaw, not a bare cam:** a bare rotating cam drags the
  workpiece sideways as you lock it. Here the cam pushes the rear face of a
  58 mm-wide jaw guided on a 45° dovetail rail, so the clamping face stays
  square to the MFT grid and cannot lift off the base.
- **Constant self-locking angle:** the cam flank is a logarithmic spiral
  $r(\theta) = r_0 e^{\theta \tan\alpha}$ with $r_0 = 22\text{ mm}$ and
  $\alpha = 8.5^\circ$. Against a flat follower perpendicular to the slide,
  the tangent contact stays at $\theta^* = \phi + \alpha$ throughout the
  180° swing, keeping the pressure angle constant at $\tan 8.5^\circ = 0.149$
  —below dry PETG-on-PETG friction ($\mu \approx 0.20$)—so it self-locks
  anywhere in its 13.3 mm stroke instead of releasing at the steep end.
- **Handle sweeps clear of the work:** the lever starts along $-y$ when open
  (0°), swings straight back over the flush rear dog at mid-stroke (90°),
  and finishes along $+y$ at 180°. It never enters the $+x$ half-plane ahead
  of the pivot, so your knuckles stay clear of the workpiece and the front
  dog.
- **Low-profile stack (< 18 mm ply):** a 608 skate bearing (the same 22 × 8
  × 7 mm bearing used in `examples/dome-router/`) sits on a 0.5 mm inner-race
  pedestal on the 7.5 mm base deck (`z = 8.0..15.0`). A printed stepped
  bushing centres the bearing on an M5 × 16 flat-head countersunk screw whose
  head sits flush at `z = 16.8 mm` and whose tip stops at `z = 0.8 mm` inside
  a trapped DIN 934 M5 hex nut (`z = 0.2..4.2`). Nothing pokes below the base
  to scratch the bench, and nothing rises above 16.8 mm.

![range of motion from 0 to 180 degrees](out/motion.png)

## Track saw clearance and sections

Clamping a 2 in (50.8 mm) × 18 mm birch strip (`examples/track-gauge/`)
against two 20 mm stop dogs one hole ahead (`x = 192`) puts the cam right at
mid-stroke (97.7°, +6.45 mm slide). A 184 × 5 mm track saw rail resting on
the 18 mm strip bridges straight over the entire clamp with 1.2 mm of air
underneath:

![section through the clamp, workpiece and track rail](out/in_use_section.png)

Looking along the clamp at `x = 108` shows the 45° dovetail rail with
0.25 mm perpendicular clearance on the flanks, 0.25 mm over the deck, and
0.8 mm under the jaw skirts so sawdust on the bench does not drag:

![dovetail cross-section](out/section_rail.png)

## Measure these first

| what | assumed in model | how to check |
|---|---|---|
| MFT routed hole diameter | 20.0 mm | Calipers on a test hole in scrap (`examples/mft/README.md`) |
| Printed dog post fit | 19.8 mm | Print one dog first and test it in a real bench hole; adjust `DOG_D` |
| Birch plywood thickness | 18.0 mm | Calipers; if thinner than 17 mm, lower `BASE_T` and `JAW_TOP_Z` before running a track over it |
| Printer sliding clearance | 0.25 mm (`JAW_CLR_Z`, `JAW_CLR_DIAG = 0.35`) | Test-slide the jaw onto the base; open `JAW_CLR_DIAG` to 0.45 if tight |
| 608 bearing press fit | 22.1 mm bore (`CAM_BRG_BORE`) | Check bearing OD (22.0 nominal) and adjust for a firm thumb press |
| Optional return magnets | 4 × 2 mm discs (`MAG_POCKET_D = 4.2`) | Clamp works fine without them; glue a pair in attracting polarity to auto-retract and hold the jaw when lifted |

## Parts and hardware

All six printed parts fit on a single 256 × 256 mm bed (`out/plate.stl`,
~108 cm³ of PETG total) with **no supports**:

| part | size (mm) | qty | print orientation & role |
|---|---|---:|---|
| base | 140 × 49 × 8.0 | 1 | flat on bottom (`z = 0`); two counterbored 20.2 mm dog holes at 96 mm pitch, 45° dovetail rail, M5 nut pocket, inner-race pedestal |
| sliding jaw | 54.5 × 58 × 15.4 | 1 | standing on flat front nose (`x` vertical, zero overhangs); captive 45° dovetail skirts and 4.5 mm solid clamping face |
| cam lever | 109 × 58 × 8.0 | 1 | top face down (`z = 16` on bed, 608 bearing pocket opening up, zero overhangs); 8.5° log-spiral lobe and 72 mm handle |
| flush dogs | Ø26 head, Ø19.8 × 21 post | 2 | head flange down on bed; sits 0.3 mm below the base deck (`z = 7.2`) with an optional 6.2 mm bore for an M6 core bolt |
| pivot bushing | Ø11.8 × 8.6 | 1 | flange down on bed; adapts 608's 8 mm bore to M5 with a 90° countersink flush at `z = 16.8` |
| 608 bearing | 22 OD × 8 ID × 7 | 1 | bought; carries the cam's radial load with low pivot friction |
| M5 × 16 flat-head screw | ISO 10642, 90° CSK | 1 | bought; clamps the 608 inner race down to the pedestal, tip ends at `z = 0.8` |
| M5 hex nut | DIN 934, 8 AF × 4 | 1 | bought; pressed into the base's bottom hex pocket (`z = 0.2..4.2`) |
| 4 × 2 mm neodymium magnets | Ø4 × 2 | 2 | bought, optional; coaxial pockets in base front (`x = 120`) and jaw inner nose (`x = 120.25`) |

Printing: PETG (4 perimeters, 0.2 mm layers, 40% gyroid infill; 100% infill on
the two dogs and the bushing).

![all six printed parts laid flat on a 256 mm bed](out/plate.png)

## Where the numbers came from

- **96 mm grid, 20 mm holes, 18 mm birch ply, 19.8 mm printed dog fit:**
  `examples/mft/README.md`.
- **2 in (50.8 mm) strip and 184 × 5 mm Makita/Festool track saw rail:**
  `examples/track-gauge/build.py`.
- **608 bearing (22 × 8 × 7 mm, 12.2 mm inner race OD) and 256 mm bed:**
  `examples/dome-router/build.py` and `examples/mft/README.md`.
- **M5 × 16 ISO 10642 flat-head screw and DIN 934 M5 hex nut:** ISO/DIN
  standard dimensions.
- **Outputs in `out/`:** `dog_clamp.okpart`, `dog_clamp.json`, `plate.stl`,
  `dog_clamp.pdf` (A3 shop drawing with parts list and section A-A),
  `motion.pdf` (A4 four-position sweep), and the PNG renders shown here.
