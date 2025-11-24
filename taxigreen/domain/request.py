from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class RequestState:
    """Estado de um pedido de transporte"""
    id: str
    origem: int  # node id
    destino: int
    passageiros: int
    timestamp: datetime
    prioridade: str = 'normal'  # normal, premium, urgent
    preferencia_ambiental: bool = False
    tempo_max_espera: float = 15.0  # ← NOVO: minutos que o cliente está disposto a esperar
    
    # Estado do pedido
    status: str = 'pending'  # pending, assigned, in_progress, completed, rejected
    veiculo_atribuido: Optional[str] = None
    tempo_espera: float = 0.0  # minutos
    tempo_viagem: float = 0.0
    custo_estimado: float = 0.0
    
    def get_priority_score(self) -> float:
        """Calcula score de prioridade (menor = mais prioritário)"""
        from taxigreen.config.config import PRIORITY_PREMIUM_MULTIPLIER, PRIORITY_URGENT_MULTIPLIER, PENALIZACAO_TEMPO_ESPERA
        
        score = 1.0
        if self.prioridade == 'premium':
            score *= (1 - PRIORITY_PREMIUM_MULTIPLIER)
        if self.prioridade == 'urgent':
            score *= (1 - PRIORITY_URGENT_MULTIPLIER)
        
        # Penalizar tempo de espera
        score += self.tempo_espera * PENALIZACAO_TEMPO_ESPERA
        return score
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'pickup': self.origem,
            'dropoff': self.destino,
            'passengers': self.passageiros,
            'premium': self.prioridade == 'premium',
            'urgent': self.prioridade == 'urgent',
            'eco_preference': self.preferencia_ambiental,
            'status': self.status,
            'time_waiting': round(self.tempo_espera, 2),
            'assigned_to': self.veiculo_atribuido
        }

