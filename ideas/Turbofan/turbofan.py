import numpy as np, math,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path


def geometria(palas=20,torsion=.94):
 parts=[]
 # x axial, y vertical, z hacia la cámara. Canal de material, conjunto rotativo y zona.
 def mesh(v,m,g=0,z=0):
  a,b=np.gradient(v,axis=(0,1));n=np.cross(a,b);n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-10)
  w=np.concatenate((v,n,np.broadcast_to([m,g,z],v.shape)),axis=2)
  parts.append(np.stack([w[:-1,:-1],w[1:,:-1],w[1:,1:],w[:-1,:-1],w[1:,1:],w[:-1,1:]],2).reshape(-1,9).astype('f'))
 def polar(x,r,t):return np.stack(np.broadcast_arrays(x,r*np.cos(t),r*np.sin(t)),2)
 def ring(p,m,g=0,z=0,N=160):
  x,r=np.array(p).T
  mesh(polar(x[:,None],r[:,None],np.linspace(0,2*np.pi,N+1)[None,:]),m,g,z)
 def band(x,b,r,s,m,g=0,z=0,h=.022):
  k=min((b-x)*.15,h*.5)
  ring([(x,r-h),(x,r-k),(x+k,r),(b-k,s),(b,s-k),(b,s-h),(x,r-h)],m,g,z)
 def blades(x,r,R,w,num,g,m,z,fan=False):
  u=np.linspace(0,1,25 if fan else 8)[:,None]
  v=np.linspace(0,2*np.pi,35 if fan else 15)[None,:]
  l=-.5*np.cos(v);d=np.sin(v);rad=r+(R-r)*u
  chord=w*(.76+.26*u)
  xx=x+chord*(l+.068*d)+(.25*u**3-.145*u if fan else 0)
  offset=chord*(l*(.42+(torsion if fan else .94)*u)*(1 if g else -1)+.175*np.cos(l*np.pi)-.047*d)
  for i in range(num):mesh(polar(xx,rad,2*np.pi*i/num+offset/rad),m,g,z)
 # góndola y labio pulido
 # Detalles de fabricación
 def fasteners(x,r,rad,count,z,g=0):
  for t in np.arange(count)*2*np.pi/count:
   v=polar(np.array([x-.015,x-.008,x+.012])[:,None],np.array([rad*.69,rad,rad])[:,None],np.linspace(0,2*np.pi,9)[None,:])
   v[:,:,1]+=r*np.cos(t);v[:,:,2]+=r*np.sin(t);mesh(v,1,g,z)
 fasteners(-3.315,.464,.018,28,2,1)
 for j in range(7):
  x=-3.64+.055*j;band(x,x+.016,1.972,1.972,3,0,1,.016)
 for x,r in [(-2.18,1.215),(-1.55,1.298),(-.45,1.319),(.59,1.3),(1.49,1.24),(2.79,1.126)]:
  band(x,x+.066,r+.053,r+.053,3,0,4,.065)
  fasteners(x,r+.029,.018,36,4)
 for x in [-2.65,-1.9,1.76,2.97]:
  band(x,x+.104,.148,.148,1,1,5,.04)
 for x in [-1.62,-.23,.0,1.12,1.47]:
  band(x,x+.064,.24,.24,1,2,6,.036)
 ring([(-3.68,1.973),(-3.94,1.977),(-4.06,2.02),(-4.105,2.10),(-4.07,2.18),(-3.97,2.23),(-3.72,2.277)],1,0,1)
 ring([(-3.72,2.277),(-3.38,2.31),(-2.8,2.317),(-2,2.29),(-1.0,2.22),(.15,2.08),(.43,2.02),(.45,1.99),(.39,1.96),(-1,1.99),(-3.68,1.973)],2,0,1)
 for x,r in [(-3.7,2.28),(-3.29,2.316),(-2.45,2.314),(-1.96,2.294),(-.99,2.225),(.16,2.084)]:band(x,x+.025,r,r,3,0,1)
 band(-3.27,-3.21,2.32,2.32,4,0,1)
 ring([(-3.93,.001),(-3.85,.13),(-3.72,.27),(-3.49,.411),(-3.26,.48),(-2.7,.54),(-2.5,.52)],3,1,2)
 for j in range(3):band(-3.45+j*.05,-3.42+j*.05,.438+j*.013,.445+j*.013,1,1,2)
 blades(-3.04,.47,1.96,.59,palas,1,1,2,True)
 blades(-2.18,1.21,1.971,.38,22,0,5,3)
 # carenado del núcleo
 ring([(-2.6,1.06),(-2.52,1.12),(-2.22,1.212),(-1.63,1.29),(-.5,1.32),(.65,1.30),(1.6,1.228),(2.9,1.11),(3.22,1.06),(3.24,1.035)],5,0,4)
 for x,r in [(-2.2,1.22),(-1.51,1.30),(-.48,1.33),(.57,1.316),(1.48,1.25),(2.82,1.13)]:band(x,x+.05,r,r,1,0,4)
 ring([(-2.6,1.06),(-2.34,1.052),(-.06,1.012),(.22,1.13),(.94,1.12),(1.21,.99),(3.24,1.035)],1,0,4)
 # trenes
 band(-3,3.16,.115,.115,6,1,5,.114)
 band(-1.68,1.61,.205,.205,7,2,6,.06)
 for j in range(10):
  x=-2.5+j*.251;r=.52+j*.033;R=1.045-j*.004;g=1 if j<3 else 2
  band(x-.10,x+.151,r,r+.033,5,g,7,.103)
  band(x-.07,x+.064,r+.035,r+.044,1,g,7)
  ring([(x-.06,.115 if g==1 else .2),(x-.04,r),(x+.05,r),(x+.06,.115 if g==1 else .2)],3,g,7,48)
  blades(x,r+.021,R,.126,23+j,g,1,7)
  blades(x+.133,r+.045,R,.089,29+j,0,5,7)
 for j in range(6):
  x=1.29+j*.295;r=.761-.074*j;g=2 if j<2 else 1
  band(x-.118,x+.177,r+.02,r-.054,3,g,9,.11)
  ring([(x-.06,.2 if g==2 else .115),(x-.045,r),(x+.055,r),(x+.08,.2 if g==2 else .115)],5,g,9,48)
  blades(x,r-.01,.979+j*.008,.169,25,g,8,9)
  blades(x-.148,r+.042,.977+j*.008,.105,29,0,1,9)
 ring([(2.92,.364),(3.18,.31),(3.56,.22),(4.21,.005)],1,0,10)
 ring([(.008,.84),(.18,.64),(.91,.628),(1.18,.786)],5,0,8)
 for x in [.21,.33,.48,.66,.84,.96]:
  band(x,x+.042,.658,.654,8,0,8)
  band(x,x+.042,1.143,1.143,8,0,8)
 for t in np.linspace(0,2*np.pi,24,endpoint=False):
  for a,b,r,m in [(.04,.19,.072,1),(.16,.23,.047,4)]:
   v=polar(np.array([a,b])[:,None],r,np.linspace(0,2*np.pi,13)[None,:]);v[:,:,1]+=.891*np.cos(t);v[:,:,2]+=.891*np.sin(t);mesh(v,m,0,8)
 # Secciones sólidas visibles del carenado y del conducto anular
 def section(xs,ys,top,zone):
  for sign in [-1,1]:
   v=np.zeros((len(xs),2,3));v[:,:,0]=np.array(xs)[:,None]
   v[:,:,1]=sign*np.array([ys,top]).T;mesh(v,9,0,zone)
 section([-4.095,-4.02,-3.94,-3.72,-3.38,-2.8,-2,-1,.15,.43],[2.1,2.01,1.98,1.973,1.973,1.973,1.98,1.99,1.969,1.99],[2.13,2.20,2.24,2.277,2.31,2.317,2.29,2.22,2.08,2.02],1)
 section([-2.59,-2.22,-1.63,-.06,.22,.94,1.21,1.6,2.9,3.22],[1.06,1.052,1.043,1.012,1.13,1.12,.99,1,1.03,1.035],[1.07,1.212,1.29,1.31,1.305,1.28,1.26,1.228,1.11,1.06],4)
 section([.018,.18,.91,1.18],[.78,.59,.578,.735],[.83,.64,.628,.786],8)
 return np.concatenate(parts)
