"""
TaxiGreen - Executor de Rotas
Responsável por executar movimentos e atribuições
"""

from typing import List
from config import CO2_ICE


class RouteExecutor:
    """
    Executor de rotas e movimentos.
    
    Responsabilidades:
    - Atribuir pedidos a veículos
    - Executar segmentos de rota
    - Atualizar estado de veículos
    """
    
    def __init__(self, graph, state):
        self.graph = graph
        self.state = state
        self.nodes_dict = graph.nodes
    
    def assign_and_execute(self, request, vehicle, plan, log_func):
        """Atribui pedido e executa plano completo."""
        self._log_assignment(request, vehicle, plan, log_func)
        
        # Atribuir
        request.status = 'assigned'
        request.veiculo_atribuido = vehicle.id
        request.custo_estimado = plan['total_cost']
        request.tempo_viagem = plan['total_time']
        
        vehicle.estado = 'em_rota'
        vehicle.pedido_atribuido = request.id
        vehicle.destino = request.origem
        
        # Ir até pickup
        self.execute_route(vehicle, plan['to_pickup'], is_empty=True)
        
        # Pickup
        vehicle.estado = 'com_passageiro'
        vehicle.passageiros_atuais = request.passageiros
        request.status = 'in_progress'
        
        # Ir até destino
        self.execute_route(vehicle, plan['to_dest'], is_empty=False)
        
        # Completar
        self._complete_request(request, vehicle, log_func)
    
    def _log_assignment(self, request, vehicle, plan, log_func):
        """Regista atribuição."""
        log_func(f"  ✓ {request.id} → {vehicle.id}")
        log_func(f"    Route: {vehicle.node_atual} → {request.origem} → {request.destino}")
        log_func(f"    Cost: €{plan['total_cost']:.2f} | Time: {plan['total_time']:.1f}min")
    
    def execute_route(self, vehicle, route_result, is_empty: bool):
        """Executa segmento de rota."""
        vehicle.autonomia = route_result.battery_after
        vehicle.km_percorridos += route_result.distance
        vehicle.tempo_operacao += route_result.time
        vehicle.custo_total += route_result.cost
        
        if is_empty:
            vehicle.km_vazios += route_result.distance
        
        if vehicle.tipo == 'ICE':
            vehicle.co2_emitido += route_result.distance * CO2_ICE
        
        self._update_position(vehicle, route_result.path)
        self.state.tempo_atual += route_result.time
    
    def _update_position(self, vehicle, path: List[int]):
        """Atualiza posição do veículo."""
        if path:
            last_node = path[-1]
            vehicle.node_atual = last_node
            node_data = self.nodes_dict.get(last_node, {})
            vehicle.lat = node_data.get('lat', vehicle.lat)
            vehicle.lon = node_data.get('lon', vehicle.lon)
    
    def _complete_request(self, request, vehicle, log_func):
        """Completa pedido."""
        request.status = 'completed'
        request.tempo_viagem = self.state.tempo_atual - request.tempo_espera
        
        vehicle.estado = 'idle'
        vehicle.passageiros_atuais = 0
        vehicle.pedido_atribuido = None
        vehicle.destino = None
        vehicle.pedidos_completados += 1
        
        self.state.completed_requests += 1
        log_func(f"  {request.id} COMPLETED")
