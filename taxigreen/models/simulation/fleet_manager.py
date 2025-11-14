"""
TaxiGreen - Gestor de Frota
Responsável por gestão de veículos e manutenção
"""

from typing import List, Tuple, Optional

from models.vehicle import VehicleState
from models.graph_search import find_best_vehicle_for_request, a_star
from config import *


class FleetManager:
    """
    Gestor de frota e manutenção de veículos.
    
    Responsabilidades:
    - Inicializar frota
    - Encontrar melhor veículo para pedido
    - Gerir recarga/abastecimento
    """
    
    def __init__(self, graph, state):
        self.graph = graph
        self.state = state
        self.nodes_dict = graph.nodes
    
    def initialize_fleet(self, vehicles_data: List[dict], log_func):
        """Inicializa frota de veículos."""
        log_func(f"\nInitializing fleet: {len(vehicles_data)} vehicles")
        log_func("-" * 60)
        
        for data in vehicles_data:
            vehicle = VehicleState(
                id=data['id'],
                tipo=data['type'],
                node_atual=self.graph.closest_node_to_coords(data['lat'], data['lon']),
                lat=data['lat'],
                lon=data['lon'],
                autonomia=data.get('battery', 100.0) if data['type'] == 'EV' else 100.0,
                capacidade=data.get('capacity', 4),
                estado='idle'
            )
            self.state.vehicles[vehicle.id] = vehicle
            log_func(f"  ✓ {vehicle.id} ({vehicle.tipo}) - Node {vehicle.node_atual}")
        
        log_func("-" * 60)
    
    def find_best_vehicle(self, request, available_vehicles) -> Tuple[Optional[VehicleState], Optional[dict]]:
        """Encontra melhor veículo para pedido."""
        return find_best_vehicle_for_request(
            available_vehicles,
            request,
            self.graph,
            self.state.condicao_trafego
        )
    
    def check_maintenance(self, route_executor, log_func):
        """Verifica necessidade de manutenção."""
        for vehicle in self.state.vehicles.values():
            if vehicle.estado == 'idle' and vehicle.precisa_recarga():
                self._send_to_service(vehicle, route_executor, log_func)
    
    def _send_to_service(self, vehicle, route_executor, log_func):
        """Envia veículo para manutenção."""
        station = self._find_nearest_station(vehicle)
        
        if not station:
            log_func(f" {vehicle.id} - No station found!")
            return
        
        log_func(f" {vehicle.id} → Service (Node {station})")
        
        route = a_star(self.graph, vehicle.node_atual, station, 
                      vehicle.tipo, vehicle.autonomia)
        
        if route:
            route_executor.execute_route(vehicle, route, is_empty=True)
            self._perform_service(vehicle)
            log_func(f"  ✓ {vehicle.id} serviced - Battery: {vehicle.autonomia:.0f}%")
    
    def _find_nearest_station(self, vehicle) -> Optional[int]:
        """Encontra estação mais próxima."""
        closest = None
        min_dist = float('inf')
        
        for node_id, node_data in self.nodes_dict.items():
            is_suitable = (vehicle.tipo == 'EV' and node_data.get('charger')) or \
                         (vehicle.tipo == 'ICE' and node_data.get('fuel'))
            
            if is_suitable:
                dist = self.graph.heuristic_euclidean(vehicle.node_atual, node_id)
                if dist < min_dist:
                    min_dist = dist
                    closest = node_id
        
        return closest
    
    def _perform_service(self, vehicle):
        """Executa serviço no veículo."""
        service_time = RECHARGE_TIME if vehicle.tipo == 'EV' else REFUEL_TIME
        vehicle.estado = 'a_carregar' if vehicle.tipo == 'EV' else 'a_abastecer'
        vehicle.tempo_operacao += service_time
        self.state.tempo_atual += service_time
        vehicle.autonomia = MAX_BATTERY
        vehicle.estado = 'idle'

