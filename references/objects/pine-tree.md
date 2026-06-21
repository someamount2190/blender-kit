---
key: pine tree
kind: object
---
# pine tree — object learnings

One file per object (keeps the catalog from bloating). Consult this
BEFORE building 'pine tree'; record new learnings only after a render/inspect
verified them.

## 2026-06-21 — proportions + conifer build technique
PROPORTIONS (m, Britannica+search): height 12-24 (build ~14); STRAIGHT trunk Ø up to ~1 base, tapers to a POINT; conical/pyramidal crown in regular WHORLS (annual tiers); crown spread ~5-7 (bottom branches ~3, shrinking to the top). BUILD: trunk = bmesh rings, taper r=(1-t)^1.4 -> point (NOT leaning like a palm; conifers are straight). CROWN = stacked WHORLS/tiers: at each of ~13 heights place a ring of branches; branch LENGTH decreases linearly with height (conical), MORE branches lower, drooping (elev negative, more droop at the base), azimuth offset per tier + jitter. BRANCH = BOTTLEBRUSH, the key conifer difference vs the palm frond: needles radiate AROUND the twig (tip = cos(a)*nl, fwd, sin(a)*nl for a = k*2pi/around + i*0.7 spiral), NOT a flat planar leaflet row. Pointed LEADER = a few short upright branches at the very top. DENSITY LESSON: v1 (around=5, sparse tiers, strong droop) looked wispy/scraggly; v2 (around=7, segs 18, more+lower branches, gentler droop, wider base) reads as a full pine. Inspect = same as palm: hundreds of intentional crown overlaps, judge by eye. Topology clean (needles=tris, trunk cleaned).
- verified_by: _tmp/pine/pine_contact.png — full conical conifer, tiered whorls, pointed top
