# APE 07. Análisis comparativo de algoritmos de sincronización

| | |
|:--|:--|
| **Estudiante** | Ariel Alexander Tandazo Ruiz |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 2 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 10 y 13 de noviembre de 2026 |
| **Versión del portafolio** | 29 de diciembre de 2026 |

## 1. Objetivo

Analizar teóricamente los principales algoritmos de sincronización de sistemas concurrentes y distribuidos, identificando sus características, ventajas, desventajas y aplicaciones en la gestión de procesos e hilos.

## 2. Materiales y metodología

Computadora, navegador y bibliografía sobre concurrencia. Es una práctica de investigación, sin código. Se siguieron las tres partes de la guía: investigación teórica, tabla comparativa e interpretación.

## 3. Investigación teórica

### 3.1 Conceptos

- **Concurrencia:** varias tareas progresan en el mismo intervalo de tiempo, en paralelo o intercaladas en un mismo núcleo.
- **Sincronización:** coordinación del orden en que esas tareas acceden a recursos compartidos o avanzan.
- **Sección crítica:** fragmento de código que usa un recurso compartido y que no debe ejecutar más de un proceso a la vez.
- **Exclusión mutua:** garantía de que, si un proceso está en su sección crítica, ningún otro entra en la suya.
- **Espera activa:** el proceso comprueba una condición en un bucle y consume CPU mientras espera. En la **espera bloqueante**, el sistema operativo lo suspende y lo despierta cuando puede continuar.
- **Deadlock:** un grupo de procesos queda detenido porque cada uno espera algo que solo otro del grupo puede liberar.

Una solución correcta de exclusión mutua cumple tres propiedades: exclusión mutua, progreso (si la sección está libre, alguien puede entrar) y espera acotada (nadie espera indefinidamente).

### 3.2 Peterson

Resuelve la exclusión mutua entre dos procesos solo con memoria compartida [1]:

```
interesado[i] = true
turno = j                              // cede el turno al otro
mientras (interesado[j] y turno == j)  // espera activa
    ;
// sección crítica
interesado[i] = false
```

Si ambos quieren entrar, `turno` conserva la última escritura: quien escribió de último espera. Cumple las tres propiedades. En procesadores actuales necesita barreras de memoria, porque las lecturas y escrituras se pueden reordenar.

### 3.3 Dekker y su comparación con Peterson

Fue la primera solución correcta por software para dos procesos; Dijkstra la atribuye a T. J. Dekker. También usa dos banderas y un turno, pero lo trata de otro modo: si hay conflicto, el proceso que no tiene el turno **retira su interés**, espera el turno y vuelve a intentarlo. El turno se cede al salir de la sección crítica.

| Aspecto | Dekker | Peterson |
|:--|:--|:--|
| Procesos | 2 | 2 |
| Cuándo cede el turno | Al salir | Antes de entrar |
| Estructura | Bucles anidados, retira y repone la bandera | Una sola condición de espera |
| Facilidad para demostrarlo | Menor | Mayor |
| Garantías | Exclusión, progreso y espera acotada | Las mismas |

### 3.4 Mecanismos modernos

- **Semáforo:** contador con dos operaciones atómicas, `wait` (resta, y bloquea si no hay unidades) y `signal` (suma y despierta). Permite hasta *k* procesos a la vez y también sirve para ordenar tareas.
- **Mutex:** candado con dueño. Solo el hilo que lo tomó debe liberarlo.
- **Monitor:** módulo que agrupa los datos y los procedimientos que los usan, con exclusión mutua automática y variables de condición [2]. `synchronized`, `wait` y `notify` de Java siguen esta idea.
- **Spinlock:** candado con espera activa, basado en una instrucción atómica como *test-and-set* o *compare-and-swap*. Conviene cuando la espera es más corta que un cambio de contexto.

### 3.5 Algoritmos distribuidos

Sin memoria compartida, los procesos se coordinan con mensajes.

- **Lamport:** cada solicitud lleva una marca de reloj lógico y se difunde a todos. Cada nodo mantiene una cola ordenada por (marca, id) y entra cuando su solicitud es la primera y ha recibido de todos los demás un mensaje posterior a ella [3]. Usa 3(N − 1) mensajes por entrada (REQUEST, REPLY y RELEASE) y supone canales FIFO.
- **Ricart-Agrawala:** elimina el RELEASE. Un nodo que está en la sección crítica, o que tiene una solicitud anterior, **difiere** su REPLY hasta salir [4]. Usa 2(N − 1) mensajes.

