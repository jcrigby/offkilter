"""A snap-together layout rule for an MFT top: flat printed segments
with a small marking hole every 96 mm, that join end to end so the
spacing carries across the joint. An experiment: two segments of two
holes each, four holes at 96 when snapped, to see whether a printed
joint can hold the grid (`examples/mft/README.md` has the bench).

    cargo build --release -p ok-mcp
    python3 examples/mft-rule/build.py        # the document, the STL, pictures, numbers
    cargo test -p ok-render --test mft_rule   # what CI runs

Every segment is the same: a socket in one end, two sprung prongs on
the other. The square shoulders either side of the prongs butt against
the next segment's end and that contact alone sets the spacing; the
prongs' barbs sit on sloped catches, still bent, so they pull the
shoulders together with no play. The whole segment is one outline
extruded, so it prints flat with no supports.

Frame, mm: x along the rule with the first hole at x = 0, y across with
the holes on y = 0, z up from the bed. Writes `out/mft_rule.okpart`,
`segment.stl` (print two), PNGs and `mft_rule.json`.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from okmcp import Mcp, Part  # noqa: E402

OUT = os.path.join(HERE, "out")

# The grid.
PITCH = 96.0            # hole to hole, the MFT grid
HOLES = 2               # per segment, for the first test
HOLE = 2.0              # the marking hole: an awl or a 0.7 mm pencil's sleeve; prints a little under
SINK = 4.0              # countersink at the top face, 90 degrees, to steer the point in
# The gauge holes: one beside each marking hole, on the centreline, for
# checking the spacing with calipers' points or setting dividers; not
# for marking. Smaller, so a point seats in it and nobody marks through it.
GAUGE = 1.2             # three 0.4 mm lines round it still close; prints near 1
GAUGE_SINK = 2.4        # its countersink, 90 degrees: a divider's point centres in the cone
GAUGE_X = 10.0          # along the rule from its marking hole, toward the prongs
# The bar.
W = 24.0                # across; leaves 4 mm of wall either side of the socket
T = 5.0                 # thick; stiff enough to stay straight, 25 layers at 0.2
TRIM = 0.0              # taken off the shoulders: set to what the joint measures long, after a first print
# The snap. Strain in a prong as it enters, 1.5 * H * (U + ... ) / L^2,
# comes to about 1.3 %: inside PETG's reach, near PLA's limit.
PRONG_Y = 5.5           # the prongs' outer faces, from the centreline
PRONG_H = 2.4           # a prong's width, the way it bends: six 0.4 mm lines
CATCH_X = 22.0          # from the shoulders to the foot of the barb: the prong's springy length
BARB = 2.0              # how far the barb stands out
HOLD = 30.0             # the barb's back face, degrees off square: holds, and still pulls apart by hand
LEAD = 30.0             # the barb's nose, degrees off the rule's axis
CREST = 1.0             # flat on top of the barb
SEATED = 0.6            # how far each prong is still bent in when home: the preload
FIT = 0.1               # each side, between the prongs' roots and the socket's mouth: locates the joint across
ROOM = 0.4              # round the barbs and past the tips, inside the socket
RELIEF = 1.0            # chamfer at each prong's root, so the bend does not start at a sharp corner
MATERIAL = ("PETG", 1.27)

# Derived.
HALF = PITCH / 2                                    # hole to joint, at both ends
X0 = -HALF                                          # the socket end's face
X1 = (HOLES - 1) * PITCH + HALF - TRIM              # the shoulders
SEG = HOLES * PITCH                                 # one segment's step along the rule
HOLD_DX = BARB * math.tan(math.radians(HOLD))       # the back face's run
LEAD_DX = BARB / math.tan(math.radians(LEAD))       # the nose's run
PRONG_L = CATCH_X + HOLD_DX + CREST + LEAD_DX       # shoulders to tips
MOUTH = PRONG_Y + FIT                               # the socket's mouth, half width
CHAMBER = PRONG_Y + BARB + ROOM                     # the socket behind the catches, half width
SLOPE = math.tan(math.radians(HOLD))                # the catch runs this far in x for each mm out in y
CATCH_A = CATCH_X + (MOUTH - (PRONG_Y - SEATED)) * SLOPE      # the catch's inner end, from the socket's face
CATCH_B = CATCH_X + (CHAMBER - (PRONG_Y - SEATED)) * SLOPE    # and its outer end
DEPTH = PRONG_L + ROOM                              # the socket's floor


def outline():
    """One segment in plan, counter-clockwise: the bar, the two prongs
    with the gap between them, and the socket in the other end."""
    gap = PRONG_Y - PRONG_H

    def prong(s):
        """Shoulder to tip to the gap, on the side s = +1 or -1, in the
        order that runs outward along the prong."""
        return [(X1, s * (PRONG_Y + RELIEF)), (X1 + RELIEF, s * PRONG_Y), (X1 + CATCH_X, s * PRONG_Y),
                (X1 + CATCH_X + HOLD_DX, s * (PRONG_Y + BARB)), (X1 + CATCH_X + HOLD_DX + CREST, s * (PRONG_Y + BARB)),
                (X1 + PRONG_L, s * PRONG_Y), (X1 + PRONG_L, s * gap), (X1 + RELIEF, s * gap), (X1, s * (gap - RELIEF))]

    def socket(s):
        """Mouth to floor on the side s."""
        return [(X0, s * (MOUTH + RELIEF + FIT)), (X0 + RELIEF + FIT, s * MOUTH), (X0 + CATCH_A, s * MOUTH),
                (X0 + CATCH_B, s * CHAMBER), (X0 + DEPTH, s * CHAMBER)]

    return ([(X0, -W / 2), (X1, -W / 2)] + prong(-1) + prong(1)[::-1]
            + [(X1, W / 2), (X0, W / 2)] + socket(1) + socket(-1)[::-1])


def area(pts):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))


def segment(p):
    s = p.sketch("top", 0.0, "outline")
    p.polygon(s, outline())
    f = p.extrude(s, T, op="new", name="segment, one outline")
    s = p.sketch("top", T, "holes")
    for n in range(HOLES):
        p.point(s, (n * PITCH, 0.0))
    p.hole(s, HOLE, countersink={"diameter": SINK, "angle": 90.0}, name=f"marking holes, {HOLE:g} at {PITCH:g}")
    s = p.sketch("top", T, "gauge holes")
    for n in range(HOLES):
        p.point(s, (n * PITCH + GAUGE_X, 0.0))
    p.hole(s, GAUGE, countersink={"diameter": GAUGE_SINK, "angle": 90.0}, name=f"gauge holes, {GAUGE:g}, {GAUGE_X:g} along")
    p.apply({"type": "rename_part", "source": f, "name": f"rule segment, {HOLES} holes at {PITCH:g}"},
            {"type": "set_part_material", "source": f, "material": {"name": MATERIAL[0], "density": MATERIAL[1]}})


def instance(name, x):
    return {"type": "add_instance", "studio": 1, "body": 0, "name": name, "fixed": True,
            "placement": {"position": {"x": x, "y": 0.0, "z": 0.0}, "rotation": {"x": 0.0, "y": 0.0, "z": 0.0}}}


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "mft_rule.okpart")
    if os.path.exists(path):
        os.remove(path)
    mcp = Mcp(path)
    mcp.call("create_document", {"name": "mft_rule"})
    mcp.call("apply", {"ops": [{"type": "rename_document", "name": "Snap-together MFT layout rule"},
                               {"type": "rename_tab", "tab": 1, "name": "segment"},
                               {"type": "add_assembly", "name": "snapped"}]})
    p = Part(mcp, 1, "segment")
    segment(p)
    r = p.report()
    bad = [f["name"] for f in r["features"] if f.get("error")]
    assert not bad, bad
    b = r["bodies"][0]
    lo, hi = b["bounds"]
    print(f"segment: x {lo['x']:.2f}..{hi['x']:.2f}, y {lo['y']:.1f}..{hi['y']:.1f}, z {lo['z']:.1f}..{hi['z']:.1f} mm, "
          f"{b['volume'] / 1000:.2f} cm3, {b['volume'] / 1000 * MATERIAL[1]:.0f} g")
    # Two segments at one segment's step. The barbs are drawn straight,
    # so each overlaps its catch by the preload: that sliver is the
    # only place the two bodies share.
    mcp.call("apply", {"ops": [instance("segment 1", 0.0), instance("segment 2", SEG)], "tab": 2})
    print(mcp.call("export", {"tab": 1, "format": "stl", "path": os.path.join(OUT, "segment.stl")}))
    shot = {"width": 1600, "height": 700}
    mcp.call("screenshot", {"tab": 1, "view": "top", **shot, "path": os.path.join(OUT, "segment_top.png")})
    mcp.call("screenshot", {"tab": 1, "view": "-0.5,-0.6,0.6", **shot, "path": os.path.join(OUT, "segment.png")})
    mcp.call("screenshot", {"tab": 2, "view": "top", **shot, "path": os.path.join(OUT, "snapped_top.png")})
    mcp.call("screenshot", {"tab": 2, "view": "-0.5,-0.6,0.6", **shot, "path": os.path.join(OUT, "snapped.png")})
    # The prong as a cantilever, for the README: PETG at 2000 MPa.
    inertia = T * PRONG_H ** 3 / 12
    reach = CATCH_X + HOLD_DX
    stiffness = 3 * 2000.0 * inertia / reach ** 3
    bend_in = PRONG_Y + BARB - MOUTH
    numbers = {
        "pitch": PITCH, "holes": HOLES, "hole": HOLE, "sink": SINK, "gauge": GAUGE, "gauge_x": GAUGE_X, "w": W, "t": T, "trim": TRIM,
        "x0": X0, "x1": X1, "segment": SEG, "prong_l": PRONG_L, "prong_y": PRONG_Y, "prong_h": PRONG_H, "barb": BARB,
        "mouth": MOUTH, "chamber": CHAMBER, "depth": DEPTH, "seated": SEATED, "fit": FIT, "hold": HOLD, "relief": RELIEF,
        "area": area(outline()),
        "snap": {"bend_entering": bend_in, "strain_entering": 1.5 * PRONG_H * bend_in / reach ** 2,
                 "stiffness_n_per_mm": stiffness, "preload_n_per_prong": stiffness * SEATED},
    }
    with open(os.path.join(OUT, "mft_rule.json"), "w") as f:
        json.dump(numbers, f, indent=1)
        f.write("\n")
    print(json.dumps(numbers["snap"]))
    mcp.close()


if __name__ == "__main__":
    main()
