---
key: coconut palm
kind: object
---
# coconut palm — object learnings

One file per object (keeps the catalog from bloating). Consult this
BEFORE building 'coconut palm'; record new learnings only after a render/inspect
verified them.

## 2026-06-21 — proportions + organic build technique
PROPORTIONS (m, 3 sources): height 20-30 (build ~12 trunk + ~4.5 fronds for framing); trunk dia 0.30-0.45 tapering up (+basal swell); crown spread 6.7-10; 25-35 fronds each 4-6 (built 20); leaflets 0.6-0.9; coconut ~0.30. BUILD: TRUNK = bmesh rings lofted along a leaning (x=lean*t^2) tapered centreline with a basal swell, caps cleaned via build.cleanup. FROND = PINNATE, NOT a smooth blade: a central arching rachis (z=L*(rise*sin(0.6pi t) - droop*t^2)) with drooping leaflet TRIANGLES on both sides (tip out +/-X and down) -> feathery. KEY LESSON: a smooth V-blade frond reads as a spiky yucca/aloe; leaflets are what make it read as a COCONUT palm. Arrange ~20 fronds radially: make_frond then set_rotation_deg(0,0,360/N*i), location=crown; 2 tiers (vary length/rise/droop) for a natural crown. Coconuts = uv_sphere cluster just under the crown. INSPECT NOTE: a palm crown yields HUNDREDS of overlaps + many floats (all fronds radiate from ONE point, crown is ~12m up with nothing below) -- ALL intentional organic joins; inspect.scene_report is NOT useful for organic clustered crowns, judge by eye. Topology stays clean (fronds=tris, trunk cleaned, spheres=tri-poles, 0 ngons).
- verified_by: _tmp/coconut/coconut_contact.png — reads as a coconut palm; feathery crown + leaning trunk + palm shadow
