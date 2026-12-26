# Conectar ANIMA por MCP

Usá un cliente que pueda iniciar servidores MCP locales por entrada y salida estándar (stdio). La IA interpreta tu pedido y prepara la escena. El servidor de ANIMA la valida y la renderiza en la máquina donde está instalado.

## Configuración / Setup

Agregá la entrada `anima` a la configuración de tu cliente sin borrar los demás servidores. Reemplazá la ruta por la ubicación real de ANIMA. Si corresponde, usá el ejecutable de Python de tu entorno. El cliente inicia el proceso. No se abre un puerto de red.

For a local stdio client, add the following entry, update both paths and reconnect. Allow enough tool time for local video rendering. Tool names are in Spanish.

```json
{
  "mcpServers": {
    "anima": {
      "command": "python",
      "args": ["C:/ANIMA/servidor_mcp.py"]
    }
  }
}
```

## Dos pedidos para probar

> Usá ANIMA. Mostrame el cuadro 169 de cine/bruma. Después exportá 48 cuadros a partir de ese instante en 720p y pasame la ruta del video.

> Pedile a ANIMA su plantilla. Creá una esfera de cobre sobre una mesa con una cámara en órbita. Validá el TOML, guardá la escena, mostrame el primer cuadro y exportá cuatro segundos de video.

| Herramienta | Entrada y resultado |
|---|---|
| `listar_escenas` | Con `{}` devuelve el catálogo y una plantilla TOML. |
| `validar_escena` | Comprueba la estructura y devuelve la cantidad de cuadros y los fps. |
| `crear_escena` | Recibe texto TOML en `escena`, lo guarda y devuelve un identificador `idea-…`. |
| `renderizar` | Recibe `escena` y `cuadro`. Devuelve un PNG de 640 × 360 y su ruta. |
| `exportar_video` | Recibe `escena`, `cuadro` inicial, `cuadros` y `resolucion` de 360p, 720p o 1080p. Devuelve la ruta del MP4. |

Los cuadros comienzan en cero. Ejemplo de argumentos para `exportar_video`

```json
{"escena":"cine/bruma","cuadro":169,"cuadros":48,"resolucion":"720p","ambiente":true}
```

El ambiente opcional solo está disponible en BRUMA. Requiere NumPy y SciPy en el intérprete del servidor o en el que indiques con `GT_AUDIO_PYTHON`. Las demás escenas generan MP4 sin audio. Se admiten hasta 1440 cuadros por solicitud.

Los resultados quedan en `Salidas/` con nombres nuevos. La vista previa entrega los píxeles al cliente. El MP4 se queda en disco. El servidor admite escenas del catálogo y TOML con primitivas, sin aceptar rutas arbitrarias ni ejecutar código enviado por el asistente. Las escenas GLSL nuevas se agregan localmente.

[Volver a ANIMA](README.md)
