# ANIMA

**Motor 3D local hecho en Montevideo, Uruguay.** Escribí una escena en TOML, renderizá GLSL en la GPU o dirigí ANIMA desde un asistente por MCP.

[English](README.en.md) · [Descargar para Windows](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/ANIMA-Windows-x64.zip) · [Conectar por MCP](MCP.md)

## Robot GT sube una escalera de dos hojas

[![Robot GT sube, cruza la plataforma y baja. Vista previa acelerada.](docs/robot-gt.webp)](https://ubihard-droid.github.io/ANIMA/)

**[Probar el visor interactivo](https://ubihard-droid.github.io/ANIMA/)** · [Video MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.mp4) · [Modelos de Blender y datos](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.zip)

Pausá la animación cuando se abre una pinza. ¿Qué tres apoyos quedan? Recorré los 313 cuadros y descargá las fuerzas estimadas por el modelo simplificado.

[Ir al cuadro 157](https://ubihard-droid.github.io/ANIMA/?frame=157) · [Votá la próxima prueba](https://github.com/ubihard-droid/ANIMA/issues/1)

- **Animá en ANIMA.** Agregá el [componente Robot GT](RobotGT.gt) a una escena TOML. Podés ajustar la postura, la mirada, la escala y el parpadeo, o probar la [caminata](RobotGT-Marcha.gt).
- **Explorá el modelo industrial.** Los [scripts de Python](ideas/Escalera/) planifican el movimiento y comprueban la dinámica. Blender Cycles renderiza la versión detallada. La prueba usa agarres ideales y una trayectoria programada.

## Robot bípedo · ANIMA 8 alfa 3

[![Robot bípedo · ANIMA 8 alfa 3](ideas/Bipedo/Terreno.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4)

[Ver video · MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4) · [Terreno.gt](Terreno.gt) · [Python + IK](ideas/Bipedo/)

## Una idea · BRUMA

> Imaginá que caminás por una calle de Japón al anochecer. Delante de vos va una mujer con kimono rojo. Dobla la esquina. La cámara gira un instante después y ella desaparece en la bruma.

[![BRUMA. La cámara sigue a una mujer por una calle de faroles y adoquines húmedos.](ideas/BRUMA/Bruma.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4)

[Ver BRUMA con sonido · MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4) · [Cómo se construyó el plano](ideas/BRUMA/) · 15 s · 1920 × 1080 · 24 fps

La idea salió de una conversación. Después programamos la calle, la figura, los pasos y la cámara. Si abrís el shader podés cambiar la curva de la esquina, el estampado del kimono o la distancia a la que la niebla oculta a la caminante.

## ¿Qué hace ANIMA?

ANIMA convierte una descripción de escena en cuadros calculados en tu GPU. El motor usa C++ y OpenGL. Python prepara las escenas y FFmpeg arma el video. Podés trabajar sin conexión una vez que tenés las herramientas y los archivos locales.

| Si querés… | Probá… |
|---|---|
| Crear una escena con formas, materiales y cámara | Un archivo de texto `.gt` en formato TOML |
| Programar un mundo con reglas propias | La [biblioteca de shaders GLSL](biblioteca/) |
| Pedirle a un asistente que cree una escena y te muestre el resultado | El [servidor MCP local](MCP.md) |
| Estudiar el movimiento del agua o de un mecanismo | `naturaleza/mar`, `ciencia/flujo` o `mecanica/centrifuga` |

El render local no consume créditos de generación de video. El asistente que elijas puede tener sus propios costos. En esta alfa, una IA compatible puede componer escenas con primitivas y usar las ya programadas. Una secuencia nueva con personajes complejos como BRUMA todavía requiere escribir código.

## Tu primer render

Descargá el ZIP de [la última versión](https://github.com/ubihard-droid/ANIMA/releases/latest) y extraelo en una carpeta con permiso de escritura. Necesitás Windows x64, OpenGL 3.3 de compatibilidad, Python 3.11 o posterior y FFmpeg con libx264 en el PATH. Si clonaste el código fuente, ejecutá primero `.\build.cmd` con MinGW-w64 y g++.

Desde PowerShell, en la carpeta de ANIMA, probá un cuadro de la esquina y después el plano completo.

```powershell
.\ANIMA.cmd --listar
.\ANIMA.cmd cine/bruma esquina.png --start 169
.\ANIMA.cmd cine/bruma bruma.mp4 --width 1920 --height 1080
```

Usá nombres de salida nuevos. El MP4 del comando es mudo. La [guía del ejemplo](ideas/BRUMA/) incluye los pasos para generar y sumar el ambiente estéreo.

## ¿Qué idea filmarías con código?

Si te sirve el proyecto, **marcá la estrella Star** para encontrarlo de nuevo. [Contanos qué escena te gustaría construir](https://github.com/ubihard-droid/ANIMA/issues/new) y qué parte te resulta difícil. Para reportar un fallo, incluí tu GPU, el comando y el error sin datos personales.

**Idea y dirección** de Gabriel (GT), Uruguay. Desarrollo asistido por Codex y Antigravity. [Notas técnicas y créditos de recursos](NOTAS.md).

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
