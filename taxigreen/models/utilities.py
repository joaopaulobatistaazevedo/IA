import math


PRIORITY_PREMIUM = 0.8
PRIORITY_URGENT  = 0.6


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


# Fila de pedidos / Priorizações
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


