# Proportions — research before you build (held-beliefs library)

WHY: building a recognizable real-world object (a sword, a chair, a car, a
rifle, a streetlight) from your prior is how you get something that "looks
slightly off in scale / edge & point placement." You don't have reliable
metric intuition for real objects. Fix it the same way the rest of this skill
fixes blind spots: get external ground truth first, form an explicit held
belief, build to it, then render + judge.

## Workflow (do this BEFORE geometry, for any representational object)
1. **Find 5–10 references online.** Prefer concrete numbers: maker/spec sheets,
   Wikipedia infoboxes, standards, catalog dimensions. Don't work from one
   source or from memory of one.
2. **Synthesize a HELD BELIEF** — a small table of the key dimensions/ratios
   (absolute units + ratios to a primary dimension). Note the spread; pick a
   representative value, not an outlier.
3. **Record it below** (dedupe by object) so the next build starts from ground
   truth, not a re-guess. Cite the sources.
4. **Build to the held belief** with blendkit; keep the numbers in the scene
   script as comments so the geometry is auditable against the belief.
5. **Render + inspect + judge by eye** as usual. If the render contradicts the
   belief, the belief (or the build) is wrong — fix and update the entry.

Same anti-poison rule as LEARNINGS/DESIGN_PRINCIPLES: only record a held belief
you actually sourced; flag a single-source guess as provisional.

---

## Held beliefs

### One-handed arming sword (medieval knightly sword)
- sources (6): Wikipedia *Arming sword* & *Knightly sword* (total 90–105 cm,
  blade 75–90 / 69–81 cm, grip ~15, weight 1–1.5 kg); Regenyei AS-07 "Bellator"
  maker spec (total 99, blade 82, **width@base 4.0**, **thick 0.5**, fuller 59,
  crossguard 16, grip 16 incl. pommel, 1.1 kg, PoB ~10); Medieval Extreme disc-
  pommel (total 90, blade 73, crossguard 13, 1.3 kg); Strongblade (blade ~76);
  search aggregate (blade 69–89, grip 12–16, **pommel ~5**, crossguard 15–25,
  PoB 9–10).
- HELD BELIEF (cm):
  - total ≈ **97**; blade ≈ **78** (≈ 0.80 × total)
  - blade width **4.5 → 2.6** (base → before point); thickness **~0.5**
  - blade is double-edged, lens cross-section, PROFILE + distal taper to a point
    (~6–8 cm point); fuller optional (~0.7 × blade, omit in blockout)
  - crossguard **~19** tip-to-tip (≈ 4 × blade width); straight bar ~2 cm
  - grip **~11** one-handed (~25–30 for a longsword), ~2.8 cm thick
  - wheel pommel **~5.5** dia (~1.5 cm thick); PoB ~10 cm from guard (mass, not geometry)
- verified_by: `_tmp/sword/sword_contact.png` — rebuilt to these numbers; the
  slender tapered blade + sharp point + proportional guard/grip/pommel read
  correctly vs. the first (chunky 7 cm-wide, 1.6 cm-thick, no-taper) attempt.
- gotchas: the *first* build was guessed-from-prior and was ~55% too wide, ~3×
  too thick, grip too long, guard too chunky, and had NO width taper — exactly
  the "slightly off scale + edge/point placement" failure this workflow prevents.

#### Hilt anatomy & construction (for the sword above)
- sources: Wikipedia *Hilt*; supremereplicas / redlabelabrasives / blkpn "parts
  of a sword"; search aggregate.
- PARTS (blade→back): **ricasso** (optional blunt section above guard) → **guard /
  crossguard** (the two arms = **quillons**) → **ferrule** (collar at each grip
  end) → **grip** → **pommel** (counterweight cap).
- **Tang** = the blade's backbone running through the whole hilt. Full tang
  (full length+width) vs partial/rat-tail. Attached by **peening** (flatten the
  tang end over the pommel) or **threading** (screw the pommel on). Not visible in
  a finished render, but it's why the parts stack in line and the pommel caps the end.
- **Grip** = wood core, covered in leather/shagreen, **glued + wire-wrapped in a
  helix**; sometimes risers. Blockout: a plain cylinder + 2 ferrules reads; add a
  helical wire groove only for hero/close-up.
- **Pommel** forms (Oakeshott A–Z): **wheel** (most common 13–15c), brazil-nut,
  mushroom, disc, scent-stopper. Wheel = a flat disc, flat faces parallel to the
  blade's flat faces (full circle in the top/blueprint view).
- BUILD STACK that reads as a real hilt: guard slotted at the blade base, grip
  abutting the guard back, a ferrule collar at each grip end (collars OVERLAP the
  grip on purpose — inspect will flag it; that's correct, not a bug), pommel
  capping the grip end. Rendering recipe in `references/rendering-metal.md`.
