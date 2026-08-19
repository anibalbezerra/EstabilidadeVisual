from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

from material_visual_dataset.classification.classifier import classify_structure, score_structure
from material_visual_dataset.config.colors import PALETTE
from material_visual_dataset.config.settings import SETTINGS
from material_visual_dataset.rendering.tolerance_ring import build_ring_segments, draw_center_marker, draw_reference_circle


def _pastelize(color: str, alpha: float = 0.26) -> tuple[str, float]:
    """Converte uma cor em uma versão pastel para a camada de referência ideal."""
    if color.startswith("#"):
        color = color.lstrip("#")
    if len(color) == 3:
        color = "".join(ch * 2 for ch in color)
    r, g, b = [int(color[i:i+2], 16) for i in (0, 2, 4)]
    r = min(255, int(r + (255 - r) * 0.55))
    g = min(255, int(g + (255 - g) * 0.55))
    b = min(255, int(b + (255 - b) * 0.55))
    return f"#{r:02x}{g:02x}{b:02x}", alpha


def render_structure(image_path: str | Path, structure: Dict[str, Any], *, debug: bool = False, include_reference: bool = True) -> Dict[str, Any]:
    path = Path(image_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 7), dpi=160)
    fig.patch.set_facecolor(SETTINGS.background_color)
    ax.set_facecolor(SETTINGS.background_color)
    ax.set_aspect("equal")
    ax.axis("off")

    all_sites = structure.get("sites", [])
    if not all_sites:
        raise ValueError("Structure has no sites.")

    min_x = min(site["ideal_position"][0] for site in all_sites)
    max_x = max(site["ideal_position"][0] for site in all_sites)
    min_y = min(site["ideal_position"][1] for site in all_sites)
    max_y = max(site["ideal_position"][1] for site in all_sites)
    span_x = max_x - min_x
    span_y = max_y - min_y
    if span_x == 0:
        span_x = 1.0
    if span_y == 0:
        span_y = 1.0

    plot_radii = {
        "radius_min": 0.012,
        "radius_max": 0.012,
        "radius_ideal": 0.012,
    }

    for site in all_sites:
        pos = site["ideal_position"]
        x = (pos[0] - min_x) / max(span_x, 1e-6) * 0.75 + 0.12
        y = (pos[1] - min_y) / max(span_y, 1e-6) * 0.75 + 0.12

        if include_reference:
            allowed_colors = [PALETTE[color] for color in site["allowed_species"]]
            ideal_inner = site["radius_min"] * plot_radii["radius_min"]
            ideal_outer = site["radius_max"] * plot_radii["radius_max"]
            ideal_center = site["radius_ideal"] * plot_radii["radius_ideal"]

            pastel_segments = []
            for color in allowed_colors:
                pastel_color, alpha = _pastelize(color, 0.28)
                pastel_segments.append(pastel_color)

            ideal_ring = build_ring_segments(x, y, ideal_inner, ideal_outer, pastel_segments)
            for patch in ideal_ring:
                patch.set_alpha(0.9)
                patch.set_edgecolor("#94A3B8")
                patch.set_linewidth(0.9)
                patch.set_zorder(1)
                ax.add_patch(patch)

            ax.add_patch(Circle((x, y), max(0.018, ideal_outer * 1.15), facecolor="none", edgecolor="#E2E8F0", linewidth=1.0, linestyle=":", alpha=0.7, zorder=1))
            ax.add_patch(Circle((x, y), max(0.016, ideal_center * 0.12), facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=0.8, alpha=0.8, zorder=2))
            ax.plot(x, y, "o", markersize=2.4, color="#CBD5E1", markeredgecolor="#94A3B8", alpha=0.9, zorder=3)

        actual = site.get("actual_position")
        if actual is not None:
            actual_x = (actual[0] - min_x) / max(span_x, 1e-6) * 0.75 + 0.12
            actual_y = (actual[1] - min_y) / max(span_y, 1e-6) * 0.75 + 0.12
            actual_radius = site["radius_actual"] * plot_radii["radius_ideal"]

            actual_atom = Circle(
                (actual_x, actual_y),
                max(0.015, actual_radius * 0.7),
                facecolor=PALETTE.get(site["actual_species"], "#111827"),
                edgecolor="#0F172A",
                linewidth=1.1,
                alpha=0.9,
                zorder=12,
            )
            ax.add_patch(actual_atom)

            if debug and include_reference:
                delta = ((actual_x - x) ** 2 + (actual_y - y) ** 2) ** 0.5
                if delta > 0.002:
                    ax.plot([x, actual_x], [y, actual_y], color="#475569", linewidth=0.7, alpha=0.35, zorder=5)

                ax.plot(x, y, "o", markersize=2.2, color="#CBD5E1", markeredgecolor="#94A3B8", alpha=0.7, zorder=2)
                draw_reference_circle(ax, x, y, site["radius_ideal"] * plot_radii["radius_ideal"], color="#94A3B8", lw=1.2)
                draw_reference_circle(ax, x, y, site["radius_min"] * plot_radii["radius_min"], color="#64748B", lw=1.2)
                draw_reference_circle(ax, x, y, site["radius_max"] * plot_radii["radius_max"], color="#0F172A", lw=1.2)
                draw_center_marker(ax, x, y, size=5)
                ax.plot(actual_x, actual_y, "o", markersize=3.5, color="#CBD5E1", markeredgecolor="#475569", alpha=0.8, zorder=9)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.margins(0.05)
    fig.savefig(path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    payload = {
        "file": str(path),
        "label": structure.get("expected_class"),
        "metadata": structure,
    }
    return payload
