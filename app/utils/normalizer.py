FIELD_MAP = {
    "tipo de solução": "busca_servico",
    "solução": "busca_servico",
    "tipo_solucao": "busca_servico",
    "plataforma ou serviço": "busca_servico"
}


def normalize_field(field: str) -> str:
    key = field.lower().strip()
    return FIELD_MAP.get(key, field)
