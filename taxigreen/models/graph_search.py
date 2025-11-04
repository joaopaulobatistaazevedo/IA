"""
graph_search.py
Implementações de algoritmos adaptados ao cenário TaxiGreen:
- normalize/loader do grafo (aceita formatos comuns)
- BFS / DFS
- ucs_energy (Dijkstra com estado de bateria e recarga)
- a_star_custom (A* com heurística energética e custo operacional)
- utilitários: heurísticas, reconstrução de caminho com estado, escolher_veiculo, ordenar_pedidos
"""
from heapq import heappush, heappop
from collections import deque
from types import SimpleNamespace
import json
import math
import random

# ========================
# Parâmetros (ajusta conforme necessário)
# ========================
MAX_BATTERY = 100.0
CONSUMPTION_PER_KM = 1.0
CUSTO_EV_PER_KM = 0.10
CUSTO_ICE_PER_KM = 0.25
TIME_PER_KM = 1.0
RECHARGE_TIME = 15.0
PENALIZACAO_BATTERY_SHORTAGE = 10.0
PENALIZACAO_KM_VAZIO = 1.5
PRIORITY_PREMIUM = 0.8
PRIORITY_URGENT = 0.6

# ========================
# Loader / normalizador do grafo
# ========================
def _load_and_normalize_graph(path_or_none=None):
    """
    Se path_or_none for None assume 'data/graph.json', caso contrário lê o ficheiro.
    Retorna SimpleNamespace(nodes={ id: Node })
    Node: SimpleNamespace(id, lat, lon, charger(bool), vizinhos(dict))
    """
    path = path_or_none or 'data/graph.json'
    with open(path, 'r', encoding='utf-8') as f:
        raw = json.load(f)

    # nodes podem estar em raw['nodes'] ou raw ser já uma lista
    nodes_list = raw.get('nodes') if isinstance(raw, dict) and raw.get('nodes') else (raw if isinstance(raw, list) else [])
    nodes = {}
    for n in nodes_list:
        nid = n.get('id')
        if nid is None:
            continue
        node = SimpleNamespace()
        node.id = nid
        node.lat = n.get('lat') or n.get('y') or None
        node.lon = n.get('lon') or n.get('x') or None
        node.charger = bool(n.get('charger', n.get('has_charger', False)))
        # extrair vizinhos - suportar dict ou lista
        neighbors = n.get('vizinhos') or n.get('neighbors') or n.get('adj') or n.get('edges') or {}
        node.vizinhos = {}
        if isinstance(neighbors, dict):
            # { neigh_id: distance or {distance:.., traffic:..} }
            for k, v in neighbors.items():
                node.vizinhos[k] = v
        elif isinstance(neighbors, list):
            for e in neighbors:
                to = e.get('to') or e.get('id') or e.get('target')
                if to is None:
                    continue
                dist = e.get('distance') or e.get('dist') or e.get('weight') or 0.0
                traffic = e.get('traffic', 1.0)
                node.vizinhos[to] = {"distance": float(dist), "traffic": float(traffic)}
        nodes[nid] = node

    return SimpleNamespace(nodes=nodes)

# ========================
# Heurísticas / utilitários
# ========================
def heuristica_euclidiana(a, b):
    if a is None or b is None:
        return 0.0
    if a.lat is None or a.lon is None or b.lat is None or b.lon is None:
        return 0.0
    return math.hypot(a.lat - b.lat, a.lon - b.lon)

def heuristica_manhattan(a, b):
    if a is None or b is None:
        return 0.0
    if a.lat is None or a.lon is None or b.lat is None or b.lon is None:
        return 0.0
    return abs(a.lat - b.lat) + abs(a.lon - b.lon)

def _closest_node_from_coords(grafo, lat, lon):
    best = None
    bestd = float('inf')
    if lat is None or lon is None:
        return None
    for nid, node in grafo.nodes.items():
        if node.lat is None or node.lon is None:
            continue
        d = math.hypot(node.lat - lat, node.lon - lon)
        if d < bestd:
            bestd = d
            best = nid
    return best

# ========================
# Reconstrução de caminho (estado simples e estado com bateria)
# ========================
def reconstruir_caminho(pais, start, goal):
    caminho = []
    atual = goal
    while atual is not None:
        caminho.append(atual)
        atual = pais.get(atual)
    caminho.reverse()
    return caminho

def reconstruir_caminho_estado(pais, start_estado, goal_estado):
    caminho = []
    atual = goal_estado
    while atual is not None:
        caminho.append(atual[0])
        atual = pais.get(atual)
    caminho.reverse()
    return caminho

