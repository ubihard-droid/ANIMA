# Robot GT · Escalera de dos hojas

[Visor interactivo](https://ubihard-droid.github.io/ANIMA/) · [Interactive demo](https://ubihard-droid.github.io/ANIMA/en.html) · [Paquete editable](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.zip)

[![Pinza de Robot GT en un asidero lateral](../../docs/agarre.jpg)](https://ubihard-droid.github.io/ANIMA/)

## Repetir el cálculo

Desde esta carpeta ejecutá los comandos en un entorno de Python con NumPy y SciPy. El archivo codos.json contiene las posiciones empleadas en el video. Si querés volver a optimizarlas, ejecutá primero python optimizar.py.

```sh
python fuerzas.py
python visor.py
```

Para ver el resultado sin conexión, copiá el MP4 de docs junto a Visor-RobotGT.html y contactos.csv. El visor publicado usa una copia de los datos. Para explorar una variante modificada usá el visor recién generado.

## Reproducir el render

La descarga editable incluye las escenas con los materiales empaquetados. Para regenerar la escalera desde el repositorio con Blender 5.3, creá Salidas en la raíz, instalá la fuente Liberation Sans Bold si hace falta y ejecutá desde la raíz con nombres de salida nuevos.

```sh
blender -b --factory-startup --python-exit-code 1 -P ideas/Escalera/escalera.py -- cruce.png 1280 16 125 guardar
blender -b Salidas/cruce.blend -P ideas/Escalera/video.py
python ideas/Escalera/taller.py
ffmpeg -n -framerate 15 -start_number 1 -i Salidas/EscaleraFrames/gt_%04d.png -i Salidas/EscaleraGT.wav -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -movflags +faststart RobotGT-Escalera.mp4
```

El render industrial comparte el modelo de [Ciudad Vieja](../Mascota/cycles.py). El componente de ANIMA en [RobotGT.gt](../../RobotGT.gt) usa una geometría más simple para previsualizar en la GPU.

## Qué muestra la prueba

El robot mueve una pinza, vuelve a sujetarse y mueve el pie opuesto. Las dos hojas tienen travesaños y están unidas por una plataforma. Los asideros elevados se agregaron para mantener el alcance de las pinzas durante el cruce. El plano empieza y termina con las manos en los asideros.

La trayectoria está programada. Los eslabones de cada pierna miden 0,59 m y los del brazo, 0,45 m. Una búsqueda entre orientaciones de codo reduce los cambios bruscos y la interferencia con los agarres. Los ejes, brazos, piernas, dedos y ojos se animan en el archivo de Blender. La escena de Ciudad Vieja es un archivo separado con dos cámaras, giro de cabeza y parpadeo.

## Qué se midió

- Los 313 cuadros a 15 fps duran 313 / 15 = 20,87 s. Se comparan las posiciones del modelo numérico con los centros articulares del archivo 3D.
- Cada pie cuenta cuando el rectángulo de su suela coincide en altura y solapa con una huella o el piso. Cada mano cuenta si la pinza está cerrada en su estación de agarre. El contacto geométrico no implica necesariamente carga.
- El cálculo posterior aproxima las partes por masas puntuales. Distribuye el 48 % en tronco y cabeza y el resto entre ambos lados, según fuerzas.py. Usa gravedad 9,81 m/s², fricción 0,55 y una escalera rígida y simétrica cuya masa equivale al 25 % de la masa del robot.
- Por cuadro se plantean fuerzas y momentos para robot y escalera. Las suelas y las patas solo empujan, con fricción limitada. Las pinzas se idealizan como agarres capaces de tirar o empujar. El gráfico indica el mínimo de la mayor suma de valores absolutos de las componentes de fuerza por pinza, normalizada por el peso del robot. No es la presión de cierre de los dedos.
- La hoja de resultados incluye tiempo, apoyos, error de longitud, holgura bajo las suelas, estimación de carga, residuo y reacción vertical total en la base.

## Alcance

Es cinemática inversa con verificación dinámica posterior. No hay simulación de caída libre, flexión de la escalera, impactos, límites de motores, resistencia de materiales ni verificación exhaustiva de colisiones. Los resultados describen esta animación y sus supuestos. No validan una maniobra humana ni una escalera real.


## English

The editable download includes two packed Blender scenes and a frame-by-frame contact viewer. Run `python fuerzas.py` with NumPy and SciPy to reproduce the force checks. Motion is prescribed. This simplified inverse dynamics model assumes ideal grips, a rigid frame and approximate masses. It does not establish real-world safety or hardware performance.
