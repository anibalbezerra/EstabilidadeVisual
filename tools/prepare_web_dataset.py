from __future__ import annotations

import argparse
import json
import random
import shutil
from pathlib import Path

LABELS = ("estavel", "limitrofe", "instavel")
DISPLAY_LABELS = {
    "estavel": "ESTÁVEL",
    "limitrofe": "LIMÍTROFE",
    "instavel": "INSTÁVEL",
}
EXPLANATIONS = {
    "estavel": "Os sítios permanecem próximos do padrão ideal, com pequenos deslocamentos e pouca variação de raio.",
    "limitrofe": "Há desvio visível, mas a organização geral ainda permanece próxima da estabilidade.",
    "instavel": "Há deslocamentos fortes e perda da organização visual esperada, com ruptura clara do padrão.",
}


def _resolve_source_dir(source_root: Path) -> Path:
    root = source_root.expanduser().resolve()
    if root.is_dir() and any((root / label).is_dir() for label in LABELS):
        return root
    for label in LABELS:
        candidate = root / label
        if candidate.is_dir():
            return root
    if root.is_dir():
        return root
    raise FileNotFoundError(f"Source dataset not found: {source_root}")


def _list_label_files(source_root: Path) -> dict[str, list[Path]]:
    root = _resolve_source_dir(source_root)
    files: dict[str, list[Path]] = {label: [] for label in LABELS}
    for label in LABELS:
        label_dir = root / label
        if label_dir.is_dir():
            files[label].extend(sorted(label_dir.glob("*.png")))
        elif root.is_dir():
            matches = sorted(root.glob(f"**/{label}/*.png"))
            files[label].extend(matches)
    return files


def prepare_web_dataset(
    source_root: str | Path = "dataset/web_dataset_large/train",
    output_root: str | Path = "web_game",
    number_of_images: int | None = None,
    seed: int = 42,
) -> list[dict[str, str]]:
    candidate = Path(source_root)
    if not candidate.exists():
        fallback = Path("dataset/manual_pool/train")
        if fallback.exists():
            candidate = fallback
    source_dir = _resolve_source_dir(candidate)
    root = Path(output_root)
    images_dir = root / "assets" / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    label_files = _list_label_files(source_dir)
    available_counts = {label: len(files) for label, files in label_files.items()}
    if not any(available_counts.values()):
        raise FileNotFoundError(f"No PNG files found under {source_dir}")

    balanced_count = min(available_counts.values())
    requested = number_of_images if number_of_images is not None else balanced_count
    requested = max(1, min(requested, balanced_count))

    rng = random.Random(seed)
    selected: list[tuple[str, Path]] = []
    for label in LABELS:
        pool = label_files[label][:]
        rng.shuffle(pool)
        for image_path in pool[:requested]:
            selected.append((label, image_path))

    rng.shuffle(selected)
    questions: list[dict[str, str]] = []
    for index, (label, source_path) in enumerate(selected, start=1):
        question_id = f"q{index:03d}"
        destination = images_dir / f"{question_id}.png"
        shutil.copy2(source_path, destination)
        questions.append(
            {
                "id": question_id,
                "image": f"assets/images/{question_id}.png",
                "answer": label,
                "label": DISPLAY_LABELS[label],
                "explanation": EXPLANATIONS[label],
            }
        )

    questions_file = root / "questions.json"
    questions_file.write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8")

    js_dir = root / "js"
    js_dir.mkdir(parents=True, exist_ok=True)
    data_js = "const QUESTION_DATA = " + json.dumps(questions, ensure_ascii=False, indent=2) + ";\n"
    (js_dir / "data.js").write_text(data_js, encoding="utf-8")
    return questions


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare a balanced static dataset for the Estabilidade Visual web game.")
    parser.add_argument("--source-root", type=Path, default=Path("dataset/manual_pool/train"), help="Root folder with estavel/limitrofe/instavel subfolders. Prefer the display/reference pool so the web game keeps the expected overlay rings.")
    parser.add_argument("--output-root", type=Path, default=Path("web_game"), help="Folder that will receive the static web files.")
    parser.add_argument("--number-of-images", type=int, default=None, help="Images per class to keep in the web game.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed used for balancing and shuffling.")
    args = parser.parse_args()

    questions = prepare_web_dataset(
        source_root=args.source_root,
        output_root=args.output_root,
        number_of_images=args.number_of_images,
        seed=args.seed,
    )
    print(f"Prepared {len(questions)} questions in {args.output_root / 'assets' / 'images'}")


if __name__ == "__main__":
    main()
