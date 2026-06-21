# Failure learnings — index

One line per failure; open the linked file for the detail.

- [geometry below ground](geometry-below-ground.md) — parts dip below the floor (drooping branches, low-placed props); detect inspect.failure_scan below_ground; cap height or scan+remove
- [disconnected procedural branches](disconnected-procedural-branches.md) — recursive grow() attaches children on a STRAIGHT line but make_branch limbs CURVE -> sub-branches float off the parent
- [skipping inspect on organic models](skipping-inspect-on-organic-models.md) — META: I disabled scene_report on the tree ('overlaps all intentional') and shipped ground-clipping + floating branches
- [community baseline checklist](community-baseline-checklist.md) — BASELINE of common 3D-modeling failures from the community + which skill check covers each; RESEARCH per build
- [floating parts must connect](floating-parts-must-connect.md) — RULE: every part connects (touch/overlap) -- a gap = floating even if 'close'; inspect.failure_scan(require_connected=True)
- [detached sub-assembly passes connectivity](detached-sub-assembly-passes-connectivity.md) — a detached ISLAND (parts touching each other but not the body) passed failure_scan; needs GLOBAL single-component check, not pairwise
- [trusting the scan over the eye](trusting-the-scan-over-the-eye.md) — META: I shipped visible defects because a CLEAN failure_scan let me skip looking closely; a green check is NOT proof -- render tight close-ups of joints
