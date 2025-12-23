"""
TaxiGreen - Estado Global do Sistema
Define a estrutura completa do estado para simulação
"""

from dataclasses import dataclass, field
from typing import Dict, List
import json

from domain.vehicle import VehicleState
from domain.request import RequestState


@dataclass
class SystemState:
    """Estado global do sistema TaxiGreen"""
    vehicles: Dict[str, VehicleState] = field(default_factory=dict)
    requests: Dict[str, RequestState] = field(default_factory=dict)
    tempo_atual: float = 0.0  # minutos desde início da simulação
    hora_dia: int = 8  # hora do dia (0-23)
    condicao_trafego: str = 'moderado'
    active_path: List[Dict[str, float]] = field(default_factory=list)
    a_chover: bool = False  # Indica se está a chover
    
    # Métricas agregadas
    total_requests: int = 0
    completed_requests: int = 0
    rejected_requests: int = 0
    total_km: float = 0.0
    total_empty_km: float = 0.0
    total_cost: float = 0.0
    total_co2: float = 0.0
    avg_waiting_time: float = 0.0
    fleet_occupancy: float = 0.0
    station_failures_count: int = 0
    station_repairs_count: int = 0
    total_accidents: int = 0
    total_roadworks: int = 0
    
    def is_rush_hour(self) -> bool:
        """Verifica se está em hora de ponta"""
        from config.config import RUSH_HOURS
        for inicio, fim in RUSH_HOURS:
            if inicio <= self.hora_dia < fim:
                return True
        return False
    
    def get_available_vehicles(self) -> List[VehicleState]:
        """Retorna veículos disponíveis (idle ou em_rota sem passageiro)"""
        return [v for v in self.vehicles.values() if v.estado in ['idle', 'em_rota']]
    
    def get_pending_requests(self) -> List[RequestState]:
        """Retorna pedidos pendentes ordenados por prioridade"""
        pending = [r for r in self.requests.values() if r.status == 'pending']
        return sorted(pending, key=lambda r: r.get_priority_score())
    
    def update_metrics(self):
        """Atualiza métricas agregadas"""
        self.total_km = sum(v.km_percorridos for v in self.vehicles.values())
        self.total_empty_km = sum(v.km_vazios for v in self.vehicles.values())
        self.total_cost = sum(v.custo_total for v in self.vehicles.values())
        self.total_co2 = sum(v.co2_emitido for v in self.vehicles.values())
        
        completed = [r for r in self.requests.values() if r.status == 'completed']
        if completed:
            self.avg_waiting_time = sum(r.tempo_espera for r in completed) / len(completed)
        
        # Taxa de ocupação: veículos ocupados / total de veículos
        occupied = sum(1 for v in self.vehicles.values() if v.estado in ['com_passageiro', 'em_rota'])
        self.fleet_occupancy = occupied / len(self.vehicles) if self.vehicles else 0.0
    
    def to_dict(self) -> dict:
        """Exporta estado para JSON"""
        # Atualiza métricas antes de exportar
        self.update_metrics()
        
        return {
            'time': round(self.tempo_atual, 2),
            'hour': self.hora_dia,
            'traffic': self.condicao_trafego,
            'vehicles': [v.to_dict() for v in self.vehicles.values()],
            'requests': [r.to_dict() for r in self.requests.values()],
            'active_path': self.active_path,
            'metrics': {
                'total_requests': self.total_requests,
                'completed': self.completed_requests,
                'rejected': self.rejected_requests,
                'total_km': round(self.total_km, 2),
                'empty_km': round(self.total_empty_km, 2),
                'empty_ratio': round(self.total_empty_km / self.total_km if self.total_km > 0 else 0, 3),
                'total_cost': round(self.total_cost, 2),
                'total_co2': round(self.total_co2, 2),
                'avg_wait': round(self.avg_waiting_time, 2),
                'occupancy': round(self.fleet_occupancy, 3),
                'station_failures': self.station_failures_count,
                'station_repairs': self.station_repairs_count,
                'total_accidents': self.total_accidents,
                'total_roadworks': self.total_roadworks
            }
        }
    
    def save_to_file(self, filepath: str):
        """Guarda estado em ficheiro JSON"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    def get_traffic_multiplier(self) -> float:
        """Retorna multiplicador de tráfego baseado na hora do dia"""
        from config.config import TRAFFIC_MULTIPLIER_NORMAL, TRAFFIC_MULTIPLIER_RUSH, TRAFFIC_MULTIPLIER_PEAK_RUSH
    
        if not self.is_rush_hour():
            return TRAFFIC_MULTIPLIER_NORMAL
    
        # Horas de pico dentro das rush hours
        peak_hours = [8, 13, 18]
        if self.hora_dia in peak_hours:
            return TRAFFIC_MULTIPLIER_PEAK_RUSH
    
        return TRAFFIC_MULTIPLIER_RUSH

    def is_raining(self) -> bool:
        """Determina se está a chover baseado em probabilidade"""
        import random
        from config.config import RAIN_PROBABILITY
        
        return random.random() < RAIN_PROBABILITY