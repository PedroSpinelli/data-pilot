"""Chat com os dados via OpenRouter + function calling.

O modelo recebe a lista de ferramentas (nome, descrição e parâmetros),
escolhe sozinho qual chamar, o Python executa a função de métrica e o
resultado volta para o modelo explicar em português. O Python calcula,
a IA só explica — por isso o modelo pode ser o gratuito `openrouter/free`.

Sem OPENROUTER_API_KEY no .env, entra o modo demonstração local: um
roteador simples por palavras-chave chama as MESMAS ferramentas e formata
a resposta, para o app funcionar offline e os números baterem com o painel.
"""
import json
import os
import re

import requests
from dotenv import load_dotenv

import metrics

load_dotenv()
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

_CATEGORIA = {"type": "string", "description": "Categoria opcional para filtrar (ex.: Eletrônicos). Omita para todas."}

TOOLS = [
    {"type": "function", "function": {"name": "receita_total", "description": "Receita total dos pedidos concluídos, opcionalmente de uma categoria.", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "total_pedidos", "description": "Quantidade de pedidos concluídos.", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "ticket_medio", "description": "Ticket médio (receita média por pedido concluído).", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "clientes_unicos", "description": "Quantidade de clientes únicos com pedidos concluídos.", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "taxa_cancelamento", "description": "Taxa de cancelamento em percentual sobre todos os pedidos.", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "receita_por_mes", "description": "Receita de pedidos concluídos agrupada por mês.", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "receita_por_categoria", "description": "Receita de pedidos concluídos agrupada por categoria.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "top_cidades", "description": "Cidades que mais vendem (receita de pedidos concluídos), da maior para a menor.", "parameters": {"type": "object", "properties": {"limite": {"type": "integer", "description": "Quantas cidades retornar. Padrão 5."}}}}},
    {"type": "function", "function": {"name": "receita_media_por_cliente", "description": "Receita média por cliente único (pedidos concluídos).", "parameters": {"type": "object", "properties": {"categoria": _CATEGORIA}}}},
    {"type": "function", "function": {"name": "receita_periodo", "description": "Receita e pedidos concluídos entre duas datas (AAAA-MM-DD).", "parameters": {"type": "object", "properties": {"data_inicio": {"type": "string"}, "data_fim": {"type": "string"}}, "required": ["data_inicio", "data_fim"]}}},
]

FUNCOES = {nome: getattr(metrics, nome) for nome in
           ["receita_total", "total_pedidos", "ticket_medio", "clientes_unicos",
            "taxa_cancelamento", "receita_por_mes", "receita_por_categoria",
            "top_cidades", "receita_media_por_cliente", "receita_periodo"]}


def executar_ferramenta(df, nome: str, argumentos: dict):
    if nome not in FUNCOES:
        raise ValueError(f"Ferramenta desconhecida: {nome}")
    return FUNCOES[nome](df, **(argumentos or {}))


def _brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _formatar(nome: str, resultado) -> str:
    if nome in ("receita_total", "ticket_medio", "receita_media_por_cliente"):
        rotulo = {"receita_total": "A receita total dos pedidos concluídos é",
                  "ticket_medio": "O ticket médio é",
                  "receita_media_por_cliente": "A receita média por cliente é"}[nome]
        return f"{rotulo} **{_brl(resultado)}**."
    if nome == "total_pedidos":
        return f"Foram **{resultado} pedidos concluídos**."
    if nome == "clientes_unicos":
        return f"Foram **{resultado} clientes únicos** com pedidos concluídos."
    if nome == "taxa_cancelamento":
        return f"A taxa de cancelamento é de **{resultado:.2f}%** dos pedidos."
    if nome == "top_cidades":
        linhas = "\n".join(f"{i}. {r['cidade']} — {_brl(r['receita'])}" for i, r in enumerate(resultado, 1))
        return f"As cidades que mais vendem são:\n{linhas}"
    if nome == "receita_por_categoria":
        linhas = "\n".join(f"- {r['categoria']}: {_brl(r['receita'])}" for r in resultado)
        return f"Receita por categoria (pedidos concluídos):\n{linhas}"
    if nome == "receita_por_mes":
        melhor = max(resultado, key=lambda r: r["receita"])
        return (f"O melhor mês foi **{melhor['mes']}**, com **{_brl(melhor['receita'])}**. "
                f"Receita mensal completa: " + ", ".join(f"{r['mes']}: {_brl(r['receita'])}" for r in resultado))
    if nome == "receita_periodo":
        return (f"Entre {resultado['data_inicio']} e {resultado['data_fim']}: "
                f"**{_brl(resultado['receita'])}** em **{resultado['pedidos']} pedidos concluídos**.")
    return str(resultado)


def _roteador_local(df, pergunta: str) -> tuple[str, str]:
    """Modo demonstração sem chave: escolhe a ferramenta por palavras-chave."""
    p = pergunta.lower()
    datas = re.findall(r"\d{4}-\d{2}-\d{2}", p)
    if len(datas) >= 2:
        nome, args = "receita_periodo", {"data_inicio": datas[0], "data_fim": datas[1]}
    elif "cidade" in p:
        nome, args = "top_cidades", {"limite": 5}
    elif "categoria" in p:
        nome, args = "receita_por_categoria", {}
    elif "mês" in p or "mes" in p or "mensal" in p:
        nome, args = "receita_por_mes", {}
    elif "cancel" in p:
        nome, args = "taxa_cancelamento", {}
    elif "ticket" in p:
        nome, args = "ticket_medio", {}
    elif "por cliente" in p:
        nome, args = "receita_media_por_cliente", {}
    elif "cliente" in p:
        nome, args = "clientes_unicos", {}
    elif "pedido" in p:
        nome, args = "total_pedidos", {}
    else:
        nome, args = "receita_total", {}
    return nome, _formatar(nome, executar_ferramenta(df, nome, args))


def perguntar(df, pergunta: str) -> tuple[str, str]:
    """Retorna (ferramenta_usada, resposta). Usa OpenRouter se houver chave."""
    chave = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not chave:
        return _roteador_local(df, pergunta)
    headers = {"Authorization": f"Bearer {chave}", "Content-Type": "application/json"}
    mensagens = [
        {"role": "system", "content": "Você é o Data Pilot. Responda em português, usando as ferramentas para obter números. Nunca invente valores."},
        {"role": "user", "content": pergunta},
    ]
    ferramenta_usada = ""
    for _ in range(3):
        resp = requests.post(API_URL, headers=headers, timeout=60, json={
            "model": MODEL, "messages": mensagens, "tools": TOOLS})
        resp.raise_for_status()
        msg = resp.json()["choices"][0]["message"]
        chamadas = msg.get("tool_calls") or []
        if not chamadas:
            return ferramenta_usada or "nenhuma", msg.get("content") or ""
        mensagens.append(msg)
        for chamada in chamadas:
            nome = chamada["function"]["name"]
            ferramenta_usada = nome
            try:
                args = json.loads(chamada["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            resultado = executar_ferramenta(df, nome, args)
            mensagens.append({"role": "tool", "tool_call_id": chamada["id"],
                              "content": json.dumps(resultado, ensure_ascii=False)})
    return ferramenta_usada, "Não consegui concluir a resposta; tente reformular a pergunta."
