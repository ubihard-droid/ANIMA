# BRUMA · De la idea al plano

> La cámara camina detrás de una mujer con kimono rojo. Ella dobla la esquina y se pierde en la bruma.

[![Plano secuencia](Bruma.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4)

**La decisión de cámara** fue dejar que la mujer llegue a la esquina antes que el espectador. En [bruma.frag](../../biblioteca/cine/bruma.frag), la función `path` enlaza dos rectas con un cuarto de círculo. La cámara sigue esa misma curva con un retraso y frena al final.

**La calle** combina fachadas de madera, cortinas, faroles y reflejos sobre adoquines. La figura y la ropa se construyen con funciones de distancia. La bruma aumenta con la profundidad y la posición en la segunda calle.

**El sonido** se calcula en [Python](../../biblioteca/cine/bruma_ambiente.py). Los contactos de los pies siguen la fase de la caminata. Al alejarse la mujer, baja el volumen de los pasos y quedan las gotas y el aire.

## Recrear la toma con sonido

Desde la raíz de ANIMA con NumPy y SciPy en el entorno de Python, ejecutá

```powershell
.\ANIMA.cmd cine/bruma master.mp4 --width 2880 --height 1620
python biblioteca/cine/bruma_ambiente.py pasos.wav
ffmpeg -n -i master.mp4 -i pasos.wav -vf scale=1920:1080:flags=lanczos -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart Bruma.mp4
```

[Volver a ANIMA](../../README.md)
