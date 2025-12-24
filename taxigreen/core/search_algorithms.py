"""
TaxiGreen - Algoritmos de Procura
Implementa algoritmos informados e não informados
"""

from heapq import heappush, heappop
from collections import deque
from typing import List, Optional, Tuple

from config.config import *
from core.graph import Graph


class SearchResult:
    """Resultado de uma procura de caminho"""
    
    def __init__(self, path: List[int], cost: float, battery_after: float, 
                 time: float, distance: Optional[float] = None):
        self.path = path
        self.cost = cost
        self.battery_after = battery_after
        self.time = time  # tempo em minutos
        # Distância real (km), se fornecida; caso contrário aproximação por nº de arestas
        self.distance = float(distance) if distance is not None else float(max(0, len(path) - 1))


# ===== FUNÇÕES AUXILIARES =====

def _path_distance(graph: Graph, path: List[int]) -> float:
    """Soma distâncias (km) ao longo do caminho"""
    if not path or len(path) < 2:
        return 0.0
    
    total = 0.0
    for i in range(len(path) - 1):
        u = path[i]
        v = path[i + 1]
        edge = graph.get_neighbors(u).get(v)
        total += (edge.get('distance', 1.0) if edge else 1.0)
    return total


def _calculate_edge_cost_and_battery(graph: Graph, current: int, neighbor: int, bat: float,
                                     vehicle_type: str, distance: float, traffic: float,
                                     minimize_empty_km: bool = False,
                                     traffic_multiplier: float = 1.0,
                                     is_raining: bool = False):
    """
    Calcula custo, consumo de bateria/combustível e tempo para uma aresta.
    
    Returns:
        tuple: (new_battery, edge_cost, travel_time) ou None se impossível
    """
    # Calcular consumo
    if vehicle_type == 'EV':
        consumption = distance * CONSUMPTION_PER_KM_EV
        new_battery = bat - consumption
        
        if new_battery < BATTERY_CRITICAL_THRESHOLD:
            if graph.has_charger(current):
                new_battery = MAX_BATTERY - consumption
                recharge_time = RECHARGE_TIME
            else:
                return None  # Não pode prosseguir
        else:
            recharge_time = 0
        
        edge_cost = distance * CUSTO_EV_PER_KM
    else:  # ICE
        consumption = distance * CONSUMPTION_PER_KM_ICE
        new_battery = bat - consumption
        
        if new_battery < FUEL_LOW_THRESHOLD:
            if graph.has_fuel_station(current):
                new_battery = MAX_FUEL - consumption
                recharge_time = REFUEL_TIME
            else:
                return None  # Não pode prosseguir
        else:
            recharge_time = 0
        
        edge_cost = distance * CUSTO_ICE_PER_KM
    
    # Penalizar km vazios se necessário
    if minimize_empty_km:
        edge_cost *= PENALIZACAO_KM_VAZIO
    
    # Calcular tempo de viagem
    travel_time = (distance / VELOCIDADE_MEDIA) * 60 * traffic * traffic_multiplier
    if is_raining:
        travel_time += RAIN_DELAY_PER_NODE
    
    travel_time += recharge_time
    
    return (new_battery, edge_cost, travel_time)


# ===== ALGORITMOS DE PROCURA NÃO INFORMADA =====

def bfs(graph: Graph, start: int, goal: int) -> Optional[List[int]]:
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
    """Uniform Cost Search (Dijkstra) - considera custo real com bateria"""
    if start == goal:
        return SearchResult([start], 0.0, battery, 0.0, 0.0)
    
    # Priority queue: (custo_acumulado, node, bateria, caminho, tempo, distancia)
    pq = [(0.0, start, battery, [start], 0.0, 0.0)]
    visited = set()
    
    while pq:
        cost, current, bat, path, time, dist_so_far = heappop(pq)
        
        state_key = (current, round(bat, 1))
        if state_key in visited:
            continue
        visited.add(state_key)
        
        if current == goal:
            return SearchResult(path, cost, bat, time, dist_so_far)
        
        for neighbor, edge_data in graph.get_neighbors(current).items():
            distance = edge_data['distance']
            traffic = edge_data['traffic']
            
            # Usar função auxiliar para calcular
            result = _calculate_edge_cost_and_battery(
                graph, current, neighbor, bat, vehicle_type, distance, traffic
            )
            
            if result is None:
                continue
            
            new_battery, edge_cost, travel_time = result
            new_cost = cost + edge_cost
            new_time = time + travel_time
            new_path = path + [neighbor]
            new_dist = dist_so_far + distance
            
            heappush(pq, (new_cost, neighbor, new_battery, new_path, new_time, new_dist))
    
    return None


# ===== ALGORITMOS DE PROCURA INFORMADA =====

