from __future__ import annotations

import csv
import json
import random
import shutil
from pathlib import Path
from typing import Any, Dict, List

from material_visual_dataset.classification.classifier import classify_structure, score_structure
from material_visual_dataset.config.colors import PALETTE
from material_visual_dataset.config.settings import load_teachable_machine_config
from material_visual_dataset.rendering.renderer import render_structure
from material_visual_dataset.structures.templates import NaClTemplate, PerovskiteTemplate, SquareTemplate


def _template_sites(template_name: str):
    templates = {
        "square": SquareTemplate,
        "nacl": NaClTemplate,
        "perovskite": PerovskiteTemplate,
    }
    if template_name not in templates:
        raise ValueError(f"Unknown template: {template_name}")
    return templates[template_name]()


def generate_dataset(n: int = 50, seed: int = 12345, output_dir: str | Path = "dataset", *, template_split: bool = False):
    rng = random.Random(seed)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    all_records = []
    for idx in range(n):
        template = rng.choice([SquareTemplate(), NaClTemplate(), PerovskiteTemplate()])
        record = _generate_structure_record(template, idx, rng, seed=seed)
        all_records.append(record)

    images_dir = output_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    metadata_dir = output_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)

    for record in all_records:
        image_path = images_dir / f"{record['id']}.png"
        render_structure(image_path, record)
        record["image_path"] = str(Path("images") / f"{record['id']}.png")

    for record in all_records:
        with open(output_dir / "metadata" / f"{record['id']}.json", "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)

    for record in all_records:
        csv_path = metadata_dir / "all.csv"
        with open(csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "template", "seed", "expected_class", "classification_score"])
            if f.tell() == 0:
                writer.writeheader()
            writer.writerow({
                "id": record["id"],
                "template": record["template"],
                "seed": record["seed"],
                "expected_class": record["expected_class"],
                "classification_score": record["classification_score"],
            })

    return all_records


def generate_teachable_machine_dataset(
    n: int | None = None,
    seed: int | None = None,
    output_dir: str | Path | None = None,
    validation_fraction: float | None = None,
    config_path: str | Path | None = None,
    include_reference: bool | None = None,
) -> dict[str, dict[str, list[Path]]]:
    config = load_teachable_machine_config(config_path)
    if n is None:
        n = config.total_images
    if seed is None:
        seed = config.seed
    if output_dir is None:
        output_dir = config.output_dir
    if validation_fraction is None:
        validation_fraction = config.validation_fraction
    if include_reference is None:
        include_reference = config.include_reference or config.display_reference_rings

    rng = random.Random(seed)
    root_dir = Path(output_dir)
    if config.overwrite_existing and root_dir.exists():
        shutil.rmtree(root_dir)
    root_dir.mkdir(parents=True, exist_ok=True)

    label_order = list(config.label_order)
    split_names = ["train", "validation"]
    result: dict[str, dict[str, list[Path]]] = {split: {label: [] for label in label_order} for split in split_names}

    for split_dir in split_names:
        for label in label_order:
            (root_dir / split_dir / label).mkdir(parents=True, exist_ok=True)

    if n <= 0:
        return result

    base = n // len(label_order)
    extra = n % len(label_order)
    per_class = {label: base + (1 if idx < extra else 0) for idx, label in enumerate(label_order)}

    for label in label_order:
        target_class = {
            "estavel": "ESTÁVEL",
            "limitrofe": "LIMÍTROFE",
            "instavel": "INSTÁVEL",
        }[label]
        total = max(per_class[label], 1)
        train_count = max(1, int(round(total * (1.0 - validation_fraction)))) if total > 1 else 1
        validation_count = total - train_count
        if total == 1:
            train_count = 1
            validation_count = 0
        if validation_count < 0:
            validation_count = 0

        samples = []
        for sample_idx in range(total):
            template = rng.choice([SquareTemplate(), NaClTemplate(), PerovskiteTemplate()])
            record = _generate_structure_record_for_class(template, f"{label}_{sample_idx:04d}", rng, seed=seed, target_class=target_class)
            samples.append(record)

        for record in samples[:train_count]:
            img = root_dir / "train" / label / f"{record['id']}.png"
            render_structure(img, {**record, "expected_class": record["expected_class"]}, include_reference=include_reference)
            result["train"][label].append(img)

        for record in samples[train_count:train_count + validation_count]:
            img = root_dir / "validation" / label / f"{record['id']}.png"
            render_structure(img, {**record, "expected_class": record["expected_class"]}, include_reference=include_reference)
            result["validation"][label].append(img)

    return result


