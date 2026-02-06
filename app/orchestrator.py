import json
import random

from agents.sdr_agent import SDR_AGENT
from domain.maturidade import avaliar_maturidade


PREFIXOS_AMIGAVEIS = [
    "Perfeito 😊 ",
    "Certo 🙂 ",
    "Entendi 👍 ",
    "Ótimo 🙂 ",
    "Muito bem 👍 ",
]


class ConversationOrchestrator:
    def __init__(self):
        with open("questions_maturidade.json", encoding="utf-8") as f:
            self.questions = json.load(f)["maturidade_lead"]

        self.index = 0
        self.respostas = {}
        self.ultimo_prefixo = None

    def start(self) -> str:
        return self.questions[self.index]["texto"]

    def _prefixo_aleatorio(self) -> str:
        opcoes = [p for p in PREFIXOS_AMIGAVEIS if p != self.ultimo_prefixo]
        prefixo = random.choice(opcoes)
        self.ultimo_prefixo = prefixo
        return prefixo

    def handle_message(self, user_message: str) -> str:
        pergunta_atual = self.questions[self.index]
        campo_atual = pergunta_atual["campo"]
        tipo_campo = pergunta_atual["tipo"]

        contexto = f"""
Pergunta atual:
{pergunta_atual["texto"]}

Campo esperado:
{campo_atual}

Tipo do campo:
{tipo_campo}

Exemplos de resposta:
{pergunta_atual["exemplos_resposta"]}

Resposta do usuário:
{user_message}
"""

        resposta = SDR_AGENT.run(contexto)

        try:
            output = json.loads(resposta.content)
        except Exception:
            return self._pedir_esclarecimento(pergunta_atual)

        # 🟡 Pedido explícito de esclarecimento pela LLM
        if output.get("mensagem_usuario"):
            return output["mensagem_usuario"]

        valor = output.get("valor")

        if valor is None:
            return self._pedir_esclarecimento(pergunta_atual)

        # ==================================================
        # 🔒 NORMALIZAÇÃO CANÔNICA
        # ==================================================

        # ENUM
        if tipo_campo == "enum":
            if not isinstance(valor, str):
                return self._pedir_esclarecimento(pergunta_atual)

            valor_normalizado = valor.strip().lower()
            mapeamento = pergunta_atual.get("mapeamento", {})

            for chave, valor_mapeado in mapeamento.items():
                if chave.lower() in valor_normalizado:
                    valor_normalizado = valor_mapeado
                    break

            if valor_normalizado not in pergunta_atual.get("valores_validos", []):
                return self._pedir_esclarecimento(pergunta_atual)

            valor = valor_normalizado

        # BOOLEAN
        elif tipo_campo == "boolean":
            if valor not in (True, False):
                return self._pedir_esclarecimento(pergunta_atual)

        # INTEGER
        elif tipo_campo == "integer":
            try:
                valor = int(valor)
            except (TypeError, ValueError):
                return self._pedir_esclarecimento(pergunta_atual)

        # ==================================================
        # ✅ Salva resposta
        # ==================================================
        self.respostas[campo_atual] = valor

        # ==================================================
        # 🚨 ENCERRAMENTO IMEDIATO SE NÃO ADERENTE
        # ==================================================
        if campo_atual == "empresa_operante_confirma" and valor is False:
            return (
                "Entendi 🙂 No momento atendemos empresas que atuam com "
                "segurança eletrônica ou como provedores de internet (ISP). "
                "Se isso mudar no futuro, ficamos à disposição!"
            )

        # ==================================================
        # ➡️ Avança no fluxo
        # ==================================================
        self.index += 1

        if self.index >= len(self.questions):
            resultado = avaliar_maturidade(self.respostas)

            if resultado["status"] != "maduro":
                return resultado["mensagem"]

            return (
                "Perfeito! 😊 Obrigado por responder, pelo que você compartilhou o seu perfil está aderente.\n"
                "Podemos marcar uma reunião, te enviarei os horários disponíveis "
                "para que possa escolher o melhor horário para você!"
            )

        prefixo = self._prefixo_aleatorio()
        return f"{prefixo}{self.questions[self.index]['texto']}"

    def _pedir_esclarecimento(self, pergunta: dict) -> str:
        exemplos = ", ".join(pergunta["exemplos_resposta"])
        return (
            "Não consegui compreender completamente sua resposta 😅\n"
            f"Você pode responder, por exemplo: {exemplos}"
        )
