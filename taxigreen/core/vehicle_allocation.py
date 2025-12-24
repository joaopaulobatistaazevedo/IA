"""
TaxiGreen - Alocação de Veículos a Pedidos
Escolhe o melhor veículo para cada pedido usando algoritmos de procura
"""

from typing import List, Tuple, Optional

from config.config import *
from core.graph import Graph
from core.search_algorithms import (
    SearchResult, _path_distance,
    a_star, greedy_best_first, uniform_cost_search, bfs, dfs
)
from domain.vehicle import VehicleState
from domain.request import RequestState


def find_best_vehicle_for_request(
    vehicles: List[VehicleState],
    request: RequestState,
    graph: Graph,
    system_state,
    algorithm: str = 'a_star'
) -> Tuple[Optional[VehicleState], Optional[dict]]:
    """
    Encontra o melhor veículo para atender um pedido.
    
    Args:
        vehicles: Lista de veículos disponíveis
        request: Pedido a ser atendido
        graph: Grafo da cidade
        system_state: Estado global do sistema
        algorithm: Algoritmo de procura a usar
        
    Returns:
        tuple: (melhor_veículo, plano_de_rota) ou (None, None)
    """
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
        # Verificar se veículo está disponível
        if vehicle.estado not in ['idle', 'em_rota']:
            continue
        
        # Verificar capacidade
        if vehicle.capacidade < request.passageiros:
            continue
        
        # Calcular rotas usando o algoritmo escolhido
        if algorithm in ['bfs', 'dfs']:
            # Algoritmos simples retornam apenas caminho
            to_pickup_path = search_func(graph, vehicle.node_atual, request.origem)
            if not to_pickup_path:
                continue
            
            to_pickup = SearchResult(
                to_pickup_path, 0.0, vehicle.autonomia, 0.0, 
                _path_distance(graph, to_pickup_path)
            )
            
            to_dest_path = search_func(graph, request.origem, request.destino)
            if not to_dest_path:
                continue
            
            to_dest = SearchResult(
                to_dest_path, 0.0, to_pickup.battery_after, 0.0,
                _path_distance(graph, to_dest_path)
            )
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
            
            # Verificar tempo de espera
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
        
        # Calcular score multi-critério
        total_cost = to_pickup.cost + to_dest.cost
        total_time = to_pickup.time + to_dest.time
        empty_km = to_pickup.distance
        
        # Preferência ambiental do cliente
        env_score = 0.0
        if request.preferencia_ambiental:
            if vehicle.tipo == 'ICE':
                env_score = 50.0  # Penalizar ICE
            else:
                env_score = -10.0  # Bonus para EV
        
        # Satisfação do cliente (baseada no tempo de espera)
        wait_ratio = to_pickup.time / request.tempo_max_espera if request.tempo_max_espera > 0 else 1.0
        satisfaction_score = max(0, (1.0 - wait_ratio)) * 100  # 0-100
        
        # Score ponderado (menor = melhor)
        score = (
            PESO_CUSTO * total_cost +
            PESO_TEMPO * total_time +
            PESO_AMBIENTAL * env_score +
            PESO_SATISFACAO * (100 - satisfaction_score) +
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
