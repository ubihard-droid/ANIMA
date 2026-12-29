# ANIMA · Turbofán y pizarras

![Corte del turbofán con el flujo exterior y el núcleo en funcionamiento](vista.jpg)

Usá el código de la rama main en Windows. El ZIP de la alfa 4 es anterior a esta función. Necesitás g++ de WinLibs, Python 3.11 o posterior con NumPy y Pillow, FFmpeg y una GPU con OpenGL 3.3 y multisampling. Las escenas usan Segoe UI y Bahnschrift de Windows.

Desde la raíz del repositorio en PowerShell, compilá el renderizador y elegí nombres nuevos para las salidas.

    .\build-raster.cmd
    New-Item -ItemType Directory -Force Salidas | Out-Null

    .\ANIMA.cmd Turbofan.gt --validar
    .\ANIMA.cmd Turbofan.gt Salidas/fan_demo.png --width 1920 --height 1080 --start 145
    .\ANIMA.cmd Turbofan.gt Salidas/fan_demo.mp4 --width 3840 --height 2160
    .\ANIMA.cmd Pizarra.gt Salidas/calculo_demo.mp4
    python -m unittest pruebas_raster pruebas_claves
    python pruebas.py --gpu

Para las pruebas de GPU de las escenas clásicas compilá también con .\build.cmd. El servidor MCP nuevo acepta validar_escena, renderizar y exportar_video con los nombres anteriores o TOML en línea. El cliente que se conectó antes de esta mejora conserva el código anterior.

## Controles del ejemplo

Copiá Turbofan.gt y editá [raster]. Los valores por defecto reproducen el motor didáctico. El número de palas se ajusta con palas entre 4 y 32 y el coeficiente geométrico torsion entre 0 y 1.6. Revisá las holguras al cambiar la geometría. Las rpm de visualización rpm_baja y rpm_alta permiten giro independiente, cero y sentido inverso. Son velocidades ralentizadas, sin calibración de una máquina real.
Con corte=0 se ve media sección. Con corte=3 se conserva la carcasa. Si definís también corte_final, el plano interpola suavemente. flujo de 0 a 2 controla intensidad de las trazas. rotulos=false oculta la tipografía. credito=true en plano 18 agrega la placa de GitHub.
Los planos 0 a 18 corresponden al episodio y 19 a 24 al Short. Usá 1 para el frente, 7 para rotor y estator, 9 para la cámara, 12 a 14 para los ejes y 18 para el exterior. Elegí 1080 × 1920 para los verticales.
Pizarra.gt usa titulo, etiqueta, fraccion de la barra y cuatro pasos en orden temporal. Cada paso contiene segundo de entrada, concepto y expresión con sus unidades. El productor calcula los valores antes de escribir el TOML. Ejemplo editable en [Pizarra.gt](../../Pizarra.gt).

## Implementación

gpu7.cpp activa raster.inc con --raster. render.py delega únicamente escenas registradas al módulo raster_anima.py. La primera pasada rasteriza los triángulos con profundidad y MSAA. La segunda resuelve las capas, reflejos simulados, oclusión aproximada, trazas y tipografía. Para crear otra familia de escenas, registrá un validador, geometría y los cuatro shaders como en ideas/Pizarra. No se aceptan rutas de shaders ni programas arbitrarios en el TOML.
Los flujos y la llama son representaciones gráficas, sin simulación CFD. El modo raster no aplica opciones de trazado de rayos. Los títulos de esta producción usan fuentes locales de Windows.
