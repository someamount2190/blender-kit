# blender-kit

A [Claude Code](https://docs.claude.com/en/docs/claude-code) **Agent Skill** for reliable 3D work in [Blender](https://www.blender.org) via `bpy`. It wraps a language model's weak spots when authoring scenes from Python — *it is spatially blind to overlaps, gaps, and bad scale; it confuses `bpy` versions; it misuses `bpy.ops` context in headless mode; and it claims a scene "looks good" without ever rendering it* — inside deterministic tooling and a strict **design → build → render → inspect** loop.

> Built for, and verified on, **Blender 5.1.2** (Python 3.13), Eevee + Cycles-CPU fallback.

## Why

Writing `bpy`, an agent places objects by raw coordinates it cannot see, so overlaps, floating parts, clipping, and wrong proportions slip through. It also reaches for pre-4.0 Principled-BSDF socket names and `bpy.ops` operators that have no valid context under `blender -b`. blender-kit removes those failure modes with code and procedure, and forces the agent to render the scene and actually look at it.

## The mandatory loop

```
DESIGN FIRST   for anything representational / multi-part / character / organic:
               scaffold + fill a build plan (proportions, reference, construction
               method, failure modes, decomposition) — a design gate must PASS
               before any geometry is written
BUILD          data API + bmesh only (never bpy.ops) via blendkit.build
PREFLIGHT      cheap pre-render checks (light present, camera aimed, no NaNs,
               design gate satisfied) — abort early instead of rendering a black frame
RENDER+INSPECT canonical views + a pure-Python AABB report (overlaps, floating,
               degenerate geometry) the agent is blind to
VIEW → FIX → REPEAT   look at the PNGs, fix, re-render — then report, citing the render
```

## Hard rules (enforced by the toolkit)

- **Design before geometry** for real-world / multi-part / character / organic builds.
- **Geometry via `bpy.data` + `bmesh` only — never `bpy.ops`** (no context in `-b`).
- **All rotation in degrees** through `transform.set_rotation_deg` (kills the radians/degrees mixups).
- **All Principled material writes** through `compat.principled_set` (version-safe socket names).
- **Always preflight before a render**, and **inspect the scene report after building**.
- **Record a fix only after a render passes** — an unverified "fix" poisons the catalog.

## The toolkit (`scripts/blendkit/`)

`compat` (version + Principled shim), `build` (bmesh primitives, grids, arrays), `transform`, `material`, `light` (three-point / sun / sky), `camera` (auto-fit framing), `render` (canonical views + contact sheet, Cycles auto-fallback), `plan` + `preflight` (design gate), `inspect_core` (pure AABB overlap/float/degenerate detector) + `inspect`, `debug` (error classifier), `phyllotaxis` (natural placement).

## Usage

As a Claude Code skill it activates automatically for Blender/bpy tasks. Scripts run through a headless wrapper that always captures stdout/stderr/return code to `logs/`:

```bash
BLENDER="/path/to/blender" scripts/run.sh scripts/new_scene.py
```

Set `BLENDER` to your Blender executable, or let the wrapper try known locations.

## Layout

```
SKILL.md              the skill contract + routing
scripts/blendkit/     the Python toolkit (imported after adding scripts/ to sys.path)
scripts/run.sh        headless Blender wrapper (captures logs)
sops/                 step-by-step procedures (new scene, material, debug, design-first, …)
references/           proportions workflow, per-object/material/pattern/failure learnings, bpy gotchas
DESIGN_PRINCIPLES.md  render-verified design principles
CLICHES.md            debunked defaults to avoid
LEARNINGS.md          append-only, verified-only fix log
```

## License

[MIT](LICENSE) © 2026 Christian Correa
