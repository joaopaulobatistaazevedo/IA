import random
from core.graph_search import a_star
from simulation.event_manager import EventManager
from config.config import (
    MAX_BATTERY, 
    STATION_FAILURE_PROBABILITY,
    STATION_REPAIR_TIME,
    STATION_CHECK_INTERVAL
)

class MaintenanceManager:
    """Gerencia manutenção de veículos e falhas em estações"""
    
    def __init__(self, graph, nodes_dict, state, log_fn):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.log = log_fn
        
        # Tracking de falhas nas estações
        self.station_failures = {}  # {node_id: time_to_repair}
        self.last_failure_check = 0.0
        self.total_failures = 0
        self.total_repairs = 0
        
        # Inicializar todas as estações como operacionais
        self._initialize_stations()
        self.event_manager = EventManager(self.graph, self.nodes, self.state, self.log)
    
    def _initialize_stations(self):
        """Inicializa todas as estações como operacionais"""
        for node_id, node_data in self.nodes.items():
            if node_data.get('charger') or node_data.get('fuel'):
                self.graph.set_station_operational(node_id, True)
                self.log(f"Station {node_data.get('name', node_id)} initialized as operational")
    
    def check(self):
        """Verifica manutenção de veículos e estado das estações"""
        # Verificar falhas em estações periodicamente
        if self.state.tempo_atual - self.last_failure_check >= STATION_CHECK_INTERVAL:
            self._check_station_failures()
            self.last_failure_check = self.state.tempo_atual
        
        # Reparar estações que já completaram tempo de reparo
        self._repair_stations()
        
        # Verificar veículos que precisam de manutenção
        for v in self.state.vehicles.values():
            if v.estado == 'idle' and v.precisa_recarga():
                self._send_to_station(v)
    
    def _check_station_failures(self):
        """Simula falhas aleatórias em estações operacionais"""
        chargers = self.graph.get_all_stations('charger')
        fuel_stations = self.graph.get_all_stations('fuel')
        all_stations = chargers + fuel_stations
        
        for node_id in all_stations:
            # Apenas estações operacionais podem falhar
            if not self.graph.is_station_operational(node_id):
                continue
            
            # Simular falha com probabilidade configurada
            if random.random() < STATION_FAILURE_PROBABILITY:
                repair_time = self.state.tempo_atual + STATION_REPAIR_TIME
                self.station_failures[node_id] = repair_time
                self.graph.set_station_operational(node_id, False)
                self.total_failures += 1
                
                station_name = self.nodes[node_id].get('name', f'Node {node_id}')
                station_type = 'CHARGER' if self.nodes[node_id].get('charger') else 'FUEL'
                self.log(f"[FAILURE] {station_type} at {station_name} - repair in {STATION_REPAIR_TIME:.0f} minutes")
    
    def _repair_stations(self):
        """Repara estações que completaram tempo de reparo"""
        current_time = self.state.tempo_atual
        repaired = []
        
        for node_id, repair_time in self.station_failures.items():
            if current_time >= repair_time:
                self.graph.set_station_operational(node_id, True)
                repaired.append(node_id)
                self.total_repairs += 1
                
                station_name = self.nodes[node_id].get('name', f'Node {node_id}')
                station_type = 'CHARGER' if self.nodes[node_id].get('charger') else 'FUEL'
                self.log(f"[REPAIRED] {station_type} at {station_name} is now operational")
        
        # Remover estações reparadas do tracking
        for node_id in repaired:
            del self.station_failures[node_id]
    
    def _send_to_station(self, vehicle):
        """Envia veículo para estação mais próxima que esteja operacional"""
        station = self._nearest_operational_station(vehicle)
        
        if not station:
            # Nenhuma estação operacional disponível
            station_type = 'charging station' if vehicle.tipo == 'EV' else 'fuel station'
            self.log(f"[WARNING] {vehicle.id} needs {station_type} but NO OPERATIONAL STATION available!")
            return
        
        route = a_star(
            self.graph, vehicle.node_atual, station,
            vehicle.tipo, vehicle.autonomia
        )
        
        if route:
            vehicle.estado = "service"
            vehicle.autonomia = MAX_BATTERY
            vehicle.estado = 'idle'
            station_name = self.nodes[station].get('name', f'Node {station}')
            self.log(f"[SERVICE] {vehicle.id} serviced at {station_name}")
        else:
            self.log(f"[ERROR] {vehicle.id} could not reach station")
    
    def _nearest_operational_station(self, vehicle):
        """Encontra a estação operacional mais próxima para o veículo"""
        best = None
        best_dist = 999999
        
        for nid, n in self.nodes.items():
            # Verificar se é o tipo de estação correto
            is_correct_type = (vehicle.tipo == 'EV' and n.get('charger')) or \
                             (vehicle.tipo == 'ICE' and n.get('fuel'))
            
            if not is_correct_type:
                continue
            
            # Verificar se está operacional
            if not self.graph.is_station_operational(nid):
                continue
            
            # Calcular distância
            d = self.graph.heuristic_euclidean(vehicle.node_atual, nid)
            if d < best_dist:
                best_dist = d
                best = nid
        
        return best
    
    def get_failure_stats(self) -> dict:
        """Retorna estatísticas sobre falhas em estações"""
        return {
            'total_failures': self.total_failures,
            'total_repairs': self.total_repairs,
            'current_failures': len(self.station_failures),
            'failed_stations': [
                {
                    'node_id': nid,
                    'name': self.nodes[nid].get('name', f'Node {nid}'),
                    'repair_at': repair_time,
                    'time_remaining': max(0, repair_time - self.state.tempo_atual)
                }
                for nid, repair_time in self.station_failures.items()
            ]
        }