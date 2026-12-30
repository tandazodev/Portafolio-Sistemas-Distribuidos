# APE 10. Algoritmo de elección de coordinador (Bully)

| | |
|:--|:--|
| **Estudiante** | Ariel Alexander Tandazo Ruiz |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 2 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 1 y 4 de diciembre de 2026 |
| **Ejecución de esta versión** | 29 de diciembre de 2026 |

## 1. Objetivo

Implementar y analizar el Algoritmo Bully para la elección dinámica de un coordinador en un sistema distribuido, simulando la falla del coordinador y midiendo los mensajes y el tiempo que requiere la elección.

## 2. Materiales

Computador con Windows 11, JDK 27 (código compatible desde Java 17) y terminal.

## 3. Procedimiento

1. Se creó la carpeta `Practica_Bully` con la clase `Proceso`: ID único, estado activo o inactivo y función para enviar mensajes.
2. Se crearon P1 a P5, con P5 como coordinador inicial.
3. Se desactivó P5 y P2 detectó la falla e inició la elección.
4. Se registraron y contaron todos los mensajes, y se repitió con 3 a 50 procesos.

Se implementaron dos variantes. En la **variante de la guía**, tras los OK solo el proceso activo de mayor ID inicia otra elección. En el **Bully completo** de Garcia-Molina [1], todo proceso que recibe ELECTION inicia la suya.

El tiempo es **simulado**: 10 ms de latencia por mensaje y 50 ms de espera por un OK. Así la convergencia depende del algoritmo y no de la velocidad del equipo. El conteo incluye los mensajes enviados a procesos caídos.

## 4. Resultados

### 4.1 Falla de P5 (variante de la guía)

```
[t=   0 ms] P2 inicia una eleccion
[t=   0 ms] ELECTION    P2 -> P3
[t=   0 ms] ELECTION    P2 -> P4
[t=   0 ms] ELECTION    P2 -> P5
[t=  10 ms] OK          P3 -> P2
[t=  10 ms] OK          P4 -> P2
[t=  10 ms] P4 inicia una eleccion
[t=  10 ms] ELECTION    P4 -> P5
[t=  60 ms] P4 no recibio OK: se proclama COORDINADOR
[t=  60 ms] COORDINATOR P4 -> P1, P2, P3 y P5
```

El extracto omite los avisos de P5 caído y resume la última línea; el registro completo está en `evidencias/`.

### 4.2 Escenarios con 5 procesos

| Escenario | Coordinador | ELECTION | OK | COORDINATOR | Total | Convergencia |
|:--|:--:|--:|--:|--:|--:|--:|
| Cae P5, variante de la guía | P4 | 4 | 2 | 4 | 10 | 70 ms |
| Cae P5, Bully completo | P4 | 6 | 3 | 4 | 13 | 70 ms |
| Caen P5 y P4, detecta P1 | P3 | 9 | 3 | 4 | 16 | 70 ms |
| P5 se recupera | P5 | 0 | 0 | 4 | 4 | 60 ms |

### 4.3 Distinta cantidad de procesos

Mensajes totales cuando cae el proceso de mayor ID:

| N | Guía, detecta P2 | Completo, detecta P2 | Completo, detecta P1 (peor caso) |
|--:|--:|--:|--:|
| 3 | 3 | 3 | 6 |
| 5 | 10 | 13 | 20 |
| 7 | 16 | 31 | 42 |
| 10 | 25 | 73 | 90 |
| 20 | 55 | 343 | 380 |
| 50 | 145 | 2353 | 2450 |

El peor caso coincide con N(N − 1), es decir O(N²). La variante de la guía crece de forma lineal: 3N − 5 para N mayor o igual que 4.

La convergencia en el peor caso fue de 70 ms para todos los N: una latencia para avisar al mayor activo, una espera por OK y una latencia para el anuncio. No crece porque la simulación entrega los mensajes en paralelo y con latencia fija; en una red real, la congestión por tantos mensajes la aumentaría.

## 5. Preguntas de control

**1. ¿Cuál es el propósito del Algoritmo Bully?**
Elegir de forma automática un nuevo coordinador cuando el actual falla, de manera que todos los procesos activos reconozcan al mismo.

**2. ¿Qué condición debe cumplir un proceso para convertirse en coordinador?**
Estar activo y tener el mayor ID entre los activos. Lo comprueba al no recibir ningún OK de un proceso superior.

**3. ¿Qué mensajes intervienen en la elección?**
ELECTION, que se envía a los procesos de ID superior; OK, con el que un proceso superior indica que se encarga; y COORDINATOR, con el que el ganador se anuncia.

**4. ¿Qué ocurre si el proceso con mayor ID está activo?**
Gana siempre. Si estaba caído y se recupera, convoca una elección y desplaza al coordinador actual, como hizo P5 con solo 4 mensajes. De ahí el nombre *bully*, abusón.

**5. ¿Cuál es la principal ventaja del Algoritmo Bully?**
Es simple y el resultado es predecible: gana el mayor ID activo. Además converge rápido, porque no recorre los nodos uno por uno como un anillo.

**6. ¿Qué desventaja presenta en sistemas con muchos nodos?**
La cantidad de mensajes crece como O(N²). Con 50 procesos, el peor caso necesitó 2450. También exige que cada proceso conozca los ID de todos.

**7. ¿Cómo afecta una falla simultánea de varios procesos?**
La elección sigue funcionando entre los activos. Al caer P5 y P4 ganó P3, con más mensajes desperdiciados hacia nodos caídos. Si el nuevo ganador falla durante la elección, hay que repetirla.

**8. ¿Qué diferencia existe entre detección de fallas y elección de coordinador?**
La detección decide si un proceso dejó de responder, normalmente con un tiempo de espera, y puede equivocarse si la red es lenta. La elección empieza después y decide quién lo reemplaza. En la práctica, P2 detecta y luego inicia la elección.

## 6. Conclusiones

- En todos los escenarios se eligió al proceso activo de mayor ID y todos los activos lo reconocieron.
- La variante de la guía ahorra mensajes, 10 frente a 13 con cinco procesos, pero supone saber cuál es el mayor activo. El algoritmo completo no necesita ese dato.
- El costo cuadrático limita el Bully a grupos pequeños.
- El tiempo de convergencia depende sobre todo del tiempo de espera elegido: si es corto habrá elecciones innecesarias, y si es largo el sistema pasa más tiempo sin coordinador.

## 7. Recomendaciones

- Elegir el tiempo de espera según la latencia real, siempre mayor que un viaje de ida y vuelta.
- Ejecutar cada proceso en un equipo o contenedor distinto para medir la convergencia en una red real.
- En producción, usar un algoritmo basado en mayoría como Raft, que evita dos coordinadores cuando la red se divide.

## 8. Declaración de uso de IA

El código, las pruebas y la redacción de esta versión se elaboraron con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6) a partir de la guía Nro. 010. El estudiante es responsable de revisar, comprender y defender el contenido.

## 9. Referencias

[1] H. Garcia-Molina, "Elections in a distributed computing system," *IEEE Trans. Comput.*, vol. C-31, no. 1, pp. 48-59, 1982.

[2] D. Ongaro and J. Ousterhout, "In search of an understandable consensus algorithm," in *Proc. USENIX Annual Technical Conference*, 2014, pp. 305-319.

[3] J. Guamán, "Semana 10," Guía de Actividades Práctico-Experimentales Nro. 010, Universidad Nacional de Loja, 2026.
