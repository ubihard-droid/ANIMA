"""Verifica las poses GLSL y reconstruye el centro de presion del modelo."""
import sys, tempfile, subprocess, struct, math
from pathlib import Path
from terreno import root, plan, DEFAULT, N, LAST, FPS, cx, stride, build
sys.path.insert(0,str(root))
from escena import compile_scene,load

def sample(path):
    names=list(load(path)['objetos'])
    src,_=compile_scene(path)
    body=src.split('void objects(){')[1].split('}')[0]
    body='\n'.join(line for line in body.splitlines() if not line.strip().startswith('primitive('))
    shader='#version 330 compatibility\n'+src[src.index('struct Frame'):src.index('void candidate')]
    shader+='void main(){float tm=floor(gl_FragCoord.x)/'+str(float(FPS*4))+';\n'+body
    targets=['cadera','suelaD','suelaI','puntaD','puntaI','pieD','pieI','antebrazoD','antebrazoI','piernaD','piernaI']
    for row,name in enumerate(targets):
        shader+=f'if(int(gl_FragCoord.y)=={row}) gl_FragColor=vec4(n{names.index(name)}.p,1.);\n'
    shader+='}'
    w=LAST*4+1
    count=w*len(targets)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'medicion.frag'
        p.write_text(shader,encoding='utf8')
        buf=subprocess.check_output([root/'ANIMA-GPU.exe',p,str(w),str(len(targets)),'1','24','0','-','-','-','linearOut','1'],cwd=root)
    vals=struct.unpack('<'+str(count*3)+'f',buf)
    return {n:[tuple(vals[c*count+i*w+j] for c in (2,0,1)) for j in range(w)] for i,n in enumerate(targets)}

def verify(path,h):
    poses=sample(path)
    _,ref,ground=plan(h)
    stats={}
    def measure(key,val,j):
        assert math.isfinite(val)
        if key not in stats or val>stats[key][0]:stats[key]=(val,j)
    for q,hip in enumerate(poses['cadera']):
        j=q/4
        k=min(int(j/N),len(h)-3)
        for i,s in enumerate('DI'):
            x,y,z=poses['suela'+s][q]
            top=max(v for m,v in enumerate(h) if abs(cx(m)+0.066-x)<stride/2+0.23-1e-6)
            measure('penetracion',top+0.035-y,j)
            if i!=k%2 or j<=k*N+2 or j>=(k+1)*N-2:
                m=k+1 if i!=k%2 else (k if j<=k*N+2 else k+2)
                measure('apoyo',math.dist((x,y,z),(cx(m)+0.066,h[m]+0.035,0.215*(-1)**i)),j)
            a,t,p,r=[poses[n+s][q] for n in ('pierna','punta','pie','antebrazo')]
            measure('tobillo',math.dist(t,p),j)
            measure('rodilla',(a[0]+t[0])/2-r[0],j)
        if q%4==0 and 0<j<LAST:
            acc=[(a-2*b+c)*FPS**2 for a,b,c in zip(poses['cadera'][q-4],hip,poses['cadera'][q+4])]
            assert 9.81+acc[1]>0
            pressure=[hip[d]-(hip[1]+0.24-ground[int(j)])*acc[d]/(9.81+acc[1]) for d in (0,2)]
            measure('error_zmp',math.dist(pressure,ref[int(j)]),j)
    print(path.name,stats)
    return all(v<(.005 if k=='error_zmp' else .0001) for k,(v,j) in stats.items())


if __name__=='__main__':
    if len(sys.argv)>1:
        path=Path(sys.argv[1]).resolve()
        objects=load(path)['objetos']
        heights=[round(objects['piso'+str(i)]['tamano'][1]-0.04,6) for i in range(len(DEFAULT))]
        sys.exit(0 if verify(path,heights) else 1)
    ok=verify(root/'Terreno.gt',DEFAULT)
    with tempfile.TemporaryDirectory() as temp:
        for i,h in enumerate([[0]*8,[0,0.04,0.11,0.08,0.18,0.1,0.05,0]]):
            path=Path(temp)/f'perfil{i}.gt'
            path.write_text(build(h),encoding='utf8')
            ok=verify(path,h) and ok
    sys.exit(0 if ok else 1)
