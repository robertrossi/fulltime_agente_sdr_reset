def classificar_maturidade(
    score_estrutural: int,
    bloqueios: list,
    score_llm: int | None = None,
    lead=None  
) -> dict:


    if bloqueios:
        return {
            "status": "desqualificado",
            "score_final": 0,
            "mensagem": (
                "Pelo cenário informado, não estamos no momento ideal para avançar."
            )
        }



    if lead:

        # Sem operação real e base mínima
        if lead.cenario_real is False and (
            lead.quantidade_clientes is None
            or lead.quantidade_clientes < 5
        ):
            return {
                "status": "desqualificado",
                "score_final": 1,
                "mensagem": (
                    "Ainda não há estrutura suficiente para avançarmos neste momento."
                )
            }

        # Objetivo apenas contratar serviço
        if lead.objetivo == "servico":
            return {
                "status": "nutricao",
                "score_final": 3,
                "mensagem": (
                    "Entendemos o momento atual. Podemos manter contato para uma evolução futura."
                )
            }

 

    if score_llm is not None:
        score_final = score_estrutural * 0.6 + score_llm * 0.4
    else:
        score_final = score_estrutural



    if score_final >= 8:
        status = "maduro"
        mensagem = (
            "Excelente 🚀 Seu perfil demonstra maturidade e estrutura para avançarmos."
        )

    elif score_final >= 5:
        status = "qualificado"
        mensagem = (
            "Seu perfil é interessante e possui potencial de evolução."
        )

    else:
        status = "nutricao"
        mensagem = (
            "Talvez ainda seja cedo para avançarmos neste momento."
        )

    return {
        "status": status,
        "score_final": round(score_final, 2),
        "mensagem": mensagem
    }
