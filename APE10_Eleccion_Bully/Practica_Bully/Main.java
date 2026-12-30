/**
 * Practica 10: algoritmo Bully.
 *   java Main              ejecuta todo con 5 procesos
 *   java Main 8            la simulacion de la falla con 8 procesos
 */
public class Main {
    public static void main(String[] args) {
        int n = 5;
        if (args.length > 0) {
            try {
                n = Integer.parseInt(args[0]);
            } catch (NumberFormatException e) {
                n = 0;
            }
            if (n < 3 || n > 100) {
                System.out.println("Indica una cantidad de procesos entre 3 y 100.");
                System.exit(1);
            }
        }
        boolean ok = falla(n, true) & falla(n, false) & fallaMultiple(n) & recuperacion(n);
        ok &= comparar();
        System.out.println(ok ? "\nTodas las elecciones fueron correctas."
                              : "\nERROR: hubo elecciones incorrectas.");
        System.exit(ok ? 0 : 1);
    }

    static void titulo(String t) {
        System.out.println("\n========== " + t + " ==========");
    }

    static boolean mostrar(Red red, Red.Resultado r) {
        System.out.println("-- Estado final:");
        for (Proceso p : red.procesos()) {
            System.out.println("   P" + p.id + ": " + (!p.estaActivo() ? "INACTIVO"
                    : p.id == r.coordinador() ? "ACTIVO - COORDINADOR"
                    : "ACTIVO (coordinador: P" + p.getCoordinador() + ")"));
        }
        System.out.printf("-- Nuevo coordinador: P%d | Mensajes: %d (ELECTION %d, OK %d, COORDINATOR %d)"
                        + " | Convergencia: %d ms simulados%n",
                r.coordinador(), r.total(), r.de(Mensaje.Tipo.ELECTION), r.de(Mensaje.Tipo.OK),
                r.de(Mensaje.Tipo.COORDINATOR), r.convergencia());
        return r.correcto();
    }

    /** Parte 3 de la guia: cae el coordinador y P2 lo detecta. */
    static boolean falla(int n, boolean modoGuia) {
        titulo("Falla de P" + n + (modoGuia ? " (procedimiento de la guia)" : " (Bully completo)"));
        Red red = new Red(n, modoGuia, true);
        System.out.println("Coordinador inicial: P" + n + ". P" + n + " falla y P2 lo detecta.");
        red.proceso(n).desactivar();
        return mostrar(red, red.eleccion(2));
    }

    static boolean fallaMultiple(int n) {
        titulo("Falla simultanea de P" + n + " y P" + (n - 1));
        Red red = new Red(n, false, true);
        red.proceso(n).desactivar();
        red.proceso(n - 1).desactivar();
        return mostrar(red, red.eleccion(1));
    }

    static boolean recuperacion(int n) {
        titulo("P" + n + " se recupera y retoma el puesto");
        Red red = new Red(n, false, true);
        red.proceso(n).desactivar();
        System.out.println("(primero, eleccion sin P" + n + ")");
        boolean previa = red.eleccion(2).correcto();
        System.out.println("(vuelve P" + n + ")");
        red.proceso(n).reactivar();
        return mostrar(red, red.eleccion(n)) && previa;
    }

    /** Parte 4: mensajes y convergencia segun la cantidad de procesos. */
    static boolean comparar() {
        titulo("Comparacion con distinta cantidad de procesos");
        System.out.println("(cae el de mayor ID; latencia " + Red.LATENCIA + " ms, espera " + Red.TIMEOUT + " ms)");
        System.out.printf("%4s | %13s | %14s | %14s | %16s%n", "N", "guia, det. P2",
                "completo, P2", "peor caso, P1", "convergencia ms");
        boolean ok = true;
        for (int n : new int[] {3, 5, 7, 10, 20, 50}) {
            Red.Resultado guia = medir(n, true, 2), completo = medir(n, false, 2), peor = medir(n, false, 1);
            ok &= guia.correcto() && completo.correcto() && peor.correcto();
            System.out.printf("%4d | %13d | %14d | %14d | %16d%n", n, guia.total(), completo.total(),
                    peor.total(), peor.convergencia());
        }
        return ok;
    }

    static Red.Resultado medir(int n, boolean modoGuia, int detecta) {
        Red red = new Red(n, modoGuia, false);
        red.proceso(n).desactivar();
        return red.eleccion(detecta);
    }
}
