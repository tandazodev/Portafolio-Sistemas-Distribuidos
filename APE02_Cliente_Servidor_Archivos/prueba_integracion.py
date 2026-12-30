"""APE 02 - Prueba automatica de integracion (Parte 3 de la guia).

Trabaja en una copia temporal, asi que no toca la carpeta comunicacion/.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def lanzar(raiz, parte, *args, **kw):
    return subprocess.Popen([sys.executable, str(raiz / parte / f"{parte}.py"), *args], **kw)


def main():
    raiz = Path(tempfile.mkdtemp(prefix="ape02_"))
    for parte in ("servidor", "cliente"):
        shutil.copytree(AQUI / parte, raiz / parte, ignore=shutil.ignore_patterns("__pycache__"))
    com = raiz / "comunicacion"
    servidor = None
    try:
        print("1) Servidor apagado: el cliente no recibe respuesta")
        assert lanzar(raiz, "cliente", "--nombre", "A", "--mensaje", "mensaje en espera",
                      "--latencia", "0", "--timeout", "1").wait() == 1

        print("\n2) Arranca el servidor: procesa el pendiente y atiende 3 mensajes")
        servidor = lanzar(raiz, "servidor", "--intervalo", "0.2")
        assert lanzar(raiz, "cliente", "--nombre", "A", "--latencia", "0.2", "--mensaje", "hola mundo",
                      "--mensaje", "sistemas distribuidos", "--mensaje", "canción ñandú").wait() == 0

        print("\n3) Tres clientes a la vez, 5 mensajes cada uno")
        clientes = [lanzar(raiz, "cliente", "--nombre", n, "--latencia", "0",
                           *[x for i in range(5) for x in ("--mensaje", f"{n} numero {i}")]) for n in "BCD"]
        assert [c.wait() for c in clientes] == [0, 0, 0]

        print("\n4) Reinicio del servidor: no reprocesa")
        servidor.terminate()
        servidor.wait()
        antes = (com / "salida_servidor.txt").read_text(encoding="utf-8")
        servidor = lanzar(raiz, "servidor", "--intervalo", "0.2")
        time.sleep(1.5)
        assert (com / "salida_servidor.txt").read_text(encoding="utf-8") == antes

        entrada = [json.loads(l) for l in (com / "entrada_servidor.txt").read_text(encoding="utf-8").splitlines()]
        salida = {d["id"]: d["respuesta"] for d in map(json.loads, antes.splitlines())}
        assert len(entrada) == len(salida) == len(antes.splitlines()) == 19
        assert all(salida[e["id"]] == e["mensaje"].upper() for e in entrada)
        print(f"\nCORRECTO: {len(entrada)} mensajes, 1 respuesta para cada uno, sin duplicados.")
    finally:
        if servidor:
            servidor.terminate()
            servidor.wait()
        shutil.rmtree(raiz, ignore_errors=True)


if __name__ == "__main__":
    main()
