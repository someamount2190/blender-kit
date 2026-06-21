---
key: m14 rifle
kind: object
---
# m14 rifle — object learnings

One file per object (keeps the catalog from bloating). Consult this
BEFORE building 'm14 rifle'; record new learnings only after a render/inspect
verified them.

## 2026-06-21 — proportions + multi-part build
PROPORTIONS (m, Wikipedia/GlobalSecurity): overall ~1.12; barrel ~0.56; 7.62mm; 20-rnd magazine; WALNUT stock + BLUED steel. BUILD along +X (muzzle +X, butt -X), bore axis z=0.05. PARTS (10): STOCK = a bmesh SIDE-PROFILE polygon (butt/comb/semi-pistol-grip/forend in XZ) extruded in Y -> one contoured wood piece (cleanup de-ngons the caps); BARREL GROUP coaxial on z=0.05 = barrel/flash-suppressor/gas-cylinder cylinders rotated set_rotation_deg(0,90,0) to lie along X; RECEIVER box; MAGAZINE box hanging below, tilted -6deg, overlapping the receiver bottom so it CONNECTS; front/rear SIGHTS small boxes on barrel/receiver; trigger guard+trigger. All joints OVERLAP so failure_scan is CLEAN (10 parts connected, 0 floating). GUN LESSONS (Polycount/CGMA/80lv): block out the SILHOUETTE first (guns are extremely proportion-sensitive); CONTRAST materials (warm walnut vs dark blued steel -- NOT all one shiny metal). NOTES: (a) a rifle is NOT axially symmetric, so inspect.axis_alignment flags the intentional off-axis mag/stock/sights -- informational only; the barrel GROUP is coaxial by construction (build it that way). (b) when a model hangs below z=0 (the magazine), put the ground there AND pass failure_scan(floor_z=ground_z) or you get false below-ground hits.
- verified_by: _tmp/m14/m14_contact.png — reads as an M14; failure_scan CLEAN (floor_z=-0.12), topology 0 ngons
