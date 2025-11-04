from heapq import heappush, heappop
from collections import deque



# BFS (não informada)

def bfs(grafo, start, goal):
    fila = deque([start])
    visitados = {start: None}

    while fila:
        atual = fila.popleft()

        if atual == goal:
            return reconstruir_caminho(visitados, start, goal)

        for v in grafo.nodes[atual].vizinhos.keys():
            if v not in visitados:
                visitados[v] = atual
                fila.append(v)

    return None  



# DFS (não informada)

def dfs(grafo, start, goal):
    pilha = [start]
    visitados = {start: None}

    while pilha:
        atual = pilha.pop()

        if atual == goal:
            return reconstruir_caminho(visitados, start, goal)

        for v in grafo.nodes[atual].vizinhos.keys():
            if v not in visitados:
                visitados[v] = atual
                pilha.append(v)

    return None  



# Uniform Cost Search (Dijkstra)

def ucs(grafo, start, goal):
    pq = [(0, start)]
    custos = {start: 0}
    pais = {start: None}

    while pq:
        custo_atual, atual = heappop(pq)

        if atual == goal:
            return reconstruir_caminho(pais, start, goal), custo_atual

        for v, dist in grafo.nodes[atual].vizinhos.items():
            novo_custo = custo_atual + dist

            if v not in custos or novo_custo < custos[v]:
                custos[v] = novo_custo
                pais[v] = atual
                heappush(pq, (novo_custo, v))

    return None, float("inf")



# Greedy Best-First Search

def greedy_best_first(grafo, start, goal, heuristic):
    pq = [(0, start)]
    visitados = {start: None}

    while pq:
        _, atual = heappop(pq)

        if atual == goal:
            return reconstruir_caminho(visitados, start, goal)

        for v in grafo.nodes[atual].vizinhos.keys():
            if v not in visitados:
                visitados[v] = atual
                h = heuristic(grafo.nodes[v], grafo.nodes[goal])
                heappush(pq, (h, v))

    return None



# A* Search

def a_star(grafo, start, goal, heuristic):
    pq = [(0, start)]
    custos = {start: 0}
    pais = {start: None}

    while pq:
        _, atual = heappop(pq)

        if atual == goal:
            return reconstruir_caminho(pais, start, goal), custos[goal]

        for v, dist in grafo.nodes[atual].vizinhos.items():
            novo_custo = custos[atual] + dist

            if v not in custos or novo_custo < custos[v]:
                custos[v] = novo_custo
                pais[v] = atual
                h = heuristic(grafo.nodes[v], grafo.nodes[goal])
                f = novo_custo + h
                heappush(pq, (f, v))

    return None, float("inf")



# Reconstrução de caminho

def reconstruir_caminho(pais, start, goal):
    caminho = []
    atual = goal
    while atual is not None:
        caminho.append(atual)
        atual = pais[atual]
    caminho.reverse()
    return caminho


#EURISTICS
#funções que estima o custo que falta para chegar ao objetivo.

def heuristica_euclidiana(a, b):
    if a.x is None or b.x is None:
        return 0  
    return ((a.x - b.x)**2 + (a.y - b.y)**2)**0.5


def heuristica_manhattan(a, b):
    if a.x is None or b.x is None:
        return 0
    return abs(a.x - b.x) + abs(a.y - b.y)
