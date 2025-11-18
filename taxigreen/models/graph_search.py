"""
TaxiGreen - Algoritmos de Procura Melhorados
Implementações completas e otimizadas
"""

from heapq import heappush, heappop
from collections import deque
from typing import List, Tuple, Optional, Dict
import math

from config import *
from models.vehicle import VehicleState
from models.request import RequestState


class SearchResult:
    """Resultado de uma procura de caminho"""
    def __init__(self, path: List[int], cost: float, battery_after: float, time: float):
        self.path = path
        self.cost = cost
        self.battery_after = battery_after
        self.time = time  # tempo em minutos
        self.distance = sum(self._calc_distance_between_nodes(path[i], path[i+1]) 
                           for i in range(len(path)-1)) if len(path) > 1 else 0.0
    
    def _calc_distance_between_nodes(self, n1: int, n2: int) -> float:
        # Simplificado - assumir ~1km entre nós adjacentes
        return 1.0


class Graph:
    """Representação do grafo da cidade"""
    def __init__(self, nodes: dict, edges: list):
        self.nodes = nodes  # {id: {'lat', 'lon', 'name', 'charger', 'fuel'}}
        self.adjacency = {}  # {node_id: {neighbor_id: {'distance', 'traffic'}}}
        
        # Construir adjacências
        for node_id in nodes:
            self.adjacency[node_id] = {}
        
        for edge in edges:
            from_id = edge['from']
            to_id = edge['to']
            distance = edge.get('distance', 1.0)
            traffic = edge.get('traffic', 1.0)
            
            # Grafo não-direcionado
            self.adjacency[from_id][to_id] = {'distance': distance, 'traffic': traffic}
            self.adjacency[to_id][from_id] = {'distance': distance, 'traffic': traffic}
    
    def get_neighbors(self, node_id: int) -> Dict[int, dict]:
        """Retorna vizinhos de um nó"""
        return self.adjacency.get(node_id, {})
    
    def heuristic_euclidean(self, node1: int, node2: int) -> float:
        """Heurística euclidiana entre dois nós"""
        n1 = self.nodes.get(node1)
        n2 = self.nodes.get(node2)
        if not n1 or not n2:
            return 0.0
        
        lat1, lon1 = n1.get('lat'), n1.get('lon')
        lat2, lon2 = n2.get('lat'), n2.get('lon')
        
        if None in (lat1, lon1, lat2, lon2):
            return 0.0
        
        # Conversão aproximada para km
        return math.sqrt((lat1-lat2)**2 + (lon1-lon2)**2) * 111  # 1° ≈ 111km
    
    def has_charger(self, node_id: int) -> bool:
        """Verifica se o nó tem carregador"""
        node = self.nodes.get(node_id, {})
        return node.get('charger', False)
    
    def has_fuel_station(self, node_id: int) -> bool:
        """Verifica se o nó tem posto de combustível"""
        node = self.nodes.get(node_id, {})
        return node.get('fuel', False)
    
    def closest_node_to_coords(self, lat: float, lon: float) -> Optional[int]:
        """Encontra o nó mais próximo de coordenadas"""
        best_node = None
        best_dist = float('inf')
        
        for node_id, node_data in self.nodes.items():
            nlat = node_data.get('lat')
            nlon = node_data.get('lon')
            if nlat is None or nlon is None:
                continue
            
            dist = math.sqrt((lat - nlat)**2 + (lon - nlon)**2)
            if dist < best_dist:
                best_dist = dist
                best_node = node_id
        
        return best_node


# ===== ALGORITMOS DE PROCURA NÃO INFORMADA =====

def bfs(graph: Graph, start: int, goal: int) -> Optional[List[int]]:
    """Breadth-First Search - encontra caminho mais curto em nº de nós"""
    if start == goal:
        return [start]
    
    queue = deque([(start, [start])])
    visited = {start}
    
    while queue:
        current, path = queue.popleft()
        
        for neighbor in graph.get_neighbors(current):
            if neighbor in visited:
                continue
            
            new_path = path + [neighbor]
            
            if neighbor == goal:
                return new_path
            
            visited.add(neighbor)
            queue.append((neighbor, new_path))
    
    return None


