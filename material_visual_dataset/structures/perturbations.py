from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any


@dataclass
class PerturbationSpec:
    displacement: float = 0.0
    radius_variation: float = 0.0
    global_distortion: float = 0.0
    species_swap: bool = False
    vacancy: bool = False
    extra_atom: bool = False
    anisotropic_scale_x: float = 1.0
    anisotropic_scale_y: float = 1.0
    shear: float = 0.0


def apply_perturbation(site: Any, rng: random.Random, species_lookup: dict[str, Any], *, displacement: float = 0.0, radius_variation: float = 0.0, global_distortion: float = 0.0, species_swap: bool = False, vacancy: bool = False, extra_atom: bool = False):
    effect = {
        "site_id": site.id,
        "x": site.x,
        "y": site.y,
        "radius": site.radius_ideal,
        "species": species_lookup[site.allowed_species[0]].id if site.allowed_species else "A",
        "position_error": 0.0,
        "radius_error": 0.0,
        "species_valid": True,
        "vacancy": vacancy,
        "extra_atom": extra_atom,
        "global_distortion": global_distortion,
    }

    if displacement > 0:
        dx = rng.uniform(-displacement, displacement)
        dy = rng.uniform(-displacement, displacement)
        effect["x"] = site.x + dx
        effect["y"] = site.y + dy
        effect["position_error"] = math.hypot(dx, dy)

    if radius_variation != 0:
        scale = 1.0 + radius_variation
        effect["radius"] = site.radius_ideal * scale
        effect["radius_error"] = abs(radius_variation)

    if species_swap:
        alt_species = site.allowed_species[1] if len(site.allowed_species) > 1 else site.allowed_species[0]
        effect["species"] = alt_species
        effect["species_valid"] = False

    return effect
