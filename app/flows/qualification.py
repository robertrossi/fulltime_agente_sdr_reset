MIN_CLIENTES = 10


def avaliar_respostas(respostas: dict) -> dict:
    # uso próprio → desqualificado
    if respostas.get("uso_para_clientes") is False:
        return {"status": "desqualificado"}

    qtd = respostas.get("quantidade_clientes")

    # quantidade conhecida e abaixo do mínimo → nutrição
    if qtd is not None and qtd < MIN_CLIENTES:
        return {"status": "nutricao"}

    # busca serviço terceirizado → desqualificado
    if respostas.get("busca_servico") == "servico":
        return {"status": "desqualificado"}

    # caso padrão
    return {"status": "qualificado"}
