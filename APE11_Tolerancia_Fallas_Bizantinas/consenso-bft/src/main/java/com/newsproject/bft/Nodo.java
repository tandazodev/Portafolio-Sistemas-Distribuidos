package com.newsproject.bft;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** Nodo que representa un servicio de newsproject. Puede ser honesto o bizantino. */
public class Nodo {
    private final int id;
    private final String servicio;
    private final boolean bizantino;
    private boolean activo = true;
    private Voto votoPropio = Voto.SI;

    public Nodo(int id, String servicio, boolean bizantino) {
        this.id = id;
        this.servicio = servicio;
        this.bizantino = bizantino;
    }

    public int getId() { return id; }
    public boolean isBizantino() { return bizantino; }
    public boolean isActivo() { return activo; }
    public void setActivo(boolean activo) { this.activo = activo; }
    public Voto getVotoPropio() { return votoPropio; }
    public void setVotoPropio(Voto v) { votoPropio = v; }

    /** Honesto: el mismo voto a todos. Bizantino: al menos un SI y al menos un NO, al azar. */
    public Map<Integer, Voto> votosParaEnviar(List<Integer> destinos, Random rng) {
        Map<Integer, Voto> r = new HashMap<>();
        if (!bizantino) {
            destinos.forEach(d -> r.put(d, votoPropio));
            return r;
        }
        List<Integer> orden = new ArrayList<>(destinos);
        Collections.shuffle(orden, rng);
        int cuantosSi = 1 + rng.nextInt(Math.max(1, orden.size() - 1));
        for (int i = 0; i < orden.size(); i++) {
            r.put(orden.get(i), i < cuantosSi ? Voto.SI : Voto.NO);
        }
        return r;
    }

    @Override
    public String toString() { return "N" + id + (bizantino ? "*" : "") + " (" + servicio + ")"; }
}
