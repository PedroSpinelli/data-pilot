# 🧭 Data Pilot — Painel de Vendas que Também Conversa

Desafio de Projeto DIO (Santander — Dados com Python e IA): um painel de
vendas em Python que também conversa. Você pergunta em português e um agente
de IA responde com as métricas que o código calculou.

**A regra que segura tudo: o Python calcula, a IA só explica.** Por isso o
modelo pode ser gratuito e não inventa número.

## O que faz

Dois menus no Streamlit:

- **📊 Painel** — cards de receita total, pedidos concluídos, ticket médio,
  receita média por cliente, clientes únicos e taxa de cancelamento;
  filtro por categoria; gráfico de receita por mês, receita por categoria e
  top 5 cidades (Plotly).
- **💬 Conversa com os dados** — chat em português ligado ao OpenRouter
  (modelo gratuito `openrouter/free`) com **function calling**: o modelo
  escolhe sozinho qual ferramenta de métrica chamar, o Python executa e o
  modelo explica o resultado.

## De onde vêm os dados

`data/sales.csv` é uma base **sintética e realista** de vendas de uma loja
(1.225 linhas, gerada por `generate_data.py` com semente fixa), com a mesma
estrutura esperada pelo desafio: `pedido_id, data, cliente_id, cidade,
categoria, produto, quantidade, preco_unitario, status`. Ela inclui
sujeiras propositais (status com caixa/espaços variados e 25 linhas
duplicadas) para a etapa de limpeza fazer sentido. Para usar a planilha do
Expert, basta substituir `data/sales.csv` por ela e rodar o preprocessamento.

## Como rodar

```bash
pip install -r requirements.txt
python generate_data.py   # opcional: regenera a base sintética
python preprocess.py      # limpa e salva data/sales_clean.csv (; e vírgula decimal)
cp .env.example .env      # coloque sua chave do OpenRouter
streamlit run app.py
```

> Rode com `streamlit run`, e não como um script Python comum.

Sem `OPENROUTER_API_KEY` no `.env`, o chat entra em **modo demonstração
local**: um roteador por palavras-chave chama as mesmas ferramentas, então o
app funciona offline e os números batem com o painel. O `.env` está no
`.gitignore`; só o `.env.example` é versionado.

## Ferramentas que o modelo pode chamar

| Ferramenta | O que responde |
|---|---|
| `receita_total` | Receita dos pedidos concluídos (filtro opcional por categoria) |
| `total_pedidos` | Quantidade de pedidos concluídos |
| `ticket_medio` | Receita média por pedido concluído |
| `clientes_unicos` | Clientes únicos com pedidos concluídos |
| `taxa_cancelamento` | % de pedidos cancelados |
| `receita_por_mes` | Receita agrupada por mês |
| `receita_por_categoria` | Receita agrupada por categoria |
| `top_cidades` | Cidades que mais vendem ⭐ melhoria |
| `receita_media_por_cliente` | Receita média por cliente ⭐ melhoria |
| `receita_periodo` | Receita/pedidos entre duas datas ⭐ melhoria |

Todas as métricas são calculadas **somente sobre pedidos concluídos**
(exceto a taxa de cancelamento). Cada ferramenta é descrita ao modelo com
nome, descrição e parâmetros em `llm.py`; a descrição é o que guia a
escolha do modelo.

## Melhorias escolhidas

1. **Gráfico novo** — top 5 cidades que mais vendem (painel + ferramenta).
2. **Métrica nova** — receita média por cliente (card + ferramenta).
3. **Intenção nova com parâmetro** — `receita_periodo(data_inicio, data_fim)`,
   ex.: “Receita entre 2025-06-01 e 2025-06-30?”.

## Prints

![Painel](prints/painel.png)
![Conversa com os dados](prints/conversa.png)

## Estrutura

```
app.py            # Streamlit: painel + chat
llm.py            # OpenRouter + ferramentas (function calling)
metrics.py        # uma função por pergunta de negócio
preprocess.py     # limpeza com pandas → data/sales_clean.csv
generate_data.py  # gera a base sintética data/sales.csv
data/             # sales.csv (cru) e sales_clean.csv (limpo, ; e , decimal)
prints/           # prints do painel e da conversa
tests/            # pytest: limpeza, métricas, ferramentas e chat
.env.example      # modelo de configuração (sem chave real)
```

## Testes

```bash
python -m pytest tests -q
```
