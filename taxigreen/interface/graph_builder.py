"""
TaxiGreen - Configuração Inicial
Cria os dados base: grafo da cidade e frota de veículos
"""
import json
import os

# Criar pasta para os dados
os.makedirs('data', exist_ok=True)

# ==== GRAFO DA CIDADE (Braga) ====
# Cada nó representa um local importante na cidade
nodes = [
    {"id": 1, "lat": 41.5445, "lon": -8.4201, "name": "Centro"},
    {"id": 2, "lat": 41.5480, "lon": -8.4190, "name": "Praça"},
    {"id": 3, "lat": 41.5510, "lon": -8.4100, "name": "Hospital"},
    {"id": 4, "lat": 41.5550, "lon": -8.4040, "name": "Universidade"},
    {"id": 5, "lat": 41.5580, "lon": -8.3970, "name": "Estação Recarga"},
    {"id": 6, "lat": 41.5610, "lon": -8.3960, "name": "Shopping"},
    {"id": 7, "lat": 41.5590, "lon": -8.4020, "name": "Estádio"},
    {"id": 8, "lat": 41.5560, "lon": -8.4070, "name": "Parque"}
]

# Cada aresta é uma ligação entre dois locais (distância em km)
edges = [
    {"from": 1, "to": 2, "distance": 0.7},
    {"from": 2, "to": 3, "distance": 0.9},
    {"from": 3, "to": 4, "distance": 0.8},
    {"from": 4, "to": 5, "distance": 1.0},
    {"from": 5, "to": 6, "distance": 0.5},
    {"from": 3, "to": 7, "distance": 0.6},
    {"from": 7, "to": 8, "distance": 0.4},
    {"from": 8, "to": 4, "distance": 0.5},
    {"from": 2, "to": 7, "distance": 0.9}
]

# Guardar o grafo
graph = {"nodes": nodes, "edges": edges}
with open('data/graph.json', 'w', encoding='utf-8') as f:
    json.dump(graph, f, indent=2, ensure_ascii=False)

print('✅ Grafo criado: data/graph.json')
print(f'   - {len(nodes)} nós (locais)')
print(f'   - {len(edges)} arestas (ligações)')

# ==== FROTA DE VEÍCULOS ====
vehicles = [
    {
        "id": "EV01",
        "type": "EV",
        "lat": 41.5485,
        "lon": -8.4185,
        "battery": 90,
        "state": "idle"
    },
    {
        "id": "ICE02",
        "type": "ICE",
        "lat": 41.5555,
        "lon": -8.4045,
        "battery": None,
        "state": "idle"
    },
    {
        "id": "EV03",
        "type": "EV",
        "lat": 41.5590,
        "lon": -8.4010,
        "battery": 60,
        "state": "idle"
    }
]

with open('data/vehicles.json', 'w', encoding='utf-8') as f:
    json.dump(vehicles, f, indent=2, ensure_ascii=False)

print('✅ Veículos criados: data/vehicles.json')
print(f'   - {len(vehicles)} veículos na frota')

# ==== CAMINHO VAZIO (será preenchido durante a simulação) ====
with open('data/path.json', 'w') as f:
    json.dump([], f, indent=2)

print('✅ Ficheiro de trajeto criado: data/path.json (vazio)')
print('\n🎉 Configuração completa!')