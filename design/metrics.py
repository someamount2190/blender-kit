"""metrics.py — image checks for design judgment.

Pure-numpy operations on an HxWx3 float image in [0,1]. A render is loaded via
bpy when available (we run inside Blender anyway). These metrics are blunt
instruments: they capture maybe half of "good". They exist to DISCRIMINATE a
violating scene from an adhering one so a principle isn't recorded on vibes —
not to score taste. The human art director owns the other half.
"""

import math

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None


def load_png(path):
    """Load a PNG to HxWx3 float array in [0,1]. Uses bpy (run inside Blender)."""
    import bpy
    img = bpy.data.images.load(path, check_existing=False)
    try:
        w, h = img.size
        arr = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
        # bpy pixels are bottom-row-first; flip to top-row-first for intuition
        arr = arr[::-1]
        return arr[:, :, :3]
    finally:
        bpy.data.images.remove(img)


def _lum(img):
    return 0.2126 * img[:, :, 0] + 0.7152 * img[:, :, 1] + 0.0722 * img[:, :, 2]


def mean_luminance(img):
    return float(_lum(img).mean())


def contrast(img):
    """Global value contrast = std of luminance. Flat lighting -> low."""
    return float(_lum(img).std())


def value_entropy(img, bins=8):
    """Shannon entropy (bits) of the luminance histogram. MASSING signal: a
    scene that reads as a few big value groups has LOW entropy; value clutter
    (many competing values) has HIGH entropy.

    LIMITATION (found in design Phase 3): this penalizes deliberately DARK /
    dramatic scenes — a large dark field collapses the histogram to one bin, so
    low entropy can mean 'good dark tactical lighting', NOT 'bad massing'. Do not
    chase this metric on dark scenes; judge massing by eye (see CONFLICTS.md /
    SOP-05 gate 8). The `symmetry` metric is likewise confounded by off-axis
    lighting — only valid under flat/centered/top-down views."""
    lum = _lum(img).ravel()
    hist, _ = np.histogram(lum, bins=bins, range=(0.0, 1.0), density=False)
    p = hist.astype(np.float64)
    p = p[p > 0] / p.sum()
    return float(-(p * np.log2(p)).sum())


def focal_strength(img, grid=12):
    """How much one region stands out. Split into grid*grid cells, take each
    cell's local contrast (std); return max_cell_std / mean_cell_std. A clear
    focal anchor -> high ratio; flat/even -> ~1. Also returns the focal cell
    center in normalized (x, y)."""
    lum = _lum(img)
    h, w = lum.shape
    ch, cw = max(1, h // grid), max(1, w // grid)
    best, best_xy = 0.0, (0.5, 0.5)
    stds = []
    for gy in range(grid):
        for gx in range(grid):
            cell = lum[gy * ch:(gy + 1) * ch, gx * cw:(gx + 1) * cw]
            if cell.size == 0:
                continue
            s = float(cell.std())
            stds.append(s)
            if s > best:
                best = s
                best_xy = ((gx + 0.5) / grid, (gy + 0.5) / grid)
    mean_s = (sum(stds) / len(stds)) if stds else 1e-6
    ratio = best / mean_s if mean_s > 1e-6 else 0.0
    return {"focal_ratio": round(ratio, 3), "focal_xy": (round(best_xy[0], 3), round(best_xy[1], 3))}


def balance(img):
    """Luminance centroid offset from frame center, normalized to [-1,1] per
    axis. A centered/symmetric composition -> near (0,0); weight piled on one
    side -> large |dx|."""
    lum = _lum(img)
    h, w = lum.shape
    total = lum.sum() + 1e-9
    xs = np.arange(w)[None, :]
    ys = np.arange(h)[:, None]
    cx = float((lum * xs).sum() / total)
    cy = float((lum * ys).sum() / total)
    dx = (cx - (w - 1) / 2) / ((w - 1) / 2)
    dy = (cy - (h - 1) / 2) / ((h - 1) / 2)
    return {"dx": round(dx, 3), "dy": round(dy, 3), "offset": round(math.hypot(dx, dy), 3)}


def _sobel(lum):
    gx = np.zeros_like(lum)
    gy = np.zeros_like(lum)
    gx[:, 1:-1] = lum[:, 2:] - lum[:, :-2]
    gy[1:-1, :] = lum[2:, :] - lum[:-2, :]
    return np.hypot(gx, gy)


def edge_density(img, thresh=0.08):
    """Fraction of pixels that are strong edges. Reads CLUTTER/detail: a clean
    massing blockout -> low; noisy detail-too-early -> high."""
    mag = _sobel(_lum(img))
    return float((mag > thresh).mean())


def symmetry(img):
    """Bilateral (left-right) symmetry in [0,1]. 1 = mirror-identical halves.
    Competitive fairness leans high; asymmetric variety leans low."""
    lum = _lum(img)
    h, w = lum.shape
    half = w // 2
    left = lum[:, :half]
    right = lum[:, w - half:][:, ::-1]
    a = left.ravel() - left.mean()
    b = right.ravel() - right.mean()
    denom = (np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())) + 1e-9
    corr = float((a * b).sum() / denom)
    return round((corr + 1) / 2, 3)  # map [-1,1] -> [0,1]


