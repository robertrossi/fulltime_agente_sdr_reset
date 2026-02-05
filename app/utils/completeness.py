from utils.required_fields import REQUIRED_FIELDS


def estado_completo(state) -> bool:
    for field in REQUIRED_FIELDS:
        if getattr(state, field) is None:
            return False
    return True