# ========================
# BFS / DFS (versões adaptadas ao grafo normalizado)
# ========================
def bfs(grafo, start, goal):
    fila = deque([start])
    visitados = {start: None}
    while fila:
        atual = fila.popleft()
        if atual == goal:
            return reconstruir_caminho(visitados, start, goal)
        node = grafo.nodes.get(atual)
        if not node:
            continue
        for v in node.vizinhos.keys():
            if v not in visitados:
                visitados[v] = atual
                fila.append(v)
    return None

def dfs(grafo, start, goal):
    pilha = [start]
    visitados = {start: None}
    while pilha:
        atual = pilha.pop()
        if atual == goal:
            return reconstruir_caminho(visitados, start, goal)
        node = grafo.nodes.get(atual)
        if not node:
            continue
        for v in node.vizinhos.keys():
            if v not in visitados:
                visitados[v] = atual
                pilha.append(v)
    return None

# ========================
# Uniform Cost Search (Dijkstra) adaptado para EV (estado com bateria)
# ========================
def ucs_energy(grafo, start, goal, battery, vehicle_type='EV'):
    pq = []
    heappush(pq, (0.0, start, battery))
    custos = { (start, round(battery,2)): 0.0 }
    pais = { (start, round(battery,2)): None }

    while pq:
        custo_atual, atual, bat = heappop(pq)
        state = (atual, round(bat,2))
        if custos.get(state, float('inf')) < custo_atual:
            continue
        if atual == goal:
            caminho = reconstruir_caminho_estado(pais, (start, round(battery,2)), state)
            return caminho, custo_atual, bat
        node = grafo.nodes.get(atual)
        if node is None:
            continue
        for v, edgeinfo in node.vizinhos.items():
            if isinstance(edgeinfo, dict):
                dist = float(edgeinfo.get('distance', 0.0))
                traffic = float(edgeinfo.get('traffic', 1.0))
            else:
                dist = float(edgeinfo)
                traffic = 1.0

            consumo = dist * CONSUMPTION_PER_KM if vehicle_type == 'EV' else 0.0
            novo_bat = bat - consumo if vehicle_type == 'EV' else None

            if vehicle_type == 'EV' and novo_bat < 0:
                # tentar recarregar no nó atual
                if getattr(node, 'charger', False):
                    bat_recarregado = MAX_BATTERY
                    novo_bat = bat_recarregado - consumo
                    tempo_recarga = RECHARGE_TIME
                    if novo_bat < 0:
                        continue
                    novo_custo = custo_atual + dist * CUSTO_EV_PER_KM * traffic + tempo_recarga
                else:
                    continue
            else:
                custo_km = dist * (CUSTO_EV_PER_KM if vehicle_type == 'EV' else CUSTO_ICE_PER_KM)
                tempo = dist * TIME_PER_KM * traffic
                novo_custo = custo_atual + custo_km + tempo

            estado = (v, round(novo_bat,2) if vehicle_type == 'EV' else None)
            if novo_custo < custos.get(estado, float('inf')):
                custos[estado] = novo_custo
                pais[estado] = state
                heappush(pq, (novo_custo, v, novo_bat if vehicle_type == 'EV' else None))

    return None, float('inf'), 0.0

