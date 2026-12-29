@echo off
setlocal
pushd "%~dp0" || exit /b 1
:inicio
echo.
echo   ANIMA   /   ROBOT GT
echo   1   Presentacion con parpadeo
echo   2   Caminata
echo   3   Montevideo con sonido
echo   4   Abrir escena editable
echo   5   Renderizar mi escena RobotGT.gt
echo   6   Guia del personaje
echo   7   Salir
choice /c 1234567 /n /m "Elegi una opcion: "
if errorlevel 7 goto fin
if errorlevel 6 (start "" notepad.exe "ideas\Mascota\README.md"& goto inicio)
if errorlevel 5 goto exportar
if errorlevel 4 (start "" notepad.exe "RobotGT.gt"& goto inicio)
if errorlevel 3 (start "" "Salidas\RobotGT-Montevideo.mp4"& goto inicio)
if errorlevel 2 (start "" "Salidas\RobotGT-Marcha.mp4"& goto inicio)
if errorlevel 1 (start "" "Salidas\RobotGT-Marca.mp4"& goto inicio)
goto fin
:exportar
set "out=Salidas\RobotGT-toma-%RANDOM%.mp4"
python render.py RobotGT.gt "%out%" --width 1280 --height 720 --samples 12 --bounces 4
if not errorlevel 1 start "" "%out%"
goto inicio
:fin
popd
