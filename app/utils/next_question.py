def decidir_proxima_pergunta(state):
    if state.empresa_operante is None:
        return "A empresa já está em operação hoje?"

    if state.uso_para_clientes is None:
        return "A solução é para atender clientes finais ou uso próprio?"

    if state.quantidade_clientes is None:
        return "Hoje vocês atendem mais ou menos quantos clientes?"

    if state.busca_servico is None:
        return "Você busca uma plataforma para operar ou alguém para prestar o serviço?"

    return None
