"""Terapkan perbaikan material avatar Roblox di Blender (headless).

Memperbaiki: kepala tembus (alpha Rig10), rambut tembus (alpha Handle1-4 jadi potongan keras),
decal wajah dicampur ke warna kulit, dan lampu area sesuai skala model.

Run: python blender_cli.py script fix_avatar_materials.py -- <obj> <out_blend> [--light-w 2000]
"""
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
obj_path, out_blend = argv[0], argv[1]
light_w = float(argv[argv.index("--light-w") + 1]) if "--light-w" in argv else 2000.0

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj_path)

# Tekstur di .mtl menunjuk ke path lama; ambil dari folder OBJ.
obj_dir = os.path.dirname(os.path.abspath(obj_path))
for img in bpy.data.images:
    local = os.path.join(obj_dir, os.path.basename(img.filepath))
    if not os.path.exists(img.filepath) and os.path.exists(local):
        img.filepath = local
        img.reload()


def principled(nt):
    return next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")


def unlink_alpha(nt, bsdf):
    for l in list(nt.links):
        if l.to_node == bsdf and l.to_socket.name == "Alpha":
            nt.links.remove(l)


# Rambut/aksesori: potongan keras di alpha 0.5, tanpa bayangan tembus.
for mat in bpy.data.materials:
    if not mat.use_nodes or not mat.name.startswith("Handle"):
        continue
    nt = mat.node_tree
    bsdf = principled(nt)
    src = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.outputs["Alpha"].is_linked), None)
    if src is None:
        continue
    alpha_node = src
    unlink_alpha(nt, bsdf)
    thr = nt.nodes.new("ShaderNodeMath")
    thr.operation = "GREATER_THAN"
    thr.inputs[1].default_value = 0.5
    nt.links.new(alpha_node.outputs["Alpha"], thr.inputs[0])
    nt.links.new(thr.outputs["Value"], bsdf.inputs["Alpha"])
    mat.surface_render_method = "DITHERED"

# Kepala/wajah (Rig10): kulit tetap opaque, decal dicampur di atas warna kulit.
for mat in bpy.data.materials:
    if not mat.use_nodes or not mat.name.startswith("Rig10"):
        continue
    nt = mat.node_tree
    bsdf = principled(nt)
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("Rig10")), None)
    if tex is None:
        continue
    skin = tuple(mat.diffuse_color)[:3]
    unlink_alpha(nt, bsdf)
    bsdf.inputs["Alpha"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    mix.inputs["Color1"].default_value = (*skin, 1.0)
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tex.outputs["Color"], mix.inputs["Color2"])
    nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    mat.surface_render_method = "DITHERED"

# Lampu area: 2000 W kiri-kanan, diarahkan ke pusat avatar.
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
hi = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
center, dims = (lo + hi) / 2, hi - lo
radius = dims.length / 2
scene = bpy.context.scene
for name, sign in (("AreaLeft", -1), ("AreaRight", 1)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = light_w
    ld.shape = "SQUARE"
    ld.size = radius * 1.2
    lo_obj = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo_obj)
    lo_obj.location = center + Vector((sign * radius * 1.6, radius * 1.6, dims.z * 0.3))
    lo_obj.rotation_euler = (center - lo_obj.location).to_track_quat("-Z", "Y").to_euler()

# Kamera dan viewport Material Preview.
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scene.collection.objects.link(cam)
cam.location = center + Vector((0.0, radius * 3.0, dims.z * 0.05))
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
for win in bpy.context.window_manager.windows:
    for area in win.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.type = "MATERIAL"

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend))
print("saved", out_blend, "meshes", len(meshes), "light_w", light_w)
