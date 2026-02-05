def parse_bool(value):
    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        v = value.lower().strip()

        if v in ["sim", "yes", "true", "verdadeiro"]:
            return True

        if v in ["não", "nao", "no", "false", "falso"]:
            return False

    return None


def parse_int(value):
    if value is None:
        return None

    if isinstance(value, int):
        return value

    if isinstance(value, str):
        v = value.lower().strip()

        if v in ["não informado", "nao informado", "não sei", "nao sei", "desconhecido"]:
            return None

        digits = "".join(c for c in v if c.isdigit())
        if digits:
            return int(digits)

    return None


def normalize_value(campo: str, valor):
    # booleanos diretos
    if campo in [
        "empresa_operante",
        "atua_monitoramento",
        "resistencia_reuniao",
    ]:
        return parse_bool(valor)

    # semântico → booleano
    if campo == "uso_para_clientes":
        if isinstance(valor, str):
            v = valor.lower()
            if "cliente" in v:
                return True
            if "próprio" in v or "proprio" in v:
                return False
        return None

    # numérico
    if campo == "quantidade_clientes":
        return parse_int(valor)

    return valor
