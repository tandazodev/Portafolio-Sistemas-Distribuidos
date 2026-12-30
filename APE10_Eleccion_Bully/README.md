# APE 10. Elección de coordinador con el algoritmo Bully

Simulación en Java de cinco procesos que eligen un nuevo coordinador cuando el actual falla.

## Ejecución

```bash
cd Practica_Bully
javac -encoding UTF-8 -d out *.java
java -cp out Main        # 5 procesos, como pide la guía
java -cp out Main 8      # otra cantidad, entre 3 y 100
```

Requiere JDK 17 o superior, sin dependencias. El programa muestra:

1. La falla de P5 detectada por P2, con el procedimiento de la guía.
2. La misma falla con el Bully completo, donde cada proceso mayor convoca su propia elección.
3. La falla simultánea de P5 y P4.
4. La recuperación de P5, que retoma el puesto.
5. Una tabla de mensajes y convergencia de 3 a 50 procesos.

## Clases

| Clase | Responsabilidad |
|:--|:--|
| `Proceso` | ID, estado, envío de mensajes y reglas del algoritmo |
| `Mensaje` | Tipos ELECTION, OK y COORDINATOR |
| `Red` | Entrega con latencia simulada, registro y conteo |
| `Main` | Escenarios y comparación |

El informe está en [`INFORME.pdf`](INFORME.pdf) y una salida completa en [`evidencias/`](evidencias/ejecucion_5_procesos.txt).
