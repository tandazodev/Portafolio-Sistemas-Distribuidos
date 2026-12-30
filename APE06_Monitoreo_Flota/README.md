# APE 06. Monitoreo de flota con microservicios

Aplicación Spring Boot que consume las colas de RabbitMQ del [APE 05](../APE05_MQTT_RabbitMQ), guarda los datos y los expone en una API REST.

Informe del grupo: [`APE06_Informe_Grupal.pdf`](APE06_Informe_Grupal.pdf) · Preguntas y conclusiones: [`INFORME.pdf`](INFORME.pdf) ([fuente](INFORME.md))

**Grupo:** Marco Castillo, Viviana Córdova, Isauro Rivera y Ariel Tandazo
Repositorio original: [Ape6_SistemasDistribuidos_Unidad1](https://github.com/tandazodev/Ape6_SistemasDistribuidos_Unidad1)

```mermaid
flowchart LR
    R{{"RabbitMQ (APE 05)"}} --> G["GpsConsumer"] --> H[("H2 en memoria")]
    R --> A["AlertConsumer"] --> H
    A -->|cola.notificaciones| R
    H --> C["FleetController"] -->|REST 8080| U["Cliente"]
```

## Ejecución

Requiere JDK 17 y Maven 3.9 o superior.

1. Levantar el [APE 05](../APE05_MQTT_RabbitMQ): Docker y el puente.
2. Iniciar la aplicación:

```bash
cd parte2-springboot/fleet-monitor
mvn spring-boot:run
```

3. Ejecutar el simulador del APE 05 y consultar la API:

| Método | Endpoint | Descripción |
|:--|:--|:--|
| GET | `/api/fleet/status` | Resumen de vehículos, registros GPS y alertas |
| GET | `/api/fleet/vehicle/{id}/telemetria` | Últimos 20 registros GPS del vehículo |
| GET | `/api/fleet/alerts` | Últimas 20 alertas |

```bash
curl http://localhost:8080/api/fleet/status
curl http://localhost:8080/api/fleet/vehicle/VH-001/telemetria
```

## Decisiones técnicas

- El puente publica sin `content-type`, así que los consumidores leen el cuerpo del mensaje como UTF-8.
- El simulador usa `vehicle_id`, que el modelo Java asocia con `@JsonProperty`.
- H2 trabaja en memoria: los datos se pierden al reiniciar.
- Los consumidores capturan las excepciones para que un mensaje malformado no se reencole sin fin.
