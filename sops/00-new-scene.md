# SOP 00 — New Scene (build from scratch)

Numbered gates. **No gate may be skipped.** Each states what PASS looks like.
Copy `scripts/new_scene.py` as your starting point — it implements gates 2–9.

---

### Gate 1 — Environment verified
- Run `sops/04-env-verify.md` once per machine/session.
- **PASS:** binary located, version known, one-cube test render produced AND
  viewed. If you cannot view a PNG, STOP — the visual loop is the whole point.

### Gate 1.5 — Research proportions (representational objects only)
- If building a recognizable real-world object (sword, chair, car, rifle, …),
  do NOT guess dimensions from your prior — that yields "slightly off scale /
  edge & point placement" errors.
- **Consult FIRST:** `references/objects/INDEX.md` → if the object has an entry,
  open `references/objects/<slug>.md` and build from it (skip re-research).
- **If new:** follow `references/proportions.md` — find 5–10 sourced references,
  synthesize a HELD BELIEF, keep the numbers as comments in the scene script.
- **Record RATIOS and ALIGNMENTS, not just absolute sizes** (for multi-part
  objects): part-to-part ratios (e.g. crossguard ≈ 4× blade width; barrel ≈ 3×
  receiver) and which parts must align on which axis (sights on the centreline;
  barrel group coaxial). Verify at ship with `inspect.check_ratios` /
  `inspect.check_alignment`. A part can be right alone but wrong vs its neighbour.
- Skip for abstract/blockout-only scenes (tactical massing, primitives).
- **PASS:** a sourced held-belief (from the object file or fresh research) exists,
  or this gate is N/A, before any geometry is placed.

### Gate 1.6 — Research failure points (every build initiates this)
- **Consult the baseline:** read `references/failures/INDEX.md` — the
  community-sourced common-failure baseline (floating/disconnected geometry,
  n-gons, non-manifold, flipped normals, doubles, wrong scale, intersecting,
  detail-too-early, unapplied transforms) and any object-specific entries.
- **Then search the community** for THIS object's known modeling pitfalls
  ("common mistakes modeling a <X>"); add any new failure mode you find via
  `record_learning.py --kind failure`.
- **PASS:** you know the failure modes to avoid for this build (and the checks
  that catch them) before placing geometry.

### Gate 2 — Blockout geometry (data API only)
- Build with `blendkit.build` (`add_box/cylinder/plane/...`, `grid`, `array`).
- Place objects in METERS, to the held-belief numbers when Gate 1.5 applies.
  Keep each object's underside on its support (a box of height h on the floor
  has `location.z = h/2`).
- **NEVER** `bpy.ops.mesh.*` / `bpy.ops.object.*`. **NEVER** set rotation in
  raw radians — use `transform.set_rotation_deg`.
- **PASS:** all intended objects exist; `len(scene.objects)` matches your plan.

### Gate 3 — Materials
- Assign via `material.assign(obj, material.concrete()/metal()/...)`.
- All Principled writes go through `compat.principled_set` (done for you inside
  `material.py`). Do not index `bsdf.inputs['Specular']` directly.
- **PASS:** every visible object has a material slot; no KeyError on sockets.

### Gate 4 — Lighting
- `light.three_point(target=...)` for product/blockout; `light.sun()` exterior.
- Add `light.world_sky(strength=0.3..0.5)` so nothing is pure black.
- **PASS:** at least one light OR world lighting present (preflight enforces).

### Gate 5 — Frame the camera
- `camera.frame_scene(direction=(...))` auto-fits the whole scene; it sets clip
  planes from the bounds so nothing is clipped.
- **PASS:** `scene.camera` is set.

### Gate 6 — Preflight (ABORT gate)
- `preflight.check()`; print `format_check`.
- **PASS:** `result["ok"] is True`. On FAIL, fix the listed errors (no light,
  camera not aimed, NaN/zero-scale) and re-run. Do NOT render on a failed preflight.

### Gate 7 — Render canonical views
- `render.canonical_views(out_dir, samples=48, resolution=(640,480))`.
- Produces framed perspective + front + ortho-top "blueprint" + a contact sheet,
  and a `render.log`. Eevee default; Cycles-CPU fallback is automatic.
- **PASS:** contact sheet PNG written; render.log shows non-zero luminance per
  view (a `lum≈0` view means black — go to SOP 03).

### Gate 8 — Inspect
- `inspect.scene_report()` (also printed into the log).
- **PASS:** you have read the report. Note every entry under OVERLAPS / FLOATING
  / DEGENERATE.

### Gate 9 — VIEW + fix (the loop)
- Open the contact sheet (and individual PNGs) with your image tool. Actually
  look: overlaps, gaps/floating, clipping, wrong scale, intersections,
  off-frame objects.
- Cross-check what you see against the inspect report. Fix in code (move/scale/
  reseat objects, re-frame camera), then **return to Gate 6**.
- **PASS:** inspect report is clean (`ok: True`) AND the render visually holds
  on your own inspection. Only now proceed.

### Gate 9.5 — Failure scan (SHIP GATE — run on EVERY build)
- `inspect.failure_scan()` — catches the failures the overlap report misses,
  even on dense/organic models where you skip `scene_report`:
  **below_ground**, **floating** (a part not connected — STRICT: a gap fails
  even if "close"; every part must touch/overlap another), **degenerate**.
- Also confirm `inspect.topology_report()` (n-gons/doubles) if heading to
  subdiv/anim/export.
- **PASS:** `failure_scan` is CLEAN (`ok: True`). FLOATING/BELOW-GROUND are NOT
  "judgment calls" — fix them (connect to the parent surface; cap/raise above
  the floor; or scan-and-remove the strays). Never ship a build you have not
  failure-scanned.

### Gate 10 — Report
- State what you built, cite the contact sheet path you viewed, and paste the
  final inspect + failure-scan summary. If anything is still imperfect, say so
  explicitly — never claim "looks good" you did not verify by eye.

### Gate 11 — Record learnings (only what the render/inspect VERIFIED)
- Route per-key learnings (don't bloat one catalog, don't hand-edit the index):
  - object-specific (dimensions/anatomy/build/topology surprises) →
    `python scripts/record_learning.py --kind object --key "<obj>" --verified-by "<render>" …`
  - material/texture-specific (shader values, lighting that made it read) →
    `… --kind material --key "<material>" …`
- Only record what a pass proved; cite the render in `--verified-by`. Skip for
  throwaway/abstract scenes.
- **PASS:** new verified learnings are in their per-key files (or none to record).
