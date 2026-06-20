"""render.py — canonical render views + contact sheet + render log.

Design goals:
  * Always produce a PERSPECTIVE framed view and an ORTHO top "blueprint" view
    so overlaps/alignment are visible from two complementary angles.
  * Default to Eevee; on any render failure (EGL/GPU/segfault/black) fall back
    to Cycles on CPU automatically.
  * Write a contact sheet (all views stitched) so one PNG tells the whole story.
  * Write a plain-text render log capturing engine, timing, fallbacks, outputs.
"""

import os
import time

import bpy
import numpy as np

from . import camera as bk_camera
from . import compat


def _scene_has_refraction(scene):
    """Any object with a material that requests refraction?"""
    from . import material as bk_material
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        for slot in obj.material_slots:
            if slot.material and bk_material.needs_refraction(slot.material):
                return True
    return False


def _set_engine(scene, engine, samples):
    if engine == "CYCLES":
        compat.ensure_cycles_available()
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
    else:
        scene.render.engine = compat.eevee_engine_id()
        ee = getattr(scene, "eevee", None)
        # EEVEE sampling attr name differs across versions; set what exists
        if ee is not None and hasattr(ee, "taa_render_samples"):
            ee.taa_render_samples = samples
        # EEVEE renders glass/transmission as opaque unless scene raytracing
        # (EEVEE Next) / SSR is on. Enable it only when a refractive material
        # is present, so opaque scenes keep the cheaper path.
        if ee is not None and _scene_has_refraction(scene):
            if hasattr(ee, "use_raytracing"):
                ee.use_raytracing = True       # EEVEE Next (4.2+/5.x)
            if hasattr(ee, "use_ssr"):
                ee.use_ssr = True              # legacy EEVEE
            if hasattr(ee, "use_ssr_refraction"):
                ee.use_ssr_refraction = True


def _mean_luminance(filepath):
    """Mean brightness of a rendered PNG in [0,1], for black-frame detection."""
    img = bpy.data.images.load(filepath, check_existing=False)
    try:
        px = np.array(img.pixels[:], dtype=np.float32)
        if px.size == 0:
            return 0.0
        rgba = px.reshape(-1, 4)
        return float(rgba[:, :3].mean())
    finally:
        bpy.data.images.remove(img)


def render_still(filepath, scene=None, engine="EEVEE", samples=64,
                 resolution=(640, 480), log=None):
    """Render the active camera to `filepath`. Returns dict with engine used,
    seconds, mean luminance, and whether a fallback happened."""
    scene = scene or bpy.context.scene
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = filepath

    attempts = [engine]
    if engine != "CYCLES":
        attempts.append("CYCLES")  # deterministic single fallback

    last_err = None
    for eng in attempts:
        _set_engine(scene, eng, samples)
        t0 = time.time()
        try:
            bpy.ops.render.render(write_still=True)
            dt = time.time() - t0
            lum = _mean_luminance(filepath)
            info = {"engine": eng, "seconds": round(dt, 2), "luminance": round(lum, 4),
                    "fallback": eng != engine, "path": filepath, "error": None}
            if log is not None:
                log.line("render %s -> %s  (%.2fs, lum=%.4f%s)" % (
                    eng, os.path.basename(filepath), dt, lum,
                    ", FALLBACK" if info["fallback"] else ""))
            return info
        except Exception as e:  # EGL/GPU/segfault-recoverable/etc.
            last_err = e
            if log is not None:
                log.line("render FAILED on %s: %s" % (eng, e))
            continue
    return {"engine": None, "error": str(last_err), "path": filepath, "fallback": True}


def contact_sheet(paths, out_path, log=None):
    """Stitch same-size PNGs side by side into one contact-sheet PNG."""
    imgs = []
    h = w = None
    for p in paths:
        im = bpy.data.images.load(p, check_existing=False)
        iw, ih = im.size
        arr = np.array(im.pixels[:], dtype=np.float32).reshape(ih, iw, 4)
        imgs.append(arr)
        bpy.data.images.remove(im)
        h = ih if h is None else max(h, ih)
        w = iw if w is None else w

    if not imgs:
        return None
    gap = 8
    total_w = sum(a.shape[1] for a in imgs) + gap * (len(imgs) - 1)
    sheet = np.zeros((h, total_w, 4), dtype=np.float32)
    sheet[:, :, 3] = 1.0
    x = 0
    for a in imgs:
        ah, aw = a.shape[0], a.shape[1]
        sheet[0:ah, x:x + aw, :] = a
        x += aw + gap

    out = bpy.data.images.new("contact_sheet", width=total_w, height=h, alpha=True)
    out.pixels = sheet.reshape(-1).tolist()
    out.filepath_raw = out_path
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)
    if log is not None:
        log.line("contact_sheet -> %s (%dx%d, %d views)" % (out_path, total_w, h, len(imgs)))
    return out_path


class RenderLog:
    """Accumulates render-session notes and writes them to a text file."""

    def __init__(self, path):
        self.path = path
        self.lines = []
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def line(self, msg):
        self.lines.append(str(msg))
        print("[renderlog]", msg)

    def section(self, title):
        self.line("\n--- %s ---" % title)

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.lines) + "\n")
        return self.path


def canonical_views(out_dir, scene=None, basename="view", samples=64,
                    resolution=(640, 480), engine="EEVEE", log=None):
    """Render the two canonical views (framed perspective + ortho top blueprint)
    plus a front-ish perspective, write a contact sheet, and return a dict of
    output paths. Auto-frames cameras from the scene bounds.
    """
    scene = scene or bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    owns_log = log is None
    if owns_log:
        log = RenderLog(os.path.join(out_dir, "render.log"))
    log.section("canonical_views engine=%s samples=%d res=%s" % (engine, samples, resolution))

    # Set resolution FIRST so the auto-framing cameras compute FOV/ortho_scale
    # against the real render aspect ratio (else the ortho top view clips).
    scene.render.resolution_x, scene.render.resolution_y = resolution

    outputs = {}

    # 1. framed 3/4 perspective
    persp = bk_camera.frame_scene(scene, name="persp_cam",
                                  direction=(1.0, -1.0, 0.6), make_active=True)
    scene.camera = persp
    p1 = os.path.join(out_dir, basename + "_persp.png")
    outputs["persp"] = render_still(p1, scene, engine, samples, resolution, log)

    # 2. front perspective
    front = bk_camera.frame_scene(scene, name="front_cam",
                                  direction=(0.0, -1.0, 0.15), make_active=True)
    scene.camera = front
    p2 = os.path.join(out_dir, basename + "_front.png")
    outputs["front"] = render_still(p2, scene, engine, samples, resolution, log)

    # 3. ortho top blueprint
    top = bk_camera.frame_scene_ortho_top(scene, name="top_cam", make_active=True)
    scene.camera = top
    p3 = os.path.join(out_dir, basename + "_top.png")
    outputs["top"] = render_still(p3, scene, engine, samples, resolution, log)

    sheet_paths = [outputs[k]["path"] for k in ("persp", "front", "top")
                   if outputs[k].get("error") is None]
    sheet = contact_sheet(sheet_paths, os.path.join(out_dir, basename + "_contact.png"), log)
    outputs["contact_sheet"] = sheet

    if owns_log:
        log.save()
    outputs["log"] = log.path
    return outputs
