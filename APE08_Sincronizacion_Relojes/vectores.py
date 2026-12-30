"""Vectores de tiempo: escenario disenado para producir concurrencia."""
import socket
import threading
import time
from comun import *

PUERTO = PUERTOS["vectores"]


def comparar(v, w):
    """Relacion entre dos vectores: '->', '<-', '=' o '||' (concurrentes)."""
    menor = all(x <= y for x, y in zip(v, w))
    mayor = all(x >= y for x, y in zip(v, w))
    if menor and mayor:
        return "="
    return "->" if menor else "<-" if mayor else "||"


class NodoVector:
    def __init__(self, a):
        self.a, self.log = a, Registro("vectores", a.pc)
        self.W, self.candado = [0] * 5, threading.Lock()
        self.sock = crear_socket(REDES[a.red][a.pc], PUERTO)
        self.sock.settimeout(0.3)

    def local(self, texto):
        with self.candado:
            self.W[self.a.pc - 1] += 1
            self.log(f"LOCAL  {texto} V={self.W}", evento="local", id=texto, V=self.W[:])

    def enviar(self, destino, id_, retardo):
        with self.candado:
            self.W[self.a.pc - 1] += 1
            msg = {"id": id_, "de": self.a.pc, "V": self.W[:]}
            self.log(f"ENVIA  {id_} a PC{destino} V={msg['V']}",
                     evento="envio", id=id_, destino=destino, V=msg["V"])
        threading.Timer(retardo if self.a.emular else 0, enviar,
                        (self.sock, REDES[self.a.red][destino], PUERTO, msg)).start()

    def recibir(self):
        msg, _ = recibir(self.sock)
        with self.candado:
            antes = self.W[:]
            self.W = [max(w, v) for w, v in zip(self.W, msg["V"])]
            self.W[self.a.pc - 1] += 1
            self.log(f"RECIBE {msg['id']} de PC{msg['de']} V_msg={msg['V']} "
                     f"W={antes} -> {self.W} | relacion con W: {comparar(msg['V'], antes)}",
                     evento="recepcion", id=msg["id"], de=msg["de"], V_msg=msg["V"],
                     antes=antes, V=self.W[:])


if __name__ == "__main__":
    a = argumentos()
    nodo = NodoVector(a)
    esperar_inicio(a)
    if a.pc == 2:                       # emite primero, pero por un enlace lento
        nodo.enviar(3, "mA", 0.150)
    elif a.pc == 1:                     # emite 50 ms despues, enlace rapido
        time.sleep(0.050)
        nodo.enviar(3, "mB", 0.010)
    elif a.pc == 5:
        nodo.local("e5")
    recibidos = 0
    while time.time() < a.fin:
        try:
            nodo.recibir()
        except (socket.timeout, ConnectionResetError):
            continue
        recibidos += 1
        if a.pc == 3 and recibidos == 2:    # mensaje causalmente posterior
            nodo.enviar(4, "mC", 0.020)
