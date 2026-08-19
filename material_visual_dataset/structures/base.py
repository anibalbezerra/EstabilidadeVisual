from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple


@dataclass
class CrystalTemplate:
    name: str
    description: str
    sites: List[Any] = field(default_factory=list)
    periodicity: Tuple[float, float] = (1.0, 1.0)
    connections: List[Tuple[int, int]] = field(default_factory=list)

    def validate(self) -> None:
        for site in self.sites:
            site.validate()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "periodicity": list(self.periodicity),
            "sites": [
                {
                    "id": site.id,
                    "site_type": site.site_type,
                    "x": site.x,
                    "y": site.y,
                    "radius_ideal": site.radius_ideal,
                    "radius_min": site.radius_min,
                    "radius_max": site.radius_max,
                    "allowed_species": site.allowed_species,
                    "position_tolerance": site.position_tolerance,
                }
                for site in self.sites
            ],
        }
