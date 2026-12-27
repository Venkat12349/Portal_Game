"""PORTAL RUNNER - run in a NEW Blender file (it clears the scene).
Space = start, A/D = lane, W = jump, S = slide, P = pause, C = camera near/far, Esc = quit."""
import math
import random

import bpy
from mathutils import Vector, noise

random.seed(7)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
scene = bpy.context.scene


def mat(name, color, rough=0.7, metal=0.0, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if glow:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (*color, 1)
        e.inputs["Strength"].default_value = glow
        nt.links.new(e.outputs[0], out.inputs["Surface"])
    else:
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*color, 1)
    return m


WHITE = mat("robot_white", (0.8, 0.82, 0.85), 0.2)
BLACK = mat("robot_black", (0.01, 0.01, 0.015), 0.25)
BLUE = mat("blue_glow", (0.02, 0.35, 1.0), glow=5)
ORANGE = mat("orange_glow", (1.0, 0.35, 0.03), glow=4)
STONE = mat("stone", (0.12, 0.11, 0.13), 0.9)
PATH = mat("path", (0.3, 0.2, 0.15), 0.85)
ROCK = mat("rock", (0.16, 0.13, 0.13), 0.95)
GRASS = mat("grass", (0.08, 0.22, 0.02), 0.8)
LEAF = mat("leaf", (0.03, 0.13, 0.03), 0.8)
WOOD = mat("wood", (0.22, 0.09, 0.02), 0.7)
WATER = mat("water", (0.55, 0.75, 0.95), glow=0.8)


def finish(o, m, bevel=0.0, smooth=False):
    o.data.materials.append(m)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def box(loc, size, m, bevel=0.05, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, bevel)


def ball(loc, size, m, sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, location=loc)
    o = bpy.context.object
    o.scale = size
    return finish(o, m, smooth=True)


