package com.newsproject.bft;

import java.io.File;
import java.io.IOException;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.TreeMap;
import java.util.stream.Collectors;
import org.jfree.data.category.DefaultCategoryDataset;

/** Ejecuta las cuatro partes de la practica 11 y guarda los resultados. */
public class Simulador {
    static final String[] SERVICIOS = {"ingesta", "clasificacion", "busqueda", "usuarios",
            "notificaciones", "gateway", "frontend"};
    static final int RONDAS = 50;
    static final long SEMILLA = 11;
    private static PrintWriter registro;

    public static void main(String[] args) throws IOException {
        Locale.setDefault(Locale.ROOT);
        System.setProperty("java.awt.headless", "true");
        File dir = new File(args.length > 0 ? args[0] : "resultados");
        dir.mkdirs();
        boolean ok;
        try (PrintWriter salida = archivo(dir, "salida.txt")) {
            registro = salida;
            parte1();
            parte2();
            parte3();
            ok = parte4(dir);
        }
        System.out.println("\nResultados guardados en " + dir.getAbsolutePath());
        System.exit(ok ? 0 : 1);
    }

    static PrintWriter archivo(File dir, String nombre) throws IOException {
        return new PrintWriter(new File(dir, nombre), StandardCharsets.UTF_8);
    }

    static void log(String formato, Object... args) {
        String linea = String.format(formato, args);
        System.out.println(linea);
        registro.println(linea);
    }

    /** Crea n nodos; los f primeros son bizantinos, asi el coordinador (mayor id) es honesto. */
    static Map<Integer, Nodo> crear(int n, int f, boolean divididos) {
        Map<Integer, Nodo> nodos = new TreeMap<>();
        for (int i = 1; i <= n; i++) {
            Nodo nodo = new Nodo(i, SERVICIOS[i - 1], i <= f);
            if (divididos && i > f && (i - f) % 2 == 0) nodo.setVotoPropio(Voto.NO);
            nodos.put(i, nodo);
        }
        return nodos;
    }

    static int elegir(Map<Integer, Nodo> nodos, int iniciador, String evento) {
        Red red = new Red(nodos);
        int c = new EleccionBully(nodos, red).elegir(iniciador);
        log("%-22s inicia %s | mensajes %s | coordinador: %s", evento, nodos.get(iniciador), red.conteo(), nodos.get(c));
        return c;
    }

    static void parte1() {
        log("===== PARTE 1: coordinador elegido con Bully =====");
        Map<Integer, Nodo> nodos = crear(4, 0, false);
        elegir(nodos, 1, "Arranque del sistema:");
        nodos.get(4).setActivo(false);
        elegir(nodos, 2, "Cae N4:");
        nodos.get(4).setActivo(true);
        elegir(nodos, 4, "N4 vuelve:");
    }

    static void parte2() {
        log("%n===== PARTE 2: consenso sin nodos bizantinos (N = 4) =====");
        detallar(crear(4, 0, false), 1);
    }

    static void parte3() {
        log("%n===== PARTE 3: dos nodos bizantinos, N1* y N2* (N = 4) =====");
        detallar(crear(4, 2, false), 5);
        log("%n===== PARTE 3b: un bizantino, N1*, y votos honestos divididos (N = 4) =====");
        detallar(crear(4, 1, true), 3);
    }

    static void detallar(Map<Integer, Nodo> nodos, int rondas) {
        Random rng = new Random(SEMILLA);
        for (int r = 1; r <= rondas; r++) {
            RondaConsenso.Resultado x = new RondaConsenso(nodos, nodos.size(), rng).ejecutar("Aprobar Transacción #" + r);
            log("Ronda %d: Aprobar Transacción #%d", r, r);
            for (Nodo n : nodos.values()) {
                if (n.isBizantino()) continue;
                int id = n.getId();
                log("   N%d vota %s | recibidos (N1..N%d): %-12s | decision simple: %s | decision BFT: %s", id,
                        n.getVotoPropio(), nodos.size(), unir(x.recibidos().get(id)), x.simple().get(id), x.bft().get(id));
            }
            log("   Decision final (coordinador N%d, BFT): %s | consenso correcto: simple %s, BFT %s | sospechosos: %s | mensajes: %d",
                    nodos.size(), x.decisionFinal(), siNo(x.simpleCorrecta()), siNo(x.bftCorrecta()), x.sospechosos(), x.mensajes());
        }
    }

