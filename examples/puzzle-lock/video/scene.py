"""The film's mechanism shots, rendered in Blender from the parts the
kernel exported (`parts.py`): each part is one object, placed with its
origin on its own axis, and a shot is a function of time that turns the
worms and slides the racks. Cycles on the CPU.

    python3 examples/puzzle-lock/video/scene.py list
    python3 examples/puzzle-lock/video/scene.py <shot> [fps] [size] [samples]    # frames to out/frames/<shot>/
    python3 examples/puzzle-lock/video/scene.py <shot> 0                          # one frame, the middle, for a look

A frame that is already there is not rendered again, so a run that is
stopped can be started again.
"""
import importlib.util
import json
import math
import os
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location("patches_render", os.path.join(EXAMPLES, "puzzle-ball-patches", "render.py"))
pr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pr)

PARTS = os.path.join(HERE, "out", "parts")
LOOK = tuple(float(v) for v in os.environ["LOOK"].split(",")) if os.environ.get("LOOK") else None   # az,el,dist: another camera for a look frame
FRAMES = os.path.join(HERE, "out", "frames")
INFO = json.load(open(os.path.join(PARTS, "parts.json")))
TWO, SHARED = INFO["two"], INFO["shared"]
BEAT = 0.8                  # seconds of picture after the words

COLOURS = {"base": "#2e3033", "bolt": "#a8793f", "rack": "#a8793f", "worm": "#3f6478", "worm_S": "#b84a22", "keeper": "#6f757c", "arrow": "#c8321a", "table": "#5a5650",
           "gear": "#7d8a55", "plunger": "#b84a22"}


def part(stem, origin=(0.0, 0.0, 0.0), colour=None):
    """One exported part as an object whose origin is `origin` (mm)."""
    tris = pr.stl(os.path.join(PARTS, stem + ".stl")) - np.array(origin)
    key = colour or stem.split("_", 1)[1].split("_")[0]
    ob = pr.mesh(stem, tris, [pr.material(stem, COLOURS.get(key, "#999999"), rough=0.45)], np.zeros(len(tris)))
    ob.location = tuple(c / 1000.0 for c in origin)
    for poly in ob.data.polygons:
        poly.use_smooth = False
    return ob


def arrow(name, length, radius):
    """An arrow along +x from the origin: a shaft and a head."""
    length, radius = length / 1000.0, radius / 1000.0
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=length * 0.65, location=(length * 0.325, 0, 0), rotation=(0, math.pi / 2, 0))
    shaft = bpy.context.object
    bpy.ops.mesh.primitive_cone_add(radius1=radius * 2.2, depth=length * 0.35, location=(length * 0.825, 0, 0), rotation=(0, math.pi / 2, 0))
    head = bpy.context.object
    for ob in (shaft, head):
        ob.scale = (1, 1, 1)
        ob.data.materials.append(pr.material(name, COLOURS["arrow"], rough=0.5))
    head.parent = shaft
    head.matrix_parent_inverse = shaft.matrix_world.inverted()
    shaft.name = name
    return shaft


def room(target, distance, elevation, azimuth, floor_z, lens=50.0):
    """Table, sky, lights and a camera looking at `target` (mm) from
    `distance` (mm) away, `elevation` degrees up and `azimuth` degrees
    round from -y."""
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0.0, 0.0, floor_z / 1000.0))
    bpy.context.object.data.materials.append(pr.material("table", COLOURS["table"], rough=0.5))
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.76, 0.78, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    scene.view_settings.view_transform = "AgX"
    scene.world = world
    aim = bpy.data.objects.new("aim", None)
    aim.location = tuple(c / 1000.0 for c in target)
    bpy.context.collection.objects.link(aim)
    for at, watts, width in (((0.30, -0.35, 0.45), 28.0, 0.5), ((-0.45, -0.15, 0.25), 7.0, 0.6), ((0.05, 0.45, 0.35), 10.0, 0.4)):
        light = bpy.data.lights.new("light", "AREA")
        light.energy, light.size = watts, width
        ob = bpy.data.objects.new("light", light)
        ob.location = (aim.location[0] + at[0], aim.location[1] + at[1], aim.location[2] + at[2])
        bpy.context.collection.objects.link(ob)
        ob.constraints.new("TRACK_TO").target = aim
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.lens = lens
    bpy.context.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = aim
    scene.camera = cam

    def place(az=None, dist=None, el=None, look=None):
        a = math.radians((azimuth if az is None else az) - 90.0)
        e = math.radians(elevation if el is None else el)
        d = (distance if dist is None else dist) / 1000.0
        if look is not None:
            aim.location = tuple(c / 1000.0 for c in look)
        cam.location = (aim.location[0] + d * math.cos(e) * math.cos(a), aim.location[1] + d * math.cos(e) * math.sin(a), aim.location[2] + d * math.sin(e))

    place()
    return place


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def ramp(t, t0, t1):
    """0 before t0, 1 after t1, eased between."""
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