def cyl(a, b, r, m, verts=24, r2=None):
    """Cylinder or cone running from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2,
                                    depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return finish(o, m, smooth=verts > 12)


def rock(loc, size, m=ROCK, rough=0.35):
    o = ball(loc, size, m, 4)
    seed = Vector((random.random() * 50, random.random() * 50, random.random() * 50))
    for v in o.data.vertices:
        v.co *= 1 + rough * noise.noise(v.co * 1.8 + seed) * 2
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def tree(loc, s=1.0):
    x, y, z = loc
    cyl((x, y, z), (x, y, z + 1.2 * s), 0.15 * s, WOOD, 8)
    for _ in range(4):
        rock((x + random.uniform(-.5, .5) * s, y + random.uniform(-.5, .5) * s,
              z + random.uniform(1.2, 1.9) * s), (0.65 * s,) * 3, LEAF, 0.25)


_a = set(scene.collection.all_objects)
# ---------- Robot (feet at z = 0, about 2.4 tall) ----------
RX, RY = 0.0, 0.0
P = lambda x, y, z: (RX + x, RY + y, z)
for s in (-1, 1):
    box(P(s * .34, .02, .13), (.36, .55, .26), WHITE, .09)
    box(P(s * .34, -.26, .13), (.2, .04, .07), BLUE, .01)
    cyl(P(s * .32, 0, .25), P(s * .27, 0, .62), .16, WHITE)
    ball(P(s * .27, 0, .66), (.13,) * 3, BLACK)
    cyl(P(s * .25, 0, .68), P(s * .18, 0, 1.02), .14, WHITE)
    ball(P(s * .47, 0, 1.45), (.18,) * 3, WHITE)
    cyl(P(s * .5, 0, 1.4), P(s * .62, 0, 1.12), .085, BLACK)
    cyl(P(s * .62, 0, 1.12), P(s * .68, -.02, .83), .13, WHITE)
    ball(P(s * .69, -.02, .73), (.11, .1, .13), BLACK)
    cyl(P(s * .53, 0, 2.08), P(s * .67, 0, 2.08), .27, BLACK, 40)
    cyl(P(s * .67, 0, 2.08), P(s * .70, 0, 2.08), .18, BLUE, 40)
box(P(0, 0, 1.03), (.48, .3, .2), BLACK, .08)
cyl(P(0, 0, 1.08), P(0, 0, 1.25), .15, BLACK)
box(P(0, 0, 1.42), (.68, .46, .44), WHITE, .16)
cyl(P(0, -.23, 1.45), P(0, -.26, 1.45), .09, BLUE)
cyl(P(0, 0, 1.6), P(0, 0, 1.78), .11, BLACK)
box(P(0, 0, 2.08), (1.12, .82, .66), WHITE, .3)
box(P(0, .4, 2.06), (.8, .06, .38), BLACK, .02)  # face points at the portal
for s in (-1, 1):
    ball(P(s * .2, .44, 2.08), (.08, .02, .1), BLUE)

ROBOT_PARTS = list(set(scene.collection.all_objects) - _a)
# ---------- Ground, path, rocks, grass ----------
box((0, 24, -1.6), (19, 74, 3), GRASS, .4)
_b = set(scene.collection.all_objects)
for i in range(12):
    rock((-9.5 if i % 2 else 9.5, -10 + i * 4, -2.5), (1.8, 2.2, 2.4))


def path_x(y):
    return 0.0  # straight track for the runner


y = -11.0
while y < 37:
    for k in range(-2, 3):
        cyl((path_x(y) + k * .8 + random.uniform(-.1, .1), y + random.uniform(-.2, .2), -.08),
            (path_x(y) + k * .8, y, .02 + random.uniform(0, .02)), .46, PATH, random.randint(5, 7))
    y += 0.72

for loc, s in [((3.8, -3.2, .2), (1.1, .9, .5)), ((4.4, 0, .5), (1.4, 1.2, .9)),
               ((3.3, 3, .4), (1.1, 1, .8)), ((-6, 3, .8), (1.6, 1.4, 1.3)),
               ((-3.4, -1, .1), (.35, .3, .22))]:
    rock(loc, s)

tufts = []
for t in range(4):
    verts, faces = [], []
    for i in range(22):
        x, yy, a = random.uniform(-.2, .2), random.uniform(-.2, .2), random.uniform(0, 6.28)
        h, n = random.uniform(.15, .42), len(verts)
        dx, dy = math.cos(a) * .025, math.sin(a) * .025
        verts += [(x - dx, yy - dy, 0), (x + dx, yy + dy, 0), (x + dy * 4, yy - dx * 4, h)]
        faces.append((n, n + 1, n + 2))
    me = bpy.data.meshes.new(f"tuft{t}")
    me.from_pydata(verts, [], faces)
    me.materials.append(GRASS)
    tufts.append(me)

for _ in range(700):
    x, y = random.uniform(-9, 9), random.uniform(-11, 37)
    if abs(x - path_x(y)) > 2.4:
        o = bpy.data.objects.new("grass", random.choice(tufts))
        scene.collection.objects.link(o)
        o.location = (x, y, -.08)
        o.rotation_euler.z = random.uniform(0, 6.28)

# ---------- Fence, lantern, crystal ----------
for i in range(5):
    x = -8 + i * 1.3
    box((x, 3, .65), (.25, .25, 1.3), WOOD)
    if i < 4:
        for z in (.55, 1.0):
            box((x + .65, 3, z), (1.3, .12, .14), WOOD)


def lamp(loc, s=1.0, power=80):
    x, y, z = loc
    box(loc, (.45 * s, .45 * s, .55 * s), ORANGE)
    box((x, y, z + .36 * s), (.65 * s, .65 * s, .14 * s), WOOD)
    box((x, y, z - .34 * s), (.55 * s, .55 * s, .1 * s), WOOD)
    bpy.ops.object.light_add(type="POINT", location=(x, y - .6 * s, z))
    bpy.context.object.data.energy = power
    bpy.context.object.data.color = (1, .5, .15)


box((-3.6, 2, .45), (.8, .8, 1.1), STONE, .1)
box((-3.6, 2, 2.35), (.34, .34, 2.9), WOOD)
box((-3.1, 2, 3.35), (1.5, .2, .2), WOOD)
lamp((-2.55, 2, 2.65))
lamp((3.6, 13, 1.4), .9)

box((5.5, 4, .7), (1.8, 1.8, 1.5), STONE, .15)
box((5.5, 4, 1.65), (1.3, 1.3, .4), STONE, .1)
box((5.5, 3.08, .75), (.1, .04, 1.1), ORANGE, 0)
cyl((5.5, 4, 1.9), (5.5, 4, 2.9), .28, BLUE, 6, .4)
cyl((5.5, 4, 2.9), (5.5, 4, 3.7), .4, BLUE, 6, 0)

SCROLL_NAMES = {o.name for o in set(scene.collection.all_objects) - _b}
_c = set(scene.collection.all_objects)
# ---------- Stairs, temple, portal ----------
for i in range(16):
    top = (i + 1) * .18
    box((6.2 + i * .15, 14 + i * .95, top / 2), (5.2 - i * .08, 1.0, top), STONE, .06)
box((8.5, 32, 1.4), (11, 8, 2.9), STONE, .2)

for s in (-1, 1):
    x = 8.5 + s * 3.1
    box((x, 31, 5.6), (2.0, 2.2, 5.6), STONE, .2)
    box((x, 31, 8.6), (2.4, 2.5, .6), STONE, .15)
    box((x, 29.88, 4.6), (.16, .05, 2.6), ORANGE, 0)
    box((x, 29.88, 7.3), (.6, .05, .6), BLUE, 0, (0, math.radians(45), 0))
for i in range(13):  # arch
    a = math.pi * i / 12
    box((8.5 + 2.3 * math.cos(a), 30.6, 4.9 + 2.3 * math.sin(a)), (.75, 1.2, .65), STONE, .08, (0, -a, 0))
for k, (w, h) in enumerate([(7, 2.0), (5, 2.6), (3.6, 3.0), (2.4, 3.4), (1.4, 3.0)]):
    z = 7.6 + sum([2.0, 2.6, 3.0, 3.4][:k]) + h / 2
    box((8.5, 32, z), (w, 2.4, h), STONE, .2)
    box((8.5, 30.76, z), (.18, .05, h * .7), ORANGE, 0)

portal = mat("portal", (0, 0, 0), glow=1)
nt = portal.node_tree
emit = next(n for n in nt.nodes if n.type == "EMISSION")
tex = nt.nodes.new("ShaderNodeTexNoise")
tex.inputs["Scale"].default_value = 1.5
tex.inputs["Distortion"].default_value = 4.0
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = .35
ramp.color_ramp.elements[0].color = (.005, .05, .5, 1)
ramp.color_ramp.elements[1].position = .7
ramp.color_ramp.elements[1].color = (.4, .85, 1, 1)
coord = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(coord.outputs["Object"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
emit.inputs["Strength"].default_value = 2.5
cyl((8.5, 30.8, 4.7), (8.5, 30.9, 4.7), 2.05, portal, 64)

for x, y, h in [(1.6, 27, 9), (19, 40, 12)]:
    box((x, y, h / 2 - 2), (2, 2, h + 4), STONE, .2)
    box((x, y, h + .2), (2.6, 2.6, .6), STONE, .15)
    box((x, y - 1.04, h - 3), (.15, .05, 3), ORANGE, 0)

TEMPLE_PARTS = list(set(scene.collection.all_objects) - _c)
# ---------- Cliffs, waterfalls, floating islands ----------
box((0, 40, -9), (200, 160, 1), mat("mist_floor", (.25, .4, .55), 1.0), 0)
for x, y, sx, sz in [(-24, 36, 7, 14), (-15, 52, 8, 15), (-34, 55, 10, 24), (-4, 75, 9, 9),
                     (16, 70, 10, 11), (30, 52, 9, 18), (26, 30, 6, 10), (-22, 14, 6, 9)]:
    rock((x, y, -3), (sx, sx * .8, sz), ROCK, .22)
    for _ in range(4):
        tree((x + random.uniform(-.4, .4) * sx, y - random.uniform(0, .3) * sx, sz * .8 - 3), 2)

for x, y, w, top in [(-10, 42, 2.8, 12), (-18, 40, 1.6, 7), (-2, 58, 1.4, 6)]:
    rock((x, y + 3, top - 8), (w * 2.2, 2.5, 8), ROCK, .15)
    for i in range(14):
        sx = x + random.uniform(-.5, .5) * w
        cyl((sx, y + random.uniform(-.2, .2), -8), (sx, y, top + random.uniform(-.3, .2)),
            w * .07, WATER, 8, w * .04)

for x, y, z, s in [(-5, 45, 14, 2.6), (2, 50, 16, 1.2), (-2, 55, 9, 1.3),
                   (9, 60, 19, 3.2), (-13, 60, 20, 1.6)]:
    o = cyl((x, y, z - s * 2), (x, y, z), 0.1, ROCK, 10, s * 1.2)
    for i in range(6):
        rock((x + random.uniform(-.6, .6) * s, y, z - random.uniform(.2, 1.1) * s), (s * .5,) * 3)
    box((x, y, z + .15), (s * 2, s * 1.5, .4), GRASS, .2)
    tree((x - s * .4, y, z + .3), s * .6)
    tree((x + s * .5, y, z + .3), s * .4)

for x, y, s in [(8.6, 6, 1.4), (-8.5, 9, 1.8), (-7, 20, 1.3)]:
    tree((x, y, 0), s)

# ---------- Camera, sky, sun ----------
cam_data = bpy.data.cameras.new("cam")
cam_data.lens, cam_data.sensor_width, cam_data.clip_end = 32, 36, 500
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0, -9, 2.2)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 1672, 941
scene.view_settings.view_transform = "Standard"  # keeps HUD colours true

world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (.22, .42, .8, 1)
bg.inputs["Strength"].default_value = .8

bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(-45)))
bpy.context.object.data.energy = 3.5
bpy.context.object.data.color = (1, .82, .6)

# ---------- HUD (attached to the camera, positions are image pixels) ----------
D = 0.5
UNIT = D * 36 / 32 / 1672  # world size of one pixel


def hud_obj(o, x, y, layer):
    o.parent = cam
    o.location = ((x - 836) * UNIT, (470.5 - y) * UNIT, -D + layer * .0003)
    o.rotation_euler = (0, 0, 0)
    return o


def flat(name, color, pts, x, y, layer=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(px * UNIT, -py * UNIT, 0) for px, py in pts], [], [range(len(pts))])
    me.materials.append(mat(name, color, glow=1))
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return hud_obj(o, x, y, layer)


def rect(x, y, w, h, color):
    flat("panel", color, [(0, 0), (0, h), (w, h), (w, 0)], x, y)


def disc(x, y, r, color, layer=0):
    flat("disc", color, [(r * math.cos(i / 48 * 6.283), r * math.sin(i / 48 * 6.283))
                         for i in range(48)], x, y, layer)


def text(body, x, y, size, color=(1, 1, 1), align="LEFT"):
    c = bpy.data.curves.new("txt", "FONT")
    c.body, c.size, c.align_x, c.align_y = body, size * UNIT, align, "CENTER"
    c.offset = size * UNIT * .015  # fake bold
    c.materials.append(mat("txt", color, glow=1))
    o = bpy.data.objects.new("txt", c)
    scene.collection.objects.link(o)
    hud_obj(o, x, y, 3)


DARK, GOLD = (.015, .015, .018), (1, .6, .02)
disc(112, 86, 68, (.02, .2, .7))
disc(112, 82, 40, (.8, .8, .85), 1)
rect(84, 68, 56, 30, (.8, .8, .85))
disc(100, 82, 8, (.02, .5, 1), 2)
disc(126, 82, 8, (.02, .5, 1), 2)
rect(222, 45, 282, 34, (.6, .01, .02))
disc(214, 55, 11, (.9, .02, .03), 1)
disc(232, 55, 11, (.9, .02, .03), 1)
flat("heart", (.9, .02, .03), [(-21, 4), (0, 25), (21, 4)], 223, 55, 1)
text("100 / 100", 262, 62, 26)
rect(198, 97, 176, 47, DARK)
disc(226, 120, 18, GOLD, 1)
text("250", 262, 120, 34)
rect(0, 209, 344, 105, DARK)
text("!", 28, 232, 62, GOLD)
text("Main Quest", 64, 238, 30, GOLD)
flat("marker", GOLD, [(0, -12), (-12, 0), (0, 12), (12, 0)], 38, 281, 1)
text("Reach the Ancient Portal", 64, 281, 26)

disc(1536, 140, 106, DARK)
disc(1536, 140, 100, (.07, .15, .03), 1)
disc(1565, 170, 34, (.01, .08, .12), 2)
flat("arrow", (.02, .4, 1), [(0, -18), (-15, 14), (15, 14)], 1536, 140, 3)
disc(1536, 37, 16, DARK, 2)
text("N", 1536, 37, 24, align="CENTER")

GREY = (.08, .08, .085)
disc(197, 745, 122, GREY)
disc(197, 745, 48, (.3, .3, .3), 1)
for px, py, a in [(197, 655, 0), (287, 745, 90), (197, 838, 180), (105, 745, 270)]:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    flat("tri", (.7, .7, .7), [(u * c - v * s, u * s + v * c) for u, v in [(0, -10), (-12, 9), (12, 9)]], px, py, 1)
for x, y, r in [(1416, 778, 78), (1563, 676, 58), (1566, 840, 58)]:
    disc(x, y, r, GREY)
W = (.9, .9, .9)
flat("blade", W, [(46, -42), (16, -34), (-24, 8), (-10, 22), (36, -20)], 1416, 778, 1)
flat("guard", W, [(-36, -2), (-42, 6), (-2, 44), (4, 34)], 1416, 778, 1)
flat("grip", W, [(-22, 14), (-44, 36), (-34, 46), (-12, 24)], 1416, 778, 1)
disc(1573, 648, 8, W, 1)
for pts in [[(-6, -14), (10, -12), (-2, 12), (-14, 8)], [(-6, -12), (-22, -6), (-26, 6), (-18, 6)],
            [(6, -8), (22, 2), (20, 9), (2, 0)], [(-4, 8), (8, 18), (2, 34), (-8, 30), (-2, 20), (-14, 10)],
            [(-12, 8), (-18, 20), (-32, 22), (-30, 30), (-12, 28)]]:
    flat("runner", W, pts, 1563, 676, 1)
rect(1540, 822, 52, 50, W)
disc(1566, 823, 22, W, 1)
rect(1550, 846, 32, 3, GREY)

# View through the camera with material colours
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type == "VIEW_3D":
        area.spaces[0].region_3d.view_perspective = "CAMERA"
        area.spaces[0].shading.type = "MATERIAL"
print("Scene built. Press F12 to render.")

# =====================================================================
#                              GAMEPLAY
# =====================================================================
import os
import time

import blf

LANE, GOAL, PERIOD = 1.6, 300.0, 48.0
GOLD_M = mat("coin_gold", (1.0, 0.6, 0.02), glow=2)


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.location = loc
    return e


def attach(child, parent):
    child.parent = parent
    child.matrix_parent_inverse.translation = -parent.location


# ---- robot rig ----
runner = empty("Runner")
hips = {s: empty("hip", (s * .27, 0, 1.0)) for s in (-1, 1)}
arms = {s: empty("shoulder", (s * .47, 0, 1.45)) for s in (-1, 1)}
for e in list(hips.values()) + list(arms.values()):
    e.parent = runner
for o in ROBOT_PARTS:
    x, _, z = o.location
    s = 1 if x > 0 else -1
    if abs(x) > .15 and z < 1.05 and not (abs(x) > .4):
        attach(o, hips[s])
    elif abs(x) > .4 and .6 < z < 1.55:
        attach(o, arms[s])
    else:
        attach(o, runner)

# ---- scenery ----
TEMPLE_HOME = {o: o.location.copy() for o in TEMPLE_PARTS}
SCROLL = [o for o in scene.collection.all_objects if o.name in SCROLL_NAMES]

# ---- camera follows the robot: (distance behind, height, tilt) ----
VIEWS = [(7.6, 4.1, 75), (9.6, 4.6, 76)]


def follow():
    back, height, tilt = VIEWS[S.get("view", 0)]
    cam.location = (S["x"], -back, height + S["z"] * .45)
    cam.rotation_euler = (math.radians(tilt), 0, 0)


# ---- HUD ----
def find_text(body):
    return next(o for o in scene.collection.all_objects
                if o.type == "FONT" and o.data.body == body)


hp_text, coin_text = find_text("100 / 100"), find_text("250")
quest_text = find_text("Reach the Ancient Portal")
hp_bar = next(o for o in scene.collection.all_objects
              if o.name.startswith("panel"))


def new_text(body, x, y, size, color=(1, 1, 1)):
    before = set(scene.collection.all_objects)
    text(body, x, y, size, color, "CENTER")
    return (set(scene.collection.all_objects) - before).pop()


score_text = new_text("SCORE 0", 836, 60, 46)
msg_text = new_text("PRESS SPACE TO RUN", 836, 250, 58, (1, .6, .02))

S = {"items": []}


def reset():
    for it in S["items"]:
        bpy.data.objects.remove(it["obj"], do_unlink=True)
    S.update(items=[], state="ready", lane=0, x=0.0, z=0.0, vz=0.0, slide=0.0,
             dist=0.0, run=0.0, coins=0, hp=100, safe=0.0, level=1, next=8.0,
             banner=0.0, best=S.get("best", 0))
    msg_text.data.body = "PRESS SPACE TO RUN"
    pose()


def score():
    return int(S["run"]) + S["coins"] * 10


def mesh_item(kind, lane, y):
    """One object per item, so removing it is simple."""
    boxes = {"coin": [((0, 0, .9), (.45, .12, .45))],
             "low":  [((0, 0, .3), (1.35, .6, .6))],
             "high": [((0, 0, 2.3), (1.45, .5, 1.1)), ((-.72, 0, 1.45), (.12, .3, 2.9)),
                      ((.72, 0, 1.45), (.12, .3, 2.9))],
             "wall": [((0, 0, 1.6), (1.3, .7, 3.2))]}[kind]
    verts, faces = [], []
    for (cx, cy, cz), (sx, sy, sz) in boxes:
        n = len(verts)
        verts += [(cx + i * sx / 2, cy + j * sy / 2, cz + k * sz / 2)
                  for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        faces += [[n + i for i in f] for f in
                  [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]]
    me = bpy.data.meshes.new(kind)
    me.from_pydata(verts, [], faces)
    me.materials.append({"coin": GOLD_M, "low": ORANGE, "high": WOOD, "wall": STONE}[kind])
    o = bpy.data.objects.new(kind, me)
    scene.collection.objects.link(o)
    o.location = (lane * LANE, y, 0)
    S["items"].append({"kind": kind, "lane": lane, "obj": o})


def spawn():
    lanes = random.sample([-1, 0, 1], 3)       # one lane is always free
    count = 2 if random.random() < min(.2 + .15 * S["level"], .8) else 1
    for lane in lanes[:count]:
        mesh_item(random.choice(["low", "high", "wall"]), lane, 36)
    for i in range(4):
        mesh_item("coin", lanes[2], 36 + i * 1.3)


def pose():
    running = S["z"] == 0
    swing = math.sin(S["run"] * 1.6) * .7 if running else .5
    for s in (-1, 1):
        hips[s].rotation_euler.x = swing * s
        arms[s].rotation_euler.x = -swing * s * .8
    runner.location = (S["x"], 0, S["z"])
    follow()
    runner.scale.z = .5 if S["slide"] > 0 else 1.0
    blink = S["safe"] > 0 and int(S["safe"] * 10) % 2 == 0
    for o in ROBOT_PARTS:
        o.hide_viewport = blink
    hp_text.data.body = f"{S['hp']} / 100"
    hp_bar.scale.x = max(S["hp"], 0) / 100
    coin_text.data.body = str(S["coins"])
    score_text.data.body = f"SCORE {score()}   BEST {max(S['best'], score())}"
    left = max(int(GOAL - S["dist"]), 0)
    quest_text.data.body = f"Portal: {left} m  (Level {S['level']})"
    far = 24 + 21 * (left / GOAL)              # temple gets closer as you run
    for o, home in TEMPLE_HOME.items():
        o.location = (home.x - 8.5, home.y + far, home.z)


def hit():
    S["hp"] = max(S["hp"] - 34, 0)
    S["safe"] = 1.2
    if S["hp"] == 0:
        S["state"] = "over"
        S["best"] = max(S["best"], score())
        msg_text.data.body = "GAME OVER - SPACE TO RETRY"


def update(dt):
    if S["state"] != "run":
        return
    speed = min(9 + 2 * S["level"], 20)
    move = speed * dt
    S["dist"] += move
    S["run"] += move
    S["next"] -= move
    S["safe"] = max(0.0, S["safe"] - dt)
    S["slide"] = max(0.0, S["slide"] - dt)
    if S["banner"] > 0:
        S["banner"] -= dt
        if S["banner"] <= 0:
            msg_text.data.body = ""
    if S["next"] <= 0:
        spawn()
        S["next"] = speed * 1.15
    S["x"] += (S["lane"] * LANE - S["x"]) * min(1, dt * 14)
    if S["z"] > 0 or S["vz"] > 0:
        S["vz"] -= 24 * dt
        S["z"] = max(0.0, S["z"] + S["vz"] * dt)
        if S["z"] == 0:
            S["vz"] = 0.0
    for o in SCROLL:
        o.location.y -= move
        if o.location.y < -11:
            o.location.y += PERIOD
    for it in list(S["items"]):
        o, kind = it["obj"], it["kind"]
        before = o.location.y
        o.location.y -= move
        if kind == "coin":
            o.rotation_euler.z += dt * 4
        gone = o.location.y < -9
        if before > 0 >= o.location.y and abs(it["lane"] * LANE - S["x"]) < LANE / 2:
            if kind == "coin":
                if S["z"] < 1.4:
                    S["coins"] += 1
                    gone = True
            elif S["safe"] == 0 and (kind == "wall" or (kind == "low" and S["z"] < .6)
                                     or (kind == "high" and S["slide"] == 0)):
                hit()
        if gone:
            bpy.data.objects.remove(o, do_unlink=True)
            S["items"].remove(it)
    if S["dist"] >= GOAL:                       # portal reached
        S["level"] += 1
        S["dist"] = 0.0
        S["hp"] = 100
        S["banner"] = 2.0
        msg_text.data.body = f"PORTAL REACHED!  LEVEL {S['level']}"
    pose()


def press(key):
    if key == "C":
        S["view"] = 1 - S.get("view", 0)
        follow()
        return
    if key == "SPACE" and S["state"] in ("ready", "over"):
        reset()
        S["state"] = "run"
        msg_text.data.body = ""
    elif key == "P" and S["state"] in ("run", "pause"):
        S["state"] = "pause" if S["state"] == "run" else "run"
        msg_text.data.body = "PAUSED" if S["state"] == "pause" else ""
    elif S["state"] == "run":
        if key in ("A", "LEFT_ARROW"):
            S["lane"] = max(-1, S["lane"] - 1)
        elif key in ("D", "RIGHT_ARROW"):
            S["lane"] = min(1, S["lane"] + 1)
        elif key in ("W", "UP_ARROW") and S["z"] == 0:
            S["vz"], S["slide"] = 8.5, 0.0
        elif key in ("S", "DOWN_ARROW"):
            S["slide"] = .7
            if S["z"] > 0:
                S["vz"] = -14.0


KEYS = {"W", "A", "S", "D", "P", "C", "SPACE", "UP_ARROW", "DOWN_ARROW", "LEFT_ARROW", "RIGHT_ARROW"}


class PORTAL_OT_run(bpy.types.Operator):
    bl_idname = "wm.portal_runner"
    bl_label = "Portal Runner"

    def invoke(self, context, event):
        self.token = bpy.app.driver_namespace["portal_token"] = time.time()
        self.last = time.time()
        self.seen = {}
        self.timer = context.window_manager.event_timer_add(1 / 30, window=context.window)
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type == "ESC" or bpy.app.driver_namespace.get("portal_token") != self.token:
            context.window_manager.event_timer_remove(self.timer)
            if event.type == "ESC":
                remove_hud()
            return {"FINISHED"}
        if event.type == "TIMER":
            now = time.time()
            update(min(now - self.last, .1))
            self.last = now
            fit_views(context.window, self.seen)
        elif event.type in KEYS:
            if event.value == "PRESS":
                press(event.type)
        else:
            return {"PASS_THROUGH"}
        return {"RUNNING_MODAL"}


def draw_line(body, y, size, color=(1, 1, 1, 1)):
    """Centred text in screen pixels, so it can never fall outside the window."""
    width = bpy.context.region.width
    blf.size(0, size)
    w = blf.dimensions(0, body)[0]
    if w > width * .95:
        size = int(size * width * .95 / w)
        blf.size(0, size)
        w = blf.dimensions(0, body)[0]
    blf.enable(0, blf.SHADOW)
    blf.shadow(0, 5, 0, 0, 0, 1)
    blf.shadow_offset(0, 2, -2)
    blf.color(0, *color)
    blf.position(0, (width - w) / 2, y, 0)
    blf.draw(0, body)
    blf.disable(0, blf.SHADOW)


def draw_hud():
    region, area = bpy.context.region, bpy.context.area
    # menu bars are drawn on top of the 3D view, so start below them
    top = region.height - sum(r.height for r in area.regions
                              if r.type in {"HEADER", "TOOL_HEADER"} and r.alignment == "TOP")
    size = max(14, min(34, region.height // 18))
    draw_line(f"SCORE {score()}    BEST {max(S['best'], score())}", top - size * 1.5, size)
    draw_line(f"HEALTH {S['hp']}    COINS {S['coins']}    LEVEL {S['level']}",
              top - size * 2.8, int(size * .7), (1, .85, .2, 1))
    middle = region.height * .6
    if S["state"] == "over":
        draw_line("GAME OVER", middle, size * 2, (1, .35, .2, 1))
        draw_line(f"Your score: {score()}", middle - size * 1.6, size)
        draw_line("Press SPACE to retry", middle - size * 3, int(size * .8))
    elif msg_text.data.body:
        draw_line(msg_text.data.body, middle, int(size * 1.4), (1, .75, .1, 1))


def remove_hud():
    handle = bpy.app.driver_namespace.pop("portal_hud", None)
    if handle:
        bpy.types.SpaceView3D.draw_handler_remove(handle, "WINDOW")


def fit_views(window, seen):
    """Keep the whole camera picture inside each 3D view, also after resizing."""
    for area in window.screen.areas:
        if area.type != "VIEW_3D":
            continue
        region = next(r for r in area.regions if r.type == "WINDOW")
        key, shape = area.as_pointer(), (region.width, region.height)
        if seen.get(key) != shape:
            seen[key] = shape
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.show_gizmo = False
            space.show_region_toolbar = False
            space.shading.type = "MATERIAL"
            space.shading.use_scene_world = True
            space.shading.use_scene_lights = True
            space.region_3d.view_perspective = "CAMERA"
            with bpy.context.temp_override(window=window, area=area, region=region):
                bpy.ops.view3d.view_center_camera()
        area.tag_redraw()


def launch():
    old = bpy.app.driver_namespace.get("portal_class")
    if old:
        try:
            bpy.utils.unregister_class(old)
        except RuntimeError:
            pass
    bpy.utils.register_class(PORTAL_OT_run)
    bpy.app.driver_namespace["portal_class"] = PORTAL_OT_run
    remove_hud()
    score_text.hide_viewport = msg_text.hide_viewport = True
    bpy.app.driver_namespace["portal_hud"] = bpy.types.SpaceView3D.draw_handler_add(
        draw_hud, (), "WINDOW", "POST_PIXEL")
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = "MATERIAL"
            space.shading.use_scene_world = True
            space.shading.use_scene_lights = True
            space.region_3d.view_perspective = "CAMERA"
            region = next(r for r in area.regions if r.type == "WINDOW")
            with bpy.context.temp_override(window=window, area=area, region=region):
                bpy.ops.wm.portal_runner("INVOKE_DEFAULT")
            return
    print("Open a 3D Viewport, then run the script again")


reset()
if not bpy.app.background:
    launch()
