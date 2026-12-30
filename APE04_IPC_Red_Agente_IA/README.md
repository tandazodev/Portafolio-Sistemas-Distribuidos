# APE 04. Comunicación entre procesos, red y agente de IA

Sistema de reparto que genera pedidos en un proceso, los pasa por colas (IPC), decide con un agente a qué nodo asignarlos y los envía por sockets TCP.

```mermaid
flowchart LR
    P["productor.py"] -->|Queue| R["procesador.py"] -->|Queue| G["gateway.py"]
    G <-->|decisión| A["agente_ia.py"] <-->|HTTP| O["Ollama"]
    G -->|TCP| W1["worker W1"]
    G -->|TCP| W2["worker W2"]
    G -->|TCP| W3["worker W3"]
```

## Ejecución en una sola PC

```bash
python main.py --locales --estrategia costo
```

No necesita instalar nada: `--locales` levanta también los tres workers. Las estrategias son:

| Estrategia | Decide por |
|:--|:--|
| `ia` (por defecto) | Un modelo de lenguaje, según carga, distancia y prioridad |
| `cercania` | Regla fija: el worker más cercano |
| `costo` | Regla fija: menor suma de carga y distancia |

Si la IA no responde, el sistema lo indica en pantalla como `RESPALDO` y usa la regla `costo`.

## Con el agente de IA

Con [Ollama](https://ollama.com) instalado:

```bash
ollama pull llama3.2
python main.py --locales --estrategia ia
```

Para usar otro servidor se definen variables de entorno. La clave nunca se escribe en el código.

| Variable | Ejemplo |
|:--|:--|
| `IA_URL` | `https://servidor/api/chat/completions` |
| `IA_MODELO` | `qwen3-coder:30b` |
| `IA_API_KEY` | la clave que entregue el docente |

En PowerShell: `$env:IA_MODELO = "llama3.2"`. En Linux: `export IA_MODELO=llama3.2`.

## En varias computadoras

1. En cada PC remota: `python worker.py --id W1 --puerto 7001 --host 0.0.0.0`, y permitir Python en el firewall.
2. En la PC central, escribir la IP de cada worker en `config.json`.
3. En la PC central: `python main.py`, sin `--locales`.

El protocolo no tiene autenticación, así que solo debe usarse en una red de confianza.

## Pruebas y comparación

```bash
python prueba.py            # flujo completo, caída de un worker y cliente de la IA
python comparar.py          # reglas fijas con carga baja y alta (cerca de un minuto)
python comparar.py --ia     # incluye la IA
```

El informe está en [`INFORME.pdf`](INFORME.pdf) y las salidas reales en `evidencias/` y `resultados/`.
