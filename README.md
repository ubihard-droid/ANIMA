# ANIMA

**Motor 3D local para crear animaciones con código y dirigirlas desde una IA por MCP.**

[English](README.en.md) · [Descargar para Windows](https://github.com/ubihard-droid/ANIMA/releases/latest) · [Conectar una IA](MCP.md) · [Ver el código de BRUMA](biblioteca/cine/bruma.frag)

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
