"""Build the gold / magenta compass token in Blender.

Run headless:   python build_token.py            (with the `bpy` module installed)
or in Blender:  blender --python build_token.py  (or paste in the Scripting tab)

Outputs next to this file: token.blend, token.glb, render_front.png, render_3q.png
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
RENDER = "--no-render" not in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection


# ---------------------------------------------------------------- materials
def material(name, color, metallic=0.0, rough=0.3, emission=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


GOLD = material("Gold", (1.0, 0.55, 0.05), metallic=1.0, rough=0.22)
GOLD_DARK = material("GoldDark", (0.55, 0.27, 0.03), metallic=1.0, rough=0.35)
PINK = material("Pink", (0.95, 0.0, 0.16), rough=0.2, coat=1.0)
GEM = material("BlackGem", (0.004, 0.004, 0.006), rough=0.04, coat=1.0)

# inner disc: radial magenta glow fading to deep purple
DISC = bpy.data.materials.new("DiscGlow")
DISC.use_nodes = True
nt = DISC.node_tree
bsdf = nt.nodes["Principled BSDF"]
coord = nt.nodes.new("ShaderNodeTexCoord")
grad = nt.nodes.new("ShaderNodeTexGradient")
grad.gradient_type = "SPHERICAL"
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.35
ramp.color_ramp.elements[0].color = (0.10, 0.0, 0.07, 1)
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.elements[1].color = (1.0, 0.05, 0.6, 1)
mapping = nt.nodes.new("ShaderNodeMapping")
mapping.inputs["Scale"].default_value = (1.5, 1.5, 1.5)
nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
nt.links.new(mapping.outputs["Vector"], grad.inputs["Vector"])
nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = 0.35
bsdf.inputs["Roughness"].default_value = 0.35


# ---------------------------------------------------------------- helpers
def finish(obj, mat, bevel=0.0, segments=3, smooth=True):
    col.objects.link(obj)
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if bevel:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        mod.harden_normals = True
    return obj


def arc(name, r0, r1, z0, z1, a0, a1, mat, bevel=0.02):
    """Ring segment between radii r0..r1, heights z0..z1, angles a0..a1 (deg)."""
    full = abs(a1 - a0) >= 360
    n = max(4, int(abs(a1 - a0) / 3))
    bm = bmesh.new()
    rings = []
    for i in range(n if full else n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * c, r * s, z))
                      for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    count = len(rings)
    for i in range(count if full else count - 1):
        a, b = rings[i], rings[(i + 1) % count]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    if not full:
        bm.faces.new(rings[0])
        bm.faces.new(reversed(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish(bpy.data.objects.new(name, me), mat, bevel)


def disc(name, r, z0, z1, mat, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=128, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, (z0 + z1) / 2))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish(bpy.data.objects.new(name, me), mat, bevel)


def chaikin(pts, iterations=2):
    for _ in range(iterations):
        out = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            out.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
            out.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
        pts = out
    return pts


def extruded_shape(name, pts, z0, z1, mat, bevel=0.015, grow=0.0):
    """Filled 2D curve -> bevelled solid between z0 and z1, grown outward by `grow`."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.extrude = max((z1 - z0) / 2 - bevel, 0.0)
    cu.offset = grow - bevel  # keep the bevel inside the outline, then grow
    obj = bpy.data.objects.new(name, cu)
    obj.location.z = (z0 + z1) / 2
    col.objects.link(obj)
    cu.materials.append(mat)
    return obj


# ---------------------------------------------------------------- base & outer ring
disc("BackPlate", 0.90, -0.08, 0.00, GOLD_DARK, bevel=0.02)
arc("MidRing", 0.71, 0.83, -0.02, 0.035, 0, 360, GOLD_DARK, bevel=0.012)

OUTER = [  # a0, a1, r0, r1, z1
    (8, 80, 0.83, 0.98, 0.07),      # right, upper
    (-80, -8, 0.83, 0.98, 0.07),    # right, lower
    (100, 138, 0.83, 0.98, 0.07),   # top-left
    (148, 216, 0.88, 1.03, 0.06),   # left, pushed outward
    (226, 246, 0.83, 0.98, 0.07),   # bottom-left block
    (251, 263, 0.80, 0.93, 0.055),  # small bottom block
]
for i, (a0, a1, r0, r1, z1) in enumerate(OUTER):
    arc(f"OuterArc{i}", r0, r1, -0.06, z1, a0, a1, GOLD, bevel=0.022)

