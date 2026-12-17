"""The film's mechanism shots and stills, rendered in Blender from the
bodies `parts.py` exported: each body is one object with its origin
where it moves about (a link's upright pivot, the turntable's axis),
and a shot is a function of time that swings the links, slides the
carriage with them and turns the table. Cycles on the CPU.

    python examples/dome-router/video/scene.py list
    python examples/dome-router/video/scene.py <shot> [fps] [size] [samples]   # frames to out/frames/<shot>/
    python examples/dome-router/video/scene.py <shot> 0                         # one frame, the middle, as look.png

`python` is Blender's (bpy 5.3.1). A still shot writes still.png, which
make.py holds for the shot's length. A frame already on disk is not
rendered again.
"""
import json
import math
import os
import struct
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "out", "parts")
FRAMES = os.path.join(HERE, "out", "frames")
INFO = json.load(open(os.path.join(PARTS, "parts.json")))
N = INFO["numbers"]
AT = INFO["at"]
BEAT = 0.8

WOOD = {"base": "#9c6a3c", "back": "#94643a", "upright": "#a87444"}
COLOURS = {
    "printed": "#3d5a73", "clamp": "#2f4a62", "router": "#26282b", "ring": "#b9bcc0", "collet nut": "#8c8f93",
    "bit": "#d4d6d8", "bearing": "#9da2a6", "bolt": "#c9c3b0", "stop": "#c9c3b0", "platter": "#c25a2a",
    "shim": "#d9a441", "gauge": "#7a9c3a", "blank": "#d2b48c", "piece": "#5f8f63", "floor": "#55524d",
}


# -- meshes and materials -------------------------------------------------

def linear(colour):
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


_materials = {}


def material(key, colour, rough=0.5, metal=0.0, grain=False, ghost=False):
    if key in _materials:
        return _materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = linear(colour)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    if grain:
        # Plywood and blanks: stretched noise for grain, multiplied into the colour.
        coord = nodes.new("ShaderNodeTexCoord")
        mapping = nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1.0, 1.0, 14.0) if grain == "z" else (14.0, 1.0, 1.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 90.0
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Distortion"].default_value = 2.5
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.45
        mix.inputs["A"].default_value = linear(colour)
        links.new(coord.outputs["Object"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], mix.inputs["B"])
        links.new(mix.outputs["Result"], shader.inputs["Base Color"])
    if ghost:
        shader.inputs["Alpha"].default_value = 0.14
    _materials[key] = m
    return m


def stl(path):
    with open(path, "rb") as f:
        data = f.read()
    count = struct.unpack("<I", data[80:84])[0]
    raw = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=count, offset=84)
    return raw["v"].astype(float)


def mesh(name, tris, mat, origin=(0.0, 0.0, 0.0)):
    """An object from triangles in mm, its origin at `origin` (mm)."""
    tris = tris - np.array(origin)
    me = bpy.data.meshes.new(name)
    verts = (tris.reshape(-1, 3) / 1000.0).tolist()
    me.from_pydata(verts, [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))])
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = tuple(c / 1000.0 for c in origin)
    # Smooth what is curved, keep edges sharp: auto smooth by angle.
    for poly in me.polygons:
        poly.use_smooth = True
    try:
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
        ob.select_set(False)
    except Exception:
        for poly in me.polygons:
            poly.use_smooth = False
    return ob


def look_of(name, ghost):
    if name in ("base", "back") or name.startswith("upright"):
        key = name.split()[0]
        if ghost and name in ghost:
            return material("ghost " + name, WOOD[key], 0.3, ghost=True)
        return material(key, WOOD[key], 0.62, grain="z" if key != "base" else "x")
    if name.startswith(("link", "carriage plate", "bearing housing")):
        return material("printed", COLOURS["printed"], 0.45)
    if name == "clamp":
        return material("clamp", COLOURS["clamp"], 0.45)
    if name == "router":
        return material("router", COLOURS["router"], 0.55)
    if name == "collet nut":
        return material("collet nut", COLOURS["collet nut"], 0.3, metal=1.0)
    if name == "bit":
        return material("bit", COLOURS["bit"], 0.2, metal=1.0)
    if name.startswith("bearing"):
        return material("bearing", COLOURS["bearing"], 0.25, metal=1.0)
    if name.startswith(("bolt", "stop")):
        return material("bolt", COLOURS["bolt"], 0.35, metal=1.0)
    if name == "platter":
        return material("platter", COLOURS["platter"], 0.45)
    if name.startswith("shim"):
        return material("shim", COLOURS["shim"], 0.45)
    if name == "blank":
        return material("blank", COLOURS["blank"], 0.55, grain="x")
    if name == "piece":
        return material("piece", COLOURS["piece"], 0.45)
    return material("other", "#999999")


# -- the machine ----------------------------------------------------------

