
import sys
import os

# Adiciona o caminho da pasta interface
sys.path.append(os.path.abspath('../interface'))
from interface.simulate import simulate_movements


def menu():
    while True:
        print("1. Simular viagens")
        print("2. Mostrar mapa")
        print("3. Adicionar veículo")
        print("4. Sair")
        escolha = input("Escolha: ")

        if escolha == "1":
            steps = int(input("Número de movimentos: "))
            simulate_movements(steps)

        elif escolha == "2":
            # função para mostrar mapa POR DEFINIR
            mostrar_mapa()
        elif escolha == "3":
            # função para adicionar veículo ao JSON
            adicionar_veiculo()
        elif escolha == "4":
            break
