"""
Módulo para carregar e gerir pedidos predefinidos de ficheiros JSON
"""
import json
import os
from datetime import datetime
from typing import List, Optional, Tuple
from domain.request import RequestState


class RequestLoader:
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            from config.config import BASE_DIR
            self.data_dir = os.path.normpath(os.path.join(BASE_DIR, "..", "data"))
        else:
            self.data_dir = data_dir
    
    def list_available_files(self) -> List[str]:
        if not os.path.exists(self.data_dir):
            return []
        return sorted([f for f in os.listdir(self.data_dir) 
                      if f.endswith('.json') and 'request' in f.lower()])
    
    def load_from_file(self, filename: str) -> List[RequestState]:
        filepath = filename if os.path.isabs(filename) else os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Ficheiro não encontrado: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Suportar tanto lista direta quanto objeto com chave 'requests'
        if isinstance(data, list):
            requests_data = data
        else:
            requests_data = data.get('requests', [])
        
        requests = []
        for i, req_data in enumerate(requests_data, 1):
            # Mapear campos do JSON para RequestState
            request = RequestState(
                id=req_data.get('id', f"REQ{i:04d}"),
                origem=req_data.get('pickup', req_data.get('origem')),  # Aceitar 'pickup' ou 'origem'
                destino=req_data.get('dropoff', req_data.get('destino')),  # Aceitar 'dropoff' ou 'destino'
                passageiros=req_data.get('passengers', req_data.get('passageiros', 1)),  # Aceitar 'passengers' ou 'passageiros'
                timestamp=datetime.now(),
                prioridade='urgent' if req_data.get('urgent', False) else ('premium' if req_data.get('premium', False) else req_data.get('prioridade', 'normal')),
                preferencia_ambiental=req_data.get('eco_preference', req_data.get('preferencia_ambiental', False)),
                tempo_max_espera=req_data.get('max_wait', req_data.get('tempo_max_espera', 15.0)),
                status='pending'
            )
            requests.append(request)
        
        return requests
    
    def create_new_file_interactive(self) -> Optional[str]:
        print("\n" + "-"*60)
        print("CRIAR NOVO FICHEIRO DE REQUESTS")
        print("-"*60)
        
        filename = input("\nNome do ficheiro (ex: debug_test.json): ").strip()
        if not filename:
            print("Operacao cancelada")
            return None
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        filepath = os.path.join(self.data_dir, filename)
        
        if os.path.exists(filepath):
            confirm = input(f"Ficheiro '{filename}' já existe. Sobrescrever? (s/N): ")
            if confirm.lower() != 's':
                print("Operacao cancelada")
                return None
        
        data = {
            "description": input("Descrição do ficheiro: ").strip() or "Ficheiro de requests",
            "requests": []
        }
        
        print("\n" + "-"*60)
        print("Adicionar requests")
        print("-"*60)
        
        req_count = 1
        while True:
            print(f"\n--- Request #{req_count} ---")
            
            origem_input = input("Origem (node ID, ENTER para terminar): ").strip()
            if not origem_input:
                break
            
            try:
                origem = int(origem_input)
                destino = int(input("Destino (node ID): ").strip())
                passageiros = int(input("Passageiros (1-4) [1]: ").strip() or "1")
                
                print("Prioridade: 1=normal, 2=premium, 3=urgent")
                prioridade_choice = input("Escolha (1-3) [1]: ").strip() or "1"
                prioridade_map = {'1': 'normal', '2': 'premium', '3': 'urgent'}
                prioridade = prioridade_map.get(prioridade_choice, 'normal')
                
                eco = input("Preferência ambiental? (s/N): ").strip().lower() == 's'
                tempo_max = float(input("Tempo máximo espera (min) [15]: ").strip() or "15")
                descricao = input("Descrição (opcional): ").strip()
                
                request = {
                    "id": f"REQ{req_count:03d}",
                    "origem": origem,
                    "destino": destino,
                    "passageiros": passageiros,
                    "prioridade": prioridade,
                    "preferencia_ambiental": eco,
                    "tempo_max_espera": tempo_max
                }
                
                if descricao:
                    request["descricao"] = descricao
                
                data["requests"].append(request)
                req_count += 1
                print("Request adicionado")
                
                continuar = input("\nAdicionar mais um request? (S/n): ").strip().lower()
                if continuar == 'n':
                    break
                
            except ValueError:
                print("Erro: valores invalidos. Tente novamente.")
                continue
        
        if not data["requests"]:
            print("\nNenhum request adicionado. Ficheiro não criado.")
            return None
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"\nFicheiro criado: {filepath}")
        print(f"{len(data['requests'])} requests guardados")
        
        return filepath
    
    def show_file_path_for_editing(self, filename: str) -> bool:
        filepath = filename if os.path.isabs(filename) else os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"Ficheiro não encontrado: {filepath}")
            return False
        
        print(f"\nCaminho do ficheiro:")
        print(f"  {filepath}")
        print("\nEdite este ficheiro com o seu editor de código preferido")
        return True
    
    def edit_file_terminal(self, filename: str) -> bool:
        filepath = filename if os.path.isabs(filename) else os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"Ficheiro não encontrado: {filepath}")
            return False
        
        editors = ['nano', 'vim', 'vi']
        
        for editor in editors:
            if os.system(f"which {editor} > /dev/null 2>&1") == 0:
                print(f"\nAbrindo '{filename}' com {editor}...")
                print("Faca as alteracoes e guarde (Ctrl+X no nano, :wq no vim)")
                os.system(f"{editor} {filepath}")
                return True
        
        print("\nNenhum editor encontrado no terminal")
        print(f"Edite manualmente o ficheiro: {filepath}")
        return False
    
    def validate_requests(self, requests: List[RequestState], graph_nodes: dict) -> Tuple[List, List, List]:
        valid, invalid, errors = [], [], []
        
        for req in requests:
            error_msgs = []
            
            if req.origem not in graph_nodes:
                error_msgs.append(f"Origem {req.origem} não existe no grafo")
            if req.destino not in graph_nodes:
                error_msgs.append(f"Destino {req.destino} não existe no grafo")
            if not (1 <= req.passageiros <= 4):
                error_msgs.append(f"Passageiros deve ser entre 1 e 4 (atual: {req.passageiros})")
            if req.prioridade not in ['normal', 'premium', 'urgent']:
                error_msgs.append(f"Prioridade inválida: {req.prioridade}")
            
            if error_msgs:
                invalid.append(req)
                errors.append(f"Request {req.id}: " + "; ".join(error_msgs))
            else:
                valid.append(req)
        
        return valid, invalid, errors


