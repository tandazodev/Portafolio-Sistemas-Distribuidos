# APE 06. Complemento: preguntas de control y conclusiones

| | |
|:--|:--|
| **Estudiante** | Ariel Alexander Tandazo Ruiz |
| **Asignatura** | Sistemas Distribuidos, 6to ciclo, Unidad 1 |
| **Docente** | José O. Guamán Q. |
| **Fecha de la guía** | 27 y 30 de octubre de 2026 |
| **Versión del portafolio** | 29 de diciembre de 2026 |

El informe grupal contiene los objetivos, la metodología y las capturas de la ejecución. Este complemento responde las preguntas de control y agrega las conclusiones.

## 1. Preguntas de control

**1. Explique los cuatro tipos de exchanges en RabbitMQ y proporcione un ejemplo de uso en la flota logística.**

| Exchange | Cómo enruta | Ejemplo en la flota |
|:--|:--|:--|
| Direct | La routing key es igual a la del binding | `temp.alert` lleva a `cola.alertas.temperatura` |
| Fanout | Copia a todas las colas enlazadas e ignora la clave | Una alerta crítica llega a la vez a notificaciones, historial y panel |
| Topic | La clave coincide con un patrón: `*` es una palabra y `#` cero o más | `flota.*.temperatura` recibe la temperatura de todos los vehículos |
| Headers | Compara las cabeceras del mensaje | Mensajes con `tipo=refrigerado` y `prioridad=alta` |

El proyecto declara el exchange direct `exchange.fleet` con sus bindings. El puente, en cambio, publica por el exchange predeterminado, que usa el nombre de la cola como clave.

**2. ¿Qué es una cola durable en RabbitMQ y por qué es importante? ¿Qué sucedería si el broker se reinicia y las colas no son durables?**
Es una cola cuya definición se guarda en disco y sobrevive a un reinicio del broker. Si no fuera durable, desaparecería junto con sus mensajes, y las alertas pendientes se perderían. La cola durable no basta: los mensajes también deben ser persistentes. Por eso el puente publica con `delivery_mode=2`. Para que los datos sobrevivan además a la eliminación del contenedor, hace falta un volumen de Docker, que el proyecto no define para RabbitMQ.

**3. Compare el patrón pub/sub con el patrón point-to-point. ¿Cuáles son las ventajas de pub/sub para el monitoreo de flotas?**
En point-to-point, cada mensaje lo procesa un solo consumidor; sirve para repartir trabajo. En pub/sub, cada suscriptor recibe su propia copia. Para la flota, pub/sub permite que una misma lectura llegue al suscriptor de SQLite y al puente sin que el vehículo los conozca, y agregar otro servicio sin modificar los sensores. El proyecto usa ambos: pub/sub en MQTT y point-to-point en las colas de RabbitMQ.

**4. ¿Qué medidas de seguridad se pueden implementar en MQTT y RabbitMQ?**

| Medida | MQTT (Mosquitto) | RabbitMQ |
|:--|:--|:--|
| Autenticación | `allow_anonymous false` y archivo de contraseñas, o certificados de cliente | Usuarios propios, sin usar `guest`; certificados o LDAP |
| Autorización | Archivo ACL por usuario y topic | Permisos de configurar, escribir y leer por virtual host |
| Cifrado TLS | Puerto 8883 | Puerto 5671 |
| Control de acceso | Cada vehículo publica solo en `flota/{su id}/#` | Un usuario por servicio y panel limitado a la red interna |

El proyecto usa acceso anónimo en Mosquitto y una contraseña escrita en el código. Es aceptable solo en un laboratorio local.

## 2. Conclusiones

- Se comprobó el flujo completo: simulador, MQTT, puente, RabbitMQ, microservicio y API REST. Las capturas muestran tres vehículos y seis registros GPS en `/api/fleet/status`.
- Las colas desacoplan la capa IoT de los microservicios: si Spring Boot se detiene, los mensajes esperan en RabbitMQ.
- Capturar las excepciones evita que un mensaje malformado bloquee la cola, pero ese mensaje se pierde. Una cola de mensajes fallidos permitiría revisarlo.
- H2 en memoria simplifica la práctica, aunque los datos desaparecen al reiniciar; en producción haría falta una base de datos persistente.

## 3. Declaración de uso de IA

Este complemento se redactó con la asistencia de Claude Code (Anthropic, modelo Claude Opus 5.6) a partir del código y del informe grupal. El estudiante es responsable de revisar, comprender y defender el contenido.

## 4. Referencias

[1] RabbitMQ, "AMQP 0-9-1 Model Explained." [En línea]. Disponible: https://www.rabbitmq.com/tutorials/amqp-concepts

[2] Eclipse Mosquitto, "mosquitto.conf man page." [En línea]. Disponible: https://mosquitto.org/man/mosquitto-conf-5.html

[3] J. Guamán, Guía de Actividades Práctico-Experimentales Nro. 006, Universidad Nacional de Loja, 2026.