def pose(setup, theta):
    """As build.py's pose: the ball's centre and the upright's pivots at `theta`."""
    s = INFO["setups"][setup]
    c, reach, way, h, kz = s["centre"], s["reach"], s["way"], N["h"], N["kz"]
    u = (math.sin(math.radians(theta)), way * math.cos(math.radians(theta)))
    return {"ball": (reach * u[0], c + reach * u[1]), "u": u,
            "post_1": (-h / 2, c + kz), "post_2": (h / 2, c + kz)}


class Machine:
    """One set-up's bodies, each moving as its group does; `set(theta, turn)`."""

    def __init__(self, setup, ghost=(), hide=()):
        self.setup = setup
        s = INFO["setups"][setup]
        self.at = pose(setup, AT)
        self.obs = {}
        for name, grp in s["bodies"].items():
            if name in hide:
                continue
            tris = stl(os.path.join(PARTS, setup, name.replace(" ", "_") + ".stl"))
            origin = (0.0, 0.0, 0.0)
            if grp == "link":
                k = next(w for w in name.split() if w.isdigit())
                p = self.at[f"post_{k}"]
                origin = (p[0], 0.0, p[1])
            elif grp == "carriage":
                origin = (self.at["ball"][0], 0.0, self.at["ball"][1])
            self.obs[name] = (mesh(name, tris, look_of(name, ghost), origin), grp, origin)

    def gauge(self):
        """The set-up's setting block, off its print plate and dropped into the pocket, shims out."""
        tris = stl(os.path.join(PARTS, "gauges", f"gauge_{self.setup}.stl"))
        lo, hi = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
        tris = tris - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        name = f"gauge {self.setup}"
        self.obs[name] = (mesh(name, tris, material("gauge", COLOURS["gauge"], 0.45)), "table", (0.0, 0.0, 0.0))

    def set(self, theta, turn=0.0, lift=None, bit_up=0.0):
        now = pose(self.setup, theta)
        u0, u1 = self.at["u"], now["u"]
        beta = math.atan2(u1[0], u1[1]) - math.atan2(u0[0], u0[1])
        for name, (ob, grp, origin) in self.obs.items():
            if grp == "carriage":
                up = bit_up if name == "bit" else 0.0
                ob.location = (now["ball"][0] / 1000.0, 0.0, (now["ball"][1] + up) / 1000.0)
            elif grp == "link":
                ob.rotation_euler = (0.0, beta, 0.0)
            elif grp == "table":
                ob.rotation_euler = (0.0, 0.0, math.radians(turn))
                if lift:
                    ob.location = (0.0, 0.0, lift.get(name, 0.0) / 1000.0)


def room(target, distance, elevation, azimuth, lens=50.0, floor_z=-79.05):
    """Floor, sky, lights and a camera looking at `target` (mm) from
    `distance` (mm), `elevation` degrees up and `azimuth` degrees round from -y."""
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, 0.0, floor_z / 1000.0))
    bpy.context.object.data.materials.append(material("floor", COLOURS["floor"], 0.6))
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.74, 0.76, 0.79, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    scene.world = world
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -0.7
    aim = bpy.data.objects.new("aim", None)
    bpy.context.collection.objects.link(aim)
    lights = []
    for at, watts, width in (((0.55, -0.6, 0.8), 130.0, 0.8), ((-0.7, -0.3, 0.45), 30.0, 0.9), ((0.1, 0.7, 0.6), 45.0, 0.7)):
        light = bpy.data.lights.new("light", "AREA")
        light.energy, light.size = watts, width
        ob = bpy.data.objects.new("light", light)
        bpy.context.collection.objects.link(ob)
        ob.constraints.new("TRACK_TO").target = aim
        lights.append((ob, at))
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.lens = lens
    bpy.context.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = aim
    scene.camera = cam

    def place(az=None, dist=None, el=None, look=None, lens_=None):
        aim.location = tuple(c / 1000.0 for c in (target if look is None else look))
        a = math.radians((azimuth if az is None else az) - 90.0)
        e = math.radians(elevation if el is None else el)
        d = (distance if dist is None else dist) / 1000.0
        cam.location = (aim.location[0] + d * math.cos(e) * math.cos(a), aim.location[1] + d * math.cos(e) * math.sin(a), aim.location[2] + d * math.sin(e))
        if lens_:
            cam.data.lens = lens_
        for ob, at in lights:
            ob.location = (aim.location[0] + at[0], aim.location[1] + at[1], aim.location[2] + at[2])

    place()
    return place


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def swing(t, T, lo, hi):
    """From `lo` out to `hi` and back, eased, over T seconds."""
    u = t / T
    return lerp(lo, hi, ease(u * 2.0)) if u < 0.5 else lerp(hi, lo, ease(u * 2.0 - 1.0))


# -- the shots ------------------------------------------------------------
# Each: (setup, ghost, hide, still, camera, motion). `motion(t, T, m, place)` poses the machine at t seconds.

