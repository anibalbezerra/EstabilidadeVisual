from __future__ import annotations

import random
import shutil
from pathlib import Path

import streamlit as st

from material_visual_dataset.config.settings import load_teachable_machine_config
from material_visual_dataset.dataset.generator import generate_teachable_machine_dataset

PROJECT_ROOT = Path(__file__).resolve().parent
POOL_DIR = PROJECT_ROOT / "dataset" / "manual_pool"
CLEAN_POOL_DIR = PROJECT_ROOT / "dataset" / "manual_pool_clean"
REFERENCE_DIR = PROJECT_ROOT / "dataset" / "manual_reference"
CLASSIFIED_DIR = PROJECT_ROOT / "dataset" / "manual_classification"

CLASS_LABELS = {
    "estavel": "Estável",
    "limitrofe": "Limitrofe",
    "instavel": "Instável",
}

EXPLANATIONS = {
    "estavel": "Estrutura estável: os sítios permanecem próximos do padrão ideal, com pequenos deslocamentos e pouca variação de raio.",
    "limitrofe": "Estrutura limítrofe: há desvio visível em posição ou tamanho, mas ainda não é um padrão claramente instável.",
    "instavel": "Estrutura instável: há deslocamentos fortes, variações de raio grandes ou inconsistências que rompem a organização visual esperada.",
}


@st.cache_data
def _build_reference_examples() -> dict[str, Path]:
    reference_root = REFERENCE_DIR
    config = load_teachable_machine_config()
    generate_teachable_machine_dataset(
        n=9,
        seed=config.seed,
        output_dir=reference_root,
        validation_fraction=0.0,
        include_reference=True,
    )

    samples: dict[str, Path] = {}
    for label in CLASS_LABELS:
        candidates = sorted((reference_root / "train" / label).glob("*.png"))
        if candidates:
            samples[label] = candidates[0]
    return samples


@st.cache_data
def _load_pool() -> tuple[list[Path], list[Path]]:
    display_root = POOL_DIR
    clean_root = CLEAN_POOL_DIR
    config = load_teachable_machine_config()

    generate_teachable_machine_dataset(
        n=90,
        seed=config.seed,
        output_dir=display_root,
        validation_fraction=0.0,
        include_reference=True,
    )
    generate_teachable_machine_dataset(
        n=90,
        seed=config.seed,
        output_dir=clean_root,
        validation_fraction=0.0,
        include_reference=False,
    )

    display_pool: list[Path] = []
    clean_pool: list[Path] = []
    for label in CLASS_LABELS:
        display_pool.extend(sorted((display_root / "train" / label).glob("*.png")))
        clean_pool.extend(sorted((clean_root / "train" / label).glob("*.png")))

    paired = list(zip(display_pool, clean_pool))
    random.shuffle(paired)
    return [display for display, _ in paired], [clean for _, clean in paired]


def _ensure_manual_classification_dir() -> None:
    CLASSIFIED_DIR.mkdir(parents=True, exist_ok=True)
    for label in CLASS_LABELS:
        (CLASSIFIED_DIR / label).mkdir(parents=True, exist_ok=True)


def _save_classified_image(source_path: Path, correct_label: str, clean_source: Path | None = None) -> Path:
    _ensure_manual_classification_dir()
    target_path = CLASSIFIED_DIR / correct_label / source_path.name
    if clean_source is not None and clean_source.exists():
        shutil.copy2(clean_source, target_path)
    else:
        shutil.copy2(source_path, target_path)
    return target_path


def _infer_expected_label(image_path: Path) -> str:
    for label in CLASS_LABELS:
        if f"/{label}/" in str(image_path.as_posix()):
            return label
    return "limitrofe"


st.set_page_config(page_title="Classificador Visual — Minigame", page_icon="🔬", layout="wide")


def reset_game() -> None:
    display_pool, clean_pool = _load_pool()
    st.session_state.manual_pool = display_pool
    st.session_state.manual_clean_pool = clean_pool
    st.session_state.manual_index = 0
    st.session_state.manual_score = 0
    st.session_state.manual_total = 0
    st.session_state.game_finished = False
    st.session_state.show_status = False
    st.session_state.last_result = None
    st.session_state.manual_initialized = True
    st.session_state.manual_answered = False
    st.session_state.manual_choice = "estavel"


def initialize_game() -> None:
    if st.session_state.get("manual_initialized", False):
        return
    reset_game()


initialize_game()

