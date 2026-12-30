"""A low-profile MFT bench dog cam clamp: drops into two adjacent 20 mm
holes on the 96 mm grid (examples/mft), pushes a flat sliding jaw up to
13.3 mm straight along the grid on a captive 45 degree dovetail rail,
and stays 16.8 mm tall above the bench so 18 mm (3/4 in) birch plywood,
a track saw rail or a plane passes clear over the top of it.

    cargo build --release -p ok-mcp
    python3 examples/dog-clamp/build.py         # the document, STLs, pictures, sheets and numbers
    cargo test -p ok-render --test dog_clamp    # what CI runs

The cam is a logarithmic spiral with a constant 8.5 degree pressure
angle (tan 8.5 deg = 0.149 < 0.20 for PETG on PETG, so it self-locks
at every point of its 180 degree swing), turning on a 608 skate bearing
clamped by an M5 x 16 countersunk screw into a trapped M5 nut in the
base. Two printed flush-head 19.8 mm dogs anchor the base into the 96 mm
grid without protruding above the deck, so the lever handle sweeps clear
across the back of the clamp. Optional 4 x 2 mm magnets in the base's
front face and the jaw's nose keep the jaw captive and retract it when
the cam opens.

Frame (millimetres): x along the clamp from the rear dog (x = 0) through
the cam pivot (x = 48) and front dog (x = 96) toward the jaw nose and
workpiece (+x); y across the clamp, symmetric about y = 0; z up from the
bench top (z = 0). Drawn pose is open (cam angle 0 deg); the `in use`
assembly clamps a 2 in (50.8 mm) x 18 mm strip against two stop dogs at
x = 192 with a track saw rail bridging over the clamp.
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
# MFT bench grid (millimetres, matching examples/mft/README.md).
# ---------------------------------------------------------------------
PITCH = 96.0                # 3 x 32 mm MFT square grid
HOLE_D = 20.0               # routed bench dog hole diameter
PLY = 18.0                  # 3/4 in birch plywood bench top and workpiece
DOG_D = 19.8                # printed dog post diameter (examples/mft section 6)

# ---------------------------------------------------------------------
# Bought hardware (millimetres, ISO/DIN standard dimensions).
# ---------------------------------------------------------------------
BRG_OD = 22.0               # 608 skate bearing outer diameter
BRG_ID = 8.0                # 608 bearing bore
BRG_H = 7.0                 # 608 bearing width
BRG_INNER_OD = 12.2         # 608 inner race outer diameter (seals clear outside 12.2)
NUT_AF = 8.0                # DIN 934 M5 hex nut across flats
NUT_H = 4.0                 # DIN 934 M5 hex nut height
SCREW_D = 5.0               # ISO 10642 M5 x 16 flat-head countersunk screw
SCREW_L = 16.0              # total length including head
SCREW_HEAD_D = 10.0         # ISO 10642 M5 90-degree head diameter
SCREW_HEAD_H = 2.8          # head height
MAG_D = 4.0                 # optional 4 x 2 mm neodymium disc magnet (jaw return/capture)
MAG_L = 2.0

# ---------------------------------------------------------------------
# Base bar, anchored on two MFT holes at x = 0 and x = 96.
# ---------------------------------------------------------------------
BASE_X = (-20.0, 120.0)     # 140 mm long: 20 behind rear dog, 24 ahead of front dog
BASE_T = 7.5                # deck thickness (z = 0..7.5)
BASE_W_REAR = 40.0          # rear width y = +/-20 (10 mm wall around dog bores)
RAIL_X0 = 64.0              # front dovetail rail starts 6.25 mm behind open jaw face
RAIL_Z0 = 3.0               # 45-degree dovetail flare from z = 3.0 up to z = 7.5
RAIL_FLARE = BASE_T - RAIL_Z0          # 4.5 mm flare each side -> 49 mm top rail width
RAIL_TOP_HALF = BASE_W_REAR / 2 + RAIL_FLARE  # 24.5 mm
DOG_BORE = 20.2             # clearance for 19.8 printed or 20.0 metal dogs
DOG_CBORE_D = 26.4          # counterbore for flush printed dog head
DOG_CBORE_H = 2.5           # z = 5.0..7.5
DOG_HEAD_D = 26.0           # printed dog flange diameter
DOG_HEAD_H = 2.2            # sits at z = 5.0..7.2 (0.3 mm below deck)
DOG_POST_BELOW = 16.0       # reaches 16 mm into 18 mm ply (stops 2 mm shy of underside)
DOG_CORE_D = 6.2            # optional M6 through-bore in printed dogs
PEDESTAL_D = 12.0           # raised boss supporting only the 608 inner race
PEDESTAL_H = 0.5            # lifts cam 0.5 mm clear of base deck
NUT_POCKET_AF = 8.2         # 0.2 mm clearance on M5 hex nut
NUT_POCKET_H = 4.2          # nut sits z = 0.2..4.2, leaving 3.3 mm solid shelf under bearing
PIVOT_BORE = 5.4            # M5 clearance bore through base shelf
MAG_POCKET_D = 4.2          # press/glue pocket for 4 x 2 mm magnet
MAG_POCKET_L = 2.2
MAG_Z = 4.0                 # coaxial centre height for base/jaw return magnets

# ---------------------------------------------------------------------
# Logarithmic-spiral cam lever, pivoting at (CAM_X, 0).
# ---------------------------------------------------------------------
CAM_X = PITCH / 2           # 48.0 mm, dead centre between the two dogs
CAM_R0 = 22.0               # spiral radius at theta = 0 (10.95 mm wall over 22.1 bore)
CAM_ALPHA_DEG = 8.5         # constant pressure angle: tan(8.5 deg) = 0.1495 < mu (~0.20)
CAM_SWEEP_DEG = 180.0       # working swing phi = 0 (open) to 180 deg (clamped)
CAM_SPIRAL_END_DEG = 205.0  # spiral flank extends past contact at phi = 180 (theta* = 188.5)
CAM_Z0 = BASE_T + PEDESTAL_H           # 8.0 mm (0.5 mm clear of base deck)
CAM_T = 8.0                 # 7.0 mm bearing bore + 1.0 mm top retaining lip
CAM_Z1 = CAM_Z0 + CAM_T     # 16.0 mm
CAM_BRG_BORE = 22.1         # snug pocket for 608 outer race (z = 8.0..15.0)
CAM_LIP_BORE = 16.0         # clears the 11.8 mm bushing flange by 2.1 mm a side
HANDLE_L = 72.0             # pivot to thumb-pad centre (sweeps exclusively behind pivot)
HANDLE_W = 14.0             # arm width
HANDLE_PAD_R = 9.0          # rounded thumb pad radius at tip

# ---------------------------------------------------------------------
# Bearing bushing (printed top-hat: centres 608 on M5 screw, flush CSK).
# ---------------------------------------------------------------------
BUSH_OD = 7.9               # fits inside 608's 8.0 mm bore
BUSH_ID = 5.3               # M5 clearance
BUSH_FLANGE_D = 11.8        # stays inside 608's 12.2 mm inner race
BUSH_FLANGE_H = 1.8         # top at 15.0 + 1.8 = 16.8 mm (1.2 mm below 18 mm ply!)
BUSH_Z0 = CAM_Z0 + 0.2      # stops 0.2 mm above pedestal so clamp load hits steel race
BUSH_Z1 = CAM_Z0 + BRG_H + BUSH_FLANGE_H  # 16.8 mm: tallest point of the entire clamp

# ---------------------------------------------------------------------
# Sliding jaw, captive on the base's 45-degree dovetail rail.
# ---------------------------------------------------------------------
JAW_CLR_Z = 0.25            # running clearance above base deck
JAW_CLR_DIAG = 0.35         # horizontal offset on 45-deg flanks (0.247 mm perpendicular)
JAW_SKIRT_Z = 0.8           # clears bench top by 0.8 mm
JAW_TOP_Z = 16.2            # 1.8 mm below 18 mm ply
JAW_HALF_W = 29.0           # 58 mm wide clamping face
JAW_L = 54.5                # length along x
JAW_NOSE_T = 4.5            # solid front nose wall (doubles as rear travel stop + print base)

# ---------------------------------------------------------------------
# Derived spiral kinematics: r(theta) = CAM_R0 * exp(tan(alpha) * theta).
# For a flat follower perpendicular to +x, exact contact occurs at
# theta* = phi + alpha, so x_contact(phi) = CAM_X + r(phi + alpha) * cos(alpha).
# ---------------------------------------------------------------------
CAM_ALPHA = math.radians(CAM_ALPHA_DEG)
CAM_B = math.tan(CAM_ALPHA)


def cam_radius(theta_rad):
    return CAM_R0 * math.exp(CAM_B * theta_rad)


def contact_xy(phi_deg):
    """Exact (x, y) contact point on the cam's flat follower at swing phi_deg."""
    phi = math.radians(phi_deg)
    theta = phi + CAM_ALPHA
    r = cam_radius(theta)
    return CAM_X + r * math.cos(CAM_ALPHA), r * math.sin(CAM_ALPHA)


