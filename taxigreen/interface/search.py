"""
TaxiGreen - Módulo de Visualização
Gere os dados para desenhar no mapa (caminho atual)
"""
import json
from types import SimpleNamespace
from graph_search import _load_and_normalize_graph

GRAPH_FILE = 'data/graph.json'
PATH_FILE = 'data/path.json'

def load_graph_raw():
    """Carrega o grafo cru do ficheiro (JSON)"""
    with open(GRAPH_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_path_to_map(node_ids):
    """
    Converte uma lista de IDs de nós num trajeto desenhável no mapa
    
    Args:
        node_ids: lista de IDs de nós [1, 2, 3, ...]
    """
    graph = _load_and_normalize_graph(GRAPH_FILE)

    # Converter IDs de nós para coordenadas (lat, lon)
    path_coords = []
    for node_id in node_ids:
        node = graph.nodes.get(node_id)
        if node:
            path_coords.append({
                'lat': node.lat,
                'lon': node.lon
            })
    
    # Guardar para o mapa ler
    with open(PATH_FILE, 'w', encoding='utf-8') as f:
        json.dump(path_coords, f, indent=2, ensure_ascii=False)
    
    print(f'✓ Trajeto atualizado: {len(path_coords)} pontos')

# ==== TESTE ====
if __name__ == '__main__':
    print("Teste: Desenhar trajeto de exemplo")
    exemplo_trajeto = []
    # tenta usar um grafo existente para escolher 4 nós por exemplo
    try:
        g = _load_and_normalize_graph(GRAPH_FILE)
        exemplo_trajeto = list(g.nodes.keys())[:4]
    except Exception:
        exemplo_trajeto = [1, 2, 3, 4]
    save_path_to_map(exemplo_trajeto)
    print(f"Trajeto desenhado: {exemplo_trajeto}")
    print("Abra o mapa HTML para visualizar!")
