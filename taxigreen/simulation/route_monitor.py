# File: taxigreen/simulation/route_monitor.py
"""
Monitoramento e recalculamento dinâmico de rotas
Detecta quando veículos em rota precisam de recalcular devido a eventos de tráfego
"""

from typing import List, Optional, Set, Tuple
from core.search_algorithms import SearchResult, a_star, greedy_best_first, uniform_cost_search
from core.vehicle_allocation import find_best_vehicle_for_request


class RouteMonitor:
    """
    Monitora veículos em rota e recalcula rotas quando necessário
    devido a novos eventos de tráfego (acidentes, obras)
    """
    
    def __init__(self, graph, nodes_dict, state, event_manager, log_fn, config):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.event_manager = event_manager
        self.log = log_fn
        self.config = config
        
        # Guardar últimos eventos conhecidos por veículo
        self.last_known_events = {}  # {vehicle_id: set(edges_with_events)}
        
        # Estatísticas
        self.total_reroutes = 0
        self.total_checks = 0
        self.routes_improved = 0
        self.routes_kept = 0
    
    def check_vehicles_in_route(self):
        """
        Verifica todos os veículos em rota e recalcula se necessário
        Chamado a cada passo da simulação
        """
        self.total_checks += 1
        
        # Obter eventos ativos atuais
        active_events = self.event_manager.active_events
        
        # Verificar cada veículo em rota
        for vehicle in self.state.vehicles.values():
            if vehicle.estado != 'em_rota':
                continue
            
            # Obter o pedido atribuído
            request = self.state.requests.get(vehicle.pedido_atribuido)
            if not request or request.status != 'assigned':
                continue
            
            # Verificar se há novos eventos que possam afetar este veículo
            if self._should_recalculate(vehicle, active_events):
                self._recalculate_route(vehicle, request, active_events)
    
    def _should_recalculate(self, vehicle, active_events: dict) -> bool:
        """
        Decide se deve recalcular a rota do veículo
        
        Recalcula se:
        1. Há novos eventos que o veículo não conhecia
        2. Algum evento afeta a rota planejada do veículo
        """
        vehicle_id = vehicle.id
        
        # Obter eventos conhecidos pelo veículo
        known_events = self.last_known_events.get(vehicle_id, set())
        
        # Obter eventos atuais
        current_events = set(active_events.keys())
        
        # Há novos eventos?
        new_events = current_events - known_events
        
        if not new_events:
            return False
        
        # Verificar se algum novo evento afeta a rota do veículo
        vehicle_route_nodes = self._get_route_nodes(vehicle)
        
        for event_edge in new_events:
            # Verificar se a aresta do evento está na rota
            if self._edge_in_route(event_edge, vehicle_route_nodes):
                self.log(f"[ROUTE MONITOR] {vehicle_id}: Novo evento detectado na rota planejada")
                return True
        
        return False
    
    def _get_route_nodes(self, vehicle) -> List[int]:
        """
        Extrai os IDs dos nós da rota do veículo
        A rota está armazenada como coordenadas, precisamos reconstruir os nós
        """
        if not vehicle.route:
            return []
        
        # Reconstruir lista de nós a partir das coordenadas
        route_nodes = []
        for coord in vehicle.route:
            # Encontrar o nó mais próximo destas coordenadas
            node_id = self._find_node_by_coords(coord['lat'], coord['lon'])
            if node_id and (not route_nodes or node_id != route_nodes[-1]):
                route_nodes.append(node_id)
        
        return route_nodes
    
    def _find_node_by_coords(self, lat: float, lon: float, tolerance: float = 0.0001) -> Optional[int]:
        """Encontra um nó pelas suas coordenadas"""
        for node_id, node_data in self.nodes.items():
            node_lat = node_data.get('lat')
            node_lon = node_data.get('lon')
            
            if node_lat is None or node_lon is None:
                continue
            
            # Verificar se as coordenadas são aproximadamente iguais
            if abs(node_lat - lat) < tolerance and abs(node_lon - lon) < tolerance:
                return node_id
        
        return None
    
    def _edge_in_route(self, edge: Tuple[int, int], route_nodes: List[int]) -> bool:
        """
        Verifica se uma aresta está na rota
        """
        if len(route_nodes) < 2:
            return False
        
        edge_set = set(edge)
        
        for i in range(len(route_nodes) - 1):
            route_edge = {route_nodes[i], route_nodes[i + 1]}
            if route_edge == edge_set:
                return True
        
        return False
    
    def _recalculate_route(self, vehicle, request, active_events):
        """
        Recalcula a rota do veículo
        """
        self.log(f"[REROUTING] {vehicle.id}: Recalculando rota devido a eventos de trafego...")
        
        # Obter algoritmo de busca
        algorithm = self.config.get('search_algorithm', 'a_star')
        
        search_functions = {
            'a_star': a_star,
            'greedy_best_first': greedy_best_first,
            'uniform_cost_search': uniform_cost_search
        }
        search_func = search_functions.get(algorithm, a_star)
        
        # Calcular nova rota do nó atual até o destino
        traffic_mult = self.state.get_traffic_multiplier()
        
        # Determinar destino baseado no status da viagem
        if vehicle.passageiros_atuais > 0:
            # Já tem passageiro, ir para o destino final
            goal = request.destino
            is_pickup = False
            self.log(f"[REROUTING] {vehicle.id}: Recalculando rota ate destino (node {goal})")
        else:
            # Ainda vai buscar o passageiro
            goal = request.origem
            is_pickup = True
            self.log(f"[REROUTING] {vehicle.id}: Recalculando rota ate pickup (node {goal})")
        
        # Calcular nova rota
        if algorithm in ['bfs', 'dfs']:
            # Algoritmos simples não consideram tráfego
            self.log(f"[REROUTING] {vehicle.id}: Algoritmo {algorithm} nao suporta rerouting dinamico")
            return
        
        new_route = search_func(
            self.graph,
            vehicle.node_atual,
            goal,
            vehicle.tipo,
            vehicle.autonomia,
            minimize_empty_km=is_pickup,
            is_raining=self.state.a_chover,
            traffic_multiplier=traffic_mult
        )
        
        if not new_route:
            self.log(f"[REROUTING] {vehicle.id}: FALHOU - Sem rota alternativa disponivel")
            return
        
        # Comparar nova rota com a antiga
        old_time = self._estimate_remaining_time(vehicle, request)
        new_time = new_route.time
        
        time_saved = old_time - new_time
        
        if time_saved > 0.5:  # Só muda se economizar mais de 0.5 minutos
            self.log(f"[REROUTING] {vehicle.id}: APLICADO - Nova rota mais rapida")
            self.log(f"  Tempo antigo estimado: {old_time:.1f}min")
            self.log(f"  Tempo nova rota:       {new_time:.1f}min")
            self.log(f"  Economia de tempo:     {time_saved:.1f}min ({time_saved/old_time*100:.1f}%)")
            
            # Atualizar rota do veículo
            self._update_vehicle_route(vehicle, new_route, request, is_pickup)
            
            self.total_reroutes += 1
            self.routes_improved += 1
        else:
            self.log(f"[REROUTING] {vehicle.id}: MANTIDO - Rota atual ainda e otima")
            self.log(f"  Tempo atual:  {old_time:.1f}min")
            self.log(f"  Tempo nova:   {new_time:.1f}min")
            self.log(f"  Diferenca:    {abs(time_saved):.1f}min (nao compensa mudar)")
            self.routes_kept += 1
        
        # Atualizar eventos conhecidos
        self.last_known_events[vehicle.id] = set(active_events.keys())
    
    def _estimate_remaining_time(self, vehicle, request) -> float:
        """
        Estima o tempo restante com a rota atual
        (simplificado - assume velocidade média e tráfego médio)
        """
        # Obter rota atual como lista de nós
        route_nodes = self._get_route_nodes(vehicle)
        
        if len(route_nodes) < 2:
            return 0.0
        
        # Calcular tempo estimado atravessando cada aresta
        total_time = 0.0
        
        from config.config import VELOCIDADE_MEDIA
        
        for i in range(len(route_nodes) - 1):
            from_node = route_nodes[i]
            to_node = route_nodes[i + 1]
            
            # Obter dados da aresta
            neighbors = self.graph.get_neighbors(from_node)
            edge_data = neighbors.get(to_node, {})
            
            distance = edge_data.get('distance', 1.0)
            traffic = edge_data.get('traffic', 1.0)
            
            # Calcular tempo desta aresta
            edge_time = (distance / VELOCIDADE_MEDIA) * 60 * traffic
            total_time += edge_time
        
        return total_time
    
    def _update_vehicle_route(self, vehicle, new_route: SearchResult, request, is_pickup: bool):
        """
        Atualiza a rota do veículo com o novo caminho
        """
        # Se está indo buscar, precisa adicionar o trajeto até o destino depois
        if is_pickup:
            # Calcular também a rota do pickup ao destino
            traffic_mult = self.state.get_traffic_multiplier()
            
            algorithm = self.config.get('search_algorithm', 'a_star')
            search_functions = {
                'a_star': a_star,
                'greedy_best_first': greedy_best_first,
                'uniform_cost_search': uniform_cost_search
            }
            search_func = search_functions.get(algorithm, a_star)
            
            to_dest = search_func(
                self.graph,
                request.origem,
                request.destino,
                vehicle.tipo,
                new_route.battery_after,
                minimize_empty_km=False,
                is_raining=self.state.a_chover,
                traffic_multiplier=traffic_mult
            )
            
            if to_dest:
                # Combinar os dois caminhos
                full_path = new_route.path + to_dest.path[1:]  # evitar duplicação
            else:
                full_path = new_route.path
        else:
            # Já tem passageiro, só precisa do caminho até o destino
            full_path = new_route.path
        
        # Converter para coordenadas
        coords_path = []
        for node_id in full_path:
            node = self.nodes.get(node_id, {})
            lat = node.get('lat')
            lon = node.get('lon')
            if lat is not None and lon is not None:
                coords_path.append({'lat': lat, 'lon': lon})
        
        # Atualizar veículo
        vehicle.route = coords_path
        self.state.active_path = coords_path
        
        # Persistir mudanças
        try:
            from infraestructure.state_persistence import StatePersistence
            StatePersistence(self.state).save()
        except Exception as e:
            self.log(f"[REROUTING] Warning: Erro ao salvar estado: {e}")
    
    def get_stats(self) -> dict:
        """Retorna estatísticas de rerouting"""
        return {
            'total_checks': self.total_checks,
            'total_reroutes': self.total_reroutes,
            'routes_improved': self.routes_improved,
            'routes_kept': self.routes_kept,
            'reroute_rate': (self.total_reroutes / max(1, self.total_checks)) * 100
        }