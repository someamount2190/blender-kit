"""new_scene.py — template for a fresh scene that runs the MANDATORY LOOP.

Copy this, edit the BLOCKOUT section, and run via:
    scripts/run.sh scripts/new_scene.py
or directly:
    blender -b --python scripts/new_scene.py

It performs: blockout (data API) -> materials -> lighting -> frame camera ->
preflight (abort if garbage) -> canonical render -> inspect. It does NOT claim
success; it prints the inspect report + render paths for you to view and judge.
"""

import os
import sys

# --- make blendkit importable (this file lives in <skill>/scripts/) ---------
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS_DIR)

import bpy
from blendkit import build, transform, material, light, camera, render, preflight
from blendkit import inspect as bk_inspect

# output dir for this build's renders + log
OUT_DIR = os.path.join(SCRIPTS_DIR, "..", "renders", "new_scene")
OUT_DIR = os.path.normpath(OUT_DIR)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def blockout():
    """EDIT ME. Build geometry with the data API only. Keep objects resting on
    the ground (z bottom at floor) and non-overlapping unless intended."""
    ground = build.add_ground("Ground", size=12, location=(0, 0, 0))
    material.assign(ground, material.concrete())

    a = build.add_box("BoxA", size=(1, 1, 1), location=(-1.5, 0, 0.5))
    material.assign(a, material.plastic("Blue", color=(0.1, 0.3, 0.8, 1)))

    b = build.add_cylinder("Pillar", radius=0.5, height=2.0, location=(1.5, 0, 1.0))
    material.assign(b, material.metal("Steel"))
    return [ground, a, b]


def main():
    clear_scene()
    blockout()

    # lighting
    light.three_point(target=(0, 0, 1), distance=8, height=5)
    light.world_sky(strength=0.4)

    # camera (auto-framed to the whole scene)
    camera.frame_scene(direction=(1, -1.2, 0.6), make_active=True)

    # GATE: preflight — abort before a slow render if the frame is garbage
    pf = preflight.check()
    print(preflight.format_check(pf))
    if not pf["ok"]:
        print("PREFLIGHT_ABORT — fix the errors above before rendering.")
        return 1

    # GATE: inspect spatial sanity
    rep = bk_inspect.scene_report(print_it=True)

    # render canonical views (Eevee, Cycles-CPU auto-fallback)
    outs = render.canonical_views(OUT_DIR, samples=48, resolution=(640, 480))
    print("CONTACT_SHEET:", outs["contact_sheet"])
    print("RENDER_LOG:", outs["log"])
    print("INSPECT_OK:", rep["ok"])
    print("DONE — now VIEW the contact sheet and READ the inspect report. "
          "Do not report 'done' until it visually holds.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
