import random
from typing import Dict, Tuple, Optional
from config.config import (
    EVENT_CHECK_INTERVAL,
    ACCIDENT_PROBABILITY,
    ROADWORK_PROBABILITY,
    ACCIDENT_DURATION_MIN,
    ACCIDENT_DURATION_MAX,
    ROADWORK_DURATION_MIN,
    ROADWORK_DURATION_MAX,
    ACCIDENT_TRAFFIC_MULTIPLIER,
    ROADWORK_TRAFFIC_MULTIPLIER
)


class TrafficEvent:
    """Representa um evento de tráfego (acidente ou obra)"""
    
    def __init__(self, event_type: str, edge: Tuple[int, int], 
                 start_time: float, duration: float, traffic_impact: float):
        self.event_type = event_type  # 'accident' ou 'roadwork'
        self.edge = edge  # (node_from, node_to)
        self.start_time = start_time
        self.duration = duration
        self.end_time = start_time + duration
        self.traffic_impact = traffic_impact
        self.original_traffic = 1.0  # será definido ao criar o evento
    
    def is_active(self, current_time: float) -> bool:
        """Verifica se o evento ainda está ativo"""
        return self.start_time <= current_time < self.end_time
    
    def time_remaining(self, current_time: float) -> float:
        """Retorna tempo restante do evento em minutos"""
        return max(0, self.end_time - current_time)


class EventManager:
    """Gerencia eventos de tráfego (acidentes e obras)"""
    
    def __init__(self, graph, nodes_dict, state, log_fn):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.log = log_fn
        
        self.active_events: Dict[Tuple[int, int], TrafficEvent] = {}
        self.last_event_check = 0.0
        
        # Estatísticas
        self.total_accidents = 0
        self.total_roadworks = 0
        self.resolved_accidents = 0
        self.resolved_roadworks = 0
    
    def check_events(self):
        """Verifica e gerencia eventos de tráfego"""
        # Verificar novos eventos periodicamente
        if self.state.tempo_atual - self.last_event_check >= EVENT_CHECK_INTERVAL:
            self._create_random_events()
            self.last_event_check = self.state.tempo_atual
        
        # Resolver eventos que expiraram
        self._resolve_expired_events()
    
    def _create_random_events(self):
        """Cria eventos aleatórios (acidentes ou obras)"""
        # Tentar criar acidente
        if random.random() < ACCIDENT_PROBABILITY:
            self._create_accident()
        
        # Tentar criar obra
        if random.random() < ROADWORK_PROBABILITY:
            self._create_roadwork()
    
    def _create_accident(self):
        """Cria um acidente em aresta aleatória"""
        from_node, to_node = self.graph.get_random_edge()
        
        if from_node is None or to_node is None:
            return
        
        edge = tuple(sorted([from_node, to_node]))
        
        # Não criar evento se já existe um nesta aresta
        if edge in self.active_events:
            return
        
        # Obter tráfego original
        original_traffic = self.graph.get_edge_traffic(from_node, to_node)
        
        # Criar evento
        duration = random.uniform(ACCIDENT_DURATION_MIN, ACCIDENT_DURATION_MAX)
        event = TrafficEvent(
            event_type='accident',
            edge=edge,
            start_time=self.state.tempo_atual,
            duration=duration,
            traffic_impact=ACCIDENT_TRAFFIC_MULTIPLIER
        )
        event.original_traffic = original_traffic
        
        # Aplicar impacto no tráfego
        new_traffic = original_traffic * ACCIDENT_TRAFFIC_MULTIPLIER
        self.graph.set_edge_traffic(from_node, to_node, new_traffic)
        
        # Registrar evento
        self.active_events[edge] = event
        self.total_accidents += 1
        
        # Log
        from_name = self.nodes.get(from_node, {}).get('name', f'Node {from_node}')
        to_name = self.nodes.get(to_node, {}).get('name', f'Node {to_node}')
        self.log(f"[ACCIDENT] Between {from_name} and {to_name} - duration {duration:.0f}min - traffic impact {new_traffic:.2f}x")
    
    def _create_roadwork(self):
        """Cria obras em aresta aleatória"""
        from_node, to_node = self.graph.get_random_edge()
        
        if from_node is None or to_node is None:
            return
        
        edge = tuple(sorted([from_node, to_node]))
        
        # Não criar evento se já existe um nesta aresta
        if edge in self.active_events:
            return
        
        # Obter tráfego original
        original_traffic = self.graph.get_edge_traffic(from_node, to_node)
        
        # Criar evento
        duration = random.uniform(ROADWORK_DURATION_MIN, ROADWORK_DURATION_MAX)
        event = TrafficEvent(
            event_type='roadwork',
            edge=edge,
            start_time=self.state.tempo_atual,
            duration=duration,
            traffic_impact=ROADWORK_TRAFFIC_MULTIPLIER
        )
        event.original_traffic = original_traffic
        
        # Aplicar impacto no tráfego
        new_traffic = original_traffic * ROADWORK_TRAFFIC_MULTIPLIER
        self.graph.set_edge_traffic(from_node, to_node, new_traffic)
        
        # Registrar evento
        self.active_events[edge] = event
        self.total_roadworks += 1
        
        # Log
        from_name = self.nodes.get(from_node, {}).get('name', f'Node {from_node}')
        to_name = self.nodes.get(to_node, {}).get('name', f'Node {to_node}')
        self.log(f"[ROADWORK] Between {from_name} and {to_name} - duration {duration:.0f}min - traffic impact {new_traffic:.2f}x")
    
    def _resolve_expired_events(self):
        """Resolve eventos que expiraram"""
        current_time = self.state.tempo_atual
        expired = []
        
        for edge, event in self.active_events.items():
            if not event.is_active(current_time):
                # Restaurar tráfego original
                from_node, to_node = edge
                self.graph.set_edge_traffic(from_node, to_node, event.original_traffic)
                
                expired.append(edge)
                
                # Atualizar estatísticas
                if event.event_type == 'accident':
                    self.resolved_accidents += 1
                else:
                    self.resolved_roadworks += 1
                
                # Log
                from_name = self.nodes.get(from_node, {}).get('name', f'Node {from_node}')
                to_name = self.nodes.get(to_node, {}).get('name', f'Node {to_node}')
                event_name = 'ACCIDENT' if event.event_type == 'accident' else 'ROADWORK'
                self.log(f"[RESOLVED] {event_name} between {from_name} and {to_name} - traffic restored to {event.original_traffic:.2f}x")
        
        # Remover eventos expirados
        for edge in expired:
            del self.active_events[edge]
    
    def get_event_stats(self) -> dict:
        """Retorna estatísticas sobre eventos"""
        return {
            'total_accidents': self.total_accidents,
            'total_roadworks': self.total_roadworks,
            'resolved_accidents': self.resolved_accidents,
            'resolved_roadworks': self.resolved_roadworks,
            'active_events': len(self.active_events),
            'current_events': [
                {
                    'type': event.event_type,
                    'edge': event.edge,
                    'from': self.nodes.get(event.edge[0], {}).get('name', f'Node {event.edge[0]}'),
                    'to': self.nodes.get(event.edge[1], {}).get('name', f'Node {event.edge[1]}'),
                    'time_remaining': event.time_remaining(self.state.tempo_atual),
                    'traffic_impact': event.traffic_impact
                }
                for event in self.active_events.values()
            ]
        }