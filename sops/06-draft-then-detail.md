# SOP 06 — Draft → detail (multi-pass refinement)

For anything beyond a simple prop, ONE pass is not enough. Build a DRAFT of the
whole body first, then pick the parts apart and refine each in its own detail
pass — running the SAME processes and checks on every part. (This is the studio
weapon/asset workflow: rough volumes → main shapes → small details.)

Never jump straight to detailing one part on a body whose proportions aren't
locked — you'll just rework it. Lock the silhouette, THEN detail.

---

### Pass 0 — DRAFT the whole body (SOP-00 end to end)
- Research proportions (Gate 1.5) + failure modes (Gate 1.6).
- Block out EVERY major part as a simple primitive at correct proportion, all
  CONNECTED, correct material *contrast* (not final detail).
- Run the full pipeline: preflight → render canonical views → inspect →
  failure_scan → topology → VIEW. Fix proportions/silhouette here, cheaply.
- **PASS:** the draft reads as the object in silhouette; `failure_scan` CLEAN;
  proportions locked. Record the draft (object file) before detailing.

### Decompose — list the parts, prioritise
- Write the part list from the draft. Order by VISIBILITY / silhouette impact
  (the muzzle device, sights, grip, magazine read before an internal pin).
- Each part becomes its own detail pass. Don't detail everything — stop when the
  read is good at the intended camera distance (diminishing returns).

### Pass N — DETAIL one part (repeat per part)
Treat the part like its own mini-build, running the SAME checks:
1. **Research** the part's real form (reference / the object's catalog entry).
2. **Rebuild** that part with detail geometry (bmesh / extra primitives),
   REPLACING its draft primitive. Keep it CONNECTED to its neighbours (it must
   still touch/overlap — `failure_scan` floating rule) and on its axis if the
   sub-assembly is symmetric (`axis_alignment`).
3. **Render a CLOSE-UP** framed on that part (not just the whole) AND re-render
   the whole so the part still fits the body.
4. **Check the part**: `failure_scan` (still connected, not below ground),
   `topology_report` (de-ngon new geometry: `clean=True` / `build.cleanup`),
   VIEW the close-up and judge.
5. **Record** the part's detail learning (object file) once a render verified it.
- **PASS (per part):** the detailed part reads up close, stays connected, clean
  topology, doesn't break the whole-body render. Then move to the next part.

### Integrate + final
- After the priority parts are detailed, render the whole body again (hero +
  canonical) and run the full ship gate (`failure_scan`, `topology_report`,
  `axis_alignment` for symmetric assemblies). VIEW it whole.
- **PASS:** detailed parts read individually AND the whole still holds together;
  all checks clean. Report the draft→detail arc (before/after).

Notes
- A detail pass must not regress the body: if detailing a part pushes it
  below-ground, off-axis, or disconnected, the same checks catch it — fix before
  moving on.
- Boolean cuts aren't available; suggest slots/holes with thin recessed geometry,
  hollow tubes (open muzzle), or small added primitives — enough to read.
