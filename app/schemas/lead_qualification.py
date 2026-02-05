from pydantic import BaseModel, Field
from typing import Optional, Literal, Union


class QualificationSignal(BaseModel):
    """
    Representa UMA resposta estruturada vinda do SDR Agent.

    - `campo`: identificador técnico do atributo coletado
    - `valor`: valor normalizado (bool | int | str | None)
    - `observacao`: contexto adicional ou sinal de alerta
    """

    campo: Literal[
        "empresa_operante",
        "uso_para_clientes",
        "quantidade_clientes",
        "regioes_atendidas",
        "atua_monitoramento",
        "tipo_plataforma",
        "busca_servico",
        "concorrencia",
        "resistencia_reuniao"
    ] = Field(
        ...,
        description="Campo técnico que identifica o dado coletado"
    )

    valor: Optional[Union[str, int, bool]] = Field(
        default=None,
        description="Valor normalizado do campo. Pode ser None quando não informado."
    )

    observacao: Optional[str] = Field(
        default=None,
        description="Observações adicionais ou sinais de alerta detectados"
    )
