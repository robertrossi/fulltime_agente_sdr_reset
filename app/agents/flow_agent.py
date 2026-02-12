import json
import random
import re
import unicodedata
import os

from domain.lead_entity import Lead
from domain.scoring_engine import calcular_score_estrutural
from domain.maturity_engine import classificar_maturidade
from infra.local_db import LocalDB
from infra.llm_analyzer import analisar_contexto_llm
from agents.sdr_agent import SDR_AGENT


PREFIXOS = [
    "Perfeito 😊 ",
    "Certo ",
    "Entendi! ",
    "Ótimo ",
    "Muito bem 👍 ",
]


class LeadFlowAgent:

    def __init__(self, questions_path=None):

        if questions_path is None:
            project_root = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )
            questions_path = os.path.join(
                project_root,
                "questions_maturidade.json"
            )

        with open(questions_path, encoding="utf-8") as f:
            self.questions = json.load(f)["maturidade_lead"]

        self.db = LocalDB()
        self.session_id = self.db.create_session()

        self.index = 0
        self.contexto = {
            "setor": None,
            "prioridade": None
        }

        self._ultimo_prefixo = None
        self._finalizado = False

        print(f"[FLOW] sessão iniciada: {self.session_id}")

 
    # START
 

    def start(self):
        return self.questions[self.index]["texto"]

    
    # PROCESS MESSAGE
   

    def process(self, user_message: str):

        if self._finalizado:
            return "Sessão já finalizada."

        # Correção detectada
        if self._detectar_correcao(user_message):
            return self._corrigir_resposta(user_message)

        pergunta = self.questions[self.index]

        valor = self._interpretar(pergunta, user_message)

        if valor is None:
            return self._esclarecer(pergunta)

        self._salvar(pergunta, valor, user_message)
        self._aplicar_efeito(pergunta, valor)

        self.index += 1
        self._pular_irrelevantes()

        if self.index >= len(self.questions):
            return self._finalizar()

        return self._resposta_com_prefixo(
            self.questions[self.index]["texto"]
        )

    
    # DETECTAR CORREÇÃO
    

    def _detectar_correcao(self, mensagem: str):

        termos = [
            "na verdade",
            "respondi errado",
            "desculpa respondi errado",
            "errei",
            "me confundi",
            "corrigindo",
            "era pra ser",
            "era para ser"
        ]

        mensagem = mensagem.lower()
        return any(t in mensagem for t in termos)

   
    # CORRIGIR ÚLTIMA PERGUNTA RESPONDIDA
    

    def _corrigir_resposta(self, mensagem: str):

        if self.index == 0:
            return "Pode confirmar melhor o que deseja corrigir? 😊"

        # voltar para a última pergunta respondida
        self.index -= 1

        pergunta_corrigida = self.questions[self.index]

        valor = self._interpretar(pergunta_corrigida, mensagem)

        if valor is None:
            # se não conseguiu interpretar, não trava
            return (
                "Pode me dizer exatamente qual seria a resposta correta? 😊\n\n"
                f"Pergunta: {pergunta_corrigida['texto']}"
            )

        # atualizar banco
        self._salvar(pergunta_corrigida, valor, mensagem)

        # reaplicar efeitos (ex: trilha por setor)
        self._aplicar_efeito(pergunta_corrigida, valor)

        # avançar novamente
        self.index += 1

        # recalcular possíveis perguntas irrelevantes
        self._pular_irrelevantes()

        if self.index >= len(self.questions):
            return self._finalizar()

        return self._resposta_com_prefixo(
            self.questions[self.index]["texto"]
        )

   
    # INTERPRETAÇÃO HÍBRIDA
   

    def _interpretar(self, pergunta, user_message):

        valor = self._interpretar_deterministico(pergunta, user_message)

        if valor is not None:
            return valor

        try:
            print("[FLOW] fallback LLM interpretador acionado")

            contexto = f"""
Pergunta atual: {pergunta['texto']}
Campo: {pergunta['campo']}
Tipo: {pergunta['tipo']}
Resposta: {user_message}
"""

            resposta = SDR_AGENT.run(contexto)
            output = json.loads(resposta.content)

            return output.get("valor")

        except Exception:
            return None

   
    # FINALIZAÇÃO
    

    def _finalizar(self):

        self._finalizado = True

        respostas = self.db.get_session(self.session_id)
        lead = Lead(respostas)

        score_data = calcular_score_estrutural(lead)
        llm_data = analisar_contexto_llm(lead)

        resultado = classificar_maturidade(
            score_estrutural=score_data["score"],
            bloqueios=score_data["bloqueios"],
            score_llm=llm_data["score_llm"],
            lead=lead
        )

        self.db.save_answer(
            session_id=self.session_id,
            field="resultado_final",
            value={
                "status": resultado["status"],
                "mensagem": resultado["mensagem"],
                "resumo_hunter": llm_data["resumo_hunter"]
            }
        )

        return (
            "Obrigado por responder a todas as perguntas!\n\n"
            f"{resultado['mensagem']}\n\n"
            + (
                "Podemos seguir para o agendamento?"
                if resultado["status"] == "maduro"
                else "Se esse cenário mudar, ficamos à disposição."
            )
        )

  
    # HELPERS
    

    def _salvar(self, pergunta, valor, raw):
        self.db.save_answer(
            session_id=self.session_id,
            field=pergunta["campo"],
            value={"value": valor, "raw": raw}
        )

    def _aplicar_efeito(self, pergunta, valor):

        efeito = pergunta.get("efeito_fluxo")

        if efeito == "define_trilha":
            self.contexto["setor"] = valor

        if efeito == "define_prioridade":
            self.contexto["prioridade"] = (
                "comercial" if valor else "interno"
            )

    def _pular_irrelevantes(self):

        while self.index < len(self.questions):
            pergunta = self.questions[self.index]
            setores = pergunta.get("aplicavel_para")

            if not setores:
                return

            if self.contexto["setor"] in setores:
                return

            self.index += 1

    def _resposta_com_prefixo(self, texto):
        prefixos = [p for p in PREFIXOS if p != self._ultimo_prefixo]
        prefixo = random.choice(prefixos)
        self._ultimo_prefixo = prefixo
        return prefixo + texto

  
    # ESCLARECIMENTO
  

    def _esclarecer(self, pergunta):

        tipo = pergunta.get("tipo")

        if tipo == "boolean":
            return "Pode confirmar melhor sua resposta? 😊"

        if tipo == "integer":
            return "Você pode informar aproximadamente um número? 😊"

        if tipo == "text":
            return "Pode me explicar um pouco melhor? 😊"

        return "Não consegui entender. Pode reformular de forma mais direta? 😊"

  
    # PARSER
   

    def _interpretar_deterministico(self, pergunta, resposta_raw):

        texto = self._normalizar(resposta_raw)
        tipo = pergunta["tipo"]

        if tipo == "boolean":
            return self._interpretar_boolean(texto)

        if tipo == "integer":
            return self._interpretar_integer(texto)

        if tipo == "enum":
            return self._interpretar_enum(pergunta, texto)

        if tipo == "text":
            return resposta_raw.strip()

        return None

    def _normalizar(self, texto):
        texto = texto.lower().strip()
        texto = unicodedata.normalize("NFKD", texto)
        texto = "".join(
            c for c in texto if not unicodedata.combining(c)
        )
        return texto

    def _interpretar_boolean(self, texto):

        SIM_TERMS = ["sim", "tem", "temos", "atuamos"]
        NAO_TERMS = ["nao", "não", "interno"]

        if any(t in texto for t in SIM_TERMS):
            return True

        if any(t in texto for t in NAO_TERMS):
            return False

        return None

    def _interpretar_integer(self, texto):

        numeros = re.findall(r"\d+", texto)
        if numeros:
            return int(numeros[0])

        return None

    def _interpretar_enum(self, pergunta, texto):

        valores = pergunta.get("valores_validos", [])

        for valor in valores:
            if valor in texto:
                return valor

        return None
