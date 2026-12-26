"""ANIMA / prueba de acabado Cycles para naturaleza/mar. Blender 5.3 -b -P este_archivo -- salida.png segundos ancho muestras"""
import bpy,sys,math,os,time
from math import sin,cos,pi,atan
from mathutils import Vector
from pathlib import Path
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
if out.exists(): raise FileExistsError(out)
t=float(args[1]); width=int(args[2]); start=time.perf_counter()
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(args[3]);s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.render.resolution_x=width;s.render.resolution_y=width*9//16;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=str(out)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def node(mat,kind):
 return mat.node_tree.nodes.new('ShaderNode'+kind)
def link(mat,a,b):mat.node_tree.links.new(a,b)
def material(name,col,rough=.4,m=0,bump=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=m
 if bump:
  n=node(a,'TexNoise');n.inputs['Scale'].default_value=38;n.inputs['Detail'].default_value=4
  link(a,node(a,'TexCoord').outputs['Object'],n.inputs['Vector'])
  b=node(a,'Bump');b.inputs['Strength'].default_value=.36;b.inputs['Distance'].default_value=bump
  link(a,n.outputs[0],b.inputs['Height']);link(a,b.outputs[0],p.inputs['Normal'])
 return a,p
paint,p=material('Esmalte bermellón',(.54,.048,.012),.32,.13,.004)
p.inputs['Coat Weight'].default_value=.33
tc=node(paint,'TexCoord').outputs['Object']
def texture(name):
 tex=node(paint,'TexImage');tex.image=bpy.data.images.load(str(root/'mapas'/('rusty_metal_04_'+name+'_1k.jpg')))
 if name!='diff':tex.image.colorspace_settings.name='Non-Color'
 tex.projection='BOX';tex.projection_blend=.18
 scale=node(paint,'VectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.24
 link(paint,tc,scale.inputs[0]);link(paint,scale.outputs[0],tex.inputs[0]);return tex.outputs[0]
mask=node(paint,'TexNoise');mask.inputs['Scale'].default_value=2.7;mask.inputs['Detail'].default_value=7
link(paint,tc,mask.inputs[0]);ramp=node(paint,'ValToRGB')
ramp.color_ramp.elements[0].position=.556;ramp.color_ramp.elements[1].position=.72
link(paint,mask.outputs[0],ramp.inputs[0])
for name,key in [('diff','Base Color'),('rough','Roughness'),('metal','Metallic')]:
 mix=node(paint,'MixRGB');value=p.inputs[key].default_value
 mix.inputs[1].default_value=value if name=='diff' else (value,value,value,1)
 link(paint,ramp.outputs[0],mix.inputs[0]);link(paint,texture(name),mix.inputs[2]);link(paint,mix.outputs[0],p.inputs[key])
ivory=material('Esmalte marfil',(.72,.71,.61),.35,.07,.001)[0]
steel=material('Acero satinado',(.48,.51,.54),.26,.85,.001)[0]
black=material('Caucho',(.009,.012,.015),.59,0,.006)[0]
navy=material('Antiincrustante',(.012,.031,.041),.46,.18,.003)[0]
glass,p=material('Vidrio ahumado',(.026,.093,.13),.082,.22);p.inputs['Transmission Weight'].default_value=.51;p.inputs['IOR'].default_value=1.51
amber,p=material('Lámparas',(.95,.3,.02));p.inputs['Emission Color'].default_value=(1,.21,.035,1);p.inputs['Emission Strength'].default_value=8
def add(ob,mat,bevel=0):
 ob.data.materials.append(mat)
 if bevel:
  b=ob.modifiers.new('Bordes','BEVEL');b.width=bevel;b.segments=3
 return ob
def mesh(name,verts,faces,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);return add(ob,mat)
def block(pos,dims,mat,b=.025):
 v=[(x*dims[0]/2,y*dims[1]/2,z*dims[2]/2) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
 ob=mesh(mat.name,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2)],mat)
 ob.location=pos
 if b:
  mod=ob.modifiers.new('Cantos','BEVEL');mod.width=b;mod.segments=3
 return ob
def rod(a,b,r=.025,mat=steel):
 v=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=v.length,location=(Vector(a)+Vector(b))/2)
 ob=bpy.context.object;ob.rotation_euler=v.to_track_quat('Z','Y').to_euler();return add(ob,mat)
