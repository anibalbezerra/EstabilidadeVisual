from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DatasetSettings:
    image_size: int = 800
    margin: float = 0.12
    background_color: str = "#F8FAFC"
    ideal_color: str = "#CBD5E1"
    actual_color: str = "#0F172A"
    ring_line_color: str = "#475569"
    ring_alpha: float = 0.9
    atom_alpha: float = 0.95
    min_examples_per_class: int = 5
    default_seed: int = 12345
    label_order: tuple[str, str, str] = ("ESTÁVEL", "LIMÍTROFE", "INSTÁVEL")


SETTINGS = DatasetSettings()
