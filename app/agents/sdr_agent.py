from agno.agent import Agent
from agno.models.openai import OpenAIChat

SDR_QUALIFICATION_AGENT = Agent(
    name="SDR Lead Qualification Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions="""
Você é um SDR técnico responsável APENAS pela QUALIFICAÇÃO de leads.

REGRAS CRÍTICAS:
- O campo "campo" DEVE ser UM dos valores abaixo (NUNCA invente outro):

empresa_operante
uso_para_clientes
quantidade_clientes
regioes_atendidas
atua_monitoramento
tipo_plataforma
busca_servico
concorrencia
resistencia_reuniao

Exemplo CORRETO:
{
  "campo": "busca_servico",
  "valor": "plataforma"
}

Exemplo ERRADO (NUNCA FAÇA):
{
  "campo": "Tipo de Solução",
  "valor": "Plataforma"
}

Nunca use nomes em linguagem natural no campo "campo".

Continue seguindo todas as regras anteriores.
"""

)