# -- It Takes Two ---------------------------------------------------------

class Two:
    """The puzzle: `set(shift, left, right)` puts the bolt at `shift`
    and the worms at the angles that carry it there, each able to be
    off that by `left` and `right` degrees of extra turn."""

    def __init__(self):
        ax = (0.0, TWO["axis"]["y"], TWO["axis"]["z"])
        self.left = part("two_worm_left", ax)
        self.right = part("two_worm_right", ax)
        self.bolt = part("two_bolt")
        self.base = part("two_base")
        self.keeper = part("two_keeper")
        self.lead = TWO["lead"]

    def turn(self, shift):
        return math.radians(-360.0 * (shift - TWO["shut"]) / self.lead)

    def set(self, shift, left=0.0, right=0.0, lift=0.0):
        self.bolt.location = ((shift - TWO["shut"]) / 1000.0, 0.0, 0.0)
        self.left.rotation_euler = (self.turn(shift) + math.radians(left), 0.0, 0.0)
        self.right.rotation_euler = (self.turn(shift) + math.radians(right), 0.0, 0.0)
        self.keeper.location = (0.0, 0.0, lift / 1000.0)


def two_scene(target=(20.0, 0.0, 12.0), distance=330.0, elevation=28.0, azimuth=-35.0, lens=50.0):
    two = Two()
    place = room(target, distance, elevation, azimuth, -4.0, lens)
    return two, place


SHUT, OPEN, B = TWO["shut"], TWO["open"], TWO["backlash"]


def shot_2(T):
    two, place = two_scene()
    def at(t):
        two.set(SHUT)
        place(az=-35.0 + 25.0 * t / T)
    return at


def shot_3(T):
    two, place = two_scene(target=(30.0, 14.0, 16.0), distance=120.0, elevation=22.0, azimuth=-60.0, lens=70.0)
    def at(t):
        two.set(SHUT - 9.0 * ramp(t, 0.6, T - BEAT))
    return at


def shot_4(T):
    two, place = two_scene(target=(40.0, 0.0, 14.0), distance=220.0, elevation=20.0, azimuth=-50.0)
    push = arrow("push", 40.0, 2.0)
    push.rotation_euler = (0.0, 0.0, math.pi)
    def at(t):
        two.set(SHUT)
        pulse = 1.0 + 0.12 * math.sin(2.0 * math.pi * t / 1.2)
        push.location = ((TWO["bolt_tip_shut"] + 3.0 + 40.0 * pulse) / 1000.0, -0.002, 0.014)
    return at


def shot_6(T):
    two, place = two_scene(distance=360.0, azimuth=-20.0)
    def at(t):
        two.set(SHUT)
        place(az=-20.0 - 18.0 * t / T)
    return at


def shot_7(T):
    two, place = two_scene(target=(-30.0, 10.0, 14.0), distance=240.0, elevation=24.0, azimuth=-70.0)
    def at(t):
        # The left knob turns; the bolt goes the backlash and stops; the
        # knob then goes no further however it is urged.
        go = ramp(t, 0.5, 2.5)
        urge = 3.0 * math.sin(2.0 * math.pi * (t - 2.5) / 0.9) * (t > 2.5) * (t < T - 1.0)
        two.set(SHUT - B * go, left=urge)
    return at


def shot_8(T):
    two, place = two_scene(distance=360.0, azimuth=-25.0)
    def at(t):
        s = SHUT - (SHUT - OPEN) * ramp(t, 0.5, T - 2.0)
        two.set(s, lift=22.0 * ramp(t, T - 1.8, T - 0.4))
    return at


