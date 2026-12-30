package com.newsproject.bft;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Parte 1: elige coordinador al nodo activo de mayor identificador (practica 10). */
public class EleccionBully {
    private final Map<Integer, Nodo> nodos;
    private final Red red;
    private final Set<Integer> convocaron = new HashSet<>();
    private int coordinador;

    public EleccionBully(Map<Integer, Nodo> nodos, Red red) {
        this.nodos = nodos;
        this.red = red;
    }

    public int elegir(int iniciador) {
        convocaron.clear();
        convocar(iniciador);
        return coordinador;
    }

    private void convocar(int id) {
        if (!convocaron.add(id)) return;
        boolean hayMayor = false;
        for (int otro : nodos.keySet()) {
            if (otro <= id) continue;
            if (red.enviar(new Mensaje(Mensaje.Tipo.ELECCION, id, otro, null, null))) {
                red.enviar(new Mensaje(Mensaje.Tipo.OK, otro, id, null, null));
                hayMayor = true;
                convocar(otro);
            }
        }
        if (!hayMayor) {
            coordinador = id;
            for (int otro : nodos.keySet()) {
                if (otro != id) red.enviar(new Mensaje(Mensaje.Tipo.COORDINADOR, id, otro, null, null));
            }
        }
    }
}
