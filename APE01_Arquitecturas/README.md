# APE 01. Arquitecturas de sistemas distribuidos

Análisis colaborativo de cuatro arquitecturas: cliente-servidor, peer-to-peer, multicapa y microservicios.

**Grupo 6:** Alexander Sánchez, Ariel Tandazo, Jossibel Pérez y Leonardo Sánchez

| Archivo | Contenido |
|:--|:--|
| [`APE01_Informe_Grupo6.pdf`](APE01_Informe_Grupo6.pdf) | Informe del grupo: investigación, diagramas, matriz comparativa y preguntas de control |
| [`Presentacion_Grupo6.pdf`](Presentacion_Grupo6.pdf) | Diapositivas de la socialización |
| [`INFORME.pdf`](INFORME.pdf) ([fuente](INFORME.md)) | Complemento individual: caso de estudio, pregunta 10 y conclusiones |

## Resumen

| Criterio | Cliente-servidor | Peer-to-peer | Multicapa | Microservicios |
|:--|:--|:--|:--|:--|
| Control | Central | Repartido entre pares | Por capas | Por servicio |
| Escala | Vertical o con réplicas | Con cada nodo que entra | Por capa | Por servicio |
| Si falla una parte | Cae el servicio | Los demás pares siguen | Se corta la cadena | Se degrada una función |
| Ejemplo | Correo web | BitTorrent | Sistema bancario | Netflix |

Es una práctica de investigación, sin código ejecutable.
