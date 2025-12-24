"""
TaxiGreen - Benchmark de Algoritmos de Procura
Compara performance dos algoritmos disponíveis
"""

import json
import time
import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from collections import defaultdict
import statistics
import sys

# Adicionar path para imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config import *
from core.graph import Graph
from core.search_algorithms import (
    a_star, greedy_best_first, uniform_cost_search,
    bfs, dfs, SearchResult
)
from simulation.graph_loader import GraphLoader
from simulation.request_loader import RequestLoader
from domain.request import RequestState


class AlgorithmBenchmark:
    """Classe para executar e comparar algoritmos de procura"""
    
    def __init__(self, graph: Graph, nodes: dict):
        self.graph = graph
        self.nodes = nodes
        self.algorithms = {
            'A*': a_star,
            'Greedy': greedy_best_first,
            'UCS': uniform_cost_search,
            'BFS': bfs,
            'DFS': dfs
        }
        self.results = defaultdict(list)
    
    def run_single_search(self, algo_name: str, start: int, goal: int,
                         vehicle_type: str = 'EV', battery: float = 100.0,
                         traffic_mult: float = 1.0, is_raining: bool = False) -> Dict:
        """Executa um algoritmo e mede performance"""
        
        algo_func = self.algorithms[algo_name]
        
        # Medir tempo de execução
        start_time = time.perf_counter()
        
        try:
            # Algoritmos simples (BFS, DFS) não têm todos os parâmetros
            if algo_name in ['BFS', 'DFS']:
                result = algo_func(self.graph, start, goal)
                # Converter para SearchResult se retornar lista
                if isinstance(result, list):
                    result = SearchResult(result, 0.0, battery, 0.0)
            else:
                result = algo_func(
                    self.graph, start, goal,
                    vehicle_type=vehicle_type,
                    battery=battery,
                    traffic_multiplier=traffic_mult,
                    is_raining=is_raining
                )
        except Exception as e:
            elapsed = time.perf_counter() - start_time
            return {
                'algorithm': algo_name,
                'success': False,
                'error': str(e),
                'time_ms': elapsed * 1000,
                'path_length': 0,
                'cost': float('inf'),
                'distance': 0.0,
                'battery_after': 0.0
            }
        
        elapsed = time.perf_counter() - start_time
        
        if result is None:
            return {
                'algorithm': algo_name,
                'success': False,
                'error': 'No path found',
                'time_ms': elapsed * 1000,
                'path_length': 0,
                'cost': float('inf'),
                'distance': 0.0,
                'battery_after': 0.0
            }
        
        return {
            'algorithm': algo_name,
            'success': True,
            'error': None,
            'time_ms': elapsed * 1000,
            'path': result.path,
            'path_length': len(result.path),
            'cost': result.cost,
            'distance': result.distance,
            'time': result.time,
            'battery_after': result.battery_after
        }
    
    def compare_all_algorithms(self, test_cases: List[Dict]) -> Dict:
        """Compara todos os algoritmos em múltiplos casos de teste"""
        
        print("\n" + "="*80)
        print(" "*25 + "BENCHMARK DE ALGORITMOS")
        print("="*80)
        print(f"\nTotal de casos de teste: {len(test_cases)}")
        print(f"Algoritmos a testar: {len(self.algorithms)}")
        print("\nA executar testes...\n")
        
        all_results = []
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"[{i}/{len(test_cases)}] Testando: {test_case['start']} -> {test_case['goal']}", end=" ")
            
            case_results = {}
            
            for algo_name in self.algorithms.keys():
                result = self.run_single_search(
                    algo_name,
                    test_case['start'],
                    test_case['goal'],
                    test_case.get('vehicle_type', 'EV'),
                    test_case.get('battery', 100.0),
                    test_case.get('traffic_mult', 1.0),
                    test_case.get('is_raining', False)
                )
                case_results[algo_name] = result
            
            all_results.append({
                'test_case': test_case,
                'results': case_results
            })
            
            # Mostrar qual foi mais rápido
            successful = {k: v for k, v in case_results.items() if v['success']}
            if successful:
                fastest = min(successful.items(), key=lambda x: x[1]['time_ms'])
                print(f"OK (Mais rápido: {fastest[0]} - {fastest[1]['time_ms']:.2f}ms)")
            else:
                print("FALHOU (Nenhum algoritmo encontrou solução)")
        
        return self._analyze_results(all_results)
    
    def _analyze_results(self, all_results: List[Dict]) -> Dict:
        """Analisa resultados agregados"""
        
        stats = defaultdict(lambda: {
            'total_tests': 0,
            'successes': 0,
            'failures': 0,
            'times_ms': [],
            'costs': [],
            'path_lengths': [],
            'distances': []
        })
        
        for test_result in all_results:
            for algo_name, result in test_result['results'].items():
                stats[algo_name]['total_tests'] += 1
                
                if result['success']:
                    stats[algo_name]['successes'] += 1
                    stats[algo_name]['times_ms'].append(result['time_ms'])
                    stats[algo_name]['costs'].append(result['cost'])
                    stats[algo_name]['path_lengths'].append(result['path_length'])
                    stats[algo_name]['distances'].append(result['distance'])
                else:
                    stats[algo_name]['failures'] += 1
        
        # Calcular estatísticas agregadas
        summary = {}
        for algo_name, data in stats.items():
            if data['successes'] > 0:
                summary[algo_name] = {
                    'total_tests': data['total_tests'],
                    'success_rate': data['successes'] / data['total_tests'] * 100,
                    'avg_time_ms': statistics.mean(data['times_ms']),
                    'std_time_ms': statistics.stdev(data['times_ms']) if len(data['times_ms']) > 1 else 0,
                    'min_time_ms': min(data['times_ms']),
                    'max_time_ms': max(data['times_ms']),
                    'avg_cost': statistics.mean(data['costs']),
                    'avg_path_length': statistics.mean(data['path_lengths']),
                    'avg_distance': statistics.mean(data['distances'])
                }
            else:
                summary[algo_name] = {
                    'total_tests': data['total_tests'],
                    'success_rate': 0,
                    'avg_time_ms': float('inf'),
                    'std_time_ms': 0,
                    'min_time_ms': float('inf'),
                    'max_time_ms': float('inf'),
                    'avg_cost': float('inf'),
                    'avg_path_length': 0,
                    'avg_distance': 0
                }
        
        return {
            'summary': summary,
            'detailed_results': all_results,
            'timestamp': datetime.now().isoformat()
        }
    
    def print_summary(self, analysis: Dict):
        """Imprime resumo formatado dos resultados"""
        
        summary = analysis['summary']
        
        print("\n" + "="*80)
        print(" "*28 + "RESULTADOS DO BENCHMARK")
        print("="*80)
        
        # Ordenar por taxa de sucesso e depois por tempo médio
        sorted_algos = sorted(
            summary.items(),
            key=lambda x: (-x[1]['success_rate'], x[1]['avg_time_ms'])
        )
        
        print("\n" + "-"*80)
        print(f"{'Algoritmo':<20} {'Sucesso':<10} {'Tempo (ms)':<15} {'Custo':<12} {'Caminhos'}")
        print("-"*80)
        
        for algo_name, stats in sorted_algos:
            success_rate = f"{stats['success_rate']:.1f}%"
            
            if stats['success_rate'] > 0:
                time_str = f"{stats['avg_time_ms']:.2f} +/-{stats['std_time_ms']:.2f}"
                cost_str = f"{stats['avg_cost']:.2f}€"
                path_str = f"{stats['avg_path_length']:.1f} nós"
            else:
                time_str = "N/A"
                cost_str = "N/A"
                path_str = "N/A"
            
            print(f"{algo_name:<20} {success_rate:<10} {time_str:<15} {cost_str:<12} {path_str}")
        
        print("-"*80)
        
        # Rankings
        print("\n[RANKINGS]\n")
        
        successful_algos = {k: v for k, v in summary.items() if v['success_rate'] > 0}
        
        if successful_algos:
            # Mais rápido
            fastest = min(successful_algos.items(), key=lambda x: x[1]['avg_time_ms'])
            print(f"Mais rápido:     {fastest[0]} ({fastest[1]['avg_time_ms']:.2f}ms)")
            
            # Menor custo
            cheapest = min(successful_algos.items(), key=lambda x: x[1]['avg_cost'])
            print(f"Menor custo:     {cheapest[0]} ({cheapest[1]['avg_cost']:.2f}€)")
            
            # Caminho mais curto
            shortest = min(successful_algos.items(), key=lambda x: x[1]['avg_path_length'])
            print(f"Menor caminho:   {shortest[0]} ({shortest[1]['avg_path_length']:.1f} nós)")
            
            # Mais confiável
            most_reliable = max(successful_algos.items(), key=lambda x: x[1]['success_rate'])
            print(f"Mais confiável:  {most_reliable[0]} ({most_reliable[1]['success_rate']:.1f}%)")
        
        print("\n" + "="*80)
    
    def save_results(self, analysis: Dict, filename: str = "benchmark_results.json"):
        """Guarda resultados em JSON"""
        
        # Criar diretório tests/results se não existir
        results_dir = os.path.join(os.path.dirname(__file__), "results")
        os.makedirs(results_dir, exist_ok=True)
        
        filepath = os.path.join(results_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        print(f"\nResultados guardados em: {filepath}")
    
    def generate_test_cases_from_requests(self, requests: List[RequestState]) -> List[Dict]:
        """Gera casos de teste a partir de requests predefinidos"""
        
        test_cases = []
        
        for req in requests:
            test_cases.append({
                'start': req.origem,
                'goal': req.destino,
                'vehicle_type': 'EV' if req.preferencia_ambiental else 'ICE',
                'battery': 100.0,
                'traffic_mult': 1.0,
                'is_raining': False,
                'description': f"Request {req.id}: {req.origem} -> {req.destino}"
            })
        
        return test_cases
    
    def generate_random_test_cases(self, num_cases: int = 20) -> List[Dict]:
        """Gera casos de teste aleatórios"""
        
        import random
        
        test_cases = []
        node_ids = list(self.nodes.keys())
        
        for i in range(num_cases):
            start, goal = random.sample(node_ids, 2)
            
            test_cases.append({
                'start': start,
                'goal': goal,
                'vehicle_type': random.choice(['EV', 'ICE']),
                'battery': random.uniform(50.0, 100.0),
                'traffic_mult': random.uniform(1.0, 1.5),
                'is_raining': random.choice([True, False]),
                'description': f"Random case {i+1}: {start} -> {goal}"
            })
        
        return test_cases


def run_benchmark_interactive():
    """Menu interativo para executar benchmarks"""
    
    print("\n" + "="*80)
    print(" "*25 + "BENCHMARK DE ALGORITMOS")
    print("="*80)
    
    # Carregar grafo
    print("\nA carregar grafo...")
    graph, nodes_dict = GraphLoader.load(GRAPH_FILE)
    print(f"Grafo carregado: {len(graph.nodes)} nós, {len(graph.get_all_edges())} arestas")
    
    benchmark = AlgorithmBenchmark(graph, nodes_dict)
    
    while True:
        print("\n" + "-"*80)
        print("OPÇÕES DE BENCHMARK")
        print("-"*80)
        print("1. Usar requests predefinidos de ficheiro")
        print("2. Gerar casos de teste aleatórios")
        print("3. Criar casos de teste manualmente")
        print("4. Executar teste rápido (5 casos)")
        print("5. Voltar ao menu principal")
        print("-"*80)
        
        choice = input("\nEscolha uma opção: ").strip()
        
        if choice == '1':
            # Usar requests predefinidos
            request_loader = RequestLoader()
            files = request_loader.list_available_files()
            
            if not files:
                print("\nNenhum ficheiro de requests disponível")
                input("\nPressione ENTER para continuar...")
                continue
            
            print("\n" + "-"*80)
            print("FICHEIROS DISPONÍVEIS")
            print("-"*80)
            for i, f in enumerate(files, 1):
                print(f"{i}. {f}")
            print("-"*80)
            
            try:
                idx = int(input("\nEscolha o ficheiro (número): ").strip()) - 1
                if 0 <= idx < len(files):
                    requests = request_loader.load_from_file(files[idx])
                    test_cases = benchmark.generate_test_cases_from_requests(requests)
                    
                    print(f"\n{len(test_cases)} casos de teste criados")
                    
                    confirm = input("\nExecutar benchmark? (S/n): ").strip().lower()
                    if confirm != 'n':
                        analysis = benchmark.compare_all_algorithms(test_cases)
                        benchmark.print_summary(analysis)
                        
                        save = input("\nGuardar resultados? (s/N): ").strip().lower()
                        if save == 's':
                            filename = input("Nome do ficheiro [benchmark_results.json]: ").strip()
                            if not filename:
                                filename = "benchmark_results.json"
                            benchmark.save_results(analysis, filename)
                else:
                    print("Número inválido")
            except ValueError:
                print("Entrada inválida")
            
            input("\nPressione ENTER para continuar...")
        
        elif choice == '2':
            # Casos aleatórios
            try:
                num_cases = int(input("\nQuantos casos gerar? [20]: ").strip() or "20")
                test_cases = benchmark.generate_random_test_cases(num_cases)
                
                print(f"\n{len(test_cases)} casos de teste aleatórios criados")
                
                confirm = input("\nExecutar benchmark? (S/n): ").strip().lower()
                if confirm != 'n':
                    analysis = benchmark.compare_all_algorithms(test_cases)
                    benchmark.print_summary(analysis)
                    
                    save = input("\nGuardar resultados? (s/N): ").strip().lower()
                    if save == 's':
                        filename = input("Nome do ficheiro [benchmark_random.json]: ").strip()
                        if not filename:
                            filename = "benchmark_random.json"
                        benchmark.save_results(analysis, filename)
            except ValueError:
                print("Número inválido")
            
            input("\nPressione ENTER para continuar...")
        
        elif choice == '3':
            # Manual
            test_cases = []
            
            print("\n" + "-"*80)
            print("CRIAR CASOS DE TESTE MANUALMENTE")
            print("-"*80)
            
            while True:
                print(f"\n--- Caso #{len(test_cases) + 1} ---")
                
                start_input = input("Nó origem (ENTER para terminar): ").strip()
                if not start_input:
                    break
                
                try:
                    start = int(start_input)
                    goal = int(input("Nó destino: ").strip())
                    
                    if start not in graph.nodes or goal not in graph.nodes:
                        print("Erro: nó(s) não existe(m) no grafo")
                        continue
                    
                    vehicle_type = input("Tipo de veículo (EV/ICE) [EV]: ").strip().upper() or 'EV'
                    battery = float(input("Bateria inicial (%) [100]: ").strip() or "100")
                    
                    test_cases.append({
                        'start': start,
                        'goal': goal,
                        'vehicle_type': vehicle_type,
                        'battery': battery,
                        'traffic_mult': 1.0,
                        'is_raining': False,
                        'description': f"Manual: {start} -> {goal}"
                    })
                    
                    print("Caso adicionado")
                    
                except ValueError:
                    print("Erro: entrada inválida")
                    continue
            
            if test_cases:
                print(f"\n{len(test_cases)} casos criados")
                
                confirm = input("\nExecutar benchmark? (S/n): ").strip().lower()
                if confirm != 'n':
                    analysis = benchmark.compare_all_algorithms(test_cases)
                    benchmark.print_summary(analysis)
                    
                    save = input("\nGuardar resultados? (s/N): ").strip().lower()
                    if save == 's':
                        filename = input("Nome do ficheiro [benchmark_manual.json]: ").strip()
                        if not filename:
                            filename = "benchmark_manual.json"
                        benchmark.save_results(analysis, filename)
            else:
                print("\nNenhum caso criado")
            
            input("\nPressione ENTER para continuar...")
        
        elif choice == '4':
            # Teste rápido
            print("\nExecutando teste rápido com 5 casos pré-definidos...")
            
            test_cases = [
                {'start': 1, 'goal': 15, 'vehicle_type': 'EV', 'battery': 100.0, 
                 'traffic_mult': 1.0, 'is_raining': False, 'description': 'Curta distância'},
                {'start': 5, 'goal': 20, 'vehicle_type': 'EV', 'battery': 50.0,
                 'traffic_mult': 1.3, 'is_raining': False, 'description': 'Bateria baixa'},
                {'start': 10, 'goal': 25, 'vehicle_type': 'ICE', 'battery': 100.0,
                 'traffic_mult': 1.0, 'is_raining': True, 'description': 'Com chuva'},
                {'start': 2, 'goal': 28, 'vehicle_type': 'EV', 'battery': 80.0,
                 'traffic_mult': 1.5, 'is_raining': False, 'description': 'Tráfego intenso'},
                {'start': 7, 'goal': 19, 'vehicle_type': 'EV', 'battery': 100.0,
                 'traffic_mult': 1.0, 'is_raining': False, 'description': 'Média distância'}
            ]
            
            analysis = benchmark.compare_all_algorithms(test_cases)
            benchmark.print_summary(analysis)
            
            save = input("\nGuardar resultados? (s/N): ").strip().lower()
            if save == 's':
                benchmark.save_results(analysis, "benchmark_quick.json")
            
            input("\nPressione ENTER para continuar...")
        
        elif choice == '5':
            break
        
        else:
            print("Opção inválida")
            
def compare_algorithms_for_request(graph: Graph, nodes: dict, 
                                   start: int, goal: int,
                                   vehicle_type: str = 'EV',
                                   battery: float = 100.0) -> Dict:
    """
    Função auxiliar para comparar algoritmos num único request
    Útil para integração com outras partes do sistema
    """
    
    benchmark = AlgorithmBenchmark(graph, nodes)
    
    test_case = {
        'start': start,
        'goal': goal,
        'vehicle_type': vehicle_type,
        'battery': battery,
        'traffic_mult': 1.0,
        'is_raining': False,
        'description': f'{start} -> {goal}'
    }
    
    results = {}
    for algo_name in benchmark.algorithms.keys():
        results[algo_name] = benchmark.run_single_search(
            algo_name, start, goal, vehicle_type, battery
        )
    
    return results


if __name__ == "__main__":
    run_benchmark_interactive()