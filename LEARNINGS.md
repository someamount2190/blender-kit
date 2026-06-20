# LEARNINGS — persistent correction log

Append-only. One entry per solved NEW failure. **Record only AFTER a
render/inspect actually PASSED** — `verified_by` names that render. Never write
a guess; an unverified "fix" poisons the catalog. Dedupe by `error_signature`
(if it's already here or in `references/bpy_gotchas.md`, don't duplicate —
refine the existing entry). Promote durable, general lessons into
`references/bpy_gotchas.md`.

Entry format:
```
### <error_signature>
- date: YYYY-MM-DD
- blender_version: X.Y.Z
- error_signature: <short stable key, matches debug.py / gotchas>
- root_cause: <why it happened>
- fix: <exact change that resolved it>
- verified_by: <render/inspect that PASSED proving the fix>
```

---

### principled_socket_renamed
- date: 2026-06-21
- blender_version: 5.1.2
- error_signature: principled_socket_renamed
- root_cause: Hard-coded the pre-4.0 Principled input name `bsdf.inputs["Specular"]`. Blender 4.0 renamed it to "Specular IOR Level" (and `Emission`→`Emission Color`, etc.), so on 5.1.2 the lookup raises `KeyError: key "Specular" not found`.
- fix: Route all Principled writes through `blendkit.compat.principled_set(bsdf, specular=0.5, ...)`, which tries the new name first and falls back to the old one, setting whichever socket exists on this build.
- verified_by: `_tmp/proof/fixed_specular_contact.png` — material built with `compat.principled_set(specular=...)` rendered with non-zero luminance and a clean `inspect.scene_report` (ok: True). See proof run in the build session.
