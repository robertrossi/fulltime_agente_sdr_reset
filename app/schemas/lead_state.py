from pydantic import BaseModel
from typing import Optional
from schemas.lead_stage import LeadStage


class LeadState(BaseModel):
    stage: LeadStage = LeadStage.QUALIFICANDO

    empresa_operante: Optional[bool] = None
    uso_para_clientes: Optional[bool] = None
    quantidade_clientes: Optional[int] = None
    regioes_atendidas: Optional[str] = None
    atua_monitoramento: Optional[bool] = None
    tipo_plataforma: Optional[str] = None
    busca_servico: Optional[str] = None
    concorrencia: Optional[str] = None
    resistencia_reuniao: Optional[bool] = None
