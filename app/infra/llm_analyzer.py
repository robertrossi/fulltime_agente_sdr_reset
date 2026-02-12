import json


def analisar_contexto_llm(lead) -> dict:
    """
    Recebe um Lead e retorna:
    - score_llm (0 a 10)
    - urgencia (baixa/media/alta)
    - oportunidade
    - risco
    - resumo_hunter
    """

    contexto = lead.to_dict()

    prompt = f"""
Você é um analista comercial B2B especialista em qualificação de leads para tecnologia
nos setores de segurança eletrônica, rastreamento e ISP.

Analise o seguinte lead:

{json.dumps(contexto, indent=2, ensure_ascii=False)}

Considere especialmente:
- Estrutura atual da operação
- Porte da base de clientes
- Se já possui operação ativa
- Objetivo estratégico (plataforma vs serviço)
- Dor principal relatada
- Sinais de urgência ou intenção clara

Responda STRICTAMENTE em JSON com o seguinte formato:

{{
  "score_llm": número inteiro de 0 a 10,
  "urgencia": "baixa" | "media" | "alta",
  "oportunidade": "descrição curta e objetiva",
  "risco": "descrição curta e objetiva",
  "resumo_hunter": "resumo executivo em até 5 linhas focado no que o vendedor precisa saber"
}}

Critérios de avaliação:

Score alto (8-10):
- Operação ativa
- Base relevante de clientes
- Dor clara ou limitação concreta
- Intenção de estruturar plataforma
- Sinal de urgência

Score médio (5-7):
- Estrutura parcial
- Dor genérica ou pouco específica
- Interesse exploratório

Score baixo (0-4):
- Operação incipiente
- Pouca clareza de necessidade
- Curiosidade sem intenção real

Se não houver dor clara relatada, reduza o score.
Se houver dor concreta e impacto financeiro/operacional, aumente o score.
Se houver urgência implícita na fala, classifique como "alta".

Seja estratégico, objetivo e comercial.
"""

    try:
        from agents.sdr_agent import SDR_AGENT

        resposta = SDR_AGENT.run(prompt)

        output = json.loads(resposta.content)

        # Garantia mínima de estrutura segura
        return {
            "score_llm": int(output.get("score_llm", 5)),
            "urgencia": output.get("urgencia", "media"),
            "oportunidade": output.get("oportunidade", ""),
            "risco": output.get("risco", ""),
            "resumo_hunter": output.get(
                "resumo_hunter",
                "Lead com informações básicas. Avaliar em conversa."
            )
        }

    except Exception:
        # Fallback seguro caso LLM falhe
        return {
            "score_llm": 5,
            "urgencia": "media",
            "oportunidade": "Potencial de evolução estrutural.",
            "risco": "Dados insuficientes para análise profunda.",
            "resumo_hunter": (
                "Lead com informações básicas. "
                "Necessário aprofundar dor, maturidade e intenção em reunião."
            )
        }
