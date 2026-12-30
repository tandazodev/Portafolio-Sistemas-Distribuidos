"""Utilidades compartidas por los cuatro algoritmos (APE 08)."""
import argparse
import json
import os
import shutil
import socket
import sys
import time

# Perfil "local": 5 procesos en una sola PC, cada uno con su IP de loopback.
# Perfil "lan": 5 PCs reales con las IPs estaticas de la guia.
REDES = {
    "local": {i: f"127.0.0.{9 + i}" for i in range(1, 6)},
    "lan": {i: f"192.168.1.{9 + i}" for i in range(1, 6)},
}
PUERTOS = {"cristian": 15001, "berkeley": 15002, "lamport": 15003,
           "vectores": 15004, "latencia": 15005}


# Interfaz de loopback segun el sistema operativo
LOOPBACK = {"win32": r"\Device\NPF_Loopback", "darwin": "lo0"}.get(sys.platform, "lo")


def programa(nombre):
    """Ruta de una herramienta de Wireshark (dumpcap, tshark)."""
    ruta = shutil.which(nombre)
    if ruta is None and sys.platform == "win32":
        ruta = rf"C:\Program Files\Wireshark\{nombre}.exe"
    if ruta is None or not os.path.exists(ruta):
        sys.exit(f"No se encontro {nombre}. En Ubuntu: sudo apt install tshark")
    return ruta


class RelojVirtual:
    """Reloj del sistema + desfase. Evita alterar la hora real del equipo."""

    def __init__(self, desfase=0.0):
        self.desfase = desfase

    def ahora(self):
        return time.time() + self.desfase

    def ajustar(self, segundos):
        self.desfase += segundos


def hora(t):
    return time.strftime("%H:%M:%S", time.localtime(t)) + f".{int(t % 1 * 1e6):06d}"


def crear_socket(ip, puerto):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((ip, puerto))
    return s


def enviar(sock, ip, puerto, msg):
    sock.sendto(json.dumps(msg).encode(), (ip, puerto))


def recibir(sock):
    datos, (ip, _) = sock.recvfrom(4096)
    return json.loads(datos), ip


class Registro:
    """Escribe cada evento en consola y en logs/<algoritmo>_PC<n>.jsonl."""

    def __init__(self, algoritmo, pc):
        os.makedirs("logs", exist_ok=True)
        self.pc = pc
        self.f = open(f"logs/{algoritmo}_PC{pc}.jsonl", "w", encoding="utf-8")

    def __call__(self, texto, **datos):
        print(f"[PC{self.pc}] {texto}", flush=True)
        self.f.write(json.dumps({"pc": self.pc, "t_real": time.time(), **datos}) + "\n")
        self.f.flush()


def argumentos():
    p = argparse.ArgumentParser()
    p.add_argument("--pc", type=int, required=True, choices=range(1, 6))
    p.add_argument("--red", default="local", choices=REDES)
    p.add_argument("--desfase", type=float, default=0.0,
                   help="segundos de error del reloj virtual")
    p.add_argument("--emular", action="store_true",
                   help="emular latencia de red (solo perfil local)")
    p.add_argument("--inicio", type=float, default=0.0,
                   help="instante (epoch) de arranque comun")
    p.add_argument("--fin", type=float, default=float("inf"),
                   help="instante (epoch) de cierre; por defecto, Ctrl+C")
    return p.parse_args()


def esperar_inicio(a):
    a.inicio = a.inicio or time.time()
    time.sleep(max(0.0, a.inicio - time.time()))
