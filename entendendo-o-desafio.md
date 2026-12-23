# DIO — Data Pilot — Entendendo o Desafio

Painel de vendas em Python que também conversa: pergunta em português, agente
de IA responde com as métricas que o código calculou. Regra: o Python
calcula, a IA só explica.

## O que criar
- Painel: receita total, pedidos, ticket médio, receita por mês, filtro por categoria.
- Conversa com os dados: modelo escolhe sozinho qual função chamar.

## Como fazer
1. Preparar dado com pandas: ler sales.csv, converter datas, padronizar status,
   remover duplicados, criar coluna de receita; salvar limpo com `;` e vírgula
   decimal, ler do mesmo jeito.
2. Métricas: uma função por pergunta, pedidos concluídos — receita, pedidos,
   ticket médio, clientes únicos, taxa de cancelamento.
3. Painel Streamlit (cards + filtro) e gráfico receita mensal Plotly;
   rodar com `streamlit run`.
4. Chat OpenRouter: conta, `.env` a partir do `.env.example`, modelo
   gratuito `openrouter/free`.
5. Ferramentas: descrever cada função (nome, descrição, parâmetros), passar
   a lista ao modelo e executar a que ele pedir pelo nome.

## Melhorias (escolher uma ou todas)
- Métrica nova (receita média por cliente) ✔ feita
- Gráfico novo (top 5 cidades) ✔ feito
- Intenção nova com parâmetro (período de datas) ✔ feita
- Portfólio: README e prints ✔ feito

## Entregar
Repositório público no GitHub do aluno + link na DIO. README explica o que
faz, origem dos dados, instalação/.env/rodar, ferramentas e melhoria.
Prints do painel e da conversa.

Checklist: `.env` no `.gitignore` (só `.env.example` versionado); números do
chat batem com painel; arquivos citados no README existem; link do
repositório (não de arquivo); repositório público na conta do aluno; nome
legível, minúsculas, sem acento.