def show_requests_menu():
    loader = RequestLoader()
    
    while True:
        print("\n" + "="*60)
        print(" "*15 + "GESTAO DE REQUESTS PREDEFINIDAS")
        print("="*60)
        print("\n1. Listar ficheiros disponíveis")
        print("2. Criar novo ficheiro")
        print("3. Editar ficheiro existente")
        print("4. Ver conteúdo de ficheiro")
        print("5. Voltar")
        print("-"*60)
        
        choice = input("\nEscolha uma opção: ").strip()
        
        if choice == '1':
            files = loader.list_available_files()
            print("\n" + "-"*60)
            print("FICHEIROS DISPONIVEIS")
            print("-"*60)
            if files:
                for i, f in enumerate(files, 1):
                    print(f"{i}. {f}")
            else:
                print("Nenhum ficheiro encontrado")
            print("-"*60)
            input("\nPressione ENTER para continuar...")
        
        elif choice == '2':
            loader.create_new_file_interactive()
            input("\nPressione ENTER para continuar...")
        
        elif choice == '3':
            files = loader.list_available_files()
            if not files:
                print("\nNenhum ficheiro disponivel")
                input("\nPressione ENTER para continuar...")
                continue
            
            print("\n" + "-"*60)
            print("FICHEIROS DISPONIVEIS")
            print("-"*60)
            for i, f in enumerate(files, 1):
                print(f"{i}. {f}")
            print("-"*60)
            
            idx = int(input("\nEscolha o ficheiro (numero): ").strip()) - 1
            if 0 <= idx < len(files):
                loader.edit_file_terminal(files[idx])
            else:
                print("Numero invalido")
            
            input("\nPressione ENTER para continuar...")
        
        elif choice == '4':
            files = loader.list_available_files()
            if not files:
                print("\nNenhum ficheiro disponivel")
                input("\nPressione ENTER para continuar...")
                continue
            
            print("\n" + "-"*60)
            print("FICHEIROS DISPONIVEIS")
            print("-"*60)
            for i, f in enumerate(files, 1):
                print(f"{i}. {f}")
            print("-"*60)
            
            idx = int(input("\nEscolha o ficheiro (numero): ").strip()) - 1
            if 0 <= idx < len(files):
                requests = loader.load_from_file(files[idx])
                print(f"\n{files[idx]}")
                print("-"*60)
                for req in requests:
                    print(f"  {req.id}: {req.origem} -> {req.destino} ({req.passageiros} pax, {req.prioridade})")
                print("-"*60)
                print(f"Total: {len(requests)} requests")
            else:
                print("Numero invalido")
            
            input("\nPressione ENTER para continuar...")
        
        elif choice == '5':
            break
        else:
            print("Opcao invalida")


if __name__ == "__main__":
    show_requests_menu()