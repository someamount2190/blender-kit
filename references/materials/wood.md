---
key: wood
kind: material
---
# wood — material learnings

One file per material (keeps the catalog from bloating). Consult this
BEFORE building 'wood'; record new learnings only after a render/inspect
verified them.

## 2026-06-21 — oak / matte wood
material.wood(color, roughness) added to material.py: Metallic 0, Roughness ~0.5, Specular 0.35. A FLAT base colour reads as wood in a blockout; grain needs a noise/wave texture (TODO). Light it with a standard three-point (warm key ~1.0/0.93/0.82, LOW fill for form) -- matte wood does NOT need the metal strip-softbox studio rig. Note: AgX view transform renders the albedo ~a stop lighter (a mid-brown 0.34/0.19/0.09 reads as honey-oak); pick the albedo darker than the tone you want.
- verified_by: _tmp/chair/chair_persp.png — reads as honey-oak with form
