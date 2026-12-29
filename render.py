"""ANIMA 8 alfa. Escenas .gt y biblioteca GLSL."""
from pathlib import Path
import subprocess as sp
import argparse, tempfile, sys
from catalogo import cargar, CATALOGO
from cad import prepare
from escena import compile_scene, ROOT as root

p=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
p.add_argument('scene',nargs='?')
p.add_argument('--listar',action='store_true')
p.add_argument('out',type=Path,nargs='?')
p.add_argument('--cycles',action='store_true',help='Acabado experimental en CPU de naturaleza/mar, PNG 16:9')
p.add_argument('--blend',action='store_true',help='Guardar también la escena editable con --cycles')
p.add_argument('--validar',action='store_true')
for k,d in dict(width=1280,height=720,frames=None,start=0,samples=16,bounces=16,gi=0).items():
    p.add_argument('--'+k,type=int,default=d)
p.add_argument('--freecad-python')
a=p.parse_args()
if a.scene and Path(a.scene).suffix.lower()=='.gt' and not a.listar:
    from raster_anima import entrada
    entrada(a,p,root)
if a.listar:
    print('ANIMA 8 alfa')
    print(*sorted(CATALOGO), *sorted(f.name for f in root.glob('*.gt')), sep='\n')
    sys.exit()
if not a.scene:p.error('Falta escena. Usá --listar')
if a.blend and not a.cycles:p.error('--blend requiere --cycles')
if a.cycles and a.scene!='naturaleza/mar':p.error('Por ahora --cycles solo admite naturaleza/mar')
glsl=a.scene in CATALOGO
try:
    if glsl:
        source,a.fps,total=cargar(a.scene)
        invalid={'--bounces','--gi','--freecad-python'}
        if not a.cycles:invalid.add('--samples')
        if any(key.split('=')[0] in invalid for key in sys.argv[1:]):
            p.error('Opción no compatible con el render seleccionado')
    else:
        path=Path(a.scene)
        if not path.exists() and path.name==a.scene and path.suffix=='.gt':
            path=root/path
        source,meta=compile_scene(path)
        a.fps=meta['fps']
        total=max(1,round(meta['duration']*a.fps))
except (ValueError,OSError,TypeError) as e:
    p.error(str(e))
if a.validar:
    print(f'{a.scene}: {total} cuadros a {a.fps} fps. Estructura válida.')
    sys.exit()
if not a.out:p.error('Falta el destino')
out=a.out.resolve()
ext=out.suffix.lower()
if a.frames is None:a.frames=total-a.start if ext=='.mp4' else 1
if out.exists():p.error('Ya existe el destino')
if ext not in ['.png','.mp4','.exr'] or (ext!='.mp4' and a.frames!=1):p.error('Revisá extensión y cuadros')
if not (0<a.samples<=1024 and 0<a.bounces<=32 and 0<a.width<=8192 and 0<a.height<=8192 and a.start>=0 and a.frames>0 and a.start+a.frames<=total):p.error('Dimensiones, cuadros o calidad fuera de rango')
if ext=='.mp4' and (a.width%2 or a.height%2):p.error('El video necesita medidas pares')
if a.cycles:
    import os
    if ext!='.png' or a.width*9!=a.height*16:
        p.error('Usá una salida PNG de relación 16:9')
    if a.blend and out.with_suffix('.blend').exists():p.error('El archivo .blend ya existe')
    exe=Path(os.getenv('GT_BLENDER',r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'))
    if not exe.is_file():p.error('Definí GT_BLENDER con la ruta al ejecutable de Blender')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        dst=Path(tmp)/out.name
        cmd=[exe,'-b','--factory-startup','-t','8','--python-exit-code','1','-P',
             root/'biblioteca/naturaleza/mar_cycles.py','--',dst,str(a.start/a.fps),str(a.width),str(a.samples)]
        if a.blend:cmd.append('--blend')
        if sp.run(cmd).returncode or not dst.is_file():p.error('Falló el render Cycles')
        if a.blend:dst.with_suffix('.blend').rename(out.with_suffix('.blend'))
        dst.rename(out)
    print(out)
    sys.exit()
hdr=ext=='.exr'
if glsl and hdr:p.error('Las escenas GLSL del catálogo exportan PNG o MP4 SDR')
u=meta['uniforms'] if not glsl else {}
if not glsl:u.update(samples=a.samples,bounces=a.bounces,blur=4.5,fillLight=.22,linearOut=int(hdr),shutter=.5/a.fps,waterLevel=meta['water'],gi=a.gi)
ff=['ffmpeg','-nostdin','-v','error','-n']
with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
    temp=Path(tmp)
    shader=temp/'scene.frag'
    shader.write_text(source,encoding='utf8')
    env=mesh=maps='-'
    if not glsl:
        if meta['physics']:
            from fisica import simulate
            try:
                simulate(shader,meta,a.start,a.frames)
            except (ValueError,OSError,sp.CalledProcessError) as e:
                p.error(f'Física: {e}')
        if meta['glass']:
            mesh=temp/'flux.bin'
            sp.run([root/'ANIMA-Caustics.exe',str(meta['water']),mesh],check=True)
        try:
            mesh=prepare(temp,mesh,meta['assets'],a.freecad_python,meta)
        except (ValueError,OSError,sp.CalledProcessError) as e:
            p.error(f'Importación de geometría: {e}')
        env=temp/'env.raw'
        sp.run(ff+['-i',meta['panorama'],'-frames:v','1','-vf','format=gbrpf32le,scale=1024:512:flags=area','-pix_fmt','gbrpf32le','-f','rawvideo',env],check=True)
        if meta['maps']:
            maps=temp/'textures.rgb'
            with maps.open('wb') as f:
                for path in meta['maps']:
                    sp.run(ff+['-i',path,'-frames:v','1','-vf','scale=1024:1024:flags=lanczos,vflip','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=f,check=True)
            if maps.stat().st_size!=len(meta['maps'])*1024*1024*3:p.error('Mapa de textura incompleto')
    cmd=[root/'ANIMA-GPU.exe' ,shader,*map(str,(a.width,a.height,a.frames,a.fps,a.start)),env,mesh,maps]
    for k,v in u.items():cmd.extend([k,str(v)])
    dst=temp/out.name
    encode=ff+['-f','rawvideo','-pix_fmt','gbrpf32le' if hdr else 'rgb24','-s',f'{a.width}x{a.height}','-framerate',str(a.fps),'-i','-']
    if ext=='.mp4':encode+=['-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart']
    else:encode+=['-frames:v','1','-update','1']
    if glsl and ext=='.mp4':
        encode+=['-vf','scale=out_color_matrix=bt709:out_range=tv','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    with sp.Popen(cmd,cwd=root,stdout=sp.PIPE) as proc:
        try:
            rc=sp.run(encode+[dst],stdin=proc.stdout).returncode
        finally:
            proc.stdout.close()
        if proc.wait() or rc or not dst.exists():sys.exit('Falló el render')
    dst.rename(out)
print(out)
