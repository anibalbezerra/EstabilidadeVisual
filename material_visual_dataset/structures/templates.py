from __future__ import annotations

from math import cos, pi, sin

from material_visual_dataset.structures.base import CrystalTemplate
from material_visual_dataset.structures.sites import Site


class SquareTemplate(CrystalTemplate):
    def __init__(self):
        sites = []
        x_positions = [0.14, 0.50, 0.86]
        y_positions = [0.14, 0.50, 0.86]
        for i, x in enumerate(x_positions):
            for j, y in enumerate(y_positions):
                sites.append(
                    Site(
                        id=len(sites),
                        site_type="A",
                        x=x,
                        y=y,
                        radius_ideal=15.0,
                        radius_min=11.5,
                        radius_max=18.5,
                        allowed_species=["blue", "cyan", "green"],
                        position_tolerance=0.05,
                    )
                )
        super().__init__(
            name="square",
            description="Rede quadrada simplificada com espaçamento maior apenas no background ideal para reduzir sobreposição.",
            sites=sites,
            periodicity=(1.0, 1.0),
            connections=[],
        )


class NaClTemplate(CrystalTemplate):
    def __init__(self):
        sites = []
        for i in range(3):
            for j in range(3):
                x = 0.16 + i * 0.24
                y = 0.16 + j * 0.24
                sites.append(
                    Site(
                        id=len(sites),
                        site_type="A",
                        x=x,
                        y=y,
                        radius_ideal=19.0,
                        radius_min=15.0,
                        radius_max=22.5,
                        allowed_species=["blue", "green", "yellow"],
                        position_tolerance=0.04,
                    )
                )
        for i in range(2):
            for j in range(2):
                x = 0.42 + i * 0.16
                y = 0.42 + j * 0.16
                sites.append(
                    Site(
                        id=len(sites),
                        site_type="B",
                        x=x,
                        y=y,
                        radius_ideal=14.5,
                        radius_min=11.0,
                        radius_max=17.5,
                        allowed_species=["red", "purple", "cyan"],
                        position_tolerance=0.04,
                    )
                )
        super().__init__(
            name="nacl",
            description="Estrutura tipo NaCl simplificada com sub-redes intercaladas e espaçamento mais amplo no background ideal.",
            sites=sites,
            periodicity=(1.0, 1.0),
            connections=[],
        )


class PerovskiteTemplate(CrystalTemplate):
    def __init__(self):
        sites = []
        centers = [(0.16, 0.16), (0.84, 0.16), (0.16, 0.84), (0.84, 0.84), (0.5, 0.5)]
        for idx, (x, y) in enumerate(centers):
            if idx < 4:
                species = ["blue", "cyan", "green", "yellow"]
                radius = 17.5
                rmin, rmax = 14.0, 21.0
                tolerance = 0.05
            else:
                species = ["red", "purple", "orange"]
                radius = 14.5
                rmin, rmax = 11.0, 18.0
                tolerance = 0.06
            sites.append(
                Site(
                    id=len(sites),
                    site_type="A" if idx < 4 else "B",
                    x=x,
                    y=y,
                    radius_ideal=radius,
                    radius_min=rmin,
                    radius_max=rmax,
                    allowed_species=species,
                    position_tolerance=tolerance,
                )
            )
        super().__init__(
            name="perovskite",
            description="Estrutura tipo perovskita simplificada com espaçamento maior no background para isolar o molde ideal.",
            sites=sites,
            periodicity=(1.0, 1.0),
            connections=[],
        )


def generate_hexagonal_sites(radius: float = 0.28, count: int = 7):
    sites = []
    for i in range(count):
        angle = 2 * pi * i / count
        x = 0.5 + radius * cos(angle)
        y = 0.5 + radius * sin(angle)
        sites.append(
            Site(
                id=len(sites),
                site_type="A",
                x=x,
                y=y,
                radius_ideal=20.0,
                radius_min=16.0,
                radius_max=24.0,
                allowed_species=["green", "blue", "cyan"],
                position_tolerance=0.08,
            )
        )
    return sites
