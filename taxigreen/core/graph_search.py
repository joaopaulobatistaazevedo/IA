"""
TaxiGreen - Algoritmos de Procura Melhorados
Implementações completas e otimizadas
"""

from heapq import heappush, heappop
from collections import deque
from typing import List, Tuple, Optional, Dict
import math

from config.config import *
from domain.vehicle import VehicleState
from domain.request import RequestState


class SearchResult:
    """Resultado de uma procura de caminho"""
    def __init__(self, path: List[int], cost: float, battery_after: float, time: float, distance: Optional[float] = None):
        self.path = path
        self.cost = cost
        self.battery_after = battery_after
        self.time = time  # tempo em minutos
        # Distância real (km), se fornecida; caso contrário aproximação por nº de arestas.
        self.distance = float(distance) if distance is not None else float(max(0, len(path) - 1))


def _path_distance(graph: "Graph", path: List[int]) -> float:
    """Soma distâncias (km) ao longo do caminho, usando o grafo."""
    if not path or len(path) < 2:
        return 0.0

    total = 0.0
    for i in range(len(path) - 1):
        u = path[i]
        v = path[i + 1]
        edge = graph.get_neighbors(u).get(v)
        total += (edge.get('distance', 1.0) if edge else 1.0)
    return total


def _calculate_edge_cost_and_battery(graph: "Graph", current: int, neighbor: int, bat: float,
                                     vehicle_type: str, distance: float, traffic: float,
                                     minimize_empty_km: bool = False,
                                     traffic_multiplier: float = 1.0,
                                     is_raining: bool = False):
    """
    Calcula custo, consumo de bateria/combustível, tempo para uma aresta.
    Retorna: (new_battery, edge_cost, travel_time) ou None se impossível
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
    else:  # ICE - consumo de combustível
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
        return bool(node.get('charger', False)) and self.is_station_operational(node_id)
    
    def has_fuel_station(self, node_id: int) -> bool:
        """Verifica se o nó tem posto de combustível"""
        node = self.nodes.get(node_id, {})
        return bool(node.get('fuel', False)) and self.is_station_operational(node_id)
    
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
    

    def is_station_operational(self, node_id: int) -> bool:
        """Verifica se a estação no nó está operacional"""
        node = self.nodes.get(node_id, {})
        if 'station_operational' in node:
            return bool(node.get('station_operational', True))
        # compatibilidade com versões antigas
        if 'operational' in node:
            return bool(node.get('operational', True))
        return True
    
    def set_station_operational(self, node_id: int, operational: bool):
        """Define o estado operacional da estação no nó"""
        if node_id in self.nodes:
            self.nodes[node_id]['station_operational'] = bool(operational)

    def get_all_stations(self, station_type: str = 'charger') -> List[int]:
        """Retorna lista de IDs de todas as estações de um tipo"""
        stations = []
        for node_id, node_data in self.nodes.items():
            if station_type == 'charger' and node_data.get('charger', False):
                stations.append(node_id)
            elif station_type == 'fuel' and node_data.get('fuel', False):
                stations.append(node_id)
        return stations
    
    def get_edge_traffic(self, from_node: int, to_node: int) -> float:
        """Retorna o multiplicador de tráfego atual de uma aresta"""
        edge = self.adjacency.get(from_node, {}).get(to_node, {})
        return edge.get('traffic', 1.0)
    
    def set_edge_traffic(self, from_node: int, to_node: int, traffic: float):
        """Define o multiplicador de tráfego de uma aresta (bidirecional)"""
        if from_node in self.adjacency and to_node in self.adjacency[from_node]:
            self.adjacency[from_node][to_node]['traffic'] = traffic
        if to_node in self.adjacency and from_node in self.adjacency[to_node]:
            self.adjacency[to_node][from_node]['traffic'] = traffic
    
    def get_random_edge(self):
        """Retorna uma aresta aleatória do grafo"""
        import random
        if not self.adjacency:
            return None, None
        
        from_node = random.choice(list(self.adjacency.keys()))
        neighbors = list(self.adjacency[from_node].keys())
        if not neighbors:
            return None, None
        
        to_node = random.choice(neighbors)
        return from_node, to_node
    
    def get_all_edges(self):
        """Retorna lista de todas as arestas (sem duplicatas)"""
        edges = set()
        for from_node, neighbors in self.adjacency.items():
            for to_node in neighbors.keys():
                # Adicionar apenas uma vez (normalizar ordem)
                edge = tuple(sorted([from_node, to_node]))
                edges.add(edge)
        return list(edges)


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
            else:  # ICE - consumo de combustível
                consumption = distance * CONSUMPTION_PER_KM_ICE
                new_battery = bat - consumption
                
                # Se combustível insuficiente, verificar se pode abastecer
                if new_battery < 0:
                    if graph.has_fuel_station(current):
                        new_battery = MAX_FUEL - consumption
                        added_time = REFUEL_TIME
                        added_cost = distance * CUSTO_ICE_PER_KM * 0.2  # custo adicional reabastecimento
                    else:
                        continue  # Não pode prosseguir
                else:
                    added_time = 0
                    added_cost = 0
                
                edge_cost = distance * CUSTO_ICE_PER_KM
            
            travel_time = (distance / VELOCIDADE_MEDIA) * 60 * traffic  # minutos
            new_cost = cost + edge_cost + added_cost
            new_time = time + travel_time + added_time
            new_path = path + [neighbor]
            new_dist = dist_so_far + distance
            
            heappush(pq, (new_cost, neighbor, new_battery, new_path, new_time, new_dist))
    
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
        return SearchResult([start], 0.0, battery, 0.0, 0.0)
    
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
    
    # Priority queue: (f_score, g_score, node, bateria, caminho, tempo, distancia)
    start_h = heuristic(start, battery)
    pq = [(start_h, 0.0, start, battery, [start], 0.0, 0.0)]
    visited = {}  # {(node, bat): g_score}
    
    while pq:
        f_score, g_cost, current, bat, path, time, dist_so_far = heappop(pq)
        
        state_key = (current, round(bat, 1))
        
        # Se já visitámos este estado com custo menor, skip
        if state_key in visited and visited[state_key] <= g_cost:
            continue
        visited[state_key] = g_cost
        
        if current == goal:
            return SearchResult(path, g_cost, bat, time, dist_so_far)
        
        for neighbor, edge_data in graph.get_neighbors(current).items():
            distance = edge_data['distance']
            traffic = edge_data['traffic']
            
            # Calcular novo estado usando função auxiliar
            result = _calculate_edge_cost_and_battery(
                graph, current, neighbor, bat, vehicle_type, distance, traffic,
                minimize_empty_km, traffic_multiplier, is_raining
            )
            
            if result is None:
                continue  # Impossível alcançar
            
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

    if start == goal:
        return SearchResult([start], 0.0, battery, 0.0, 0.0)
    
    def heuristic(node: int, bat: float) -> float:
        """Heurística melhorada: distância + urgência de bateria + condições"""
        h_dist = graph.heuristic_euclidean(node, goal)
        
        if vehicle_type == 'EV':
            # Penalizar se bateria está baixa
            km_restantes = h_dist
            bateria_necessaria = km_restantes * CONSUMPTION_PER_KM_EV
            shortage = max(0, bateria_necessaria - bat)
            
            # Componente de urgência de bateria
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

            # Calcular novo estado usando função auxiliar
            result = _calculate_edge_cost_and_battery(
                graph, current, neighbor, bat, vehicle_type, distance, traffic,
                minimize_empty_km, traffic_multiplier, is_raining
            )
            
            if result is None:
                continue  # Impossível alcançar
            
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



# ===== PROCURA PARA ALOCAÇÃO DE VEÍCULOS =====

def find_best_vehicle_for_request(
    vehicles: List[VehicleState],
    request: RequestState,
    graph: Graph,
    system_state,
    algorithm: str = 'a_star'
) -> Tuple[Optional[VehicleState], Optional[dict]]:
    
    search_functions = {
        'a_star': a_star,
        'greedy_best_first': greedy_best_first,
        'uniform_cost_search': uniform_cost_search,
        'bfs': bfs,
        'dfs': dfs
    }
    search_func = search_functions.get(algorithm, a_star)
    
    best_vehicle = None
    best_plan = None
    best_score = float('inf')
    
    priority_mult = 1.0 / request.get_priority_score()
    traffic_mult = system_state.get_traffic_multiplier()
    
    for vehicle in vehicles:
        if vehicle.estado not in ['idle', 'em_rota']:
            continue
        
        if vehicle.capacidade < request.passageiros:
            continue
        
        # Para algoritmos simples (BFS, DFS), adaptar chamada
        if algorithm in ['bfs', 'dfs']:
            to_pickup_path = search_func(graph, vehicle.node_atual, request.origem)
            if not to_pickup_path:
                continue
            # Criar SearchResult manualmente para manter compatibilidade
            to_pickup = SearchResult(to_pickup_path, 0.0, vehicle.autonomia, 0.0, _path_distance(graph, to_pickup_path))
            
            to_dest_path = search_func(graph, request.origem, request.destino)
            if not to_dest_path:
                continue
            to_dest = SearchResult(to_dest_path, 0.0, to_pickup.battery_after, 0.0, _path_distance(graph, to_dest_path))
        else:
            # Algoritmos avançados (A*, Greedy, UCS)
            to_pickup = search_func(
                graph,
                vehicle.node_atual,
                request.origem,
                vehicle.tipo,
                vehicle.autonomia,
                minimize_empty_km=True,
                is_raining=system_state.a_chover,
                traffic_multiplier=traffic_mult
            )
            
            if not to_pickup:
                continue

            if to_pickup.time > request.tempo_max_espera:
                continue
            
            to_dest = search_func(
                graph,
                request.origem,
                request.destino,
                vehicle.tipo,
                to_pickup.battery_after,
                is_raining=system_state.a_chover,
                minimize_empty_km=False,
                traffic_multiplier=traffic_mult
            )
            
            if not to_dest:
                continue
        
        # Calcular score multi-criterio
        total_cost = to_pickup.cost + to_dest.cost
        total_time = to_pickup.time + to_dest.time
        empty_km = to_pickup.distance
        
        # Preferencia ambiental do cliente
        env_score = 0.0
        if request.preferencia_ambiental:
            if vehicle.tipo == 'ICE':
                env_score = 50.0  # Penalizar ICE quando cliente prefere EV
            else:
                env_score = -10.0  # Bonus para EV
        
        # Satisfação do cliente (baseada no tempo de espera vs máximo aceitável)
        wait_ratio = to_pickup.time / request.tempo_max_espera if request.tempo_max_espera > 0 else 1.0
        satisfaction_score = max(0, (1.0 - wait_ratio)) * 100  # 0-100, maior = melhor
        
        # Score ponderado (menor = melhor)
        score = (
            PESO_CUSTO * total_cost +
            PESO_TEMPO * total_time +
            PESO_AMBIENTAL * env_score +
            PESO_SATISFACAO * (100 - satisfaction_score) +  # Penalizar baixa satisfação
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