def _generate_structure_record_for_class(template, idx: int | str, rng: random.Random, *, seed: int, target_class: str):
    template_name = template.name
    site_records = []
    score_terms = []

    if target_class == "ESTÁVEL":
        pos_error_range = (0.0, 0.035)
        radius_error_range = (0.0, 0.08)
        species_valid = True
    elif target_class == "LIMÍTROFE":
        pos_error_range = (0.04, 0.12)
        radius_error_range = (0.08, 0.18)
        species_valid = None
    else:
        pos_error_range = (0.14, 0.26)
        radius_error_range = (0.20, 0.38)
        species_valid = None

    for site in template.sites:
        allowed = site.allowed_species
        actual_species = rng.choice(allowed)

        if target_class == "ESTÁVEL":
            pos_error = rng.uniform(*pos_error_range)
            radius_error = rng.uniform(*radius_error_range)
            species_valid = True
            actual_species = rng.choice(allowed)
        elif target_class == "LIMÍTROFE":
            pos_error = rng.uniform(*pos_error_range)
            radius_error = rng.uniform(*radius_error_range)
            species_valid = rng.random() < 0.9
            if not species_valid:
                actual_species = rng.choice([s for s in list(PALETTE.keys()) if s not in allowed]) or rng.choice(list(PALETTE.keys()))
            else:
                actual_species = rng.choice(allowed)
        else:
            pos_error = rng.uniform(*pos_error_range)
            radius_error = rng.uniform(*radius_error_range)
            species_valid = rng.random() < 0.5
            if not species_valid:
                actual_species = rng.choice([s for s in list(PALETTE.keys()) if s not in allowed]) or rng.choice(list(PALETTE.keys()))
            else:
                actual_species = rng.choice(allowed)

        pos_shift = rng.choice([-1.0, 1.0]) * pos_error
        radius_factor = radius_error if rng.random() < 0.5 else -radius_error
        radius_actual = site.radius_ideal * (1 + radius_factor)

        site_records.append({
            "site_id": site.id,
            "site_type": site.site_type,
            "ideal_position": [site.x, site.y],
            "actual_position": [site.x + pos_shift, site.y + pos_shift * 0.4],
            "radius_ideal": site.radius_ideal,
            "radius_min": site.radius_min,
            "radius_max": site.radius_max,
            "radius_actual": radius_actual,
            "allowed_species": allowed,
            "actual_species": actual_species,
            "position_error": pos_error,
            "radius_error": abs(radius_actual - site.radius_ideal) / max(site.radius_ideal, 1e-6),
            "species_valid": species_valid,
        })

        score_terms.append((
            pos_error,
            abs(radius_actual - site.radius_ideal) / max(site.radius_ideal, 1e-6),
            species_valid,
            False,
            False,
            0.0,
        ))

    score = score_structure(
        position_error=max(item[0] for item in score_terms) if score_terms else 0.0,
        radius_error=max(item[1] for item in score_terms) if score_terms else 0.0,
        species_valid=all(item[2] for item in score_terms),
        vacancy=False,
        extra_atom=False,
        global_distortion=0.0,
    )
    label = classify_structure(score)
    record = {
        "id": f"{template_name}_{idx:05d}" if isinstance(idx, int) else f"{template_name}_{idx}",
        "template": template_name,
        "seed": seed,
        "expected_class": label,
        "classification_score": round(score, 4),
        "sites": site_records,
        "perturbations": {
            "displacement": max(site["position_error"] for site in site_records),
            "radius_variation": max(site["radius_error"] for site in site_records),
            "global_distortion": 0.0,
            "vacancies": 0,
            "extra_atoms": 0,
            "substitutions": sum(1 for site in site_records if not site["species_valid"]),
        },
    }
    return record