st.title("🧪 Minigame de Classificação Visual de Estruturas")
st.caption("Analise cada imagem e decida se a estrutura parece estável, limítrofe ou instável.")

button_cols = st.columns([1, 1, 1, 2])
with button_cols[0]:
    if st.button("🔄 Reiniciar"):
        reset_game()
        st.rerun()
with button_cols[1]:
    if st.button("✅ Encerrar partida"):
        st.session_state.game_finished = True
        st.session_state.show_status = True
with button_cols[2]:
    if st.button("📊 Ver status"):
        st.session_state.show_status = True

with st.sidebar:
    st.subheader("Regras rápidas")
    st.markdown(
        """
        - **Estável**: desvio pequeno, organização quase perfeita.
        - **Limitrofe**: há variação visível, mas ainda pode ser tolerável.
        - **Instável**: deslocamentos fortes e sinais claros de rompimento da rede.
        - O objetivo é classificar corretamente antes de avançar.
        - A imagem correta será revelada após a sua escolha.
        """
    )

    st.subheader("Referências")
    reference_examples = _build_reference_examples()
    for label, label_name in CLASS_LABELS.items():
        sample = reference_examples.get(label)
        if sample is not None:
            st.image(str(sample), caption=label_name, width=200)

    st.subheader("Pasta de saída")
    st.code(str(CLASSIFIED_DIR / "{classe}"), language="text")

    st.caption("Formato final compatível com o Teachable Machine: uma pasta por classe sem anel de referência, mesmo que a tela do jogo mostre os anéis de orientação.")

pool = st.session_state.manual_pool
clean_pool = st.session_state.manual_clean_pool
index = st.session_state.manual_index

if st.session_state.get("show_status", False):
    st.metric("Pontuação atual", f"{st.session_state.manual_score}/{st.session_state.manual_total}")
    st.caption("Status da rodada em andamento.")

if st.session_state.get("game_finished", False):
    st.success("🎉 Partida encerrada! Você concluiu a sessão atual.")
    st.metric("Pontuação final", f"{st.session_state.manual_score}/{st.session_state.manual_total}")
    st.info(f"As imagens avaliadas foram salvas em {CLASSIFIED_DIR} seguindo o padrão do Teachable Machine.")
    if st.button("Reiniciar partida"):
        reset_game()
        st.rerun()
elif index >= len(pool):
    st.success("🎉 Jogo concluído! Você avaliou todas as imagens disponíveis.")
    st.metric("Pontuação", f"{st.session_state.manual_score}/{st.session_state.manual_total}")
    st.info(f"As imagens avaliadas foram salvas em {CLASSIFIED_DIR} seguindo o padrão do Teachable Machine.")
    if st.button("Reiniciar rodada"):
        reset_game()
        st.rerun()
else:
    current_image = pool[index]
    current_clean_image = clean_pool[index]
    correct_label = _infer_expected_label(current_image)

    st.subheader(f"Imagem {index + 1} de {len(pool)}")
    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        st.image(str(current_image), width=700)

    with col_right:
        st.markdown("### Escolha a classificação")
        options = {label: label_name for label, label_name in CLASS_LABELS.items()}

        with st.form(key=f"classify_form_{index}", clear_on_submit=False):
            chosen = st.radio(
                "Qual a classificação desta estrutura?",
                list(options.keys()),
                format_func=lambda value: options[value],
                horizontal=True,
                label_visibility="collapsed",
                key=f"manual_choice_{index}",
            )
            submitted = st.form_submit_button("Confirmar escolha")

        if submitted and not st.session_state.get("manual_answered", False):
            st.session_state.manual_total += 1
            st.session_state.manual_answered = True
            if chosen == correct_label:
                st.session_state.manual_score += 1
                st.success("✅ Você acertou!")
            else:
                st.warning(f"⚠️ A resposta correta era: {CLASS_LABELS[correct_label]}")

            explanation = EXPLANATIONS[correct_label]
            st.info(f"Resposta correta: **{CLASS_LABELS[correct_label]}**")
            st.write(explanation)

            _save_classified_image(current_image, correct_label, clean_source=current_clean_image)

        if st.session_state.get("manual_answered", False):
            next_button = st.button("Próxima imagem", key=f"next_image_{index}")
            if next_button:
                st.session_state.manual_index += 1
                st.session_state.manual_answered = False
                st.session_state.show_status = False
                st.rerun()

    st.write("### Dica")
    st.write("Compare a organização geral com a estrutura ideal. Quanto menos ordenado e mais deslocado o padrão, mais instável ele tende a ser.")
