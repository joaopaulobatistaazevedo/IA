from graph_search import a_star, heuristica

def update_vehicle(self, vehicle):
    
    if vehicle.estado == "a_carregar":
        vehicle.tempo_recarga_restante -= 1
        if vehicle.tempo_recarga_restante <= 0:
            vehicle.estado = "idle"
            vehicle.autonomia_atual = vehicle.autonomia_max
        return

    # Está a abastecer?
    if vehicle.estado == "a_abastecer":
        vehicle.tempo_abastecimento_restante -= 1
        if vehicle.tempo_abastecimento_restante <= 0:
            vehicle.estado = "idle"
            vehicle.autonomia_atual = vehicle.autonomia_max
        return

    # Está a fazer uma viagem?
    if vehicle.estado == "em_servico":
        vehicle.tempo_operacao_restante -= 1
        if vehicle.tempo_operacao_restante <= 0:
            vehicle.estado = "idle"
            vehicle.disponivel = True
            vehicle.pedidos_feitos += 1
        return


def iniciar_recarga(self, vehicle):
        station = self.get_nearest_charging_station(vehicle.posicao)
        _, distancia = a_star(self.grafo, vehicle.posicao, station, heuristica)
        vehicle.posicao = station
        vehicle.consumir(distancia)

        vehicle.estado = "a_carregar"
        vehicle.disponivel = False
        vehicle.tempo_recarga_restante = vehicle.tempo_reabastecimento


def iniciar_abastecimento(self, vehicle):
        posto = self.get_nearest_fuel_station(vehicle.posicao)
        _, distancia = a_star(self.grafo, vehicle.posicao, posto, heuristica)
        vehicle.posicao = posto
        vehicle.consumir(distancia)

        vehicle.estado = "a_abastecer"
        vehicle.disponivel = False
        vehicle.tempo_abastecimento_restante = vehicle.tempo_reabastecimento


    
    #atualização a cada segundo? Não sei se isto faz sentido
def passo(self):
        self.tempo += 1

        # atualizar todos os veículos
        for v in self.fleet.veiculos:
            self.update_vehicle(v)

        # chegada de novos pedidos
            self.processar_pedidos()

        # gerir trânsito dinâmico (opcional)
            self.atualizar_trafego()

