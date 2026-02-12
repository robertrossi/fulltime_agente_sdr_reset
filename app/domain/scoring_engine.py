from domain.lead_entity import Lead

MIN_CLIENTES = 10


def calcular_score_estrutural(lead: Lead) -> dict:

    score = 0
    bloqueios = []
    observacoes = []

   
    # ICP (bloqueante)
   

    if lead.atua_segmento is False:
        bloqueios.append("fora_icp")
        return _resultado(score, bloqueios, observacoes)


    # Uso comercial (bloqueante)
    

    if lead.uso_para_clientes is False:
        bloqueios.append("uso_interno")
        return _resultado(score, bloqueios, observacoes)

    score += 2  # ICP válido + modelo B2B

    
    # Objetivo estratégico
  

    if lead.objetivo == "plataforma":
        score += 2
    else:
        observacoes.append("modelo_servico")

    
    # Setor válido
   

    if lead.setor not in ("monitoramento", "rastreamento", "isp"):
        observacoes.append("setor_indefinido")
        return _resultado(score, bloqueios, observacoes)

    score += 1

   
    # Operação ativa
 

    if lead.cenario_real:
        score += 2
    else:
        observacoes.append("fase_inicial")

  
    # Porte (clientes)
  

    if lead.quantidade_clientes is not None:

        if lead.quantidade_clientes >= 30:
            score += 2

        elif lead.quantidade_clientes >= MIN_CLIENTES:
            score += 1

        else:
            observacoes.append("porte_baixo")

    else:
        observacoes.append("clientes_nao_informado")

   
    # Regras específicas por setor


    if lead.setor == "rastreamento":

        if lead.quantidade_veiculos is not None:

            if lead.quantidade_veiculos >= 20:
                score += 2

            elif lead.quantidade_veiculos >= 10:
                score += 1

            else:
                observacoes.append("frota_pequena")

        else:
            observacoes.append("veiculos_nao_informado")

    if lead.setor == "isp":

        if lead.possui_servidor:
            score += 2
        else:
            observacoes.append("infra_limitada")

   
    # Plataforma atual / Concorrência
  

    if lead.tipo_plataforma:

        if lead.tipo_plataforma == "avaliando":
            observacoes.append("avaliando_plataforma")

        elif lead.tipo_plataforma in (
            "plataforma_propria",
            "plataforma_terceiro"
        ):
            score += 2
            observacoes.append("usa_concorrente")

  
    # Dor estrutural 
  

    if lead.dor_principal:

        texto = lead.dor_principal.lower()

        palavras_fortes = [
            "perda",
            "perdendo",
            "problema",
            "limitação",
            "erro",
            "lento",
            "insatisfeito",
            "dificuldade",
            "cancelamento",
            "prejuizo",
            "prejuízo"
        ]

        if any(p in texto for p in palavras_fortes):
            score += 2
            observacoes.append("dor_forte")

        else:
            score += 1
            observacoes.append("dor_generica")

    else:
        observacoes.append("sem_dor_clara")

    return _resultado(score, bloqueios, observacoes)



# Helper interno padronizado


def _resultado(score, bloqueios, observacoes):
    return {
        "score": score,
        "bloqueios": bloqueios,
        "observacoes": observacoes
    }
