def campo_esperado(state):
    if state.empresa_operante is None:
        return "empresa_operante"
    if state.uso_para_clientes is None:
        return "uso_para_clientes"
    if state.quantidade_clientes is None:
        return "quantidade_clientes"
    if state.busca_servico is None:
        return "busca_servico"
    return None
