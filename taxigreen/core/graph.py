"""
TaxiGreen - Representação do Grafo da Cidade
"""

from typing import Dict, List, Optional, Tuple
import math


class Graph:
    """Representação do grafo da cidade"""
    
    def __init__(self, nodes: dict, edges: list):
        self.nodes = nodes  # {id: {'lat', 'lon', 'name', 'charger', 'fuel'}}
        self.adjacency = {}  # {node_id: {neighbor_id: {'distance', 'traffic'}}}
        
        # Construir adjacências
        for node_id in nodes:
            self.adjacency[node_id] = {}
        
        for edge in edges:
            from_id = edge['from']
            to_id = edge['to']
            distance = edge.get('distance', 1.0)
            traffic = edge.get('traffic', 1.0)
            
            # Grafo não-direcionado
            self.adjacency[from_id][to_id] = {'distance': distance, 'traffic': traffic}
            self.adjacency[to_id][from_id] = {'distance': distance, 'traffic': traffic}
    
    def get_neighbors(self, node_id: int) -> Dict[int, dict]:
        """Retorna vizinhos de um nó"""
        return self.adjacency.get(node_id, {})
    
    def heuristic_euclidean(self, node1: int, node2: int) -> float:
        """Heurística euclidiana entre dois nós"""
        n1 = self.nodes.get(node1)
        n2 = self.nodes.get(node2)
        if not n1 or not n2:
            return 0.0
        
        lat1, lon1 = n1.get('lat'), n1.get('lon')
        lat2, lon2 = n2.get('lat'), n2.get('lon')
        
        if None in (lat1, lon1, lat2, lon2):
            return 0.0
        
        # Conversão aproximada para km
        return math.sqrt((lat1-lat2)**2 + (lon1-lon2)**2) * 111  # 1° ≈ 111km
    
    def _has_station_type(self, node_id: int, station_key: str) -> bool:
        """Verifica se o nó tem estação operacional do tipo especificado"""
        node = self.nodes.get(node_id, {})
        return bool(node.get(station_key, False)) and self.is_station_operational(node_id)
    
    def has_charger(self, node_id: int) -> bool:
        """Verifica se o nó tem carregador operacional"""
        return self._has_station_type(node_id, 'charger')
    
    def has_fuel_station(self, node_id: int) -> bool:
        """Verifica se o nó tem posto de combustível operacional"""
        return self._has_station_type(node_id, 'fuel')
    
    def closest_node_to_coords(self, lat: float, lon: float) -> Optional[int]:
        """Encontra o nó mais próximo de coordenadas"""
        best_node = None
        best_dist = float('inf')
        
        for node_id, node_data in self.nodes.items():
            nlat = node_data.get('lat')
            nlon = node_data.get('lon')
            if nlat is None or nlon is None:
                continue
            
            dist = math.sqrt((lat - nlat)**2 + (lon - nlon)**2)
            if dist < best_dist:
                best_dist = dist
                best_node = node_id
        
        return best_node
    
    def is_station_operational(self, node_id: int) -> bool:
        """Verifica se a estação no nó está operacional"""
        node = self.nodes.get(node_id, {})
        # Verifica ambas as chaves 
        return bool(node.get('station_operational', node.get('operational', True)))
    
    def set_station_operational(self, node_id: int, operational: bool):
        """Define o estado operacional da estação no nó"""
        if node_id in self.nodes:
            self.nodes[node_id]['station_operational'] = bool(operational)
    
    def get_all_stations(self, station_type: str = 'charger') -> List[int]:
        """Retorna lista de IDs de todas as estações de um tipo"""
        stations = []
        for node_id, node_data in self.nodes.items():
            if station_type == 'charger' and node_data.get('charger', False):
                stations.append(node_id)
            elif station_type == 'fuel' and node_data.get('fuel', False):
                stations.append(node_id)
        return stations
    
    def get_edge_traffic(self, from_node: int, to_node: int) -> float:
        """Retorna o multiplicador de tráfego atual de uma aresta"""
        edge = self.adjacency.get(from_node, {}).get(to_node, {})
        return edge.get('traffic', 1.0)
    
    def set_edge_traffic(self, from_node: int, to_node: int, traffic: float):
        """Define o multiplicador de tráfego de uma aresta (bidirecional)"""
        if from_node in self.adjacency and to_node in self.adjacency[from_node]:
            self.adjacency[from_node][to_node]['traffic'] = traffic
        if to_node in self.adjacency and from_node in self.adjacency[to_node]:
            self.adjacency[to_node][from_node]['traffic'] = traffic
    
    def get_random_edge(self) -> Tuple[Optional[int], Optional[int]]:
        """Retorna uma aresta aleatória do grafo"""
        import random
        if not self.adjacency:
            return None, None
        
        from_node = random.choice(list(self.adjacency.keys()))
        neighbors = list(self.adjacency[from_node].keys())
        if not neighbors:
            return None, None
        
        to_node = random.choice(neighbors)
        return from_node, to_node
    
    def get_all_edges(self) -> List[Tuple[int, int]]:
        """Retorna lista de todas as arestas"""
        edges = set()
        for from_node, neighbors in self.adjacency.items():
            for to_node in neighbors.keys():
                # Adicionar apenas uma vez (normalizar ordem)
                edge = tuple(sorted([from_node, to_node]))
                edges.add(edge)
        return list(edges)
