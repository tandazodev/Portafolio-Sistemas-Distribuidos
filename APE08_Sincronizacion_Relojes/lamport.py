"""Relojes logicos de Lamport: chat distribuido entre 5 nodos."""
import random
import socket
import threading
import time
from comun import *

PUERTO = PUERTOS["lamport"]
FRASES = ["hola", "listo?", "revisa el log", "ok", "enviado", "nos vemos"]


class NodoLamport:
    def __init__(self, a):
        self.a, self.log = a, Registro("lamport", a.pc)
        self.contador, self.candado = 0, threading.Lock()
        self.sock = crear_socket(REDES[a.red][a.pc], PUERTO)
        self.sock.settimeout(0.3)

    def enviar(self, destino, texto, n, retardo):
        with self.candado:
            self.contador += 1
            msg = {"id": f"m{self.a.pc}.{n}", "de": self.a.pc, "L": self.contador,
                   "texto": texto}
            self.log(f"ENVIA  {msg['id']} a PC{destino} L={msg['L']} '{texto}'",
                     evento="envio", id=msg["id"], destino=destino, L=msg["L"])
        # El mensaje llega al destino tras la latencia emulada.
        threading.Timer(retardo, enviar,
                        (self.sock, REDES[self.a.red][destino], PUERTO, msg)).start()

    def escuchar(self):
        while time.time() < self.a.fin:
            try:
                msg, _ = recibir(self.sock)
            except (socket.timeout, ConnectionResetError):
                continue
            with self.candado:
                antes = self.contador
                self.contador = max(self.contador, msg["L"]) + 1
                self.log(f"RECIBE {msg['id']} de PC{msg['de']} L_msg={msg['L']} "
                         f"mi_L={antes} -> max+1={self.contador}",
                         evento="recepcion", id=msg["id"], de=msg["de"],
                         L_msg=msg["L"], antes=antes, L=self.contador)


if __name__ == "__main__":
    a = argumentos()
    azar = random.Random(80 + a.pc)
    nodo = NodoLamport(a)
    hilo = threading.Thread(target=nodo.escuchar)
    hilo.start()
    esperar_inicio(a)
    destinos = azar.sample([n for n in range(1, 6) if n != a.pc], 3)
    for i, d in enumerate(destinos, 1):
        time.sleep(azar.uniform(0.05, 0.6))
        nodo.enviar(d, azar.choice(FRASES), i,
                    azar.uniform(0.005, 0.12) if a.emular else 0)
    hilo.join()
