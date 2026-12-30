"""APE 09 - Experimento de inanicion en el Anillo de Token.

El nodo 0 es "voraz": pide la SC en cada turno, la usa 3 s y no descansa fuera de ella.
"""
import random
import time
from multiprocessing import Process, Queue

NODOS, RONDAS = 3, 4


def nodo(id_, colas, inicio, resultados):
    voraz = id_ == 0
    esperas = []
    desde = time.time()
    for ronda in range(1, RONDAS + 1):
        colas[id_].get()
        esperas.append(time.time() - desde)
        print(f"[t={time.time() - inicio:5.1f}s] Nodo {id_} ENTRA a SC "
              f"(esperó {esperas[-1]:4.1f}s por el token) ronda {ronda}", flush=True)
        time.sleep(3.0 if voraz else 0.5)
        print(f"[t={time.time() - inicio:5.1f}s] Nodo {id_} SALE de SC", flush=True)
        colas[(id_ + 1) % NODOS].put("TOKEN")
        desde = time.time()
        if not voraz:
            time.sleep(random.uniform(0.2, 0.5))
    if id_ == 0:
        colas[0].get()  # recoge el token de la ultima vuelta
    resultados.put((id_, esperas))


if __name__ == "__main__":
    colas, resultados = [Queue() for _ in range(NODOS)], Queue()
    colas[0].put("TOKEN")
    inicio = time.time()
    procesos = [Process(target=nodo, args=(i, colas, inicio, resultados)) for i in range(NODOS)]
    for p in procesos:
        p.start()
    datos = sorted(resultados.get() for _ in procesos)
    for p in procesos:
        p.join()
    print("\nNodo  Entradas  Espera máxima desde la 2.ª ronda (s)")
    for id_, esperas in datos:
        print(f"{id_:4}  {len(esperas):8}  {max(esperas[1:]):6.1f}{'  (voraz)' if id_ == 0 else ''}")
