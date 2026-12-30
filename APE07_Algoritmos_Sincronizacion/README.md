# APE 07. Análisis comparativo de algoritmos de sincronización

Investigación sobre mecanismos de sincronización en sistemas concurrentes y distribuidos. No tiene código ejecutable; dos de los algoritmos se ponen en práctica en otros APE.

- **Informe:** [`INFORME.pdf`](INFORME.pdf) ([fuente](INFORME.md))

| Mecanismo | Procesos | Costo principal | Uso recomendado |
|:--|:--|:--|:--|
| Peterson y Dekker | 2 | Espera activa | Estudio |
| Semáforo | N | Bloqueo | Limitar o contar recursos |
| Mutex | N | Bloqueo | Uso general entre hilos |
| Monitor | N | Bloqueo | Clases concurrentes |
| Spinlock | N | Espera activa | Secciones muy cortas en multicore |
| Lamport | N nodos | 3(N − 1) mensajes | Orden total entre nodos |
| Ricart-Agrawala | N nodos | 2(N − 1) mensajes | Grupos pequeños de nodos |

Relacionado: los relojes de Lamport en el [APE 08](https://github.com/tandazodev/APE_08_Distribuidos) y Ricart-Agrawala en el [APE 09](../APE09_Exclusion_Mutua).