JAW_REAR_OPEN, _ = contact_xy(0.0)     # 70.246 mm
JAW_REAR_CLOSED, _ = contact_xy(CAM_SWEEP_DEG)  # 83.576 mm
STROKE = JAW_REAR_CLOSED - JAW_REAR_OPEN        # 13.330 mm
JAW_NOSE_OPEN = JAW_REAR_OPEN + JAW_L           # 124.746 mm
JAW_NOSE_CLOSED = JAW_REAR_CLOSED + JAW_L       # 138.076 mm

# ---------------------------------------------------------------------
# In-use scene: MFT bench corner, 2 in (50.8 mm) x 18 mm birch strip
# clamped against two stop dogs at x = 192, and a track saw rail bridging
# right over the clamp to demonstrate low-profile clearance.
# ---------------------------------------------------------------------
WORK_W = 2.0 * IN           # 50.8 mm (a 2 in strip, matching examples/track-gauge)
STOP_DOG_X = 2 * PITCH      # 192.0 mm (next MFT column)
STOP_FACE_X = STOP_DOG_X - HOLE_D / 2  # 182.0 mm (near face of a 20 mm stop dog)
WORK_X = (STOP_FACE_X - WORK_W, STOP_FACE_X)    # 131.2..182.0 mm
# Exact cam angle that puts the jaw nose right on WORK_X[0]:
CLAMP_PHI_DEG = math.degrees(
    math.log((WORK_X[0] - JAW_L - CAM_X) / (CAM_R0 * math.cos(CAM_ALPHA))) / CAM_B - CAM_ALPHA
)
CLAMP_SLIDE = WORK_X[0] - JAW_NOSE_OPEN
BENCH_X = (-50.0, 240.0)
BENCH_Y = (-95.0, 145.0)
BENCH_HOLES = [(ix * PITCH, iy * PITCH) for ix in (0, 1, 2) for iy in (0, 1)]
TRACK_W = 184.0             # Makita / Festool track width (examples/track-gauge)
TRACK_T = 5.0               # track extrusion edge thickness
TRACK_X = (10.0, 10.0 + TRACK_W)  # bridges over the entire clamp and onto the workpiece
TRACK_Y = (-85.0, 135.0)

BED = 256.0                 # Bambu P1S / X1C print bed
MATERIALS = {
    "petg": ("PETG", 1.27),
    "birch": ("18 mm birch ply", 0.68),
    "steel": ("steel", 7.85),
    "aluminium": ("aluminium", 2.70),
}


def part_is(p, f, name, material=None):
    ops = [{"type": "rename_part", "source": f, "name": name}]
    if material:
        m, d = MATERIALS[material]
        ops.append({"type": "set_part_material", "source": f, "material": {"name": m, "density": d}})
    p.apply(*ops)