def skyline_variation(img, bg_thresh=0.04):
    """Std of the per-column silhouette top edge, normalized by image height.
    A flat, monotone skyline -> low; varied massing/heights -> high. Background
    is taken as the median of the top scanline."""
    lum = _lum(img)
    h, w = lum.shape
    bg = float(np.median(lum[0, :]))
    tops = []
    for x in range(w):
        col = lum[:, x]
        fg = np.where(np.abs(col - bg) > bg_thresh)[0]
        tops.append(int(fg[0]) if fg.size else h)
    tops = np.array(tops, dtype=np.float32)
    return round(float(tops.std()) / h, 4)


def _summary_base(img):
    """The original luminance-only summary. UNCHANGED — existing callers that
    do `summary(img)` get byte-identical output (the public `summary` below adds
    the new colour/intent metrics only when `regions` are supplied)."""
    return {
        "mean_luminance": round(mean_luminance(img), 4),
        "contrast": round(contrast(img), 4),
        "value_entropy": round(value_entropy(img), 4),
        **focal_strength(img),
        "balance": balance(img),
        "edge_density": round(edge_density(img), 4),
        "symmetry": symmetry(img),
        "skyline_variation": skyline_variation(img),
    }


# ===========================================================================
# COLOUR SCIENCE (pure numpy, no external deps) — supports Metric A.
# sRGB(D65) -> linear -> XYZ -> CIELAB, plus CIEDE2000 and Machado-2009 CVD.
# ===========================================================================

_D65 = None
_RGB2XYZ = None


def _init_colour():
    global _D65, _RGB2XYZ
    if _D65 is None:
        _D65 = np.array([0.95047, 1.0, 1.08883], dtype=np.float64)
        _RGB2XYZ = np.array([
            [0.4124564, 0.3575761, 0.1804375],
            [0.2126729, 0.7151522, 0.0721750],
            [0.0193339, 0.1191920, 0.9503041]], dtype=np.float64)


def _srgb_to_linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _linear_rgb_to_xyz(rgb):
    _init_colour()
    return _RGB2XYZ @ np.asarray(rgb, dtype=np.float64)


def _xyz_to_lab(xyz):
    _init_colour()
    x, y, z = np.asarray(xyz, dtype=np.float64) / _D65
    d = 6.0 / 29.0

    def f(t):
        return np.where(t > d ** 3, np.cbrt(t), t / (3 * d * d) + 4.0 / 29.0)

    fx, fy, fz = f(x), f(y), f(z)
    return np.array([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)])


# Machado et al. 2009 CVD simulation matrices, severity 1.0, applied in LINEAR RGB.
_CVD_MATRICES = {
    "protanopia": np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281, 0.099216],
        [-0.003882, -0.048116, 1.051998]], dtype=np.float64),
    "deuteranopia": np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881]], dtype=np.float64),
    "tritanopia": np.array([
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809, 0.147602],
        [0.004733, 0.691367, 0.303900]], dtype=np.float64),
}


