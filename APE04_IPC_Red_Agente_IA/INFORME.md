# APE 04. Mecanismos de comunicación inter-proceso (IPC) y red

| | |
|:--|:--|
| **Estudiante** | Ariel Alexander Tandazo Ruiz |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 1 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 13 y 16 de octubre de 2026 |
| **Ejecución de esta versión** | 29 de diciembre de 2026 |

## 1. Objetivo

Implementar un sistema de asignación de pedidos que integre comunicación entre procesos (colas IPC) y en red (sockets TCP), con un agente de IA para la asignación, y evaluar su comportamiento frente a la carga y la distancia.

## 2. Materiales y alcance

Computador con Windows 11 y Python 3.14, solo con la biblioteca estándar.

**Alcance de esta ejecución.** Los tres workers se ejecutaron como procesos separados en una sola PC, comunicados por TCP en `127.0.0.1`. **No se ejecutó un modelo de IA real**, porque el equipo no tiene Ollama ni acceso configurado al servidor de la carrera. El cliente de la IA está implementado y se probó contra un servidor HTTP simulado, lo que valida la integración, pero no la calidad de sus decisiones. Los resultados numéricos comparan solo reglas fijas.

## 3. Procedimiento

La estructura sigue la refactorización propuesta en la guía:

| Módulo | Responsabilidad |
|:--|:--|
| `productor.py` | Proceso que genera pedidos y los coloca en una `multiprocessing.Queue` |
| `procesador.py` | Proceso que los valida y los pasa a una segunda cola |
| `gateway.py` | Consulta la carga de los workers, pide una decisión y envía el pedido |
| `agente_ia.py` | Consulta al modelo por HTTP; contiene también las reglas fijas |
| `red.py` | Mensajes TCP: un objeto JSON por línea |
| `worker.py` | Nodo que recibe pedidos y los atiende de uno en uno |
| `main.py` | Integra todo; reemplaza a `app.py`, `cliente.py` e `ipc_system/main.py` |

El agente recibe el pedido y, por cada worker activo, su carga y su distancia al destino. Debe responder un JSON con el worker elegido. Si no responde, o elige uno que no existe, se aplica la regla `costo` y se registra como respaldo.

El tiempo de atención es simulado: 0,2 s más 0,1 s por ítem y 0,1 s por kilómetro.

## 4. Resultados

### 4.1 Flujo completo

Extracto de una ejecución con 8 pedidos:

```
[Productor]  PED-004 destino=[5.2, 3.6] prioridad=alta
[W2] atiende PED-004 (6.3 km)
[Gateway]    PED-004 -> W2 | W1(carga=1, 1.4 km) W2(carga=0, 6.3 km) W3(carga=1, 8.0 km) | menor costo carga + distancia
```

W1 estaba más cerca, pero ocupado; W2 estaba libre. Los 8 pedidos se asignaron y terminaron.

### 4.2 Comparación de reglas con distinta carga

Los mismos 15 pedidos en cada caso, una ejecución por escenario:

| Carga | Regla | Respuesta media | Respuesta máxima | Pedidos W1 / W2 / W3 |
|:--|:--|--:|--:|:--:|
| Baja (1 pedido/s) | Cercanía | 0,83 s | 1,20 s | 10 / 3 / 2 |
| Baja (1 pedido/s) | Costo | 0,85 s | 1,35 s | 8 / 5 / 2 |
| Alta (10 pedidos/s) | Cercanía | 2,87 s | 6,92 s | 10 / 3 / 2 |
| Alta (10 pedidos/s) | Costo | 2,23 s | 4,07 s | 5 / 5 / 5 |

Con carga baja, ambas reglas rinden casi igual. Con carga alta, considerar la carga del nodo redujo la respuesta media un 22 % y la máxima un 41 %, porque la regla de cercanía saturó W1, el nodo central.

### 4.3 Caída de un worker