NEAR = ("upright right",)
TMIN, TMAX, STOP = N["theta_min"], N["theta_max"], N["stop"]


def s4(t, T, m, place):
    m.set(AT, turn=60.0 * t)
    place(az=lerp(40.0, 62.0, ease(t / T)))


def s5(t, T, m, place):
    m.set(swing(t, T, TMIN, TMAX))


def s7(t, T, m, place):
    m.set(swing(t, T, 0.0, TMAX), turn=90.0 * t)


def s14(t, T, m, place):
    u = t / T
    th = lerp(14.0, STOP, ease(u / 0.55)) if u < 0.75 else lerp(STOP, 14.0, ease((u - 0.75) / 0.25))
    m.set(th)


def s12(t, T, m, place):
    """Setting the bit: it comes down out of the collet onto the concave block's pad, is locked, and the links
    are rocked either way, the ball lifting off: upright is the bottom of its swing."""
    u = t / T
    up = lerp(10.0, 0.0, ease(u / 0.42))
    th = 0.0 if u < 0.58 else 7.0 * math.sin(2.0 * math.pi * (u - 0.58) / 0.42)
    m.set(th, bit_up=up)


def still(theta, turn=0.0, lift=None):
    return lambda t, T, m, place: m.set(theta, turn, lift)


SHOTS = {
    4: ("concave", (), (), False, dict(target=(0.0, 0.0, 60.0), distance=900.0, elevation=22.0, azimuth=40.0), s4),
    5: ("concave", NEAR, (), False, dict(target=(5.0, 0.0, 105.0), distance=820.0, elevation=6.0, azimuth=174.0), s5),
    7: ("concave", NEAR, (), False, dict(target=(10.0, 0.0, 22.0), distance=300.0, elevation=24.0, azimuth=150.0), s7),
    8: ("convex", NEAR, (), True, dict(target=(5.0, 0.0, 60.0), distance=600.0, elevation=14.0, azimuth=165.0), still(TMAX)),
    10: ("convex", (), ("router", "collet nut", "bit", "clamp"), True, dict(target=(0.0, 0.0, 4.0), distance=260.0, elevation=40.0, azimuth=60.0), still(-25.0, 20.0)),
    11: ("convex", (), tuple(n for n, g in INFO["setups"]["convex"]["bodies"].items() if g != "table" and n != "bearing housing"),
         True, dict(target=(0.0, 0.0, 22.0), distance=330.0, elevation=24.0, azimuth=60.0),
         still(AT, 20.0, {"shim 1": 14.0, "shim 2": 30.0, "blank": 48.0, "piece": 48.0})),
    12: ("concave", NEAR, ("shim 1", "shim 2", "blank", "piece"), False, dict(target=(0.0, 0.0, 14.0), distance=240.0, elevation=16.0, azimuth=150.0), s12),
    13: ("convex", NEAR, ("shim 1", "shim 2", "blank", "piece"), True, dict(target=(0.0, 0.0, 14.0), distance=240.0, elevation=18.0, azimuth=105.0), still(0.0)),
    14: ("concave", NEAR, (), False, dict(target=(0.0, 0.0, 135.0), distance=520.0, elevation=8.0, azimuth=174.0), s14),
    15: ("convex", NEAR, (), True, dict(target=(22.0, 0.0, 12.0), distance=300.0, elevation=24.0, azimuth=128.0), still(18.0)),
    16: ("concave", (), (), True, dict(target=(0.0, 0.0, 60.0), distance=860.0, elevation=26.0, azimuth=55.0, lens=45.0), still(TMAX, 30.0)),
}


GAUGED = (12, 13)


def seconds(shot):
    d = json.load(open(os.path.join(HERE, "out", "narration.json")))["seconds"]
    return d[str(shot)] + BEAT


def render(shot, fps=12, size=1280, samples=16):
    setup, ghost, hide, is_still, cam, motion = SHOTS[shot]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = size, size * 9 // 16
    scene.render.film_transparent = False
    m = Machine(setup, ghost, hide)
    if shot in GAUGED:
        m.gauge()
    place = room(**cam)
    T = seconds(shot)
    folder = os.path.join(FRAMES, f"{shot:02d}")
    os.makedirs(folder, exist_ok=True)
    if fps == 0 or is_still:
        motion(T / 2.0, T, m, place)
        scene.render.filepath = os.path.join(folder, "still.png" if is_still and fps != 0 else "look.png")
        bpy.ops.render.render(write_still=True)
        print(scene.render.filepath)
        return
    n = int(math.ceil(T * fps))
    for i in range(n):
        path = os.path.join(folder, f"{i:05d}.png")
        if os.path.exists(path):
            continue
        t0 = time.time()
        motion(i / fps, T, m, place)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"shot {shot} frame {i + 1}/{n} {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "list":
        for k, v in SHOTS.items():
            print(k, v[0], "still" if v[3] else "moving")
    else:
        args = [int(a) for a in sys.argv[1:]]
        render(*args)
