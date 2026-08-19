from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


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


@dataclass(frozen=True)
class TeachableMachineConfig:
    output_dir: str = "dataset/teachable_machine"
    total_images: int = 240
    images_per_class: int | None = None
    validation_fraction: float = 0.2
    seed: int = 12345
    label_order: tuple[str, str, str] = ("estavel", "limitrofe", "instavel")
    overwrite_existing: bool = True
    include_reference: bool = False
    file_format: str = "png"
    display_reference_rings: bool = True


SETTINGS = DatasetSettings()


def load_teachable_machine_config(config_path: str | Path | None = None) -> TeachableMachineConfig:
    base_path = Path(config_path) if config_path else Path(__file__).with_name("teachable_machine_config.json")
    if not base_path.exists():
        return TeachableMachineConfig()

    with base_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    label_order = tuple(data.get("label_order", TeachableMachineConfig().label_order))
    total_images = int(data.get("total_images", TeachableMachineConfig().total_images))
    images_per_class = data.get("images_per_class")
    if images_per_class is not None:
        images_per_class = int(images_per_class)

    return TeachableMachineConfig(
        output_dir=data.get("output_dir", TeachableMachineConfig().output_dir),
        total_images=total_images,
        images_per_class=images_per_class,
        validation_fraction=float(data.get("validation_fraction", TeachableMachineConfig().validation_fraction)),
        seed=int(data.get("seed", TeachableMachineConfig().seed)),
        label_order=label_order,
        overwrite_existing=bool(data.get("overwrite_existing", TeachableMachineConfig().overwrite_existing)),
        include_reference=bool(data.get("include_reference", TeachableMachineConfig().include_reference)),
        file_format=data.get("file_format", TeachableMachineConfig().file_format),
        display_reference_rings=bool(data.get("display_reference_rings", TeachableMachineConfig().display_reference_rings)),
    )
