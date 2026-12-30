"""Compara la latencia UDP vs TCP con el mismo intercambio solicitud/respuesta.
No usa latencia emulada: mide la pila de red real."""
import json
import socket
import threading
import time
from comun import *

PUERTO, N = PUERTOS["latencia"], 200


def servidor(a):
    ip = REDES[a.red][1]
    u = crear_socket(ip, PUERTO)
    u.settimeout(0.5)
    t = socket.create_server((ip, PUERTO))
    t.settimeout(0.5)

    def udp():
        while time.time() < a.fin:
            try:
                d, o = u.recvfrom(4096)
                u.sendto(json.dumps({"t2": time.time(), "id": json.loads(d)["id"]}).encode(), o)
            except (socket.timeout, ConnectionResetError):
                pass

    def tcp():
        while time.time() < a.fin:
            try:
                c, _ = t.accept()
            except socket.timeout:
                continue
            c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            with c:
                while d := c.recv(4096):
                    c.sendall(json.dumps({"t2": time.time(), "id": json.loads(d)["id"]}).encode())

    h = threading.Thread(target=udp)
    h.start()
    tcp()
    h.join()


def cliente(a):
    log, dest = Registro("latencia", a.pc), (REDES[a.red][1], PUERTO)
    mio = REDES[a.red][a.pc]
    esperar_inicio(a)

    def medir(modo, f):
        for i in range(N):
            t = time.perf_counter()
            f(json.dumps({"id": i, "t1": time.time()}).encode())
            rtt = time.perf_counter() - t
            log(f"{modo} {i}: {rtt*1e6:.0f} us", modo=modo, id=i, rtt=rtt)
            time.sleep(0.005)

    u = crear_socket(mio, PUERTO)
    u.settimeout(1)
    medir("UDP", lambda m: (u.sendto(m, dest), u.recvfrom(4096)))

    def tcp_nueva(m):
        with socket.create_connection(dest, source_address=(mio, 0)) as c:
            c.sendall(m)
            c.recv(4096)
    medir("TCP nueva conexion", tcp_nueva)

    with socket.create_connection(dest, source_address=(mio, 0)) as c:
        c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        medir("TCP persistente", lambda m: (c.sendall(m), c.recv(4096)))


if __name__ == "__main__":
    a = argumentos()
    servidor(a) if a.pc == 1 else cliente(a)
