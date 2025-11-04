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

        self.estado = "idle"   # idle, em_servico, a_carregar, a_abastecer, a_andar
        self.tempo_operacao_restante = 0
        self.tempo_recarga_restante = 0
        self.tempo_abastecimento_restante = 0


        # estatísticas
        self.km_percorridos = 0
        self.pedidos_feitos = 0
        
        
        
    def custo_operacao(self, distancia: float) -> float:
        return distancia * self.custo_km
    

    #preciso da distância
    def consumir(self, distancia):
        self.autonomia_atual -= distancia
        self.km_percorridos += distancia

        if self.autonomia_atual < 0:
            self.autonomia_atual = 0


    def precisa_recarregar(self):
        return self.tipo == "eletrico" and self.autonomia_atual < self.autonomia_max * 0.25

    def precisa_abastecer(self):
        return self.tipo == "combustao" and self.autonomia_atual < self.autonomia_max * 0.10
