"""Marcha sobre plataformas horizontales. Longitudes en metros, tiempo en segundos."""
import argparse, tomllib, math
from pathlib import Path
from marcha import root, scene, fmt, steps, dt, stride, walk
FPS=24
N=round(dt*FPS)
LAST=steps*N
DEFAULT=[0,0,0.12,0.24,0.36,0.24,0.12,0]
def smooth(u):
    u=min(1,max(0,u))
    return u*u*(3-2*u)
def cx(i):return walk(i-0.5)
def support(i):return [cx(i)+0.035,0.215*(-1)**i]
def mix(a,b,u):return a+(b-a)*u

def plan(h):
    if len(h)!=steps+2 or any(not 0<=v<=0.7 for v in h):
        raise ValueError('Se necesitan ocho alturas entre 0 y 0.7 m')
    # Transferencia de carga durante cuatro cuadros con ambos pies en el piso.
    ref=[];ground=[];y=[]
    for j in range(LAST+1):
        k=min(steps,round(j/N))
        u=smooth((j-k*N+2)/4)
        ref.append([mix(a,b,u) for a,b in zip(support(k),support(k+1))])
        ground.append(mix(h[k],h[k+1],u))
        # Cambio de altura gradual antes y despues de cada apoyo.
        mid=min(steps,int(j/N+0.5))
        v=smooth(j/N-mid+0.5)
        y.append(1.075+mix(h[mid],h[mid+1],v)+0.047*math.sin(math.pi*j/N)**2)
    # Pendulo invertido de altura variable. Resolver el sistema tridiagonal
    # p = c - (c_y - suelo) * c'' / (g + c_y'') en X y Z con anticipacion.
    factors=[]
    for j in range(LAST+1):
        ay=(y[j+1]-2*y[j]+y[j-1])*FPS**2 if 0<j<LAST else 0
        if 9.81+ay<=0:raise ValueError('El perfil pierde contacto vertical')
        factors.append((y[j]+0.24-ground[j])*FPS**2/(9.81+ay))
    factors[0]=factors[-1]=0.0 # Entrada y salida en doble apoyo
    ratios=[];sol=[]
    for j,f in enumerate(factors):
        denom=1+f*((j>0)+(j<LAST))-(f*ratios[-1] if j else 0)
        ratios.append(f/denom)
        sol.append([(ref[j][a]+(f*sol[-1][a] if j else 0))/denom for a in range(2)])
    for j in reversed(range(LAST)):
        for a in range(2):sol[j][a]+=ratios[j]*sol[j+1][a]
    return [[x,y[j],z] for j,(x,z) in enumerate(sol)],ref,ground

def key(j,p,linear=False):
    d=dict(t=j/FPS,pos=p)
    if linear:d['curva']='lineal'
    return d

def build(h):
    hip,ref,ground=plan(h)
    data=tomllib.loads(scene)
    o=data['objetos']
    for name in list(o):
        if name.startswith('marca') or name in ('linea','avance'):del o[name]
    data['camara'].update(campo=22,hacia=[-1.2,1.46,0])
    data['materiales']['piso']=dict(color='#405775',metal=0.24,rugosidad=0.56)
    for i,height in enumerate(h):
        x=cx(i)+0.066
        o['piso'+str(i)]=dict(tipo='caja',pos=[x,(height-0.04)/2,0],
            tamano=[stride,height+0.04,1.68],material='piso')
        o['borde'+str(i)]=dict(tipo='caja',pos=[x,height-0.024,0.846],
            tamano=[stride-0.045,0.025,0.012],material='oro')
    data.pop('mesa')
    # Sumar tramos de trayectoria sin exceder 16 claves por grupo.
    parent=None
    for j in range(0,LAST,15):
        base=hip[j]
        keys=[key(j,[0,0,0])] if j else []
        for t in range(j+1,min(LAST,j+15)+1):
            keys.append(key(t,[v-b for v,b in zip(hip[t],base)],True))
        name='balance'+str(j)
        o[name]=dict(tipo='grupo',pos=[0,0,0],claves=keys)
        if parent:o[name]['padre']=parent
        parent=name
    o['cadera']=dict(tipo='grupo',pos=hip[0],padre=parent)
    for first,side in enumerate('DI'):
        z=0.215*(-1)**first
        xs=[];ys=[]
        for i in range(first,steps,2):
            a=i*N+2;b=(i+1)*N-2
            top=max(h[i:i+3])+0.12
            xs.extend([key(a+2,[cx(i),0,z]),key(b-2,[cx(i+2),0,z])])
            ys.extend([key(a,[0,h[i]+0.145,0]),key(a+4,[0,top+0.145,0]),
                       key(b-4,[0,top+0.145,0]),key(b,[0,h[i+2]+0.145,0])])
        o['paso'+side].update(pos=[cx(first),0,z],claves=xs)
        o['pie'+side].update(pos=[0,h[first]+0.145,0],claves=ys)
    # Orden por dependencias para mantener identificadores reproducibles.
    ordered={}
    def add(n):
        if n in ordered:return
        if 'padre' in o[n]:add(o[n]['padre'])
        if 'ik' in o[n]:add(o[n]['ik']['objetivo'])
        ordered[n]=o[n]
    for n in o:add(n)
    out=[]
    def emit(title,props):
        if title:out.append('\n['+title+']')
        out.extend(k+'='+fmt(v) for k,v in props.items())
    emit('',{k:data[k] for k in ['version','duracion','fps']})
    for k in ('camara','entorno'):emit(k,data[k])
    for k,v in data['materiales'].items():emit('materiales.'+k,v)
    for k,v in ordered.items():emit('objetos.'+k,v)
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('destino',type=Path)
    parser.add_argument('--alturas',type=float,nargs=8,default=DEFAULT)
    args=parser.parse_args()
    text=build(args.alturas)
    with args.destino.open('x',encoding='utf8') as f:f.write(text)
