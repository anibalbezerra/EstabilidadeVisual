from __future__ import annotations

import random
from pathlib import Path
from typing import Any, Dict, List


def random_split(records: List[Dict[str, Any]], *, train_ratio: float = 0.7, validation_ratio: float = 0.15, seed: int = 123):
    rng = random.Random(seed)
    shuffled = records[:]
    rng.shuffle(shuffled)
    n = len(shuffled)
    n_train = int(n * train_ratio)
    n_validation = int(n * validation_ratio)
    return {
        "train": shuffled[:n_train],
        "validation": shuffled[n_train:n_train + n_validation],
        "test": shuffled[n_train + n_validation:],
    }


def template_split(records: List[Dict[str, Any]], *, test_templates: list[str] | None = None):
    templates = test_templates or ["perovskite"]
    partition = {"train": [], "validation": [], "test": []}
    for record in records:
        if record.get("template") in templates:
            partition["test"].append(record)
        else:
            partition["train"].append(record)
    partition["validation"] = partition["train"][-max(1, len(partition["train"]) // 10):]
    partition["train"] = partition["train"][:-len(partition["validation"]) or None]
    return partition
