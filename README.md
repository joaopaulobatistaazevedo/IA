# IA

Projeto de Inteligência Artifical

taxigreen/
│
├── main.py # Ponto de entrada: executa a simulação
|simulation/
        |
        │
        ├── simulation_engine.py        # Coordena toda a simulação
        ├── graph_loader.py             # Carrega o grafo da cidade
        ├── fleet_manager.py            # Gestão da frota
        ├── request_generator.py        # Geração de pedidos
        ├── request_processor.py        # Processamento / matching
        ├── route_executor.py           # Execução de rotas e atualização dos veículos
        ├── maintenance_manager.py      # Manutenção / recarga / abastecimento
        ├── state_persistence.py        # Salvar estado + métricas
        └── report.py                   # Relatório final
        
├── city_graph.py # Representação da cidade (grafo)
├── vehicle.py # Definição dos veículos e comportamento básico
├── search_algorithms.py # Implementações de Dijkstra e A\*
├── simulator.py # Simulação dinâmica e alocação de pedidos
└── config.py # Parâmetros globais e constantes

                 ┌───────────────┐
                 │   main.py     │
                 │---------------│
                 │ + main()      │
                 └───────┬───────┘
                         │
                         ▼
                 ┌───────────────┐
                 │  Simulator    │
                 │(simulator.py) │
                 │---------------│
                 │ + generate_order() │
                 │ + allocate_orders() │
                 │ + update_vehicles() │
                 │ + collect_metrics() │
                 │ + run_simulation()  │
                 └───────┬─────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼

┌───────────────┐ ┌───────────────┐ ┌────────────────┐
│ Vehicle │ │ CityGraph │ │ SearchAlgorithms│
│ (vehicle.py) │ │(city_graph.py)│ │(search_algorithms.py)│
│---------------│ │---------------│ │----------------│
│ + assign_order() ││ + add_node() │ │ + dijkstra() │
│ + move() ││ + add_edge() │ │ + a_star() │
│ - battery_level ││ + load_from_file()│ │ + bfs() (opt)│
│ - position ││ - graph │ │ │
│ - current_order ││ - nodes │ │ │
│ - completed_orders││ │ │ │
└───────────────┘ └───────────────┘ └────────────────┘

Veículo: {id, tipo, autonomia_atual, autonomia_max, capacidade, custo_km, posição, estado}.

Pedido: {id, origem, destino, n_passageiros, horário, prioridade, preferência_ambiental}.

Estação: {id, posição, potências, n_portos, fila}.
