# APE 09. Exclusión mutua distribuida

Tres algoritmos con procesos que se comunican solo por mensajes: servidor centralizado, Ricart-Agrawala y anillo de token.

## Ejecución

```bash
cd lab_mutual_exclusion
python algoritmos_exclusion.py       # muestra el menú de la guía
python algoritmos_exclusion.py 2     # ejecuta directamente la opción 2
python experimento_inanicion.py      # un nodo voraz en el anillo (unos 17 s)
```

Cada ejecución termina con un resumen que cuenta los mensajes y comprueba que nunca hubo dos nodos en la sección crítica.

## Resultados con 3 nodos

| Algoritmo | Mensajes por entrada | Punto único de falla |
|:--|:--:|:--|
| Centralizado | 3 | El servidor |
| Ricart-Agrawala | 4, es decir 2(N − 1) | Ninguno central, pero cualquier nodo caído bloquea |
| Anillo de token | Variable: 1,5 en la ejecución guardada | El token y cada nodo del anillo |

En el experimento de inanición, los nodos 1 y 2 esperaron 3,5 s por turno, pero entraron en las 4 rondas: el anillo obliga a pasar el token, así que la espera está acotada.

## Archivos

| Archivo | Contenido |
|:--|:--|
| [`APE09_Informe_Ariel_Tandazo.pdf`](APE09_Informe_Ariel_Tandazo.pdf) | Informe original, con el código de la guía en sus anexos |
| `lab_mutual_exclusion/algoritmos_exclusion.py` | Los tres algoritmos |
| `lab_mutual_exclusion/experimento_inanicion.py` | Experimento de inanición |
| `evidencias/` | Salidas reales de esta versión |

## Diferencias con el código del informe

El informe usa el código de la guía. Esta versión es posterior y aplica dos de sus recomendaciones:

- **Ricart-Agrawala responde siempre.** En la versión de la guía, un nodo solo contestaba mientras esperaba sus propios permisos. Si ya había terminado sus rondas, otro nodo podía quedar bloqueado para siempre.
- **Se cuentan los mensajes** y se verifica la exclusión mutua.

Además, el servidor centralizado espera los mensajes en una sola cola, sin espera activa. Por estos cambios, los tiempos y relojes lógicos difieren de los del informe. La adaptación se hizo con la asistencia de Claude Code (Anthropic).
