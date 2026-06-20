# DESIGN_LOG — per-pass record

Chronological. One block per pass: what was fetched, what was extracted, what the
render showed, what the metric said, and the verdict (RECORDED / DISCARDED /
CLICHE). Discards are first-class — logging why a platitude failed is as valuable
as a verified principle.

---

## Pass 1 — Layout (C1)
- fetched: https://book.leveldesignbook.com/process/layout
- extracted: (a) landmarks/area-naming aid player understanding; (b) debunk: "a layout is NOT a level"; plans can't prove a level works.
- built: pass1_layout_landmark.py — V: 7 identical crates in a ring; A: same ring + one tall lit tower. Same fixed camera.
- render+metric: focal_ratio 5.38→9.80, symmetry 0.97→0.62, skyline_var 0.053→0.125. Viewed pair: right has an obvious anchor, left none.
- verdict: RECORDED P1 (landmark anchor). CLICHE recorded ("a layout drawing proves the level works"). Note: Layout parent chapter is mostly process advice — sightlines/junctions live in Flow (next pass), not here.

## Pass 2 — Flow (C1)
- fetched: https://book.leveldesignbook.com/process/layout/flow
- extracted: (a) occluded sightline / uncertainty is more exciting than a clear straight path; (b) debunk: indirect routes/dead-ends not inherently bad; (c) debunk: restraint on verticality.
- built: pass2_flow_sightline.py — V: straight corridor, lit marker visible; A: dogleg, marker occluded. Same player-eye camera.
- render+metric: focal_ratio 14.58 (centered marker) → 9.35 (off-axis, hidden). Viewed pair: reward visible left, gone right.
- verdict: RECORDED P2 (occluded sightline) WITH the source's own non-universal caveat. 2 CLICHES recorded (dead-ends, verticality). Noted P1↔P2 tension for Phase 2.

## Pass 3 — Massing/Composition (C1)
- fetched: https://book.leveldesignbook.com/process/blockout/massing/composition
- extracted: (a) hierarchy = local contrast (same tower reads or not by context); (b) debunk: leading lines = "brain poison"; (c) debunk: spatial > shot composition, "screenshots aren't levels"; (d) sightline existence ≠ use.
- built: pass3_massing_contrast.py — IDENTICAL tower; V neighbours tall (3.6m), A neighbours short (0.8m). Same camera.
- render+metric: focal_ratio 4.21→5.85 (+39%). skyline_variation did NOT discriminate (0.136→0.113) — logged as a metric limitation. Viewed: tower blends left, dominates right.
- verdict: RECORDED P3 (hierarchy=local contrast), which SUPERSEDES naive P1. 3 CLICHES recorded (leading lines, screenshots/shot-comp, sightline-use).

## Pass 4 — Metrics (C1)
- fetched: https://book.leveldesignbook.com/process/blockout/metrics
- extracted: player 1.0×1.8 m; doorway 1.25×2.5 m; min passage ≥ 2× player width; stairs 30–35°.
- built: pass4_metrics_fit.py — V door 0.8×1.5, A door 1.4×2.4, with a 1.0×1.8 player reference standing in it.
- render+metric: inspect overlap count 3 (jambs+lintel) → 0. Viewed: player jams left, fits right.
- verdict: RECORDED P4 (build to player metrics). Discriminator is the skill's own inspect — exact, PREFLIGHT-class. Note for Phase 4: consider promoting a player-fit check into preflight/SOP.

## Pass 5 — Blockout (C1)
- fetched: https://book.leveldesignbook.com/process/blockout
- extracted: greybox simple shapes before detail; sculpting/splines are beginner distractions; wall≠floor value for readability.
- built: pass5_blockout_detail.py — same massing; V + ~50 deterministic greebles; A clean.
- render+metric: edge_density 0.0229→0.0107 (2.1×); focal_ratio 5.16→7.43. Viewed: buried left, legible right.
- verdict: RECORDED P5 (greybox before detail). Wall/floor value-separation NOT separately rendered → not recorded (demonstrate-or-discard).

## Pass 6 — Lighting (C3, WoLD / Magnar Jenssen)
- fetched: worldofleveldesign.com .../functional-lighting-magnar-jenssen.php
- extracted: light/dark contrast guides; bright exit = destination cue; functional vs decorative; don't over-hint.
- built: pass6_lighting_guidance.py — IDENTICAL two-exit room; V flat ambient, A right exit lit.
- render+metric: contrast 0.043→0.173, balance.dx 0.0→+0.055, symmetry 0.999→0.655, focal 4.25→7.15. Viewed: ambiguous left, clear pull right.
- verdict: RECORDED P6 (light guides). First C3 source. Noted conflict vs fairness (Phase 2).

## Pass 7 — Balance (C1)
- fetched: https://book.leveldesignbook.com/process/combat/balance
- extracted: symmetry (mirror/radial) = fairness floor; "prioritize fairness over balance"; symmetry feels artificial; asymmetric balance is hard.
- built: pass7_balance_symmetry.py — V cover one half, A mirrored both halves.
- attempt 1 (3/4 cam, three_point): symmetry 0.963 vs 0.954 — FAILED to discriminate (cover too small in frame). attempt 2 (bigger cover, closer): 0.955 vs 0.925 — still failed + wrong direction.
- ROOT CAUSE: symmetry metric measures luminance, confounded by off-axis key light. FIX: flat symmetric lighting + top-down ortho. attempt 3: symmetry 0.758 → 0.999 — clean. Viewed: one-sided vs mirrored.
- verdict: RECORDED P7 (symmetry=fairness) with a METHOD caveat on the metric (only valid under flat/centered lighting). Two honest failed attempts logged.

## Pass 8 — Pacing (C1 + C3)
- fetched: https://book.leveldesignbook.com/process/preproduction/pacing (+ WoLD Pete Ellis pacing series found in search)
- extracted: pacing = "order and rhythm of activities and events" over TIME; alternate highs/lows; tension→release; teach-test-twist; variety prevents habituation. Source EXPLICITLY frames it temporally, NOT as spatial compression/release.
- decision: a single still render cannot show intensity-over-time. Building a "spatial compression/release" proxy would MISATTRIBUTE to the source (which rejects that framing) — violates "ground in references, not priors".
- verdict: DISCARDED (chapter covered, no render-demonstrable principle). Not recorded. A future intensity-vs-time-curve or multi-shot-sequence capability could capture it; out of scope for the still-render + metrics.py methodology.

---
## Phase 1 saturation + self-review (art-director role, delegated)
- All 8 target chapters covered: Layout(P1), Flow(P2), Massing/Composition(P3), Metrics(P4), Blockout(P5), Lighting(P6), Balance(P7), Pacing(DISCARDED).
- Catalog: 7 principles, all render-verified with a discriminating metric; 6 cliches; 1 honest discard.
- As delegated art director I ACCEPT the Phase-1 catalog. Note for Phase 2 the live conflicts already surfaced: P1/P3 (anchor) vs P2 (occlusion); P3/P6 (hierarchy/guidance) vs P7 (symmetry/fairness). Proceeding to Phase 2.
