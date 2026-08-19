from __future__ import annotations

from typing import Dict


def score_structure(
    *,
    position_error: float,
    radius_error: float,
    species_valid: bool,
    vacancy: bool = False,
    extra_atom: bool = False,
    global_distortion: float = 0.0,
) -> float:
    score = 0.0
    score += 0.45 * min(position_error / 0.25, 1.5)
    score += 0.30 * min(radius_error / 0.25, 1.5)
    score += 0.15 * (0.0 if species_valid else 1.0)
    score += 0.10 * (1.0 if vacancy else 0.0)
    score += 0.10 * (1.0 if extra_atom else 0.0)
    score += 0.20 * min(global_distortion / 0.3, 1.0)
    return min(score, 1.5)


def classify_structure(score: float) -> str:
    if score < 0.22:
        return "ESTÁVEL"
    if score < 0.55:
        return "LIMÍTROFE"
    return "INSTÁVEL"


def build_classification_payload(**kwargs) -> Dict[str, float | bool | str]:
    score = score_structure(**kwargs)
    return {
        "classification_score": score,
        "expected_class": classify_structure(score),
    }
