import json
from pathlib import Path

from material_visual_dataset.classification.classifier import classify_structure, score_structure
from material_visual_dataset.config.colors import PALETTE
from material_visual_dataset.dataset.generator import generate_dataset, generate_teachable_machine_dataset
from material_visual_dataset.structures.sites import Site, Species
from material_visual_dataset.structures.templates import NaClTemplate, PerovskiteTemplate, SquareTemplate


def test_species_and_site_validation():
    species = Species(id="A", name="blue", color="blue", radius=18)
    site = Site(
        id=0,
        site_type="A",
        x=0.5,
        y=0.5,
        radius_ideal=20,
        radius_min=16,
        radius_max=24,
        allowed_species=["blue", "red"],
        position_tolerance=0.08,
    )

    assert species.id == "A"
    assert site.radius_min < site.radius_ideal < site.radius_max
    assert site.allowed_species == ["blue", "red"]
    assert PALETTE["blue"]


def test_template_generates_sites():
    square = SquareTemplate()
    nacl = NaClTemplate()
    perovskite = PerovskiteTemplate()

    assert len(square.sites) > 0
    assert len(nacl.sites) > 0
    assert len(perovskite.sites) > 0

    for site in square.sites + nacl.sites + perovskite.sites:
        assert site.radius_min < site.radius_ideal < site.radius_max


def test_classify_structure_label():
    score = score_structure(
        position_error=0.01,
        radius_error=0.01,
        species_valid=True,
        vacancy=False,
        extra_atom=False,
        global_distortion=0.02,
    )
    label = classify_structure(score)

    assert label in {"ESTÁVEL", "LIMÍTROFE", "INSTÁVEL"}
    assert score >= 0.0


def test_dataset_reproducibility():
    ds1 = generate_dataset(n=3, seed=123, output_dir="/tmp/material_visual_dataset_test_1")
    ds2 = generate_dataset(n=3, seed=123, output_dir="/tmp/material_visual_dataset_test_2")

    assert ds1[0]["id"] == ds2[0]["id"]
    assert json.dumps(ds1[0], sort_keys=True) == json.dumps(ds2[0], sort_keys=True)


def test_dataset_has_unstable_examples():
    data = generate_dataset(n=80, seed=7, output_dir="/tmp/material_visual_dataset_unstable")
    labels = {record["expected_class"] for record in data}

    assert "INSTÁVEL" in labels
    assert len([r for r in data if r["expected_class"] == "INSTÁVEL"]) > 0


def test_teachable_machine_dataset_exports_clean_labeled_images():
    output_dir = "/tmp/material_visual_dataset_tm_test"
    result = generate_teachable_machine_dataset(n=6, seed=21, output_dir=output_dir)

    assert isinstance(result, dict)
    assert set(result) == {"train", "validation"}

    for split_name, class_map in result.items():
        assert set(class_map) == {"estavel", "limitrofe", "instavel"}
        for label, image_paths in class_map.items():
            assert image_paths or split_name == "validation"
            assert all(path.exists() for path in image_paths)
            assert all(path.suffix.lower() == ".png" for path in image_paths)

    top_dirs = {p.name for p in Path(output_dir).iterdir() if p.is_dir()}
    assert top_dirs == {"train", "validation"}

    for split_name in ("train", "validation"):
        split_subdirs = {p.name for p in (Path(output_dir) / split_name).iterdir() if p.is_dir()}
        assert split_subdirs == {"estavel", "limitrofe", "instavel"}