def shot_10(T):
    two, place = two_scene(distance=360.0, azimuth=-25.0)
    def at(t):
        third = T / 3.0
        w = lambda t0: 20.0 * math.sin(2.0 * math.pi * (t - t0) / 0.8) * (t0 <= t < t0 + third)
        s = SHUT - 6.0 * ramp(t, 2 * third, T - 0.3)
        two.set(s, left=w(0.0), right=w(third))
    return at


def shot_11(T):
    two, place = two_scene(distance=360.0, azimuth=-25.0)
    def at(t):
        s = OPEN + (SHUT - OPEN) * ramp(t, 1.0, T - 1.5)
        two.set(s)
    return at


def inchworm(t, T, cycles, hold=0.0):
    """The bolt's shift and the worms' extra turns for the inchworm:
    `cycles` double steps over T, each a left turn that moves the bolt
    a backlash then a right turn that frees it. The worms' extra turn
    stands for the backlash they are ahead of the bolt by."""
    step = (T - hold) / (2 * cycles)
    k = min(2 * cycles, int(max(0.0, t - hold) / step))
    u = ease(((t - hold) - k * step) / step) if t > hold and k < 2 * cycles else (0.0 if t <= hold else 1.0)
    done = k // 2 + (u if k % 2 == 0 else 1.0)
    deg = 360.0 * B / TWO["lead"]
    freed = k // 2 + (u if k % 2 == 1 else 0.0)
    return SHUT - B * done, deg * (done - freed), k + (u >= 1.0)


def shot_12(T):
    two, place = two_scene(target=(0.0, 8.0, 14.0), distance=300.0, elevation=26.0, azimuth=-40.0)
    def at(t):
        s, lag, _ = inchworm(t, T - BEAT, 3, hold=0.8)
        two.set(s, right=lag)
    return at


def shot_13(T):
    two, place = two_scene(distance=360.0, azimuth=-25.0)
    def at(t):
        s, lag, _ = inchworm(t, T - BEAT - 1.0, 40)
        two.set(max(OPEN, s), right=lag)
    return at


# -- The two-rack design --------------------------------------------------

class Shared:
    def __init__(self):
        self.racks = {r: part("shared_rack_" + r, colour="rack") for r in ("one", "two")}
        self.worms = {n: part("shared_worm_" + n, (0.0, a["y"], a["z"]), colour=("worm_S" if n == "S" else "worm")) for n, a in SHARED["axes"].items()}
        self.base = part("shared_base")
        self.lead = SHARED["lead"]

    def set(self, one, two, extra=None):
        """Racks at `one` and `two` mm, every worm turned as its racks
        need (S by rack one's; the racks agree where they are tied),
        plus `extra` degrees for named worms."""
        self.racks["one"].location = (one / 1000.0, 0.0, 0.0)
        self.racks["two"].location = (two / 1000.0, 0.0, 0.0)
        pos = {"one": one, "two": two}
        for n, ob in self.worms.items():
            r = SHARED["reads"][n][0][0]
            deg = -360.0 * pos[r] / self.lead + (extra or {}).get(n, 0.0)
            ob.rotation_euler = (math.radians(deg), 0.0, 0.0)


def shared_scene(target=(-10.0, 0.0, 18.0), distance=480.0, elevation=34.0, azimuth=-40.0, lens=50.0):
    sh = Shared()
    place = room(target, distance, elevation, azimuth, -4.0, lens)
    return sh, place


def shot_15(T):
    sh, place = shared_scene()
    def at(t):
        sh.set(0.0, 0.0)
        place(az=-40.0 + 30.0 * t / T)
    return at


def shot_16(T):
    sh, place = shared_scene(target=(6.0, 0.0, 16.0), distance=330.0, elevation=78.0, azimuth=-20.0, lens=60.0)
    arrows = [arrow("lead " + r, 36.0, 2.0) for r in ("one", "two")]
    for a, y in zip(arrows, (SHARED["racks"]["one"]["y"], SHARED["racks"]["two"]["y"])):
        a.location = (-0.030, y / 1000.0, (SHARED["racks"]["one"]["z"] + 30.0) / 1000.0)
    def at(t):
        x = 22.0 + 4.0 * ramp(t, 1.0, T - BEAT)
        sh.set(x, x)
        for a in arrows:
            a.location = ((x - 30.0) / 1000.0, a.location[1], a.location[2])
    return at


