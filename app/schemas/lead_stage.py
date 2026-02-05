from enum import Enum


class LeadStage(str, Enum):
    QUALIFICANDO = "qualificando"
    NUTRICAO = "nutricao"
    QUALIFICADO = "qualificado"
    DESQUALIFICADO = "desqualificado"
