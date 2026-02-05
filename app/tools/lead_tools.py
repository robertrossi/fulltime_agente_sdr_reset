from agno.tools import tool

@tool
def extrair_campo(pergunta_id: str, resposta: str) -> dict:
    """
    Extrai e normaliza a resposta do lead.
    """
    return {
        "campo": pergunta_id,
        "valor": resposta,
        "confianca": "media"
    }