def cam_outline_local():
    """Closed 2D polygon of the cam lever in its local frame (pivot at (0, 0)),
    counter-clockwise: logarithmic spiral from 0 to 205 deg, smooth blend into
    the lever arm along -y with a rounded R9 thumb pad at (0, -72), and circular
    lead-in of radius CAM_R0 back to 0 deg."""
    pts = []
    # Logarithmic spiral flank: 0 to CAM_SPIRAL_END_DEG in 5-degree steps.
    steps = int(round(CAM_SPIRAL_END_DEG / 5.0))
    for i in range(steps + 1):
        th = math.radians(CAM_SPIRAL_END_DEG * i / steps)
        r = cam_radius(th)
        pts.append((r * math.cos(th), r * math.sin(th)))
    # Smooth cubic Bezier blend from spiral end (205 deg) to left flank of handle (-7, -38),
    # starting tangent to the spiral and ending vertical along the handle flank.
    th_end = math.radians(CAM_SPIRAL_END_DEG)
    r_end = cam_radius(th_end)
    tx = CAM_B * math.cos(th_end) - math.sin(th_end)
    ty = CAM_B * math.sin(th_end) + math.cos(th_end)
    tn = math.hypot(tx, ty)
    tx, ty = tx / tn, ty / tn
    p0 = pts[-1]
    p3 = (-HANDLE_W / 2, -38.0)
    p1 = (p0[0] + 10.0 * tx, p0[1] + 10.0 * ty)
    p2 = (p3[0] - 8.0, p3[1] + 12.0)
    for i in range(1, 9):
        t = i / 8.0
        u = 1.0 - t
        bx = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        by = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        pts.append((bx, by))
    # Left side of handle down to tangent with R9 thumb pad at (0, -HANDLE_L).
    dy_tan = math.sqrt(HANDLE_PAD_R ** 2 - (HANDLE_W / 2) ** 2)
    a_left = math.atan2(dy_tan, -HANDLE_W / 2)       # ~141 deg
    a_right = math.atan2(dy_tan, HANDLE_W / 2)       # ~39 deg
    # Sweep counter-clockwise around the bottom of the thumb pad (from a_left to 2*pi + a_right).
    pad_steps = 16
    for i in range(pad_steps + 1):
        a = a_left + (2.0 * math.pi + a_right - a_left) * i / pad_steps
        pts.append((HANDLE_PAD_R * math.cos(a), -HANDLE_L + HANDLE_PAD_R * math.sin(a)))
    # Right side of handle back up to the base circle of radius CAM_R0.
    y_join = -math.sqrt(CAM_R0 ** 2 - (HANDLE_W / 2) ** 2)
    pts.append((HANDLE_W / 2, y_join))
    # Circular dwell arc of radius CAM_R0 from handle root back to theta = 0.
    a_join = math.atan2(y_join, HANDLE_W / 2)        # negative angle (~-71.4 deg)
    dwell_steps = 12
    for i in range(1, dwell_steps):
        a = a_join * (1.0 - i / dwell_steps)
        pts.append((CAM_R0 * math.cos(a), CAM_R0 * math.sin(a)))
    return pts


def verify_cam_polygon(pts):
    """Sanity check before calling ok-mcp: at every degree in [0, 180], the
    rightmost rotated vertex of the cam polygon matches the analytic flat-follower
    contact x to within polygon chord error (0.04 mm), proving neither the handle
    nor the transitions ever protrude into the jaw."""
    worst = 0.0
    for deg in range(0, int(CAM_SWEEP_DEG) + 1):
        phi = math.radians(deg)
        c, s = math.cos(phi), math.sin(phi)
        # Rotate cam clockwise by phi: x' = x*cos(phi) + y*sin(phi)
        xmax = max(x * c + y * s for x, y in pts)
        want = contact_xy(deg)[0] - CAM_X
        err = abs(xmax - want)
        if xmax > want + 0.02:
            raise AssertionError(f"cam protrudes at {deg} deg: xmax={xmax:.3f} > analytic {want:.3f}")
        worst = max(worst, err)
    return worst


# ---------------------------------------------------------------------
# Part studios (one part per tab, built in its assembled open pose).
# ---------------------------------------------------------------------