def ring(pos,r,sr,mat,angle=pi/2):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=sr,major_segments=36,minor_segments=12,location=pos,rotation=(angle,0,0));return add(bpy.context.object,mat)
def w(x):
 a=min(1,max(0,(x-3)/7));return 2.98*(1-a*a*(3-2*a))-.36*max(0,(-6-x)/3.6)
def deck(x):return 2.08+1.02*max(0,(x-3)/7)**1.65
xs=np.linspace(-9.6,9.96,79)
levels=[(-2.6,.51),(-1,.87),(.17,.98),(.18,.98),(-.67,1),(-.61,1),(-.24,1),(-.06,1),(0,1)]
verts=[];faces=[];idx=[]
for x in xs:
 for k,(h,coef) in enumerate(levels):
  for side in (-1,1):
   z=h if k<4 else deck(x)+h
   verts.append((x-max(0,x-5)*max(0,deck(x)-z)*.089,side*w(x)*coef,z))
n=len(levels)*2
for i in range(len(xs)-1):
 for k in range(len(levels)-1):
  j=i*n+k*2
  faces.extend([(j,j+n,j+n+2,j+2),(j+1,j+3,j+n+3,j+n+1)])
  idx.extend([1 if k in (0,1,2,6) else 2 if k==4 else 0]*2)
 j=i*n+n-2;faces.append((j,j+n,j+n+1,j+1));idx.append(1)
faces.append(tuple(range(0,n,2))+tuple(reversed(range(1,n,2))));idx.append(0)
hull=mesh('Casco',verts,faces,paint);hull.data.materials.append(navy);hull.data.materials.append(ivory)
for poly,mi in zip(hull.data.polygons,idx):poly.material_index=mi
block((-.54,0,2.84),(6.5,4.65,1.61),ivory,.085)
block((-.28,0,3.67),(7.1,5.18,.18),navy)
block((.55,0,4.15),(4.9,4.13,.88),ivory,.055)
block((.55,0,4.95),(4.97,4.24,1.04),glass)
block((.55,0,5.54),(5.62,4.8,.23),ivory,.065)
block((.55,0,5.69),(5.42,4.58,.08),navy)
for side in (-1,1):
 for x in np.linspace(-1.91,3.01,8):block((x,side*2.123,4.95),(.065,.09,1.02),ivory,.01)
 for x in np.linspace(-3,2.03,6):
  block((x,side*2.345,2.99),(.68,.1,.64),steel,.047)
  block((x,side*2.403,2.99),(.56,.056,.51),glass,.026)
  block((x,side*2.445,3.34),(.79,.17,.052),navy)
 for x in np.linspace(-3.6,2.55,6):rod((x,side*2.54,2.08),(x,side*2.54,3.61),.04,ivory)
 for x in (-8,-5.2,-2.4,.4,3.2):
  ring((x,side*3.02,1.17),.395,.139,black)
  ring((x,side*3.146,1.17),.422,.012,navy)
  rod((x-.2,side*2.9,2.24),(x,side*3.14,1.55),.034,black)
  rod((x+.16,side*2.9,2.21),(x,side*3.14,1.55),.029,black)
 prev=None
 for x in np.linspace(-9.48,9.47,21):
  a=Vector((x,side*(w(x)-.04),deck(x)));rod(a,a+Vector((0,0,.84)),.029,ivory)
  if prev is not None:
   for h in (.39,.84):rod(prev+Vector((0,0,h)),a+Vector((0,0,h)),.024,steel)
  prev=a
for y in np.linspace(-2.08,2.08,7):block((3.046,y,4.95),(.09,.065,1.04),ivory)
for y in (-1.44,-.72,0,.72,1.44):rod((3.107,y-.23,4.57),(3.127,y+.16,5.24),.016,black)
for y in (-1.18,1.18):
 block((-6.5,y,2.53),(3.2,1.58,.92),navy,.095)
 block((-6.5,y,3.02),(3.34,1.62,.085),paint)
 block((-2.79,y,4.69),(1.08,1.05,2.27),paint,.12)
 block((-2.79,y,5.81),(1.11,1.07,.48),black,.08)
 for i in range(7):block((-2.79,y+math.copysign(.535,y),4.56+i*.107),(.77,.054,.04),navy)
