"""
TaxiGreen - Representação do Estado do Sistema
Define a estrutura completa do estado para procura
"""

from dataclasses import dataclass,field
from typing import List, Dict,Optional

@dataclass
class VehicleState:
    """Estado de um veículo"""
    id: str
    tipo: str  # 'EV' ou 'ICE'
    node_atual: int
    lat: float
    lon: float
    autonomia: float  # % para EV, litros para ICE
    capacidade: int
    passageiros_atuais: int = 0
    estado: str = 'idle'  # idle, em_rota, com_passageiro, a_carregar
    destino: Optional[int] = None
    pedido_atribuido: Optional[str] = None
    route: List[Dict[str, float]] = field(default_factory=list)  # -> lista de { 'lat':..., 'lon':... }
    
    # Estatísticas
    km_percorridos: float = 0.0
    km_vazios: float = 0.0
    pedidos_completados: int = 0
    tempo_operacao: float = 0.0  # minutos
    custo_total: float = 0.0
    co2_emitido: float = 0.0
    
    def precisa_recarga(self) -> bool:
        """Verifica se precisa de recarga/abastecimento"""
        from taxigreen.config.config import BATTERY_LOW_THRESHOLD, FUEL_LOW_THRESHOLD
        if self.tipo == 'EV':
            return self.autonomia < BATTERY_LOW_THRESHOLD
        else:
            return self.autonomia < FUEL_LOW_THRESHOLD
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'type': self.tipo,
            'lat': self.lat,
            'lon': self.lon,
            'battery': self.autonomia if self.tipo == 'EV' else None,
            'node': self.node_atual,
            'state': self.estado,
            'passengers': self.passageiros_atuais,
            'route': self.route,
            'stats': {
                'km_total': round(self.km_percorridos, 2),
                'km_empty': round(self.km_vazios, 2),
                'requests': self.pedidos_completados,
                'cost': round(self.custo_total, 2),
                'co2': round(self.co2_emitido, 2)
            }
        }