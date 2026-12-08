"""The solve as a rendered movie: the lid on a box, in wood, in Blender.

    pip install bpy            # Blender as a Python module (5.3 here)
    python3 examples/lid-sizes/mesh.py     # writes out/mesh_scene.json
    python3 examples/lid-sizes/movie.py --frames /some/scratch/dir

It stages what `mesh.py` worked out, state for state, and adds what
the owner asked for on 2026-12-06 and -08:

- the floor as diagonal planks laid like flooring, with staggered
  butt joints that are all decoys; one whole plank, frame to frame, is
  a wood spring: glued at one end, free at the other, and pressed
  down it lets the second tile slide ("indirectly": no link is
  modelled);
- the box's four sides, each of four planks 8 mm wide, in the frame's
  wood (four in the floor's wood at first; the owner
  changed both on seeing the movie);
- the top sliding once the tiles have meshed, and a drawer coming out
  of a side, with the third tile lying in it.

What is real and what is staging. The field, the two tiles, their
posts and every angle and push are `mesh.py`'s. The plank's width and
place, which three tiles are out, the box's height, its walls, the
drawer and the slide are this script's, to make a picture: none of it
is designed, and there is no mechanism under the floor. The frame's
edges and the tiles' are eased with one bevel each, not the print's
exact chamfers. Nothing presses the plank and nothing turns the
tiles: there is no hand.

Writes out/solve.mp4, out/solve.png (one frame) and out/solve.json.
`--still N` renders frame N only and makes it out/solve.png.
"""

import json
import math
import os
import subprocess
import sys
import time

import bpy  # before bmesh and mathutils, which it brings with it
import bmesh  # noqa: I001
import numpy as np
from matplotlib.path import Path
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from build import BEZEL, FIELD, FLOOR, GAP, INSET, STICK, THICKNESS, frame  # noqa: E402

OUT = os.path.join(HERE, "out")
K = 0.01                                        # Blender units to a millimetre: one unit is 10 cm
PLANK = 12.0                                    # every plank's width: the floor's and the sides' (the width at which most lids qualified, docs/HANDOFF.md)
KERF = 0.3                                      # the joint between planks, real or decoy: one blade's width
CLEAR = 3.0                                     # from the end of the sliding post's slot to the spring plank's near edge
FREE = 0.6                                      # how much of the spring plank's length is free to bend
PRESS = 1.5                                     # how far its tip goes down, mm: a 1/16 in subfloor allows 1.59
LAYER = FLOOR / 2                               # the floor's two layers: planks over a subfloor
ROWS = 4                                        # planks to a side of the box: the owner's "sides of 4 of the same planks", then three, then "Add a 4th plank and have the drawer use two of them" (2026-12-08)
SIDE_PLANK = 8.0                                # the sides' planks: "about 2/3 of the current width", which was the floor's 12 mm (the owner, 2026-12-08)
DRAWER = (1, 2)                                 # which of them, from the top, are the drawer's front: the middle two
WALL = BEZEL                                    # the sides' thickness, as the frame's
SLIDE, PULL = 6.0, 34.0                         # how far the top slides and the drawer comes out: staging
FPS, SIZE, SAMPLES = 20, (960, 540), 28        # about 10 s a frame on four cores; 1280 x 720 at 64 samples is 38
TONES = {"maple": ((0.78, 0.60, 0.38), (0.58, 0.40, 0.22)), "cherry": ((0.52, 0.27, 0.13), (0.33, 0.15, 0.07)),
         "walnut": ((0.22, 0.12, 0.065), (0.10, 0.05, 0.028)), "oak": ((0.60, 0.44, 0.25), (0.40, 0.27, 0.14)),
         "frame": ((0.30, 0.17, 0.09), (0.15, 0.08, 0.04))}


def rot(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.asarray(pts, float) @ np.array([[c, s], [-s, c]])


def area(o):
    o = np.asarray(o, float)
    return float(np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) / 2)


