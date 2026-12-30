# APE 05. Mensajería distribuida con MQTT y RabbitMQ (Parte 1)

| | |
|:--|:--|
| **Estudiantes** | Marco Castillo, Viviana Córdova, Isauro Rivera, Ariel Tandazo |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 1 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 20 y 23 de octubre de 2026 |
| **Fecha de las evidencias** | 30 de octubre de 2026 |

## 1. Objetivo

Implementar la capa IoT de un sistema de monitoreo de flota logística: configurar un broker Mosquitto, simular sensores que publican telemetría por MQTT, almacenar los datos en SQLite con alertas por umbral y construir un puente que publique en colas de RabbitMQ.

## 2. Materiales y herramientas

Computador con Ubuntu, Docker, Python 3 con `paho-mqtt` y `pika`, Mosquitto 2.0, RabbitMQ 3.13 con su panel de administración y SQLite.

## 3. Procedimiento

1. **Brokers.** `docker-compose.yml` levanta Mosquitto (puerto 1883) y RabbitMQ (5672 y panel en 15672).
2. **Simulador.** `simulador_sensores.py` publica GPS, temperatura y combustible de tres vehículos en `flota/{vehiculo}/{sensor}`, con QoS 1.
3. **Suscriptor.** `suscriptor_sqlite.py` guarda cada lectura en `telemetria.db` y muestra una alerta si la temperatura supera 4 °C o el combustible baja de 20 %.
4. **Puente.** `mqtt_rabbitmq_bridge.py` reenvía a RabbitMQ todas las lecturas de GPS y solo las alertas de los otros sensores, en colas duraderas y con mensajes persistentes.
5. **Verificación.** `verificar_resultados.py` cuenta los registros y lista las alertas.

Se usó el usuario `flota` en RabbitMQ para evitar conflictos con otros proyectos del mismo equipo.

## 4. Resultados

### 4.1 Mensajes MQTT de los tres vehículos

![Salida de mosquitto_sub](evidencias/1_mosquitto_sub.png)

### 4.2 Registros en SQLite

![Salida de verificar_resultados.py](evidencias/2_sqlite.png)

### 4.3 Alertas en la consola del suscriptor

![Consola del suscriptor](evidencias/3_alertas_suscriptor.png)

### 4.4 Colas en RabbitMQ

![Panel de RabbitMQ](evidencias/4_colas_rabbitmq.png)

Las cantidades coinciden en ambos lados del puente:

| Dato | SQLite | Cola de RabbitMQ |
|:--|--:|--:|
| Lecturas GPS | 6 | 6 en `cola.gps.telemetria` |
| Temperatura mayor que 4 °C | 2 de 6 | 2 en `cola.alertas.temperatura` |
| Combustible menor que 20 % | 1 de 6 | 1 en `cola.combustible.nivel` |

### 4.5 Contenido de los mensajes

![Mensaje de temperatura](evidencias/5_mensaje_temperatura.png)

![Mensaje de combustible](evidencias/6_mensaje_combustible.png)

![Mensaje de GPS](evidencias/7_mensaje_gps.png)

## 5. Preguntas de control

**1. Diferencias clave entre MQTT y AMQP. ¿Por qué MQTT es más adecuado para IoT?**

| Aspecto | MQTT | AMQP 0-9-1 (RabbitMQ) |
|:--|:--|:--|
| Diseño | Protocolo ligero para dispositivos con pocos recursos | Protocolo empresarial, más completo y con más sobrecarga |
| Patrón | Publicador/suscriptor sobre topics | Exchanges, colas, bindings y routing keys |
| Garantías | Tres niveles de QoS (0, 1, 2) | Confirmaciones de entrega, colas duraderas, mensajes persistentes |
| Casos típicos | Sensores, GPS, microcontroladores, telemetría | Microservicios, procesamiento confiable de alertas, notificaciones |

MQTT es más adecuado para IoT porque su cabecera es mínima, consume poco ancho de banda y energía, y tolera conexiones inestables.

**2. ¿Por qué MQTT usa jerarquía de topics y RabbitMQ exchanges, colas y bindings? Ventaja de cada enfoque.**
En MQTT, el propio nombre del topic organiza los datos y los suscriptores filtran con comodines (`+` y `#`). Es simple y flexible: un dispositivo nuevo aparece solo con publicar en un topic. RabbitMQ separa quién publica de quién consume: el exchange decide a qué colas va cada mensaje según reglas, y la cola lo guarda hasta que un consumidor lo procesa. Su ventaja es el enrutamiento avanzado, la persistencia y el reparto entre consumidores.

**3. Niveles de QoS en MQTT.**

| QoS | Garantía | Ventaja | Desventaja | Uso en la flota |
|:-:|:--|:--|:--|:--|
| 0 | Como máximo una vez, sin confirmación | El más rápido y liviano | El mensaje puede perderse | Posición GPS frecuente: si se pierde una lectura, llega la siguiente |
| 1 | Al menos una vez, con retransmisión | Entrega asegurada a costo moderado | Puede duplicarse | Temperatura y combustible: no deben perderse y un duplicado es tolerable |
| 2 | Exactamente una vez, con intercambio de 4 pasos | Sin pérdidas ni duplicados | El más lento y costoso | Comandos o alertas que disparan una acción única |

En la práctica, el simulador usa QoS 1 para los tres sensores.

## 6. Conclusiones

- Los datos de los tres vehículos recorrieron todo el sistema, y las cantidades de SQLite y RabbitMQ coincidieron.
- MQTT y RabbitMQ se complementan: el primero recoge datos de muchos dispositivos y el segundo los entrega con garantías a los servicios internos.
- Filtrar en el puente redujo el tráfico interno: de 12 lecturas de temperatura y combustible, solo 3 alertas llegaron a las colas.
- El desacoplamiento permitió agregar los microservicios del [APE 06](../APE06_Monitoreo_Flota) sin cambiar los sensores.

## 7. Recomendaciones

- Reemplazar el acceso anónimo de Mosquitto por usuarios y TLS fuera del laboratorio.
- Agregar un identificador a cada lectura para descartar los duplicados que permite QoS 1.
- Configurar el reinicio automático del puente, porque hoy es un punto único de falla.

## 8. Declaración de uso de IA

Las capturas y las respuestas de control provienen del informe de trabajo de la práctica. Las demás secciones se completaron con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6) a partir del código y las evidencias.

## 9. Referencias

[1] OASIS, "MQTT Version 5.0," OASIS Standard, 2019. [En línea]. Disponible: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html

[2] RabbitMQ, "AMQP 0-9-1 Model Explained." [En línea]. Disponible: https://www.rabbitmq.com/tutorials/amqp-concepts

[3] J. Guamán, Guía de Actividades Práctico-Experimentales Nro. 005, Universidad Nacional de Loja, 2026.
