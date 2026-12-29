# ANIMA

**ANIMA is a C++17 3D animation engine built in Montevideo, Uruguay.** It draws each frame on your GPU using OpenGL.

[Español](README.md) · [Download for Windows](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/ANIMA-Windows-x64.zip) · [MCP setup](MCP.md) · [Watch Robot GT](https://ubihard-droid.github.io/ANIMA/en.html)

## Why animate with code?

Picture an exploded view of a machine. A bushing slides up a shaft, pauses and returns. What happens when the shaft gets taller? In [Cinematica.gt](Cinematica.gt) you can edit the height of the two poses that define the pause. The engine computes the motion between poses. The cover and its mark move together because they share a parent. Git can show you exactly which measurements changed.

Start by editing a text file. The Windows ZIP includes the compiled C++ engine.

## From text to pixels

| Stage | What happens | Source |
|---|---|---|
| Scene | A `.gt` file describes dimensions, materials, camera and timing in TOML. | [Example](Cinematica.gt) |
| Preparation | Python validates the scene, generates shader code and launches the renderer. | [escena.py](escena.py) · [render.py](render.py) |
| C++17 renderer | `ANIMA-GPU.exe` creates an OpenGL context, requests shader compilation, sends frame time and reads back pixels. | [gpu7.cpp](gpu7.cpp) · [build.cmd](build.cmd) |
| GPU | During drawing, a program called a shader runs on the GPU to calculate pixel colors. ANIMA uses GLSL for these programs. | [Geometry](objetos.glsl) · [Materials](pbr.glsl) |
| Output | FFmpeg encodes the pixel stream as PNG or MP4. | [render.py](render.py) |

## 1 · Move a yellow sphere

Extract **ANIMA-Windows-x64** into a writable folder. You need Windows x64, an OpenGL 3.3 compatibility profile, Python 3.11+ and FFmpeg with libx264 on your PATH. For a source checkout, run `.\build.cmd` first with MinGW-w64 g++.

Save this as [**Primera.gt**](Primera.gt) next to `ANIMA.cmd`. The value `7` identifies the scene format used by ANIMA 8.

```toml
version = 7
duracion = 2
fps = 24

[camara]
desde = [0, 1, 6]
hacia = [0, 1, 0]
campo = 35

[materiales.amarillo]
color = "#FACC15"

[objetos.bola]
tipo = "esfera"
material = "amarillo"
radio = 0.5
pos = [-2, 1, 0]
claves = [{t = 2, pos = [2, 1, 0]}]
```

The camera looks at `[0, 1, 0]`. Coordinates are `[X, Y, Z]`. In this view X runs left to right, Y controls height and Z controls depth. The sphere starts at X = −2. The keyframe in `claves` places it at X = 2 after two seconds. ANIMA fills in the motion. Run these commands in PowerShell from the project folder.

```powershell
.\ANIMA.cmd Primera.gt --validar
.\ANIMA.cmd Primera.gt centro.png --start 24 --width 320 --height 180 --samples 2
.\ANIMA.cmd Primera.gt movimiento.mp4 --width 320 --height 180 --samples 2
```

- Validation reports **2 seconds × 24 frames per second = 48 frames**.
- `centro.png` shows the sphere in the middle. Frame indices start at zero, so index 24 means **24 ÷ 24 = 1 second**.
- `movimiento.mp4` shows the complete motion without sound. Use fresh output names for each run.

Change the last line to `claves = [{t = 2, pos = [2, 2, 0]}]` to make the sphere rise as it moves. Remove the line to keep it still.

## 2 · Trace one second through C++

In [gpu7.cpp](gpu7.cpp), `int u=loc("view")` finds the shader parameter that receives the dimensions and time. The render loop contains this line.

```cpp
Uniform3f(u,w,h,(float(start)+i)/fps); glRectf(-1,-1,1,1);
```

`w` and `h` are the image width and height. For the PNG, `start` is 24 and the first loop index `i` is zero. The engine sends **(24 + 0) ÷ 24 = 1 second** to the GPU. `glRectf` draws a rectangle covering the image so the shader runs across it. `glReadPixels` retrieves the result.

## 3 · From a single part to a walking robot

Replace `Primera.gt` in the commands above with any example below and choose fresh output names.

| Example | What to watch |
|---|---|
| [Cinematica.gt](Cinematica.gt) | Two identical positions at different times make the bushing pause. |
| [BrazoIK.gt](BrazoIK.gt) | Set the hand target. Inverse kinematics uses the link lengths to position the elbow. |
| [Bipedo.gt](Bipedo.gt) | Track the planted foot while the other swings forward. |
| [Terreno.gt](Terreno.gt) | Compare the foot height with each step. |
| [RobotGT.gt](RobotGT.gt) · [Walk cycle](RobotGT-Marcha.gt) | Adjust gaze, blinking and posture on a reusable character. |

## 4 · Robot GT climbs an A-frame ladder

[![Robot GT climbing, crossing the platform and descending. Accelerated preview.](docs/robot-gt.webp)](https://ubihard-droid.github.io/ANIMA/en.html)

**[Play the interactive demo](https://ubihard-droid.github.io/ANIMA/en.html)** · [MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.mp4) · [Blender files and data](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.zip)

Pause the demo as a gripper opens. Which three contacts remain? Inspect all 313 frames, step through the handoffs and download the forces estimated by the simplified model.

[Jump to frame 157](https://ubihard-droid.github.io/ANIMA/en.html?frame=157) · [Vote on the next challenge](https://github.com/ubihard-droid/ANIMA/issues/1)

- **Animate in ANIMA.** Drop the [Robot GT component](RobotGT.gt) into a TOML scene. Set the pose, gaze, scale and blink times, or try the [walking example](RobotGT-Marcha.gt).
- **Inspect the industrial model.** [Python scripts](ideas/Escalera/) plan the motion and check the dynamics. Blender Cycles renders the detailed model. The demo uses ideal grips and prescribed motion.

### Compare the ladder climb with walking on uneven ground

[![Walking robot · ANIMA 8 alpha 3](ideas/Bipedo/Terreno.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4)

[Watch video · MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4) · [Terreno.gt](Terreno.gt) · [Python + IK](ideas/Bipedo/)

## 5 · Write a custom GLSL scene with BRUMA

Open [the GLSL source](biblioteca/cine/bruma.frag) to see how the street, fog and camera are programmed.

> Walk down a street in Japan at dusk. A woman in a red kimono walks ahead of you. She turns the corner. The camera follows a moment later, just as she disappears into the mist.

[![BRUMA, a continuous tracking shot through a lantern-lit street](ideas/BRUMA/Bruma.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4)

[Watch the 15-second film with sound](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4) · 1080p · 24 fps

```powershell
.\ANIMA.cmd --listar
.\ANIMA.cmd cine/bruma corner.png --start 169
.\ANIMA.cmd cine/bruma shot.mp4 --width 1920 --height 1080
```

Use new output filenames. The CLI produces silent video. See the [sound script](biblioteca/cine/bruma_ambiente.py) for the procedural stereo track.

Try `naturaleza/mar`, `arte/aurora` or `ciencia/flujo` to explore the other scenes. If ANIMA helps you, **star the repository** or [suggest the next shot](https://github.com/ubihard-droid/ANIMA/issues/new).

Created and directed by Gabriel (GT), Uruguay. Development assisted by Codex and Antigravity. [Asset credits](NOTAS.md).
