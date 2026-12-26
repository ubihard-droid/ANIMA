@echo off
cd /d "%~dp0"
g++ -std=c++17 -O3 -s -static "-ffile-prefix-map=%CD%=." gpu7.cpp -lopengl32 -lgdi32 -o ANIMA-GPU.exe
if errorlevel 1 exit /b 1
g++ -std=c++17 -O3 -s -static "-ffile-prefix-map=%CD%=." caustics.cpp -o ANIMA-Caustics.exe
