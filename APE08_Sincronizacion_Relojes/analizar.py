"""Extrae resultados de las capturas (tshark) y los cruza con los logs."""
import json
import statistics as st
import subprocess
from comun import PUERTOS

TSHARK = r"C:\Program Files\Wireshark\tshark.exe"


def paquetes(alg):
    campos = ["frame.number", "frame.time_epoch", "ip.src", "ip.dst", "frame.len",
              "udp.payload", "tcp.payload", "tcp.stream"]
    orden = [TSHARK, "-n", "-r", f"capturas/{alg}.pcap", "-T", "fields", "-E", "separator=|"]
    for c in campos:
        orden += ["-e", c]
    out = subprocess.run(orden, capture_output=True, text=True, check=True).stdout
    res = []
    for l in out.splitlines():
        n, t, src, dst, tam, u, tc, flujo = l.split("|")
        cuerpo = bytes.fromhex((u or tc).replace(":", ""))
        res.append({"n": int(n), "t": float(t), "de": int(src.split(".")[-1]) - 9,
                    "a": int(dst.split(".")[-1]) - 9, "tam": int(tam),
                    "udp": bool(u), "flujo": flujo,
                    "msg": json.loads(cuerpo) if cuerpo else None})
    t0 = res[0]["t"]
    for p in res:
        p["rel"] = p["t"] - t0
    return res


def log(alg, pc):
    return [json.loads(l) for l in open(f"logs/{alg}_PC{pc}.jsonl", encoding="utf-8")]


def resumen(v):
    v = sorted(v)
    return {"n": len(v), "media": st.mean(v), "mediana": st.median(v),
            "p95": v[int(.95 * (len(v) - 1))], "min": v[0], "max": v[-1], "desv": st.stdev(v)}


def cristian():
    ps, filas = paquetes("cristian"), []
    for pc in range(2, 6):
        ida = {p["msg"]["id"]: p for p in ps if p["de"] == pc}
        vta = {p["msg"]["id"]: p for p in ps if p["a"] == pc}
        for r in log("cristian", pc):
            q, s = ida[r["id"]], vta[r["id"]]
            filas.append({"pc": pc, "id": r["id"], "rel": q["rel"], "n1": q["n"], "n2": s["n"],
                          "rel2": s["rel"], "t1": r["t1"], "t2": r["t2"], "t3": r["t3"],
                          "ws": (s["t"] - q["t"]) * 1e3, "app": r["rtt"] * 1e3,
                          "ajuste": r["ajuste"], "antes": r["desfase_antes"],
                          "error": r["desfase_despues"] * 1e3,
                          # latencias reales de ida y vuelta segun captura y t2
                          "ida": (r["t2"] - q["t"]) * 1e3, "vuelta": (s["t"] - r["t2"]) * 1e3})
    return filas


def berkeley():
    ps = paquetes("berkeley")
    finales = {n: log("berkeley", n)[-1]["desfase"] for n in range(1, 6)}
    m = log("berkeley", 1)
    env = {p["a"]: p["t"] for p in ps if p["msg"]["tipo"] == "SOLICITUD"}
    ws = {p["de"]: (p["t"] - env[p["de"]]) * 1e3 for p in ps if p["msg"]["tipo"] == "RESPUESTA"}
    resp = {r["esclavo"]: r for r in m if r["evento"] == "respuesta"}
    ajuste = {r["esclavo"]: r["sumar"] for r in m if r["evento"] == "ajuste"}
    cruda = {1: 0.0, **{n: r["dif_cruda"] for n, r in resp.items()}}
    ini = {1: 0, 2: 300, 3: -300, 4: 120, 5: -60}
    pr = sum(cruda.values()) / 5
    sin = {n: ini[n] + pr - cruda[n] for n in ini}   # que pasaria sin compensar RTT/2
    disp = lambda d: (max(d.values()) - min(d.values())) * 1e3
    return {"paquetes": ps, "finales": finales, "ws": ws, "ajuste": ajuste,
            "app": {n: r["rtt"] * 1e3 for n, r in resp.items()}, "cruda": cruda,
            "dif": {1: 0.0, **{n: r["dif"] for n, r in resp.items()}},
            "promedio": m[-1]["promedio"], "dispersion_ms": disp(finales),
            "dispersion_sin_ms": disp(sin)}


def causalidad(alg, clave):
    """Reconstruye happened-before (cierre transitivo) desde los logs."""
    evs, envio, ant = [], {}, {}
    for pc in range(1, 6):
        prev = None
        for e in log(alg, pc):
            i = len(evs)
            evs.append(e)
            ant[i] = [prev] if prev is not None else []
            prev = i
            if e["evento"] == "envio":
                envio[e["id"]] = i
    for i, e in enumerate(evs):
        if e["evento"] == "recepcion":
            ant[i].append(envio[e["id"]])
    memo = {}

    def pasado(i):
        if i not in memo:
            memo[i] = set(ant[i]).union(*(pasado(j) for j in ant[i]))
        return memo[i]
    n = len(evs)
    hb = {(j, i) for i in range(n) for j in pasado(i)}
    conc = [(i, j) for i in range(n) for j in range(i + 1, n)
            if (i, j) not in hb and (j, i) not in hb]
    return evs, hb, conc


