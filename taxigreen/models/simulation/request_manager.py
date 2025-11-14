"""
TaxiGreen - Gestor de Pedidos
Responsável por geração e processamento de pedidos
"""

import random
from datetime import datetime
from typing import Tuple

from models.request import RequestState


class RequestManager:
    """
    Gestor de geração e processamento de pedidos.
    
    Responsabilidades:
    - Gerar pedidos com padrões realistas
    - Calcular probabilidades baseadas em contexto
    - Processar fila de pedidos pendentes
    """
    
    def __init__(self, graph, state, config):
        self.graph = graph
        self.state = state
        self.config = config
        self.nodes_dict = graph.nodes
    
    def generate_new_requests(self):
        """Gera novos pedidos se configurado."""
        if not self.config['auto_generate_requests']:
            return
        
        num_requests = self._calculate_requests_for_step()
        
        for _ in range(num_requests):
            request = self._create_random_request()
            self.state.requests[request.id] = request
            self.state.total_requests += 1
    
    def _calculate_requests_for_step(self) -> int:
        """Calcula número de pedidos para este step."""
        rate_per_min = self.config['requests_per_hour'] / 60
        
        if self.state.is_rush_hour():
            rate_per_min *= self.config['rush_hour_multiplier']
        
        probability = rate_per_min * self.config['time_step']
        return 1 if random.random() < probability else 0
    
    def _create_random_request(self) -> RequestState:
        """Cria pedido aleatório com padrões realistas."""
        origem, destino = self._select_locations()
        prioridade = self._determine_priority()
        
        return RequestState(
            id=f"R{self.state.total_requests + 1:04d}",
            origem=origem,
            destino=destino,
            passageiros=random.randint(1, 3),
            timestamp=datetime.now(),
            prioridade=prioridade,
            preferencia_ambiental=random.random() < 0.30,
            status='pending'
        )
    
    def _select_locations(self) -> Tuple[int, int]:
        """Seleciona origem e destino aleatórios."""
        return random.sample(list(self.nodes_dict.keys()), 2)
    
    def _determine_priority(self) -> str:
        """Determina prioridade baseada em hora do dia."""
        is_rush = self.state.is_rush_hour()
        urgent_prob = 0.08 if is_rush else 0.05
        premium_prob = 0.15 if is_rush else 0.10
        
        rand = random.random()
        if rand < urgent_prob:
            return 'urgent'
        elif rand < urgent_prob + premium_prob:
            return 'premium'
        return 'normal'
    
    def increment_waiting_times(self, time_step: float):
        """Incrementa tempo de espera dos pedidos pendentes."""
        for request in self.state.get_pending_requests():
            request.tempo_espera += time_step
    
    def process_pending_requests(self, fleet_manager, route_executor, log_func):
        """Processa pedidos pendentes e aloca veículos."""
        pending = self.state.get_pending_requests()
        available = self.state.get_available_vehicles()
        
        if not pending:
            return
        
        log_func(f"\nProcessing {len(pending)} requests | "
                f"{len(available)} vehicles available")
        
        for request in pending:
            if not available:
                self._reject_request(request, "No vehicles", log_func)
                continue
            
            vehicle, plan = fleet_manager.find_best_vehicle(request, available)
            
            if not vehicle:
                self._reject_request(request, "No suitable vehicle", log_func)
                continue
            
            route_executor.assign_and_execute(request, vehicle, plan, log_func)
            available.remove(vehicle)
    
    def _reject_request(self, request, reason, log_func):
        """Rejeita pedido."""
        log_func(f"  ✗ {request.id} REJECTED - {reason}")
        request.status = 'rejected'
        self.state.rejected_requests += 1
