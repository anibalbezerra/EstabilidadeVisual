from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def generate_contact_sheet(records, output_path: str | Path, *, ncols: int = 5, base_dir: str | Path | None = None):
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    base_dir = Path(base_dir) if base_dir is not None else Path()

    fig, axes = plt.subplots(nrows=3, ncols=ncols, figsize=(15, 9))
    for ax in axes.flat:
        ax.axis("off")

    for idx, record in enumerate(records[:15]):
        row, col = divmod(idx, ncols)
        ax = axes[row, col]
        ax.axis("off")
        if "image_path" in record:
            image_path = Path(record["image_path"])
            if not image_path.is_absolute():
                image_path = base_dir / image_path
            if image_path.exists():
                img = plt.imread(image_path)
                ax.imshow(img)
                ax.set_title(record["expected_class"], fontsize=8)

    fig.tight_layout()
    fig.savefig(output, dpi=200)
    plt.close(fig)
