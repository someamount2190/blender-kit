---
key: sword
kind: object
---
# sword — object learnings

One file per object (keeps the catalog from bloating). Consult this
BEFORE building 'sword'; record new learnings only after a render/inspect
verified them.

## 2026-06-21 — proportions + hilt + build/topology
PROPORTIONS (cm, 6 sources): total ~97; blade ~78 (0.8x total), width 4.5->2.6 base->pre-point, thick ~0.5; crossguard ~19 (4x blade width), ~2 bar; grip ~11 one-handed, ~2.8 thick; wheel pommel ~5.5 dia. HILT (back->blade): pommel (peened/threaded counterweight) | ferrule | grip (wood+leather, wire helix) | guard(quillons) | blade; tang = backbone. BUILD: lens 6-vtx cross-section + PROFILE taper to a point reads as a real blade (constant-width box looks blunt). Lay the sword FLAT -> the ortho-top canonical view is a perfect blueprint. Ferrule collars OVERLAP the grip on purpose (inspect flags it; not a bug). TOPOLOGY: cylinders ship n-gon caps -> build clean=True; custom blade -> build.cleanup() -> 0 n-gons.
- verified_by: _tmp/sword/sword_contact.png (proportions+topology); topology_report ok=True ngons=0
