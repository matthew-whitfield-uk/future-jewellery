"""Still renders for review: front, side, top and three-quarter, as PNG.

A small software renderer (numpy z-buffer), so renders need no GPU, no
Blender and no browser, and come out the same on any machine.

Conventions: millimetres, Z up, the front of a piece faces -Y.
All four views of one piece share one scale, so they can be compared, and
each carries a 10 mm scale bar.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

SIZE = 1200          # output pixels, square
SUPERSAMPLE = 2      # rendered at 2x, then downsampled for clean edges
MARGIN = 0.16        # fraction of the frame kept clear around the piece

BACKGROUND = np.array([0.945, 0.941, 0.929])   # warm pale grey
INK = (40, 40, 42)
EDGE = np.array([0.20, 0.20, 0.22])


@dataclass(frozen=True)
class View:
    name: str
    direction: tuple[float, float, float]   # from the camera towards the piece
    up: tuple[float, float, float]


VIEWS = [
    View("front", (0, 1, 0), (0, 0, 1)),
    View("side", (-1, 0, 0), (0, 0, 1)),
    View("top", (0, 0, -1), (0, 1, 0)),
    View("three-quarter", (-0.62, 0.62, -0.48), (0, 0, 1)),
]


def _basis(view: View):
    d = np.asarray(view.direction, float)
    d /= np.linalg.norm(d)
    up = np.asarray(view.up, float)
    right = np.cross(d, up)
    right /= np.linalg.norm(right)
    true_up = np.cross(right, d)
    return right, true_up, d


def _environment(r: np.ndarray) -> np.ndarray:
    """A soft studio: bright overhead softbox, darker horizon, pale floor.

    r is an (n, 3) array of world-space reflection directions, Z up.
    Returns (n,) brightness.
    """
    z = r[:, 2]
    sky = 0.55 + 0.45 * np.clip(z, 0, 1) ** 0.6
    softbox = 0.55 * np.exp(-((r[:, 0] + 0.35) ** 2 + (r[:, 1] + 0.45) ** 2) / 0.12) * (z > 0)
    horizon = 0.32 + 0.25 * (1 - np.abs(z))
    floor = 0.42 + 0.1 * np.clip(-z, 0, 1)
    return np.where(z > 0.08, sky + softbox, np.where(z < -0.08, floor, horizon))


def _shade(normals: np.ndarray, view_dir: np.ndarray) -> np.ndarray:
    """Brushed-silver look. normals (n, 3) world space; returns (n, 3) RGB 0..1."""
    v = -view_dir                                     # towards the camera
    ndv = np.clip(normals @ v, 0, 1)
    refl = 2 * ndv[:, None] * normals - v             # reflected view ray
    env = _environment(refl)

    key = np.array([-0.45, -0.6, 0.66])
    key /= np.linalg.norm(key)
    fill = np.array([0.7, -0.2, 0.25])
    fill /= np.linalg.norm(fill)
    diffuse = 0.75 * np.clip(normals @ key, 0, 1) + 0.3 * np.clip(normals @ fill, 0, 1)
    half = key + v
    half /= np.linalg.norm(half)
    spec = np.clip(normals @ half, 0, 1) ** 60

    fresnel = 0.04 + 0.96 * (1 - ndv) ** 5
    lum = 0.22 + 0.30 * diffuse + 0.42 * env + 0.35 * spec + 0.12 * fresnel
    tint = np.array([0.97, 0.975, 0.99])              # silver is very slightly cool
    return np.clip(lum[:, None] * tint, 0, 1)


def _smooth_mesh(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    """Split the mesh at sharp edges so flat faces stay flat and curves look smooth."""
    return trimesh.graph.smooth_shade(mesh, angle=np.radians(25))


def _rasterize(mesh: trimesh.Trimesh, view: View, scale: float, centre: np.ndarray, n_px: int):
    right, up, d = _basis(view)
    rel = mesh.vertices - centre
    u, w = rel @ right, rel @ up
    sx = (u - (u.max() + u.min()) / 2) * scale + n_px / 2
    sy = n_px / 2 - (w - (w.max() + w.min()) / 2) * scale + n_px * 0.03   # sit a little low, under the caption
    depth = -(rel @ d)                                # larger is nearer the camera
    vn = mesh.vertex_normals

    zbuf = np.full((n_px, n_px), -np.inf)
    nbuf = np.zeros((n_px, n_px, 3))
    fbuf = np.full((n_px, n_px), -1, dtype=np.int64)

    for fi, (a, b, c) in enumerate(mesh.faces):
        x0, y0, x1, y1, x2, y2 = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-12:
            continue
        xmin = max(int(np.floor(min(x0, x1, x2))), 0)
        xmax = min(int(np.ceil(max(x0, x1, x2))), n_px - 1)
        ymin = max(int(np.floor(min(y0, y1, y2))), 0)
        ymax = min(int(np.ceil(max(y0, y1, y2))), n_px - 1)
        if xmin > xmax or ymin > ymax:
            continue
        px, py = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
        w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area
        w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
        if not inside.any():
            continue
        z = w0 * depth[a] + w1 * depth[b] + w2 * depth[c]
        region = zbuf[ymin:ymax + 1, xmin:xmax + 1]
        win = inside & (z > region)
        if not win.any():
            continue
        region[win] = z[win]
        n = w0[win, None] * vn[a] + w1[win, None] * vn[b] + w2[win, None] * vn[c]
        nbuf[ymin:ymax + 1, xmin:xmax + 1][win] = n
        fbuf[ymin:ymax + 1, xmin:xmax + 1][win] = fi
    return zbuf, nbuf, fbuf, d


def _edges(zbuf, nbuf, covered, scale_px_per_mm):
    """Outline and crease lines from jumps in depth and surface direction."""
    def jump(a, axis):
        return np.abs(np.diff(a, axis=axis, prepend=np.take(a, [0], axis=axis)))

    z = np.where(covered, zbuf, zbuf[covered].min() - 10 if covered.any() else 0)
    dz = np.maximum(jump(z, 0), jump(z, 1))
    n = nbuf / np.maximum(np.linalg.norm(nbuf, axis=2, keepdims=True), 1e-9)
    dn = np.maximum(jump(n, 0).sum(axis=2), jump(n, 1).sum(axis=2))
    silhouette = np.maximum(jump(covered.astype(float), 0), jump(covered.astype(float), 1)) > 0
    depth_step = dz > max(0.3, 4.0 / scale_px_per_mm)  # a step of 0.3 mm or more in depth
    crease = dn > 0.5
    return silhouette | (depth_step & covered) | (crease & covered)


def _font(px: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "Helvetica.ttc", "arial.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def render_views(mesh: trimesh.Trimesh, out_dir: Path, stem: str, caption: str = "") -> list[Path]:
    """Write <stem>-<view>.png for each of the four views. Returns the paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    smooth = _smooth_mesh(mesh)
    centre = mesh.bounding_box.centroid
    n_px = SIZE * SUPERSAMPLE
    # One scale (pixels per mm) for all four views: the largest view fills the frame.
    extent = 0.0
    for view in VIEWS:
        right, up, _ = _basis(view)
        rel = mesh.vertices - centre
        extent = max(extent, np.ptp(rel @ right), np.ptp(rel @ up))
    scale = n_px * (1 - 2 * MARGIN) / extent

    paths = []
    for view in VIEWS:
        zbuf, nbuf, fbuf, d = _rasterize(smooth, view, scale, centre, n_px)
        covered = fbuf >= 0
        img = np.tile(BACKGROUND, (n_px, n_px, 1))
        if covered.any():
            n = nbuf[covered]
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            img[covered] = _shade(n, d)
        edge = _edges(zbuf, nbuf, covered, scale)
        img[edge] = img[edge] * 0.35 + EDGE * 0.65

        pil = Image.fromarray((img * 255).round().astype(np.uint8)).resize((SIZE, SIZE), Image.LANCZOS)
        _annotate(pil, view.name, scale / SUPERSAMPLE, caption)
        path = out_dir / f"{stem}-{view.name}.png"
        pil.save(path, optimize=True)
        paths.append(path)
    return paths


def _annotate(img: Image.Image, view_name: str, px_per_mm: float, caption: str):
    draw = ImageDraw.Draw(img)
    big, small = _font(52), _font(38)
    pad = 48
    draw.text((pad, pad), view_name, fill=INK, font=big)
    if caption:
        draw.text((pad, pad + 70), caption, fill=(110, 110, 112), font=small)
    # 10 mm scale bar, bottom left
    bar = 10 * px_per_mm
    y = SIZE - pad - 20
    draw.rectangle([pad, y, pad + bar, y + 10], fill=INK)
    draw.text((pad, y - 52), "10 mm", fill=INK, font=small)