    static String unir(Map<Integer, Voto> votos) {
        return votos.values().stream().map(Voto::name).collect(Collectors.joining(" "));
    }

    static String siNo(boolean b) { return b ? "si" : "no"; }

    static boolean parte4(File dir) throws IOException {
        log("%n===== PARTE 4: %d rondas por escenario (semilla %d) =====", RONDAS, SEMILLA);
        log("%2s %2s %7s %-10s %8s %6s %11s %11s %9s", "N", "f", "N>=3f+1", "votos", "simple %", "BFT %",
                "detectados%", "falsos/ron", "msj/ronda");
        boolean teoria = true;
        Map<Integer, DefaultCategoryDataset> graficas = new TreeMap<>(Map.of(4, new DefaultCategoryDataset(), 7, new DefaultCategoryDataset()));
        try (PrintWriter rondas = archivo(dir, "rondas.csv"); PrintWriter resumen = archivo(dir, "resumen.csv")) {
            rondas.println("n,f,votos,ronda,recibidos,simple,bft,simple_correcta,bft_correcta,sospechosos,mensajes");
            resumen.println("n,f,cumple_3f1,votos,simple_pct,bft_pct,bizantinos_detectados_pct,honestos_senalados_por_ronda,mensajes_ronda");
            for (int n : new int[] {4, 7}) {
                for (boolean divididos : new boolean[] {false, true}) {
                    for (int f = 0; f <= (n == 4 ? 2 : 3); f++) {
                        Map<Integer, Nodo> nodos = crear(n, f, divididos);
                        String votos = divididos ? "divididos" : "unanimes";
                        Random rng = new Random(SEMILLA);
                        int simple = 0, bft = 0, detectados = 0, falsos = 0, mensajes = 0;
                        for (int r = 1; r <= RONDAS; r++) {
                            RondaConsenso.Resultado x = new RondaConsenso(nodos, n, rng).ejecutar("Aprobar Transacción #" + r);
                            if (x.simpleCorrecta()) simple++;
                            if (x.bftCorrecta()) bft++;
                            for (int s : x.sospechosos()) {
                                if (nodos.get(s).isBizantino()) detectados++; else falsos++;
                            }
                            mensajes = x.mensajes();
                            rondas.println(String.join(",", "" + n, "" + f, votos, "" + r,
                                    x.recibidos().values().stream().map(Simulador::unir).collect(Collectors.joining("|")),
                                    unir(x.simple()), unir(x.bft()), siNo(x.simpleCorrecta()), siNo(x.bftCorrecta()),
                                    x.sospechosos().stream().map(s -> "N" + s).collect(Collectors.joining(" ")), "" + mensajes));
                        }
                        boolean cumple = n >= 3 * f + 1;
                        if (cumple && bft != RONDAS) teoria = false;
                        String det = f == 0 ? "-" : String.format("%.0f", 100.0 * detectados / (f * RONDAS));
                        List<Object> fila = List.of(n, f, siNo(cumple), votos, 100 * simple / RONDAS, 100 * bft / RONDAS,
                                det, String.format("%.2f", (double) falsos / RONDAS), mensajes);
                        log("%2d %2d %7s %-10s %8d %6d %11s %11s %9d", fila.toArray());
                        resumen.println(fila.stream().map(String::valueOf).collect(Collectors.joining(",")));
                        graficas.get(n).addValue(100 * simple / RONDAS, "Simple, " + votos, "f = " + f);
                        graficas.get(n).addValue(100 * bft / RONDAS, "BFT, " + votos, "f = " + f);
                    }
                }
            }
        }
        for (int n : graficas.keySet()) {
            Graficas.barras(graficas.get(n), "Consenso correcto con N = " + n, new File(dir, "consenso_n" + n + ".png"));
        }
        log(teoria ? "%nCuando N >= 3f+1, la votacion BFT llego a consenso correcto en todas las rondas."
                   : "%nERROR: la votacion BFT fallo en un escenario que cumple N >= 3f+1.");
        return teoria;
    }
}
