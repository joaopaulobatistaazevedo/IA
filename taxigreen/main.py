import sys
import os

# Garantir caminho do projeto
sys.path.append(os.path.join(os.path.dirname(__file__), "models"))

from taxigreen.core.menu import menu_principal

if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\n Programa interrompido. Até breve!")
    except Exception as e:
        print(f"\n Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
