# APE 11. Tolerancia a fallas bizantinas

Simulación de consenso con nodos que envían votos contradictorios. Cada nodo representa un servicio de [newsproject](https://github.com/tandazodev/newsproject), el proyecto de la asignatura.

## Ejecución

Requiere JDK 21 o superior. JFreeChart 1.5.5 está incluido en `lib/`.

```bash
cd consenso-bft
javac -encoding UTF-8 -cp lib/jfreechart-1.5.5.jar -d out src/main/java/com/newsproject/bft/*.java
```

En Windows (CMD o PowerShell):

```powershell
java -cp "out;lib/jfreechart-1.5.5.jar" com.newsproject.bft.Simulador
```

En Linux o macOS:

```bash
java -cp "out:lib/jfreechart-1.5.5.jar" com.newsproject.bft.Simulador
```

Tarda unos segundos y sobrescribe `resultados/`. También se incluye un `pom.xml` para abrirlo como proyecto Maven.

## Qué hace

1. Elige coordinador con Bully, simula su caída y su regreso.
2. Ejecuta una ronda de «Aprobar Transacción» sin nodos bizantinos.
3. Introduce dos nodos bizantinos, y después uno con votos honestos divididos.
4. Repite 50 rondas por escenario con N = 4 y N = 7, y genera tablas y gráficas.

Se comparan la **votación simple** (mayoría de los votos recibidos) y la **votación BFT** con mensajes orales OM(m) de Lamport, Shostak y Pease.

## Resultados

Porcentaje de rondas con consenso correcto, con votos honestos divididos:

| N | f | N ≥ 3f + 1 | Simple | BFT | Mensajes por ronda |
|:-:|:-:|:-:|--:|--:|--:|
| 4 | 1 | Sí | 0 % | 100 % | 42 |
| 4 | 2 | No | 58 % | 64 % | 42 |
| 7 | 2 | Sí | 24 % | 100 % | 1104 |
| 7 | 3 | No | 14 % | 64 % | 1104 |

Siempre que se cumple N ≥ 3f + 1, la votación BFT acierta en todas las rondas.

![Consenso con N = 4](consenso-bft/resultados/consenso_n4.png)

![Consenso con N = 7](consenso-bft/resultados/consenso_n7.png)

## Sobre el informe y el código

[`APE11_Informe_Ariel_Tandazo.pdf`](APE11_Informe_Ariel_Tandazo.pdf) es el informe original de la práctica. El código de esta carpeta es una **reconstrucción** del módulo `consenso-bft` hecha a partir de ese informe y de sus anexos, con la asistencia de Claude Code (Anthropic).

Coinciden el diseño, los mensajes por ronda (42 y 1104) y la conclusión sobre N ≥ 3f + 1. Cambian los porcentajes de los escenarios aleatorios y el conteo de mensajes de la Parte 1, por diferencias de implementación. Los valores de este README son los de la versión publicada aquí.