Ambos necesitan que respondan todos los nodos, así que la caída de uno detiene al resto si no se añade detección de fallas. El segundo se implementó en el [APE 09](../APE09_Exclusion_Mutua).

## 4. Tabla comparativa

| Algoritmo | Procesos | Complejidad | Consumo de CPU | Escalabilidad | Implementación | Aplicaciones |
|:--|:--|:--|:--|:--|:--|:--|
| Peterson | 2 | O(1), 3 variables | Alto, espera activa | Muy baja | Fácil, pero requiere barreras de memoria | Enseñanza |
| Dekker | 2 | O(1), 3 variables | Alto, espera activa | Muy baja | Media | Interés histórico y teórico |
| Semáforo | N | O(1) por operación | Bajo, bloquea | Buena en un equipo | Media, es fácil equivocarse en el orden | Productor-consumidor, límite de conexiones |
| Mutex | N | O(1) por operación | Bajo, bloquea | Buena; baja con mucha contención | Fácil | Proteger datos entre hilos |
| Monitor | N | O(1), más las colas de condición | Bajo, bloquea | Similar al mutex | Fácil si el lenguaje lo ofrece | Clases concurrentes en Java |
| Spinlock | N | O(1) sin contención | Alto mientras espera | Baja en su forma simple; mejora con colas (MCS) [5] | Fácil | Núcleo del sistema operativo |
| Lamport | N nodos | 3(N − 1) mensajes | Bajo, el costo es la red | Limitada, crece con N | Difícil | Orden total de solicitudes |
| Ricart-Agrawala | N nodos | 2(N − 1) mensajes | Bajo, el costo es la red | Limitada, crece con N | Difícil | Grupos pequeños y estables |

## 5. Interpretación

### 5.1 Cuál conviene en cada escenario

- **Sistemas multicore:** el **mutex** como opción general, porque un hilo que espera libera su núcleo. El **spinlock** solo para secciones de muy corta duración; con muchos núcleos, la variante MCS evita que todos compitan por la misma línea de caché [5].
- **Sistemas distribuidos:** **Ricart-Agrawala** entre los dos estudiados, porque necesita menos mensajes que Lamport. En producción se suele recurrir a servicios de coordinación basados en consenso, como ZooKeeper o etcd, que sí toleran la caída de nodos.
- **Tiempo real:** **mutex con herencia de prioridad**. Lo importante no es la velocidad media, sino acotar la espera máxima, y la herencia de prioridad limita la inversión de prioridades [6].

### 5.2 Ventajas y desventajas

| Mecanismo | Ventaja principal | Desventaja principal |
|:--|:--|:--|
| Peterson y Dekker | No necesitan instrucciones atómicas especiales | Dos procesos y espera activa |
| Semáforo | Flexible: cuenta recursos y ordena tareas | Un `signal` olvidado causa bloqueos difíciles de encontrar |
| Mutex | Simple y con dueño definido | Un solo hilo a la vez; posible deadlock con varios candados |
| Monitor | El compilador o el lenguaje garantizan la exclusión | Depende del lenguaje |
| Spinlock | Sin cambio de contexto | Desperdicia CPU si la espera se alarga |
| Lamport | Orden total y justo de las solicitudes | Más mensajes; no tolera caídas |
| Ricart-Agrawala | Menos mensajes, sin coordinador | Cualquier nodo caído bloquea a los demás |

## 6. Preguntas de control

**1. ¿Qué es una condición de carrera?**
Un error en el que el resultado depende del orden en que se intercalan los procesos. Si dos hilos leen un saldo de 100 y cada uno suma 50, ambos pueden escribir 150 y se pierde un depósito.

**2. ¿Qué se entiende por sección crítica?**
La parte del código que accede a un recurso compartido y que solo debe ejecutar un proceso a la vez.

**3. ¿Cuál es el objetivo principal de la sincronización?**
Coordinar procesos concurrentes para que los datos compartidos queden consistentes, sin bloqueos ni inanición.

**4. ¿Qué diferencia existe entre mutex y semáforos?**
El mutex admite un solo hilo y tiene dueño: quien lo toma lo libera. El semáforo es un contador que admite hasta *k* y que puede liberar un proceso distinto del que lo tomó, por lo que también sirve para señalizar.