def _simulate_cvd_linear(linear_rgb, cvd):
    if cvd in (None, "normal"):
        return np.asarray(linear_rgb, dtype=np.float64)
    m = _CVD_MATRICES[cvd]
    return np.clip(m @ np.asarray(linear_rgb, dtype=np.float64), 0.0, 1.0)


def _srgb_to_lab_under(srgb, cvd=None):
    """Representative sRGB colour -> CIELAB, optionally under a CVD simulation."""
    lin = _srgb_to_linear(srgb)
    lin = _simulate_cvd_linear(lin, cvd)
    return _xyz_to_lab(_linear_rgb_to_xyz(lin))


def ciede2000(lab1, lab2):
    """Perceptual colour difference ΔE00 between two CIELAB triples.
    Reference implementation (Sharma et al. 2005). Verified against the
    canonical test vector Lab(50,2.6772,-79.7751)/Lab(50,0,-82.7485)=2.0425."""
    L1, a1, b1 = (float(v) for v in lab1)
    L2, a2, b2 = (float(v) for v in lab2)
    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    avg_C = (C1 + C2) / 2.0
    G = 0.5 * (1 - math.sqrt(avg_C ** 7 / (avg_C ** 7 + 25 ** 7))) if avg_C > 0 else 0.0
    a1p = (1 + G) * a1
    a2p = (1 + G) * a2
    C1p = math.hypot(a1p, b1)
    C2p = math.hypot(a2p, b2)

    def _hp(ap, b):
        if ap == 0 and b == 0:
            return 0.0
        h = math.degrees(math.atan2(b, ap))
        return h + 360 if h < 0 else h

    h1p = _hp(a1p, b1)
    h2p = _hp(a2p, b2)
    dLp = L2 - L1
    dCp = C2p - C1p
    if C1p * C2p == 0:
        dhp = 0.0
    else:
        dh = h2p - h1p
        if dh > 180:
            dh -= 360
        elif dh < -180:
            dh += 360
        dhp = dh
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2.0))
    avg_Lp = (L1 + L2) / 2.0
    avg_Cp = (C1p + C2p) / 2.0
    if C1p * C2p == 0:
        avg_hp = h1p + h2p
    elif abs(h1p - h2p) > 180:
        avg_hp = (h1p + h2p + 360) / 2.0
    else:
        avg_hp = (h1p + h2p) / 2.0
    T = (1 - 0.17 * math.cos(math.radians(avg_hp - 30))
         + 0.24 * math.cos(math.radians(2 * avg_hp))
         + 0.32 * math.cos(math.radians(3 * avg_hp + 6))
         - 0.20 * math.cos(math.radians(4 * avg_hp - 63)))
    d_theta = 30 * math.exp(-(((avg_hp - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(avg_Cp ** 7 / (avg_Cp ** 7 + 25 ** 7)) if avg_Cp > 0 else 0.0
    Sl = 1 + (0.015 * (avg_Lp - 50) ** 2) / math.sqrt(20 + (avg_Lp - 50) ** 2)
    Sc = 1 + 0.045 * avg_Cp
    Sh = 1 + 0.015 * avg_Cp * T
    Rt = -math.sin(math.radians(2 * d_theta)) * Rc
    dE = math.sqrt(
        (dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2
        + Rt * (dCp / Sc) * (dHp / Sh))
    return dE


# ===========================================================================
# METRIC A — side / colour identity separation (incl. colourblindness)
# ===========================================================================

#: thresholds & options (override per-call via the `config` arg)
IDENTITY_CONFIG = {
    "delta_e_threshold": 15.0,          # ΔE00 for "distinct at a glance" (>~10)
    "cvd_types": ["protanopia", "deuteranopia", "tritanopia"],
    "min_region_px": 25,                # below this a region is treated as absent
}


def _region_repr_srgb(img, mask):
    px = img[np.asarray(mask, dtype=bool)]
    if px.size == 0:
        return None
    return np.median(px.astype(np.float64), axis=0)


def color_identity(img, regions=None, config=None):
    """Metric A. Are the side regions visually distinct by COLOUR, including for
    colourblind players?

    `regions` = {side_name: HxW bool mask}. REQUIRED — the suite has no side info
    by default, so with <2 masks this returns {"applicable": False, warning:...}
    rather than guessing. Build masks with design/regions.render_id_masks().

    Computes a representative colour per side (median), then the pairwise
    CIEDE2000 separation under NORMAL vision and protan/deutan/tritan
    simulations, and reports the WORST case + which condition caused it.
    """
    cfg = dict(IDENTITY_CONFIG)
    if config:
        cfg.update(config)
    names = list(regions) if regions else []
    if len(names) < 2:
        return {"applicable": False,
                "warning": "color_identity needs >=2 side region masks; the suite "
                           "carries no side info by default. Pass regions={name: HxW "
                           "bool mask} (see design/regions.render_id_masks()).",
                "reasoning": "skipped — no side masks provided"}

    reps = {}
    for name in names:
        m = np.asarray(regions[name], dtype=bool)
        if int(m.sum()) < cfg["min_region_px"]:
            return {"applicable": False,
                    "warning": "region %r has too few pixels (%d < %d)" % (
                        name, int(m.sum()), cfg["min_region_px"]),
                    "reasoning": "skipped — empty/too-small region mask"}
        reps[name] = _region_repr_srgb(img, m)

    conditions = ["normal"] + list(cfg["cvd_types"])
    pairs = [(names[i], names[j]) for i in range(len(names)) for j in range(i + 1, len(names))]
    per_condition = {}
    worst = {"delta_e": float("inf"), "condition": None, "pair": None}
    for cond in conditions:
        cvd = None if cond == "normal" else cond
        cmin = {"delta_e": float("inf"), "pair": None}
        for (na, nb) in pairs:
            de = ciede2000(_srgb_to_lab_under(reps[na], cvd),
                           _srgb_to_lab_under(reps[nb], cvd))
            if de < cmin["delta_e"]:
                cmin = {"delta_e": de, "pair": (na, nb)}
        per_condition[cond] = round(cmin["delta_e"], 2)
        if cmin["delta_e"] < worst["delta_e"]:
            worst = {"delta_e": cmin["delta_e"], "condition": cond, "pair": cmin["pair"]}

    threshold = cfg["delta_e_threshold"]
    separated = worst["delta_e"] >= threshold
    normal_de = per_condition["normal"]
    if separated:
        reasoning = ("sides separable at a glance: worst-case ΔE00 %.1f (%s) >= "
                     "threshold %.0f; normal-vision ΔE00 %.1f" % (
                         worst["delta_e"], worst["condition"], threshold, normal_de))
    elif worst["condition"] == "normal":
        reasoning = ("sides too similar even in normal vision: %s ΔE00 %.1f < %.0f "
                     "— they read as the same colour" % (
                         worst["pair"], normal_de, threshold))
    else:
        reasoning = ("sides separable in normal vision (ΔE00 %.1f) but COLLAPSE "
                     "under %s (ΔE00 %.1f < %.0f) — %s become indistinguishable for "
                     "that CVD type" % (normal_de, worst["condition"],
                                        worst["delta_e"], threshold, worst["pair"]))
    return {
        "applicable": True,
        "separated": bool(separated),
        "score": round(worst["delta_e"], 2),            # worst-case ΔE00 = headline
        "worst_condition": worst["condition"],
        "worst_pair": list(worst["pair"]),
        "per_condition_delta_e": per_condition,
        "normal_delta_e": normal_de,
        "threshold": threshold,
        "representative_srgb": {n: [round(float(c), 3) for c in reps[n]] for n in names},
        "reasoning": reasoning,
    }


# ===========================================================================
# METRIC B — intent-aware value entropy (does NOT replace value_entropy)
# ===========================================================================

INTENT_CONFIG = {
    "bins": 8,
    "void_max_entropy": 1.0,    # tagged void regions are EXPECTED <= this (bits)
    "default_weight": 1.0,
    "void_weight": 0.0,         # weight a satisfied void contributes to aggregate
    "void_tags": ["intentional_void", "dramatic_dark"],
}


def _region_entropy(lum_values, bins):
    if lum_values.size == 0:
        return 0.0
    hist, _ = np.histogram(lum_values, bins=bins, range=(0.0, 1.0))
    p = hist.astype(np.float64)
    if p.sum() == 0:
        return 0.0
    p = p[p > 0] / p.sum()
    return float(-(p * np.log2(p)).sum())


def value_entropy_intent(img, regions=None, tags=None, weights=None, config=None):
    """Metric B. Region-weighted, intent-aware massing entropy.

    Keeps the global `value_entropy` semantics but stops penalizing DELIBERATE
    darkness: a region tagged `intentional_void`/`dramatic_dark` is scored
    against the EXPECTATION that it is low-entropy — low entropy there is correct
    (excluded from the massing aggregate); UNEXPECTEDLY HIGH entropy in a void
    region is the flag. Untagged regions are scored normally and weighted.

    `regions` = {name: HxW bool mask}; `tags` = {name: tag}; `weights` =
    {name: float}. With no regions it falls back to GLOBAL entropy and says so.
    """
    cfg = dict(INTENT_CONFIG)
    if config:
        cfg.update(config)
    tags = tags or {}
    weights = weights or {}
    lum = _lum(img)

    if not regions:
        ent = _region_entropy(lum.ravel(), cfg["bins"])
        return {"applicable": False,
                "weighted_entropy": round(ent, 4),
                "global_entropy": round(ent, 4),
                "per_region": {}, "exempted": [], "flagged": [],
                "warning": "no regions provided; fell back to GLOBAL entropy "
                           "(identical to value_entropy). Pass regions for intent-awareness.",
                "reasoning": "no region/intent info — global entropy used unchanged"}

    per_region = {}
    exempted, flagged = [], []
    num = den = 0.0
    for name, mask in regions.items():
        m = np.asarray(mask, dtype=bool)
        ent = _region_entropy(lum[m], cfg["bins"])
        tag = tags.get(name)
        w = float(weights.get(name, cfg["default_weight"]))
        rec = {"entropy": round(ent, 4), "tag": tag, "px": int(m.sum())}
        if tag in cfg["void_tags"]:
            if ent <= cfg["void_max_entropy"]:
                rec["verdict"] = ("void-as-intended: low entropy expected (<= %.2f) "
                                  "and met (%.2f) — excluded from massing penalty"
                                  % (cfg["void_max_entropy"], ent))
                exempted.append(name)
                w = cfg["void_weight"]
            else:
                rec["verdict"] = ("VOID TAG VIOLATED: tagged %s but entropy %.2f > "
                                  "%.2f — region is unexpectedly busy"
                                  % (tag, ent, cfg["void_max_entropy"]))
                flagged.append(name)
        else:
            rec["verdict"] = "scored normally"
        per_region[name] = rec
        num += w * ent
        den += w

    weighted = (num / den) if den > 0 else 0.0
    parts = []
    for n in exempted:
        parts.append("%s tagged void; low entropy expected & met; excluded" % n)
    for n in flagged:
        parts.append("%s tagged void but busy — FLAGGED" % n)
    reasoning = "; ".join(parts) if parts else "all regions scored normally (no intent tags)"
    return {"applicable": True,
            "weighted_entropy": round(weighted, 4),
            "per_region": per_region,
            "exempted": exempted,
            "flagged": flagged,
            "reasoning": reasoning}


def summary(img, regions=None, tags=None, weights=None):
    """Backward compatible: summary(img) returns exactly the original keys.
    When `regions` is provided, ADDS 'color_identity' and 'value_entropy_intent'
    (existing keys/values never change)."""
    out = _summary_base(img)
    if regions is not None:
        out["color_identity"] = color_identity(img, regions)
        out["value_entropy_intent"] = value_entropy_intent(img, regions, tags, weights)
    return out


def summary_for(path, regions=None, tags=None, weights=None):
    return summary(load_png(path), regions=regions, tags=tags, weights=weights)
