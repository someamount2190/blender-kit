"""build.py — primitive + array construction via bmesh / data API ONLY.

No bpy.ops anywhere, so nothing depends on the active object, mode, or 3D-view
context. Every function returns the created bpy object.

Sizes are full extents in METERS (a box size=(2,1,1) is 2 m along X).
`location` is the object origin in world space.
"""

import bmesh
import bpy

import math


def _new_mesh_object(name, collection=None):
    me = bpy.data.meshes.new(name + "_mesh")
    ob = bpy.data.objects.new(name, me)
    target = collection if collection is not None else bpy.context.scene.collection
    target.objects.link(ob)
    return ob, me


def _finish(ob, me, bm, location, smooth=None):
    """smooth: None -> flat (boxes/planes); 'all' -> every face smooth
    (spheres); 'sides' -> smooth curved sides but keep flat caps (cylinder/cone),
    detected by the face normal being near-vertical."""
    bm.normal_update()
    if smooth == "all":
        for f in bm.faces:
            f.smooth = True
    elif smooth == "sides":
        for f in bm.faces:
            f.smooth = abs(f.normal.z) < 0.99  # cap normals are ~±Z -> stay flat
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob.location = tuple(float(c) for c in location)
    return ob


def add_box(name="Box", size=(1.0, 1.0, 1.0), location=(0.0, 0.0, 0.0), collection=None):
    """Axis-aligned box. `size` = (x,y,z) full extents in meters. Centered on origin."""
    if isinstance(size, (int, float)):
        size = (size, size, size)
    sx, sy, sz = (float(s) for s in size)
    ob, me = _new_mesh_object(name, collection)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)  # unit cube, verts at +/-0.5
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    return _finish(ob, me, bm, location)


def add_plane(name="Plane", size=(1.0, 1.0), location=(0.0, 0.0, 0.0), collection=None):
    """Flat quad in the XY plane (z=0 locally). `size` = (x,y) full extents."""
    if isinstance(size, (int, float)):
        size = (size, size)
    sx, sy = (float(s) for s in size)
    ob, me = _new_mesh_object(name, collection)
    bm = bmesh.new()
    hx, hy = sx / 2.0, sy / 2.0
    vs = [
        bm.verts.new((-hx, -hy, 0.0)),
        bm.verts.new((hx, -hy, 0.0)),
        bm.verts.new((hx, hy, 0.0)),
        bm.verts.new((-hx, hy, 0.0)),
    ]
    bm.faces.new(vs)
    return _finish(ob, me, bm, location)


def add_cylinder(name="Cylinder", radius=0.5, height=1.0, segments=32,
                 location=(0.0, 0.0, 0.0), collection=None):
    """Z-up cylinder centered on origin, capped."""
    ob, me = _new_mesh_object(name, collection)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=int(segments),
        radius1=float(radius),
        radius2=float(radius),
        depth=float(height),
    )
    return _finish(ob, me, bm, location, smooth="sides")


def add_cone(name="Cone", radius=0.5, height=1.0, segments=32,
             location=(0.0, 0.0, 0.0), collection=None):
    ob, me = _new_mesh_object(name, collection)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=int(segments),
        radius1=float(radius), radius2=0.0, depth=float(height),
    )
    return _finish(ob, me, bm, location, smooth="sides")


def add_uv_sphere(name="Sphere", radius=0.5, segments=32, rings=16,
                  location=(0.0, 0.0, 0.0), collection=None):
    ob, me = _new_mesh_object(name, collection)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm, u_segments=int(segments), v_segments=int(rings), radius=float(radius),
    )
    return _finish(ob, me, bm, location, smooth="all")


def add_ground(name="Ground", size=20.0, location=(0.0, 0.0, 0.0), collection=None):
    """Convenience: a large floor plane at z=location.z. Returns the plane."""
    return add_plane(name, size=(size, size), location=location, collection=collection)


# --- duplication helpers --------------------------------------------------

def grid(obj, count_x=3, count_y=3, spacing=(2.0, 2.0), collection=None,
         name=None, linked=True):
    """Tile copies of `obj` on an XY grid. The original occupies cell (0,0).

    Returns the full list of objects (including the original). `linked=True`
    shares mesh data (cheap); False makes independent meshes.
    """
    sx, sy = (float(s) for s in spacing)
    base = obj.location.copy()
    target = collection if collection is not None else (
        obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection
    )
    out = [obj]
    for ix in range(count_x):
        for iy in range(count_y):
            if ix == 0 and iy == 0:
                continue
            copy = _duplicate(obj, target, linked, name, ix, iy)
            copy.location = (base.x + ix * sx, base.y + iy * sy, base.z)
            out.append(copy)
    return out


def array(obj, count=5, offset=(2.0, 0.0, 0.0), collection=None, name=None, linked=True):
    """Linear array of `count` total objects along `offset`."""
    ox, oy, oz = (float(o) for o in offset)
    base = obj.location.copy()
    target = collection if collection is not None else (
        obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection
    )
    out = [obj]
    for i in range(1, count):
        copy = _duplicate(obj, target, linked, name, i, 0)
        copy.location = (base.x + i * ox, base.y + i * oy, base.z + i * oz)
        out.append(copy)
    return out


def _duplicate(obj, target, linked, name, i, j):
    new_name = (name or obj.name) + "_%d_%d" % (i, j)
    if linked:
        data = obj.data
    else:
        data = obj.data.copy()
    copy = bpy.data.objects.new(new_name, data)
    copy.rotation_euler = obj.rotation_euler.copy()
    copy.scale = obj.scale.copy()
    target.objects.link(copy)
    return copy
