# APE 02. Cliente-servidor con archivos

Un cliente y un servidor independientes que se comunican solo por archivos de texto.

```mermaid
flowchart LR
    C["cliente.py"] -->|escribe| E[/"entrada_servidor.txt"/] -->|lee| S["servidor.py"]
    S -->|escribe| O[/"salida_servidor.txt"/] -->|lee| C
```

## Estructura

```
servidor/servidor.py      revisa la entrada, procesa y escribe la salida
cliente/cliente.py        envía mensajes y espera su respuesta
comunicacion/             archivos compartidos, fuera de ambos proyectos
prueba_integracion.py     prueba automática
evidencias/               salidas reales de consola y archivos ya llenos
INFORME.pdf               informe con las preguntas de control
```

## Ejecución

En una terminal, primero el servidor:

```bash
python servidor/servidor.py
```

En otra terminal, el cliente:

```bash
python cliente/cliente.py
```

Escribe varios mensajes y termina con `salir`. Mientras tanto se puede ver cómo se llenan los archivos de `comunicacion/`.

| Opción | Efecto |
|:--|:--|
| `servidor.py --operacion invertir` | Invierte el texto en lugar de pasarlo a mayúsculas |
| `cliente.py --nombre ana` | Identifica al cliente; se pueden abrir varios a la vez |
| `cliente.py --mensaje "hola"` | Envía un mensaje y termina |

## Prueba automática

```bash
python prueba_integracion.py
```

Comprueba el servidor apagado, tres mensajes seguidos, tres clientes simultáneos y que un reinicio no reprocese mensajes. Termina con `CORRECTO`.
