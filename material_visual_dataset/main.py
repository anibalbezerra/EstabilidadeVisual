from __future__ import annotations

from pathlib import Path

from material_visual_dataset.config.settings import load_teachable_machine_config
from material_visual_dataset.dataset.generator import generate_dataset, generate_teachable_machine_dataset
from material_visual_dataset.dataset.split import random_split
from material_visual_dataset.validation.contact_sheet import generate_contact_sheet


def main():
    output_dir = Path("dataset")
    records = generate_dataset(n=30, seed=42, output_dir=output_dir)

    for record in records:
        if "image_path" in record:
            continue

    split = random_split(records, seed=42)
    for name, subset in split.items():
        for record in subset:
            record["split"] = name

    gallery_path = output_dir / "gallery" / "validation_contact_sheet.png"
    generate_contact_sheet(records[:15], gallery_path, base_dir=output_dir)

    teachable_config = load_teachable_machine_config()
    teachable_dir = Path(teachable_config.output_dir)
    tm_dataset = generate_teachable_machine_dataset(
        n=teachable_config.total_images,
        seed=teachable_config.seed,
        output_dir=teachable_dir,
        validation_fraction=teachable_config.validation_fraction,
    )
    counts = {
        "train": {label: len(paths) for label, paths in tm_dataset["train"].items()},
        "validation": {label: len(paths) for label, paths in tm_dataset["validation"].items()},
    }
    print(f"Generated {len(records)} images in {output_dir}")
    print(f"Generated clean Teachable Machine dataset in {teachable_dir}: {counts}")


if __name__ == "__main__":
    main()