titles=['TURBOFÁN','El fan','Dos caminos','Flujo exterior','Derivación','10 a 1','El núcleo','Rotor y estator','Compresión','Combustión','Aire de protección','Las turbinas','Dos ejes concéntricos','Alta presión','Baja presión','La tobera','El empuje','Más aire, menos aceleración','TURBOFÁN','TURBOFÁN','Aire exterior','El núcleo','La transmisión','El empuje','Dos ejes']
notes=['¿De dónde sale el empuje?','El ventilador frontal','El aire se divide detrás del fan','El aire rodea el núcleo','Caudal exterior / caudal del núcleo','10 kg por el conducto exterior     /     1 kg por el núcleo','El aire entra al compresor','Azul   ·   Rotor en movimiento         Dorado   ·   Estator fijo','El paso se estrecha y la presión aumenta','El combustible pulverizado arde de forma continua','Una capa de aire protege las paredes','Los gases se expanden y entregan energía','Azul   ·   Eje interior         Dorado   ·   Eje hueco','Turbina de alta   →   Compresor de alta','Turbina de baja   →   Fan','Los gases del núcleo salen hacia atrás','El flujo exterior aporta la mayor parte','A igual empuje en crucero','Alta derivación   /   Dos ejes','¿Qué empuja al avión?','El aire rodea el núcleo','Compresión y combustión','La turbina mueve el fan','La mayor parte viene del flujo exterior','Mirá el episodio completo']
# x,y,ancho,ángulo inicial y final
shots=[
(0,0,11.7,1.04, .32),(-3,0,9.9,1.55,.87),(-.48,0,11.9,.33,.05),(0,0,12,.04,-.08),(-.2,0,11.9,-.09,.11),(0,0,12,0,0),(-1.46,.62,5.1,.18,.02),(-1.36,.79,1.95,.36,-.26),(-1.14,.64,4.2,-.05,.07),(.64,.87,2.12,.11,-.1),(.62,.89,1.88,-.03,.02),(2,.61,3.8,-.13,.09),(0,0,10.6,.27,.03),(.12,0,6.85,.05,-.11),(-.1,0,10.9,-.18,.18),(2.91,0,6.8,-.11,-.37),(0,0,12.2,-.15,.04),(0,0,12.4,.06,.22),(-1,0,11.4,.42,1.19),(-3,0,6.9,1.54,1.14),(0,0,9.6,.18,.0),(.1,.68,5.6,.05,.0),(-.13,0,8.6,.27,.05),(0,0,9.9,.11,-.05),(0,0,8.7,.21,.42)]
def setup(w,h):
 global W,H
 W,H=w,h
