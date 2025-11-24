import random
from datetime import datetime
from taxigreen.domain.request import RequestState

class RequestGenerator:

    def __init__(self, config, state, nodes_dict):
        self.config = config
        self.state = state
        self.nodes = nodes_dict

    def generate_random_request(self):
        origem, destino = random.sample(list(self.nodes.keys()), 2)
        prioridade = self._determine_priority()

        # Definir tempo máximo de espera baseado em perfil do cliente
        if prioridade == 'urgent':
            tempo_max = random.uniform(5.0, 10.0)  # urgentes não esperam muito
        elif prioridade == 'premium':
            tempo_max = random.uniform(8.0, 15.0)  # premium aceita esperar um pouco mais
        else:
            tempo_max = random.uniform(10.0, 20.0)  # normal aceita esperar mais

        return RequestState(
            id=f"R{self.state.total_requests + 1:04d}",
            origem=origem,
            destino=destino,
            passageiros=random.randint(1, 3),
            timestamp=datetime.now(),
            prioridade=prioridade,
            preferencia_ambiental=random.random() < 0.30,
            tempo_max_espera=tempo_max,  # ← NOVO
            status='pending'
        )

    def calculate_requests_for_step(self):
        req_min = self.config['requests_per_hour'] / 60
        if self.state.is_rush_hour():
            req_min *= self.config['rush_hour_multiplier']

        p = req_min * self.config['time_step']
        return 1 if random.random() < p else 0

    def _determine_priority(self):
        is_rush = self.state.is_rush_hour()
        urgent = 0.08 if is_rush else 0.05
        premium = 0.15 if is_rush else 0.10
        r = random.random()

        if r < urgent:
            return "urgent"
        elif r < urgent + premium:
            return "premium"
        return "normal"
