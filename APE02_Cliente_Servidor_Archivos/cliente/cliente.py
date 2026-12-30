"""APE 02 - CLIENTE.

Escribe mensajes en entrada_servidor.txt y espera la respuesta en
salida_servidor.txt. Solo conoce esos dos archivos, no como trabaja el servidor.
"""
import argparse
import json
import os
import time
import uuid
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[1] / "comunicacion"
ENTRADA = CARPETA / "entrada_servidor.txt"
SALIDA = CARPETA / "salida_servidor.txt"
CANDADO = CARPETA / "entrada.lock"


def tomar_candado(espera=5.0):
    """Exclusion mutua entre clientes: crear el archivo falla si ya existe."""
    limite = time.monotonic() + espera
    while True:
        try:
            os.close(os.open(CANDADO, os.O_CREAT | os.O_EXCL))
            return
        except (FileExistsError, PermissionError):
            if time.monotonic() > limite:
                raise TimeoutError(f"No se pudo tomar {CANDADO}; si ningun cliente esta activo, borralo.")
            time.sleep(0.02)


def enviar(cliente, mensaje):
    id_ = uuid.uuid4().hex[:8]
    linea = json.dumps({"id": id_, "cliente": cliente, "mensaje": mensaje}, ensure_ascii=False)
    CARPETA.mkdir(exist_ok=True)
    tomar_candado()
    try:
        with open(ENTRADA, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    finally:
        CANDADO.unlink()
    return id_


def buscar_respuesta(id_):
    if not SALIDA.exists():
        return None
    texto = SALIDA.read_text(encoding="utf-8")
    for linea in texto[: texto.rfind("\n") + 1].splitlines():
        if linea.strip():
            dato = json.loads(linea)
            if dato["id"] == id_:
                return dato["respuesta"]
    return None


def consultar(cliente, mensaje, latencia, timeout):
    id_ = enviar(cliente, mensaje)
    print(f"[{cliente}] enviado ({id_}): {mensaje}", flush=True)
    time.sleep(latencia)  # latencia simulada
    limite = time.monotonic() + timeout
    while time.monotonic() < limite:
        respuesta = buscar_respuesta(id_)
        if respuesta is not None:
            print(f"[{cliente}] respuesta ({id_}): {respuesta}", flush=True)
            return respuesta
        time.sleep(0.2)
    print(f"[{cliente}] sin respuesta en {timeout:.0f} s. ¿Esta activo el servidor? "
          "El mensaje queda en el archivo y se procesara cuando arranque.", flush=True)
    return None


def main():
    p = argparse.ArgumentParser(description="Cliente que se comunica por archivos")
    p.add_argument("--nombre", default="cliente1")
    p.add_argument("--mensaje", action="append", help="envia este mensaje y termina (se puede repetir)")
    p.add_argument("--latencia", type=float, default=1.0)
    p.add_argument("--timeout", type=float, default=10.0)
    args = p.parse_args()

    if args.mensaje:
        ok = [consultar(args.nombre, m, args.latencia, args.timeout) is not None for m in args.mensaje]
        raise SystemExit(0 if all(ok) else 1)

    while True:
        try:
            mensaje = input("Mensaje ('salir' para terminar): ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if mensaje.lower() == "salir":
            break
        if mensaje:
            consultar(args.nombre, mensaje, args.latencia, args.timeout)


if __name__ == "__main__":
    main()