def build_base(p):
    """Base bar: flat bottom at z = 0, rear rectangular deck around the rear
    dog and pivot, front 45-degree dovetail rail around the front dog, raised
    inner-race pedestal, M5 nut pocket, two counterbored 20.2 mm dog holes,
    and a 4.2 mm return-magnet pocket in the front face."""
    # Rear section: x = -20..64, y = -20..20, z = 0..7.5.
    s = p.sketch("top", 0.0, "rear deck")
    p.rect(s, (BASE_X[0], -BASE_W_REAR / 2), (RAIL_X0, BASE_W_REAR / 2))
    f = p.extrude(s, BASE_T, op="new", name="rear deck")
    # Front dovetail rail: YZ profile extruded along x from 64 to 120.
    w0, w1 = BASE_W_REAR / 2, RAIL_TOP_HALF
    s = p.sketch("right", RAIL_X0, "dovetail rail")
    p.polygon(s, [(-w0, 0.0), (w0, 0.0), (w0, RAIL_Z0), (w1, BASE_T), (-w1, BASE_T), (-w0, RAIL_Z0)])
    p.extrude(s, BASE_X[1] - RAIL_X0, op="add", name="dovetail rail")
    # Round the two rear corners (R8) so nothing catches the hand.
    r = p.report()
    def face_ref(normal):
        for fc in r["bodies"][0]["faces"]:
            if all(abs(fc["normal"][k] - v) < 1e-6 for k, v in zip("xyz", normal)):
                return fc["reference"]
        raise KeyError(normal)
    back = face_ref((-1.0, 0.0, 0.0))
    edges = [{"a": back, "b": face_ref((0.0, sy, 0.0))} for sy in (-1.0, 1.0)]
    p.apply({"type": "add_blend", "kind": "fillet", "edges": edges, "size": 8.0, "name": "rear corners R8"})
    # Raised pedestal for the 608 bearing's inner race (z = 7.5..8.0).
    s = p.sketch("top", BASE_T, "bearing pedestal")
    p.circle(s, (CAM_X, 0.0), PEDESTAL_D / 2)
    p.extrude(s, PEDESTAL_H, op="add", name="bearing pedestal")
    # Two counterbored 20.2 mm dog holes at x = 0 and x = 96.
    s = p.sketch("top", BASE_T, "dog holes")
    p.point(s, (0.0, 0.0))
    p.point(s, (PITCH, 0.0))
    p.hole(s, DOG_BORE, depth=0.0, direction="reverse",
           counterbore={"diameter": DOG_CBORE_D, "depth": DOG_CBORE_H}, name="dog holes")
    # M5 through-bore at the cam pivot.
    s = p.sketch("top", BASE_T + PEDESTAL_H, "pivot bore")
    p.point(s, (CAM_X, 0.0))
    p.hole(s, PIVOT_BORE, depth=0.0, direction="reverse", name="pivot bore")
    # Trapped M5 hex nut pocket from the bottom (z = 0..4.2).
    s = p.sketch("top", 0.0, "M5 nut pocket")
    p.hexagon(s, (CAM_X, 0.0), NUT_POCKET_AF / math.sqrt(3.0))
    p.cut(s, NUT_POCKET_H, direction="normal", name="M5 nut pocket")
    # Return-magnet pocket in the front face (x = 120 inward 2.2 mm at y = 0, z = 4.0).
    s = p.sketch("right", BASE_X[1], "magnet pocket")
    p.point(s, (0.0, MAG_Z))
    p.hole(s, MAG_POCKET_D, depth=MAG_POCKET_L, direction="reverse", name="magnet pocket")
    part_is(p, f, "base", "petg")


def build_jaw(p):
    """Sliding jaw: C-channel riding on the 45-degree dovetail rail with
    0.25 mm running clearance, solid 4.5 mm front clamping nose, and a
    coaxial 4.2 mm return-magnet pocket facing the base's front end."""
    # YZ cross-section of the sliding C-channel.
    # Base 45-deg flank on +y is y - z = 20 - 3 = 17.0; jaw inner flank is y - z = 17.0 + JAW_CLR_DIAG.
    z_deck = BASE_T + JAW_CLR_Z             # 7.75
    y_top_in = (BASE_W_REAR / 2 - RAIL_Z0) + JAW_CLR_DIAG + z_deck   # 25.10
    y_bot_in = BASE_W_REAR / 2 + JAW_CLR_DIAG                        # 20.35
    hw = JAW_HALF_W
    channel = [
        (-hw, JAW_SKIRT_Z), (-y_bot_in, JAW_SKIRT_Z), (-y_bot_in, RAIL_Z0), (-y_top_in, z_deck),
        (y_top_in, z_deck), (y_bot_in, RAIL_Z0), (y_bot_in, JAW_SKIRT_Z), (hw, JAW_SKIRT_Z),
        (hw, JAW_TOP_Z), (-hw, JAW_TOP_Z),
    ]
    s = p.sketch("right", JAW_REAR_OPEN, "jaw channel")
    p.polygon(s, channel)
    f = p.extrude(s, JAW_L, op="new", name="jaw channel")
    # Solid front clamping nose wall: fills the underside cavity for the last 4.5 mm.
    nose_x0 = JAW_NOSE_OPEN - JAW_NOSE_T    # 120.246 (0.25 mm clear of base end at 120.0)
    s = p.sketch("right", nose_x0, "nose wall")
    p.rect(s, (-hw, JAW_SKIRT_Z), (hw, JAW_TOP_Z))
    p.extrude(s, JAW_NOSE_T, op="add", name="nose wall")
    # Coaxial return-magnet pocket in the nose's inner face (x = nose_x0 into +x).
    s = p.sketch("right", nose_x0, "magnet pocket")
    p.point(s, (0.0, MAG_Z))
    p.hole(s, MAG_POCKET_D, depth=MAG_POCKET_L, direction="normal", name="magnet pocket")
    part_is(p, f, "jaw", "petg")


def build_cam(p):
    """Logarithmic-spiral cam lever: 8 mm thick, housing a 608 bearing in a
    7 mm deep pocket with a 1 mm top retaining lip."""
    pts = [(CAM_X + x, y) for x, y in cam_outline_local()]
    s = p.sketch("top", CAM_Z0, "cam outline")
    p.polygon(s, pts)
    f = p.extrude(s, CAM_T, op="new", name="cam body")
    # Through clearance bore for the bushing flange (16 mm).
    s = p.sketch("top", CAM_Z1, "lip bore")
    p.point(s, (CAM_X, 0.0))
    p.hole(s, CAM_LIP_BORE, depth=0.0, direction="reverse", name="lip bore")
    # 608 bearing pocket from the underside (z = 8.0..15.0, leaving 1.0 mm lip at top).
    s = p.sketch("top", CAM_Z0, "bearing pocket")
    p.circle(s, (CAM_X, 0.0), CAM_BRG_BORE / 2)
    p.cut(s, BRG_H, direction="normal", name="bearing pocket")
    part_is(p, f, "cam", "petg")


def build_dog(x_pos, label):
    """Flush-head printed 19.8 mm bench dog with an optional M6 core bore."""
    def build(p):
        z_head0 = BASE_T - DOG_CBORE_H      # 5.0
        s = p.sketch("top", -DOG_POST_BELOW, "post")
        p.circle(s, (x_pos, 0.0), DOG_D / 2)
        f = p.extrude(s, DOG_POST_BELOW + z_head0, op="new", name="post")
        s = p.sketch("top", z_head0, "flange")
        p.circle(s, (x_pos, 0.0), DOG_HEAD_D / 2)
        p.extrude(s, DOG_HEAD_H, op="add", name="flange")
        s = p.sketch("top", z_head0 + DOG_HEAD_H, "core bore")
        p.point(s, (x_pos, 0.0))
        p.hole(s, DOG_CORE_D, depth=0.0, direction="reverse", name="M6 core bore")
        part_is(p, f, label, "petg")
    return build


