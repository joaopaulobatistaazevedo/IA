from taxigreen.config.config import CO2_ICE


class RouteExecutor:
    def __init__(self, graph, nodes_dict, state, log_fn):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.log = log_fn
    
    def execute_assignment(self, req, vehicle, plan):
        """
        Executa a atribuição de um veículo a um pedido
        Imprime os nodos que serão percorridos
        """
        self.log("")
        self.log("=" * 80)
        self.log(f" ATRIBUICAO: {vehicle.id} -> {req.id}")
        self.log("=" * 80)
        
        origem_name = self.nodes.get(req.origem, {}).get('name', f'No {req.origem}')
        destino_name = self.nodes.get(req.destino, {}).get('name', f'No {req.destino}')
        
        self.log(f" Origem:  {origem_name} (no {req.origem})")
        self.log(f" Destino: {destino_name} (no {req.destino})")
        self.log(f" Passageiros: {req.passageiros}")
        self.log("")
        
        req.status = 'assigned'
        req.veiculo_atribuido = vehicle.id
        vehicle.estado = 'em_rota'
        vehicle.pedido_atribuido = req.id
        
        # FASE 1: IR BUSCAR O PASSAGEIRO
        to_pickup = plan['to_pickup']
        
        self.log("A CAMINHO DO PASSAGEIRO")
        
        self._print_path(to_pickup.path, "ate o passageiro")
        
        self.log(f" Distancia: {to_pickup.distance:.1f}km")
        self.log(f" Tempo:     {to_pickup.time:.1f}min")
        self.log(f" Custo:     EUR{to_pickup.cost:.2f}")
        self.log(f" Bateria apos: {to_pickup.battery_after:.1f}%")
        
        self._execute_segment(vehicle, to_pickup, empty=True)
        
        # PICKUP
        vehicle.estado = 'com_passageiro'
        vehicle.passageiros_atuais = req.passageiros
        req.status = 'in_progress'
        
        self.log(" Passageiro(s) a bordo")
        
        # FASE 2: LEVAR AO DESTINO
        to_dest = plan['to_dest']
        full_node_path = []
        if to_pickup.path:
            full_node_path.extend(to_pickup.path)
        if to_dest.path:
            if full_node_path and full_node_path[-1] == to_dest.path[0]:
                # evitar duplicação do nodo de pickup
                full_node_path.extend(to_dest.path[1:])
            else:
                full_node_path.extend(to_dest.path)

        # Converter nodos para coordenadas {lat, lon}
        coords_path = []
        for node_id in full_node_path:
            node = self.nodes.get(node_id, {})
            lat = node.get('lat')
            lon = node.get('lon')
            if lat is not None and lon is not None:
                coords_path.append({'lat': lat, 'lon': lon})

        # Atribuir rota ao veículo e ao estado global (frontend irá ler estes ficheiros)
        vehicle.route = coords_path
        # Guarda também na state para ser persistido como path.json
        self.state.active_path = coords_path
        
        self.log("PASSAGEIRO A BORDO")
        
        self._print_path(to_dest.path, "ate o destino")
        
        self.log(f" Distancia: {to_dest.distance:.1f}km")
        self.log(f" Tempo:     {to_dest.time:.1f}min")
        self.log(f" Custo:     EUR{to_dest.cost:.2f}")
        self.log(f" Bateria apos: {to_dest.battery_after:.1f}%")
        
        self._execute_segment(vehicle, to_dest, empty=False)
        
        self._finish(req, vehicle, to_pickup, to_dest, plan)
    
    def _print_path(self, path, description):
        """
        Imprime o caminho completo com nomes dos nodos
        """
        if not path or len(path) < 2:
            self.log(f"Caminho vazio ou invalido {description}")
            return
        
        self.log(f"TRAJETO {description.upper()} ({len(path)} nodos):")
        self.log("")
        
        for i, node_id in enumerate(path):
            node_data = self.nodes.get(node_id, {})
            node_name = node_data.get('name', f'No {node_id}')
            
            # Etiquetas de tipos de nodos
            if node_data.get('charger'):
                type_label = " [CARREGADOR]"
            elif node_data.get('fuel'):
                type_label = " [COMBUSTIVEL]"
            else:
                type_label = ""
            
            if i == 0:
                self.log(f"   INICIO: {node_name} (no {node_id}){type_label}")
            elif i == len(path) - 1:
                self.log(f"   FIM:    {node_name} (no {node_id}){type_label}")
            else:
                prev_node = path[i - 1]
                neighbors = self.graph.get_neighbors(prev_node)
                edge_info = neighbors.get(node_id, {})
                distance = edge_info.get('distance', 1.0)
                
                self.log(f"      -> {node_name} (no {node_id}){type_label} [+{distance:.1f}km]")
        
        self.log("")
        
        total_distance = 0
        for i in range(len(path) - 1):
            neighbors = self.graph.get_neighbors(path[i])
            edge_info = neighbors.get(path[i + 1], {})
            total_distance += edge_info.get('distance', 1.0)
        
        self.log(f"   Distancia total calculada: {total_distance:.1f}km")
    
    def _execute_segment(self, vehicle, result, empty):
        """
        Executa um segmento do trajeto
        """
        vehicle.autonomia = result.battery_after
        vehicle.km_percorridos += result.distance
        
        if empty:
            vehicle.km_vazios += result.distance
        
        vehicle.custo_total += result.cost
        
        if vehicle.tipo == 'ICE':
            co2 = result.distance * CO2_ICE
            vehicle.co2_emitido += co2
        
        last_node_id = result.path[-1]
        vehicle.node_atual = last_node_id
        
        node_data = self.nodes.get(last_node_id, {})
        vehicle.lat = node_data.get('lat', vehicle.lat)
        vehicle.lon = node_data.get('lon', vehicle.lon)
        
        self.state.tempo_atual += result.time
    
    def _finish(self, req, vehicle, to_pickup, to_dest, plan):
        """
        Finaliza a viagem e imprime resumo
        """
        req.status = "completed"
        req.tempo_viagem = to_dest.time
        req.custo_estimado = plan.get('total_cost', to_pickup.cost + to_dest.cost)
        
        vehicle.estado = 'idle'
        vehicle.passageiros_atuais = 0
        vehicle.pedido_atribuido = None
        vehicle.pedidos_completados += 1
        
        self.state.completed_requests += 1
        
        total_km = to_pickup.distance + to_dest.distance
        empty_km = to_pickup.distance
        total_time = to_pickup.time + to_dest.time
        total_cost = to_pickup.cost + to_dest.cost
        
        self.log("")
        self.log("RESUMO DA VIAGEM")
        self.log("-" * 80)
        self.log(f" Pedido:              {req.id}")
        self.log(f" Veiculo:             {vehicle.id} ({vehicle.tipo})")
        self.log("-" * 80)
        self.log(f" KM totais:           {total_km:.1f}km")
        self.log(f" KM vazios:           {empty_km:.1f}km ({empty_km/total_km*100:.1f}%)")
        self.log(f" Tempo total:         {total_time:.1f}min")
        self.log(f" Custo:               EUR{total_cost:.2f}")
        self.log(f" Bateria final:       {vehicle.autonomia:.1f}%")
        self.log("-" * 80)
        self.log(f" Estatisticas acumuladas do veiculo:")
        self.log(f"    Viagens completadas:  {vehicle.pedidos_completados}")
        self.log(f"    KM total acumulado:   {vehicle.km_percorridos:.1f}km")
        self.log(f"    KM vazio acumulado:   {vehicle.km_vazios:.1f}km")
        self.log(f"    Custo total:          EUR{vehicle.custo_total:.2f}")
        
        if vehicle.tipo == 'ICE':
            self.log(f"    CO2 emitido:          {vehicle.co2_emitido:.0f}g")
        else:
            self.log("    CO2 emitido:          0g (veiculo eletrico)")
        
        self.log("-" * 80)
        self.log("")
        
        self.log(f"{req.id} CONCLUIDO por {vehicle.id} | "
                 f"{total_km:.1f}km | "
                 f"{total_time:.1f}min | "
                 f"EUR{total_cost:.2f}")
        self.log("")
