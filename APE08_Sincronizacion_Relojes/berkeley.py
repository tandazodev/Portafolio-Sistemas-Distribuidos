"""Algoritmo de Berkeley. PC1 = coordinador; PC2-PC5 = esclavos."""
import socket
import time
from comun import *

PUERTO = PUERTOS["berkeley"]
# Latencia emulada (ida, vuelta) en ms. PC5 es el esclavo lento.
ENLACES = {2: (2, 2), 3: (4, 4), 4: (6, 6), 5: (60, 60)}


def coordinador(a):
    ips = {ip: n for n, ip in REDES[a.red].items()}
    reloj, log = RelojVirtual(a.desfase), Registro("berkeley", 1)
    s = crear_socket(REDES[a.red][1], PUERTO)
    s.settimeout(1.0)
    esperar_inicio(a)
    # 1) Sondeo a todos los esclavos
    envio = {}
    for n in range(2, 6):
        envio[n] = reloj.ahora()
        enviar(s, REDES[a.red][n], PUERTO, {"tipo": "SOLICITUD"})
    log("solicitud de hora enviada a PC2-PC5", evento="sondeo", desfase=reloj.desfase)
    # 2) Recepcion. Diferencia de cada reloj, compensando RTT/2
    dif = {1: 0.0}
    try:
        while len(dif) < 5:
            msg, ip = recibir(s)
            llegada, n = reloj.ahora(), ips[ip]
            rtt = llegada - envio[n]
            cruda = msg["hora"] - llegada
            dif[n] = cruda + rtt / 2
            log(f"PC{n} responde {hora(msg['hora'])} RTT={rtt*1000:.3f} ms "
                f"diferencia={dif[n]:+.6f} s", evento="respuesta", esclavo=n,
                hora=msg["hora"], rtt=rtt, dif=dif[n], dif_cruda=cruda)
    except socket.timeout:
        log("tiempo agotado: se promedia solo con los que respondieron", evento="timeout")
    # 3) Promedio y difusion de offsets
    prom = sum(dif.values()) / len(dif)
    for n in dif:
        if n != 1:
            enviar(s, REDES[a.red][n], PUERTO, {"tipo": "AJUSTE", "sumar": prom - dif[n]})
        log(f"PC{n}: ajusta tu reloj sumando {prom - dif[n]:+.6f} s",
            evento="ajuste", esclavo=n, sumar=prom - dif[n])
    reloj.ajustar(prom)
    log(f"promedio={prom:+.6f} s; hora nueva {hora(reloj.ahora())}",
        evento="final", desfase=reloj.desfase, promedio=prom)


def esclavo(a):
    reloj, log = RelojVirtual(a.desfase), Registro("berkeley", a.pc)
    s = crear_socket(REDES[a.red][a.pc], PUERTO)
    s.settimeout(0.5)
    ida, vuelta = (x / 1000 for x in ENLACES[a.pc]) if a.emular else (0, 0)
    while time.time() < a.fin:
        try:
            msg, ip = recibir(s)
        except (socket.timeout, ConnectionResetError):
            continue
        if msg["tipo"] == "SOLICITUD":
            if ida:
                time.sleep(ida)
            t = reloj.ahora()
            if vuelta:
                time.sleep(vuelta)
            enviar(s, ip, PUERTO, {"tipo": "RESPUESTA", "hora": t})
            log(f"respondo mi hora {hora(t)}", evento="respuesta", hora=t,
                desfase=reloj.desfase)
        else:
            reloj.ajustar(msg["sumar"])
            log(f"sumo {msg['sumar']:+.6f} s; hora nueva {hora(reloj.ahora())}",
                evento="final", desfase=reloj.desfase)


if __name__ == "__main__":
    a = argumentos()
    coordinador(a) if a.pc == 1 else esclavo(a)
