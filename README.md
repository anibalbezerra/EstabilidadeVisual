# EstabilidadeVisual

Gerador de imagens de estruturas cristalinas para classificação visual de estabilidade.

## Modo 1: gerar dataset limpo para Teachable Machine

```bash
cd /c/Users/aniba/EstabilidadeVisual
uv run python -m material_visual_dataset.main
```

Isso cria um dataset pronto para importação em pastas por classe:

```text
dataset/
  teachable_machine/
    train/
      estavel/
      limitrofe/
      instavel/
    validation/
      estavel/
      limitrofe/
      instavel/
```

As imagens exportadas não incluem o anel de referência; elas contêm apenas a estrutura real perturbada, ideal para o Google Teachable Machine aprender a diferença entre classes.

## Modo 2: aplicativo interativo em Streamlit

Para rodar o minigame de classificação manual:

```bash
cd /c/Users/aniba/EstabilidadeVisual
uv run streamlit run streamlit_app.py
```

### Como funciona o jogo

- O aplicativo apresenta uma imagem da estrutura.
- O usuário escolhe uma das opções: Estável, Limitrofe ou Instável.
- Após confirmar, o sistema mostra a resposta correta e uma breve explicação.
- A imagem é salva automaticamente em uma pasta por classe, no formato compatível com o Teachable Machine.

### Regras rápidas

- **Estável**: organização quase ideal, com pequenos deslocamentos.
- **Limitrofe**: desvio visível, mas ainda próximo do padrão esperado.
- **Instável**: desorganização forte, deslocamentos grandes e rompimento da rede.

### Pasta de saída

```text
dataset/
  manual_classification/
    estavel/
    limitrofe/
    instavel/
```

Essa estrutura segue o padrão do Teachable Machine e pode ser usada diretamente em treinamento.

## Importação no Google Teachable Machine

1. Abra o Teachable Machine.
2. Selecione "Image Project".
3. Clique em "Upload" e escolha a pasta `dataset/teachable_machine`.
4. O projeto reconhecerá automaticamente as pastas `train` e `validation`.
5. Use `estavel`, `limitrofe` e `instavel` como rótulos.

## Geração programática

```python
from material_visual_dataset.dataset.generator import generate_teachable_machine_dataset

split = generate_teachable_machine_dataset(
    n=240,
    seed=42,
    output_dir="dataset/teachable_machine",
    validation_fraction=0.2,
)

print(split["train"]["estavel"][0])
```

## Observações

- O dataset de treino e validação é balanceado por classe.
- O gerador original com a galeria didática continua disponível para inspeção visual.
- O aplicativo manual é uma ferramenta de rotulação e revisão pedagógica antes do treinamento final da CNN.
