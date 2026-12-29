# GT inventos · Montevideo

Plano continuo inspirado en Ciudad Vieja. La esquina es ficticia. El robot camina, dobla 90 grados y pasa ante la vidriera. La cámara virtual baja, gira con el personaje y vuelve a subir.

## Reproducir con ANIMA 8 alfa 3

Extraé el paquete en una carpeta nueva. Desde la carpeta ANIMA, con la GPU disponible, Python y FFmpeg en PATH, elegí nombres de salida nuevos.

```powershell
python ideas/Montevideo/rodaje.py muestra.png --start 135 --width 960 --height 540 --samples 4
python ideas/Montevideo/rodaje.py toma.mp4 --width 1920 --height 1080 --samples 12 --bounces 4
ffmpeg -n -i toma.mp4 -i Salidas/Montevideo-ambiente.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart entrega.mp4
```

## Qué editar

- Bipedo.gt contiene el personaje y la marcha. Mantené el orden de sus objetos para que coincidan los identificadores del shader compilado.
- ideas/Montevideo/rodaje.py adapta ese shader en memoria para este plano de 12 segundos. Ejecutalo como proceso independiente. El catálogo MCP incluye el robot base. Para esta toma usá el script.
- recorrido.glsl define la curva de la esquina. calle.glsl define la vereda, calzada, bandera y planos de fachada. decor.glsl crea las macetas y los faroles.
- Los cinco PNG ya están listos. Para cambiar el cartel editá fachadas.py y ejecutalo con Pillow y la fuente Liberation Sans Bold. Regenera las texturas en la carpeta del plano.
- Se incluye el ambiente estéreo. ambiente.py usa NumPy y SciPy para sintetizar los pasos y el tránsito. Requiere que Salidas/Montevideo-ambiente.wav esté libre.

La caminata de esta toma utiliza el ciclo plano de Bipedo.gt adaptado al recorrido curvo.
