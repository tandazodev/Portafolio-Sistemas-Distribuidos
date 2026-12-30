package com.newsproject.bft;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.TreeMap;
import java.util.TreeSet;

/** Una ronda: propuesta, votos, retransmision OM(m), decision local y revision del coordinador. */
public class RondaConsenso {
    /** Resultado de la ronda; los mapas usan el id del nodo como clave. */
    public record Resultado(Map<Integer, Map<Integer, Voto>> recibidos, Map<Integer, Voto> simple,
                            Map<Integer, Voto> bft, Voto decisionFinal, TreeSet<Integer> sospechosos,
                            boolean simpleCorrecta, boolean bftCorrecta, int mensajes) { }

    private final Map<Integer, Nodo> porId;
    private final int coordinador;
    private final Random rng;
    private final Red red;

    public RondaConsenso(Map<Integer, Nodo> porId, int coordinador, Random rng) {
        this.porId = porId;
        this.coordinador = coordinador;
        this.rng = rng;
        this.red = new Red(porId);
    }

    public Resultado ejecutar(String propuesta) {
        List<Integer> ids = new ArrayList<>(porId.keySet());
        for (int d : ids) {
            if (d != coordinador) red.enviar(new Mensaje(Mensaje.Tipo.PROPUESTA, coordinador, d, null, propuesta));
        }

        // Votos: recibidos[j][k] es lo que j recibio directamente de k
        Map<Integer, Map<Integer, Voto>> enviados = new HashMap<>();
        Map<Integer, Map<Integer, Voto>> recibidos = new TreeMap<>();
        for (int j : ids) recibidos.put(j, new TreeMap<>(Map.of(j, porId.get(j).getVotoPropio())));
        for (int k : ids) {
            List<Integer> destinos = ids.stream().filter(x -> x != k).toList();
            Map<Integer, Voto> envio = porId.get(k).votosParaEnviar(destinos, rng);
            envio.forEach((j, v) -> red.enviar(new Mensaje(Mensaje.Tipo.VOTO, k, j, v, null)));
            enviados.put(k, envio);
        }
        for (int j : ids) {
            for (Mensaje m : red.recibir(j, Mensaje.Tipo.VOTO)) recibidos.get(j).put(m.origen(), m.voto());
        }

        // OM(m) sobre el voto de cada nodo k: acordado[j][k] es el valor que j acepta como voto de k
        int m = (ids.size() - 1) / 3;
        Map<Integer, Map<Integer, Map<Integer, Voto>>> reportes = new HashMap<>();
        Map<Integer, Map<Integer, Voto>> acordado = new HashMap<>();
        for (int j : ids) {
            reportes.put(j, new HashMap<>());
            acordado.put(j, new HashMap<>(Map.of(j, porId.get(j).getVotoPropio())));
        }
        for (int k : ids) {
            List<Integer> tenientes = ids.stream().filter(x -> x != k).toList();
            om(m, enviados.get(k), tenientes, List.of(k), reportes).forEach((j, v) -> acordado.get(j).put(k, v));
        }

        Map<Integer, Voto> simple = new TreeMap<>();
        Map<Integer, Voto> bft = new TreeMap<>();
        for (int j : ids) {
            simple.put(j, mayoria(recibidos.get(j).values(), ids.size()));
            bft.put(j, mayoria(acordado.get(j).values(), ids.size()));
            if (j != coordinador) red.enviar(new Mensaje(Mensaje.Tipo.DECISION, j, coordinador, bft.get(j), null));
        }

        // El coordinador compara lo que k le envio con lo que otros dicen haber recibido de k
        TreeSet<Integer> sospechosos = new TreeSet<>();
        reportes.get(coordinador).forEach((informante, sobre) -> sobre.forEach((k, v) -> {
            if (v != recibidos.get(coordinador).get(k)) sospechosos.add(k);
        }));

        return new Resultado(recibidos, simple, bft, bft.get(coordinador), sospechosos,
                correcta(simple), correcta(bft), red.total());
    }

    /**
     * Mensajes orales OM(m) de Lamport, Shostak y Pease. enviado[j] es lo que el comandante mando
     * a j; devuelve el valor que decide cada teniente. reportes[j][i][k]: i le dijo a j que k voto v.
     */
    private Map<Integer, Voto> om(int nivel, Map<Integer, Voto> enviado, List<Integer> tenientes,
                                  List<Integer> camino,
                                  Map<Integer, Map<Integer, Map<Integer, Voto>>> reportes) {
        if (nivel == 0) return enviado;
        Map<Integer, Map<Integer, Voto>> sub = new HashMap<>();
        for (int i : tenientes) {
            List<Integer> otros = tenientes.stream().filter(x -> x != i).toList();
            Map<Integer, Voto> reenvio = new HashMap<>();
            for (int j : otros) {
                Voto v = porId.get(i).isBizantino() ? (rng.nextBoolean() ? Voto.SI : Voto.NO) : enviado.get(i);
                reenvio.put(j, v);
                red.enviar(new Mensaje(Mensaje.Tipo.RETRANSMISION, i, j, v, null));
                if (camino.size() == 1) {
                    reportes.get(j).computeIfAbsent(i, x -> new HashMap<>()).put(camino.get(0), v);
                }
            }
            List<Integer> nuevoCamino = new ArrayList<>(camino);
            nuevoCamino.add(i);
            sub.put(i, om(nivel - 1, reenvio, otros, nuevoCamino, reportes));
        }
        Map<Integer, Voto> decision = new HashMap<>();
        for (int j : tenientes) {
            List<Voto> valores = new ArrayList<>();
            valores.add(enviado.get(j));
            for (int i : tenientes) if (i != j) valores.add(sub.get(i).get(j));
            decision.put(j, mayoria(valores, valores.size()));
        }
        return decision;
    }

    /** SI solo con mayoria estricta; el empate rechaza. */
    static Voto mayoria(Collection<Voto> votos, int n) {
        return 2 * votos.stream().filter(v -> v == Voto.SI).count() > n ? Voto.SI : Voto.NO;
    }

    /** Acuerdo (los honestos deciden igual) y validez (si votaron igual, deciden ese valor). */
    private boolean correcta(Map<Integer, Voto> decisiones) {
        List<Nodo> honestos = porId.values().stream().filter(n -> !n.isBizantino()).toList();
        List<Voto> d = honestos.stream().map(n -> decisiones.get(n.getId())).distinct().toList();
        List<Voto> v = honestos.stream().map(Nodo::getVotoPropio).distinct().toList();
        return d.size() == 1 && (v.size() > 1 || d.get(0) == v.get(0));
    }
}
