import os
import json
from models.config import DATA_DIR, GRAPH_FILE, VEHICLES_FILE, PATH_FILE, METRICS_FILE


def setup():
    """Configura o sistema pela primeira vez"""
    
    print("\n=== 🔧 Setup Inicial ===")
    
    # Verificar se já existe
    if os.path.exists(GRAPH_FILE) and os.path.exists(VEHICLES_FILE):
        resposta = input("Setup já foi feito. Deseja refazer? (s/N): ")
        if resposta.lower() != 's':
            print("Setup cancelado.")
            return
    
    # Criar diretório data
    os.makedirs(DATA_DIR, exist_ok=True)
    print(f"✓ Diretório criado: {DATA_DIR}")
    
    # ==== GRAFO DA CIDADE DE BRAGA ====
    nodes = [
        {"id": 1, "lat": 41.5505, "lon": -8.4266, "name": "Sé de Braga", "charger": False, "fuel": False},
        {"id": 2, "lat": 41.5454, "lon": -8.4260, "name": "Praça da República", "charger": False, "fuel": True},
        {"id": 3, "lat": 41.5495, "lon": -8.4198, "name": "Hospital de Braga", "charger": True, "fuel": False},
        {"id": 4, "lat": 41.5607, "lon": -8.3989, "name": "Universidade do Minho", "charger": True, "fuel": False},
        {"id": 5, "lat": 41.5650, "lon": -8.4050, "name": "Campus de Gualtar", "charger": False, "fuel": False},
        {"id": 6, "lat": 41.5539, "lon": -8.4085, "name": "BragaParque", "charger": False, "fuel": False},
        {"id": 7, "lat": 41.5380, "lon": -8.4140, "name": "Retail Park", "charger": False, "fuel": True},
        {"id": 8, "lat": 41.5580, "lon": -8.4180, "name": "Estação Recarga Norte", "charger": True, "fuel": False},
        {"id": 9, "lat": 41.5420, "lon": -8.4320, "name": "Estação Recarga Sul", "charger": True, "fuel": False},
        {"id": 10, "lat": 41.5350, "lon": -8.4200, "name": "Maximinos", "charger": False, "fuel": False},
        {"id": 11, "lat": 41.5550, "lon": -8.4350, "name": "Real", "charger": False, "fuel": False},
        {"id": 12, "lat": 41.5480, "lon": -8.4050, "name": "São Victor", "charger": False, "fuel": False},
    ]
    
    edges = [
        {"from": 1, "to": 2, "distance": 0.6, "traffic": 1.0},
        {"from": 1, "to": 3, "distance": 0.8, "traffic": 1.0},
        {"from": 2, "to": 10, "distance": 0.9, "traffic": 1.2},
        {"from": 2, "to": 9, "distance": 1.2, "traffic": 1.0},
        {"from": 3, "to": 6, "distance": 1.0, "traffic": 1.1},
        {"from": 6, "to": 4, "distance": 1.2, "traffic": 1.0},
        {"from": 4, "to": 5, "distance": 0.8, "traffic": 1.0},
        {"from": 3, "to": 12, "distance": 0.9, "traffic": 1.0},
        {"from": 12, "to": 7, "distance": 0.7, "traffic": 1.0},
        {"from": 6, "to": 8, "distance": 1.1, "traffic": 1.0},
        {"from": 1, "to": 11, "distance": 1.3, "traffic": 1.2},
        {"from": 11, "to": 8, "distance": 0.9, "traffic": 1.0},
        {"from": 8, "to": 5, "distance": 1.0, "traffic": 1.0},
        {"from": 7, "to": 10, "distance": 0.6, "traffic": 1.0},
        {"from": 9, "to": 10, "distance": 0.5, "traffic": 1.0},
        {"from": 3, "to": 8, "distance": 1.4, "traffic": 1.0},
    ]
    
    graph = {"nodes": nodes, "edges": edges}
    
    with open(GRAPH_FILE, 'w', encoding='utf-8') as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)
    print(f"✓ Grafo criado: {len(nodes)} nós, {len(edges)} arestas")
    
    # ==== FROTA INICIAL ====
    vehicles = [
        {"id": "EV01", "type": "EV", "lat": 41.5505, "lon": -8.4266, "battery": 85.0, "state": "idle", "capacity": 4},
        {"id": "EV02", "type": "EV", "lat": 41.5607, "lon": -8.3989, "battery": 70.0, "state": "idle", "capacity": 4},
        {"id": "EV03", "type": "EV", "lat": 41.5420, "lon": -8.4320, "battery": 45.0, "state": "idle", "capacity": 4},
        {"id": "ICE01", "type": "ICE", "lat": 41.5454, "lon": -8.4260, "battery": 100.0, "state": "idle", "capacity": 4},
        {"id": "ICE02", "type": "ICE", "lat": 41.5539, "lon": -8.4085, "battery": 100.0, "state": "idle", "capacity": 4},
    ]
    
    with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, indent=2, ensure_ascii=False)
    print(f"✓ Frota criada: {len(vehicles)} veículos (3 EV, 2 ICE)")
    
    # ==== FICHEIROS AUXILIARES ====
    with open(PATH_FILE, 'w', encoding='utf-8') as f:
        json.dump([], f)
    
    with open(METRICS_FILE, 'w', encoding='utf-8') as f:
        json.dump({}, f)
    
    print("✓ Ficheiros auxiliares criados")
    print("\n🎉 Setup completo! Sistema pronto a usar.\n")