def dfs(graph: Graph, start: int, goal: int, max_depth: int = 50) -> Optional[List[int]]:
    """Depth-First Search - com limite de profundidade"""
    if start == goal:
        return [start]
    
    stack = [(start, [start], 0)]
    visited = set()
    
    while stack:
        current, path, depth = stack.pop()
        
        if depth >= max_depth:
            continue
        
        if current in visited:
            continue
        visited.add(current)
        
        for neighbor in graph.get_neighbors(current):
            if neighbor in visited:
                continue
            
            new_path = path + [neighbor]
            
            if neighbor == goal:
                return new_path
            
            stack.append((neighbor, new_path, depth + 1))
    
    return None


def uniform_cost_search(graph: Graph, start: int, goal: int, 
                       vehicle_type: str = 'EV', battery: float = 100.0) -> Optional[SearchResult]:
    """
    Uniform Cost Search (Dijkstra) - considera custo real com bateria
    """
    if start == goal:
        return SearchResult([start], 0.0, battery, 0.0)
    
    # Priority queue: (custo_acumulado, node, bateria, caminho, tempo)
    pq = [(0.0, start, battery, [start], 0.0)]
    visited = set()
    
    while pq:
        cost, current, bat, path, time = heappop(pq)
        
        state_key = (current, round(bat, 1))
        if state_key in visited:
            continue
        visited.add(state_key)
        
        if current == goal:
            return SearchResult(path, cost, bat, time)
        
        for neighbor, edge_data in graph.get_neighbors(current).items():
            distance = edge_data['distance']
            traffic = edge_data['traffic']
            
            # Calcular consumo e custo
            if vehicle_type == 'EV':
                consumption = distance * CONSUMPTION_PER_KM_EV
                new_battery = bat - consumption
                
                # Se bateria insuficiente, verificar se pode recarregar
                if new_battery < 0:
                    if graph.has_charger(current):
                        new_battery = MAX_BATTERY - consumption
                        added_time = RECHARGE_TIME
                        added_cost = 0  # assumir recarga gratuita ou incluída
                    else:
                        continue  # Não pode prosseguir
                else:
                    added_time = 0
                    added_cost = 0
                
                edge_cost = distance * CUSTO_EV_PER_KM
            else:  # ICE
                new_battery = bat  # combustível não muda em UCS simples
                edge_cost = distance * CUSTO_ICE_PER_KM
                added_time = 0
                added_cost = 0
            
            travel_time = (distance / VELOCIDADE_MEDIA) * 60 * traffic  # minutos
            new_cost = cost + edge_cost + added_cost
            new_time = time + travel_time + added_time
            new_path = path + [neighbor]
            
            heappush(pq, (new_cost, neighbor, new_battery, new_path, new_time))
    
    return None


# ===== ALGORITMOS DE PROCURA INFORMADA =====