def clip(poly, lo, hi):
    """A convex polygon cut down to the square lo..hi."""
    for axis, bound, keep in ((0, lo, 1), (0, hi, -1), (1, lo, 1), (1, hi, -1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            ia, ib = (a[axis] - bound) * keep >= 0, (b[axis] - bound) * keep >= 0
            if ia:
                out.append(a)
            if ia != ib:
                t = (bound - a[axis]) / (b[axis] - a[axis])
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def wood(name, light, dark, scale=1.0):
    """A procedural wood: streaks along the object's own x, a broader figure under them, fine pores as bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    co, info = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeObjectInfo")
    shift = n.new("ShaderNodeVectorMath")
    shift.operation = "SCALE"
    shift.inputs[0].default_value = (37.0, 11.0, 5.0)
    link.new(info.outputs["Random"], shift.inputs["Scale"])
    add = n.new("ShaderNodeVectorMath")
    link.new(co.outputs["Object"], add.inputs[0])
    link.new(shift.outputs[0], add.inputs[1])

    def noise(sx, syz, detail):
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (sx * scale, syz * scale, syz * scale)
        link.new(add.outputs[0], mp.inputs["Vector"])
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = 1.0
        t.inputs["Detail"].default_value = detail
        t.inputs["Roughness"].default_value = 0.62
        link.new(mp.outputs[0], t.inputs["Vector"])
        return t
    fine, broad, pores = noise(7.0, 110.0, 7.0), noise(1.6, 16.0, 3.0), noise(40.0, 900.0, 2.0)
    mix = n.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.55
    link.new(fine.outputs["Fac"], mix.inputs[0])
    half = n.new("ShaderNodeMath")
    half.operation = "MULTIPLY"
    half.inputs[1].default_value = 0.45
    link.new(broad.outputs["Fac"], half.inputs[0])
    link.new(half.outputs[0], mix.inputs[2])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.32, (*dark, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.68, (*light, 1)
    link.new(mix.outputs[0], ramp.inputs["Fac"])
    # Each piece a little lighter or darker than the next of its kind.
    hsv = n.new("ShaderNodeHueSaturation")
    val = n.new("ShaderNodeMapRange")
    val.inputs["To Min"].default_value, val.inputs["To Max"].default_value = 0.86, 1.12
    link.new(info.outputs["Random"], val.inputs["Value"])
    link.new(val.outputs[0], hsv.inputs["Value"])
    link.new(ramp.outputs["Color"], hsv.inputs["Color"])
    link.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.002
    both = n.new("ShaderNodeMath")
    both.operation = "ADD"
    link.new(pores.outputs["Fac"], both.inputs[0])
    link.new(fine.outputs["Fac"], both.inputs[1])
    link.new(both.outputs[0], bump.inputs["Height"])
    link.new(bump.outputs[0], bsdf.inputs["Normal"])
    rough = n.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = 0.34, 0.52
    link.new(fine.outputs["Fac"], rough.inputs["Value"])
    link.new(rough.outputs[0], bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = 0.12
    bsdf.inputs["Coat Roughness"].default_value = 0.25
    return m


def plain(name, colour, roughness=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = roughness
    return m


def prism(name, pts, z0, z1, mat, turn=0.0, origin=None, bevel=0.0, smooth=False, parent=None):
    """`pts` (mm, plan) from z0 to z1 as an object whose own x lies at `turn` degrees: the grain's way."""
    pts = np.asarray(pts, float)
    keep = [0] + [i for i in range(1, len(pts)) if np.linalg.norm(pts[i] - pts[i - 1]) > 1e-4]
    pts = pts[keep]
    if np.linalg.norm(pts[0] - pts[-1]) < 1e-4:
        pts = pts[:-1]
    if area(pts) < 0:
        pts = pts[::-1]
    origin = pts.mean(axis=0) if origin is None else np.asarray(origin, float)
    local = rot(pts - origin, -turn)
    bm = bmesh.new()
    lower = [bm.verts.new((x * K, y * K, z0 * K)) for x, y in local]
    upper = [bm.verts.new((x * K, y * K, z1 * K)) for x, y in local]
    bm.faces.new(upper)
    bm.faces.new(lower[::-1])
    n = len(local)
    for i in range(n):
        f = bm.faces.new((lower[i], lower[(i + 1) % n], upper[(i + 1) % n], upper[i]))
        f.smooth = smooth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (origin[0] * K, origin[1] * K, 0.0)
    ob.rotation_euler = (0.0, 0.0, math.radians(turn))
    ob.data.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    if bevel:
        b = ob.modifiers.new("ease", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel * K, 2, "ANGLE", math.radians(50)
        b.harden_normals = False
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.parent = parent
    return e


def adopt(child, parent):
    """Parent with the child left where it is."""
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def main():
    args = sys.argv[1:]
    opt = lambda flag, default=None: args[args.index(flag) + 1] if flag in args else default
    frames_dir = opt("--frames", os.path.join(OUT, "solve_frames"))
    still = opt("--still")
    samples = int(opt("--samples", SAMPLES))
    size = tuple(int(v) for v in opt("--size", f"{SIZE[0]}x{SIZE[1]}").split("x"))
    os.makedirs(frames_dir, exist_ok=True)
    sc = json.load(open(os.path.join(OUT, "mesh_scene.json")))
    tile = np.array(sc["tile"])
    at_a, at_b, turn = np.array(sc["at_a"]), np.array(sc["at_b"]), sc["turn"]
    a, b, u = np.array(sc["a"]), np.array(sc["b"]), np.array(sc["u"])
    along = rot(u[None], turn)[0]
    end = at_b + along * sc["travel"]
    w0, w1 = -GAP, FIELD + GAP                  # the frame's window, which the floor fills
    lo, hi = w0 - BEZEL, w1 + BEZEL             # the lid, and the box under it
    top = THICKNESS
    under = top - STICK                         # the frame's underside, and the box's top edge

    # The floor's planks: across them t, measured up the diagonal from
    # the lower right corner; along them s.
    r2 = math.sqrt(2)
    t_of = lambda p: ((w1 - p[..., 0]) + (p[..., 1] - w0)) / r2
    s_of = lambda p: ((p[..., 0] - w0) + (p[..., 1] - w0)) / r2
    xy = lambda t, s: (w0 + (s - t) / r2 + (w1 - w0) / 2, w0 + (s + t) / r2 - (w1 - w0) / 2)
    assert abs(t_of(np.array(xy(7.0, 30.0))) - 7.0) < 1e-9 and abs(s_of(np.array(xy(7.0, 30.0))) - 30.0) < 1e-9
    t_hi = float(t_of(end)) - CLEAR             # the spring plank's edge nearer the slot
    t_lo = t_hi - PLANK
    strip = lambda ta, tb, sa, sb: clip([xy(ta, sa), xy(ta, sb), xy(tb, sb), xy(tb, sa)], w0, w1)
    whole = strip(t_lo + KERF / 2, t_hi - KERF / 2, -200, 200)
    s_all = s_of(np.array(whole))
    s_min, s_max = float(s_all.min()), float(s_all.max())

    # Which three tiles are out: of those at least 60 % of a tile and
    # not under a post or the slot, the three with the most over the
    # spring plank.
    h = 0.25
    g = np.arange(h / 2, FIELD, h)
    X, Y = np.meshgrid(g, g)
    P = np.c_[X.ravel(), Y.ravel()]
    T, S = t_of(P), s_of(P)
    band = (T > t_lo) & (T <= t_hi)
    full = abs(area(tile))
    pieces = []
    for f in sc["field"]:
        o = np.array(f["outline"])
        m = Path(o).contains_points(P)
        posts = Path(o).contains_points(np.array([at_a, at_b, end]), radius=sc["post_d"]).any()
        pieces.append({"tile": f["tile"], "outline": o, "mask": m, "area": abs(area(o)), "posts": bool(posts)})
    can = [q for q in pieces if q["area"] >= 0.6 * full and not q["posts"]]
    out = sorted(can, key=lambda q: -(q["mask"] & band).sum())[:3]
    bare = np.zeros(len(P), bool)
    for q in out:
        q["out"] = True
        bare |= q["mask"]
    # The plank is glued at the end with less bare floor over it and free at the other.
    mid = (s_min + s_max) / 2
    tip_up = (bare & band & (S > mid)).sum() >= (bare & band & (S <= mid)).sum()
    length = s_max - s_min
    s_root = s_max - FREE * length if tip_up else s_min + FREE * length
    free = band & ((S > s_root) if tip_up else (S < s_root))
    for q in pieces:
        q["rides"] = not q.get("out") and q["mask"].sum() > 0 and (q["mask"] & free).sum() > 0.95 * q["mask"].sum()

    # The scene.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.scale_length = 0.1
    mats = {k: wood(k, *v) for k, v in TONES.items()}
    lid = empty("lid")
    # Planks, each band cut at staggered butt joints; the spring plank is whole.
    planks, joints = 0, 0
    k_lo = int(math.floor((0 - t_lo) / PLANK)) - 1
    for k in range(k_lo, int((w1 - w0) * r2 / PLANK) + 2):
        ta, tb = t_lo + k * PLANK, t_lo + (k + 1) * PLANK
        if k == 0:
            continue
        cuts = [-200.0] + [c for c in np.arange(-60 + (k * 17) % 45, 200, 45.0)] + [200.0]
        for sa, sb in zip(cuts, cuts[1:]):
            o = strip(ta + KERF / 2, tb - KERF / 2, sa + KERF / 2, sb - KERF / 2)
            if len(o) > 2 and abs(area(o)) > 1.0:
                prism(f"plank {k}", o, -LAYER, 0.0, mats["oak"], turn=45.0, bevel=0.12, parent=lid)
                planks += 1
                joints += 1
    fixed = strip(t_lo + KERF / 2, t_hi - KERF / 2, *((-200, s_root) if tip_up else (s_root, 200)))
    loose = strip(t_lo + KERF / 2, t_hi - KERF / 2, *((s_root, 200) if tip_up else (-200, s_root)))
    prism("spring plank, glued end", fixed, -LAYER, 0.0, mats["oak"], turn=45.0, bevel=0.12, parent=lid)
    root = np.array(xy((t_lo + t_hi) / 2, s_root))
    flap = prism("spring plank, free end", loose, -LAYER, 0.0, mats["oak"], turn=45.0, origin=root, bevel=0.12, parent=lid)
    flap.rotation_mode = "XYZ"
    free_len = FREE * length
    dip = math.asin(PRESS / free_len) * (1 if tip_up else -1)      # about the plank's own y, tip down
    prism("subfloor", [(w0, w0), (w1, w0), (w1, w1), (w0, w1)], -FLOOR, -LAYER - 0.02, mats["oak"], parent=lid)
    for name, pts, _ in frame():
        pts = np.array(pts)
        long_x = np.ptp(pts[:, 0]) > np.ptp(pts[:, 1])
        prism(name, pts, under, top, mats["frame"], turn=0.0 if long_x else 90.0, bevel=0.7, parent=lid)
    # The field, in three woods with no two alike side by side where it can be helped.
    thin = [q["outline"][::3] for q in pieces]
    near = [[j for j in range(len(pieces)) if j != i and np.min(np.linalg.norm(thin[i][:, None] - thin[j][None], axis=2)) < 1.5] for i in range(len(pieces))]
    shade = {}
    for i in sorted(range(len(pieces)), key=lambda i: -len(near[i])):
        used = [shade[j] for j in near[i] if j in shade]
        shade[i] = min(range(3), key=lambda c: (used.count(c), (i + c) % 3))
    names = ("maple", "cherry", "walnut")
    for i, q in enumerate(pieces):
        if q.get("out"):
            continue
        ob = prism(f"tile {q['tile']}", q["outline"], 0.0, top, mats[names[shade[i]]], turn=(q["tile"] * 7 % 12) * 30.0, bevel=0.6, smooth=True, parent=lid)
        if q["rides"]:
            adopt(ob, flap)
    # The two on top, each about its post.
    A = prism("first tile", tile - a, top + 0.03, 2 * top, mats["cherry"], origin=(0, 0), bevel=0.6, smooth=True, parent=lid)
    B = prism("second tile", rot(tile, sc["dt"]) + np.array(sc["rel"]) - b, top + 0.03, 2 * top, mats["maple"], origin=(0, 0), bevel=0.6, smooth=True, parent=lid)
    ring = [(sc["post_d"] / 2 * math.cos(v), sc["post_d"] / 2 * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    for ob in (A, B):
        post = prism("post", ring, top, 2 * top + 0.15, mats["walnut"], origin=(0, 0), bevel=0.1, smooth=True)
        post.parent = ob
    # Something to press the plank with: a round-ended stick, since there is no hand.
    far = bare & free & (np.abs(S - s_root) > 0.55 * free_len)
    spot = P[far if far.any() else (bare & free)].mean(axis=0)
    reach_in = abs(float(s_of(spot)) - s_root) / free_len
    disc = [(3.2 * math.cos(v), 3.2 * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    stick = prism("stick", disc, 0.0, 110.0, mats["maple"], origin=(0, 0), bevel=2.4, smooth=True, parent=lid)
    stick.rotation_euler = (math.radians(16.0), math.radians(20.0), 0.0)
    # The box: four sides of four planks each, a bottom, and a drawer in the right-hand side.
    body, drawer = empty("box"), empty("drawer")
    row_z = lambda r: (under - (r + 1) * SIDE_PLANK + KERF / 2, under - r * SIDE_PLANK - KERF / 2)
    sides = {"front": ((lo, lo), (hi, lo + WALL), 0.0), "back": ((lo, hi - WALL), (hi, hi), 0.0),
             "left": ((lo, lo + WALL), (lo + WALL, hi - WALL), 90.0), "right": ((hi - WALL, lo + WALL), (hi, hi - WALL), 90.0)}
    for si, (name, (p0, p1, way)) in enumerate(sides.items()):
        for r in range(ROWS):
            cut = (0.36, 0.63, 0.44, 0.7)[(r + si) % 4]
            for fa, fb in ((0.0, cut), (cut, 1.0)):
                if way == 0.0:
                    xa, xb = p0[0] + (p1[0] - p0[0]) * fa, p0[0] + (p1[0] - p0[0]) * fb
                    o = [(xa + (KERF / 2 if fa else 0), p0[1]), (xb - (KERF / 2 if fb < 1 else 0), p0[1]), (xb - (KERF / 2 if fb < 1 else 0), p1[1]), (xa + (KERF / 2 if fa else 0), p1[1])]
                else:
                    ya, yb = p0[1] + (p1[1] - p0[1]) * fa, p0[1] + (p1[1] - p0[1]) * fb
                    o = [(p0[0], ya + (KERF / 2 if fa else 0)), (p1[0], ya + (KERF / 2 if fa else 0)), (p1[0], yb - (KERF / 2 if fb < 1 else 0)), (p0[0], yb - (KERF / 2 if fb < 1 else 0))]
                front = name == "right" and r in DRAWER
                prism(f"{name} {r}", o, *row_z(r), mats["frame"], turn=way, bevel=0.3, parent=drawer if front else body)
    floor_z = under - ROWS * SIDE_PLANK
    prism("bottom", [(lo + 1, lo + 1), (hi - 1, lo + 1), (hi - 1, hi - 1), (lo + 1, hi - 1)], floor_z, floor_z + 3.0, mats["oak"], parent=body)
    dark = plain("inside", (0.03, 0.02, 0.015))
    felt = plain("felt", (0.03, 0.10, 0.06), 1.0)
    # The drawer's tray behind its front, and the third tile in it.
    z0, z1 = row_z(DRAWER[-1])[0], row_z(DRAWER[0])[1]
    y0, y1, x1 = lo + WALL + 0.6, hi - WALL - 0.6, hi - WALL
    x0 = x1 - 62.0
    prism("tray bottom", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0 + 0.5, z0 + 2.0, mats["maple"], parent=drawer)
    prism("tray felt", [(x0 + 2.5, y0 + 2.5), (x1, y0 + 2.5), (x1, y1 - 2.5), (x0 + 2.5, y1 - 2.5)], z0 + 2.0, z0 + 2.3, felt, parent=drawer)
    for nm, o in (("tray side a", [(x0, y0), (x1, y0), (x1, y0 + 2.5), (x0, y0 + 2.5)]), ("tray side b", [(x0, y1 - 2.5), (x1, y1 - 2.5), (x1, y1), (x0, y1)]),
                  ("tray back", [(x0, y0), (x0 + 2.5, y0), (x0 + 2.5, y1), (x0, y1)])):
        prism(nm, o, z0 + 0.5, z1 - 1.5, mats["maple"], turn=0.0 if "side" in nm else 90.0, bevel=0.3, parent=drawer)
    third = rot(tile - a, 200.0) + np.array([x1 - 24.0, (y0 + y1) / 2])
    prism("third tile", third, z0 + 2.3, z0 + 2.3 + top, mats["walnut"], turn=20.0, bevel=0.6, smooth=True, parent=drawer)
    prism("dark inside", [(lo + WALL, lo + WALL), (x0 - 1, lo + WALL), (x0 - 1, hi - WALL), (lo + WALL, hi - WALL)], floor_z + 3, under - FLOOR, dark, parent=body)
    # The table, the light and the camera.
    table = prism("table", [(-900, -900), (900, -900), (900, 900), (-900, 900)], floor_z - 5.0, floor_z, plain("table", (0.075, 0.08, 0.09), 0.62))
    tn = table.data.materials[0].node_tree
    tx, bp = tn.nodes.new("ShaderNodeTexNoise"), tn.nodes.new("ShaderNodeBump")
    tx.inputs["Scale"].default_value, bp.inputs["Strength"].default_value = 260.0, 0.08
    tn.links.new(tx.outputs["Fac"], bp.inputs["Height"])
    tn.links.new(bp.outputs[0], tn.nodes["Principled BSDF"].inputs["Normal"])
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.6, 0.7, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
    scene.world = world
    centre = Vector(((lo + hi) / 2 * K, (lo + hi) / 2 * K, (under - 14) * K))

    def lamp(name, at, power, size, colour=(1, 1, 1)):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.size, d.color = power, size, colour
        ob = bpy.data.objects.new(name, d)
        ob.location = centre + Vector(at)
        ob.rotation_euler = (centre - ob.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(ob)
    lamp("key", (-2.6, -1.6, 3.4), 230.0, 2.4, (1.0, 0.96, 0.9))
    lamp("fill", (3.2, -2.4, 1.6), 60.0, 3.0, (0.9, 0.95, 1.0))
    lamp("rim", (1.0, 3.6, 2.2), 120.0, 1.6)
    cam_d = bpy.data.cameras.new("camera")
    cam_d.lens, cam_d.clip_start, cam_d.clip_end = 70.0, 0.05, 100.0
    cam = bpy.data.objects.new("camera", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam_d.dof.use_dof, cam_d.dof.aperture_fstop = True, 16.0
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples, scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold = samples, True, 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces, scene.cycles.diffuse_bounces, scene.cycles.glossy_bounces = 5, 3, 3
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = size[0], size[1], 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    scene.render.threads_mode = "AUTO"

    # The solve, frame by frame: (first tile's degrees, second's, mm slid, plank down 0..1, top slid 0..1, drawer 0..1, caption).
    st = np.array(sc["states"])
    st[:, 0], st[:, 1] = np.degrees(np.unwrap(np.radians(st[:, 0]))), np.degrees(np.unwrap(np.radians(st[:, 1])))
    notes = sc["notes"]
    first = lambda text: next(i for i, n in enumerate(notes) if text in n)
    i_not, i_press, i_in, i_meshed = first("not quite"), first("Press the bare floor"), first("Floor held down"), first("Meshed")
    shots = []

    def run(rows, per, note, down=0.0):
        """Through the states `rows`, `per` seconds each."""
        count = max(1, int(round(len(rows) * per * FPS)))
        for f in range(count):
            x = f / count * (len(rows) - 1)
            i = int(x)
            q = rows[i] + (rows[min(i + 1, len(rows) - 1)] - rows[i]) * (x - i)
            shots.append((q[0], q[1], q[2], down, 0.0, 0.0, note(int(round(x))) if callable(note) else note))

    def hold(seconds, note, down=(0.0, 0.0), slid=(0.0, 0.0), pulled=(0.0, 0.0), nudge=0.0):
        q = shots[-1]
        count = int(seconds * FPS)
        for f in range(count):
            t = (f + 1) / count
            # A nudge further in and back, twice: the lobes meet.
            w = nudge * abs(math.sin(2 * math.pi * t)) if nudge else 0.0
            sa, sb = -np.sign(sc["almost"][0]) * w, -np.sign(sc["almost"][1]) * w
            shots.append((q[0] + sa, q[1] + sb, q[2], down[0] + (down[1] - down[0]) * ease(t), slid[0] + (slid[1] - slid[0]) * ease(t), pulled[0] + (pulled[1] - pulled[0]) * ease(t), note))
        shots[-1] = (q[0], q[1], q[2], down[1], slid[1], pulled[1], note)
    run(st[:i_not], 0.042, lambda i: notes[i])
    hold(2.2, "...but not quite: they touch, a little short of meshing", nudge=1.5)
    hold(1.3, "Press the one loose plank of the floor: it is a wood spring", down=(0.0, 1.0))
    hold(0.9, "Press the one loose plank of the floor: it is a wood spring", down=(1.0, 1.0))
    run(st[i_in:i_meshed], 0.075, f"Plank held down: the second tile slides {st[i_in:i_meshed, 2].max():.1f} mm away, and there is room to turn in", down=1.0)
    hold(1.1, "Meshed, and the plank let go: nothing slides, nothing turns", down=(1.0, 0.0))
    hold(1.2, "Meshed, and the plank let go: nothing slides, nothing turns")
    hold(1.4, "Now the top slides a little", slid=(0.0, 1.0))
    hold(0.4, "Now the top slides a little", slid=(1.0, 1.0))
    hold(2.0, "...and a drawer comes out of the side, with the missing piece", slid=(1.0, 1.0), pulled=(0.0, 1.0))
    hold(2.4, "...and a drawer comes out of the side, with the missing piece", slid=(1.0, 1.0), pulled=(1.0, 1.0))
    total = len(shots)

    def pose(f):
        ta, tb, sp, down, slid, pulled, _ = shots[f]
        A.location = (at_a[0] * K, at_a[1] * K, 0.0)
        A.rotation_euler = (0, 0, math.radians(ta + turn))
        p = at_b + along * sp
        B.location = (p[0] * K, p[1] * K, 0.0)
        B.rotation_euler = (0, 0, math.radians(tb + turn))
        # The stick comes down first, then the plank goes with it.
        touch, pressed = ease(min(1.0, down / 0.6)), ease(max(0.0, (down - 0.6) / 0.4))
        flap.rotation_euler = (0.0, dip * pressed, math.radians(45.0))
        stick.hide_render = down <= 0.0
        stick.location = (spot[0] * K, spot[1] * K, (-PRESS * pressed * reach_in + 90.0 * (1.0 - touch)) * K)
        lid.location = (-SLIDE * slid * K, 0.0, 0.0)
        drawer.location = (PULL * pulled * K, 0.0, 0.0)
        # The camera comes round toward the drawer's side as the solve goes on.
        t = f / max(1, total - 1)
        late = ease((t - 0.72) / 0.2)
        az = math.radians(-58.0 + 14.0 * t + 30.0 * late)
        el = math.radians(38.0 - 16.0 * late)     # the owner, 2026-12-08: 20 degrees lower than the first render to show the sides, then the opening view higher again; the end stays low
        d = 4.5 + 0.5 * late
        cam.location = centre + Vector((d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), d * math.sin(el)))
        aim = centre + Vector((0.16 * late, 0.0, -0.1 - 0.08 * late))
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam_d.dof.focus_distance = (aim - cam.location).length

    font = ImageFont.truetype(os.path.join(os.path.dirname(__import__("matplotlib").__file__), "mpl-data", "fonts", "ttf", "DejaVuSans.ttf"), max(14, size[1] // 28))

    def render(f):
        raw = os.path.join(frames_dir, f"raw_{f:04d}.png")
        if not os.path.exists(raw):
            pose(f)
            scene.render.filepath = raw
            bpy.ops.render.render(write_still=True)
        im = Image.open(raw).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        text = shots[f][6]
        w = d.textlength(text, font=font)
        y = size[1] - int(size[1] * 0.085)
        d.rectangle([0, y - 10, size[0], size[1]], fill=(0, 0, 0, 120))
        d.text(((size[0] - w) / 2, y), text, font=font, fill=(245, 240, 230, 255))
        path = os.path.join(frames_dir, f"f_{f:04d}.png")
        im.save(path)
        return path

    numbers = {"plank": PLANK, "kerf": KERF, "band": [t_lo, t_hi], "plank_long": length, "free": free_len, "press": PRESS, "tip": "upper right" if tip_up else "lower left",
               "floor_planks": planks + 2, "out": [q["tile"] for q in out], "bare_of_free": float((bare & free).sum() / max(1, free.sum())),
               "riding": [q["tile"] for q in pieces if q["rides"]], "pressed_at": [float(v) for v in spot], "rows": ROWS, "side_plank": SIDE_PLANK, "box_tall": ROWS * SIDE_PLANK, "wall": WALL, "drawer_rows": list(DRAWER), "seconds": total / FPS, "slide": SLIDE, "pull": PULL,
               "frames": total, "fps": FPS, "size": list(size), "samples": samples, "blender": bpy.app.version_string}
    with open(os.path.join(OUT, "solve.json"), "w") as fh:
        json.dump(numbers, fh, indent=1)
    if still is not None:
        # One frame or a few, to look at; the last asked for becomes out/solve.png.
        for f in (int(v) for v in still.split(",")):
            path = render(min(f, total - 1))
            print("still", path, flush=True)
        Image.open(path).save(os.path.join(OUT, "solve.png"))
        return
    began = time.time()
    for f in range(total):
        render(f)
        print(f"frame {f + 1}/{total}, {time.time() - began:.0f} s", flush=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-movflags", "+faststart", os.path.join(OUT, "solve.mp4")], check=True)
    Image.open(os.path.join(frames_dir, f"f_{total - 1:04d}.png")).save(os.path.join(OUT, "solve.png"))


if __name__ == "__main__":
    main()