def a_star(graph: Graph, start: int, goal: int,
           vehicle_type: str = 'EV', battery: float = 100.0,
           minimize_empty_km: bool = False,
           traffic_multiplier: float = 1.0,
           is_raining: bool = False) -> Optional[SearchResult]:
    """A* - procura informada com heurística admissível"""
    if start == goal:
        return SearchResult([start], 0.0, battery, 0.0, 0.0)
    
    def heuristic(node: int, bat: float) -> float:
        """Heurística: distância estimada + penalização de bateria baixa"""
        h_dist = graph.heuristic_euclidean(node, goal)
        
        if vehicle_type == 'EV':
            km_restantes = h_dist
            bateria_necessaria = km_restantes * CONSUMPTION_PER_KM_EV
            shortage = max(0, bateria_necessaria - bat)
            return h_dist + shortage * PENALIZACAO_BATTERY_SHORTAGE
        else:
            return h_dist
    
    # Priority queue: (f_score, g_score, node, bateria, caminho, tempo, distancia)
    start_h = heuristic(start, battery)
    pq = [(start_h, 0.0, start, battery, [start], 0.0, 0.0)]
    visited = {}  # {(node, bat): g_score}
    
    while pq:
        f_score, g_cost, current, bat, path, time, dist_so_far = heappop(pq)
        
        state_key = (current, round(bat, 1))
        
        if state_key in visited and visited[state_key] <= g_cost:
            continue
        visited[state_key] = g_cost
        
        if current == goal:
            return SearchResult(path, g_cost, bat, time, dist_so_far)
        
        for neighbor, edge_data in graph.get_neighbors(current).items():
            distance = edge_data['distance']
            traffic = edge_data['traffic']
            
            result = _calculate_edge_cost_and_battery(
                graph, current, neighbor, bat, vehicle_type, distance, traffic,
                minimize_empty_km, traffic_multiplier, is_raining
            )
            
            if result is None:
                continue
            
            new_battery, edge_cost, travel_time = result
            
            new_g_cost = g_cost + edge_cost
            new_time = time + travel_time
            new_path = path + [neighbor]
            new_dist = dist_so_far + distance
            
            new_state = (neighbor, round(new_battery, 1))
            
            if new_state not in visited or new_g_cost < visited[new_state]:
                h = heuristic(neighbor, new_battery)
                new_f_score = new_g_cost + h
                heappush(pq, (new_f_score, new_g_cost, neighbor, new_battery, new_path, new_time, new_dist))
    
    return None


def greedy_best_first(graph: Graph, start: int, goal: int,
                     vehicle_type: str = 'EV', battery: float = 100.0,
                     minimize_empty_km: bool = False,
                     traffic_multiplier: float = 1.0,
                     is_raining: bool = False) -> Optional[SearchResult]:
    """Greedy Best-First Search - usa apenas heurística"""
    if start == goal:
        return SearchResult([start], 0.0, battery, 0.0, 0.0)
    
    def heuristic(node: int, bat: float) -> float:
        """Heurística: distância + urgência de bateria"""
        h_dist = graph.heuristic_euclidean(node, goal)
        
        if vehicle_type == 'EV':
            km_restantes = h_dist
            bateria_necessaria = km_restantes * CONSUMPTION_PER_KM_EV
            shortage = max(0, bateria_necessaria - bat)
            
            battery_urgency = 0.0
            if bat < BATTERY_LOW_THRESHOLD:
                battery_urgency = (BATTERY_LOW_THRESHOLD - bat) * 2.0
            
            return h_dist + shortage * PENALIZACAO_BATTERY_SHORTAGE + battery_urgency
        else:
            return h_dist
    
    # Priority queue: (h_score, node, bateria, caminho, custo_real, tempo, distancia)
    start_h = heuristic(start, battery)
    pq = [(start_h, start, battery, [start], 0.0, 0.0, 0.0)]
    visited = set()
    
    while pq:
        h_score, current, bat, path, g_cost, time, dist_so_far = heappop(pq)
        
        state_key = (current, round(bat, 1))
        if state_key in visited:
            continue
        visited.add(state_key)
        
        if current == goal:
            return SearchResult(path, g_cost, bat, time, dist_so_far)
        
        for neighbor, edge_data in graph.get_neighbors(current).items():
            distance = edge_data['distance']
            traffic = edge_data['traffic']
            
            result = _calculate_edge_cost_and_battery(
                graph, current, neighbor, bat, vehicle_type, distance, traffic,
                minimize_empty_km, traffic_multiplier, is_raining
            )
            
            if result is None:
                continue
            
            new_battery, edge_cost, travel_time = result
            
            new_g_cost = g_cost + edge_cost
            new_time = time + travel_time
            new_path = path + [neighbor]
            new_dist = dist_so_far + distance
            
            new_state = (neighbor, round(new_battery, 1))
            
            if new_state not in visited:
                h = heuristic(neighbor, new_battery)
                heappush(pq, (h, neighbor, new_battery, new_path, new_g_cost, new_time, new_dist))
    
    return None