def shot_17(T):
    sh, place = shared_scene()
    def at(t):
        x = 22.0 + 6.0 * ramp(t, 0.5, T - BEAT)
        sh.set(x, x)
    return at


def shot_18(T):
    sh, place = shared_scene(target=(0.0, 0.0, 16.0), distance=200.0, elevation=58.0, azimuth=-35.0, lens=60.0)
    p = SHARED["pitch"]
    def at(t):
        # S holds rack one at 10. Rack two comes to the thread's end
        # (20) and meets it, twice; rack one is moved to a place two
        # pitches off (20 - 2p), and rack two goes in.
        one = 10.0 + (20.0 - 2.0 * p - 10.0) * ramp(t, 9.5, 12.0)
        bump = lambda t0: 19.0 * ramp(t, t0, t0 + 2.0) - 3.0 * ramp(t, t0 + 2.2, t0 + 3.2)
        if t < 4.5:
            two = bump(0.5)
        elif t < 9.0:
            two = 16.0 + bump(4.0) - 16.0 * 0 if False else 16.0 + 3.0 * ramp(t, 4.6, 6.4) - 3.0 * ramp(t, 6.8, 7.8)
        else:
            two = 16.0 + (34.0 - 16.0) * ramp(t, 12.5, T - BEAT)
        sh.set(one, two)
    return at


def shot_26(T):
    sh, place = shared_scene(target=(20.0, 0.0, 18.0), distance=520.0)
    def at(t):
        sh.set(60.0, 60.0)
        place(az=-40.0 - 40.0 * t / T)
    return at


# -- the reader's two plungers ------------------------------------------------

PLG = INFO["plungers"]


class Plungers:
    """The lock of the paper's section 11: `set(a, b, shift)` pushes
    plunger A in by `a` and B by `b` (mm) and puts the bolt at `shift`.
    Each plunger turns its compound gear and its worm as the gears say;
    with `shift` left out the bolt is where plunger A's worm carries it."""

    def __init__(self):
        wy, wz, gy = PLG["worm_axis"]["y"], PLG["worm_axis"]["z"], PLG["gear_axis"]["y"]
        self.base = part("plungers_base")
        self.bolt = part("plungers_bolt")
        self.sides = {}
        for side, sy in PLG["sides"].items():
            self.sides[side] = (sy, part("plungers_worm_" + side, (0.0, sy * wy, wz)), part("plungers_gear_" + side, (0.0, sy * gy, wz)),
                                part("plungers_plunger_" + side))

    def carried(self, push):
        return PLG["lead"] * PLG["ratio"] * push / (2.0 * math.pi * PLG["small_radius"])

    def set(self, a, b, shift=None):
        self.bolt.location = ((self.carried(a) if shift is None else shift) / 1000.0, 0.0, 0.0)
        for side, push in (("A", a), ("B", b)):
            sy, worm, gear, plunger = self.sides[side]
            theta = push / PLG["small_radius"]             # both compound gears turn the same way: A's plunger is over its gear, B's under
            gear.rotation_euler = (theta, 0.0, 0.0)
            worm.rotation_euler = (-PLG["ratio"] * theta, 0.0, 0.0)
            plunger.location = (0.0, -sy * push / 1000.0, 0.0)


def plungers_scene(target=(22.0, 0.0, 14.0), distance=560.0, elevation=30.0, azimuth=55.0, lens=50.0):
    lock = Plungers()
    place = room(target, distance, elevation, azimuth, PLG["floor"], lens)
    return lock, place


def press(name, side):
    """An arrow that pushes on a plunger's button, along y toward the middle."""
    a = arrow(name, 34.0, 2.2)
    a.rotation_euler = (0.0, math.pi / 2, -math.pi / 2 if PLG["sides"][side] > 0 else math.pi / 2)   # the arrow is made along z
    return a


