# Portafolio de Sistemas Distribuidos

**Ariel Alexander Tandazo Ruiz** · 6to ciclo A, Carrera de Computación · Universidad Nacional de Loja
Docente: José O. Guamán Q. · Periodo 2026

Reúne las once prácticas (APE) de la asignatura. Este e-portafolio cuenta como un APE adicional.

## Prácticas

| APE | Tema | Unidad | Tecnologías | Contenido |
|:--:|:--|:--:|:--|:--|
| 1 | Arquitecturas de sistemas distribuidos | 1 | Investigación grupal | [Carpeta](APE01_Arquitecturas) |
| 2 | Cliente-servidor con archivos | 1 | Python | [Carpeta](APE02_Cliente_Servidor_Archivos) |
| 3 | Sincronización de procesos | 1 | Spring Boot, React, Python | [Carpeta](APE03_Sincronizacion_Procesos) |
| 4 | Comunicación entre procesos y en red con agente de IA | 1 | Python, TCP, Ollama | [Carpeta](APE04_IPC_Red_Agente_IA) |
| 5 | De los sensores a las colas | 1 | MQTT, SQLite, RabbitMQ | [Carpeta](APE05_MQTT_RabbitMQ) |
| 6 | Monitoreo de flota con microservicios | 1 | Spring Boot, RabbitMQ | [Carpeta](APE06_Monitoreo_Flota) |
| 7 | Análisis comparativo de algoritmos de sincronización | 2 | Investigación | [Carpeta](APE07_Algoritmos_Sincronizacion) |
| 8 | Sincronización de relojes: Cristian, Berkeley, Lamport y vectores | 2 | Python, Wireshark | [Carpeta](APE08_Sincronizacion_Relojes) |
| 9 | Exclusión mutua: centralizado, Ricart-Agrawala y anillo | 2 | Python | [Carpeta](APE09_Exclusion_Mutua) |
| 10 | Elección de coordinador: algoritmo Bully | 2 | Java | [Carpeta](APE10_Eleccion_Bully) |
| 11 | Tolerancia a fallas bizantinas | 2 | Java, JFreeChart | [Carpeta](APE11_Tolerancia_Fallas_Bizantinas) |

Los APE 1, 3, 5 y 6 se hicieron en grupo; los integrantes figuran en cada uno.

## Ejecución rápida

```bash
git clone https://github.com/tandazodev/Portafolio-Sistemas-Distribuidos.git
cd Portafolio-Sistemas-Distribuidos
```

| APE | Desde la carpeta | Comando |
|:--:|:--|:--|
| 2 | `APE02_Cliente_Servidor_Archivos` | `python prueba_integracion.py` |
| 3 | `APE03_Sincronizacion_Procesos` | Cinco ejercicios; ver su [README](APE03_Sincronizacion_Procesos/README.md) |
| 4 | `APE04_IPC_Red_Agente_IA` | `python main.py --locales --estrategia costo` |
| 5 y 6 | `APE05_MQTT_RabbitMQ` y `APE06_Monitoreo_Flota` | Ver el README del [5](APE05_MQTT_RabbitMQ/README.md) y el del [6](APE06_Monitoreo_Flota/README.md) |
| 8 | `APE08_Sincronizacion_Relojes` | `python ejecutar_demo.py` y luego `python analizar.py` |
| 9 | `APE09_Exclusion_Mutua/lab_mutual_exclusion` | `python algoritmos_exclusion.py` |
| 10 | `APE10_Eleccion_Bully/Practica_Bully` | `javac -encoding UTF-8 -d out *.java` y luego `java -cp out Main` |
| 11 | `APE11_Tolerancia_Fallas_Bizantinas/consenso-bft` | Ver su [README](APE11_Tolerancia_Fallas_Bizantinas/README.md) |

### Requisitos

| Herramienta | APE |
|:--|:--|
| Python 3.10 o superior | 2, 3 (ejercicio 3), 4, 5, 8 y 9 |
| JDK 21 (y 17 para algunos ejercicios del 3 y para el 6) | 3, 6, 10 y 11 |
| Maven 3.9 y Node.js 20 | 3; Maven también en el 6 |
| Docker | 5 y 6 |
| Wireshark | 8 |

En Windows, si `python` abre la Microsoft Store, usa `py` en su lugar.

## Organización

Cada carpeta tiene un `README.md` con la descripción y los pasos de ejecución. También incluye el informe en PDF. Los APE 2, 4, 9, 10 y 11 guardan salidas reales de consola en `evidencias/` o `resultados/`; el 5 incluye capturas de pantalla en `evidencias/` y el 8, `logs/` y `capturas/`.

## Uso de IA

Este repositorio se organizó con la asistencia de Claude Code (Anthropic), que también se usó para elaborar o completar los APE 1, 2, 4, 5, 6, 7, 9, 10 y 11. Los detalles están en el informe o el README de cada uno.