def build_bushing(p):
    """Printed 608-to-M5 stepped bushing with a 90-degree countersink so the
    M5 x 16 flat-head screw sits flush at z = 16.8 mm."""
    z_mid = CAM_Z0 + BRG_H                  # 15.0
    s = p.sketch("top", BUSH_Z0, "barrel")
    p.circle(s, (CAM_X, 0.0), BUSH_OD / 2)
    f = p.extrude(s, z_mid - BUSH_Z0, op="new", name="barrel")
    s = p.sketch("top", z_mid, "flange")
    p.circle(s, (CAM_X, 0.0), BUSH_FLANGE_D / 2)
    p.extrude(s, BUSH_FLANGE_H, op="add", name="flange")
    s = p.sketch("top", BUSH_Z1, "M5 countersunk bore")
    p.point(s, (CAM_X, 0.0))
    p.hole(s, BUSH_ID, depth=0.0, direction="reverse",
           countersink={"diameter": SCREW_HEAD_D + 0.2, "angle": 90.0}, name="M5 countersunk bore")
    part_is(p, f, "pivot bushing", "petg")


def build_bearing(p):
    """608 skate bearing: 22 OD x 8 ID x 7 mm."""
    s = p.sketch("top", CAM_Z0, "608 bearing")
    p.circle(s, (CAM_X, 0.0), BRG_OD / 2)
    f = p.extrude(s, BRG_H, op="new", name="608 bearing")
    s = p.sketch("top", CAM_Z0 + BRG_H, "608 bore")
    p.point(s, (CAM_X, 0.0))
    p.hole(s, BRG_ID, depth=0.0, direction="reverse", name="608 bore")
    part_is(p, f, "608 bearing", "steel")


def build_screw(p):
    """ISO 10642 M5 x 16 flat-head countersunk screw, head flush at z = 16.8."""
    # Revolved profile in the front plane (x, z) about a vertical line at x = CAM_X;
    # simpler: stack cylindrical shank + lofted 90-degree conical head.
    z_top = BUSH_Z1
    z_bot = z_top - SCREW_L                 # 0.8 mm (clear of bench!)
    z_cone0 = z_top - (SCREW_HEAD_D - SCREW_D) / 2   # 14.3
    s = p.sketch("top", z_bot, "shank")
    p.circle(s, (CAM_X, 0.0), SCREW_D / 2)
    f = p.extrude(s, z_cone0 - z_bot, op="new", name="shank")
    sa = p.sketch("top", z_cone0, "head bottom")
    p.circle(sa, (CAM_X, 0.0), SCREW_D / 2)
    sb = p.sketch("top", z_top, "head top")
    p.circle(sb, (CAM_X, 0.0), SCREW_HEAD_D / 2)
    p.feature({"type": "add_loft", "sketch": sa, "sketch_b": sb, "op": "add", "name": "countersunk head"})
    part_is(p, f, "M5 x 16 flat-head screw", "steel")


def build_nut(p):
    """DIN 934 M5 hex nut sitting in the base's bottom pocket (z = 0.2..4.2)."""
    z0 = NUT_POCKET_H - NUT_H               # 0.2 mm clear of bench
    s = p.sketch("top", z0, "M5 nut")
    p.hexagon(s, (CAM_X, 0.0), NUT_AF / math.sqrt(3.0))
    f = p.extrude(s, NUT_H, op="new", name="M5 nut")
    s = p.sketch("top", z0 + NUT_H, "M5 thread")
    p.point(s, (CAM_X, 0.0))
    p.hole(s, SCREW_D, depth=0.0, direction="reverse", name="M5 bore")
    part_is(p, f, "M5 hex nut", "steel")


def build_bench(p):
    """Corner of the 18 mm birch MFT bench top with a 3 x 2 patch of 20 mm
    holes on the 96 mm grid."""
    s = p.sketch("top", -PLY, "bench")
    p.rect(s, (BENCH_X[0], BENCH_Y[0]), (BENCH_X[1], BENCH_Y[1]))
    f = p.extrude(s, PLY, op="new", name="MFT bench top")
    s = p.sketch("top", 0.0, "dog grid")
    for hx, hy in BENCH_HOLES:
        p.point(s, (hx, hy))
    p.hole(s, HOLE_D, depth=0.0, direction="reverse", name="20 mm MFT grid")
    part_is(p, f, "MFT bench top (18 mm birch)", "birch")


def build_stop_dogs(p):
    """Two low-profile 20 mm stop dogs at x = 192 (y = 0 and y = 96) that form
    the bench's square fence line."""
    for idx, hy in enumerate((0.0, PITCH)):
        s = p.sketch("top", -DOG_POST_BELOW, f"stop post {idx + 1}")
        p.circle(s, (STOP_DOG_X, hy), (HOLE_D - 0.1) / 2)
        f = p.extrude(s, DOG_POST_BELOW + 14.0, op="new", name=f"stop dog {idx + 1}")
        part_is(p, f, f"stop dog {idx + 1}", "aluminium")


def build_workpiece(p):
    """A 2 in (50.8 mm) x 18 mm birch strip pressed against the stop dogs."""
    s = p.sketch("top", 0.0, "workpiece")
    p.rect(s, (WORK_X[0], -55.0), (WORK_X[1], 125.0))
    f = p.extrude(s, PLY, op="new", name="2 in x 18 mm strip")
    part_is(p, f, "workpiece (2 in x 18 mm birch)", "birch")


def build_track(p):
    """Makita / Festool track saw rail resting on the 18 mm workpiece and
    bridging straight over the clamp to prove low-profile clearance."""
    s = p.sketch("top", PLY, "track rail")
    p.rect(s, (TRACK_X[0], TRACK_Y[0]), (TRACK_X[1], TRACK_Y[1]))
    f = p.extrude(s, TRACK_T, op="new", name="track saw rail")
    part_is(p, f, "track saw rail (184 x 5 mm)", "aluminium")


