# Guia de uso do aplicativo de classificação visual

## Objetivo

Este aplicativo foi criado para ajudar na classificação manual de imagens de estruturas cristalinas em três classes:

- Estável
- Limitrofe
- Instável

A ideia é usar o jogo como apoio pedagógico para revisar o padrão visual de cada categoria antes de exportar um conjunto de imagens para treinamento em modelos de visão computacional.

## Como abrir o aplicativo

1. Abra o terminal na pasta do projeto.
2. Execute:

```bash
uv run streamlit run streamlit_app.py
```

3. O navegador abrirá a interface do aplicativo.

## Como funciona o jogo

- O sistema mostra uma imagem de estrutura cristalina.
- Você escolhe uma das opções:
  - Estável
  - Limitrofe
  - Instável
- Depois de confirmar, o sistema revela a resposta correta e uma explicação curta.
- A imagem é salva automaticamente na pasta do projeto em estrutura compatível com o Teachable Machine.

## Regras rápidas

- **Estável**: padrão muito próximo do ideal, com pequenos deslocamentos.
- **Limitrofe**: presença de desvio visível, mas ainda próximo da estabilidade.
- **Instável**: deslocamentos fortes, raio muito diferente ou organização claramente quebrada.

## Pasta de saída

As imagens classificadas são salvas em:

```text
dataset/manual_classification/
  estavel/
  limitrofe/
  instavel/
```

Essa estrutura é compatível com o Google Teachable Machine, sem anéis de referência, pronta para treinamento.

## Dicas de uso

- Use o painel lateral para consultar os exemplos rápidos.
- Foque na organização geral da imagem, não em uma única partícula isolada.
- Tente classificar pela aparência global da rede.
- Depois de algumas imagens, a distinção entre limítrofe e instável fica mais clara.

## Observação

O aplicativo foi pensado como ferramenta de apoio didático e de rotulagem manual. Ele não substitui a análise física detalhada, mas funciona muito bem como base para treinamento inicial de modelos visuais.
