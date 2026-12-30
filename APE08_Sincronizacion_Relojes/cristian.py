"""Algoritmo de Cristian. PC1 = servidor de tiempo; PC2-PC5 = clientes."""
import random
import socket
import threading
import time
from comun import *

PUERTO = PUERTOS["cristian"]
RONDAS, PERIODO = 40, 0.2
# Latencia emulada (ida, vuelta) en ms. PC4 es asimetrica a proposito.
ENLACES = {2: (2, 2), 3: (5, 5), 4: (30, 10), 5: (8, 8)}


def latencia(pc, ronda):
    ida, vuelta = ENLACES[pc]
    if ronda > 0:                       # la ronda 0 va sin jitter
        ida += random.expovariate(1.0)
        vuelta += random.expovariate(1.0)
        if pc == 2 and 20 <= ronda <= 22:   # pico de congestion solo en la ida
            ida += 60
    return ida / 1000, vuelta / 1000


def servidor(a):
    ips = {ip: n for n, ip in REDES[a.red].items()}
    reloj, log = RelojVirtual(a.desfase), Registro("cristian", 1)
    s = crear_socket(REDES[a.red][1], PUERTO)
    s.settimeout(0.5)

    def atender(msg, ip):
        ida, vuelta = latencia(ips[ip], msg["id"]) if a.emular else (0, 0)
        if ida:
            time.sleep(ida)             # solicitud "en el cable"
        t2 = reloj.ahora()
        real = time.time()
        if vuelta:
            time.sleep(vuelta)          # respuesta "en el cable"
        enviar(s, ip, PUERTO, {"tipo": "RESPUESTA", "id": msg["id"], "t2": t2})
        log(f"solicitud {msg['id']} de PC{ips[ip]} -> t2={hora(t2)}",
            cliente=ips[ip], id=msg["id"], t2=t2, real_t2=real)

    while time.time() < a.fin:
        try:
            msg, ip = recibir(s)
        except (socket.timeout, ConnectionResetError):
            continue
        threading.Thread(target=atender, args=(msg, ip)).start()


def cliente(a):
    reloj, log = RelojVirtual(a.desfase), Registro("cristian", a.pc)
    s = crear_socket(REDES[a.red][a.pc], PUERTO)
    s.settimeout(1.0)
    esperar_inicio(a)
    for ronda in range(RONDAS):
        t1 = reloj.ahora()
        enviar(s, REDES[a.red][1], PUERTO, {"tipo": "SOLICITUD", "id": ronda, "t1": t1})
        try:
            msg, _ = recibir(s)
        except socket.timeout:
            log(f"ronda {ronda}: sin respuesta", id=ronda, perdida=True)
            continue
        t3 = reloj.ahora()
        t2 = msg["t2"]
        rtt = t3 - t1
        delay = rtt / 2
        nuevo = t2 + delay
        ajuste = nuevo - t3
        antes = reloj.desfase
        reloj.ajustar(ajuste)
        # El desfase residual es el error real respecto al reloj de PC1.
        log(f"ronda {ronda}: RTT={rtt*1000:.3f} ms Delay={delay*1000:.3f} ms "
            f"t2={hora(t2)} nuevo={hora(nuevo)} ajuste={ajuste:+.6f} s",
            id=ronda, t1=t1, t2=t2, t3=t3, rtt=rtt, delay=delay, nuevo=nuevo,
            ajuste=ajuste, desfase_antes=antes, desfase_despues=reloj.desfase)
        time.sleep(max(0, a.inicio + (ronda + 1) * PERIODO - time.time()))


if __name__ == "__main__":
    a = argumentos()
    random.seed(8)
    servidor(a) if a.pc == 1 else cliente(a)
