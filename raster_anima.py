"""Render raster de dos pasadas para escenas registradas. Nunca ejecuta código del TOML."""
import subprocess as sp,sys,tempfile,tomllib,shutil
from pathlib import Path

def validar(doc):
    if set(doc)!={'version','fps','duracion','raster'} or doc['version']!=7:
        raise ValueError('Usá version=7, fps, duracion y [raster]')
    fps=doc['fps'];dur=doc['duracion'];cfg=doc['raster']
    if type(fps)!=int or not 1<=fps<=120 or type(dur) not in (int,float) or not 1<=dur*fps<=30000:
        raise ValueError('Duración o fps fuera de rango')
    if isinstance(cfg,dict) and cfg.get('escena')=='pizarra':
        from ideas.Pizarra import pizarra
        pizarra.validate(cfg,dur)
        return fps,round(dur*fps),cfg
    if not isinstance(cfg,dict) or cfg.get('escena')!='turbofan':raise ValueError('Escena raster desconocida')
    if 'corte_final' in cfg and 'corte' not in cfg:raise ValueError('Falta corte inicial')
    limits={'torsion':(0,1.6),'corte_final':(0,3),'rpm_baja':(-10000,10000),'rpm_alta':(-10000,10000),'corte':(0,3),'flujo':(0,2),'tiempo':(0,50000)}
    for k,x in cfg.items():
        if k in limits:
            lo,hi=limits[k]
            if type(x) not in (int,float) or not lo<=x<=hi:raise ValueError(k+' fuera de rango')
        elif k in ('rotulos','fundido','credito'):
            if type(x)!=bool:raise ValueError(k+' debe ser booleano')
        elif k=='palas':
            if type(x)!=int or not 4<=x<=32:raise ValueError('Cantidad de palas inválida')
        elif k=='plano':
            if type(x)!=int or not 0<=x<25:raise ValueError('Plano inválido')
        elif k=='subtitulos':
            if not isinstance(x,list) or len(x)>32:raise ValueError('Subtítulos inválidos')
            for row in x:
                if not isinstance(row,list) or len(row)!=2 or type(row[0]) not in (int,float) or not 0<=row[0]<dur or not isinstance(row[1],str) or len(row[1])>100:raise ValueError('Revisá tiempo y texto')
        elif k!='escena':raise ValueError('Opción desconocida '+k)
    return fps,round(dur*fps),cfg

def entrada(a,parser,root):
    src=Path(a.scene)
    if not src.exists() and src.name==a.scene:src=root/src
    if not src.is_file():return
    try:doc=tomllib.loads(src.read_text('utf-8-sig'))
    except (UnicodeError,ValueError):return
    if 'raster' not in doc:return
    try:
        fps,total,c=validar(doc)
        if a.validar:
            print(f'ANIMA raster / {total} cuadros a {fps} fps');sys.exit(0)
        if not a.out or a.cycles or a.blend:raise ValueError('Indicá destino .mp4 o .png')
        out=a.out.resolve()
        if out.exists() or out.suffix.lower() not in ('.mp4','.png'):raise ValueError('Usá un destino nuevo .mp4 o .png')
        png=out.suffix.lower()=='.png'
        count=a.frames if a.frames is not None else (1 if png else total-a.start)
        if a.start<0 or count<1 or a.start+count>total or (png and count!=1):raise ValueError('Rango de cuadros inválido')
        w,h=a.width,a.height
        if not (16<=w<=4096 and 16<=h<=4096 and not(w%2 or h%2)):raise ValueError('Dimensiones inválidas')
        render(root,w,h,fps,total,c,out,a.start,count,png)
    except (OSError,ValueError,sp.CalledProcessError) as e:parser.error(str(e))
    print(out);sys.exit(0)

def render(root,w,h,fps,total,c,out,start,count,png):
    import numpy as np
    board=c['escena']=='pizarra'
    if board:from ideas.Pizarra import pizarra as scene
    else:from ideas.Turbofan import turbofan as scene
    exe=root/'ANIMA-Raster.exe'
    if not exe.exists():raise ValueError('Compilá con build-raster.cmd')
    if not board:scene.setup(w,h)
    i=c.get('plano',0)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        tmp=Path(folder)
        for sh in ('modelo.vert','modelo.frag','pantalla.vert','pantalla.frag'):
            shutil.copyfile(root/'ideas'/('Pizarra' if board else 'Turbofan')/sh,tmp/sh)
        vertices=scene.V if board else scene.geometria(c.get('palas',20),c.get('torsion',.94))
        vertices.tofile(tmp/'modelo.bin')
        keys=[];layers={}
        if board:(tmp/'capa0.rgba').write_bytes(scene.layer(w,h,c))
        for k in range(start+count):
            time=k/fps
            if board:
                keys.append([r[0] for r in c['pasos']]+[time,c['fraccion'],min(1,(time+.05)/(c['pasos'][3][0]+.6)),1,0,0,0,0,0])
                continue
            fade=min(1,k/12,(total-k)/17) if c.get('fundido',False) else 1
            key=scene.frame(i,c.get('tiempo',0)+time,k/total,fade)
            if 'corte' in c:
                u=k/max(total-1,1)
                key[5]=c['corte']+(c.get('corte_final',c['corte'])-c['corte'])*u*u*(3-2*u)
            text=next((s for t,s in reversed(c.get('subtitulos',[])) if t<=time),'')
            if text not in layers:
                layer=layers[text]=len(layers)
                pixels=scene.label(i,text,c.get("credito",False)) if c.get('rotulos',True) else bytes(w*h*4)
                (tmp/f'capa{layer}.rgba').write_bytes(pixels)
            keys.append(key+[layers[text],c.get('rpm_baja',6.78),c.get('rpm_alta',12.8),c.get('flujo',1)])
        np.asarray(keys,dtype='<f4').tofile(tmp/'tomas.bin')
        cmd=[exe,'--raster',*map(str,(w,h,count,fps,start)),'-','-','-']
        ff=['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-']
        if png:ff+=['-vf','vflip','-frames:v','1','-update','1']
        else:ff+=['-vf','vflip,scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','12','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']
        dst=tmp/out.name
        with sp.Popen(cmd,cwd=tmp,stdout=sp.PIPE) as proc:
            try:sp.run(ff+[dst],stdin=proc.stdout,check=True)
            finally:proc.stdout.close()
            if proc.wait():raise ValueError('Error de ANIMA raster')
        dst.rename(out)
