import json

from agents.sdr_agent import SDR_QUALIFICATION_AGENT
from schemas.lead_qualification import QualificationSignal
from utils.normalizer import normalize_field
from utils.value_parser import normalize_value
from utils.aggregator import apply_signal
from utils.next_question import decidir_proxima_pergunta
from flows.qualification import avaliar_respostas
from schemas.lead_stage import LeadStage
from utils.completeness import estado_completo
from utils.expected_field import campo_esperado
from utils.semantic_validator import valor_valido


class ConversationOrchestrator:
    def __init__(self):
        self.state = None
        self.last_question = None  # pergunta atual

    def start(self):
        from schemas.lead_state import LeadState
        self.state = LeadState()
        self.last_question = decidir_proxima_pergunta(self.state)
        return self.last_question

    def _fallback(self):
        campo = campo_esperado(self.state)

        if campo == "empresa_operante":
            ajuda = "poderia responder apenas sim ou não?"
        elif campo == "uso_para_clientes":
            ajuda = "poderia responder clientes finais ou uso próprio?"
        elif campo == "quantidade_clientes":
            ajuda = "poderia informar um número aproximado, por exemplo: 10, 4 ou 50?"
        elif campo == "busca_servico":
            ajuda = "você busca uma plataforma ou alguém para prestar o serviço?"
        else:
            ajuda = "poderia responder de forma mais clara?"

        return (
            "Não entendi sua resposta 😅\n"
            f"Você poderia ser mais claro — {ajuda}\n\n"
            f"{self.last_question}"
        )

    def handle_message(self, user_message: str):
        prompt = f"""
Pergunta feita ao lead:
{self.last_question}

Resposta do lead:
{user_message}

Extraia apenas o VALOR correspondente.
"""

        response = SDR_QUALIFICATION_AGENT.run(prompt)

        # 🔒 1. JSON válido
        try:
            raw = json.loads(response.content)
        except Exception:
            return self._fallback()

        # 🔒 2. Campo esperado PELO ESTADO
        expected = campo_esperado(self.state)

        raw_field = normalize_field(raw.get("campo"))

        # ❗ guardrail MAIS IMPORTANTE
        if raw_field != expected:
            return self._fallback()

        # 🔒 3. Normaliza valor
        value = normalize_value(expected, raw.get("valor"))

        if value is None:
            return self._fallback()

        # 🔒 4. Validação semântica
        if not valor_valido(expected, value):
            return self._fallback()

        # 🔒 5. Aplica sinal
        signal = QualificationSignal(
            campo=expected,
            valor=value,
            observacao=raw.get("observacao"),
        )

        self.state = apply_signal(self.state, signal)

        # 🔒 6. Decide somente se completo
        if estado_completo(self.state):
            decision = avaliar_respostas(self.state.model_dump())

            if decision["status"] == "qualificado":
                self.state.stage = LeadStage.QUALIFICADO
                return "Perfeito, seu perfil é compatível. Vamos seguir com os próximos passos 🙂"

            if decision["status"] == "desqualificado":
                self.state.stage = LeadStage.DESQUALIFICADO
                return "Entendi. Nesse momento a solução pode não ser a ideal pra você."

        # 🔁 próxima pergunta
        next_q = decidir_proxima_pergunta(self.state)

        if next_q is None:
            return "Perfeito, já tenho as informações necessárias 😊"

        self.last_question = next_q
        return next_q
