"""APE 02 - SERVIDOR.

Revisa periodicamente entrada_servidor.txt, procesa cada mensaje nuevo y
escribe el resultado en salida_servidor.txt.

Formato de cada linea (un objeto JSON por linea):
    entrada: {"id": "...", "cliente": "...", "mensaje": "..."}
    salida:  {"id": "...", "respuesta": "..."}
"""
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[1] / "comunicacion"
ENTRADA = CARPETA / "entrada_servidor.txt"
SALIDA = CARPETA / "salida_servidor.txt"


def log(texto):
    print(f"[{datetime.now():%H:%M:%S}] {texto}", flush=True)


def leer_lineas(ruta):
    """Devuelve solo las lineas completas: si un cliente esta a mitad de una
    escritura, su linea aun no termina en salto y se leera en la siguiente vuelta."""
    if not ruta.exists():
        return []
    texto = ruta.read_text(encoding="utf-8")
    return texto[: texto.rfind("\n") + 1].splitlines()


def procesar(mensaje, operacion):
    return mensaje[::-1] if operacion == "invertir" else mensaje.upper()


def ids_respondidos():
    """Los mensajes ya respondidos estan en la salida: por eso el servidor
    puede reiniciarse sin reprocesarlos."""
    return {json.loads(linea)["id"] for linea in leer_lineas(SALIDA) if linea.strip()}


def revisar(respondidos, operacion):
    """Una revision del archivo de entrada. Devuelve cuantos mensajes proceso."""
    nuevos = 0
    for linea in leer_lineas(ENTRADA):
        if not linea.strip():
            continue
        try:
            peticion = json.loads(linea)
            id_, mensaje = peticion["id"], peticion["mensaje"]
        except (ValueError, KeyError, TypeError):
            if linea not in respondidos:
                log(f"Linea con formato invalido, se ignora: {linea!r}")
                respondidos.add(linea)
            continue
        if id_ in respondidos:
            continue
        respuesta = procesar(mensaje, operacion)
        with open(SALIDA, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": id_, "respuesta": respuesta}, ensure_ascii=False) + "\n")
        respondidos.add(id_)
        nuevos += 1
        log(f"{peticion.get('cliente', '?')}: {mensaje!r} -> {respuesta!r}")
    return nuevos


def main():
    p = argparse.ArgumentParser(description="Servidor que se comunica por archivos")
    p.add_argument("--operacion", choices=["mayusculas", "invertir"], default="mayusculas")
    p.add_argument("--intervalo", type=float, default=1.0, help="segundos entre revisiones")
    args = p.parse_args()

    CARPETA.mkdir(exist_ok=True)
    ENTRADA.touch()
    SALIDA.touch()
    respondidos = ids_respondidos()
    log(f"Servidor activo ({args.operacion}). Ya respondidos: {len(respondidos)}. Ctrl+C para salir.")
    try:
        while True:
            revisar(respondidos, args.operacion)
            time.sleep(args.intervalo)
    except KeyboardInterrupt:
        log("Servidor detenido.")


if __name__ == "__main__":
    main()
