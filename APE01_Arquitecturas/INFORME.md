# APE 01. Complemento individual: caso de estudio

| | |
|:--|:--|
| **Estudiante** | Ariel Alexander Tandazo Ruiz |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 1 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 29 de septiembre y 2 de octubre de 2026 |
| **Versión del portafolio** | 29 de diciembre de 2026 |

El informe del Grupo 6 contiene la investigación, los diagramas, la matriz comparativa y las preguntas 1 a 9. Este complemento desarrolla lo que faltaba: el caso de estudio, la pregunta 10 y las conclusiones individuales.

## 1. Caso de estudio: tanque antiderrame

El grupo eligió este caso como ejemplo de microservicios. Para desarrollarlo se plantea el siguiente escenario: varios tanques de almacenamiento tienen sensores de nivel. El sistema debe mostrar el nivel en tiempo real, guardar el historial, avisar al personal cuando el nivel es alto y cerrar la válvula de entrada antes de que haya un derrame.

### Diagrama de la solución

```mermaid
flowchart LR
    S["Sensores de nivel"] --> C["Controlador local"]
    C -->|cierre inmediato| V["Válvula de entrada"]
    C -->|MQTT| B{{"Broker de mensajes"}}
    B --> L["Servicio de lecturas"] --> DL[("BD historial")]
    B --> A["Servicio de alertas"] --> DA[("BD alertas")]
    A --> N["Servicio de notificaciones"]
    U["Panel web o móvil"] --> G["API Gateway"]
    G --> L
    G --> A
```

### Justificación técnica

1. **Aislamiento de fallos.** Si el servicio de notificaciones o el historial se detienen, el de alertas sigue funcionando. En un sistema monolítico, un error en los reportes podría detener también la vigilancia.
2. **Escalado por servicio.** Las lecturas llegan de forma continua y crecen con cada tanque, mientras que las alertas son pocas. Se pueden replicar solo las lecturas.
3. **Comunicación asíncrona.** Los sensores publican en un broker sin conocer a los consumidores. Si un servicio cae, sus mensajes pueden esperar en una cola persistente.
4. **Evolución independiente.** Se puede añadir, por ejemplo, un servicio de predicción de nivel sin modificar los existentes.

El cierre de la válvula queda en el controlador local y no en los microservicios. Una acción de seguridad no debe depender de que la red esté disponible.

### Dónde se aplican los conceptos

| Concepto | Aplicación en el caso |
|:--|:--|
| Transparencia de ubicación | El panel usa una sola dirección, la del API Gateway, sin saber dónde está cada servicio |
| Transparencia de fallos | Un servicio reiniciado retoma los mensajes pendientes de su cola |
| Escalabilidad | Réplicas del servicio de lecturas al agregar tanques |
| Tolerancia a fallos | Cierre local de la válvula, colas persistentes y base de datos por servicio |

### Alternativas descartadas

- **Cliente-servidor:** es más simple, pero el servidor sería un punto único de falla.
- **Peer-to-peer:** no hay un responsable claro de decidir y auditar las alertas.
- **Multicapa:** es viable para uno o dos tanques, y su costo es menor. Pierde ventaja cuando las cargas de cada función son muy distintas.

## 2. Pregunta de control 10

**En su caso de estudio, ¿qué criterios fueron decisivos para elegir la arquitectura propuesta?**

Fueron decisivos la tolerancia a fallos, porque la vigilancia no puede detenerse por un error en otra función; la diferencia de carga entre lecturas y alertas; y la necesidad de comunicación asíncrona con los sensores. El costo es una operación más compleja, que se justifica por el riesgo de un derrame.

## 3. Conclusiones individuales

Considero que **microservicios** es la arquitectura más versátil de las cuatro, porque permite escalar, actualizar y aislar cada función por separado, e incluso usar dentro de cada servicio las capas de la arquitectura multicapa. Esa versatilidad tiene un precio: más componentes que desplegar, fallos de red entre servicios y datos repartidos que hay que mantener consistentes.

Más versátil no significa mejor en todos los casos. Para una aplicación pequeña con un solo equipo, cliente-servidor o multicapa resuelven lo mismo con menos esfuerzo, y para distribuir archivos grandes entre muchos usuarios, peer-to-peer aprovecha recursos que las otras no tienen. La arquitectura debe responder a la carga, a la tolerancia a fallos requerida y a la capacidad del equipo.

## 4. Declaración de uso de IA

Este complemento se redactó con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6). El uso de IA en el informe grupal está declarado en ese documento. El estudiante es responsable de revisar, comprender y defender el contenido.

## 5. Referencias

[1] A. S. Tanenbaum and M. van Steen, *Distributed Systems*, 4th ed. distributed-systems.net, 2023.

[2] J. Guamán, Guía de Actividades Práctico-Experimentales Nro. 001 y diapositivas de la asignatura, Universidad Nacional de Loja, 2026.
