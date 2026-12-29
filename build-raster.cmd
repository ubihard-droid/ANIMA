@echo off
setlocal
cd /d "%~dp0"
g++ -std=c++17 -O3 -s -static "-ffile-prefix-map=%CD%=." gpu7.cpp -lopengl32 -lgdi32 -o ANIMA-Raster.exe
