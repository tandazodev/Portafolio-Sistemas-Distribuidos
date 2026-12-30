# Portafolio de Sistemas Distribuidos

**Ariel Alexander Tandazo Ruiz** · 6to ciclo A, Carrera de Computación · Universidad Nacional de Loja
Docente: José O. Guamán Q. · Periodo 2026

Reúne las once prácticas (APE) de la asignatura. Este e-portafolio cuenta como un APE adicional.

## Prácticas

| APE | Tema | Unidad | Tecnologías | Contenido |
|:--:|:--|:--:|:--|:--|
| 1 | Arquitecturas de sistemas distribuidos | 1 | Investigación grupal | [Carpeta](APE01_Arquitecturas) |
| 2 | Cliente-servidor con archivos | 1 | Python | [Carpeta](APE02_Cliente_Servidor_Archivos) |
| 3 | Sincronización de procesos | 1 | Spring Boot, React, Python | [Repositorio](https://github.com/tandazodev/APE_03_Sistemas_Distribuidos) |
| 4 | Comunicación entre procesos y en red con agente de IA | 1 | Python, TCP, Ollama | [Carpeta](APE04_IPC_Red_Agente_IA) |
| 5 | De los sensores a las colas | 1 | MQTT, SQLite, RabbitMQ | [Repositorio, `parte1-iot`](https://github.com/tandazodev/Ape6_SistemasDistribuidos_Unidad1/tree/main/parte1-iot) |
| 6 | Monitoreo de flota con microservicios | 1 | Spring Boot, RabbitMQ | [Repositorio, `parte2-springboot`](https://github.com/tandazodev/Ape6_SistemasDistribuidos_Unidad1/tree/main/parte2-springboot) |
| 7 | Análisis comparativo de algoritmos de sincronización | 2 | Investigación | [Carpeta](APE07_Algoritmos_Sincronizacion) |
| 8 | Sincronización de relojes: Cristian, Berkeley, Lamport y vectores | 2 | Python, Wireshark | [Repositorio](https://github.com/tandazodev/APE_08_Distribuidos) |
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
| 4 | `APE04_IPC_Red_Agente_IA` | `python main.py --locales --estrategia costo` |
| 9 | `APE09_Exclusion_Mutua/lab_mutual_exclusion` | `python algoritmos_exclusion.py` |
| 10 | `APE10_Eleccion_Bully/Practica_Bully` | `javac -encoding UTF-8 -d out *.java` y luego `java -cp out Main` |
| 11 | `APE11_Tolerancia_Fallas_Bizantinas/consenso-bft` | Ver su [README](APE11_Tolerancia_Fallas_Bizantinas/README.md) |

**Requisitos:** Python 3.9 o superior, sin librerías adicionales, y JDK 21 o superior (el APE 10 funciona desde el 17). En Windows, si `python` abre la Microsoft Store, usa `py` en su lugar.

## Organización

Cada carpeta tiene un `README.md` con la descripción y los pasos de ejecución, el informe en PDF y, si hay código, una carpeta `evidencias/` o `resultados/` con salidas reales de consola.

## Uso de IA

Las carpetas de este repositorio se prepararon con la asistencia de Claude Code (Anthropic). Cada informe detalla en qué se usó.
