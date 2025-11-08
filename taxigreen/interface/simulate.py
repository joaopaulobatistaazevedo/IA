#!/usr/bin/env python3
"""
TaxiGreen - Simulação simplificada usando graph_search para atribuição de pedidos

Coloca este ficheiro em interface/simulate.py (substitui o existente).
"""
import json
import time
import random
import os
import math

# Importa as funções de procura/loader do models
try:
    from models.graph_search import (
        _load_and_normalize_graph,
        ordenar_pedidos,
        escolher_veiculo,
        _closest_node_from_coords,
        a_star_custom
    )
except Exception:
    # fallback caso estejas a executar de outra forma (compatibilidade)
    from graph_search import (
        _load_and_normalize_graph,
        ordenar_pedidos,
        escolher_veiculo,
        _closest_node_from_coords,
        a_star_custom
    )

# === Caminhos baseados na localização deste ficheiro ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

VEH_FILE = os.path.join(DATA_DIR, "vehicles.json")
GRAPH_FILE = os.path.join(DATA_DIR, "graph.json")

# -----------------------
# I/O veículos
# -----------------------
def load_vehicles():
    """Carrega lista de veículos do ficheiro (lista de dicts)."""
    with open(VEH_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_vehicles(vehicles):
    """Guarda lista de veículos atualizada."""
    with open(VEH_FILE, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, indent=2, ensure_ascii=False)

# -----------------------
# Movimentação simples (mover para nó)
# -----------------------
def move_vehicle_to_node(vehicle, target_node, graph):
    """
    Move um veículo para um nó específico (teleporte simples).
    Atualiza vehicle['lat'], vehicle['lon'] e vehicle['node'].
    """
    node = graph.nodes.get(target_node)
    if node:
        vehicle['lat'] = node.lat
        vehicle['lon'] = node.lon
        vehicle['node'] = target_node
        print(f"  → {vehicle.get('id')} movido para Nó {target_node}")

# -----------------------
# Gerar pedido aleatório (exemplo)
# -----------------------
def generate_random_request(grafo):
    node_ids = list(grafo.nodes.keys())
    if len(node_ids) < 2:
        return None
    a, b = random.sample(node_ids, 2)
    pedido = {
        'id': f'R{random.randint(1000,9999)}',
        'pickup': a,
        'dropoff': b,
        'premium': random.random() < 0.2,
        'urgent': random.random() < 0.1,
        'time_waiting': 0.0
    }
    return pedido

# -----------------------
# Aplica o plano retornado por escolher_veiculo ao veículo
# -----------------------
def apply_plan_to_vehicle(vehicle, plan, grafo):
    """
    plan: estrutura retornada por escolher_veiculo
    {'to_pickup': (path, cost, bat), 'pickup_to_dest': (path2, cost2, bat2)}
    Atualiza vehicle['lat'], ['lon'], ['node'], ['battery'] e ['state'].
    """
    if plan is None:
        return False

    # mover até pickup (passar por cada nó do caminho)
    path1, cost1, bat1 = plan['to_pickup']
    for nid in path1:
        node = grafo.nodes.get(nid)
        if node:
            vehicle['lat'] = node.lat
            vehicle['lon'] = node.lon
            vehicle['node'] = nid

    if vehicle.get('type') == 'EV':
        vehicle['battery'] = round(bat1, 2)
    vehicle['state'] = 'with_passenger'  # assumimos que pega o cliente imediatamente

    # mover pickup -> dropoff
    path2, cost2, bat2 = plan['pickup_to_dest']
    for nid in path2:
        node = grafo.nodes.get(nid)
        if node:
            vehicle['lat'] = node.lat
            vehicle['lon'] = node.lon
            vehicle['node'] = nid

    if vehicle.get('type') == 'EV':
        vehicle['battery'] = round(bat2, 2)

    vehicle['state'] = 'idle'
    return True

# Debug helper: verificar disponibilidade de veículos para um pedido
def debug_check_vehicles_for_request(vehicles, grafo, pedido, minimize_empty_km=True):
    """
    Imprime motivo pelo qual cada veículo foi aceito/recusado para um pedido.
    Útil para colar em interface/simulate.py e correr a simulação uma vez.
    """
    print("DEBUG: verificando veículos para pedido", pedido['id'], "pickup", pedido['pickup'])
    for v in vehicles:
        vid = v.get('id')
        state = v.get('state')
        vtype = v.get('type')
        lat = v.get('lat')
        lon = v.get('lon')
        node = v.get('node')
        battery = v.get('battery')
        print(f" - Veículo {vid}: state={state}, type={vtype}, node={node}, lat/lon=({lat},{lon}), battery={battery}")

        if state != 'idle':
            print(f"    -> ignorado: state != 'idle' ({state})")
            continue

        # resolver start_node
        start_node = node or _closest_node_from_coords(grafo, lat, lon)
        if start_node is None:
            print("    -> ignorado: não foi possível determinar node de início a partir de coords")
            continue
        print(f"    -> start_node determinado: {start_node}")

        # tentar A* (só até pickup, minimizar km vazios)
        try:
            path, cost, bat_after = a_star_custom(
                grafo, start_node, pedido['pickup'],
                battery if vtype == 'EV' and battery is not None else 0.0,
                vehicle_type=vtype,
                client_priority=1.0,
                minimize_empty_km=minimize_empty_km
            )
        except Exception as e:
            print(f"    -> erro ao executar a_star_custom: {e}")
            continue

        if path is None:
            print("    -> não há caminho válido até pickup (pode ser bateria insuficiente ou grafo desconexo)")
        else:
            print(f"    -> caminho OK até pickup: {len(path)} nós, custo≈{cost:.2f}, bateria depois={bat_after}")


# -----------------------
# Simulação principal
# -----------------------
def simulate_movements(steps, delay=1, requests_per_step=1):
    """
    Simulação: gera pedidos, ordena, escolhe veículo mais adequado e aplica plano.
    steps: número de iterações (passos) da simulação
    delay: segundos entre cada passo
    requests_per_step: pedidos gerados por passo
    """
    print("🚕 TaxiGreen - Simulação (context-aware)")
    print("=" * 60)

    # Carregar o grafo usando o loader (passando o caminho absoluto)
    try:
        grafo = _load_and_normalize_graph(GRAPH_FILE)
    except FileNotFoundError as e:
        print("Erro: ficheiro de grafo não encontrado:", GRAPH_FILE)
        raise e

    for step in range(steps):
        vehicles = load_vehicles()

        # garantir node id nos veículos para acelerar buscas
        for v in vehicles:
            if 'node' not in v or v['node'] is None:
                v['node'] = _closest_node_from_coords(grafo, v.get('lat'), v.get('lon'))

        # gerar pedidos
        pedidos = []
        for _ in range(requests_per_step):
            p = generate_random_request(grafo)
            if p:
                p['time_waiting'] = random.uniform(0,5)
                pedidos.append(p)

        pedidos_ord = ordenar_pedidos(pedidos)

        # atribuir cada pedido
        for pedido in pedidos_ord:
            chosen, plan = escolher_veiculo(vehicles, grafo, pedido, minimize_empty_km=True)
            if chosen is None:
                print(f"✖ nenhum veículo disponível para pedido {pedido['id']}")
                continue

            print(f"✓ Pedido {pedido['id']} atribuído a {chosen['id']} "
                  f"(pickup {pedido['pickup']} -> {pedido['dropoff']})")

            applied = apply_plan_to_vehicle(chosen, plan, grafo)
            if applied:
                save_vehicles(vehicles)
                print(f"  → {chosen['id']} pos=({chosen.get('lat')},{chosen.get('lon')}), "
                      f"battery={chosen.get('battery')} state={chosen.get('state')}")
            else:
                print("  → falha ao aplicar plano")

        # desgaste passivo em EVs idle
        for v in vehicles:
            if v.get('state') == 'idle' and v.get('type') == 'EV':
                v['battery'] = max(0.0, (v.get('battery', 0.0) - random.uniform(0, 2)))

        save_vehicles(vehicles)

        print(f"[step {step+1}/{steps}] pedidos: {len(pedidos)} gravados.")
        time.sleep(delay)

# -----------------------
# Entry point
# -----------------------
if __name__ == '__main__':
    try:
        # Exemplo: 5 passos, 1s entre passos, 1 pedido por passo
        simulate_movements(steps=5, delay=1, requests_per_step=1)
    except KeyboardInterrupt:
        print("\n\n🛑 Simulação interrompida")