for y in (-1.81,1.81):
 rod((-.93,y,5.74),(-.93,y,8.13),.023)
 rod((.12,0,8.79),(-2.55,y,5.74),.012,black)
 ring((-.92,y*1.18,4.045),.264,.066,paint)
block((.18,0,7.37),(.17,.17,3.38),ivory)
for h in (7.1,8.21):
 rod((.18,-1.36,h),(.18,1.36,h),.055,ivory)
 for side in (-1,1):
  rod((.18,side*1.3,h),(.18,0,h-.52),.024,steel)
  rod((.18,side*1.3,h),(.18,side*1.3,h+.14),.076,amber)
rod((.18,0,8.9),(.18,0,10.42),.027,steel)
rod((.18,0,10.3),(.18,0,10.45),.08,amber)
rod((1.76,0,5.71),(1.76,0,6.55),.13,ivory)
block((1.76,0,6.56),(.2,1.97,.16),ivory)
def swell(x,y):
 a=.29*x-.18*y-1.83*t;b=-.16*x-.48*y-2.23*t+1.4;c=.75*x-.39*y-2.88*t
 return .83*np.sin(a)+.48*np.sin(b)+.21*np.sin(c)-.14*np.cos(2*a)-.083*np.cos(2*b)
X=2.3*(t-4);h1,h2=swell(X+6,0),swell(X-6,0)
objects=list(s.objects);boat=bpy.data.objects.new("ANIMA",None);s.collection.objects.link(boat)
for ob in objects:ob.parent=boat
boat.location=(X,0,.34*swell(X,0)+.33*(h1+h2))
boat.rotation_euler=(-atan((swell(X,-2)-swell(X,2))*.115),-atan((h1-h2)/12),0)
# Micro-ondas y bandas de espuma, con el mismo oleaje largo del shader.
water,p=material('Mar',(.004,.072,.088),.098)
p.inputs['IOR'].default_value=1.333
p.inputs['Transmission Weight'].default_value=.19
tex=node(water,'TexCoord').outputs['Object']
def noise(scale):
 n=node(water,'TexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.61
 link(water,tex,n.inputs[0]);return n.outputs[0]
b=node(water,'Bump');b.inputs['Strength'].default_value=.47;b.inputs['Distance'].default_value=.074
link(water,noise(3.68),b.inputs['Height']);link(water,b.outputs[0],p.inputs['Normal'])
attr=node(water,'Attribute');attr.attribute_name='wake'
a=node(water,'Math');a.operation='ADD';link(water,attr.outputs['Fac'],a.inputs[0]);link(water,noise(6.8),a.inputs[1])
r=node(water,'ValToRGB');r.color_ramp.elements[0].position=.83;r.color_ramp.elements[1].position=.997
link(water,a.outputs[0],r.inputs[0])
for name,base,top in [('Base Color',(.003,.052,.054,1),(.68,.83,.81,1)),('Roughness',(.076,)*3+(1,),(.52,)*3+(1,))]:
 m=node(water,'MixRGB');m.inputs[1].default_value=base;m.inputs[2].default_value=top
 link(water,r.outputs[0],m.inputs[0]);link(water,m.outputs[0],p.inputs[name])
u=np.concatenate([np.linspace(-360,-130,97,endpoint=False),np.linspace(-130,-35,189,endpoint=False),np.linspace(-35,35,625),np.linspace(36,360,65)])
v=np.concatenate([np.linspace(-38,26,550),np.linspace(26.25,112,246),np.linspace(113,360,145)])
x,y=np.meshgrid(u,v)
z=swell(x,y)+.11*np.sin(1.38*x+.81*y-3.96*t)+.056*np.sin(2.34*x-2.83*y-6*t)
for i in range(7):
 f=2+i*.76
 z+=.056*np.sin(x*f*sin(i*47.3)+y*f*cos(i*47.3)-t*math.sqrt(f*9.81))/(1+.54*i)
q=x-X
trail=np.exp(-((abs(y)-np.maximum(0,(9.55-q)*.304))/1.6)**2)*np.clip((q+28)/20,0,1)*np.clip((10-q)*.6,0,1)
trail+=np.exp(-((q-7.)/2.9)**2-((abs(y)-1.8)/1.52)**2)
trail+=np.exp(-((q+10.)/5.)**2-(y/2.8)**2)
z+=.31*trail
far=np.maximum(np.abs(x)-29,np.abs(y)-19)
z*=np.exp(-np.maximum(far,0)*.009)
z+=np.clip(far/88,0,1)*(.66*np.sin(x*.123-y*.091-1.21*t)+.52*np.sin(x*.191+y*.113-1.45*t))
foam=np.clip(.45*trail+.41*np.clip((z-.81)*1.68,0,1),0,.51)
foam*=np.exp(-np.maximum(far,0)*.026)
verts=np.stack([x,y,z],axis=-1).reshape(-1,3)
idx=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
faces=np.stack([idx,idx+1,idx+1+len(u),idx+len(u)],axis=-1)
ocean=mesh('Mar de fondo',verts.tolist(),faces.tolist(),water)
ocean.data.attributes.new('wake','FLOAT','POINT').data.foreach_set('value',foam.astype('f').ravel())
ocean.data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
# Bruma y gotas sobre la cresta de proa. Semilla fija para repetir la toma.
rng=np.random.default_rng(611)
drops=[];tri=[]
for k in range(1850):
 dx=rng.normal(6.75,1.02)
 dy=-float(w(dx))-.2-abs(rng.normal(0,.47))
 px=X+dx
 height=float(swell(px,dy))+.12+abs(rng.normal(.12,.35))
 if height<.18:continue
 rad=.004+rng.exponential(.013)
 i=len(drops)
 drops.extend([(px-rad,dy,height),(px+rad,dy,height),(px,dy+rad,height+.025),(px,dy-rad,height-.016)])
 tri.extend([(i,i+1,i+2),(i+2,i+1,i+3),(i,i+2,i+3),(i,i+3,i+1)])
if drops:mesh('Rocío',drops,tri,ivory)
s.world=bpy.data.worlds.new('Atardecer');s.world.use_nodes=True
sky=node(s.world,'TexSky');sky.sun_elevation=math.radians(6.2);sky.sun_rotation=math.radians(-27);sky.sun_size=math.radians(1.4)
bg=s.world.node_tree.nodes.get('Background');bg.inputs[1].default_value=.31
# Nubes iluminadas vistas sobre el cielo físico.
direction=node(s.world,'TexCoord').outputs['Generated']
v=node(s.world,'VectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(4.,4.,14.)
link(s.world,direction,v.inputs[0])
cloud=node(s.world,'TexNoise');cloud.inputs['Scale'].default_value=1.35;cloud.inputs['Detail'].default_value=7;cloud.inputs['Roughness'].default_value=.58
link(s.world,v.outputs[0],cloud.inputs[0])
r=node(s.world,'ValToRGB');r.color_ramp.elements[0].position=.43;r.color_ramp.elements[1].position=.68
r.color_ramp.elements[1].color=(.84,.84,.84,1.)
link(s.world,cloud.outputs[0],r.inputs[0])
mix=node(s.world,'MixRGB');mix.inputs[2].default_value=(.69,.58,.53,1)
link(s.world,r.outputs[0],mix.inputs[0]);link(s.world,sky.outputs[0],mix.inputs[1])
tint=node(s.world,'MixRGB');tint.blend_type='MULTIPLY';tint.inputs[2].default_value=(.31,.207,.145,1)
link(s.world,node(s.world,'LightPath').outputs['Is Camera Ray'],tint.inputs[0]);link(s.world,mix.outputs[0],tint.inputs[1]);link(s.world,tint.outputs[0],bg.inputs[0])

bpy.ops.object.camera_add(location=(17+1.39*(t-4),-29+t*.41,4.6+.35*sin(1.7*t)))
cam=bpy.context.object;s.camera=cam
cam.rotation_euler=(Vector((X,0,2.2))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=36*1.5*9/16;cam.data.clip_end=1200
if '--blend' in args:
 save=out.with_suffix('.blend')
 if save.exists():raise FileExistsError(save)
 bpy.ops.file.pack_all()
 s.render.filepath='//Barco-render.png'
 bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)
 s.render.filepath=str(out)
print('Setup',time.perf_counter()-start,flush=True)
bpy.ops.render.render(write_still=True)
print('TOTAL',time.perf_counter()-start)
