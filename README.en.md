# ANIMA

**Local 3D animation engine from Montevideo, Uruguay.** Create a scene in TOML, render GLSL on your GPU, or direct ANIMA through MCP.

[Español](README.md) · [Download for Windows](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/ANIMA-Windows-x64.zip) · [MCP setup](MCP.md)

## Robot GT climbs an A-frame ladder

[![Robot GT climbing, crossing the platform and descending. Accelerated preview.](docs/robot-gt.webp)](https://ubihard-droid.github.io/ANIMA/en.html)

**[Play the interactive demo](https://ubihard-droid.github.io/ANIMA/en.html)** · [MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.mp4) · [Blender files and data](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.4/RobotGT-Escalera.zip)

Pause the demo as a gripper opens. Which three contacts remain? Inspect all 313 frames, step through the handoffs and download the forces estimated by the simplified model.

[Jump to frame 157](https://ubihard-droid.github.io/ANIMA/en.html?frame=157) · [Vote on the next challenge](https://github.com/ubihard-droid/ANIMA/issues/1)

- **Animate in ANIMA.** Drop the [Robot GT component](RobotGT.gt) into a TOML scene. Set the pose, gaze, scale and blink times, or try the [walking example](RobotGT-Marcha.gt).
- **Inspect the industrial model.** [Python scripts](ideas/Escalera/) plan the motion and check the dynamics. Blender Cycles renders the detailed model. The demo uses ideal grips and prescribed motion.

## Walking robot · ANIMA 8 alpha 3

[![Walking robot · ANIMA 8 alpha 3](ideas/Bipedo/Terreno.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4)

[Watch video · MP4](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.3/Terreno.mp4) · [Terreno.gt](Terreno.gt) · [Python + IK](ideas/Bipedo/)

## One idea · BRUMA

> Walk down a street in Japan at dusk. A woman in a red kimono walks ahead of you. She turns the corner. The camera follows a moment later, just as she disappears into the mist.

[![BRUMA, a continuous tracking shot through a lantern-lit street](ideas/BRUMA/Bruma.webp)](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4)

[Watch the 15-second film with sound](https://github.com/ubihard-droid/ANIMA/releases/download/v8.0.0-alpha.2/Bruma.mp4) · 1080p · 24 fps

ANIMA renders scenes on your GPU with C++ and OpenGL. Python compiles TOML scenes and FFmpeg encodes the result. A compatible assistant can create scenes from primitives, validate them, preview a frame and export video through MCP. Custom cinematics such as BRUMA require authored shaders. Rendering runs locally without video generation credits. Your AI client may charge separately.

### Render your first shot

Extract the Windows x64 release ZIP. You need OpenGL 3.3 compatibility, Python 3.11+ and FFmpeg with libx264 on your PATH. For a source checkout, run `.\build.cmd` first with MinGW-w64 g++. In PowerShell, from the project folder, run

```powershell
.\ANIMA.cmd --listar
.\ANIMA.cmd cine/bruma corner.png --start 169
.\ANIMA.cmd cine/bruma shot.mp4 --width 1920 --height 1080
```

Use new output filenames. The CLI produces silent video. See the [sound script](biblioteca/cine/bruma_ambiente.py) for the procedural stereo track.

Try `naturaleza/mar`, `arte/aurora` or `ciencia/flujo` to explore the other scenes. If ANIMA helps you, **star the repository** or [suggest the next shot](https://github.com/ubihard-droid/ANIMA/issues/new).

Created and directed by Gabriel (GT), Uruguay. Development assisted by Codex and Antigravity. [Asset credits](NOTAS.md).
