MIN_CLIENTES = 10


def _parse_int(value):
    """
    Converte valor para int de forma defensiva.
    Retorna None se não for possível converter.
    """
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def avaliar_maturidade(respostas: dict) -> dict:
    """
    Avaliação FINAL da maturidade do lead.

    ⚠️ IMPORTANTE:
    - Esta função DEVE ser chamada somente após TODAS as perguntas do fluxo
      de maturidade terem sido respondidas.
    - Nenhuma decisão de maturidade acontece antes disso.
    - A PRIMEIRA regra que desqualificar o lead define o motivo final.
    """

    # ==================================================
    # 1️⃣ Empresa NÃO atua nos segmentos atendidos
    # ==================================================
    atua_segmento = respostas.get("empresa_operante_confirma")

    if atua_segmento is False:
        return {
            "status": "desqualificado",
            "motivo": "perfil_fora_icp",
            "mensagem": (
                "Entendi 😊 Atualmente nossa solução é voltada para empresas "
                "que atuam com segurança eletrônica ou como provedores de internet (ISP). "
                "Para outros perfis, ela pode não ser a opção ideal no momento."
            ),
        }

    # ==================================================
    # 2️⃣ Uso apenas interno
    # ==================================================
    uso_clientes = respostas.get("uso_para_clientes")

    if uso_clientes is False:
        return {
            "status": "desqualificado",
            "motivo": "uso_interno",
            "mensagem": (
                "Obrigado por compartilhar 😊 No momento, nossa solução é mais indicada "
                "para empresas que oferecem serviços diretamente a seus clientes."
            ),
        }

    # ==================================================
    # 3️⃣ Busca apenas prestação de serviço
    # ==================================================
    objetivo = respostas.get("busca_servico")

    if objetivo == "servico":
        return {
            "status": "desqualificado",
            "motivo": "servico_terceirizado",
            "mensagem": (
                "Entendi 😊 Hoje nossa solução é focada em plataforma, "
                "e pode não atender bem um modelo exclusivamente de prestação de serviço."
            ),
        }

    # ==================================================
    # 4️⃣ Porte abaixo do mínimo → nutrição
    # ==================================================
    qtd = _parse_int(respostas.get("quantidade_clientes"))

    if qtd is not None and qtd < MIN_CLIENTES:
        return {
            "status": "nutricao",
            "motivo": "porte_baixo",
            "mensagem": (
                "Legal conhecer seu cenário 😊 Pelo porte atual da operação, "
                "acreditamos que faz mais sentido compartilhar alguns materiais "
                "e retomar essa conversa mais à frente."
            ),
        }

    # ==================================================
    # 5️⃣ Lead MADURO
    # ==================================================
    return {
        "status": "maduro",
        "motivo": "qualificado",
        "mensagem": (
            "Perfeito! 🚀 Pelo que você compartilhou, seu perfil está pronto "
            "para avançarmos para uma conversa mais aprofundada. "
            "Vamos te apresentar os próximos passos para seguirmos!"
        ),
    }
