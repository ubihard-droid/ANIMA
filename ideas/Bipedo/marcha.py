"""Genera la marcha de prueba como escena editable de ANIMA."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[2]
steps=6
dt=0.75
stride=0.68
start=-steps*stride/2
duration=steps*dt
def fmt(x):
    if isinstance(x,dict):return '{'+','.join(k+'='+fmt(v) for k,v in x.items())+'}'
    if isinstance(x,list):return '['+','.join(map(fmt,x))+']'
    return json.dumps(round(x,6) if isinstance(x,float) else x)
def table(name,**props):
    lines.append('\n['+name+']')
    lines.extend(k+'='+fmt(v) for k,v in props.items() if v is not None)
def obj(name,kind,pos,mat=None,parent=None,**kw):
    table('objetos.'+name,tipo=kind,pos=pos,material=mat,padre=parent,**kw)
def box(name,parent,pos,size,mat):
    obj(name,'caja',pos,mat,parent,tamano=size)
def key(i,**kw):return dict(t=i*dt,**kw)
def walk(i):return start+stride*i
lines=['version=7','duracion='+fmt(duration),'fps=24']
table('camara',desde=[3.9,2.4,8.2],hacia=[-1.2,1.28,0],campo=20,
      claves=[key(steps,desplazamiento=[2.4,0,0],curva='lineal')])
table('entorno',fondo='color',color='#0B1220',ev=0.4)
table('mesa',color='#8EB4EC',borde=-2)
for name,color,metal,rough,light in [
 ('oro','#FFBB10',0.36,0.29,0),
 ('negro','#142338',0.52,0.33,0),('plata','#CDD9E5',0.65,0.25,0),
 ('visor','#071320',0.1,0.19,0),('led','#38E4FF',0,0.25,2)]:
    table('materiales.'+name,color=color,metal=metal,rugosidad=rough,emision=light)
for i in range(-6,7):
    box('marca'+str(i),None,[i*stride,0.002,0.75],[0.035,0.004,0.21],'plata')
box('linea',None,[0,0.002,-0.85],[14,0.004,0.038],'oro')
obj('avance','grupo',[start,0,0],claves=[key(steps,pos=[-start,0,0],curva='lineal')])
def hip(j):
    return [0,1.28 if j%2 else 1.19,0.034*(-1)**(j//2) if j%2 else 0]
obj('cadera','grupo',hip(0),parent='avance',claves=[key(j/2,pos=hip(j)) for j in range(1,2*steps+1)])
box('pelvis','cadera',[0,0,0],[0.33,0.21,0.55],'negro')
obj('torso','grupo',[0,0.12,0],parent='cadera',rot=[0,0,-6])
box('pecho','torso',[0,0.27,0],[0.45,0.53,0.65],'oro')
box('panel','torso',[0.225,0.29,0],[0.035,0.23,0.44],'negro')
box('estado','torso',[0.25,0.32,0],[0.02,0.04,0.27],'led')
obj('cuello','cilindro',[0,0.59,0],'plata','torso',radio=0.13,altura=0.16)
box('cabeza','torso',[0.055,0.86,0],[0.53,0.43,0.67],'oro')
box('cara','torso',[0.26,0.85,0],[0.18,0.29,0.69],'visor')
for s,side in [(1,'D'),(-1,'I')]:
    box('ojo'+side,'torso',[0.355,0.86,s*0.145],[0.025,0.133,0.072],'led')
    obj('oreja'+side,'cilindro',[0,0.86,s*0.35],'negro','torso',radio=0.13,altura=0.05,rot=[90,0,0])
    def ankle(i):return [walk(i),0.145,s*0.215]
    first=0 if s==1 else 1
    xs=[];ys=[]
    for i in range(first,steps,2):
        if i:xs.append(key(i,pos=ankle(i-0.5)));ys.append(key(i,pos=[0,0,0]))
        xs.append(key(i+1,pos=ankle(i+1.5)))
        ys.extend([key(i+0.5,pos=[0,0.178,0]),key(i+1,pos=[0,0,0])])
    obj('paso'+side,'grupo',ankle(first-0.5),claves=xs)
    obj('pie'+side,'grupo',[0,0,0],parent='paso'+side,claves=ys)
    box('suela'+side,'pie'+side,[0.066,-0.11,0],[0.46,0.07,0.26],'negro')
    box('bota'+side,'pie'+side,[0.066,-0.027,0],[0.43,0.105,0.24],'oro')
    obj('pierna'+side,'grupo',[0,0,s*0.215],parent='cadera',
        ik=dict(objetivo='pie'+side,brazo=0.59,antebrazo=0.59,polo=[1,0,0]))
    for part in ('brazo','antebrazo','punta'):
        joint=part+side
        obj(joint,'cilindro',[0,0,0],'negro','pierna'+side,tramo=part,radio=0.112,altura=0.235,rot=[90,0,0])
        obj('tapa'+joint,'cilindro',[0,s*0.122,0],'plata',joint,radio=0.062,altura=0.025)
        if part!='punta':
            obj('barra'+joint,'caja',[0.295,0,0],'oro' if part=='antebrazo' else 'plata','pierna'+side,
                tramo=part,tamano=[0.46,0.16,0.175])
    obj('hombro'+side,'grupo',[0,0.44,s*0.444],parent='torso',rot=[0,0,26*s],
        claves=[key(i,rot=[0,0,26*s*(-1)**i]) for i in range(1,steps+1)])
    obj('motor'+side,'esfera',[0,0,0],'negro','hombro'+side,radio=0.145)
    box('humero'+side,'hombro'+side,[0,-0.22,0],[0.155,0.39,0.162],'oro')
    obj('codo'+side,'esfera',[0,-0.427,0],'negro','hombro'+side,radio=0.104)
    obj('radio'+side,'caja',[0.077,-0.59,0],'plata','hombro'+side,tamano=[0.146,0.345,0.155],rot=[0,0,25])
    obj('mano'+side,'esfera',[0.17,-0.79,0],'negro','hombro'+side,radio=0.119)
scene='\n'.join(lines)+'\n'
if __name__=='__main__':
    print(len(scene),steps,duration,duration*24)
    with (root/'Bipedo.gt').open('x',encoding='utf8') as out:out.write(scene)
