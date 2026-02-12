class Lead:

    def __init__(self, respostas: dict):
        self._respostas = respostas or {}


    # MÉTODO INTERNO


    def _get(self, campo: str):
        dado = self._respostas.get(campo)

        if isinstance(dado, dict):
            return dado.get("value")

        return dado

  
    # ICP
  

    @property
    def atua_segmento(self) -> bool | None:
        return self._get("empresa_operante_confirma")

    @property
    def uso_para_clientes(self) -> bool | None:
        return self._get("uso_para_clientes")

  
    # ESTRATÉGIA / OBJETIVO
   

    @property
    def objetivo(self) -> str | None:
        return self._get("busca_servico")

    @property
    def tipo_plataforma(self) -> str | None:
        return self._get("plataforma_atual")

    @property
    def dor_principal(self) -> str | None:
        return self._get("dor_principal")

 
    # SETOR
 

    @property
    def setor(self) -> str | None:
        return self._get("setor_principal")

    @property
    def tipo_portaria(self) -> str | None:
        return self._get("tipo_portaria")

    @property
    def eh_instalador(self) -> bool | None:
        return self._get("eh_instalador")

   
    # PORTE
   

    @property
    def quantidade_clientes(self) -> int | None:
        return self._parse_int(self._get("quantidade_clientes"))

    @property
    def quantidade_veiculos(self) -> int | None:
        return self._parse_int(self._get("quantidade_veiculos"))


    # INFRA


    @property
    def possui_servidor(self) -> bool | None:
        return self._get("possui_servidor")

    @property
    def possui_cameras(self) -> bool | None:
        return self._get("possui_cameras")

    @property
    def atua_video_telemetria(self) -> bool | None:
        return self._get("atua_video_telemetria")

    @property
    def atua_gestao_frota(self) -> bool | None:
        return self._get("atua_gestao_frota")

    @property
    def cenario_real(self) -> bool | None:
        return self._get("atua_monitoramento")

 
    # HELPERS
   

    def _parse_int(self, value):
        try:
            return int(value)
        except (TypeError, ValueError):
            return None


    # DEBUG / EXPORT
 

    def to_dict(self) -> dict:
        return {
            "atua_segmento": self.atua_segmento,
            "uso_para_clientes": self.uso_para_clientes,
            "setor": self.setor,
            "tipo_portaria": self.tipo_portaria,
            "eh_instalador": self.eh_instalador,
            "clientes": self.quantidade_clientes,
            "veiculos": self.quantidade_veiculos,
            "tipo_plataforma": self.tipo_plataforma,
            "objetivo": self.objetivo,
            "dor_principal": self.dor_principal,
            "possui_servidor": self.possui_servidor,
            "possui_cameras": self.possui_cameras,
            "atua_video_telemetria": self.atua_video_telemetria,
            "atua_gestao_frota": self.atua_gestao_frota,
            "cenario_real": self.cenario_real,
        }

    def __repr__(self):
        return (
            f"<Lead setor={self.setor} "
            f"clientes={self.quantidade_clientes} "
            f"plataforma={self.tipo_plataforma} "
            f"dor={self.dor_principal}>"
        )
