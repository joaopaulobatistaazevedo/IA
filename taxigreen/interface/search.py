"""
TaxiGreen - Módulo de Visualização
Gere os dados para desenhar no mapa (caminho atual)
"""
import json

GRAPH_FILE = 'data/graph.json'
PATH_FILE = 'data/path.json'

def load_graph():
    """Carrega o grafo do ficheiro"""
    with open(GRAPH_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_path_to_map(node_ids):
    """
    Converte uma lista de IDs de nós num trajeto desenhável no mapa
    
    Args:
        node_ids: lista de IDs de nós [1, 2, 3, ...]
    
    Exemplo:
        save_path_to_map([1, 2, 3])  # desenha linha de Centro -> Praça -> Hospital
    """
    graph = load_graph()
    
    # Converter IDs de nós para coordenadas (lat, lon)
    path_coords = []
    for node_id in node_ids:
        # Encontrar o nó no grafo
        node = next((n for n in graph['nodes'] if n['id'] == node_id), None)
        if node:
            path_coords.append({
                'lat': node['lat'],
                'lon': node['lon']
            })
    
    # Guardar para o mapa ler
    with open(PATH_FILE, 'w') as f:
        json.dump(path_coords, f, indent=2)
    
    print(f'✓ Trajeto atualizado: {len(path_coords)} pontos')

# ==== TESTE ====
if __name__ == '__main__':
    print("Teste: Desenhar trajeto de exemplo")
    
    # Exemplo: caminho do Centro (1) -> Praça (2) -> Hospital (3) -> Universidade (4)
    exemplo_trajeto = [1, 2, 3, 4]
    save_path_to_map(exemplo_trajeto)
    
    print(f"Trajeto desenhado: {exemplo_trajeto}")
    print("Abra o mapa HTML para visualizar!")