def a_star(graph: Graph, start: int, goal: int,
           vehicle_type: str = 'EV', battery: float = 100.0,
           minimize_empty_km: bool = False,
           traffic_multiplier: float = 1.0,
           is_raining: bool = False) -> Optional[SearchResult]:  # ← NOVO
    """
    A* - procura informada com heurística admissível
    """
    if start == goal:
        return SearchResult([start], 0.0, battery, 0.0)
    
    def heuristic(node: int, bat: float) -> float:
        """Heurística: distância estimada + penalização de bateria baixa"""
        h_dist = graph.heuristic_euclidean(node, goal)
        
        if vehicle_type == 'EV':
            # Estimar se bateria será suficiente
            km_restantes = h_dist
            bateria_necessaria = km_restantes * CONSUMPTION_PER_KM_EV
            shortage = max(0, bateria_necessaria - bat)
            return h_dist + shortage * PENALIZACAO_BATTERY_SHORTAGE
        else:
            return h_dist
    
    # Priority queue: (f_score, g_score, node, bateria, caminho, tempo)
    start_h = heuristic(start, battery)
    pq = [(start_h, 0.0, start, battery, [start], 0.0)]
    visited = {}  # {(node, bat): g_score}
    
    while pq:
        f_score, g_cost, current, bat, path, time = heappop(pq)
        
        state_key = (current, round(bat, 1))
        
        # Se já visitámos este estado com custo menor, skip
        if state_key in visited and visited[state_key] <= g_cost:
            continue
        visited[state_key] = g_cost
        
        if current == goal:
            return SearchResult(path, g_cost, bat, time)
        
        for neighbor, edge_data in graph.get_neighbors(current).items():
            distance = edge_data['distance']
            traffic = edge_data['traffic']  # tráfego base do edge (1.0-1.3)
            
            # Calcular novo estado
            if vehicle_type == 'EV':
                consumption = distance * CONSUMPTION_PER_KM_EV
                new_battery = bat - consumption
                
                if new_battery < BATTERY_CRITICAL_THRESHOLD:
                    if graph.has_charger(current):
                        new_battery = MAX_BATTERY - consumption
                        recharge_time = RECHARGE_TIME
                    else:
                        continue
                else:
                    recharge_time = 0
                
                edge_cost = distance * CUSTO_EV_PER_KM
            else:
                new_battery = bat
                edge_cost = distance * CUSTO_ICE_PER_KM
                recharge_time = 0
            
            # Penalizar km vazios se pedido
            if minimize_empty_km:
                edge_cost *= PENALIZACAO_KM_VAZIO
            
            travel_time = (distance / VELOCIDADE_MEDIA) * 60 * traffic * traffic_multiplier
            if is_raining:
                from config import RAIN_DELAY_PER_NODE
                travel_time += RAIN_DELAY_PER_NODE  # adicionar atraso por chuva
                
            new_g_cost = g_cost + edge_cost
            new_time = time + travel_time + recharge_time
            new_path = path + [neighbor]
            
            new_state = (neighbor, round(new_battery, 1))
            
            if new_state not in visited or new_g_cost < visited[new_state]:
                h = heuristic(neighbor, new_battery)
                new_f_score = new_g_cost + h
                heappush(pq, (new_f_score, new_g_cost, neighbor, new_battery, new_path, new_time))
    
    return None


def greedy_best_first(graph: Graph, start: int, goal: int) -> Optional[List[int]]:
    """Greedy Best-First Search - apenas heurística"""
    if start == goal:
        return [start]
    
    pq = [(graph.heuristic_euclidean(start, goal), start, [start])]
    visited = set()
    
    while pq:
        _, current, path = heappop(pq)
        
        if current in visited:
            continue
        visited.add(current)
        
        if current == goal:
            return path
        
        for neighbor in graph.get_neighbors(current):
            if neighbor not in visited:
                h = graph.heuristic_euclidean(neighbor, goal)
                new_path = path + [neighbor]
                heappush(pq, (h, neighbor, new_path))
    
    return None


# ===== PROCURA PARA ALOCAÇÃO DE VEÍCULOS =====

