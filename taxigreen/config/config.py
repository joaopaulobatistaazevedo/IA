"""
TaxiGreen - Configurações Centralizadas
Todos os parâmetros do sistema num único lugar
"""

# ===== PARÂMETROS DE VEÍCULOS =====
MAX_BATTERY = 100.0
CONSUMPTION_PER_KM_EV = 1.0  # % bateria por km
CUSTO_EV_PER_KM = 0.10  # €/km
CUSTO_ICE_PER_KM = 0.25  # €/km
VELOCIDADE_MEDIA = 40.0  # km/h

# Tempos de reabastecimento
RECHARGE_TIME = 15.0  # minutos para recarga completa
REFUEL_TIME = 5.0     # minutos para abastecimento NAO USADO

# Limites de autonomia para decisões automáticas
BATTERY_LOW_THRESHOLD = 25.0  # % - procurar recarga
BATTERY_CRITICAL_THRESHOLD = 10.0  # % - recarga obrigatória
FUEL_LOW_THRESHOLD = 15.0  # % - procurar abastecimento

# ===== PARÂMETROS DE PROCURA =====
# Penalizações
PENALIZACAO_BATTERY_SHORTAGE = 50.0
PENALIZACAO_KM_VAZIO = 2.0  # multiplicador para km sem passageiro
PENALIZACAO_TEMPO_ESPERA = 1.5  # por minuto de espera

# Prioridades de clientes
PRIORITY_PREMIUM_MULTIPLIER = 0.5  # 50% mais importante
PRIORITY_URGENT_MULTIPLIER = 0.3   # 30% mais importante

# Pesos para função objetivo multi-critério
PESO_CUSTO = 0.3
PESO_TEMPO = 0.4
PESO_AMBIENTAL = 0.2
PESO_SATISFACAO = 0.1

# ===== PARÂMETROS DE SIMULAÇÃO =====
SIMULATION_SPEED = 4.0  # 1.0 = tempo real, 2.0 = 2x mais rápido
REQUESTS_PER_HOUR_BASE = 20  # pedidos base por hora
RUSH_HOUR_MULTIPLIER = 2.5   # multiplicador em hora de ponta

# Horários de ponta (formato 24h)
RUSH_HOURS = [
    (7, 9),   # manhã
    (12, 14), # almoço
    (17, 20)  # fim do dia
]

# Distribuição geográfica de pedidos (por zona) NAO USADO
ZONE_DEMAND_WEIGHTS = {
    'centro': 0.4,
    'universidade': 0.25,
    'comercial': 0.2,
    'residencial': 0.15
}

# ===== PARÂMETROS DE AMBIENTE =====
# Emissões de CO2 (g/km)
CO2_EV = 0  # considerando electricidade verde
CO2_ICE = 120


# ===== MÉTRICAS DE AVALIAÇÃO ===== NAO USADO
MAX_WAITING_TIME = 15.0  # minutos - tempo máximo aceitável
TARGET_OCCUPANCY_RATE = 0.75  # 75% - taxa de ocupação ideal
MAX_EMPTY_KM_RATIO = 0.3  # 30% - máximo de km vazios

# ===== CAMINHOS DE FICHEIROS =====
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "interface", "data")
DATA_DIR = os.path.normpath(DATA_DIR)

GRAPH_FILE = os.path.join(DATA_DIR, "graph.json")
VEHICLES_FILE = os.path.join(DATA_DIR, "vehicles.json")
REQUESTS_FILE = os.path.join(DATA_DIR, "requests.json")
PATH_FILE = os.path.join(DATA_DIR, "path.json")
METRICS_FILE = os.path.join(DATA_DIR, "metrics.json")
SIMULATION_STATE_FILE = os.path.join(DATA_DIR, "simulation_state.json")

# ===== LOGGING =====
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = os.path.join(DATA_DIR, "taxigreen.log")

# Condições de tráfego por hora do dia (multiplicador adicional em rush hours)
TRAFFIC_MULTIPLIER_NORMAL = 1.0      # fora de rush hour
TRAFFIC_MULTIPLIER_RUSH = 1.5        # durante rush hour
TRAFFIC_MULTIPLIER_PEAK_RUSH = 1.8   # pico de rush hour (8h, 13h, 18h)


RAIN_DELAY_PER_NODE = 0.5  # minutos adicionais por nó em condições de chuva
RAIN_PROBABILITY = 0.15     # 10% de chance de chover a cada passo de simulação


# ===== FALHAS EM ESTAÇÕES DE RECARGA =====
STATION_FAILURE_PROBABILITY = 0.005  # 0.5% de chance de falha por hora
STATION_REPAIR_TIME = 60.0          # minutos para reparar uma estação falhada
STATION_CHECK_INTERVAL = 10.0        # minutos entre verificações de falhas

# ===== EVENTOS DE TRÁFEGO (ACIDENTES E OBRAS) =====
EVENT_CHECK_INTERVAL = 15.0         # verificar eventos a cada 15 minutos
ACCIDENT_PROBABILITY = 0.01        # 10% de chance de acidente por verificação
ROADWORK_PROBABILITY = 0.005        # 0.5% de chance de obras por verificação

# Duração dos eventos (em minutos)
ACCIDENT_DURATION_MIN = 20.0        # duração mínima de um acidente
ACCIDENT_DURATION_MAX = 60.0        # duração máxima de um acidente
ROADWORK_DURATION_MIN = 60.0        # duração mínima de obras
ROADWORK_DURATION_MAX = 180.0       # duração máxima de obras

# Impacto no tráfego (multiplicadores)
ACCIDENT_TRAFFIC_MULTIPLIER = 2.5   # acidente aumenta tráfego em 2.5x
ROADWORK_TRAFFIC_MULTIPLIER = 1.8   # obras aumentam tráfego em 1.8x
