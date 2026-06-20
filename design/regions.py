"""regions.py — produce per-side region MASKS for Metric A / B from a Blender
scene. This is the clean mask interface the metric suite lacks by default.

`render_region_masks(scene, side_objects, ...)` renders one silhouette pass per
side (the side's objects as white-emissive on a black world, everything else
hidden) and thresholds it to an HxW boolean mask. The caller then samples the
BEAUTY render at those masks (color_identity) or the luminance (value_entropy_intent).

Why a real render rather than projecting object bounds: it is occlusion-correct
and matches the exact camera/resolution of the beauty frame, so masks line up
pixel-for-pixel. It mutates the scene but restores hide_render / materials /
world afterwards.
"""
import os
import bpy
import numpy as np


def _white_emissive():
    m = bpy.data.materials.new("__id_white__")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (1, 1, 1, 1)
    emi.inputs["Strength"].default_value = 1.0
    nt.links.new(emi.outputs["Emission"], out.inputs["Surface"])
    return m


def _load_lum(path):
    img = bpy.data.images.load(path, check_existing=False)
    try:
        w, h = img.size
        a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
        return 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    finally:
        bpy.data.images.remove(img)


def render_region_masks(scene, side_objects, out_dir, res=(480, 480),
                        lum_thresh=0.5, engine="BLENDER_EEVEE"):
    """side_objects = {side_name: [object_name, ...]}. Returns {side_name: HxW
    bool mask}, aligned to a render of the ACTIVE camera at `res`."""
    os.makedirs(out_dir, exist_ok=True)
    meshes = [o for o in scene.objects if o.type == "MESH"]
    saved_hide = {o.name: o.hide_render for o in meshes}
    saved_mats = {o.name: [m for m in o.data.materials] for o in meshes}
    saved_world = scene.world
    saved_engine = scene.render.engine
    saved_fp = scene.render.filepath
    saved_res = (scene.render.resolution_x, scene.render.resolution_y)

    black = bpy.data.worlds.new("__id_black__")
    black.use_nodes = True
    bg = black.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0, 0, 0, 1)
        bg.inputs["Strength"].default_value = 0.0
    white = _white_emissive()

    masks = {}
    try:
        scene.world = black
        scene.render.engine = engine
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.image_settings.file_format = "PNG"
        for side, names in side_objects.items():
            nameset = set(names)
            for o in meshes:
                o.hide_render = o.name not in nameset
                if o.name in nameset:
                    o.data.materials.clear()
                    o.data.materials.append(white)
            p = os.path.join(out_dir, "__mask_%s.png" % side)
            scene.render.filepath = p
            bpy.ops.render.render(write_still=True)
            masks[side] = _load_lum(p) > lum_thresh
            # restore materials for the side objects before the next pass
            for o in meshes:
                if o.name in nameset:
                    o.data.materials.clear()
                    for m in saved_mats[o.name]:
                        o.data.materials.append(m)
    finally:
        for o in meshes:
            o.hide_render = saved_hide[o.name]
            if list(o.data.materials) != saved_mats[o.name]:
                o.data.materials.clear()
                for m in saved_mats[o.name]:
                    o.data.materials.append(m)
        scene.world = saved_world
        scene.render.engine = saved_engine
        scene.render.filepath = saved_fp
        scene.render.resolution_x, scene.render.resolution_y = saved_res
        try:
            bpy.data.materials.remove(white)
        except Exception:
            pass
        try:
            bpy.data.worlds.remove(black)
        except Exception:
            pass
    return masks