def lamport():
    evs, hb, conc = causalidad("lamport", "L")
    return {"eventos": len(evs), "pares_hb": len(hb),
            "violaciones": sum(evs[i]["L"] >= evs[j]["L"] for i, j in hb),
            "concurrentes": len(conc),
            "conc_L_distinto": sum(evs[i]["L"] != evs[j]["L"] for i, j in conc),
            "paquetes": paquetes("lamport"),
            "recepciones": [e for e in evs if e["evento"] == "recepcion"],
            "envios": [e for e in evs if e["evento"] == "envio"]}


def vectores():
    from vectores import comparar
    evs, hb, conc = causalidad("vectores", "V")
    malos = sum(comparar(evs[i]["V"], evs[j]["V"]) != "->" for i, j in hb) + \
        sum(comparar(evs[i]["V"], evs[j]["V"]) != "||" for i, j in conc)
    return {"eventos": evs, "pares_hb": len(hb), "concurrentes": len(conc),
            "errores": malos, "paquetes": paquetes("vectores")}


def latencia():
    ps = paquetes("latencia")
    app = {}
    for r in log("latencia", 2):
        app.setdefault(r["modo"], []).append(r["rtt"] * 1e6)
    flujos = {}
    for p in ps:
        flujos.setdefault("udp" if p["udp"] else p["flujo"], []).append(p)
    persist = max((f for f in flujos if f != "udp"), key=lambda f: len(flujos[f]))
    ws = {"UDP": [], "TCP nueva conexion": [], "TCP persistente": []}
    cuenta = {k: [0, 0] for k in ws}
    for f, lista in flujos.items():
        modo = "UDP" if f == "udp" else "TCP persistente" if f == persist else "TCP nueva conexion"
        cuenta[modo][0] += len(lista)
        cuenta[modo][1] += sum(p["tam"] for p in lista)
        # RTT de datos: solicitud -> respuesta; en conexion nueva se cuenta desde el SYN
        q = lista[0] if modo == "TCP nueva conexion" else None
        for p in lista:
            if p["msg"] is None:
                continue
            if p["de"] == 2 and modo != "TCP nueva conexion":
                q = p
            elif p["de"] == 1:
                ws[modo].append((p["t"] - q["t"]) * 1e6)
    return {m: {"ws": resumen(ws[m]), "app": resumen(app[m]), "serie": ws[m],
                "paq": cuenta[m][0] / 200, "bytes": cuenta[m][1] / 200} for m in ws}


if __name__ == "__main__":
    r = {"cristian": cristian(), "berkeley": berkeley(), "lamport": lamport(),
         "vectores": vectores(), "latencia": latencia()}
    json.dump(r, open("resultados.json", "w"), indent=1)
    print("CRISTIAN ronda 0")
    for f in r["cristian"]:
        if f["id"] == 0 or (f["pc"] == 2 and 18 <= f["id"] <= 24):
            print({k: round(v, 6) if isinstance(v, float) else v for k, v in f.items()})
    c = r["cristian"]
    print("max |app-ws| ms", max(abs(f["app"] - f["ws"]) for f in c), "media", st.mean(f["app"] - f["ws"] for f in c))
    print("max |error-(ida-vta)/2|", max(abs(f["error"] - (f["ida"] - f["vuelta"]) / 2) for f in c))
    for pc in range(2, 6):
        x = [f for f in c if f["pc"] == pc]
        print(pc, "RTT", resumen([f["ws"] for f in x]), "|err|", resumen([abs(f["error"]) for f in x]), "err medio", st.mean(f["error"] for f in x))
    print("cota: |error|<=RTT/2 siempre:", all(abs(f["error"]) <= f["app"] / 2 + 1e-3 for f in c))
    b = r["berkeley"]
    print("BERKELEY", {k: v for k, v in b.items() if k != "paquetes"})
    for alg in ("cristian", "berkeley", "lamport", "vectores"):
        ps = paquetes(alg); print(alg, len(ps), "paq", sum(p["tam"] for p in ps), "bytes")
    for p in b["paquetes"]: print(p["n"], round(p["rel"], 6), p["de"], p["a"], p["tam"], p["msg"])
    l = r["lamport"]
    print("LAMPORT", {k: v for k, v in l.items() if isinstance(v, int)})
    for p in l["paquetes"]: print(p["n"], round(p["rel"], 6), p["de"], p["a"], p["msg"])
    v = r["vectores"]
    print("VECTORES", v["pares_hb"], v["concurrentes"], v["errores"])
    for e in v["eventos"]: print(e)
    for p in v["paquetes"]: print(p["n"], round(p["rel"], 6), p["de"], p["a"], p["msg"])
    for m, d in r["latencia"].items(): print(m, d["ws"], d["app"]["mediana"], d["paq"], d["bytes"])