def label(i,sub='',credito=False):
 short=W<H
 scale=W/(1080 if short else 1920)
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 def rect(b,c,r=0):d.rounded_rectangle(tuple(int(v*scale) for v in b),radius=r*scale,fill=c)

 def txt(x,y,t,s,c='#F8FAFC',font='segoeuib',anchor='lm'):
  f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',max(1,round(s*scale)))
  d.text((x*scale,y*scale),t,font=f,fill=c,anchor=anchor)
 gold='#FACC15';blue='#38BDF8'
 if credito and not short:
  rect((73,65,1170,206),(7,17,31,226),18)
  txt(111,107,'THE MECHANIC     /     CÓDIGO ABIERTO',27,blue,'bahnschrift')
  txt(111,162,'Animación renderizada con ANIMA',54)
  rect((288,853,1632,1030),(7,17,31,242),26)
  txt(960,906,'NUESTRO MOTOR DE RENDERIZADO',32,gold,'bahnschrift','mm')
  txt(960,974,'https://github.com/ubihard-droid/ANIMA',53,'white','segoeuib','mm')
  return im.tobytes()
 if short and i==24:
  txt(78,1635,'Renderizado con ANIMA',33,gold)
  txt(78,1686,'https://github.com/ubihard-droid/ANIMA',35,'white')
 if short:
  rect((43,1335,965,1566),(7,17,31,235),28)
 else:
  def width(t,n):return ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n).getlength(t)
  rect((68,36,max(518,124+width(titles[i],61)),203),(6,16,29,208),12)
  rect((68,951,132+width(notes[i],35),1035),(6,16,29,222),12)
  rect((68,966,74,1020),'#38BDF8')
  rect((1530,52,1830,55),(98,137,159,167))
  rect((1530,52,1530+300*(i+1)/19,56),'#FACC15')
 x=78 if short else 94;y=222 if short else 72
 txt(x,y,'THE MECHANIC     /     PROPULSIÓN',30 if short else 24,blue,'bahnschrift')
 txt(x,y+86 if short else y+67,titles[i],88 if short else 61)
 rect((x,y+153 if short else y+115,x+91,y+160 if short else y+119),gold)
 if not short:
  txt(1830,y+13,'ESQUEMA  3D     /     SIN ESCALA',22,'#A9BED3','bahnschrift','rm')
  txt(x,993,notes[i],35,gold if i in (5,13) else blue if i==14 else 'white')
  txt(1828,993,'%02d   /   19'%(i+1),26,gold,'bahnschrift','rm')
 else:
  txt(x,428,'ESQUEMA  3D    /    SIN ESCALA',25,'#A9BED3','bahnschrift')
  import textwrap
  for j,t in enumerate(textwrap.wrap(sub,28)):
   txt(499,1388+j*61,t,48,'white','segoeuib','mm')
 return im.tobytes()
def frame(i,t,u,fade=1):
 x,y,s,a,b=shots[i];h=u*u*(3-2*u); angle=a+(b-a)*h
 if i in (6,7,8,11):x+=.55*(h-.5)
 if i==1:x+=.88*h
 cut=3 if i in (1,18,19) else max(0,3.25-6.6*u) if i==0 else 0
 if i==0:x=-2.38*(1-h)
 if i==18:x-=1.65*h
 if i==15:x+=.59*h
 if i==3:x=-1.15+2.3*h;s=10.5
 if i==4:x=-1.52+.68*h;s=9.84
 if i==8:x=-1.87+1.45*h;s=3.12
 if i==12:s=4.32+h*7.3
 if i==14:x=1.14-1.45*h;s=7.8+3.5*h
 if i==17:s=11.64+2.35*h
 if i==9:s=2.46-.87*h
 if i==11:s=3.67-.54*h

 return [x,y,s*(1-.065*h),angle,t,cut,int(i in (0,1,18,19)),fade,i]
