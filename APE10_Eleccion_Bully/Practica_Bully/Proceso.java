/** Proceso del sistema distribuido: ID unico, estado y envio de mensajes. */
class Proceso {
    final int id;
    private final Red red;
    private boolean activo = true;
    private int coordinador;
    private boolean enEleccion;
    private boolean recibioOk;

    Proceso(int id, Red red) {
        this.id = id;
        this.red = red;
    }

    boolean estaActivo() { return activo; }
    int getCoordinador() { return coordinador; }
    void setCoordinador(int id) { coordinador = id; }

    void desactivar() {
        activo = false;
        enEleccion = false;
    }

    void reactivar() { activo = true; }

    void enviar(Mensaje.Tipo tipo, int destino) {
        red.enviar(new Mensaje(tipo, id, destino));
    }

    /** Envia ELECTION a los procesos de ID superior y espera sus OK. */
    void iniciarEleccion() {
        if (!activo || enEleccion) return;
        enEleccion = true;
        recibioOk = false;
        red.registrar("P" + id + " inicia una eleccion");
        for (Proceso p : red.procesos()) {
            if (p.id > id) enviar(Mensaje.Tipo.ELECTION, p.id);
        }
        red.programar(Red.TIMEOUT, this::venceEspera);
    }

    private void venceEspera() {
        if (!activo || !enEleccion) return;
        enEleccion = false;
        if (recibioOk) return;      // un proceso mayor se encarga
        coordinador = id;
        red.registrar("P" + id + " no recibio OK: se proclama COORDINADOR");
        for (Proceso p : red.procesos()) {
            if (p.id != id) enviar(Mensaje.Tipo.COORDINATOR, p.id);
        }
    }

    void recibir(Mensaje m) {
        switch (m.tipo()) {
            case ELECTION -> {
                enviar(Mensaje.Tipo.OK, m.origen());
                // Bully completo: todo proceso mayor convoca su propia eleccion.
                // Modo guia: solo lo hace el de mayor ID activo.
                if (!red.soloMayor() || red.esMayorActivo(id)) iniciarEleccion();
            }
            case OK -> recibioOk = true;
            case COORDINATOR -> {
                coordinador = m.origen();
                enEleccion = false;
            }
        }
    }
}
