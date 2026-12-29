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

## ANIMA 8 alfa · Fotogramas clave en escenas .gt v7

Ejemplo editable en Cinematica.gt. Para validarlo desde la raíz del proyecto ejecutá .\ANIMA.cmd Cinematica.gt --validar.
En un objeto o grupo usá claves=[{t=1,pos=[0,2,0]},{t=2,rot=[0,90,0],curva="lineal"}].
La pose inicial corresponde a t=0. Cada clave fija posición o rotación local absoluta en grados para los ángulos. El canal omitido mantiene su último valor durante ese tramo. Para una pausa repetí la pose. La curva de llegada por defecto es suave y frena en cada clave.
En [camara] usá claves=[{t=2,desplazamiento=[1,0,0]}] para trasladar desde y hacia juntos respecto del inicio.
Admite de 1 a 16 claves por pista dentro de la duración, en segundos crecientes, separadas al menos 1 ms. No combines claves con masa ni velocidad en el mismo objeto.

## ANIMA 8 alfa · Cinemática inversa 3D

Ejemplo editable en BrazoIK.gt. El grupo del hombro define el mecanismo en TOML v7.

```toml
[objetos.robot]
tipo="grupo"
pos=[-1.45,1,0]
ik={objetivo="punto",brazo=2,antebrazo=1.6,polo=[0,1,0]}

[objetos.punto]
tipo="grupo"
pos=[1,1,0]
claves=[{t=2,pos=[1,2,1]}]
```

Agregá geometría con padre="robot" y tramo="brazo", "antebrazo" o "punta".
Los orígenes son hombro, codo y extremo respectivamente. El eje +X sigue cada eslabón. Para una caja centrada en el primer eslabón del ejemplo usá pos=[1,0,0] y tamano=[2,0.3,0.3]. La punta hereda la orientación del antebrazo. Sin tramo se conserva el marco del hombro.
El objetivo puede ser cualquier objeto independiente. No lo hagas descendiente del mecanismo. El polo es una dirección local que guía el codo. Evitá alinearlo con el objetivo durante el recorrido porque puede cambiar el lado del codo.
El alcance local va de la diferencia absoluta de longitudes a su suma. Fuera de ese intervalo se conserva la longitud de ambas piezas y se limita el alcance. El grupo IK no admite masa. No hay límites de ángulo ni detección de choques en este cálculo.
Prueba en PowerShell desde la raíz del proyecto con $env:ANIMA_TEST_GPU='1' y python -m unittest pruebas_ik.

## Robot GT · ANIMA 8 alfa 4

Consultá listar_escenas, validá RobotGT.gt o RobotGT-Marcha.gt y elegí renderizar o exportar_video. Para una escena propia, agregá [robot_gt] en TOML v7. Se admite un robot por escena. La [guía](ideas/Mascota/) explica cómo cambiar la mirada y el parpadeo.

## Turbofán y pizarra

Compilá con `build-raster.cmd` y usá el servidor actualizado. `validar_escena`, `renderizar` y `exportar_video` aceptan `Turbofan.gt`, `Pizarra.gt` o su contenido TOML. [Parámetros y ejemplos](ideas/Turbofan/README.md).
