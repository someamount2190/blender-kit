"""camera.py — cameras + auto-framing.

frame_scene() computes the scene's world AABB and places a camera that fits the
whole thing in view (no clipping, no tiny-subject-in-the-distance), so you don't
have to guess coordinates.
"""

import math

import bpy
import mathutils

from . import inspect as bk_inspect
from . import transform


def add_camera(name="Camera", location=(0, -10, 6), look=(0, 0, 0),
               lens_mm=50.0, collection=None, make_active=True):
    data = bpy.data.cameras.new(name)
    data.lens = lens_mm
    ob = bpy.data.objects.new(name, data)
    target = collection if collection is not None else bpy.context.scene.collection
    target.objects.link(ob)
    ob.location = location
    transform.look_at(ob, look)
    if make_active:
        bpy.context.scene.camera = ob
    return ob


#: object name fragments treated as background context, not framing subjects
FLOOR_NAMES = ("Ground", "Floor")


def _scene_aabb(scene, ignore_names=FLOOR_NAMES):
    """AABB of the framing subjects. By default a large floor plane is excluded
    so the camera frames the actual props, not the empty floor. Falls back to
    ALL geometry when excluding would leave nothing (e.g. an empty stage)."""
    objs = bk_inspect.collect(scene)
    if not objs:
        return None
    if ignore_names:
        ig = tuple(ignore_names)
        subjects = [o for o in objs if not any(n in o["name"] for n in ig)]
        if subjects:
            objs = subjects  # only narrow when subjects remain
    lo = [min(o["bbox_min"][i] for o in objs) for i in range(3)]
    hi = [max(o["bbox_max"][i] for o in objs) for i in range(3)]
    return mathutils.Vector(lo), mathutils.Vector(hi)


def frame_scene(scene=None, name="Camera", direction=(1.0, -1.0, 0.6),
                lens_mm=50.0, margin=1.25, make_active=True, collection=None,
                ignore_names=FLOOR_NAMES):
    """Auto-frame the whole scene. Places a camera along `direction` from the
    scene center, far enough that the bounding sphere fits the field of view
    with `margin` headroom. Sets clip planes to enclose the scene. Returns the
    camera object.
    """
    scene = scene or bpy.context.scene
    bounds = _scene_aabb(scene, ignore_names)
    if bounds is None:
        return add_camera(name, lens_mm=lens_mm, collection=collection,
                          make_active=make_active)
    lo, hi = bounds
    center = (lo + hi) * 0.5
    radius = max((hi - lo).length * 0.5, 1e-3)

    data = bpy.data.cameras.new(name)
    data.lens = lens_mm
    # Fit the bounding SPHERE to the SMALLER of the horizontal/vertical FOV, so a
    # non-square render aspect can't clip the scene top/bottom (or sides). With
    # sensor_fit=AUTO the FOV axis follows the longer render dimension.
    sensor = data.sensor_width  # mm, default 36
    rx = max(scene.render.resolution_x, 1)
    ry = max(scene.render.resolution_y, 1)
    if rx >= ry:
        sensor_x, sensor_y = sensor, sensor * ry / rx
    else:
        sensor_x, sensor_y = sensor * rx / ry, sensor
    half_fov_x = math.atan((sensor_x * 0.5) / lens_mm)
    half_fov_y = math.atan((sensor_y * 0.5) / lens_mm)
    half_fov = min(half_fov_x, half_fov_y)
    dist = (radius * margin) / math.sin(half_fov)

    d = mathutils.Vector(direction)
    if d.length < 1e-9:
        d = mathutils.Vector((0, -1, 0))
    d.normalize()
    cam_loc = center + d * dist

    ob = bpy.data.objects.new(name, data)
    target = collection if collection is not None else scene.collection
    target.objects.link(ob)
    ob.location = cam_loc
    transform.look_at(ob, center)

    data.clip_start = max(0.01, dist - radius * margin - radius)
    data.clip_end = dist + radius * margin + radius
    if make_active:
        scene.camera = ob
    return ob


def frame_scene_ortho_top(scene=None, name="BlueprintCam", margin=1.15,
                          make_active=False, collection=None,
                          ignore_names=FLOOR_NAMES):
    """Orthographic top-down 'blueprint' camera that fits the scene footprint."""
    scene = scene or bpy.context.scene
    bounds = _scene_aabb(scene, ignore_names)
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    if bounds is not None:
        lo, hi = bounds
        center = (lo + hi) * 0.5
        fx = max(hi.x - lo.x, 1e-3)
        fy = max(hi.y - lo.y, 1e-3)
        # ortho_scale maps to the LONGER render axis (sensor_fit=AUTO); size it so
        # BOTH footprint axes fit with margin regardless of render aspect ratio,
        # otherwise the blueprint clips the scene on the short axis.
        rx = max(scene.render.resolution_x, 1)
        ry = max(scene.render.resolution_y, 1)
        if rx >= ry:
            ortho = max(fx, fy * rx / ry)
        else:
            ortho = max(fy, fx * ry / rx)
        data.ortho_scale = ortho * margin
        footprint = max(fx, fy)
        cam_z = hi.z + max(footprint, 1.0)
        loc = (center.x, center.y, cam_z)
    else:
        center = mathutils.Vector((0, 0, 0))
        data.ortho_scale = 10
        loc = (0, 0, 10)
    ob = bpy.data.objects.new(name, data)
    target = collection if collection is not None else scene.collection
    target.objects.link(ob)
    ob.location = loc
    transform.look_at(ob, (center.x, center.y, 0))  # straight down
    if make_active:
        scene.camera = ob
    return ob


def orbit_positions(center=(0, 0, 0), radius=10.0, height=4.0, count=8):
    """Return `count` camera positions evenly spaced on a circle around
    `center`, for turntable-style multi-view rendering."""
    cx, cy, cz = center
    out = []
    for i in range(count):
        a = 2.0 * math.pi * i / count
        out.append((cx + radius * math.cos(a), cy + radius * math.sin(a), cz + height))
    return out
