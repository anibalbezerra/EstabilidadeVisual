from __future__ import annotations

from pathlib import Path

from material_visual_dataset.rendering.renderer import render_structure


def generate_debug_images(structure_records, output_dir: str | Path):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    for record in structure_records:
        render_structure(output / f"debug_{record['id']}.png", record, debug=True)
