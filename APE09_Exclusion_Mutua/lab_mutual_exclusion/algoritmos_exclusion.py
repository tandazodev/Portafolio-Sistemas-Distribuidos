"""APE 09 - Exclusion mutua distribuida con paso de mensajes.

Parte del codigo de la guia. Cambios respecto a ella:
  * Ricart y Agrawala responde tambien cuando el nodo esta en RELEASED y cuando ya
    termino sus rondas. En la version de la guia un nodo solo respondia mientras
    esperaba sus propios REPLY, y otro podia quedar bloqueado para siempre.
  * Se cuentan los mensajes y se verifica que nunca haya dos nodos en la SC.
  * El algoritmo se puede elegir por argumento: python algoritmos_exclusion.py 2
"""
import queue
import random
import sys
import time
from multiprocessing import Process, Queue, Value

NODOS = 3
RONDAS = 2


class Monitor:
    """Instrumentacion: cuenta mensajes y detecta violaciones. No coordina a los nodos."""

    def __init__(self):
        self.inicio = time.time()
        self.mensajes = Value("i", 0)
        self.dentro = Value("i", 0)
        self.entradas = Value("i", 0)
        self.violaciones = Value("i", 0)

    def log(self, texto):
        print(f"[+{time.time() - self.inicio:6.3f} s] {texto}", flush=True)

    def enviar(self, cola, mensaje):
        with self.mensajes.get_lock():
            self.mensajes.value += 1
        cola.put(mensaje)

    def resumen(self, nombre):
        m, e = self.mensajes.value, self.entradas.value
        print(f"\n--- {nombre}: {e} entradas a la SC, {m} mensajes ({m / max(e, 1):.2f} por entrada), "
              f"violaciones de exclusion mutua: {self.violaciones.value}")
        return self.violaciones.value == 0


def seccion_critica(nodo, algoritmo, mon):
    with mon.dentro.get_lock():
        mon.dentro.value += 1
        if mon.dentro.value > 1:
            mon.violaciones.value += 1
        mon.entradas.value += 1
    mon.log(f"[{algoritmo}] NODO {nodo} ENTRANDO a la Sección Crítica...")
    time.sleep(random.uniform(0.5, 1.5))  # simula trabajo en la SC
    mon.log(f"[{algoritmo}] NODO {nodo} SALIENDO de la Sección Crítica.")
    with mon.dentro.get_lock():
        mon.dentro.value -= 1


def ejecutar(procesos):
    for p in procesos:
        p.start()
    for p in procesos:
        p.join()


# ============ 1. SERVIDOR CENTRALIZADO ============
def servidor_central(peticiones, permisos, mon):
    """Una sola cola de entrada: REQUEST y RELEASE se atienden en orden de llegada."""
    ocupado, espera = None, []
    while True:
        tipo, nodo = peticiones.get()
        if tipo == "FIN":
            return
        if tipo == "REQUEST":
            espera.append(nodo)
        else:
            mon.log(f"[Centralizado] Servidor: Nodo {nodo} liberó la SC.")
            ocupado = None
        if ocupado is None and espera:
            ocupado = espera.pop(0)
            mon.log(f"[Centralizado] Servidor: Otorgando SC a Nodo {ocupado} (en espera: {espera})")
            mon.enviar(permisos[ocupado], "GRANT")


def nodo_central(nodo, peticiones, permiso, mon):
    for _ in range(RONDAS):
        time.sleep(random.uniform(0.5, 2))
        mon.log(f"[Centralizado] Nodo {nodo} solicitando SC...")
        mon.enviar(peticiones, ("REQUEST", nodo))
        permiso.get()  # se bloquea hasta recibir GRANT
        seccion_critica(nodo, "Centralizado", mon)
        mon.enviar(peticiones, ("RELEASE", nodo))


def centralizado():
    mon, peticiones, permisos = Monitor(), Queue(), [Queue() for _ in range(NODOS)]
    servidor = Process(target=servidor_central, args=(peticiones, permisos, mon))
    servidor.start()
    ejecutar([Process(target=nodo_central, args=(i, peticiones, permisos[i], mon)) for i in range(NODOS)])
    peticiones.put(("FIN", None))
    servidor.join()
    return mon.resumen("Servidor Centralizado")