def press_at(a, side, push, t, urge=True):
    """Put arrow `a` on plunger `side`'s button, pushed `push`, pulsing."""
    sy = PLG["sides"][side]
    pulse = 1.0 + (0.12 * math.sin(2.0 * math.pi * t / 1.2) if urge else 0.0)
    face = PLG["gear_axis"]["y"] + PLG["stroke"] + 18.0 - push          # the button's outer face
    z = PLG["gear_axis"]["z"] + (15.0 if sy > 0 else -15.0)
    a.location = (0.058, sy * (face + 3.0 + 23.0 * pulse) / 1000.0, z / 1000.0)   # its middle: the tip is 23 ahead


SLACK = PLG["backlash"] * 2.0 * math.pi * PLG["small_radius"] / (PLG["lead"] * PLG["ratio"])   # how far a plunger goes alone: the backlash, through the gears


def shot_35(T):
    lock, place = plungers_scene()
    def at(t):
        lock.set(0.0, 0.0)
        place(az=40.0 + 40.0 * t / T)
    return at


def shot_36(T):
    lock, place = plungers_scene(target=(40.0, 48.0, 16.0), distance=440.0, elevation=26.0, azimuth=62.0)
    a = press("press A", "A")
    def at(t):
        # Plunger A goes in the backlash and stops, however it is urged.
        go = SLACK * ramp(t, 0.5, 1.7)
        lock.set(go, 0.0, shift=0.0)
        press_at(a, "A", go, t)
    return at


def shot_37(T):
    lock, place = plungers_scene()
    a, b = press("press A", "A"), press("press B", "B")
    half = PLG["stroke"] / 2.0
    def at(t):
        # Both in, all the way, as the first sentences are said; then out
        # again, in to halfway and a rest there ("go to lunch"), and on.
        s = PLG["stroke"] * (ramp(t, 0.4, 3.6) - ramp(t, 6.0, 8.6)) + half * ramp(t, 12.0, 13.4) + half * ramp(t, 15.0, T - BEAT)
        lock.set(s, s)
        urge = t < 3.6 or 12.0 < t < 13.4 or t > 15.0
        press_at(a, "A", s, t, urge)
        press_at(b, "B", s, t, urge)
        place(az=55.0 - 10.0 * t / T)
    return at


SHOTS = {n: globals()[f"shot_{n}"] for n in (2, 3, 4, 6, 7, 8, 10, 11, 12, 13, 15, 16, 17, 18, 26, 35, 36, 37)}


def durations():
    with open(os.path.join(HERE, "out", "narration.json")) as f:
        return {int(k): v + BEAT for k, v in json.load(f)["seconds"].items()}


def render(shot, fps=24, size=1280, samples=24):
    scene = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    T = durations()[shot]
    at = SHOTS[shot](T)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x, scene.render.resolution_y = size, size * 9 // 16
    scene.render.image_settings.file_format = "PNG"
    out = os.path.join(FRAMES, f"{shot:02d}")
    os.makedirs(out, exist_ok=True)
    if fps == 0:
        at(T / 2.0)
        if LOOK:
            az, el, dist = LOOK
            bpy.data.objects["camera"].location = (0, 0, 0)
            aim = bpy.data.objects["aim"].location
            a, e = math.radians(az - 90.0), math.radians(el)
            bpy.data.objects["camera"].location = (aim[0] + dist / 1000.0 * math.cos(e) * math.cos(a), aim[1] + dist / 1000.0 * math.cos(e) * math.sin(a), aim[2] + dist / 1000.0 * math.sin(e))
        scene.render.filepath = os.path.join(out, "look.png" if not LOOK else f"look_{LOOK[0]:.0f}_{LOOK[1]:.0f}_{LOOK[2]:.0f}.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"shot {shot}: one frame in {time.time() - t0:.1f}s")
        return
    n = round(T * fps)
    t0 = time.time()
    for i in range(n):
        path = os.path.join(out, f"{i:05d}.png")
        if os.path.exists(path):
            continue
        at(i / fps)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
    print(f"shot {shot}: {n} frames, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "list":
        d = durations()
        for n in SHOTS:
            print(n, round(d[n], 1))
    else:
        args = [int(a) for a in sys.argv[1:]]
        render(*args)
