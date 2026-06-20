# Design metric suite — `design/metrics.py`

Image checks on a rendered level frame (`HxWx3` float, sRGB, `[0,1]`). They raise
the floor and make reasoning explicit; they capture ~half of "good". Pure numpy,
no external deps. Loaded via `bpy` (`load_png`) or fed an array directly.

## Runner / interface
- A metric is a function `f(img, ...) -> dict|scalar`.
- `summary(img)` → flat dict of the luminance metrics (UNCHANGED, backward compatible).
- `summary(img, regions=..., tags=..., weights=...)` → the same dict PLUS
  `color_identity` and `value_entropy_intent`. Passing no `regions` adds no keys
  and changes no existing values.
- `summary_for(path, regions=None, tags=None, weights=None)` loads a PNG and calls `summary`.

## Region / side input (REQUIRED for Metric A; optional for Metric B)
The suite has **no side/region info by default**. Metrics that need it take
`regions = {name: HxW bool mask}`. Build masks for a real frame with
`design/regions.render_region_masks(scene, {side: [obj_names...]}, out_dir, res)`
— it renders one occlusion-correct silhouette pass per side (white-emissive on a
black world, others hidden) aligned to the active camera, and restores the scene.
With fewer than 2 masks, Metric A returns `{"applicable": False, "warning": ...}`
rather than guessing.

---

## Metric A — `color_identity(img, regions, config=None)`
Are opposing sides visually distinct by COLOUR, including for colourblind players?

- Representative colour per side = median of the masked pixels.
- Perceptual distance = **CIEDE2000** (ΔE00), not raw RGB. (sRGB→linear→XYZ→CIELAB,
  D65; ΔE00 verified against Sharma's reference vector = 2.0425.)
- Colourblind pass: simulate **protanopia / deuteranopia / tritanopia**
  (Machado 2009, severity 1.0, applied in linear RGB), recompute ΔE00 under each.
- Reports the **worst-case** ΔE00 across normal + 3 CVD types and **names the
  worst condition**. `separated = worst_case >= delta_e_threshold`.

Output keys: `applicable, separated, score` (worst-case ΔE00), `worst_condition,
worst_pair, per_condition_delta_e, normal_delta_e, threshold,
representative_srgb, reasoning`.

Config `IDENTITY_CONFIG` (override via `config=`):
- `delta_e_threshold` = **15.0** — "distinct at a glance" (chosen above the ~10
  "noticeable" floor so a side pair must be clearly, not marginally, distinct).
- `cvd_types` = `["protanopia","deuteranopia","tritanopia"]`.
- `min_region_px` = 25 — smaller masks are treated as absent.

Note (verified): a **blue/orange** pair is colourblind-SAFE (worst-case ≈ normal),
so the metric passes it; a **red/green** pair separates in normal vision (ΔE00 ~74)
but **collapses under deuteranopia (ΔE00 ~6)** and is correctly failed.

---

## Metric B — `value_entropy_intent(img, regions, tags=None, weights=None, config=None)`
Region-weighted, intent-aware massing entropy. Does NOT replace `value_entropy`
(kept byte-identical for backward compatibility).

- Per-region luminance-histogram entropy; weighted aggregate.
- A region tagged `intentional_void` / `dramatic_dark` is scored against the
  EXPECTATION of low entropy: low → correct (excluded from the massing penalty);
  unexpectedly HIGH → flagged ("void tag violated").
- Solves the Phase-3 problem where a deliberate dark field dragged global entropy
  down and the reviewer had to override by eye.

Output: `applicable, weighted_entropy, per_region (entropy/tag/px/verdict),
exempted, flagged, reasoning`.

Config `INTENT_CONFIG`: `bins`=8, `void_max_entropy`=1.0 (bits a tagged void may
have), `default_weight`=1.0, `void_weight`=0.0 (a satisfied void's contribution),
`void_tags`=`["intentional_void","dramatic_dark"]`.

---

## Tests
- `design/test_metrics_color.py` — synthetic fixtures (deterministic): blue/orange
  separable, grey/grey poor, red/green CVD-collapse caught; dark-void not
  penalized, flat/muddy still low; void-violation flagged; backward compat.
- `design/validate_real.py` — REAL frames: rebuilds the conflict2 arenas, renders
  beauty + ID masks, runs `color_identity`. Blue/orange → separated; grey/grey → not.

Run either with `blender -b --python <file>` (uses Blender's bundled numpy).

## Scope
In scope: these two metrics, tests, config, this doc. **Out of scope:** anything
temporal (pacing/tension) or player-response-bound (occlusion intrigue, landmark
relevance, "is the route fun") — no still-frame metric reaches those; no stubs added.

## Known limitations (carried forward, not silently fixed)
- `value_entropy` (global) still penalizes dark scenes — that's why Metric B
  exists; the old metric is unchanged for compatibility.
- `symmetry` is luminance-based → confounded by off-axis lighting (valid only on
  flat/centered/top-down views). Metric A is likewise affected by how strongly the
  scene lighting desaturates side colours (lit cover trends toward grey, lowering
  ΔE00) — judge the `representative_srgb` + reasoning, not the bare number.
