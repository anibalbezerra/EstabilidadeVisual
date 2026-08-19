from __future__ import annotations

import math
from typing import Iterable, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge


def build_ring_segments(center_x: float, center_y: float, radius_min: float, radius_max: float, colors: Iterable[str], *, start_angle: float = 0.0):
    """Cria um conjunto de setores anuais para o anel de tolerância."""
    colors = list(colors)
    if not colors:
        return []
    segments: List[Wedge] = []
    total = 360.0
    slice_angle = total / len(colors)
    for idx, color in enumerate(colors):
        theta1 = start_angle + idx * slice_angle
        theta2 = start_angle + (idx + 1) * slice_angle
        segments.append(
            Wedge(
                (center_x, center_y),
                radius_max,
                theta1=theta1,
                theta2=theta2,
                width=radius_max - radius_min,
                facecolor=color,
                edgecolor="white",
                linewidth=1.2,
                alpha=0.9,
            )
        )
    return segments


def draw_reference_circle(ax, x: float, y: float, radius: float, color: str = "#94A3B8", lw: float = 1.0):
    ax.add_patch(plt.Circle((x, y), radius, fill=False, edgecolor=color, linewidth=lw, linestyle="--", alpha=0.7))


def draw_center_marker(ax, x: float, y: float, size: float = 3.5):
    ax.plot([x], [y], linestyle="", marker="o", markersize=size, markerfacecolor="#64748B", markeredgecolor="#64748B", alpha=0.7)
