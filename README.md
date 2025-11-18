# TaxiGreen - Sistema Inteligente de Gestão de Frota

## 📋 Índice
- [Descrição do Projeto](#descrição-do-projeto)
- [Formulação do Problema](#formulação-do-problema)
- [Arquitetura do Sistema](#arquitetura-do-sistema)
- [Fluxo de Execução](#fluxo-de-execução)
- [Requisitos Implementados](#requisitos-implementados)
- [Algoritmos de Procura](#algoritmos-de-procura)
- [Funcionalidades Adicionais](#funcionalidades-adicionais)
- [O Que Falta Implementar](#o-que-falta-implementar)
- [Instalação e Execução](#instalação-e-execução)
- [Estrutura de Ficheiros](#estrutura-de-ficheiros)

---

## 📖 Descrição do Projeto

O **TaxiGreen** é um sistema inteligente de gestão de frota heterogénea (veículos elétricos e a combustão) para uma empresa de táxis urbanos. O sistema utiliza algoritmos de procura em grafos para otimizar a alocação de veículos aos pedidos de transporte, considerando múltiplos critérios como custo, tempo, autonomia e impacto ambiental.

### Objetivos Principais
- ✅ Otimizar alocação de veículos EV e ICE a pedidos dinâmicos
- ✅ Minimizar custos operacionais e tempo de resposta
- ✅ Reduzir emissões de CO₂ e km percorridos sem passageiros
- ✅ Garantir gestão de autonomia e recargas/abastecimentos

---

## 🎯 Formulação do Problema

### Estado
Representado pela classe `SystemState` (`systemState.py`):
```python
- vehicles: Dict[str, VehicleState]  # Frota disponível
- requests: Dict[str, RequestState]  # Pedidos pendentes/ativos
- tempo_atual: float                 # Tempo de simulação (min)
- hora_dia: int                      # Hora do dia (0-23)
- condicao_trafego: str             # 'livre', 'moderado', 'congestionado'
```

**Estado Inicial**: Frota em posições iniciais, sem pedidos ativos, t=0

### Ações (Operadores)
Implementadas em `request_processor.py` e `route_executor.py`:
1. **Atribuir veículo a pedido** → `find_best_vehicle_for_request()`
2. **Mover veículo para origem** → Execução de rota calculada
3. **Recolher passageiro** → Mudança de estado
4. **Transportar para destino** → Execução de rota com passageiro
5. **Recarga/Abastecimento** → `maintenance_manager.py`

### Teste Objetivo
- Todos os pedidos atendidos OU
- Tempo de simulação esgotado

### Custo da Solução
Função multi-critério definida em `config.py`:
```python
Score = PESO_CUSTO × custo_total +
        PESO_TEMPO × tempo_total +
        PESO_AMBIENTAL × emissões +
        PENALIZACAO_KM_VAZIO × km_vazios
```

---

## 🏗️ Arquitetura do Sistema

### Módulos Principais

#### 1. **Representação do Grafo** (`graph_search.py`)
- **Classe `Graph`**: Grafo não-direcionado da cidade de Braga
  - 33 nós (localizações, estações de recarga, postos de combustível)
  - Arestas com `distance` e `traffic`
  - Métodos: `get_neighbors()`, `heuristic_euclidean()`, `has_charger()`, `closest_node_to_coords()`

#### 2. **Modelos de Dados**
- **`vehicle.py`**: Classe `VehicleState` (id, tipo, autonomia, posição, estatísticas)
- **`request.py`**: Classe `RequestState` (origem, destino, prioridade, preferência ambiental)
- **`systemState.py`**: Estado global da simulação

#### 3. **Motor de Simulação** (`simulation_engine.py`)
Orquestra todo o fluxo:
```python
SimulationEngine
├── GraphLoader         # Carrega grafo de graph.json
├── FleetManager        # Inicializa frota
├── RequestGenerator    # Gera pedidos dinâmicos
├── RequestProcessor    # Aloca veículos a pedidos
├── RouteExecutor       # Executa rotas calculadas
├── MaintenanceManager  # Gestão de recarga/abastecimento
├── StatePersistence    # Guarda estado em JSON
└── Report              # Relatório final de métricas
```

#### 4. **Interface** (`menu.py`, `server.py`)
- Menu interativo com opções de setup, simulação, visualização
- Servidor HTTP local para visualização do mapa (porta 8000)

---

## 🔄 Fluxo de Execução

### 1️⃣ **Inicialização** (`main.py` → `menu.py`)
```
menu_principal() 
  ├─ Setup (opção 1) → setup_inicial.py
  │   └─ Cria graph.json, vehicles.json, ficheiros auxiliares
  └─ Executar Simulação (opção 2) → simulation_engine.py
```

### 2️⃣ **Configuração da Simulação** (`menu.py:executar_simulacao_automatica()`)
1. **Seleção de algoritmo**: Utilizador escolhe entre A*, UCS, BFS, DFS, Greedy
2. **Parâmetros**: Duração, frequência de pedidos, tempo real ou acelerado
3. **Inicialização da frota**: `FleetManager.initialize_fleet()`

### 3️⃣ **Loop de Simulação** (`simulation_engine.py:run()`)
```python
for cada step de tempo:
    1. Gerar pedidos aleatórios (RequestGenerator)
    2. Processar pedidos pendentes (RequestProcessor)
       ├─ Para cada pedido:
       │   ├─ Encontrar melhor veículo (find_best_vehicle_for_request)
       │   │   ├─ Calcular rota origem→pedido (algoritmo escolhido)
       │   │   ├─ Calcular rota pedido→destino
       │   │   └─ Avaliar score multi-critério
       │   └─ Atribuir veículo (RouteExecutor)
       │       ├─ Imprimir trajeto detalhado
       │       ├─ Executar segmento até origem
       │       ├─ Recolher passageiro
       │       ├─ Executar segmento até destino
       │       └─ Atualizar estatísticas
    3. Verificar necessidade de manutenção (MaintenanceManager)
    4. Persistir estado (StatePersistence → JSON)
```

### 4️⃣ **Persistência de Dados** (`state_persistence.py`)
A cada step, guarda:
- `vehicles.json`: Estado atualizado da frota (inclui `route`)
- `path.json`: Rota ativa para visualização no mapa
- `simulation_state.json`: Estado completo da simulação
- `metrics.json`: Métricas agregadas

### 5️⃣ **Visualização** (`server.py` + interface web)
- Servidor HTTP serve `index.html` com mapa interativo
- Frontend lê `vehicles.json` e `path.json` para mostrar posições e rotas em tempo real

---

## ✅ Requisitos Implementados

### 📍 **Representação como Grafo**
- **Ficheiro**: `setup_inicial.py` (linhas 23-190)
- **Descrição**: 33 nós representando Braga, incluindo:
  - 25 localizações (Sé, UM, BragaParque, Hospital, etc.)
  - 4 estações de recarga (`charger: True`)
  - 4 postos de combustível (`fuel: True`)
- **Arestas**: 80+ conexões com `distance` e `traffic`

### 🔍 **Algoritmos de Procura**

#### Não Informados (`graph_search.py`)
| Algoritmo | Função | Linhas | Características |
|-----------|--------|--------|-----------------|
| **BFS** | `bfs()` | 111-133 | Caminho com menos nós |
| **DFS** | `dfs()` | 136-161 | Com limite de profundidade |
| **UCS** | `uniform_cost_search()` | 164-220 | Dijkstra com gestão de bateria |

#### Informados (`graph_search.py`)
| Algoritmo | Função | Linhas | Características |
|-----------|--------|--------|-----------------|
| **A*** | `a_star()` | 226-290 | Heurística euclidiana + penalização bateria |
| **Greedy** | `greedy_best_first()` | 293-314 | Apenas heurística |

**Seleção**: `menu.py:selecionar_algoritmo()` (linhas 136-158)

### 🚗 **Alocação Inteligente de Veículos**
- **Função**: `find_best_vehicle_for_request()` (`graph_search.py`, linhas 320-393)
- **Critérios**:
  - ✅ Capacidade de passageiros
  - ✅ Autonomia suficiente
  - ✅ Custo operacional (EV: 0.10€/km, ICE: 0.25€/km)
  - ✅ Tempo de espera (km vazios)
  - ✅ Preferência ambiental do cliente
  - ✅ Prioridade do pedido (normal/premium/urgent)
- **Função objetivo**: Score ponderado (`config.py`, linhas 39-42)

### 🔋 **Gestão de Autonomia**
- **Veículos EV**: 
  - Consumo: `1% bateria/km` (`config.py:CONSUMPTION_PER_KM_EV`)
  - Limites: 25% (low), 10% (crítico)
  - Recarga: 15 minutos para carga completa
- **Verificação**: `vehicle.py:precisa_recarga()` + `maintenance_manager.py`
- **Recarga automática**: Quando idle e bateria < 25%, vai à estação mais próxima

### 📊 **Simulação Dinâmica**
- **Geração de pedidos**: `request_generator.py`
  - Taxa base: 20 pedidos/hora (configurável)
  - Multiplicador em hora de ponta: 2.5x
  - Prioridades: 5% urgent, 10% premium (15% em rush hour)
  - 30% preferência ambiental
- **Horários de ponta**: 7-9h, 12-14h, 17-20h (`config.py:RUSH_HOURS`)
- **Tráfego variável**: Multiplicador de tempo por condição

### 📈 **Métricas de Avaliação**
**Ficheiro**: `systemState.py:update_metrics()` + `report.py`

| Métrica | Descrição | Localização |
|---------|-----------|-------------|
| Taxa de sucesso | Completados/Total | `metrics.json` |
| Tempo médio de espera | Avg waiting time | `avg_waiting_time` |
| Taxa de ocupação | Veículos ativos/Total | `fleet_occupancy` |
| Custos totais | Soma de todos os veículos | `total_cost` |
| Emissões CO₂ | ICE: 120g/km, EV: 0g | `total_co2` |
| KM vazios | Ratio sem passageiros | `empty_ratio` |

### 🎯 **Priorização de Pedidos**
- **Função**: `request.py:get_priority_score()`
- **Lógica**:
  ```python
  score = 1.0
  if premium: score *= 0.5  # 50% mais importante
  if urgent:  score *= 0.7  # 30% mais importante
  score += tempo_espera × PENALIZACAO_TEMPO_ESPERA
  ```
- **Ordenação**: Pedidos processados por ordem crescente de score

### 🗺️ **Otimização de Rotas**
- **Minimização de km vazios**: Flag `minimize_empty_km=True` na rota até origem
- **Penalização**: `PENALIZACAO_KM_VAZIO = 2.0` multiplica custo da rota vazia
- **Impressão detalhada**: `route_executor.py:_print_path()` mostra cada nó percorrido

### 💾 **Persistência e Visualização**
- **Estado guardado a cada step**: `state_persistence.py`
- **Visualização web**: `server.py` + mapa Leaflet (frontend)
- **Dados exportados**: JSON com posições, rotas, métricas

---

## 🆕 Funcionalidades Adicionais

### ✅ Implementadas
1. **Comparação de algoritmos**: Utilizador escolhe qual usar
2. **Simulação em tempo real**: Opção de executar com delays realistas
3. **Impressão detalhada de trajetos**: Cada nó percorrido com distâncias
4. **Sistema de logs**: `taxigreen.log` com timestamp de todos os eventos
5. **Gestão automática de manutenção**: Veículos vão a estações quando idle

### 🎁 Sugeridas mas Não Implementadas
- 🔮 **Predição de procura** com padrões históricos
- 📍 **Posicionamento proativo** de veículos em zonas de alta procura
- 👥 **Ride-sharing** para otimizar ocupação
- 🌧️ **Integração meteorológica** (impacto da chuva)
- 💰 **Análise custo-benefício** da expansão da frota elétrica
- 🎁 **Sistema de incentivos** para uso de EVs
- ⏰ **Otimização de turnos** ao longo do dia

---

## ⚠️ O Que Falta Implementar

### 🔴 **Crítico**

#### 1. **Condições Dinâmicas Avançadas**
**Localização**: Criar novo ficheiro `dynamic_conditions.py`
```python
# Falta implementar:
- Mudanças de tráfego em tempo real (atualmente fixo)
- Falhas em estações de recarga (simular indisponibilidade)
- Eventos aleatórios (acidentes, obras, eventos)
```
**Ação**: 
- Adicionar método `update_traffic_conditions()` em `SimulationEngine`
- Modificar `Graph.adjacency` dinamicamente

#### 2. **Rota com Múltiplas Paragens de Recarga**
**Localização**: `graph_search.py:a_star()`
**Problema Atual**: Se bateria for insuficiente, tenta recarregar apenas no nó atual
**Solução Necessária**:
```python
# Implementar A* com múltiplos checkpoints de recarga
# Exemplo: origem → estação1 (recarga) → estação2 (recarga) → destino
```

#### 3. **Validação de Rotas no Frontend**
**Localização**: `state_persistence.py` e frontend
**Problema**: `vehicle.route` pode ter coordenadas None
**Solução**:
```python
# Adicionar validação antes de guardar
coords_path = [
    {'lat': lat, 'lon': lon} 
    for lat, lon in coords 
    if lat is not None and lon is not None
]
```

### 🟡 **Importante**

#### 4. **Testes Unitários**
Criar `tests/test_algorithms.py`:
```python
def test_bfs_simple_path()
def test_a_star_battery_management()
def test_vehicle_allocation()
def test_metrics_calculation()
```

#### 5. **Comparação Quantitativa de Algoritmos**
**Ficheiro**: Criar `analysis/algorithm_comparison.py`
- Executar mesma simulação com cada algoritmo
- Comparar métricas (tempo, custo, CO₂)
- Gerar tabelas e gráficos

#### 6. **Documentação de Decisões**
**Relatório**: Criar secção "Decisões de Implementação"
- Justificar pesos da função objetivo
- Explicar escolha de parâmetros (consumo, velocidade)
- Documentar limitações conhecidas

### 🟢 **Desejável**

#### 7. **Interface Gráfica para Configuração**
- Substituir input() por GUI (Tkinter/PyQt)
- Sliders para parâmetros de simulação

#### 8. **Exportação de Resultados**
```python
# Criar export_metrics.py
def export_to_csv(metrics, filename)
def generate_pdf_report(state, filename)
```

#### 9. **Modo de Comparação Automática**
```python
# Adicionar em menu.py
def comparar_todos_algoritmos():
    for algo in ['a_star', 'ucs', 'bfs', 'dfs']:
        run_simulation(algorithm=algo)
        save_results(algo)
    generate_comparison_report()
```

---

## 🚀 Instalação e Execução

### Requisitos
- Python 3.8+
- Nenhuma dependência externa (apenas bibliotecas padrão)

### Passos

1. **Clonar/Extrair o projeto**
```bash
cd TaxiGreen
```

2. **Executar pela primeira vez**
```bash
python main.py
```

3. **No menu:**
   - **Opção 1**: Setup Inicial (criar grafo e frota) - **OBRIGATÓRIO na 1ª vez**
   - **Opção 2**: Executar Simulação
     - Escolher algoritmo (1-5)
     - Definir duração (ex: 2 horas)
     - Escolher tempo real ou acelerado
   - **Opção 3**: Visualizar Mapa (abre navegador em `localhost:8000`)
   - **Opção 6**: Ver Métricas da última simulação

### Estrutura de Diretórios
```
TaxiGreen/
├── main.py                 # Ponto de entrada
├── models/
│   ├── config.py           # Parâmetros centralizados
│   ├── menu.py             # Interface do utilizador
│   ├── vehicle.py          # Modelo de veículo
│   ├── request.py          # Modelo de pedido
│   ├── systemState.py      # Estado global
│   ├── graph_search.py     # Algoritmos de procura ⭐
│   ├── fleet.py            # Gestão de frota
│   └── setup_inicial.py    # Criação inicial do grafo
├── simulation/
│   ├── simulation_engine.py    # Motor principal ⭐
│   ├── graph_loader.py         # Carregador de grafo
│   ├── fleet_manager.py        # Inicialização de frota
│   ├── request_generator.py    # Geração de pedidos
│   ├── request_processor.py    # Alocação de veículos
│   ├── route_executor.py       # Execução de rotas ⭐
│   ├── maintenance_manager.py  # Gestão de recarga
│   ├── state_persistence.py    # Persistência JSON
│   └── report.py               # Relatório final
├── interface/
│   ├── server.py           # Servidor HTTP
│   ├── index.html          # Mapa web (não fornecido)
│   └── data/               # Ficheiros JSON gerados
│       ├── graph.json
│       ├── vehicles.json
│       ├── path.json
│       ├── metrics.json
│       └── simulation_state.json
└── README.md               # Este ficheiro
```

---

## 📊 Exemplo de Saída

### Console (durante simulação)
```
=== ATRIBUICAO: EV01 -> R0001 ===
 Origem:  Sé de Braga (no 1)
 Destino: Universidade do Minho (no 7)

A CAMINHO DO PASSAGEIRO
TRAJETO ATE O PASSAGEIRO (4 nodos):
   INICIO: Sé de Braga (no 1)
      -> Praça da República (no 2) [+0.6km]
      -> Avenida Central (no 4) [+0.5km]
      -> Hospital de Braga (no 5) [+0.6km]
   Distancia: 1.7km | Tempo: 2.6min | Custo: EUR0.17

PASSAGEIRO A BORDO
TRAJETO ATE O DESTINO (5 nodos):
   INICIO: Hospital de Braga (no 5)
      -> Centro Saúde (no 6) [+0.8km]
      -> Rotunda UM (no 24) [+0.6km]
      -> Universidade do Minho (no 7) [+0.6km]
   FIM: Universidade do Minho (no 7)

R0001 CONCLUIDO por EV01 | 3.7km | 5.5min | EUR0.37
```

### Métricas Finais (`metrics.json`)
```json
{
  "total_requests": 42,
  "completed": 38,
  "rejected": 4,
  "total_km": 156.3,
  "empty_km": 48.2,
  "empty_ratio": 0.308,
  "total_cost": 21.45,
  "total_co2": 1240.0,
  "avg_wait": 3.2,
  "occupancy": 0.714
}
```

---

## 🎓 Avaliação Académica

### Checklist de Entrega

- [x] **Formulação do problema** → Secção "Formulação do Problema"
- [x] **Representação em grafo** → `setup_inicial.py` (33 nós, 80+ arestas)
- [x] **Algoritmos não informados** → BFS, DFS, UCS
- [x] **Algoritmos informados** → A*, Greedy
- [x] **Comparação de estratégias** → Seleção no menu
- [x] **Simulação dinâmica** → Pedidos aleatórios, rush hour, tráfego
- [x] **Métricas quantitativas** → 6 métricas principais
- [ ] **Condições dinâmicas avançadas** → **FALTA**: Falhas, variação de tráfego
- [ ] **Relatório completo** → **EM PROGRESSO**
- [ ] **Código comentado** → **MELHORAR**: Adicionar docstrings

### Pontos Fortes
✅ Arquitetura modular e escalável  
✅ 5 algoritmos implementados e comparáveis  
✅ Gestão realista de bateria e custos  
✅ Visualização em tempo real  
✅ Métricas completas  

### Pontos a Melhorar
⚠️ Falta simulação de falhas de infraestrutura  
⚠️ Tráfego ainda não varia dinamicamente  
⚠️ Testar casos extremos (toda frota sem bateria)  
⚠️ Documentação de decisões de design  

---

## 📞 Contacto e Contribuição

**Grupo**: [Indicar número do grupo]  
**Membros**: [Listar nomes e números]

Para dúvidas ou melhorias, consultar o relatório completo ou o código-fonte comentado.

---

**Universidade do Minho** | Inteligência Artificial 2024/2025 | Licenciatura em Engenharia Informática