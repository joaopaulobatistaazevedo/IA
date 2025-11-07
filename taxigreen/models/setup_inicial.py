"""
TaxiGreen - Configuração Inicial
Cria os dados base: grafo da cidade e frota de veículos
"""

import json
import os

def setup_inicial():
    # Caminho para a pasta data usada pelo programa
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "..", "interface", "data")
    data_dir = os.path.normpath(data_dir)

    graph_file = os.path.join(data_dir, "graph.json")
    vehicles_file = os.path.join(data_dir, "vehicles.json")
    path_file = os.path.join(data_dir, "path.json")

    # Verificar se já existe setup feito
    if os.path.exists(graph_file) and os.path.exists(vehicles_file) and os.path.exists(path_file):
        print("\n✅ Setup já foi realizado anteriormente. Nada a fazer.\n")
        return

    # Criar pasta data se não existir
    os.makedirs(data_dir, exist_ok=True)

    # ==== GRAFO DA CIDADE ====
    nodes = [
        {"id": 1, "lat": 41.5505, "lon": -8.4266, "name": "Sé de Braga"},
        {"id": 2, "lat": 41.5454, "lon": -8.4260, "name": "Praça da República"},
        {"id": 3, "lat": 41.5495, "lon": -8.4198, "name": "Hospital de Braga"},
        {"id": 4, "lat": 41.5607, "lon": -8.3989, "name": "Universidade do Minho"},
        {"id": 5, "lat": 41.5650, "lon": -8.4050, "name": "Campus de Gualtar"},
        {"id": 6, "lat": 41.5539, "lon": -8.4085, "name": "BragaParque"},
        {"id": 7, "lat": 41.5380, "lon": -8.4140, "name": "Retail Park"},
        {"id": 8, "lat": 41.5580, "lon": -8.4180, "name": "Estação Recarga Norte"},
        {"id": 9, "lat": 41.5420, "lon": -8.4320, "name": "Estação Recarga Sul"},
        {"id": 10, "lat": 41.5350, "lon": -8.4200, "name": "Maximinos"},
        {"id": 11, "lat": 41.5550, "lon": -8.4350, "name": "Real"},
        {"id": 12, "lat": 41.5480, "lon": -8.4050, "name": "São Victor"},
    ]

    edges = [
        {"from": 1, "to": 2, "distance": 0.6}, {"from": 1, "to": 3, "distance": 0.8},
        {"from": 2, "to": 10, "distance": 0.9}, {"from": 2, "to": 9, "distance": 1.2},
        {"from": 3, "to": 6, "distance": 1.0}, {"from": 6, "to": 4, "distance": 1.2},
        {"from": 4, "to": 5, "distance": 0.8}, {"from": 3, "to": 12, "distance": 0.9},
        {"from": 12, "to": 7, "distance": 0.7}, {"from": 6, "to": 8, "distance": 1.1},
        {"from": 1, "to": 11, "distance": 1.3}, {"from": 11, "to": 8, "distance": 0.9},
        {"from": 8, "to": 5, "distance": 1.0}, {"from": 7, "to": 10, "distance": 0.6},
        {"from": 9, "to": 10, "distance": 0.5}, {"from": 3, "to": 8, "distance": 1.4},
    ]

    graph = {"nodes": nodes, "edges": edges}
    with open(graph_file, 'w', encoding='utf-8') as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)

    # ==== FROTA DE VEÍCULOS ====
    vehicles = [
        {"id": "EV01", "type": "EV", "lat": 41.5505, "lon": -8.4266, "battery": 85, "state": "idle"},
        {"id": "EV02", "type": "EV", "lat": 41.5607, "lon": -8.3989, "battery": 70, "state": "idle"},
        {"id": "EV03", "type": "EV", "lat": 41.5420, "lon": -8.4320, "battery": 45, "state": "idle"},
        {"id": "ICE01", "type": "ICE", "lat": 41.5454, "lon": -8.4260, "battery": None, "state": "idle"},
        {"id": "ICE02", "type": "ICE", "lat": 41.5539, "lon": -8.4085, "battery": None, "state": "idle"},
    ]

    with open(vehicles_file, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, indent=2, ensure_ascii=False)

    # === Caminho inicial vazio ===
    with open(path_file, 'w', encoding='utf-8') as f:
        json.dump([], f, indent=2)

    print("\n🎉 Configuração completa! Grafo + Frota + Trajeto criados.\n")
