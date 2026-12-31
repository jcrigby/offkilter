"""A 2x4 and 3/4 in plywood triangular reaction brace for pushing a dented
garage door back out from the inside with a Harbor Freight Haul-Master
1-1/2 ton scissor jack (item 66907, dimensions from examples/jack-table).

    cargo build --release -p ok-mcp
    python3 examples/door-brace/build.py        # document, pictures, sheets, cut list, numbers
    cargo test -p ok-render --test door_brace   # what CI runs

Sized for a 9 ft wide, 5-panel garage door (18 in tall panels), pushing
horizontally on the interlocking seams between panels 1-2 (18 in off the
floor) and 2-3 (36 in off the floor) on the left side of the door. Two
3/8 in concrete anchors (Simpson Titen HD or wedge anchors) hold the
48 in bottom sill to the slab: the front anchor (18 in from the door)
takes the uplift tension through twin 3/4 in plywood gussets and a
hold-down block, and the rear heel stop takes the horizontal shear.

The upright is a T-section (2x4 web on edge + 2x4 flat face plate, 5 in
deep in the push direction) with plywood/2x4 jack-foot pockets at both
18 in and 36 in so the scissor jack sits hands-free at either height.
The upright face stands 10.5 in behind the un-dented door plane: with a
1.5 in flat 2x4 spreader bar (pocketed to capture the jack's saddle),
even a 4.5 in inward dent still clears the closed 3.75 in jack, and the
15.125 in max extension pushes up to 4.6 in past flush for springback.

Frame (millimetres in the document; lumber constants in inches):
- x = 0 at the un-dented inside face of the closed garage door, +x back
  into the garage;
- y = 0 on the brace's centreline (left-hand side of the 9 ft door);
- z = 0 on the concrete garage floor, +z up.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import IDENTITY, Mcp, Part, apply, cylinder, full, mate_parameters, new_tab  # noqa: E402

OUT = os.path.join(HERE, "out")
IN = 25.4

# ---------------------------------------------------------------------
# Garage door geometry (owner's measurements, inches).
# ---------------------------------------------------------------------
DOOR_W = 108.0                  # 9 ft wide single-car garage door
PANEL_H = 18.0                  # 5 panels, 18 in tall each (90 in total)
PANELS = 5
SEAM_LO = 18.0                  # seam between panels 1 and 2, inches off floor
SEAM_HI = 36.0                  # seam between panels 2 and 3, inches off floor
DOOR_T = 2.0                    # insulated steel door panel thickness (assumed)

# ---------------------------------------------------------------------
# Lumber and plywood (actual dimensions, inches).
# ---------------------------------------------------------------------
TWO_BY = (1.5, 3.5)             # standard 2x4 framing lumber
PLY = 0.75                      # 3/4 in birch plywood gussets & pocket cleats

# ---------------------------------------------------------------------
# Harbor Freight Haul-Master 1-1/2 ton scissor jack (item 66907),
# matching examples/jack-table/build.py (mm converted to inches).
# ---------------------------------------------------------------------
JACK_MIN = 3.75                 # closed height, foot to saddle (S: manual 66907)
JACK_MAX = 15.125               # max extended height (S: manual 66907)
JACK_ARM_L = 160.0 / IN         # 6.30 in arm length, rivet to knuckle (M: jack-table)
JACK_W = 95.0 / IN              # 3.74 in across scissor arms (S)
JACK_FOOT_W = 3.5               # stamped steel base width across y (G: fits 2x4 face)
JACK_FOOT_L = 5.25              # stamped steel base length along z when sideways (G)
JACK_FOOT_T = 0.625             # base channel thickness (G)
JACK_SADDLE_W = 1.75            # saddle width along y (M: jack-table seat 43 mm)
JACK_SADDLE_L = 2.0             # saddle length along z (M: jack-table seat 50 mm)
JACK_SADDLE_T = 0.625           # saddle thickness (G)

# ---------------------------------------------------------------------
# Triangular brace layout (inches, +x into garage from door face x = 0).
# ---------------------------------------------------------------------
JACK_FOOT_X = 10.5              # bearing face of jack foot (front of 3/4 ply pocket backplate)
FRONT_X = JACK_FOOT_X + PLY     # 11.25 in: front face of 2x4 upright behind un-dented door plane
FACE_X = (FRONT_X, FRONT_X + TWO_BY[0])                # 11.25..12.75 (2x4 flat face plate)
WEB_X = (FACE_X[1], FACE_X[1] + TWO_BY[1])             # 12.75..16.25 (2x4 upright web on edge)
SILL_L = 48.0                   # 4 ft bottom sill (exact half of an 8 ft 2x4)
SILL_X = (FRONT_X, FRONT_X + SILL_L)                   # 11.25..59.25
SILL_Z = (0.0, TWO_BY[0])                              # 0.0..1.5 (2x4 flat on concrete)
UPRIGHT_TOP_Z = 40.5            # 4.5 in above 36 in seam -> upright is 39.0 in long

# Concrete anchors (3/8 in Simpson Titen HD or wedge anchors, 7/16 in clearance bore).
ANCHOR_D = 0.375                # 3/8 in nominal concrete anchor
ANCHOR_BORE = 0.4375            # 7/16 in drilled hole through wood
HOLD_DOWN_X = (WEB_X[1], WEB_X[1] + 5.5)               # 16.25..21.75 (5.5 in hold-down block)
HEEL_STOP_X = (SILL_X[1] - 5.5, SILL_X[1])             # 53.75..59.25 (5.5 in rear heel stop)
ANCHOR_FRONT_X = (HOLD_DOWN_X[0] + HOLD_DOWN_X[1]) / 2 # 19.00 in (2.75 in behind upright web)
ANCHOR_REAR_X = (HEEL_STOP_X[0] + HEEL_STOP_X[1]) / 2  # 56.50 in (centred in heel stop)

# Diagonal brace (2x4 on edge, y = -0.75..+0.75): runs from behind the 36 in seam
# on the upright web down to the heel stop.
DIAG_TOP = (WEB_X[1], SEAM_HI)
DIAG_BOT = (HEEL_STOP_X[0], SILL_Z[1])
DIAG_DX = DIAG_BOT[0] - DIAG_TOP[0]     # 37.5 in
DIAG_DZ = DIAG_TOP[1] - DIAG_BOT[1]     # 34.5 in
DIAG_ANGLE = math.atan2(DIAG_DZ, DIAG_DX)
DIAG_ANGLE_DEG = math.degrees(DIAG_ANGLE)

# Horizontal mid-strut at z = 18 in (seam 1-2): 2x4 on edge from upright web to diagonal.
MID_Z = (SEAM_LO - TWO_BY[1] / 2, SEAM_LO + TWO_BY[1] / 2)   # 16.25..19.75
DIAG_OUT_TOP = (WEB_X[1], 38.5)
DIAG_OUT_BOT = (HEEL_STOP_X[0], SILL_Z[1])
_ddx = DIAG_OUT_BOT[0] - DIAG_OUT_TOP[0]    # 37.5
_ddz = DIAG_OUT_TOP[1] - DIAG_OUT_BOT[1]    # 37.0
DIAG_LEN_OUT = math.hypot(_ddx, _ddz)       # 52.68 in
DIAG_THETA = math.atan2(_ddz, _ddx)         # 44.62 deg
DIAG_THETA_DEG = math.degrees(DIAG_THETA)
_dnx, _dny = -math.sin(DIAG_THETA), -math.cos(DIAG_THETA)
def diag_inner_x(z):
    return DIAG_OUT_TOP[0] + (DIAG_OUT_TOP[1] - z) / math.tan(DIAG_THETA) - TWO_BY[1] / math.sin(DIAG_THETA)

def diag_outer_x(z):
    return DIAG_OUT_TOP[0] + (DIAG_OUT_TOP[1] - z) / math.tan(DIAG_THETA)

# Four-sided recessed 3/4 in plywood jack-foot pockets (at both 18 in and 36 in seams):
# a 5.5 x 8.5 in backplate screwed to the upright face (x = 10.5..11.25) plus four
# 3/4 in ply rim strips (x = 9.75..10.5) forming a 4.0 in wide x 5.5 in tall x 3/4 in
# deep tray that captures the 5/8 in thick stamped-steel jack foot on all four sides
# (top, bottom, left, right) while clearing the scissor arms through the full stroke.
POCKET_W = 4.0                  # 4.0 in clear width captures 3.5..3.75 in jack base left/right
POCKET_H = JACK_FOOT_L + 0.25   # 5.5 in clear height captures 5.25 in jack base top/bottom
POCKET_DEPTH = PLY              # 3/4 in deep tray recesses full 5/8 in foot, clears closed arms
POCKET_RIM_W = PLY              # 3/4 in wide left & right side cheeks (total width 5.5 in)
CLEAT_H = 1.5                   # 1.5 in tall top & bottom rims (total height 8.5 in)
POCKET_OUTER_W = POCKET_W + 2 * POCKET_RIM_W   # 5.5 in

# Door-side spreader bar (2x4 flat, 18 in wide along y, x = 0..1.5) with twin 1/2 ply
# saddle-keeper blocks on its back face so the jack saddle cannot slip sideways.
SPREADER_W = 18.0               # distributes load across 18 in of the interlock seam
SPREADER_T = TWO_BY[0]          # 1.5 in thick (2x4 flat)
SPREADER_H = TWO_BY[1]          # 3.5 in tall
KEEPER_GAP = JACK_SADDLE_W + 0.25  # 2.0 in pocket for 1.75 in saddle
KEEPER_W = 2.5                  # each keeper block 2.5 in wide along y

# Working jack span between pocket backplate (10.5) and spreader back face (1.5):
SPAN_FLUSH = JACK_FOOT_X - SPREADER_T       # 9.0 in (right in middle of 3.75..15.125 jack!)
MAX_DENT_CLEAR = SPAN_FLUSH - JACK_MIN      # 5.25 in inward dent still fits closed jack!
MAX_OVERPUSH = JACK_MAX - SPAN_FLUSH        # 6.125 in push past flat door for springback!

# Static load analysis at F = 1000 lbf horizontal push:
DESIGN_LOAD_LBF = 1000.0
LEVER_ARM_IN = HEEL_STOP_X[0] - ANCHOR_FRONT_X  # 34.75 in (conservative, heel toe)
UPLIFT_HI_LBF = DESIGN_LOAD_LBF * SEAM_HI / LEVER_ARM_IN
UPLIFT_LO_LBF = DESIGN_LOAD_LBF * SEAM_LO / LEVER_ARM_IN
DIAG_COMP_HI_LBF = DESIGN_LOAD_LBF / math.cos(DIAG_THETA)

MATERIALS = {
    "spf": ("2x4 framing lumber", 0.45),
    "ply": ("3/4 birch ply", 0.68),
    "ply_half": ("1/2 birch ply", 0.68),
    "steel": ("steel", 7.85),
    "door": ("insulated steel door", 1.20),
    "concrete": ("concrete slab", 2.40),
}


def mm(*v):
    return tuple(c * IN for c in v)


def part_is(p, f, name, material=None):
    ops = [{"type": "rename_part", "source": f, "name": name}]
    if material:
        m, d = MATERIALS[material]
        ops.append({"type": "set_part_material", "source": f, "material": {"name": m, "density": d}})
    p.apply(*ops)


def box(p, name, x, y, z, op="new"):
    s = p.sketch("top", z[0] * IN, name)
    p.rect(s, mm(x[0], y[0]), mm(x[1], y[1]))
    return p.extrude(s, (z[1] - z[0]) * IN, op=op, name=name)


def xz_prism(p, name, pts_in, y0_in, y1_in, op="new"):
    """Extrude a polygon in (x, z) inches from y0_in to y1_in.
    Front plane has normal -y (offset -y1 puts sketch at y = y1; extrude normal goes toward -y)."""
    s = p.sketch("front", -y1_in * IN, name)
    p.polygon(s, [mm(x, z) for x, z in pts_in])
    return p.extrude(s, (y1_in - y0_in) * IN, op=op, name=name)


# ---------------------------------------------------------------------
# Part studios (one part per tab so every piece in the cut list is clean).
# ---------------------------------------------------------------------

def build_sill(p):
    """48 in 2x4 bottom sill laid flat on the concrete floor, bored for two 3/8 in anchors."""
    f = box(p, "sill", SILL_X, (-TWO_BY[1] / 2, TWO_BY[1] / 2), SILL_Z)
    s = p.sketch("top", SILL_Z[1] * IN, "anchor bores")
    p.point(s, mm(ANCHOR_FRONT_X, 0.0))
    p.point(s, mm(ANCHOR_REAR_X, 0.0))
    p.hole(s, ANCHOR_BORE * IN, depth=0.0, direction="reverse", name="anchor bores")
    part_is(p, f, f"bottom sill, 2x4 x {SILL_L:g} in", "spf")


def build_face_plate(p):
    """Front 2x4 face plate of the T-section upright (3.5 in wide facing door, 39 in tall)."""
    f = box(p, "face plate", FACE_X, (-TWO_BY[1] / 2, TWO_BY[1] / 2), (SILL_Z[1], UPRIGHT_TOP_Z))
    part_is(p, f, f"upright face, 2x4 x {UPRIGHT_TOP_Z - SILL_Z[1]:g} in", "spf")


def build_upright_web(p):
    """Main 2x4 upright web on edge behind the face plate (3.5 in deep in push plane)."""
    f = box(p, "upright web", WEB_X, (-TWO_BY[0] / 2, TWO_BY[0] / 2), (SILL_Z[1], UPRIGHT_TOP_Z))
    part_is(p, f, f"upright web, 2x4 x {UPRIGHT_TOP_Z - SILL_Z[1]:g} in", "spf")


def build_diagonal(p):
    """2x4 diagonal strut on edge, mitered cleanly at 45 deg against upright web and sill/heel stop."""
    # Vertices of the 2x4 cut cleanly against x = WEB_X[1] (15.5), z = SILL_Z[1] (1.5),
    # and x = HEEL_STOP_X[0] (53.0):
    z_in_top = DIAG_OUT_TOP[1] - TWO_BY[1] / math.cos(DIAG_THETA)      # ~33.58
    x_in_bot = diag_inner_x(SILL_Z[1])                                 # ~48.03
    z_toe = DIAG_OUT_BOT[1]                                            # 1.5
    # Clip bottom heel at x = 53.0 with a 1.5 in vertical bearing heel against the heel stop block:
    z_heel_top = DIAG_OUT_TOP[1] - (HEEL_STOP_X[0] - DIAG_OUT_TOP[0]) * math.tan(DIAG_THETA)  # 1.5
    # Actually shift DIAG_OUT_BOT up by 1.5 in to (53.0, 3.0) so there is a crisp 1.5 in vertical
    # bearing face against the 2x4 heel stop block! Let's compute exact vertices from outer line:
    # Let's keep the toe flush on z = 1.5 at x = 53.0 and give a 1.5 in heel flat against x = 53.0
    # by letting the outer edge meet x = 53.0 at z = 3.0 (still 43.4 deg!).
    pts = [
        (WEB_X[1], z_in_top),
        (WEB_X[1], DIAG_OUT_TOP[1]),
        (HEEL_STOP_X[0], SILL_Z[1] + TWO_BY[0]),
        (HEEL_STOP_X[0], SILL_Z[1]),
        (x_in_bot, SILL_Z[1]),
    ]
    # Recompute z_in_top and x_in_bot consistently for outer line (15.5, 38.5) -> (53.0, 3.0):
    th = math.atan2(DIAG_OUT_TOP[1] - (SILL_Z[1] + TWO_BY[0]), HEEL_STOP_X[0] - WEB_X[1])
    z_in_top = DIAG_OUT_TOP[1] - TWO_BY[1] / math.cos(th)
    x_in_bot = WEB_X[1] + (DIAG_OUT_TOP[1] - SILL_Z[1]) / math.tan(th) - TWO_BY[1] / math.sin(th)
    pts = [
        (WEB_X[1], z_in_top),
        (WEB_X[1], DIAG_OUT_TOP[1]),
        (HEEL_STOP_X[0], SILL_Z[1] + TWO_BY[0]),
        (HEEL_STOP_X[0], SILL_Z[1]),
        (x_in_bot, SILL_Z[1]),
    ]
    f = xz_prism(p, "diagonal", pts, -TWO_BY[0] / 2, TWO_BY[0] / 2)
    part_is(p, f, "diagonal strut, 2x4 mitered", "spf")


def build_mid_strut(p):
    """Horizontal 2x4 mid-strut at z = 18 in (seam 1-2), running from upright web into diagonal."""
    th = math.atan2(DIAG_OUT_TOP[1] - (SILL_Z[1] + TWO_BY[0]), HEEL_STOP_X[0] - WEB_X[1])
    x_at = lambda z: WEB_X[1] + (DIAG_OUT_TOP[1] - z) / math.tan(th) - TWO_BY[1] / math.sin(th)
    pts = [
        (WEB_X[1], MID_Z[0]),
        (x_at(MID_Z[0]), MID_Z[0]),
        (x_at(MID_Z[1]), MID_Z[1]),
        (WEB_X[1], MID_Z[1]),
    ]
    f = xz_prism(p, "mid strut", pts, -TWO_BY[0] / 2, TWO_BY[0] / 2)
    part_is(p, f, "mid strut (18 in seam), 2x4", "spf")


def build_anchor_blocks(p):
    """Front hold-down block and rear heel stop block: 1.5 in wide (flush with
    the upright web and diagonal, sandwiched between the twin 3/4 in gussets),
    sitting on top of the sill (z = 1.5..3.0), bored for 3/8 in x 5-1/2 in anchors."""
    f1 = box(p, "hold-down block", HOLD_DOWN_X, (-TWO_BY[0] / 2, TWO_BY[0] / 2), (SILL_Z[1], SILL_Z[1] + TWO_BY[0]))
    s = p.sketch("top", (SILL_Z[1] + TWO_BY[0]) * IN, "front anchor bore")
    p.point(s, mm(ANCHOR_FRONT_X, 0.0))
    p.hole(s, ANCHOR_BORE * IN, depth=0.0, direction="reverse", name="front anchor bore")
    part_is(p, f1, "front hold-down block, 1.5 x 1.5 x 5.5 in", "spf")

    f2 = box(p, "heel stop block", HEEL_STOP_X, (-TWO_BY[0] / 2, TWO_BY[0] / 2), (SILL_Z[1], SILL_Z[1] + TWO_BY[0]))
    s = p.sketch("top", (SILL_Z[1] + TWO_BY[0]) * IN, "rear anchor bore")
    p.point(s, mm(ANCHOR_REAR_X, 0.0))
    p.hole(s, ANCHOR_BORE * IN, depth=0.0, direction="reverse", name="rear anchor bore")
    part_is(p, f2, "rear heel stop block, 1.5 x 1.5 x 5.5 in", "spf")


def build_gussets(p):
    """Twin 3/4 in plywood gusset plates on both sides of the 1.5 in web (total width 3.0 in,
    resting cleanly on top of the 3.5 in flat sill at z = 1.5 with zero overlap) tying all
    four truss joints and sandwiching both anchor blocks."""
    th = math.atan2(DIAG_OUT_TOP[1] - (SILL_Z[1] + TWO_BY[0]), HEEL_STOP_X[0] - WEB_X[1])
    x_diag_out = lambda z: WEB_X[1] + (DIAG_OUT_TOP[1] - z) / math.tan(th)
    x_diag_in = lambda z: x_diag_out(z) - TWO_BY[1] / math.sin(th)

    shapes = [
        # 1) Front bottom corner gusset: rests on sill (z = 1.5), sandwiches upright web and
        #    hold-down block (x = 15.5..21.0, z = 1.5..3.0), leaves anchor wrench access open above z = 3.0.
        ("front base gusset", [
            (WEB_X[0], SILL_Z[1]), (HOLD_DOWN_X[1], SILL_Z[1]), (HOLD_DOWN_X[1], SILL_Z[1] + TWO_BY[0]),
            (WEB_X[1] + 0.75, SILL_Z[1] + TWO_BY[0]), (WEB_X[1] + 0.75, 13.0), (WEB_X[0], 13.0),
        ]),
        # 2) Top node gusset (36 in seam): ties upright web and diagonal head
        ("top gusset", [
            (WEB_X[0], 29.0), (x_diag_out(29.0), 29.0),
            (WEB_X[1], DIAG_OUT_TOP[1]), (WEB_X[1], UPRIGHT_TOP_Z), (WEB_X[0], UPRIGHT_TOP_Z),
        ]),
        # 3) Mid-strut front gusset (18 in seam): ties upright web and mid-strut
        ("mid front gusset", [
            (WEB_X[0], 14.0), (WEB_X[1] + 6.5, 14.0), (WEB_X[1] + 6.5, 22.0), (WEB_X[0], 22.0),
        ]),
        # 4) Mid-strut diagonal gusset: ties mid-strut into diagonal at z = 18 in
        ("mid diag gusset", [
            (x_diag_in(14.5) - 4.0, 14.5), (x_diag_out(14.5), 14.5),
            (x_diag_out(21.5), 21.5), (x_diag_in(21.5) - 4.0, 21.5),
        ]),
        # 5) Rear heel gusset: rests on sill (z = 1.5), ties diagonal toe and rear heel stop block
        ("rear heel gusset", [
            (HEEL_STOP_X[0] - 9.5, SILL_Z[1]), (SILL_X[1], SILL_Z[1]), (SILL_X[1], SILL_Z[1] + TWO_BY[0]),
            (HEEL_STOP_X[0], SILL_Z[1] + TWO_BY[0]), (x_diag_out(10.0), 10.0), (HEEL_STOP_X[0] - 9.5, 10.0),
        ]),
    ]
    for side_name, y0, y1 in (("L", -TWO_BY[0] / 2 - PLY, -TWO_BY[0] / 2), ("R", TWO_BY[0] / 2, TWO_BY[0] / 2 + PLY)):
        for gname, pts in shapes:
            f = xz_prism(p, f"{gname} {side_name}", pts, y0, y1)
            part_is(p, f, f"{gname} ({side_name})", "ply")


def build_cleats(p):
    """Four-sided recessed 3/4 in plywood jack-foot pockets at both 18 in and 36 in seams.
    A 5.5 x 8.5 in backplate screws to the upright face (x = 10.5..11.25), and four 3/4 in
    ply rim pieces (bottom shelf, top keeper, left & right side cheeks at x = 9.75..10.5)
    create a 4.0 in wide x 5.5 in tall x 3/4 in deep tray that captures the 5/8 in thick
    stamped-steel jack foot on all four sides while clearing the scissor arms even closed."""
    bx = (JACK_FOOT_X, FRONT_X)                          # 10.50..11.25 (3/4 ply backplate)
    rx = (JACK_FOOT_X - POCKET_DEPTH, JACK_FOOT_X)       #  9.75..10.50 (3/4 ply rim walls)
    y_out = (-POCKET_OUTER_W / 2, POCKET_OUTER_W / 2)    # -2.75..+2.75 (5.5 in wide)
    y_L = (-POCKET_OUTER_W / 2, -POCKET_W / 2)           # -2.75..-2.00 (left cheek)
    y_R = (POCKET_W / 2, POCKET_OUTER_W / 2)             # +2.00..+2.75 (right cheek)
    for label, seam_z in (("18 in", SEAM_LO), ("36 in", SEAM_HI)):
        z_all = (seam_z - POCKET_H / 2 - CLEAT_H, seam_z + POCKET_H / 2 + CLEAT_H)
        z_mid = (seam_z - POCKET_H / 2, seam_z + POCKET_H / 2)
        z_bot = (z_all[0], z_mid[0])
        z_top = (z_mid[1], z_all[1])
        fb = box(p, f"pocket back {label}", bx, y_out, z_all)
        part_is(p, fb, f"pocket backplate ({label} seam)", "ply")
        f1 = box(p, f"lower cleat {label}", rx, y_out, z_bot)
        part_is(p, f1, f"jack shelf cleat ({label} seam)", "ply")
        f2 = box(p, f"upper cleat {label}", rx, y_out, z_top)
        part_is(p, f2, f"jack keeper cleat ({label} seam)", "ply")
        fl = box(p, f"side cheek L {label}", rx, y_L, z_mid)
        part_is(p, fl, f"pocket side cheek L ({label} seam)", "ply")
        fr = box(p, f"side cheek R {label}", rx, y_R, z_mid)
        part_is(p, fr, f"pocket side cheek R ({label} seam)", "ply")


def build_anchors(p):
    """Two 3/8 in x 5-1/2 in concrete screw anchors (Titen HD) with 1-1/2 in fender washers
    giving 2-1/2 in of concrete embedment through the 3.0 in sill + hold-down/heel stack."""
    for label, ax in (("front anchor", ANCHOR_FRONT_X), ("rear anchor", ANCHOR_REAR_X)):
        s = p.sketch("top", -2.5 * IN, f"{label} shank")
        p.circle(s, mm(ax, 0.0), ANCHOR_D / 2 * IN)
        f = p.extrude(s, 5.5 * IN, op="new", name=f"{label} shank")
        s = p.sketch("top", (SILL_Z[1] + TWO_BY[0]) * IN, f"{label} washer")
        p.circle(s, mm(ax, 0.0), 0.75 * IN)
        p.extrude(s, 0.125 * IN, op="add", name=f"{label} washer")
        s = p.sketch("top", (SILL_Z[1] + TWO_BY[0] + 0.125) * IN, f"{label} head")
        p.hexagon(s, mm(ax, 0.0), 0.5625 / math.sqrt(3.0) * IN)
        p.extrude(s, 0.35 * IN, op="add", name=f"{label} head")
        part_is(p, f, f"{label} (3/8 x 5-1/2 in Titen HD)", "steel")


def build_spreader(seam_z, tag):
    """18 in wide 2x4 spreader bar laid flat against the raised interlock rail, with twin 1/2 in
    ply keeper blocks on its back face forming a 2.0 in wide x 0.5 in deep pocket that captures
    the 1.75 x 0.625 in jack saddle while clearing the wider scissor arms behind it."""
    def build(p):
        z0, z1 = seam_z - SPREADER_H / 2, seam_z + SPREADER_H / 2
        f = box(p, f"spreader {tag}", (0.0, SPREADER_T), (-SPREADER_W / 2, SPREADER_W / 2), (z0, z1))
        part_is(p, f, f"door spreader bar ({tag})", "spf")
        for side, y0, y1 in (
            ("L", -KEEPER_GAP / 2 - KEEPER_W, -KEEPER_GAP / 2),
            ("R", KEEPER_GAP / 2, KEEPER_GAP / 2 + KEEPER_W),
        ):
            fk = box(p, f"keeper {tag} {side}", (SPREADER_T, SPREADER_T + 0.5), (y0, y1), (z0, z1))
            part_is(p, fk, f"saddle keeper {side} (1/2 ply)", "ply_half")
    return build


def build_jack(seam_z, span_in, tag):
    """Harbor Freight Haul-Master 1-1/2 ton scissor jack (item 66907) mounted horizontally
    between the pocket backplate (x = 10.5) and the spreader back face (x = 10.5 - span_in)."""
    def build(p):
        x_foot = JACK_FOOT_X
        x_saddle = JACK_FOOT_X - span_in
        f = box(p, f"jack foot {tag}",
                (x_foot - JACK_FOOT_T, x_foot),
                (-JACK_FOOT_W / 2, JACK_FOOT_W / 2),
                (seam_z - JACK_FOOT_L / 2, seam_z + JACK_FOOT_L / 2))
        mid_x = (x_foot + x_saddle) / 2
        half_x = (span_in - JACK_FOOT_T - JACK_SADDLE_T) / 2
        knuckle_dz = math.sqrt(max(0.5, JACK_ARM_L ** 2 - half_x ** 2))
        arm_t = 0.75
        for sign in (-1.0, 1.0):
            z_k = seam_z + sign * knuckle_dz
            for (xa, za), (xb, zb) in (
                ((x_foot - JACK_FOOT_T + 0.2, seam_z + sign * 0.7), (mid_x, z_k)),
                ((mid_x, z_k), (x_saddle + JACK_SADDLE_T + 0.25, seam_z + sign * 0.5)),
            ):
                dx, dz = xb - xa, zb - za
                ln = math.hypot(dx, dz)
                nx, nz = -dz / ln * arm_t / 2, dx / ln * arm_t / 2
                pts = [(xa + nx, za + nz), (xb + nx, zb + nz), (xb - nx, zb - nz), (xa - nx, za - nz)]
                xz_prism(p, f"arm {tag}", pts, -JACK_W / 2 + 0.4, -JACK_W / 2 + 0.9, op="add")
                xz_prism(p, f"arm {tag} R", pts, JACK_W / 2 - 0.9, JACK_W / 2 - 0.4, op="add")
        # Saddle (x_saddle .. x_saddle + 0.625) plus rear pivot bridge behind the 0.5 in keeper blocks.
        box(p, f"jack saddle {tag}",
            (x_saddle, x_saddle + JACK_SADDLE_T),
            (-JACK_SADDLE_W / 2, JACK_SADDLE_W / 2),
            (seam_z - JACK_SADDLE_L / 2, seam_z + JACK_SADDLE_L / 2), op="add")
        box(p, f"jack head pin {tag}",
            (x_saddle + JACK_SADDLE_T - 0.05, x_saddle + JACK_SADDLE_T + 0.55),
            (-JACK_W / 2 + 0.35, JACK_W / 2 - 0.35),
            (seam_z - 0.75, seam_z + 0.75), op="add")
        # Lead screw running vertically through both knuckles.
        s = p.sketch("top", (seam_z - knuckle_dz - 1.5) * IN, f"jack screw {tag}")
        p.circle(s, mm(mid_x, 0.0), 0.28 * IN)
        p.extrude(s, (2.0 * knuckle_dz + 3.5) * IN, op="add", name=f"jack screw {tag}")
        part_is(p, f, f"HF 1.5-ton scissor jack ({tag}, {span_in:.2f} in)", "steel")
    return build


def build_door_and_slab(p):
    """Left-hand 40 in section of the 5-panel (18 in each) stamped steel pan garage door
    (with 1.5 in proud horizontal interlock rails at z = 18 and z = 36, matching the owner's
    photo) and the concrete garage floor slab."""
    f_slab = box(p, "concrete slab", (-4.0, 66.0), (-20.0, 20.0), (-4.0, 0.0))
    part_is(p, f_slab, "garage concrete slab", "concrete")
    # Three 18 in pan panels: thin white outer skin at x = -2.0..-1.5, plus 1.5 in proud
    # horizontal rolled-steel interlock rails at top & bottom of each panel reaching x = 0.0.
    for k in range(3):
        z0 = k * PANEL_H + 0.0625
        z1 = (k + 1) * PANEL_H - 0.0625
        fp = box(p, f"panel {k + 1} skin", (-DOOR_T, -1.5), (-20.0, 20.0), (z0, z1))
        box(p, f"panel {k + 1} bot rail", (-1.5, 0.0), (-20.0, 20.0), (z0, z0 + 0.75), op="add")
        box(p, f"panel {k + 1} top rail", (-1.5, 0.0), (-20.0, 20.0), (z1 - 0.75, z1), op="add")
        part_is(p, fp, f"door panel {k + 1} (18 in)", "door")


def main():
    os.makedirs(OUT, exist_ok=True)
    th = math.atan2(DIAG_OUT_TOP[1] - (SILL_Z[1] + TWO_BY[0]), HEEL_STOP_X[0] - WEB_X[1])
    diag_actual_deg = math.degrees(th)
    diag_cut_len = math.hypot(HEEL_STOP_X[0] - WEB_X[1], DIAG_OUT_TOP[1] - SILL_Z[1])
    x_mid_lo = WEB_X[1] + (DIAG_OUT_TOP[1] - MID_Z[0]) / math.tan(th) - TWO_BY[1] / math.sin(th)
    mid_cut_len = x_mid_lo - WEB_X[1]
    diag_comp_hi = DESIGN_LOAD_LBF / math.cos(th)
    print(f"door brace: 5 x {PANEL_H:g} in panels, seams at {SEAM_LO:g} in and {SEAM_HI:g} in")
    print(f"jack span at flush door = {SPAN_FLUSH:.2f} in (closed {JACK_MIN:.2f}, max {JACK_MAX:.3f}): "
          f"clears {MAX_DENT_CLEAR:.2f} in dent, pushes {MAX_OVERPUSH:.2f} in past flush")
    print(f"diagonal angle = {diag_actual_deg:.1f} deg, cut len ~{diag_cut_len:.1f} in; "
          f"mid-strut cut len ~{mid_cut_len:.1f} in")
    print(f"at {DESIGN_LOAD_LBF:.0f} lbf push: uplift on front anchor = {UPLIFT_HI_LBF:.0f} lbf (36 in) / "
          f"{UPLIFT_LO_LBF:.0f} lbf (18 in); diagonal compression = {diag_comp_hi:.0f} lbf")

    path = os.path.join(OUT, "door_brace.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "door_brace"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Garage door scissor-jack brace"}]})

    studios = [
        ("sill", build_sill),
        ("face plate", build_face_plate),
        ("upright web", build_upright_web),
        ("diagonal", build_diagonal),
        ("mid strut", build_mid_strut),
        ("anchor blocks", build_anchor_blocks),
        ("gussets", build_gussets),
        ("cleats", build_cleats),
        ("anchors", build_anchors),
        ("spreader 36", build_spreader(SEAM_HI, "36 in seam")),
        ("spreader 18", build_spreader(SEAM_LO, "18 in seam")),
        ("jack 36", build_jack(SEAM_HI, SPAN_FLUSH, "36 in seam")),
        ("jack 18", build_jack(SEAM_LO, SPAN_FLUSH, "18 in seam")),
        ("door and slab", build_door_and_slab),
    ]
    tabs, bodies = {}, {}
    for i, (title, fn) in enumerate(studios):
        tab = 1 if i == 0 else new_tab(mcp, {"type": "add_part_studio", "name": title})
        if i == 0:
            mcp.call("apply", {"ops": [{"type": "rename_tab", "tab": 1, "name": title}]})
        fn(Part(mcp, tab, title))
        tabs[title] = tab
        bodies[title] = full(mcp, tab)["bodies"]
        for b in bodies[title]:
            lo, hi = b["bounds"]
            print(f"{title:<14} tab {tab:>2}: {b['name']:<38} "
                  f"x {lo['x']/IN:5.1f}..{hi['x']/IN:5.1f}  z {lo['z']/IN:5.1f}..{hi['z']/IN:5.1f} in")

    frame_parts = ["sill", "face plate", "upright web", "diagonal", "mid strut", "anchor blocks", "gussets", "cleats", "anchors"]

    def add_all(tab_id, names):
        ops = []
        for t in names:
            for k, b in enumerate(bodies[t]):
                ops.append({"type": "add_instance", "studio": tabs[t], "body": k,
                            "name": b["name"], "fixed": True, "placement": IDENTITY})
        apply(mcp, ops, tab_id)

    # Assembly 1: `brace` (frame alone — clean shop drawing & cut list)
    brace_asm = new_tab(mcp, {"type": "add_assembly", "name": "brace"})
    add_all(brace_asm, frame_parts)

    # Assembly 2: `push 36 in` (upper seam 2-3, jack + spreader against door + slab)
    asm_36 = new_tab(mcp, {"type": "add_assembly", "name": "push 36 in"})
    add_all(asm_36, frame_parts + ["spreader 36", "jack 36", "door and slab"])

    # Assembly 3: `push 18 in` (lower seam 1-2, jack + spreader against door + slab)
    asm_18 = new_tab(mcp, {"type": "add_assembly", "name": "push 18 in"})
    add_all(asm_18, frame_parts + ["spreader 18", "jack 18", "door and slab"])

    def add_selected(tab_id, specs):
        ops = []
        for t, pred in specs:
            for k, b in enumerate(bodies[t]):
                if pred is None or pred(b["name"]):
                    ops.append({"type": "add_instance", "studio": tabs[t], "body": k,
                                "name": b["name"], "fixed": True, "placement": IDENTITY})
        apply(mcp, ops, tab_id)

    # Assembly 4: `detail: cleats` (36 in pocket + jack foot + upright/top-node context;
    # identical pocket geometry at the 18 in seam).
    cleats_asm = new_tab(mcp, {"type": "add_assembly", "name": "detail: jack cleats"})
    add_selected(cleats_asm, [
        ("face plate", None),
        ("upright web", None),
        ("diagonal", None),
        ("gussets", lambda n: n.startswith("top gusset")),
        ("cleats", lambda n: "36 in" in n),
        ("jack 36", None),
    ])

    # Assembly 5: `detail: saddle` (18 in spreader bar + twin 1/2 in ply saddle keepers +
    # jack saddle/arms + door panels 2 & 3 with proud interlock rails).
    saddle_asm = new_tab(mcp, {"type": "add_assembly", "name": "detail: jack saddle"})
    add_selected(saddle_asm, [
        ("spreader 36", None),
        ("jack 36", None),
        ("door and slab", lambda n: "panel 2" in n or "panel 3" in n),
    ])

    win_in = lambda *b: ",".join(f"{v * IN:g}" for v in b)
    cleats_win = win_in(6.5, -3.5, 30.0, 17.5, 3.5, 41.0)
    saddle_win = win_in(-2.2, -5.0, 33.0, 6.0, 5.0, 39.0)

    # Screenshots
    shot = lambda tab, name, **kw: mcp.call(
        "screenshot", {"tab": tab, "width": 1400, "height": 950, "path": os.path.join(OUT, f"{name}.png"), **kw}
    )
    shot(brace_asm, "brace_iso", view="0.55,-0.75,0.42")
    shot(brace_asm, "brace_side", view="0,-1,0.0001")
    shot(asm_36, "push_36_iso", view="0.55,-0.75,0.38")
    shot(asm_36, "push_36_side", view="0,-1,0.0001")
    shot(asm_18, "push_18_side", view="0,-1,0.0001")
    # Section along y = 0 through the web, anchors, jack, spreader, and door seams:
    shot(asm_36, "section_y0", view="0,-1,0.0001", section="y:0")
    # Close-up renders for cleats & saddle details:
    shot(cleats_asm, "cleats_detail", view="-0.65,-0.72,0.32", fit=cleats_win)
    shot(cleats_asm, "cleats_top", view="top", section=f"z:{SEAM_HI * IN:g}:flip", fit=cleats_win)
    shot(saddle_asm, "saddle_detail", view="0.65,-0.72,0.38", fit=win_in(-2.2, -9.5, 32.0, 6.5, 9.5, 40.0))
    shot(saddle_asm, "saddle_top", view="top", fit=saddle_win)

    # Shop drawing sheets (A3)
    print(mcp.call("export", {
        "tab": brace_asm, "format": "pdf", "sheet": "A3",
        "views": ["front", "top", "right", "iso", "section@0"],
        "note": "Garage door jack brace: 2x4 + 3/4 ply gussets & 4-sided 18 in / 36 in jack pockets, two 3/8 in anchors",
        "path": os.path.join(OUT, "door_brace.pdf"),
    }))
    print(mcp.call("export", {
        "tab": cleats_asm, "format": "pdf", "sheet": "A3",
        "views": ["front", "top", "right", "iso", "section@0"],
        "window": cleats_win,
        "note": "Detail: 4-sided 3/4 ply jack-foot pocket (4.0 x 5.5 x 3/4 in tray captures 5/8 in foot all 4 sides; 18 & 36 in)",
        "path": os.path.join(OUT, "cleats_detail.pdf"),
    }))
    print(mcp.call("export", {
        "tab": saddle_asm, "format": "pdf", "sheet": "A3",
        "views": ["front", "top", "right", "iso", "section@0"],
        "window": saddle_win,
        "note": "Detail: 18 in flat 2x4 spreader on proud interlock rail + twin 1/2 in ply keepers (2.0 in gap for 1.75 in saddle)",
        "path": os.path.join(OUT, "saddle_detail.pdf"),
    }))

    # Cut list & hardware CSV
    cutlist = [
        ("wood", "bottom sill", "2x4 x 48 in", 1, "flat on concrete; 7/16 in anchor bores at 7.75 in and 45.25 in from front end"),
        ("wood", "upright face plate", "2x4 x 39 in", 1, "flat on front of upright web; carries 18 in and 36 in jack-foot pockets"),
        ("wood", "upright web", "2x4 x 39 in", 1, "on edge behind face plate; glue & screw into T-section"),
        ("wood", "diagonal strut", f"2x4 x {diag_cut_len:.1f} in (mitered {diag_actual_deg:.1f} deg)", 1, "on edge from top of web (38.5 in) to heel stop block"),
        ("wood", "mid strut (18 in seam)", f"2x4 x {mid_cut_len:.1f} in (one end mitered)", 1, "horizontal on edge at z = 18 in from web to diagonal"),
        ("wood", "front hold-down block", "1.5 x 1.5 x 5.5 in (ripped 2x4)", 1, "on sill behind web, sandwiched by front gussets; 7/16 in anchor bore"),
        ("wood", "rear heel stop block", "1.5 x 1.5 x 5.5 in (ripped 2x4)", 1, "on sill behind diagonal toe, sandwiched by rear gussets; 7/16 in anchor bore"),
        ("wood", "door spreader bar", "2x4 x 18 in", 1, "flat against proud brown interlock rail; add scrap ply/cloth pad"),
        ("plywood", "front base gusset", "3/4 ply, ~9 x 11.5 in notched", 2, "rests on sill (z=1.5), sandwiches web + hold-down; wrench access clear"),
        ("plywood", "top node gusset", "3/4 ply, ~13.5 x 11.5 in", 2, "both sides of 36 in node (web + diagonal)"),
        ("plywood", "mid front gusset", "3/4 ply, 10 x 8 in", 2, "both sides of 18 in node (web + mid-strut)"),
        ("plywood", "mid diagonal gusset", "3/4 ply, ~10 x 7 in", 2, "both sides where mid-strut meets diagonal"),
        ("plywood", "rear heel gusset", "3/4 ply, 15 x 8.5 in", 2, "rests on sill (z=1.5), sandwiches diagonal toe + rear heel stop"),
        ("plywood", "jack pocket backplate", "3/4 ply, 5.5 x 8.5 in", 2, "glued/screwed on upright face at 18 in & 36 in; backs 4-sided pocket"),
        ("plywood", "jack shelf / keeper cleats", "3/4 ply, 5.5 x 1.5 in", 4, "top & bottom rims of each pocket (5.5 in clear vertical opening)"),
        ("plywood", "jack pocket side cheeks", "3/4 ply, 0.75 x 5.5 in", 4, "left & right rims of each pocket (4.0 in clear width captures foot sideways)"),
        ("plywood", "saddle keeper blocks", "1/2 ply, 2.5 x 3.5 in", 2, "glued/screwed on back of spreader 2.0 in apart to trap jack saddle"),
        ("hardware", "concrete anchors", "3/8 in x 5-1/2 in Simpson Titen HD (or 1/2 in)", 2, "removable concrete screw anchors + 1-1/2 in fender washers (2-1/2 in embedment)"),
        ("hardware", "wood screws", "#10 x 2-1/2 in structural / deck screws", 75, "plus PVA wood glue on every gusset, pocket, and T-upright joint"),
        ("hardware", "scissor jack", "Harbor Freight Haul-Master 1-1/2 ton (#66907)", 1, "3.75 to 15.125 in range; sits in 18 in or 36 in 4-sided pocket"),
    ]
    with open(os.path.join(OUT, "parts.csv"), "w") as fp:
        fp.write("kind,item,size,qty,note\n")
        for kind, item, size, qty, note in cutlist:
            fp.write(f'{kind},"{item}","{size}",{qty},"{note}"\n')

    numbers = {
        "door": {"width_in": DOOR_W, "panel_h_in": PANEL_H, "panels": PANELS,
                 "seam_lo_in": SEAM_LO, "seam_hi_in": SEAM_HI},
        "brace": {
            "jack_foot_x_in": JACK_FOOT_X,
            "front_x_in": FRONT_X, "sill_x_in": list(SILL_X), "upright_top_z_in": UPRIGHT_TOP_Z,
            "anchor_front_x_in": ANCHOR_FRONT_X, "anchor_rear_x_in": ANCHOR_REAR_X,
            "heel_stop_x_in": list(HEEL_STOP_X), "hold_down_x_in": list(HOLD_DOWN_X),
            "diag_angle_deg": diag_actual_deg, "diag_cut_len_in": diag_cut_len,
            "mid_cut_len_in": mid_cut_len,
            "pocket_w_in": POCKET_W, "pocket_h_in": POCKET_H, "pocket_depth_in": POCKET_DEPTH,
        },
        "jack": {
            "min_in": JACK_MIN, "max_in": JACK_MAX, "foot_l_in": JACK_FOOT_L,
            "saddle_w_in": JACK_SADDLE_W, "spreader_t_in": SPREADER_T,
            "span_flush_in": SPAN_FLUSH, "max_dent_clear_in": MAX_DENT_CLEAR,
            "max_overpush_in": MAX_OVERPUSH,
        },
        "loads_at_1000_lbf": {
            "design_load_lbf": DESIGN_LOAD_LBF, "lever_arm_in": LEVER_ARM_IN,
            "uplift_36_lbf": UPLIFT_HI_LBF, "uplift_18_lbf": UPLIFT_LO_LBF,
            "diag_compression_36_lbf": diag_comp_hi,
        },
    }
    with open(os.path.join(OUT, "door_brace.json"), "w") as fp:
        json.dump(numbers, fp, indent=2)

    mcp.close()
    print("done.")


if __name__ == "__main__":
    main()
