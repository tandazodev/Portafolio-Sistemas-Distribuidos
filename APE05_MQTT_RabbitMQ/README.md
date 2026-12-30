# APE 05. De los sensores a las colas: MQTT, SQLite y RabbitMQ

Capa IoT de un sistema que monitorea una flota de reparto. Tres vehículos simulados envían GPS, temperatura y combustible por MQTT; los datos se guardan en SQLite y un puente reenvía el GPS y las alertas a RabbitMQ.

Informe: [`INFORME.pdf`](INFORME.pdf) ([fuente](INFORME.md)) · Capturas: [`evidencias/`](evidencias)

**Grupo:** Marco Castillo, Viviana Córdova, Isauro Rivera y Ariel Tandazo
Repositorio original: [Ape6_SistemasDistribuidos_Unidad1](https://github.com/tandazodev/Ape6_SistemasDistribuidos_Unidad1)

```mermaid
flowchart LR
    S["simulador_sensores.py"] -->|MQTT 1883| M{{"Mosquitto"}}
    M --> Q["suscriptor_sqlite.py"] --> D[("telemetria.db")]
    M --> B["mqtt_rabbitmq_bridge.py"] -->|AMQP 5672| R{{"RabbitMQ"}}
    R --> A6["APE 06"]
```

- **Topics:** `flota/{vehiculo_id}/{gps|temperatura|combustible}`
- **Alertas:** temperatura mayor que 4 °C o combustible menor que 20 %
- **Colas:** `cola.gps.telemetria`, `cola.alertas.temperatura` y `cola.combustible.nivel`

## Ejecución

Requiere Docker y Python 3.10 o superior, con los puertos 1883, 5672 y 15672 libres.

```bash
cd parte1-iot
pip install -r requirements.txt
docker compose up -d
```

Después, cada comando en su terminal y en este orden:

```bash
python suscriptor_sqlite.py               # guarda y muestra alertas
python mqtt_rabbitmq_bridge.py            # puente hacia RabbitMQ
python simulador_sensores.py --rondas 2   # publica la telemetría
python verificar_resultados.py            # conteo y alertas
```

Para forzar alertas: `python prueba_alertas.py`. El panel de RabbitMQ está en http://localhost:15672 (usuario `flota`, contraseña `flota123`, solo para el laboratorio local).

`telemetria.db` conserva los datos de la práctica, con 83 registros por sensor. Se pueden consultar con `verificar_resultados.py` sin levantar Docker.

Para detener los servicios: `docker compose down`.