# ---------------------------------------------------------------- compass star
bm = bmesh.new()
top = bm.verts.new((0, 0, 0.125))
bot = bm.verts.new((0, 0, -0.03))
rim = []
for k in range(8):
    a = math.radians(45 * k)
    r = 1.22 if k % 2 == 0 else 0.385
    rim.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0.02)))
for k in range(8):
    a, b = rim[k], rim[(k + 1) % 8]
    bm.faces.new((top, a, b))
    bm.faces.new((bot, b, a))
me = bpy.data.meshes.new("Star")
bm.to_mesh(me)
bm.free()
finish(bpy.data.objects.new("Star", me), GOLD, smooth=False)  # faceted on purpose

# ---------------------------------------------------------------- inner ring & disc
arc("InnerRing", 0.62, 0.72, 0.0, 0.20, 0, 360, GOLD, bevel=0.035)
disc("InnerDisc", 0.63, 0.0, 0.13, DISC)

# ---------------------------------------------------------------- emblem
right = [(0.145 * math.cos(math.radians(a)), 0.02 + 0.145 * math.sin(math.radians(a)))
         for a in range(-90, 1, 15)]                       # bottom of the U notch
right += [(0.145, 0.34), (0.16, 0.41), (0.20, 0.435),      # inner wall, top of horn
          (0.48, 0.43),                                    # flared tip
          (0.37, 0.33), (0.34, 0.25), (0.33, -0.10),       # outer wall
          (0.0, -0.57)]                                    # bottom point
outline = right + [(-x, y) for x, y in reversed(right[1:-1])]
outline = chaikin(outline, 2)

extruded_shape("EmblemGold", outline, 0.13, 0.195, GOLD, bevel=0.02, grow=0.035)
extruded_shape("EmblemPink", outline, 0.13, 0.235, PINK, bevel=0.025)

gem = chaikin([(-0.13, -0.235), (0.13, -0.235), (0.0, -0.45)], 3)
extruded_shape("GemRim", gem, 0.22, 0.245, PINK, bevel=0.01, grow=0.022)
extruded_shape("Gem", gem, 0.22, 0.27, GEM, bevel=0.025)

# curves -> meshes, then parent everything to one root
bpy.ops.object.select_all(action="DESELECT")
for o in list(col.objects):
    if o.type == "CURVE":
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
bpy.ops.object.convert(target="MESH")
bpy.ops.object.select_all(action="DESELECT")

root = bpy.data.objects.new("Token", None)
col.objects.link(root)
for o in list(col.objects):
    if o is not root:
        o.parent = root

# ---------------------------------------------------------------- lights / camera / world
world = bpy.data.worlds.new("World")
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]            # dim warm environment for reflections
bg.inputs["Color"].default_value = (1.0, 0.9, 0.75, 1)
bg.inputs["Strength"].default_value = 0.45
white = wn.nodes.new("ShaderNodeBackground")   # but a clean white backdrop for the camera
lp = wn.nodes.new("ShaderNodeLightPath")
mix = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
wn.links.new(bg.outputs["Background"], mix.inputs[1])
wn.links.new(white.outputs["Background"], mix.inputs[2])
wn.links.new(mix.outputs["Shader"], wn.nodes["World Output"].inputs["Surface"])
scene.world = world


def light(name, kind, loc, energy, size=2.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(o)


light("Key", "AREA", (-1.8, 2.2, 3.0), 220, 2.5, (1.0, 0.96, 0.88))
light("Fill", "AREA", (2.5, -1.5, 2.5), 70, 3.0)
light("Rim", "AREA", (0.0, -3.0, 1.2), 60, 2.0, (1.0, 0.8, 0.6))

cam_data = bpy.data.cameras.new("Camera")
cam = bpy.data.objects.new("Camera", cam_data)
col.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 96
scene.cycles.use_denoising = False
scene.render.resolution_x = scene.render.resolution_y = 1000
scene.view_settings.view_transform = "Standard"


def shoot(name, loc, ortho):
    cam.location = loc
    cam.rotation_euler = (Vector((0, 0, 0.05)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO" if ortho else "PERSP"
    cam_data.ortho_scale = 2.7
    cam_data.lens = 60
    scene.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "token.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "token.glb"), export_apply=True,
                          export_cameras=False, export_lights=False)
if RENDER:
    shoot("render_front.png", (0, 0, 5), True)
    shoot("render_3q.png", (1.6, -3.2, 3.0), False)
    cam.location, cam_data.type = (0, 0, 5), "ORTHO"
    cam.rotation_euler = (0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "token.blend"))
print("DONE")
