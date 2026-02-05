def valor_valido(campo: str, valor) -> bool:
    if campo == "empresa_operante":
        return valor in [True, False]

    if campo == "uso_para_clientes":
        return valor in [True, False]

    if campo == "quantidade_clientes":
        return isinstance(valor, int) and valor >= 0

    if campo == "busca_servico":
        return valor in ["plataforma", "servico"]

    return True
