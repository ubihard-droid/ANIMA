# ANIMA

**ANIMA es un motor de animación 3D escrito en C++17 que usa OpenGL para dibujar en tu GPU.** Hecho en Montevideo, Uruguay.

[English](README.en.md) · [Descargar para Windows](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/ANIMA-Windows-x64.zip) · [Conectar por MCP](MCP.md) · [Ver Robot GT](https://ubihard-droid.github.io/ANIMA/)

## Turbofán y pizarras de cálculo

[![Turbofán en corte renderizado con ANIMA](ideas/Turbofan/vista.jpg)](ideas/Turbofan/README.md)

Probá [Turbofan.gt](Turbofan.gt) para cambiar las palas, las revoluciones de cada eje y el corte de la carcasa. En [Pizarra.gt](Pizarra.gt) podés mostrar un cálculo en cuatro pasos. [Compilación y ejemplos para Windows](ideas/Turbofan/README.md). Estas escenas requieren el código de main y son posteriores al ZIP alfa 4.

## ¿Por qué animar con código?

Imaginá que querés mostrar cómo se desarma un motor. El buje tiene que subir por el eje, detenerse y volver a su lugar. Mañana cambiás la altura del eje. ¿Cuántos cuadros tendrías que corregir a mano?

En ANIMA escribís **qué cambia y cuándo**. En el ejemplo, cambiás la altura del buje en las dos poses que delimitan la pausa. El motor calcula el recorrido. El disco y la marca de la tapa se mueven juntos porque pertenecen al mismo grupo. Podés guardar dos versiones del plano en Git y ver exactamente qué medida cambió. [Abrí el mecanismo completo](Cinematica.gt).

**Para empezar alcanza con editar texto.** El archivo `.gt` describe una escena. El código C++ que la dibuja ya viene compilado en el ZIP.

## Cómo llega una escena a la pantalla

| Etapa | Qué hace | Dónde mirar |
|---|---|---|
| 1 · Escena | Escribís medidas, materiales, cámara y tiempos en un archivo `.gt` con formato TOML. | [Escena de ejemplo](Cinematica.gt) |
| 2 · Preparación | Python lee y valida los datos, genera el programa gráfico y lanza el ejecutable. | [escena.py](escena.py) · [render.py](render.py) |
| 3 · Motor C++17 | `ANIMA-GPU.exe` crea el contexto OpenGL, pide al controlador que compile el programa gráfico, envía el tiempo de cada cuadro y recupera los píxeles. | [gpu7.cpp](gpu7.cpp) · [build.cmd](build.cmd) |
| 4 · Dibujo en la GPU | Durante cada cuadro, la GPU ejecuta un programa llamado *shader*, escrito en GLSL, que calcula el color de cada píxel. | [Geometría](objetos.glsl) · [Materiales](pbr.glsl) |
| 5 · Salida | FFmpeg convierte los cuadros en una imagen PNG o un video MP4. | [render.py](render.py) |

## 1 · Tu primera escena, una esfera amarilla

Extraé el ZIP **ANIMA-Windows-x64** en una carpeta donde puedas escribir. Necesitás Windows x64, OpenGL 3.3 con perfil de compatibilidad, Python 3.11 o posterior y FFmpeg con libx264 en el PATH. Si clonaste el repositorio, compilá primero con `.\build.cmd` y MinGW-w64 con g++.

Guardá este texto como [**Primera.gt**](Primera.gt) junto a `ANIMA.cmd`. `version = 7` indica el formato del archivo que lee ANIMA 8.

```toml
version = 7
duracion = 2
fps = 24

[camara]
desde = [0, 1, 6]
hacia = [0, 1, 0]
campo = 35

[materiales.amarillo]
color = "#FACC15"

[objetos.bola]
tipo = "esfera"
material = "amarillo"
radio = 0.5
pos = [-2, 1, 0]
claves = [{t = 2, pos = [2, 1, 0]}]
```

La cámara mira hacia `[0, 1, 0]`. Cada posición contiene tres coordenadas `[X, Y, Z]`. En esta vista, X mueve la esfera de izquierda a derecha, Y cambia la altura y Z la acerca o aleja de la cámara.

La esfera arranca en X = −2. La línea `claves` fija su destino en X = 2 a los dos segundos. ANIMA calcula las posiciones intermedias. Abrí PowerShell en la carpeta y ejecutá estas líneas en orden.

```powershell
.\ANIMA.cmd Primera.gt --validar
.\ANIMA.cmd Primera.gt centro.png --start 24 --width 320 --height 180 --samples 2
.\ANIMA.cmd Primera.gt movimiento.mp4 --width 320 --height 180 --samples 2
```

- **Validar** revisa la escena y te dice cuánto dura en cuadros. Dos segundos × 24 cuadros por segundo = **48 cuadros**.
- **Ver un instante** genera `centro.png`. La numeración empieza en cero. El cuadro de índice 24 corresponde a 24 ÷ 24 = **1 segundo**. La esfera queda en el centro.
- **Ver el recorrido** genera `movimiento.mp4`, un video sin sonido. Para repetir, elegí nombres de salida nuevos.

**Probá un cambio.** Reemplazá solo la última línea por `claves = [{t = 2, pos = [2, 2, 0]}]`. Ahora la esfera también sube. Para dejarla quieta en el punto de partida, quitá la línea `claves`.

## 2 · Seguí ese segundo dentro de C++

En [gpu7.cpp](gpu7.cpp), buscá `int u=loc("view")`. Esa línea localiza el parámetro que comparte el motor con el shader. Dentro del bucle de render aparece esta instrucción.

```cpp
Uniform3f(u,w,h,(float(start)+i)/fps); glRectf(-1,-1,1,1);
```

`w` y `h` son el ancho y el alto. `start` indica dónde empieza el render, `i` es el índice dentro de esa tanda y `fps` es la cantidad de cuadros por segundo. Para `centro.png`, C++ le pasa a la GPU el tiempo **(24 + 0) ÷ 24 = 1 segundo**. `glRectf` cubre la imagen para ejecutar el shader. Después, `glReadPixels` recupera el resultado.

## 3 · De una pieza a un robot

| Abrí este ejemplo | Qué aprendés | Qué mirar |
|---|---|---|
| [Cinematica.gt](Cinematica.gt) | Coordinar varias piezas | El buje repite una posición en dos tiempos para hacer una pausa. |
| [BrazoIK.gt](BrazoIK.gt) | Cinemática inversa (IK) | Fijás dónde va la mano y el motor calcula dónde doblar el codo según las longitudes del brazo. |
| [Bipedo.gt](Bipedo.gt) | Alternar apoyos | Seguí un pie mientras el otro avanza. |
| [Terreno.gt](Terreno.gt) | Adaptar la marcha a desniveles | Compará la altura de los pies con la de cada escalón. |
| [RobotGT.gt](RobotGT.gt) · [Marcha](RobotGT-Marcha.gt) | Reutilizar un personaje | Cambiá la mirada, el parpadeo o la postura del mismo robot. |

Para probar cualquiera, sustituí `Primera.gt` por su nombre en los comandos y usá destinos nuevos. [Detalles de claves](#claves) · [Cómo armar el brazo](#ik)

## 4 · Robot GT sube una escalera de dos hojas

[![Robot GT sube, cruza la plataforma y baja. Vista previa acelerada.](docs/robot-gt.webp)](https://ubihard-droid.github.io/ANIMA/)

**[Probar el visor interactivo](https://ubihard-droid.github.io/ANIMA/)** · [Video MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.mp4) · [Modelos de Blender y datos](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.zip)

Pausá la animación cuando se abre una pinza. ¿Qué tres apoyos quedan? Recorré los 313 cuadros y descargá las fuerzas estimadas por el modelo simplificado.

[Ir al cuadro 157](https://ubihard-droid.github.io/ANIMA/?frame=157) · [Votá la próxima prueba](https://github.com/ubihard-droid/ANIMA/issues/1)

- **Animá en ANIMA.** Agregá el [componente Robot GT](RobotGT.gt) a una escena TOML. Podés ajustar la postura, la mirada, la escala y el parpadeo, o probar la [caminata](RobotGT-Marcha.gt).
- **Explorá el modelo industrial.** Los [scripts de Python](ideas/Escalera/) planifican el movimiento y comprueban la dinámica. Blender Cycles renderiza la versión detallada. La prueba usa agarres ideales y una trayectoria programada.

### Compará la escalera con la marcha en terreno irregular

[![Robot bípedo · ANIMA 8 alfa 3](ideas/Bipedo/Terreno.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4)

[Ver video · MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4) · [Terreno.gt](Terreno.gt) · [Python + IK](ideas/Bipedo/)

## 5 · Programá una escena propia en GLSL con BRUMA

> Imaginá que caminás por una calle de Japón al anochecer. Delante de vos va una mujer con kimono rojo. Dobla la esquina. La cámara gira un instante después y ella desaparece en la bruma.

[![BRUMA. La cámara sigue a una mujer por una calle de faroles y adoquines húmedos.](ideas/BRUMA/Bruma.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4)

[Ver BRUMA con sonido · MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4) · [Cómo se construyó el plano](ideas/BRUMA/) · 15 s · 1920 × 1080 · 24 fps

La idea salió de una conversación. Después programamos la calle, la figura, los pasos y la cámara. Si abrís [el shader de BRUMA](biblioteca/cine/bruma.frag) podés cambiar la curva de la esquina, el estampado del kimono o la distancia a la que la niebla oculta a la caminante.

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

<a id="claves"></a>

## ANIMA 8 alfa · Fotogramas clave en escenas .gt v7

Ejemplo editable en Cinematica.gt. Para validarlo desde la raíz del proyecto ejecutá .\ANIMA.cmd Cinematica.gt --validar.
En un objeto o grupo usá claves=[{t=1,pos=[0,2,0]},{t=2,rot=[0,90,0],curva="lineal"}].
La pose inicial corresponde a t=0. Cada clave fija posición o rotación local absoluta en grados para los ángulos. El canal omitido mantiene su último valor durante ese tramo. Para una pausa repetí la pose. La curva de llegada por defecto es suave y frena en cada clave.
En [camara] usá claves=[{t=2,desplazamiento=[1,0,0]}] para trasladar desde y hacia juntos respecto del inicio.
Admite de 1 a 16 claves por pista dentro de la duración, en segundos crecientes, separadas al menos 1 ms. No combines claves con masa ni velocidad en el mismo objeto.

<a id="ik"></a>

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
