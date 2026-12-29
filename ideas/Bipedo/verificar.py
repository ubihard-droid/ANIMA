"""Mide la pose de cada cuadro de Bipedo.gt en el shader real."""
import sys, tempfile, subprocess
from pathlib import Path
from marcha import root,steps,dt,stride,start
sys.path.insert(0,str(root))
from escena import compile_scene,load
path=root/'Bipedo.gt'
data=load(path)
names=list(data['objetos'])
src,meta=compile_scene(path)
fps=meta['fps']
frames=round(meta['duration']*fps)
code=src[src.index('struct Frame'):src.index('void candidate')]
body=src.split('void objects(){')[1].split('}')[0]
body='\n'.join(line for line in body.splitlines() if not line.strip().startswith('primitive('))
shader='#version 330 compatibility\n'+code+"""
void main(){
    float tm=floor(gl_FragCoord.x)/FPS;
    int stepID=int(tm/DT);
    bool contact=true,reach=true,knees=true;
""".replace('FPS',str(float(fps))).replace('DT',str(dt))+body
for i,side in enumerate('DI'):
    leg,foot,sole=['n'+str(names.index(name+side)) for name in ['pierna','pie','suela']]
    shader+=f"""
    {{
        vec3 a={leg}.p, k={leg}_antebrazo.p, t={leg}_punta.p;
        vec3 axis=normalize(t-a);
        vec3 bend=(k-a)-axis*dot(k-a,axis);
        knees=knees && bend.x>0.0;
        reach=reach && distance(t,{foot}.p)<0.0001;
        contact=contact && {sole}.p.y>=0.035-0.0001;
        if(stepID%2!={i}){{
            float x={start}+(float(stepID)+0.5)*{stride};
            contact=contact && distance({sole}.p,vec3(x+0.066,0.035,{0.215 if i==0 else -0.215}))<0.0001;
        }}
    }}
    """
shader+='gl_FragColor=vec4(float(contact),float(reach),float(knees),1.);}'
with tempfile.TemporaryDirectory() as folder:
    p=Path(folder)/'marcha.frag'
    p.write_text(shader,encoding='utf8')
    raw=subprocess.check_output([root/'ANIMA-GPU.exe',p,str(frames),'1','1',str(fps),'0','-','-','-'],cwd=root)
    assert len(raw)==frames*3
    for channel,label in enumerate(['apoyo','alcance','rodillas']):
        bad=[i for i,val in enumerate(raw[channel::3]) if val!=255]
        print(label,frames-len(bad),'/',frames,'fallos',bad)
    assert all(v==255 for v in raw)
