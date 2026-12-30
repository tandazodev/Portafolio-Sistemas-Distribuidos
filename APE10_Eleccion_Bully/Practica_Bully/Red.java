import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/** Red simulada por eventos: el tiempo es simulado, no el del reloj del equipo. */
class Red {
    static final int LATENCIA = 10;   // ms por mensaje
    static final int TIMEOUT = 50;    // ms de espera por un OK (mayor que ida y vuelta)

    private record Evento(long tiempo, long orden, Runnable accion) implements Comparable<Evento> {
        public int compareTo(Evento o) {
            return tiempo != o.tiempo ? Long.compare(tiempo, o.tiempo) : Long.compare(orden, o.orden);
        }
    }

    private final List<Proceso> procesos = new ArrayList<>();
    private final PriorityQueue<Evento> eventos = new PriorityQueue<>();
    private final Map<Mensaje.Tipo, Integer> conteo = new EnumMap<>(Mensaje.Tipo.class);
    private final boolean soloMayor;
    private final boolean detalle;
    private long ahora;
    private long orden;
    private long ultimaEntrega;

    Red(int cantidad, boolean soloMayor, boolean detalle) {
        this.soloMayor = soloMayor;
        this.detalle = detalle;
        for (int i = 1; i <= cantidad; i++) procesos.add(new Proceso(i, this));
        procesos.forEach(p -> p.setCoordinador(cantidad));
    }

    List<Proceso> procesos() { return procesos; }
    Proceso proceso(int id) { return procesos.get(id - 1); }
    boolean soloMayor() { return soloMayor; }

    boolean esMayorActivo(int id) {
        return procesos.stream().filter(Proceso::estaActivo).mapToInt(p -> p.id).max().orElse(0) == id;
    }

    void registrar(String texto) {
        if (detalle) System.out.printf("[t=%4d ms] %s%n", ahora, texto);
    }

    void programar(int demora, Runnable accion) {
        eventos.add(new Evento(ahora + demora, orden++, accion));
    }

    void enviar(Mensaje m) {
        conteo.merge(m.tipo(), 1, Integer::sum);
        registrar(String.format("%-11s P%d -> P%d", m.tipo(), m.origen(), m.destino()));
        programar(LATENCIA, () -> {
            Proceso destino = proceso(m.destino());
            if (destino.estaActivo()) {
                ultimaEntrega = ahora;
                destino.recibir(m);
            } else {
                registrar("            (P" + m.destino() + " esta caido, no responde)");
            }
        });
    }

    /** El proceso indicado detecta la falla y se simula hasta que no queden eventos. */
    Resultado eleccion(int iniciador) {
        conteo.clear();
        ahora = orden = ultimaEntrega = 0;
        proceso(iniciador).iniciarEleccion();
        while (!eventos.isEmpty()) {
            Evento e = eventos.poll();
            ahora = e.tiempo();
            e.accion().run();
        }
        int lider = proceso(iniciador).getCoordinador();
        boolean acuerdo = procesos.stream().filter(Proceso::estaActivo)
                .allMatch(p -> p.getCoordinador() == lider) && esMayorActivo(lider);
        // Si queda un solo proceso activo no hay entregas: converge al vencer la espera
        return new Resultado(lider, acuerdo, Map.copyOf(conteo), ultimaEntrega > 0 ? ultimaEntrega : TIMEOUT);
    }

    record Resultado(int coordinador, boolean correcto, Map<Mensaje.Tipo, Integer> conteo, long convergencia) {
        int de(Mensaje.Tipo t) { return conteo.getOrDefault(t, 0); }
        int total() { return conteo.values().stream().mapToInt(Integer::intValue).sum(); }
    }
}
