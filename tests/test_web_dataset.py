from __future__ import annotations

import json
from pathlib import Path

from tools.prepare_web_dataset import prepare_web_dataset


def test_prepare_web_dataset_creates_balanced_questions(tmp_path):
    source_root = tmp_path / "source"
    for label in ["estavel", "limitrofe", "instavel"]:
        (source_root / label).mkdir(parents=True)
        for index in range(3):
            (source_root / label / f"{label}_{index}.png").write_bytes(b"fakepng")

    output_root = tmp_path / "web_game"
    questions = prepare_web_dataset(
        source_root=source_root,
        output_root=output_root,
        number_of_images=3,
        seed=7,
    )

    assert len(questions) == 9
    assert {q["answer"] for q in questions} == {"estavel", "limitrofe", "instavel"}
    assert all(q["id"].startswith("q") for q in questions)
    assert all("estavel" not in q["image"] and "limitrofe" not in q["image"] and "instavel" not in q["image"] for q in questions)

    data_path = output_root / "js" / "data.js"
    assert data_path.exists()
    content = data_path.read_text(encoding="utf-8")
    assert "QUESTION_DATA" in content
    assert "answer" in content

    payload_path = output_root / "questions.json"
    assert payload_path.exists()
    loaded = json.loads(payload_path.read_text(encoding="utf-8"))
    assert len(loaded) == 9
