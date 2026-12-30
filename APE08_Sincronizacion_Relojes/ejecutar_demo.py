"""Ejecuta los experimentos en una sola PC: 5 procesos + captura con dumpcap.
Uso: python ejecutar_demo.py [cristian berkeley lamport vectores latencia]"""
import os
import subprocess
import sys
import time
from comun import LOOPBACK, PUERTOS, programa

DUMPCAP = programa("dumpcap")
DESFASES = {
    "cristian": {1: 0, 2: -300, 3: 120, 4: -45, 5: 600},
    "berkeley": {1: 0, 2: 300, 3: -300, 4: 120, 5: -60},
}
DURACION = {"cristian": 10, "berkeley": 2, "lamport": 3.5, "vectores": 2, "latencia": 8}


def correr(alg):
    os.makedirs("capturas", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    total = DURACION[alg]
    cap = subprocess.Popen(
        [DUMPCAP, "-q", "-i", LOOPBACK, "-f", f"port {PUERTOS[alg]}",
         "-a", f"duration:{int(total + 5)}", "-F", "pcap", "-w", f"capturas/{alg}.pcap"],
        stderr=subprocess.DEVNULL)
    time.sleep(2)                       # dumpcap debe estar escuchando
    inicio = time.time() + 1.0          # todos arrancan en el mismo instante
    pcs = (1, 2) if alg == "latencia" else range(1, 6)
    procs = []
    for n in pcs:
        orden = [sys.executable, f"{alg}.py", "--pc", str(n), "--inicio", str(inicio),
                 "--fin", str(inicio + total),
                 "--desfase", str(DESFASES.get(alg, {}).get(n, 0))]
        if alg != "latencia":
            orden.append("--emular")
        with open(f"logs/{alg}_PC{n}.log", "w", encoding="utf-8") as salida:
            procs.append(subprocess.Popen(orden, stdout=salida, stderr=subprocess.STDOUT))
    codigos = [p.wait() for p in procs]
    if cap.wait() != 0:
        print(f"{alg}: la captura fallo; en Linux, el usuario debe estar en el grupo wireshark")
        return False
    print(f"{alg}: codigos de salida {codigos}, captura en capturas/{alg}.pcap")
    return not any(codigos)


if __name__ == "__main__":
    resultados = [correr(x) for x in sys.argv[1:] or DURACION]
    sys.exit(0 if all(resultados) else 1)
