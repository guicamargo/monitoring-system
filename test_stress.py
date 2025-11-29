"""Script para simular alta carga de CPU"""
import multiprocessing
import time

def cpu_stress():
    """Função que consome CPU"""
    while True:
        pass

if __name__ == "__main__":
    print("Iniciando stress test de CPU por 30 segundos...")
    
    # Criar processos para cada CPU
    processes = []
    for _ in range(multiprocessing.cpu_count()):
        p = multiprocessing.Process(target=cpu_stress)
        p.start()
        processes.append(p)
    
    # Executar por 30 segundos
    time.sleep(30)
    
    # Finalizar processos
    for p in processes:
        p.terminate()
    
    print("Stress test finalizado!")