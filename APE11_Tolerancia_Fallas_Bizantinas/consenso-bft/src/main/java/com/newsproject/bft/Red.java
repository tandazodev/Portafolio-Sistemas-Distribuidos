package com.newsproject.bft;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** Red simulada: entrega cada mensaje en el buzon del destino si esta activo y los cuenta. */
public class Red {
    private final Map<Integer, Nodo> nodos;
    private final Map<Integer, List<Mensaje>> buzones = new java.util.HashMap<>();
    private final Map<Mensaje.Tipo, Integer> conteo = new EnumMap<>(Mensaje.Tipo.class);

    public Red(Map<Integer, Nodo> nodos) {
        this.nodos = nodos;
        nodos.keySet().forEach(id -> buzones.put(id, new ArrayList<>()));
    }

    /** Devuelve true si el destino recibio el mensaje. */
    public boolean enviar(Mensaje m) {
        conteo.merge(m.tipo(), 1, Integer::sum);
        if (!nodos.get(m.destino()).isActivo()) return false;
        buzones.get(m.destino()).add(m);
        return true;
    }

    /** Retira y devuelve los mensajes de un tipo que tiene un nodo en su buzon. */
    public List<Mensaje> recibir(int id, Mensaje.Tipo tipo) {
        List<Mensaje> r = buzones.get(id).stream().filter(m -> m.tipo() == tipo).toList();
        buzones.get(id).removeAll(r);
        return r;
    }

    public int total() { return conteo.values().stream().mapToInt(Integer::intValue).sum(); }

    public Map<Mensaje.Tipo, Integer> conteo() { return conteo; }
}
