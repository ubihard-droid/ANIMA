# El bípedo de ANIMA 8 alfa 3

[Ver el robot en movimiento](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4)

![Robot sobre plataformas](Terreno.webp)

Desde la raíz del paquete de Windows, con Python 3.11 o posterior y FFmpeg disponibles, elegí una salida nueva.

```powershell
.\ANIMA.cmd Terreno.gt --validar
.\ANIMA.cmd Terreno.gt escalera.mp4 --width 1280 --height 720 --samples 16 --bounces 5
```

Con el servidor MCP de esta versión, consultá listar_escenas y pasá Terreno.gt a validar_escena, renderizar o exportar_video. Volvé a conectar el servidor si todavía muestra el catálogo anterior.

| Escena | Qué muestra |
|---|---|
| Cinematica.gt | Claves de posición, rotación y cámara |
| BrazoIK.gt | Alcance de dos eslabones y objetivo móvil |
| Bipedo.gt | Seis pasos en piso plano |
| Terreno.gt | Subida y bajada sobre ocho plataformas |

## Cambiar el terreno

Las ocho alturas se expresan en metros, de izquierda a derecha. El generador crea una escena nueva con las plataformas, el recorrido de cada tobillo y la cadera. Para que el equilibrio se recalcule, cambiá las alturas en el generador. Mover solo las cajas de la escena deja las trayectorias originales.

```powershell
python ideas/Bipedo/terreno.py prueba.gt --alturas 0 0.04 0.11 0.08 0.18 0.10 0.05 0
python ideas/Bipedo/equilibrio.py prueba.gt
```

Usá perfiles de escalones moderados. Si falla la verificación, reducí los desniveles. El verificador requiere la GPU y los nombres y dimensiones del robot generado. Sin argumentos prueba Terreno.gt y dos perfiles adicionales.

## Modelo y límites

El generador usa un péndulo invertido de altura variable. Aproxima el centro de masa a 24 cm sobre la cadera. Resuelve la posición horizontal con anticipación para que el punto de momento cero (ZMP) siga la referencia del pie de apoyo. Durante cuatro cuadros de doble apoyo, la referencia pasa de un pie al otro. La animación entra y sale en movimiento.

El verificador lee del shader las posiciones a intervalos de un cuarto de cuadro. Comprueba apoyo, penetración vertical de suelas, alcance de los tobillos y flexión de rodillas. En los cuadros interiores reconstruye el ZMP por diferencias finitas con una tolerancia de 5 mm. Las cifras corresponden al modelo simplificado. No hay respuesta a empujones en tiempo real, colisiones de cuerpo completo ni simulación de masas individuales.
