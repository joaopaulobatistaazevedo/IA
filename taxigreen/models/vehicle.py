class Vehicle:
    def __init__(self, id, tipo, autonomia_max, custo_km,tempo_reabastecimento, capacidade,velocidade, posicao):
        self.id = id
        self.tipo = tipo  # 'eletrico' ou 'combustao'
        self.autonomia_max = autonomia_max  # autonomia total
        self.autonomia_atual = autonomia_max  # muda ao longo da simulação
        self.custo_km = custo_km
        self.tempo_reabastecimento = tempo_reabastecimento 
        self.capacidade = capacidade
        self.velocidade = velocidade
        self.posicao = posicao  # id do local (nó do grafo)
        self.disponivel = True
        self.passageiros = 0

        # estatísticas
        self.km_percorridos = 0
        self.pedidos_feitos = 0
        
        
        
    def custo_operacao(self, distancia: float) -> float:
        return distancia * self.custo_km