def find_best_vehicle_for_request(
    vehicles: List[VehicleState],
    request: RequestState,
    graph: Graph,
    system_state,  # ← NOVO: passar SystemState completo
    algorithm: str = 'a_star'
) -> Tuple[Optional[VehicleState], Optional[dict]]:
    
    search_functions = {
        'a_star': a_star,
        'uniform_cost_search': uniform_cost_search,
        'bfs': bfs,
        'dfs': dfs
    }
    search_func = search_functions.get(algorithm, a_star)
    
    best_vehicle = None
    best_plan = None
    best_score = float('inf')
    

    priority_mult = 1.0 / request.get_priority_score()
    
    # Obter multiplicador de tráfego baseado na hora
    traffic_mult = system_state.get_traffic_multiplier()
    
    for vehicle in vehicles:
        if vehicle.estado not in ['idle', 'em_rota']:
            continue
        
        if vehicle.capacidade < request.passageiros:
            continue
        
        to_pickup = search_func(
            graph,
            vehicle.node_atual,
            request.origem,
            vehicle.tipo,
            vehicle.autonomia,
            minimize_empty_km=True,
            traffic_multiplier=traffic_mult  # ← NOVO
        )
        
        if not to_pickup:
            continue
        
        # ← NOVO: Verificar tempo máximo de espera do cliente
        if to_pickup.time > request.tempo_max_espera:
            continue  # Cliente não vai esperar tanto tempo
        
        to_dest = search_func(
            graph,
            request.origem,
            request.destino,
            vehicle.tipo,
            to_pickup.battery_after,
            minimize_empty_km=False,
            traffic_multiplier=traffic_mult  # ← NOVO
        )
        
        if not to_dest:
            continue
        
        # Calcular score multi-critério
        total_cost = to_pickup.cost + to_dest.cost
        
        # ← CORRIGIDO: Remover multiplicador duplicado de tráfego
        # O tráfego já está aplicado nos edges durante A*/UCS
        total_time = to_pickup.time + to_dest.time  # já inclui tráfego
        
        empty_km = to_pickup.distance
        
        # Preferência ambiental do cliente
        env_score = 0.0
        if request.preferencia_ambiental:
            if vehicle.tipo == 'ICE':
                env_score = 50.0  # Cliente prefere EV, penalizar ICE
            else:  # EV
                env_score = -10.0  # Bonificar por atender preferência
        
        # Score ponderado
        score = (
            PESO_CUSTO * total_cost +
            PESO_TEMPO * total_time +
            PESO_AMBIENTAL * env_score +
            PENALIZACAO_KM_VAZIO * empty_km
        ) / priority_mult
        
        if score < best_score:
            best_score = score
            best_vehicle = vehicle
            best_plan = {
                'to_pickup': to_pickup,
                'to_dest': to_dest,
                'score': score,
                'total_cost': total_cost,
                'total_time': total_time
            }
    
    return best_vehicle, best_plan


# ===== FUNÇÃO AUXILIAR PARA TESTE =====

def test_algorithms():
    """Testa os algoritmos com um grafo simples"""
    # Criar grafo de teste
    nodes = {
        1: {'lat': 0.0, 'lon': 0.0, 'name': 'A', 'charger': False},
        2: {'lat': 1.0, 'lon': 0.0, 'name': 'B', 'charger': True},
        3: {'lat': 1.0, 'lon': 1.0, 'name': 'C', 'charger': False},
        4: {'lat': 0.0, 'lon': 1.0, 'name': 'D', 'charger': False},
    }
    edges = [
        {'from': 1, 'to': 2, 'distance': 1.0, 'traffic': 1.0},
        {'from': 2, 'to': 3, 'distance': 1.0, 'traffic': 1.0},
        {'from': 3, 'to': 4, 'distance': 1.0, 'traffic': 1.0},
        {'from': 4, 'to': 1, 'distance': 1.0, 'traffic': 1.0},
        {'from': 1, 'to': 3, 'distance': 1.4, 'traffic': 1.0},
    ]
    
    graph = Graph(nodes, edges)
    
    print("=== Teste de Algoritmos ===")
    print(f"BFS (1→3): {bfs(graph, 1, 3)}")
    print(f"DFS (1→3): {dfs(graph, 1, 3)}")
    
    ucs_result = uniform_cost_search(graph, 1, 3)
    if ucs_result:
        print(f"UCS (1→3): {ucs_result.path}, custo={ucs_result.cost:.2f}")
    
    astar_result = a_star(graph, 1, 3, battery=50.0)
    if astar_result:
        print(f"A* (1→3): {astar_result.path}, custo={astar_result.cost:.2f}, bat={astar_result.battery_after:.1f}")


if __name__ == '__main__':
    test_algorithms()