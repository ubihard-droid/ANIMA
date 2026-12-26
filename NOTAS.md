# Notas de la alfa 8

## Qué incluye

- Motor para Windows x64. La carpeta de fuentes incluye C++, Python y GLSL. El ZIP de la versión incluye además los dos ejecutables recompilados.
- Escenas TOML y [catálogo GLSL](biblioteca/catalogo.toml). Para agregar una escena autónoma, creá `biblioteca/categoria/nombre.frag` y registrá el nombre, los fps y la duración en cuadros. El shader recibe `uniform vec3 view` con ancho, alto y tiempo en segundos.
- Las escenas mecánicas y las explosiones son visualizaciones. El mar usa oleaje procedural. En `ciencia/flujo` el perfil laminar del tubo se calcula con la ley de Hagen–Poiseuille.
- El render principal funciona sin Blender. La física de cuerpos rígidos de Domino.gt y el acabado experimental `--cycles` de naturaleza/mar requieren Blender. La integración CAD y las mallas tienen dependencias adicionales.

## Verificación

Compilá con g++ de MinGW-w64 y probá los módulos desde PowerShell. Para la prueba de video también hace falta ffprobe.

```powershell
.\build.cmd
python pruebas.py --gpu
python pruebas_catalogo.py --gpu
python pruebas_video_mcp.py
```

Para incluir el sonido de BRUMA en el último control, agregá `--audio` con NumPy y SciPy disponibles. El control opcional `prueba_mcp.py` requiere el SDK de Python para MCP.

## Recursos de terceros

Los mapas de [metal oxidado](https://polyhaven.com/a/rusty_metal_04) y [madera](https://polyhaven.com/a/wood_table_001) proceden de Poly Haven y se distribuyen bajo [CC0](https://polyhaven.com/license). El entorno studio.exr procede de Greg Zaal / Poly Haven vía Blender. Se incluye el [aviso de procedencia del HDRI](HDRI-CREDITS.txt). Esos avisos corresponden a los recursos indicados.

[Volver a ANIMA](README.md)