def placement(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
    return {"position": {"x": x, "y": y, "z": z}, "rotation": {"x": rx, "y": ry, "z": rz}}


def main():
    os.makedirs(OUT, exist_ok=True)
    pts = cam_outline_local()
    chord_err = verify_cam_polygon(pts)
    print(f"cam spiral check: alpha={CAM_ALPHA_DEG} deg (tan={CAM_B:.4f}), "
          f"stroke={STROKE:.2f} mm ({JAW_NOSE_OPEN:.2f}..{JAW_NOSE_CLOSED:.2f}), "
          f"max polygon chord error={chord_err:.4f} mm")
    print(f"clamping {WORK_W:.1f} mm strip at x={WORK_X[0]:.1f}..{WORK_X[1]:.1f}: "
          f"cam angle={CLAMP_PHI_DEG:.2f} deg, jaw slide=+{CLAMP_SLIDE:.2f} mm")

    path = os.path.join(OUT, "dog_clamp.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "dog_clamp"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Low-profile MFT bench dog cam clamp"}]})

    studios = [
        ("base", build_base),
        ("jaw", build_jaw),
        ("cam", build_cam),
        ("rear dog", build_dog(0.0, "rear dog")),
        ("front dog", build_dog(PITCH, "front dog")),
        ("bushing", build_bushing),
        ("bearing", build_bearing),
        ("screw", build_screw),
        ("nut", build_nut),
        ("bench", build_bench),
        ("stop dogs", build_stop_dogs),
        ("workpiece", build_workpiece),
        ("track", build_track),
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
            print(f"{title:<11} tab {tab:>2}: {b['name']:<32} "
                  f"x {lo['x']:6.1f}..{hi['x']:6.1f}  y {lo['y']:6.1f}..{hi['y']:6.1f}  "
                  f"z {lo['z']:5.1f}..{hi['z']:5.1f}  vol {b['volume']/1e3:6.2f} cm3")

    # -- Assembly 1: `clamp` (mechanism on its revolute + slider mates) ------
    clamp_asm = new_tab(mcp, {"type": "add_assembly", "name": "clamp"})
    fixed_parts = ["base", "rear dog", "front dog", "bushing", "bearing", "screw", "nut"]
    ops = [{"type": "add_instance", "studio": tabs[t], "body": 0, "name": t, "fixed": True, "placement": IDENTITY}
           for t in fixed_parts]
    ops += [{"type": "add_instance", "studio": tabs[t], "body": 0, "name": t, "fixed": False, "placement": IDENTITY}
            for t in ("cam", "jaw")]
    apply(mcp, ops, clamp_asm)
    cids = {i["name"]: i["id"] for i in full(mcp, clamp_asm)["instances"]}

    # Revolute mate: cam bearing bore (r = 11.05) about 608 bearing outer cylinder (r = 11.0).
    c_brg, f_brg = cylinder(bodies["bearing"][0], BRG_OD / 2)
    c_cam, f_cam = cylinder(bodies["cam"][0], CAM_BRG_BORE / 2)
    off_c, ang_c, flip_c = mate_parameters(f_brg, f_cam)
    # Slider mate: jaw magnet pocket (r = 2.1) along base magnet pocket (r = 2.1) along X.
    c_bm, f_bm = cylinder(bodies["base"][0], MAG_POCKET_D / 2, near=(BASE_X[1] - 1.0, 0.0, MAG_Z))
    c_jm, f_jm = cylinder(bodies["jaw"][0], MAG_POCKET_D / 2, near=(JAW_NOSE_OPEN - JAW_NOSE_T + 1.0, 0.0, MAG_Z))
    off_j, ang_j, flip_j = mate_parameters(f_bm, f_jm)

    apply(mcp, [
        {"type": "add_mate", "kind": "revolute",
         "a": {"instance": cids["bearing"], "face": c_brg["reference"]},
         "b": {"instance": cids["cam"], "face": c_cam["reference"]},
         "offset": off_c, "angle": ang_c, "flip": flip_c, "name": "cam"},
        {"type": "add_mate", "kind": "slider",
         "a": {"instance": cids["base"], "face": c_bm["reference"]},
         "b": {"instance": cids["jaw"], "face": c_jm["reference"]},
         "offset": off_j, "angle": ang_j, "flip": flip_j, "name": "jaw"},
    ], clamp_asm)

    rep = full(mcp, clamp_asm)
    for k in ("instances", "mates"):
        for m in rep[k]:
            if m.get("error"):
                raise RuntimeError(f"clamp {k} {m['name']}: {m['error']}")
    m_cam = next(m for m in rep["mates"] if m["name"] == "cam")
    m_jaw = next(m for m in rep["mates"] if m["name"] == "jaw")

    # Determine mate sign conventions empirically from the kernel:
    # cam_sign: turning the cam by +cam_sign * 90 deg swings the handle
    # backward over -x (cam bounds[0].x drops to ~CAM_X - HANDLE_L - PAD_R).
    def cam_xmin(a):
        apply(mcp, [{"type": "set_mate", "id": m_cam["id"], "angle": a}], clamp_asm)
        return next(b for b in full(mcp, clamp_asm)["bodies"] if b["name"] == "cam")["bounds"][0]["x"]

    def jaw_xmax(o):
        apply(mcp, [{"type": "set_mate", "id": m_jaw["id"], "offset": o}], clamp_asm)
        return next(b for b in full(mcp, clamp_asm)["bodies"] if b["name"] == "jaw")["bounds"][1]["x"]

    cam_sign = 1.0 if cam_xmin(m_cam["angle"] + 90.0) < cam_xmin(m_cam["angle"]) else -1.0
    jaw_sign = 1.0 if jaw_xmax(m_jaw["offset"] + 5.0) > jaw_xmax(m_jaw["offset"]) else -1.0
    # Restore drawn open pose (phi = 0, slide = 0).
    apply(mcp, [
        {"type": "set_mate", "id": m_cam["id"], "angle": m_cam["angle"]},
        {"type": "set_mate", "id": m_jaw["id"], "offset": m_jaw["offset"]},
    ], clamp_asm)

    def pose_mates(phi_deg):
        slide = contact_xy(phi_deg)[0] - JAW_REAR_OPEN
        return {
            "cam": {"angle": m_cam["angle"] + cam_sign * phi_deg, "offset": m_cam["offset"]},
            "jaw": {"angle": m_jaw["angle"], "offset": m_jaw["offset"] + jaw_sign * slide},
        }

    # -- Assembly 2: `in use` (clamped on the MFT bench under a track rail) ---
    in_use = new_tab(mcp, {"type": "add_assembly", "name": "in use"})
    use_ops = [
        {"type": "add_instance", "studio": tabs[t], "body": 0, "name": t, "fixed": True, "placement": IDENTITY}
        for t in fixed_parts + ["bench", "workpiece"]
    ]
    use_ops += [
        {"type": "add_instance", "studio": tabs["stop dogs"], "body": k, "name": f"stop dog {k + 1}",
         "fixed": True, "placement": IDENTITY}
        for k in range(len(bodies["stop dogs"]))
    ]
    use_ops += [
        {"type": "add_instance", "studio": tabs[t], "body": 0, "name": t, "fixed": False, "placement": IDENTITY}
        for t in ("cam", "jaw")
    ]
    apply(mcp, use_ops, in_use)
    uids = {i["name"]: i["id"] for i in full(mcp, in_use)["instances"]}
    clamped = pose_mates(CLAMP_PHI_DEG)
    apply(mcp, [
        {"type": "add_mate", "kind": "revolute",
         "a": {"instance": uids["bearing"], "face": c_brg["reference"]},
         "b": {"instance": uids["cam"], "face": c_cam["reference"]},
         "offset": clamped["cam"]["offset"], "angle": clamped["cam"]["angle"], "flip": flip_c, "name": "cam"},
        {"type": "add_mate", "kind": "slider",
         "a": {"instance": uids["base"], "face": c_bm["reference"]},
         "b": {"instance": uids["jaw"], "face": c_jm["reference"]},
         "offset": clamped["jaw"]["offset"], "angle": clamped["jaw"]["angle"], "flip": flip_j, "name": "jaw"},
    ], in_use)
    urep = full(mcp, in_use)
    for k in ("instances", "mates"):
        for m in urep[k]:
            if m.get("error"):
                raise RuntimeError(f"in use {k} {m['name']}: {m['error']}")

    # -- Assembly 3: `print plate` (all 6 printed parts bed-down, no supports) --
    # Orientations that eliminate every unsupported overhang:
    # - base: flat on z = 0 (45-deg dovetail flanks self-support)
    # - cam: flipped 180 deg about X so top face (z = 16) sits at z = 0, bearing bore opens up
    # - jaw: rotated +90 deg about Y so flat front nose (x = JAW_NOSE_OPEN) sits on z = 0,
    #        dovetail walls extrude straight up vertically
    # - rear dog, front dog: flipped 180 deg about X so flat flange (z = 7.2) sits on z = 0
    # - bushing: flipped 180 deg about X so flat flange (z = 16.8) sits on z = 0
    plate = new_tab(mcp, {"type": "add_assembly", "name": "print plate"})
    dog_top = BASE_T - DOG_CBORE_H + DOG_HEAD_H   # 7.2
    plate_ops = [
        {"type": "add_instance", "studio": tabs["base"], "body": 0, "name": "base", "fixed": True,
         "placement": placement(x=25.0, y=35.0, z=0.0)},
        {"type": "add_instance", "studio": tabs["cam"], "body": 0, "name": "cam", "fixed": True,
         "placement": placement(x=15.0, y=105.0, z=CAM_Z1, rx=180.0)},
        {"type": "add_instance", "studio": tabs["jaw"], "body": 0, "name": "jaw", "fixed": True,
         "placement": placement(x=175.0, y=145.0, z=JAW_NOSE_OPEN, ry=90.0)},
        {"type": "add_instance", "studio": tabs["rear dog"], "body": 0, "name": "dog 1", "fixed": True,
         "placement": placement(x=190.0, y=30.0, z=dog_top, rx=180.0)},
        {"type": "add_instance", "studio": tabs["front dog"], "body": 0, "name": "dog 2", "fixed": True,
         "placement": placement(x=190.0 - PITCH, y=70.0, z=dog_top, rx=180.0)},
        {"type": "add_instance", "studio": tabs["bushing"], "body": 0, "name": "bushing", "fixed": True,
         "placement": placement(x=190.0 - CAM_X, y=105.0, z=BUSH_Z1, rx=180.0)},
    ]
    apply(mcp, plate_ops, plate)
    prep = full(mcp, plate)
    for b in prep["bodies"]:
        lo, hi = b["bounds"]
        print(f"plate: {b['name']:<10} x {lo['x']:6.1f}..{hi['x']:6.1f}  "
              f"y {lo['y']:6.1f}..{hi['y']:6.1f}  z {lo['z']:5.2f}..{hi['z']:5.2f}")

    print(mcp.call("export", {"tab": plate, "format": "stl", "path": os.path.join(OUT, "plate.stl")}))

    # -- Screenshots and shop drawings ---------------------------------------
    shot = lambda tab, name, **kw: mcp.call(
        "screenshot", {"tab": tab, "width": 1400, "height": 950, "path": os.path.join(OUT, f"{name}.png"), **kw}
    )
    # Clamp open, clamped (mid-stroke), and sections.
    shot(clamp_asm, "clamp_open", view="-0.55,-0.75,0.55")
    shot(clamp_asm, "clamp_top", view="top")
    apply(mcp, [
        {"type": "set_mate", "id": m_cam["id"], "angle": clamped["cam"]["angle"]},
        {"type": "set_mate", "id": m_jaw["id"], "offset": clamped["jaw"]["offset"]},
    ], clamp_asm)
    shot(clamp_asm, "clamp_clamped", view="-0.55,-0.75,0.55")
    # Section along y = 0 through the dogs, pivot, bearing, screw, nut, and magnet pockets.
    shot(clamp_asm, "section_x", view="0,-1,0.0001", section="y:0", fit="-25,-30,-20,145,30,22")
    # Section across x = 108 looking from -x into the 45-degree dovetail rail and jaw skirts.
    shot(clamp_asm, "section_rail", view="-1,0,0.0001", section="x:108", fit="100,-35,-5,140,35,20")
    # Restore open pose in the `clamp` tab.
    apply(mcp, [
        {"type": "set_mate", "id": m_cam["id"], "angle": m_cam["angle"]},
        {"type": "set_mate", "id": m_jaw["id"], "offset": m_jaw["offset"]},
    ], clamp_asm)

    # In use on the MFT bench (unobstructed first, then with the track saw rail bridging over).
    shot(in_use, "in_use", view="-0.55,-0.75,0.55")
    apply(mcp, [{"type": "add_instance", "studio": tabs["track"], "body": 0, "name": "track",
                 "fixed": True, "placement": IDENTITY}], in_use)
    shot(in_use, "in_use_track", view="-0.3,-0.95,0.22")
    shot(in_use, "in_use_section", view="0,-1,0.0001", section="y:0", fit="-30,-40,-22,215,40,28")
    # Print plate layout.
    shot(plate, "plate", view="-0.45,-0.65,0.75")

    # Range-of-motion strip: cam swinging 0, 60, 120, 180 degrees from above.
    rom = [{**pose_mates(d), "label": f"{d:g} deg (+{contact_xy(d)[0] - JAW_REAR_OPEN:.1f} mm)"}
           for d in (0.0, 60.0, 120.0, 180.0)]
    mcp.call("range_of_motion", {
        "tab": clamp_asm, "positions": rom, "view": "top",
        "width": 1600, "height": 520, "path": os.path.join(OUT, "motion.png"),
    })
    print(mcp.call("range_of_motion", {
        "tab": clamp_asm, "positions": rom, "view": "top", "format": "pdf", "sheet": "A4",
        "note": "log-spiral cam (alpha = 8.5 deg, tan = 0.149): 0 to 180 deg advances the flat jaw 13.3 mm",
        "path": os.path.join(OUT, "motion.pdf"),
    }))
    print(mcp.call("export", {
        "tab": clamp_asm, "format": "pdf", "sheet": "A3",
        "views": ["front", "top", "right", "iso", "section@0"],
        "note": "low-profile MFT bench dog cam clamp: 96 mm pitch, 19.8 mm dogs, 16.8 mm max height (< 18 mm ply), 608 bearing on M5 x 16 CSK",
        "path": os.path.join(OUT, "dog_clamp.pdf"),
    }))

    # Numbers JSON for the Rust regression test.
    numbers = {
        "grid": {"pitch": PITCH, "hole_d": HOLE_D, "ply": PLY, "dog_d": DOG_D},
        "base": {
            "x": list(BASE_X), "t": BASE_T, "w_rear": BASE_W_REAR,
            "rail_x0": RAIL_X0, "rail_z0": RAIL_Z0, "rail_top_half": RAIL_TOP_HALF,
            "dog_bore": DOG_BORE, "dog_cbore_d": DOG_CBORE_D, "dog_cbore_h": DOG_CBORE_H,
            "pedestal_d": PEDESTAL_D, "pedestal_h": PEDESTAL_H,
            "nut_pocket_af": NUT_POCKET_AF, "nut_pocket_h": NUT_POCKET_H,
        },
        "cam": {
            "x": CAM_X, "r0": CAM_R0, "alpha_deg": CAM_ALPHA_DEG, "tan_alpha": CAM_B,
            "sweep_deg": CAM_SWEEP_DEG, "z": [CAM_Z0, CAM_Z1],
            "brg_bore": CAM_BRG_BORE, "lip_bore": CAM_LIP_BORE,
            "handle_l": HANDLE_L, "chord_err": chord_err,
        },
        "jaw": {
            "l": JAW_L, "nose_t": JAW_NOSE_T, "half_w": JAW_HALF_W,
            "z": [JAW_SKIRT_Z, JAW_TOP_Z], "clr_z": JAW_CLR_Z, "clr_diag": JAW_CLR_DIAG,
            "rear_open": JAW_REAR_OPEN, "rear_closed": JAW_REAR_CLOSED,
            "nose_open": JAW_NOSE_OPEN, "nose_closed": JAW_NOSE_CLOSED, "stroke": STROKE,
        },
        "stack": {
            "max_z": BUSH_Z1, "ply": PLY, "track_clearance": PLY - BUSH_Z1,
            "screw_z": [BUSH_Z1 - SCREW_L, BUSH_Z1],
            "nut_z": [NUT_POCKET_H - NUT_H, NUT_POCKET_H],
            "brg_z": [CAM_Z0, CAM_Z0 + BRG_H],
            "dog_head_top": dog_top,
        },
        "in_use": {
            "work_w": WORK_W, "work_x": list(WORK_X), "stop_dog_x": STOP_DOG_X,
            "clamp_phi_deg": CLAMP_PHI_DEG, "clamp_slide": CLAMP_SLIDE,
        },
        "mates": {
            "cam_angle0": m_cam["angle"], "cam_offset": m_cam["offset"], "cam_sign": cam_sign,
            "jaw_angle": m_jaw["angle"], "jaw_offset0": m_jaw["offset"], "jaw_sign": jaw_sign,
        },
        "bed": BED,
    }
    with open(os.path.join(OUT, "dog_clamp.json"), "w") as fp:
        json.dump(numbers, fp, indent=2)
    mcp.close()
    print("done.")


if __name__ == "__main__":
    main()
