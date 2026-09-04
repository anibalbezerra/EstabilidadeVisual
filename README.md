# EstabilidadeVisual

Gerador de imagens de estruturas cristalinas para classificação visual de estabilidade.

## Modo 1: gerar dataset limpo para Teachable Machine

```bash
cd C:/Users/aniba/Documents/EstabilidadeVisual_cursoMateriaisML_2026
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

## Como rodar o jogo localmente

### 1) Preparar o ambiente

No diretório do projeto:

```bash
cd C:/Users/aniba/Documents/EstabilidadeVisual_cursoMateriaisML_2026
```

Se o ambiente virtual ainda não estiver ativo:

```bash
. .venv/Scripts/activate
```

Ou, se preferir criar um ambiente novo com `uv`:

```bash
uv sync
```

### 2) Gerar o dataset web pronto para o jogo

```bash
uv run python tools/prepare_web_dataset.py --source-root dataset/web_dataset_large/train --output-root web_game --number-of-images 80 --seed 42
```

Isso gera as imagens e os dados em:

```text
web_game/
  assets/images/
  js/data.js
  questions.json
```

### 3) Abrir o jogo no navegador

A forma mais simples é servir a pasta localmente:

```bash
cd C:/Users/aniba/Documents/EstabilidadeVisual_cursoMateriaisML_2026
python -m http.server 8000
```

Depois abra no navegador:

```text
http://localhost:8000/web_game/index.html
```

### 4) Alternativa rápida para testes locais

Se quiser apenas abrir a página estática sem servidor, também é possível abrir o arquivo diretamente em um navegador, mas a versão recomendada é via `http.server` porque evita problemas de carregamento de assets e caminhos relativos.

## Modo 2: aplicativo interativo em Streamlit

Para rodar o minigame de classificação manual:

```bash
cd C:/Users/aniba/Documents/EstabilidadeVisual_cursoMateriaisML_2026
uv run python -m streamlit run streamlit_app.py
```

> Se o Windows bloquear o executável `streamlit.exe`, use a forma com `python -m streamlit`; ela ignora o launcher bloqueado e inicia o app normalmente.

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