# ========================
# A* adaptado (energia, custo, tráfego, minimizar km vazios)
# ========================
def a_star_custom(grafo, start, goal, battery, vehicle_type='EV', client_priority=1.0, minimize_empty_km=False):
    def heuristic_node(node_id, current_battery):
        h_dist = heuristica_euclidiana(grafo.nodes.get(node_id), grafo.nodes.get(goal))
        if vehicle_type == 'EV':
            est_batt_short = max(0.0, h_dist - (current_battery / CONSUMPTION_PER_KM))
            return h_dist + est_batt_short * PENALIZACAO_BATTERY_SHORTAGE
        else:
            return h_dist

    open_pq = []
    heappush(open_pq, (heuristic_node(start, battery), 0.0, start, battery))
    came_from = { (start, round(battery,2)): None }
    gscore = { (start, round(battery,2)): 0.0 }

    while open_pq:
        f_score, g_cost, atual, bat = heappop(open_pq)
        estado = (atual, round(bat,2))
        if atual == goal:
            caminho = reconstruir_caminho_estado(came_from, (start, round(battery,2)), estado)
            return caminho, g_cost, bat
        node = grafo.nodes.get(atual)
        if node is None:
            continue
        for v, edgeinfo in node.vizinhos.items():
            if isinstance(edgeinfo, dict):
                dist = float(edgeinfo.get('distance', 0.0))
                traffic = float(edgeinfo.get('traffic', 1.0))
            else:
                dist = float(edgeinfo)
                traffic = 1.0

            consumo = dist * CONSUMPTION_PER_KM if vehicle_type == 'EV' else 0.0
            novo_bat = bat - consumo if vehicle_type == 'EV' else None

            custo_km = dist * (CUSTO_EV_PER_KM if vehicle_type == 'EV' else CUSTO_ICE_PER_KM)
            tempo = dist * TIME_PER_KM * traffic
            vazio_multiplier = PENALIZACAO_KM_VAZIO if minimize_empty_km else 1.0
            g_tentativo = g_cost + custo_km * vazio_multiplier + tempo

            if vehicle_type == 'EV' and novo_bat < 0:
                if getattr(node, 'charger', False):
                    bat_recarregado = MAX_BATTERY
                    novo_bat = bat_recarregado - consumo
                    g_tentativo += RECHARGE_TIME
                    if novo_bat < 0:
                        continue
                else:
                    continue

            estado_novo = (v, round(novo_bat,2) if vehicle_type == 'EV' else None)
            if g_tentativo < gscore.get(estado_novo, float('inf')):
                gscore[estado_novo] = g_tentativo
                came_from[estado_novo] = estado
                h = heuristic_node(v, novo_bat if vehicle_type == 'EV' else 0.0) * client_priority
                f = g_tentativo + h
                heappush(open_pq, (f, g_tentativo, v, novo_bat if vehicle_type == 'EV' else None))

    return None, float('inf'), 0.0

# ========================
# Fila de pedidos / Priorizações
# ========================
def ordenar_pedidos(pedidos):
    """
    Ordena pedidos: urgentes e premium primeiro, depois por menor waiting time.
    """
    def score(p):
        s = 1.0
        if p.get('premium'):
            s *= PRIORITY_PREMIUM
        if p.get('urgent'):
            s *= PRIORITY_URGENT
        return (s, p.get('time_waiting', 0.0))
    return sorted(pedidos, key=score)

# ========================
# Escolher melhor veículo para um pedido
# ========================
def escolher_veiculo(vehicles, grafo, pedido, minimize_empty_km=False):
    best = None
    best_score = float('inf')
    best_plan = None

    client_priority = 1.0
    if pedido.get('premium'):
        client_priority *= PRIORITY_PREMIUM
    if pedido.get('urgent'):
        client_priority *= PRIORITY_URGENT

    for v in vehicles:
        if v.get('state') != 'idle':
            continue

        start_node = v.get('node')
        if start_node is None:
            start_node = _closest_node_from_coords(grafo, v.get('lat'), v.get('lon'))
        battery = v.get('battery') if v.get('type') == 'EV' else None

        # caminho vazio (até pickup)
        path_to_pickup, cost_to_pickup, bat_after = a_star_custom(
            grafo, start_node, pedido['pickup'],
            battery if battery is not None else 0.0,
            vehicle_type=v.get('type', 'EV'),
            client_priority=client_priority,
            minimize_empty_km=minimize_empty_km
        )
        if path_to_pickup is None:
            continue

        # trajeto com passageiro (pickup -> dropoff)
        path_with_passenger, cost_with_passenger, bat_after_trip = a_star_custom(
            grafo, pedido['pickup'], pedido['dropoff'],
            bat_after if battery is not None else 0.0,
            vehicle_type=v.get('type', 'EV'),
            client_priority=client_priority,
            minimize_empty_km=False
        )
        if path_with_passenger is None:
            continue

        score = cost_to_pickup + cost_with_passenger
        if v.get('type') == 'EV':
            score = score - (bat_after_trip * 0.001)  # preferir veículos com mais bateria restante

        if score < best_score:
            best_score = score
            best = v
            best_plan = {
                'to_pickup': (path_to_pickup, cost_to_pickup, bat_after),
                'pickup_to_dest': (path_with_passenger, cost_with_passenger, bat_after_trip)
            }

    return best, best_plan

# ========================
# Pequeno teste quando executado diretamente
# ========================
if __name__ == '__main__':
    g = _load_and_normalize_graph('data/graph.json')
    print(f"Grafo carregado: {len(g.nodes)} nós")
    # testar A* em dois nós aleatórios
    ids = list(g.nodes.keys())
    if len(ids) >= 2:
        s, t = ids[0], ids[-1]
        path, cost, bat = a_star_custom(g, s, t, 50.0, vehicle_type='EV')
        print("A* exemplo:", path, cost, bat)
