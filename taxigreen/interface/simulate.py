#!/usr/bin/env python3
"""
TaxiGreen - Atualização de Veículos
Move veículos no mapa de forma simples
"""
import json
import time
import random

VEH_FILE = 'data/vehicles.json'
GRAPH_FILE = 'data/graph.json'

def load_vehicles():
    """Carrega lista de veículos"""
    with open(VEH_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_vehicles(vehicles):
    """Guarda lista de veículos atualizada"""
    with open(VEH_FILE, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, indent=2, ensure_ascii=False)

def load_graph():
    """Carrega o grafo"""
    with open(GRAPH_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def move_vehicle_to_node(vehicle, target_node, graph):
    """
    Move um veículo para um nó específico (teleporte simples)
    
    Args:
        vehicle: dicionário do veículo
        target_node: ID do nó de destino
        graph: grafo completo
    """
    # Encontrar coordenadas do nó de destino
    node = next((n for n in graph['nodes'] if n['id'] == target_node), None)
    
    if node:
        vehicle['lat'] = node['lat']
        vehicle['lon'] = node['lon']
        print(f"  → {vehicle['id']} movido para {node.get('name', f'Nó {target_node}')}")

def simulate_movements(steps, delay=1):
    """
    Simulação simples: move veículos aleatoriamente entre nós
    """
    print("🚕 TaxiGreen - Movimento Simples")
    print("=" * 50)
    
    graph = load_graph()
    node_ids = [n['id'] for n in graph['nodes']]
    
    for _ in range(steps):
        vehicles = load_vehicles()
        vehicle = random.choice(vehicles)
        target_node = random.choice(node_ids)
        
        move_vehicle_to_node(vehicle, target_node, graph)
        
        # Atualizar bateria se for EV
        if vehicle['type'] == 'EV':
            vehicle['battery'] = max(0, vehicle.get('battery', 0) - 5)
        
        # Guardar alterações
        save_vehicles(vehicles)
        
        # Delay opcional
        time.sleep(delay)

# ==== TESTE ====
if __name__ == '__main__':
    try:
        simulate_simple_movement()
    except KeyboardInterrupt:
        print("\n\n🛑 Simulação interrompida")
