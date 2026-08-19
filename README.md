# EstabilidadeVisual

Framework para geração automática de imagens de estruturas cristalinas em estilo educacional para classificação visual de estabilidade.

## Objetivo

Este projeto gera imagens 2D em que cada sítio cristalográfico é representado por:

- um molde ideal discreto em background;
- um anel de tolerância colorido por espécie aceitável;
- um átomo real sobreposto no centro do sítio;
- comparação visual direta de posição, tamanho e espécie.

A ideia é tornar a atividade intuitiva e adequada para sala de aula, sem exigir conhecimento prévio de cristalografia.

## Estrutura

- `material_visual_dataset/config` — paleta e configurações gerais;
- `material_visual_dataset/structures` — espécies, sítios e templates;
- `material_visual_dataset/classification` — regra visual de classificação;
- `material_visual_dataset/rendering` — desenho dos anéis e dos átomos;
- `material_visual_dataset/dataset` — geração e splits do dataset;
- `material_visual_dataset/validation` — debug e gallery;
- `tests` — testes básicos.

## Instalação com uv

```bash
cd /c/Users/aniba/EstabilidadeVisual
uv venv
uv pip install -e .
```

## Uso rápido

```bash
uv run python -m material_visual_dataset.main
```

## Gerar dataset

```python
from material_visual_dataset.dataset.generator import generate_dataset

records = generate_dataset(n=100, seed=123, output_dir="dataset")
print(records[0]["expected_class"])
```

## Observações

- A classificação aqui é uma regra visual didática, não uma modelagem termodinâmica rigorosa.
- O renderer é modular e preparado para extensões com outros templates e estruturas reais no futuro.