**5. ¿Por qué los spinlocks consumen más CPU?**
Porque el hilo no se suspende: repite la comprobación del candado hasta que se libera y ocupa su núcleo sin hacer trabajo útil.

**6. ¿Qué ventaja tienen los monitores respecto a los semáforos?**
La exclusión mutua es automática al entrar en sus procedimientos. El programador no tiene que emparejar cada `wait` con su `signal`, que es donde se cometen los errores.

**7. ¿Por qué el algoritmo de Peterson solo funciona para dos procesos?**
Porque la condición de espera consulta la bandera de un único rival y `turno` solo distingue entre dos. Con tres procesos podría entrar más de uno. Existe una generalización, el algoritmo de filtro, que usa N − 1 niveles.

**8. ¿Qué problema intenta resolver el algoritmo de Lamport?**
Ordenar eventos y solicitudes en un sistema sin reloj global ni memoria compartida, de modo que todos los nodos coincidan en quién entra primero a la sección crítica.

**9. ¿Qué es un deadlock?**
Un bloqueo permanente en el que cada proceso retiene un recurso y espera otro que tiene un compañero. Requiere cuatro condiciones a la vez: exclusión mutua, retención y espera, no apropiación y espera circular. Basta con romper una, por ejemplo tomando los candados siempre en el mismo orden.

**10. ¿Cuál algoritmo considera más eficiente y por qué?**
Depende del escenario. Dentro de un equipo, el mutex: no gasta CPU mientras espera, admite N hilos y es sencillo de usar. Entre equipos, Ricart-Agrawala supera a Lamport al bajar de 3(N − 1) a 2(N − 1) mensajes por entrada.

## 7. Conclusiones

- Los algoritmos clásicos demuestran que la exclusión mutua se puede lograr solo con lecturas y escrituras, pero el límite de dos procesos y la espera activa los dejan para el estudio.
- La elección entre espera activa y bloqueante depende de la duración de la sección crítica: el spinlock gana en esperas muy cortas y el mutex en el resto.
- Al pasar a un sistema distribuido, el costo deja de ser la CPU y pasa a ser la cantidad de mensajes, y aparece un problema nuevo: la caída de un nodo.
- Sincronizar bien es una condición para que un sistema sea correcto, no solo rápido. Una condición de carrera puede aparecer una vez entre miles de ejecuciones.

## 8. Recomendaciones

- Usar los mecanismos del lenguaje o del sistema operativo en lugar de implementar Peterson o un spinlock propio.
- Mantener las secciones críticas cortas y definir un orden único para tomar varios candados.
- En sistemas distribuidos, agregar tiempos de espera y detección de fallas a Lamport y Ricart-Agrawala.

## 9. Declaración de uso de IA

Esta versión del informe se redactó con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6) a partir de la guía Nro. 007. El estudiante es responsable de revisarla, comprenderla y defenderla.

## 10. Referencias

[1] G. L. Peterson, "Myths about the mutual exclusion problem," *Inf. Process. Lett.*, vol. 12, no. 3, pp. 115-116, 1981.

[2] C. A. R. Hoare, "Monitors: An operating system structuring concept," *Commun. ACM*, vol. 17, no. 10, pp. 549-557, 1974.

[3] L. Lamport, "Time, clocks, and the ordering of events in a distributed system," *Commun. ACM*, vol. 21, no. 7, pp. 558-565, 1978.

[4] G. Ricart and A. K. Agrawala, "An optimal algorithm for mutual exclusion in computer networks," *Commun. ACM*, vol. 24, no. 1, pp. 9-17, 1981.

[5] J. M. Mellor-Crummey and M. L. Scott, "Algorithms for scalable synchronization on shared-memory multiprocessors," *ACM Trans. Comput. Syst.*, vol. 9, no. 1, pp. 21-65, 1991.

[6] L. Sha, R. Rajkumar, and J. P. Lehoczky, "Priority inheritance protocols: An approach to real-time synchronization," *IEEE Trans. Comput.*, vol. 39, no. 9, pp. 1175-1185, 1990.

[7] J. Guamán, "Semana 7," Guía de Actividades Práctico-Experimentales Nro. 007, Universidad Nacional de Loja, 2026.