En `prueba.py` se detiene W1 después del segundo pedido. El gateway lo detecta al consultar su estado, lo excluye y asigna los seis pedidos restantes a W2 y W3.

### 4.4 IA frente a reglas fijas

La medición con un modelo real queda pendiente. Se obtiene con `python comparar.py --ia`, que genera la misma tabla con la fila de la IA y su tiempo de decisión. Las reglas decidieron en cerca de 0,01 ms; un modelo de lenguaje necesita una llamada de red y generar texto, así que será varios órdenes de magnitud más lento.

## 5. Preguntas de control

**1. ¿Qué diferencia hay entre la comunicación IPC (cola de procesos) y la comunicación por sockets TCP?**
La cola conecta procesos de un mismo equipo a través del sistema operativo y entrega objetos completos. TCP conecta equipos distintos, puede fallar o demorar, y entrega un flujo de bytes, por lo que hay que definir dónde termina cada mensaje. Aquí se usa un salto de línea.

**2. ¿Por qué el agente IA y el generador de pedidos pueden ejecutarse en computadoras distintas sin compartir memoria?**
Porque solo intercambian mensajes con toda la información necesaria. El agente es un servicio HTTP: recibe los datos en la petición y no necesita leer variables del productor.

**3. ¿Qué información debe viajar en el mensaje para que el agente decida correctamente? ¿Qué pasaría si faltara la carga del nodo?**
El identificador, la prioridad y los ítems del pedido, y de cada worker su identificador, su carga y su distancia. Sin la carga solo se puede decidir por distancia, que es la regla de cercanía: en la prueba con carga alta envió 10 de 15 pedidos al mismo nodo y la espera máxima subió de 4,07 a 6,92 s.

**4. ¿Qué ocurre si un worker se desconecta mientras hay pedidos en la cola?**
Los pedidos que aún están en la cola del gateway se asignan a los nodos restantes. Los que el worker ya había aceptado se pierden, porque están en su memoria. Para evitarlo haría falta guardarlos en disco o reenviar los que no se confirmen como terminados.

**5. ¿En qué casos un agente de IA aporta valor frente a reglas fijas y en cuáles no?**
Aporta cuando intervienen criterios difíciles de expresar en una fórmula, como instrucciones en lenguaje natural o excepciones. No aporta cuando el criterio es numérico y conocido, como aquí: una regla de una línea es inmediata, predecible y no depende de otro servicio.

## 6. Conclusiones

- Se integraron dos mecanismos: colas entre procesos del mismo equipo y sockets TCP hacia los workers.
- Conocer la carga de los nodos solo marca diferencia cuando hay congestión. Con carga alta redujo la espera máxima un 41 %.
- Un agente externo puede fallar, así que el sistema necesita validar su respuesta y tener una regla de respaldo.
- Consultar el estado antes de asignar permitió seguir trabajando tras la caída de un nodo.

## 7. Recomendaciones

- Ejecutar `comparar.py --ia` con Ollama para completar la comparación.
- Repetir la prueba en varias computadoras de una LAN para medir la latencia real.
- Confirmar los pedidos terminados y reenviar los perdidos si cae un worker.

## 8. Declaración de uso de IA

El código, las pruebas y la redacción de esta versión se elaboraron con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6) a partir de la guía Nro. 004. El estudiante es responsable de revisar, comprender y defender el contenido.

## 9. Referencias

[1] Python Software Foundation, "multiprocessing: Process-based parallelism," *Python 3 Documentation*. [En línea]. Disponible: https://docs.python.org/3/library/multiprocessing.html

[2] Python Software Foundation, "socketserver: A framework for network servers," *Python 3 Documentation*. [En línea]. Disponible: https://docs.python.org/3/library/socketserver.html

[3] J. Guamán, "Semana 4," Guía de Actividades Práctico-Experimentales Nro. 004, Universidad Nacional de Loja, 2026.
