class Request:
    def __init__(self, id, origem, destino, passageiros, horario_pretendido, prioridade, pref_ambiental):
        self.id = id
        self.origem = origem
        self.destino = destino
        self.passageiros = passageiros
        self.horario_pretendido = horario_pretendido
        self.prioridade = prioridade
        self.pref_ambiental = pref_ambiental
        
        # Estado (valores iniciais)
        self.status = 'pending'
        self.assigned_vehicle = None
        self.tempo_chegada = None  # quando foi completado
        # self.tempo_espera = None  # tempo real que esperou