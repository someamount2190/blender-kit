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


def summary(img):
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


def summary_for(path):
    return summary(load_png(path))