# ============ 2. RICART Y AGRAWALA ============
def nodo_ricart(nodo, colas, mon):
    reloj, estado, mi_tiempo = 0, "RELEASED", None
    diferidos, respuestas, terminados = [], 0, 0

    def recibir(timeout=None):
        """Atiende un mensaje. Devuelve False si vence el tiempo de espera."""
        nonlocal reloj, respuestas, terminados
        try:
            tipo, origen, tiempo = colas[nodo].get(timeout=timeout)
        except queue.Empty:
            return False
        if tipo == "FIN":
            terminados += 1
            return True
        reloj = max(reloj, tiempo) + 1
        if tipo == "REPLY":
            respuestas += 1
        elif estado == "WANTED" and (mi_tiempo, nodo) < (tiempo, origen):
            diferidos.append(origen)  # tengo prioridad: respondo al salir de la SC
            mon.log(f"[R&A] Nodo {nodo} difiere REPLY a Nodo {origen}: "
                    f"({mi_tiempo},{nodo}) < ({tiempo},{origen})")
        else:
            reloj += 1
            mon.enviar(colas[origen], ("REPLY", nodo, reloj))
        return True

    otros = [i for i in range(len(colas)) if i != nodo]
    for _ in range(RONDAS):
        # Trabajo fuera de la SC, sin dejar de responder a los demas
        fin = time.monotonic() + random.uniform(0.5, 2)
        while (resta := fin - time.monotonic()) > 0:
            recibir(resta)

        estado, respuestas = "WANTED", 0
        reloj += 1
        mi_tiempo = reloj
        mon.log(f"[R&A] Nodo {nodo} solicita SC (Tiempo lógico: {mi_tiempo})")
        for i in otros:
            mon.enviar(colas[i], ("REQUEST", nodo, mi_tiempo))
        while respuestas < len(otros):
            recibir()

        # HELD: los REQUEST que lleguen ahora quedan en la cola y se responden al salir
        estado = "HELD"
        seccion_critica(nodo, "R&A", mon)
        estado = "RELEASED"
        for i in diferidos:
            reloj += 1
            mon.enviar(colas[i], ("REPLY", nodo, reloj))
        diferidos.clear()

    # Sigue respondiendo hasta que todos terminen (FIN es solo control de la simulacion)
    for i in otros:
        colas[i].put(("FIN", nodo, 0))
    while terminados < len(otros):
        recibir()


def ricart_agrawala():
    mon, colas = Monitor(), [Queue() for _ in range(NODOS)]
    ejecutar([Process(target=nodo_ricart, args=(i, colas, mon)) for i in range(NODOS)])
    return mon.resumen("Ricart y Agrawala")


# ============ 3. ANILLO DE TOKEN ============
def nodo_anillo(nodo, colas, mon):
    siguiente = (nodo + 1) % len(colas)
    for _ in range(RONDAS):
        colas[nodo].get()  # espera el TOKEN
        if random.random() < 2 / 3:  # probabilidad de querer la SC, como en la guia
            seccion_critica(nodo, "Anillo", mon)
        else:
            mon.log(f"[Anillo] Nodo {nodo} recibe el Token y no necesita la SC")
        mon.log(f"[Anillo] Nodo {nodo} pasa Token a Nodo {siguiente}")
        mon.enviar(colas[siguiente], "TOKEN")
    if nodo == 0:
        colas[0].get()  # recoge el token de la ultima vuelta


def anillo_token():
    mon, colas = Monitor(), [Queue() for _ in range(NODOS)]
    colas[0].put("TOKEN")
    ejecutar([Process(target=nodo_anillo, args=(i, colas, mon)) for i in range(NODOS)])
    return mon.resumen("Anillo de Token")


ALGORITMOS = {"1": centralizado, "2": ricart_agrawala, "3": anillo_token}

if __name__ == "__main__":
    if len(sys.argv) > 1:
        opcion = sys.argv[1]
    else:
        print("--- Práctica de Exclusión Mutua Distribuida ---")
        print("1. Servidor Centralizado\n2. Ricart y Agrawala\n3. Anillo de Token")
        opcion = input("Seleccione el algoritmo a ejecutar (1-3): ").strip()
    if opcion not in ALGORITMOS:
        raise SystemExit("Opción no válida.")
    raise SystemExit(0 if ALGORITMOS[opcion]() else 1)
