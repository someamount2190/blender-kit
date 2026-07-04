---
key: photoreal-human-mpfb
kind: technique
---
# photoreal-human-mpfb — technique learnings

One file per technique (keeps the catalog from bloating). Consult this
BEFORE building 'photoreal-human-mpfb'; record new learnings only after a render/inspect
verified them.

## 2026-07-04 — Photoreal humans headless: MPFB pipeline behind blendkit.human
Primitives top out at stylized busts — photoreal = INTEGRATION, not more primitives. blendkit.human wraps it: generate_human(macro, skin, eyes, eyebrows, eyelashes, hair) -> MPFB basemesh + equipped assets; hdri_world() (CC0 .hdr in assets/hdri); key_light(); portrait() (Cycles, denoise, 85mm, DOF f/2.8). GOTCHAS (all hit + fixed): (1) macro_detail_dict must be COMPLETE incl. race sub-dict — MPFB KeyErrors on partial dicts; overlay user values onto TargetService.get_default_macro_info_dict(), never hand-build; (2) a failed create_human can leave a stray basemesh in the scene — generate once, cleanly; (3) skin via HumanService.set_character_skin(mhmat, skin_type='ENHANCED_SSS'), eyes need material_type='PROCEDURAL_EYES', grooms use MAKESKIN; (4) asset packs are separate CC0 zips unzipped into LocationService.get_user_data(); extension install needs Blender online-access pref enabled once; (5) pick HAIR that shows the face for portraits (long-bang styles occlude an eye); (6) head_bbox framing: the sphere-fit uses the bbox DIAGONAL — over-deep boxes read as wide shots; (7) AABB gates (failure_scan/overlaps) are noise on 19k-vert fitted assets — the gates that matter are VIEW + Gate 9.7 cold critique. Cycles CPU = minutes/frame; look-dev at 32 samples.
- verified_by: _tmp/photoreal/portrait_v2.png + portrait_final.png (Blender 5.1.2 headless, MPFB 2.0.16, all CC0 assets)

## 2026-07-04 — Gate 9.7 round on the portrait: skin de-waxing + studio ratio + framing mechanics
Cold critic verdict on the raw pipeline output: 'placeholder materials under placeholder lighting' — and the fixes were all DIALS, not new tech: (1) MPFB's ENHANCED_SSS group ALREADY exposes pores/SSS/clearcoat as group inputs but ships them near-zero (SSS strength 0.2, radius scale 0.1 = the wax); human.skin_micro_detail() sets the verified SKIN_TUNE (pore strength 0.45, SSS 0.6 @ radius scale 0.2 R-dominant, clearcoat 0.12, flush mix 0.10; lips clearcoat 0.4). CAUTION: SSS 1.0 + clearcoat 0.18 went MILKY-pallid — more subsurface is not more real. Do not inject nodes; the group inputs are the API. (2) HDRI-only light = shadowless mush: human.portrait_lighting() drops HDRI to 0.35 fill + 160W key WELL OFF the camera axis + cool rim behind = ratio, core shadows, catchlights, hair separation. (3) Framing: to put eyes in the upper third, PARALLEL-drop the camera (headroom=0.09) after sphere-fit framing — extending the framing bbox instead just zooms OUT (sphere fit uses the diagonal); margin 0.92 crops at the clavicle (head-and-shoulders, no torso). ACCEPTED (pack/pipeline limits, listed): mesh-card hair (no strand groom/baby hairs/flyaways), procedural-not-scan skin, no tearline/limbal ring/gaze-convergence rig on the eyes, simplified neck/shoulder anatomy, symmetric neutral expression (no pose rig), plain backdrop.
- verified_by: _tmp/photoreal/portrait_final.png (round 3: head upper-third, keyed ratio, de-waxed skin; Cycles 128 denoised)
