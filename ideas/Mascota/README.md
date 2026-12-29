# Robot GT · Mascota de ANIMA

Abrí RobotGT.cmd para ver las tomas o editar RobotGT.gt. El menú usa los reproductores asociados a Windows. La opción 5 genera una toma nueva y requiere la GPU disponible.

## Usarlo en otra escena

Agregá este bloque al final de una escena TOML v7. Requiere ANIMA 8 alfa 4. El ZIP de Windows incluye las tomas para el menú. Si usás el código fuente, podés generar los videos con los comandos de abajo.

```toml
[robot_gt]
accion="reposo"
pos=[0,0,0]
rot=[0,0,0]
escala=1
mirada=[0,-12,2]
parpadeos=[1.36,3.97,4.28]
```

- La raíz queda entre los pies, con Y vertical y frente en +X. La mirada rota la cabeza en grados XYZ. La escala afecta al personaje completo.
- En reposo podés animar la raíz con claves de posición y rotación. Cada valor de parpadeos marca el cierre de ambos ojos en segundos. Usá [] para mantenerlos abiertos.
- Con accion="caminar" da seis pasos de izquierda a derecha sobre el eje local X durante la escena. El recorrido está centrado en pos. RobotGT-Marcha.gt incluye la cámara de seguimiento.
- Se admite un personaje por escena. Reservá GT y los nombres con prefijo GT_ para el personaje. Podés vincular una pieza a GT_manoD o GT_manoI mediante padre.
- Conservá Bipedo.gt junto al compilador. Los empalmes y el visor están en ideas/Mascota. El personaje se construye en robot_gt.py.

## Renderizar desde la raíz

Elegí nombres de salida nuevos. Requiere Python 3.11 o posterior, OpenGL 3.3 de compatibilidad y FFmpeg en PATH.

```powershell
.\ANIMA.cmd RobotGT.gt --validar
.\ANIMA.cmd RobotGT.gt retrato.png --width 1920 --height 1080 --samples 24
.\ANIMA.cmd RobotGT-Marcha.gt paseo.mp4 --width 1280 --height 720 --samples 12
python ideas/Mascota/robot.py marca.mp4 --width 1920 --height 1080 --samples 16
python ideas/Mascota/robot.py --calle calle.mp4 --width 1920 --height 1080 --samples 10
ffmpeg -n -i calle.mp4 -i Salidas/Montevideo-ambiente.wav -c:v copy -c:a aac -b:a 192k entrega.mp4
```

Las tomas especiales de presentación y Montevideo usan el guion de robot.py con la estructura original de Bipedo.gt. Editar RobotGT.gt cambia la escena reutilizable del menú. Por MCP reconectá el servidor, consultá listar_escenas y validá RobotGT.gt o RobotGT-Marcha.gt antes de renderizar.
