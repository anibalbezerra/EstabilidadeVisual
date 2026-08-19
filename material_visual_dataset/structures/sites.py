from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class Species:
    id: str
    name: str
    color: str
    radius: float


@dataclass
class Site:
    id: int
    site_type: str
    x: float
    y: float
    radius_ideal: float
    radius_min: float
    radius_max: float
    allowed_species: List[str] = field(default_factory=list)
    position_tolerance: float = 0.08
    description: str = ""

    def validate(self) -> None:
        if not (self.radius_min < self.radius_ideal < self.radius_max):
            raise ValueError(f"Invalid radius range for site {self.id}: min<{self.radius_min}, ideal={self.radius_ideal}, max={self.radius_max}")


@dataclass
class IdealSiteState:
    site: Site
    center: tuple[float, float]
    allowed_species: list[str]
    ring_inner: float
    ring_outer: float
    ideal_radius: float


@dataclass
class PerturbedAtom:
    site_id: int
    species: str
    x: float
    y: float
    radius: float
    valid_species: bool
    valid_position: bool
    valid_radius: bool
    is_vacancy: bool = False
    is_extra: bool = False