def _generate_structure_record(template, idx: int, rng: random.Random, *, seed: int):
    template_name = template.name
    site_records = []
    score_terms = []

    class_targets = ["ESTÁVEL", "LIMÍTROFE", "INSTÁVEL"]
    target_class = rng.choices(class_targets, weights=[0.5, 0.35, 0.15], k=1)[0]

    for site in template.sites:
        allowed = site.allowed_species
        actual_species = rng.choice(allowed)

        if target_class == "ESTÁVEL":
            pos_error = rng.uniform(0.0, 0.035)
            radius_error = rng.uniform(0.0, 0.08)
            species_valid = True
            actual_species = rng.choice(allowed)
        elif target_class == "LIMÍTROFE":
            pos_error = rng.uniform(0.04, 0.12)
            radius_error = rng.uniform(0.08, 0.18)
            species_valid = rng.random() < 0.9
            if not species_valid:
                actual_species = rng.choice([s for s in list(PALETTE.keys()) if s not in allowed]) or rng.choice(list(PALETTE.keys()))
            else:
                actual_species = rng.choice(allowed)
        else:
            pos_error = rng.uniform(0.14, 0.26)
            radius_error = rng.uniform(0.20, 0.38)
            species_valid = rng.random() < 0.5
            if not species_valid:
                actual_species = rng.choice([s for s in list(PALETTE.keys()) if s not in allowed]) or rng.choice(list(PALETTE.keys()))
            else:
                actual_species = rng.choice(allowed)

        pos_shift = rng.choice([-1.0, 1.0]) * pos_error
        radius_factor = radius_error if rng.random() < 0.5 else -radius_error
        radius_actual = site.radius_ideal * (1 + radius_factor)

        site_records.append({
            "site_id": site.id,
            "site_type": site.site_type,
            "ideal_position": [site.x, site.y],
            "actual_position": [site.x + pos_shift, site.y + pos_shift * 0.4],
            "radius_ideal": site.radius_ideal,
            "radius_min": site.radius_min,
            "radius_max": site.radius_max,
            "radius_actual": radius_actual,
            "allowed_species": allowed,
            "actual_species": actual_species,
            "position_error": pos_error,
            "radius_error": abs(radius_actual - site.radius_ideal) / max(site.radius_ideal, 1e-6),
            "species_valid": species_valid,
        })

        score_terms.append((
            pos_error,
            abs(radius_actual - site.radius_ideal) / max(site.radius_ideal, 1e-6),
            species_valid,
            False,
            False,
            0.0,
        ))

    score = score_structure(
        position_error=max(item[0] for item in score_terms) if score_terms else 0.0,
        radius_error=max(item[1] for item in score_terms) if score_terms else 0.0,
        species_valid=all(item[2] for item in score_terms),
        vacancy=False,
        extra_atom=False,
        global_distortion=0.0,
    )
    label = classify_structure(score)
    record = {
        "id": f"{template_name}_{idx:05d}",
        "template": template_name,
        "seed": seed,
        "expected_class": label,
        "classification_score": round(score, 4),
        "sites": site_records,
        "perturbations": {
            "displacement": max(site["position_error"] for site in site_records),
            "radius_variation": max(site["radius_error"] for site in site_records),
            "global_distortion": 0.0,
            "vacancies": 0,
            "extra_atoms": 0,
            "substitutions": sum(1 for site in site_records if not site["species_valid"]),
        },
    }
    return record

    for site in template.sites:
        allowed = site.allowed_species
        actual_species = rng.choice(allowed)

        if target_class == "ESTÁVEL":
            pos_error = rng.uniform(0.0, 0.035)
            radius_error = rng.uniform(0.0, 0.08)
            species_valid = True
            actual_species = rng.choice(allowed)
        elif target_class == "LIMÍTROFE":
            pos_error = rng.uniform(0.04, 0.12)
            radius_error = rng.uniform(0.08, 0.18)
            species_valid = rng.random() < 0.9
            if not species_valid:
                actual_species = rng.choice([s for s in list(PALETTE.keys()) if s not in allowed]) or rng.choice(list(PALETTE.keys()))
            else:
                actual_species = rng.choice(allowed)
        else:
            pos_error = rng.uniform(0.14, 0.26)
            radius_error = rng.uniform(0.20, 0.38)
            species_valid = rng.random() < 0.5
            if not species_valid:
                actual_species = rng.choice([s for s in list(PALETTE.keys()) if s not in allowed]) or rng.choice(list(PALETTE.keys()))
            else:
                actual_species = rng.choice(allowed)

        pos_shift = rng.choice([-1.0, 1.0]) * pos_error
        radius_factor = radius_error if rng.random() < 0.5 else -radius_error
        radius_actual = site.radius_ideal * (1 + radius_factor)

        site_records.append({
            "site_id": site.id,
            "site_type": site.site_type,
            "ideal_position": [site.x, site.y],
            "actual_position": [site.x + pos_shift, site.y + pos_shift * 0.4],
            "radius_ideal": site.radius_ideal,
            "radius_min": site.radius_min,
            "radius_max": site.radius_max,
            "radius_actual": radius_actual,
            "allowed_species": allowed,
            "actual_species": actual_species,
            "position_error": pos_error,
            "radius_error": abs(radius_actual - site.radius_ideal) / max(site.radius_ideal, 1e-6),
            "species_valid": species_valid,
        })

        score_terms.append((
            pos_error,
            abs(radius_actual - site.radius_ideal) / max(site.radius_ideal, 1e-6),
            species_valid,
            False,
            False,
            0.0,
        ))

    score = score_structure(
        position_error=max(item[0] for item in score_terms) if score_terms else 0.0,
        radius_error=max(item[1] for item in score_terms) if score_terms else 0.0,
        species_valid=all(item[2] for item in score_terms),
        vacancy=False,
        extra_atom=False,
        global_distortion=0.0,
    )
    label = classify_structure(score)
    record = {
        "id": f"{template_name}_{idx:05d}",
        "template": template_name,
        "seed": seed,
        "expected_class": label,
        "classification_score": round(score, 4),
        "sites": site_records,
        "perturbations": {
            "displacement": max(site["position_error"] for site in site_records),
            "radius_variation": max(site["radius_error"] for site in site_records),
            "global_distortion": 0.0,
            "vacancies": 0,
            "extra_atoms": 0,
            "substitutions": sum(1 for site in site_records if not site["species_valid"]),
        },
    }
    return record
