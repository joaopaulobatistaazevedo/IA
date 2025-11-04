import sys
import os

# Garantir caminho do projeto
sys.path.append(os.path.join(os.path.dirname(__file__), "models"))

from menu import menu

if __name__ == "__main__":
    menu()
