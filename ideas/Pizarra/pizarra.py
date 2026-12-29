"""Pizarra animada de cuatro pasos, con unidades y tiempos independientes."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
V=np.array([[-1,-1,0,0,0,1,0,0,0],[3,-1,0,0,0,1,0,0,0],[-1,3,0,0,0,1,0,0,0]],dtype='<f4')
def validate(c,dur):
 if set(c)!={'escena','titulo','etiqueta','pasos','fraccion'}:raise ValueError('Revisá las claves de la pizarra')
 if type(c['fraccion']) not in (float,int) or not 0<=c['fraccion']<=1:raise ValueError('Fracción inválida')
 if not all(isinstance(c[k],str) and 0<len(c[k])<=75 for k in ('titulo','etiqueta')):raise ValueError('Título o etiqueta inválidos')
 if not isinstance(c['pasos'],list) or len(c['pasos'])!=4:raise ValueError('Se necesitan cuatro filas')
 prev=-1
 for row in c['pasos']:
  if not isinstance(row,list) or len(row)!=3 or type(row[0]) not in (float,int) or not prev<row[0]<dur or row[0]<0 or not all(isinstance(v,str) and len(v)<=72 for v in row[1:]):raise ValueError('Paso inválido')
  prev=row[0]
def layer(w,h,c):
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
 def txt(x,y,t,n,color,mx,font='segoeuib'):
  def ft(sz):return ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',max(1,round(sz*w/1920)))
  f=ft(n);f=ft(n*min(1,mx*w/1920/max(1,f.getlength(t))))
  d.text((x*w/1920,y*h/1080),t,font=f,anchor='lm',fill=color)
 txt(130,81,c['etiqueta'],31,'#38BDF8',1650,'bahnschrift')
 txt(130,183,c['titulo'],72,'#F8FAFC',1650)
 for j,(_,name,eq) in enumerate(c['pasos']):
  y=1080*(.347+j*.154)
  txt(141,y,str(j+1).zfill(2),34,'#38BDF8',77,'bahnschrift')
  txt(244,y,name,42,'#C6DAE9',490)
  txt(785,y,eq,60,'#FACC15' if j==3 else '#F8FAFC',990)
 return im.tobytes()
