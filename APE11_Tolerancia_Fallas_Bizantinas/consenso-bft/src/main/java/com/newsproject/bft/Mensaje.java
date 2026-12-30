package com.newsproject.bft;

/** Mensajes del Bully (ELECCION, OK, COORDINADOR) y del consenso (los demas). */
public record Mensaje(Tipo tipo, int origen, int destino, Voto voto, String detalle) {
    public enum Tipo { ELECCION, OK, COORDINADOR, PROPUESTA, VOTO, RETRANSMISION, DECISION }
}
