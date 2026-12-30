# APE 02. Comunicación cliente-servidor con archivos

| | |
|:--|:--|
| **Estudiante** | Ariel Alexander Tandazo Ruiz |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 1 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 6 y 9 de octubre de 2026 |
| **Ejecución de esta versión** | 29 de diciembre de 2026 |

## 1. Objetivo

Comprender la arquitectura de sistemas distribuidos mediante el desarrollo independiente de sus componentes, cliente y servidor.

## 2. Materiales

Computador con Windows 11 y Python 3.14, solo con la biblioteca estándar. El canal de comunicación son dos archivos de texto.

## 3. Procedimiento

1. **Servidor.** Cada segundo revisa `entrada_servidor.txt`. Procesa los mensajes nuevos (mayúsculas o texto invertido) y agrega el resultado a `salida_servidor.txt`. Tolera archivos vacíos y líneas con formato inválido.
2. **Cliente.** Pide un mensaje, lo escribe en la entrada, espera una latencia simulada y busca su respuesta en la salida. No importa ni conoce el código del servidor.
3. **Integración.** Los archivos están en `comunicacion/`, fuera de ambos proyectos, como pide la guía.

Decisiones de diseño:

| Problema | Solución |
|:--|:--|
| Saber qué respuesta corresponde a cada mensaje | Cada línea es un JSON con un `id` único |
| No reprocesar, ni siquiera tras un reinicio | El servidor lee al arrancar los `id` que ya están en la salida |
| Leer una línea que se está escribiendo | Solo se procesan las líneas que terminan en salto |
| Dos clientes que escriben a la vez | Un archivo candado que solo un cliente puede crear |

## 4. Resultados

Cliente:

```
[ariel] enviado (c82d0a84): hola servidor
[ariel] respuesta (c82d0a84): HOLA SERVIDOR
[ariel] enviado (73768a37): sistemas distribuidos
[ariel] respuesta (73768a37): SISTEMAS DISTRIBUIDOS
[ariel] enviado (0a9f1683): comunicación por archivos
[ariel] respuesta (0a9f1683): COMUNICACIÓN POR ARCHIVOS
```

`entrada_servidor.txt`, llenado por el cliente:

```
{"id": "c82d0a84", "cliente": "ariel", "mensaje": "hola servidor"}
{"id": "73768a37", "cliente": "ariel", "mensaje": "sistemas distribuidos"}
{"id": "0a9f1683", "cliente": "ariel", "mensaje": "comunicación por archivos"}
```

`salida_servidor.txt`, llenado por el servidor:

```
{"id": "c82d0a84", "respuesta": "HOLA SERVIDOR"}
{"id": "73768a37", "respuesta": "SISTEMAS DISTRIBUIDOS"}
{"id": "0a9f1683", "respuesta": "COMUNICACIÓN POR ARCHIVOS"}
```

La prueba automática envió 19 mensajes, 15 de ellos desde tres clientes simultáneos. Hubo exactamente una respuesta correcta para cada uno, incluido un mensaje enviado con el servidor apagado, y el reinicio del servidor no generó duplicados. El registro completo está en `evidencias/`.

## 5. Preguntas de control

**1. ¿Qué significa que cliente y servidor están desacoplados?**
Que ninguno depende del código ni del estado interno del otro. Solo comparten un contrato: los dos archivos y el formato de sus líneas. El servidor puede cambiar o reiniciarse sin modificar el cliente.

**2. ¿Qué ventajas tiene desarrollar componentes por separado?**
Se pueden repartir entre personas, probar de forma aislada, reemplazar uno sin tocar el otro e incluso escribirlos en lenguajes distintos.

**3. ¿Qué problemas pueden surgir al integrar sistemas independientes?**
Diferencias en el formato, la codificación o las rutas, y suposiciones distintas sobre los tiempos. En esta práctica hubo que cuidar la codificación UTF-8 y las líneas leídas a medio escribir.

**4. ¿Qué sucede si el servidor no está ejecutándose?**
El mensaje queda en el archivo y el cliente avisa al vencer su tiempo de espera. Cuando el servidor arranca, procesa lo pendiente. Así ocurrió en la primera etapa de la prueba.

**5. ¿Cómo se simula la comunicación en esta práctica?**
Los archivos hacen de canal, las líneas de mensajes, y una pausa en el cliente representa la latencia de la red.

**6. ¿Qué limitaciones tiene este modelo frente a uno real?**
Consulta los archivos de forma periódica, así que no responde de inmediato; ambos necesitan acceso al mismo disco; los archivos crecen sin límite; y no hay autenticación ni confirmación de entrega.

**7. ¿Cómo se podría mejorar la sincronización?**
Con notificaciones del sistema de archivos en lugar de revisar cada segundo, o reemplazando los archivos por sockets o por un broker de mensajes, como en los APE 4 y 5.

**8. ¿Qué pasaría si múltiples clientes usan el sistema?**
Sin control, sus escrituras se pueden mezclar y un cliente podría tomar la respuesta de otro. Aquí lo evitan el candado y el `id` de cada mensaje. El servidor atiende de uno en uno, por lo que la espera crece con la cantidad de clientes.

## 6. Conclusiones

- Cliente y servidor funcionaron juntos conociendo solo los archivos y su formato, lo que demuestra el desacoplamiento.
- La comunicación indirecta permite que un componente esté apagado sin perder mensajes, a cambio de mayor latencia.
- Identificar cada mensaje resolvió a la vez la correspondencia de respuestas, los clientes múltiples y el reinicio del servidor.

## 7. Recomendaciones

- Rotar los archivos para que no crezcan indefinidamente.
- Usar sockets o un broker cuando los componentes estén en equipos distintos.

## 8. Declaración de uso de IA

El código, las pruebas y la redacción de esta versión se elaboraron con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6) a partir de la guía Nro. 002. El estudiante es responsable de revisar, comprender y defender el contenido.

## 9. Referencias

[1] Python Software Foundation, "pathlib: Object-oriented filesystem paths," *Python 3 Documentation*. [En línea]. Disponible: https://docs.python.org/3/library/pathlib.html

[2] J. Guamán, "Semana 2," Guía de Actividades Práctico-Experimentales Nro. 002, Universidad Nacional de Loja, 2026.
