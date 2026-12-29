"""Robot GT | Escena nativa Cycles con materiales locales, unidades en metros."""
import bpy as b,sys,math,random
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:]
out=root/'Salidas'/args[0]
if out.exists():raise FileExistsError(out)
random.seed(42)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(args[2]);s.cycles.use_denoising=True
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.sample_clamp_indirect=5
s.render.threads_mode='FIXED';s.render.threads=16
s.render.resolution_x=int(args[1]);s.render.resolution_y=int(int(args[1])*9/16)
s.render.resolution_percentage=100;s.render.fps=24;s.frame_end=144
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath=str(out)
s.render.use_persistent_data=True
def node(tree,kind):return tree.nodes.new('ShaderNode'+kind)
def mat(name,c,metal=0,rough=.46,grain=0,emit=0,tex=None,scale=1):
    m=b.data.materials.new(name);m.use_nodes=True
    tree=m.node_tree;link=tree.links.new
    bs=tree.nodes.get('Principled BSDF')
    def setp(key,val):bs.inputs[key].default_value=val
    setp('Base Color',(*c,1));setp('Metallic',metal);setp('Roughness',rough)
    if emit:setp('Emission Color',(*c,1));setp('Emission Strength',emit)
    if grain or tex:
        coord=node(tree,'TexCoord').outputs['Object']
        def noise(k):
            n=node(tree,'TexNoise');n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=4
            link(coord,n.inputs[0]);return n.outputs['Fac']
        def mathnode(op,x,v):
            n=node(tree,'Math');n.operation=op;link(x,n.inputs[0])
            if isinstance(v,(int,float)):n.inputs[1].default_value=v
            else:link(v,n.inputs[1])
            return n.outputs[0]
        if tex:
            mul=node(tree,'VectorMath');mul.operation='SCALE';mul.inputs['Scale'].default_value=scale;link(node(tree,'NewGeometry').outputs['Position'],mul.inputs[0])
            def image(channel):
                n=node(tree,'TexImage');n.projection='BOX';n.projection_blend=.1
                n.image=b.data.images.load(str(root/'materiales/polyhaven'/f'{tex}_{channel}_1k.jpg'),check_existing=True)
                if channel!='diff':n.image.colorspace_settings.name='Non-Color'
                link(mul.outputs[0],n.inputs[0]);return n.outputs[0]
            mix=node(tree,'MixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*c,1)
            link(image('diff'),mix.inputs[1])
            variation=node(tree,'MixRGB');variation.blend_type='MULTIPLY';variation.inputs[0].default_value=.21
            link(mix.outputs[0],variation.inputs[1]);link(node(tree,'ObjectInfo').outputs['Random'],variation.inputs[2]);link(variation.outputs[0],bs.inputs['Base Color'])
            value=image('rough');link(value,bs.inputs['Roughness'])
        else:
            value=noise(grain)
            link(mathnode('ADD',mathnode('MULTIPLY',noise(19),.26),rough-.13),bs.inputs['Roughness'])
        bump=node(tree,'Bump');bump.inputs['Strength'].default_value=.32 if tex else .16
        bump.inputs['Distance'].default_value=.023 if tex else .0009
        link(value,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        if name=='Amarillo industrial':
            setp('Coat Weight',.13);setp('Coat Roughness',.23)
            curve=node(tree,'NewGeometry').outputs['Pointiness']
            damage=mathnode('ADD',mathnode('MULTIPLY',mathnode('SUBTRACT',curve,.5),2.7),noise(72))
            mask=node(tree,'ValToRGB');r=mask.color_ramp
            r.elements[0].position=.716;r.elements[1].position=.75
            link(damage,mask.inputs[0])
            mix=node(tree,'MixRGB');mix.inputs[1].default_value=(*c,1);mix.inputs[2].default_value=(.075,.058,.041,1)
            link(mask.outputs[0],mix.inputs[0]);link(mix.outputs[0],bs.inputs['Base Color'])
    return m
gold=mat('Amarillo industrial',(.83,.392,.003),.39,.395,425)
dark=mat('Acero pavonado',(.046,.054,.068),.84,.35,350)
rub=mat('Elastomero',(.013,.016,.022),.04,.62,380)
steel=mat('Acero torneado',(.235,.246,.262),.89,.345,345)
silver=mat('Cromo',(.375,.41,.45),.94,.235)
black=mat('Visor de vidrio',(.002,.006,.012),.38,.117)
cyan=mat('Led cian',(.0001,.53,1),.1,.29,emit=1.28)
light=mat('Testigo',(.99,.27,.025),emit=1.7)
def empty(name,p,par=None):
    o=b.data.objects.new(name,None);s.collection.objects.link(o);o.parent=par;o.location=p;o.empty_display_size=.08;return o
def finish(o,name,p,m,par,r=0,rot=(0,0,0)):
    o.name=name;o.parent=par;o.location=p;o.rotation_euler=rot;o.data.materials.append(m)
    if r:
        mod=o.modifiers.new('Empalme','BEVEL');mod.width=r;mod.segments=6 if r>.015 else 3;mod.harden_normals=True
        o.modifiers.new('Normales','WEIGHTED_NORMAL')
    return o
def box(n,p,dim,m,r=.005,par=None,rot=(0,0,0)):
    import bmesh
    me=b.data.meshes.new(n)
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bm.to_mesh(me);bm.free()
    o=b.data.objects.new(n,me);s.collection.objects.link(o)
    for v in o.data.vertices:
        for j in range(3):v.co[j]*=dim[j]
    o.data.update()
    return finish(o,n,p,m,par,r,rot)
axes={'x':(0,pi/2,0),'y':(pi/2,0,0),'z':(0,0,0)}
def cyl(n,p,rad,h,m,axis='z',par=None,bev=.003,verts=48):
    import bmesh
    me=b.data.meshes.new(n)
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=verts,radius1=rad,radius2=rad,depth=h);bm.to_mesh(me);bm.free()
    o=b.data.objects.new(n,me);s.collection.objects.link(o)
    for poly in o.data.polygons:poly.use_smooth=abs(poly.normal.z)<.5 and verts>8
    return finish(o,n,p,m,par,min(bev,h*.35,rad*.28),axes[axis])
def text(n,p,height,m,par=None,depth=.005):
    c=b.data.curves.new(n,'FONT');c.body=n;c.size=height;c.align_x='CENTER';c.align_y='CENTER';c.extrude=depth;c.bevel_depth=height*.004
    c.font=font
    o=b.data.objects.new(n,c);s.collection.objects.link(o)
    return finish(o,n,p,m,par,0,(pi/2,0,pi/2))
font=next((b.data.fonts.load(str(p)) for p in (
    Path('C:/Windows/Fonts/LiberationSans-Bold.ttf'),
    Path('/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf'),
    Path('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf')) if p.is_file()),b.data.fonts.get('Bfont'))
def bolt(p,par,axis='x',r=.01):
    cyl('Allen',p,r,r*.46,steel,axis,par,.0007,16)
    t=list(p);i='xyz'.index(axis);t[i]+=(-1 if axis=='y' and t[i]<0 else 1)*r*.242
    cyl('Hexagono',t,r*.52,.0011,rub,axis,par,.0001,6)
def joint(par,p,r,side):
    x,y,z=p
    for h,rad,w,m in [(0,1,.78,dark),(.39,.91,.088,steel),(.445,.79,.057,rub),(.49,.68,.073,steel),(.54,.52,.05,dark),(.57,.34,.07,silver),(.61,.24,.05,dark)]:
        cyl('Rodamiento',(x,y+side*h*r,z),rad*r,w*r,m,'y',par,.003)
    for j in range(6):
        a=j*pi/3
        bolt((x+cos(a)*r*.836,y+side*r*.44,z+sin(a)*r*.836),par,'y',r*.049)
robot=empty('Robot GT',(0,-.56,0));robot.rotation_euler.z=radians(54)
head=empty('Cabeza | giro',(0,0,2.225),robot)
for f,angle,roll in [(1,-3,-2),(38,-22,4),(81,-17,1),(111,-4,-4),(144,-3,-2)]:
    head.rotation_euler=(radians(roll),radians(-1),radians(angle));head.keyframe_insert('rotation_euler',frame=f)
box('Casco',(-.024,0,0),(.565,.699,.506),gold,.033,head)
box('Junta perimetral',(.194,0,0),(.108,.696,.489),rub,.026,head)
box('Marco frontal',(.222,0,0),(.114,.695,.485),gold,.029,head)
box('Bisel',(.254,0,0),(.086,.625,.38),dark,.024,head)
box('Cristal',(.248,0,0),(.116,.608,.36),black,.019,head)
for side in (-1,1):
    joint(head,(-.02,side*.34,0),.166,side)
    cyl('Sensor',(-.02,side*.44,0),.03,.01,dark,'y',head)
    for z in (-.168,.168):bolt((.281,side*.321,z),head,'x',.010)
    for x in (-.199,.12):
        for z in (-.147,.147):bolt((x,side*.35,z),head,'y',.011)
    eye=box('Ojo',(.277,side*.139,.003),(.077,.077,.146),cyan,.0384,head)
    for f in (1,144,29,33,36,87,91,94,97,101,104):
        eye.scale.z=.115 if f in (33,91,101) else 1
        eye.keyframe_insert('scale',index=2,frame=f)
    for j in range(4):box('Ventilacion',(-.229+.025*j,side*.35,.11),(.016,.004,.046),rub,.002,head)
for j in range(7):cyl('Cuello',(0,0,1.84+j*.024),.126 if j%2 else .116,.023,steel if j%2 else rub,'z',robot)
box('Chasis',(0,0,1.58),(.436,.602,.558),dark,.065,robot)
box('Peto',(.024,0,1.594),(.456,.556,.525),gold,.026,robot)
box('Placa',(.244,0,1.625),(.048,.391,.205),dark,.023,robot)
box('Cristal frontal',(.265,0,1.637),(.028,.342,.139),black,.013,robot)
box('Carga',(.28,0,1.652),(.009,.227,.029),cyan,.0044,robot)
text('GT',(.255,0,1.429),.089,dark,robot,.001)
for side in (-1,1):
    for z in (1.398,1.79):bolt((.25,side*.209,z),robot)
    for j in range(5):box('Disipador',(.255,side*(.105+.02*j),1.43),(.006,.01,.051),dark,.002,robot)
box('Cadera',(0,0,1.217),(.339,.584,.196),rub,.066,robot)
for i in range(3):cyl('Cintura',(0,0,1.27+.036*i),.18,.025,steel,'z',robot)
def linkbar(name,a,bp,width,paint,par):
    v=Vector(bp)-Vector(a);p=(Vector(a)+Vector(bp))*.5
    link=empty(name,p,par);link.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    L=v.length
    box('Larguero',(0,0,0),(width*.78,width*.84,L),dark,.023,link)
    box('Carcasa',(0,0,.01),(width,width,L*.73),paint,.027,link)
    for d in (-1,1):
        box('Junta',(0,0,d*L*.31),(width+.002,width+.002,.013),rub,.004,link)
        for yy in (-1,1):bolt((width*.5,yy*width*.29,d*L*.23),link,'x',.007)
        cyl('Vastago',(-width*.52,d*width*.29,0),width*.073,L*.77,silver,'z',link)
for side in (-1,1):
    hip=(0,side*.203,1.2);knee=(.205+side*.096,side*.216,.676);foot=(-.061+side*.205,side*.24,.152)
    linkbar('Muslo',hip,knee,.177,steel,robot);linkbar('Tibia',knee,foot,.174,gold,robot)
    for q,r in [(hip,.124),(knee,.121),(foot,.093)]:joint(robot,q,r,side)
    x,y,z=foot
    box('Suela',(x+.067,y,.04),(.48,.271,.078),rub,.025,robot)
    box('Bota',(x+.067,y,.103),(.463,.259,.103),gold,.039,robot)
    for j in range(7):box('Taco',(x-.115+.061*j,y,.013),(.044,.256,.024),rub,.005,robot)
    sh=(-.016,side*.405,1.751);el=(-.063+side*.115,side*.455,1.333);hand=(.09+side*.28,side*.457,.983)
    linkbar('Brazo',sh,el,.176,gold,robot);linkbar('Antebrazo',el,hand,.144,steel,robot)
    for q,r in [(sh,.159),(el,.095),(hand,.085)]:joint(robot,q,r,side)
    for j in range(3):
        box('Pinza',(hand[0]+.053*(j-1),hand[1],.886),(.048,.096,.109),dark,.017,robot)

concrete=mat('Baldosa',(.98,.93,.87),tex='brushed_concrete',scale=.78)
wall=mat('Revoque',(1.08,.89,.71),tex='clay_plaster',scale=.51)
trim=mat('Piedra clara',(1.22,1.10,.9),tex='concrete_wall_004',scale=.6)
wood=mat('Carpinteria',(.052,.028,.016),.12,.37,85)
blue=mat('Azul profundo',(.009,.018,.04),.22,.39,300)
white=mat('Marfil',(.86,.85,.76),.32,.3)
ochre=mat('Letra dorada',(.99,.59,.024),.24,.29)
window=mat('Vidrio ahumado',(.16,.185,.19),.96,.027)
stone=mat('Junta gris',(.087,.075,.06),rough=.8)
box('Base',(0,0,-.075),(16,18,.075),stone,0)
# Vereda con juntas y variaciones de orientación
for i in range(-4,14):
    for j in range(-9,10):
        box('Vereda',(.55*i,.55*j,-.027+random.uniform(-.001,0)),(.544,.544,.054),concrete,.005,rot=(0,0,random.randrange(4)*pi/2))
box('Fachada',(-2.52,0,2.6),(.31,18,6),wall,.012)
# Edificios de la vereda opuesta, visibles en los reflejos
box('Frente opuesto',(12,0,3),(.4,32,8),wall,.04)
for y in range(-11,13,2):
    for z in (1.3,4.8):
        box('Reflejo',(11.64,y,z),(.1,1.5,2.38),wood)
        box('Vidrio',(11.58,y,z),(.08,1.24,2.07),blue)
        box('Cornisa',(11.44,y,z+1.2),(.52,1.64,.18),trim)
        box('Parante',(11.5,y,z),(.07,.064,2.09),trim)
for y in (-4.6,-3,-.84,.59,2.02,3.45,4.92):
    box('Ventanal',(-2.34,y,1.28),(.105,1.36,2.51),window,.009)
    for z in (.095,.645,1.22,1.76,2.46):
        box('Travesano',(-2.251,y,z),(.094,1.37,.055),wood,.005)
    for v in (-.657,0,.657):box('Montante',(-2.24,y+v,1.29),(.09,.047,2.49),wood,.004)
for y in (-3.78,-1.722,2.896,4.184):
    for i in range(10):
        box('Sillar',(-2.19,y,.168+i*.333),(.365,.38,.328),trim,.006)
    box('Zocalo',(-2.131,y,.16),(.43,.44,.32),stone,.01)
for z,h in [(3.42,.12),(3.56,.07),(3.64,.044)]:
    box('Moldura',(-2.18,0,z),(.51,18,h),trim,.006)
box('Rotulo',(-2.088,.5,2.935),(.21,4.66,.874),blue,.027)
for z in (2.54,3.33):box('Filete',(-1.968,.5,z),(.038,4.59,.025),ochre,.003)
text('GT',(-1.95,-.97,2.927),.8,ochre,depth=.036)
text('inventos',(-1.95,.94,2.927),.805,white,depth=.032)
box('Dintel',(-2.028,1.077,2.329),(.18,2.73,.335),wood,.017)
text('MONTEVIDEO',(-1.924,1.077,2.33),.277,white,depth=.009)
for y in (-.133,2.287):bolt((-1.931,y,2.33),None,'x',.024)
for y in (-.274,.033):
    cyl('Tirador',(-2.125,y,1.06),.018,.49,ochre)
    for z in (.86,1.26):cyl('Tirador',(-2.19,y,z),.016,.14,ochre,'x')
# Macetas de barro con follaje
terra=mat('Terracota',(.46,.137,.059),.02,.68,150)
leaves=[mat('Hoja '+str(j),(.014+j*.011,.042+j*.023,.006+j*.002),rough=.54) for j in range(5)]
def topiary(y):
    x=-1.5
    b.ops.mesh.primitive_cone_add(vertices=64,radius1=.226,radius2=.318,depth=.475)
    finish(b.context.object,'Barro',(x,y,.248),terra,None,.009)
    cyl('Labio',(x,y,.49),.342,.088,terra,bev=.012)
    cyl('Tierra',(x,y,.535),.302,.006,stone)
    cyl('Tronco',(x,y,.65),.046,.26,wood)
    verts=[];faces=[];colors=[]
    for j in range(3600):
        v=Vector([random.gauss(0,1) for _ in range(3)]).normalized()
        q=v*random.uniform(.218,.376)
        a=v.orthogonal().normalized();b1=v.cross(a)
        l=random.random()*2*pi
        a=(a*cos(l)+b1*sin(l))*.018
        c=v.cross(a)*1.55+v*.016
        k=len(verts);verts.extend([q-c,q+a,q+c,q-a,q+v*.007])
        faces.extend([(k+i,k+(i+1)%4,k+4) for i in range(4)]);colors.extend([random.randrange(5)]*4)
    me=b.data.meshes.new('Hojas');me.from_pydata(verts,[],faces)
    for m in leaves:me.materials.append(m)
    me.polygons.foreach_set('material_index',colors)
    ob=b.data.objects.new('Boj',me);s.collection.objects.link(ob);ob.location=(x,y,.94)
for y in (-1.832,2.49):topiary(y)
# Bandera de tela ondulada
skyblue=mat('Celeste',(.014,.15,.52),rough=.69,grain=370)
cloth=mat('Tela',(.88,.87,.8),rough=.72,grain=370)
cyl('Mastil',(-1.42,-3.11,1.384),.022,2.768,steel)
def flagpt(u,v):
    return (-1.42+.09*sin(11*u+v*2.4)*u+.03*sin(u*21),-3.11+1.45*u,2.715-.96*v-.08*u+.047*sin(u*8+v)*u)
verts=[flagpt(i/81,j/45) for j in range(46) for i in range(82)]
faces=[];colors=[]
for j in range(45):
    for i in range(81):
        k=j*82+i;faces.append((k,k+1,k+83,k+82))
        colors.append(int(j//5%2 and not (i<30 and j<25)))
me=b.data.meshes.new('Pabellon');me.from_pydata(verts,[],faces)
for m in (cloth,skyblue):me.materials.append(m)
me.polygons.foreach_set('material_index',colors)
ob=b.data.objects.new('Uruguay',me);s.collection.objects.link(ob)
vs=[]
for i in range(32):
    l=i*pi/16;r=.184 if i%2 else .093
    x,y,z=flagpt(.185+cos(l)*r/1.45,.277+sin(l)*r/.96);vs.append((x+.012,y,z))
me=b.data.meshes.new('Sol');me.from_pydata(vs,[],[tuple(range(32))]);me.materials.append(ochre)
ob=b.data.objects.new('Sol',me);s.collection.objects.link(ob)
x,y,z=flagpt(.185,.277);cyl('Centro',(x+.023,y,z),.09,.007,ochre,'x')
# Luz diurna
world=b.data.worlds.new('Cielo');s.world=world;world.use_nodes=True
nt=world.node_tree;bg=nt.nodes.get('Background');bg.inputs[1].default_value=.42
env=node(nt,'TexEnvironment');env.image=b.data.images.load(str(root/'studio.exr'))
nt.links.new(env.outputs[0],bg.inputs[0])
def lamp(n,p,power,c,size,kind='AREA'):
    data=b.data.lights.new(n,kind);data.energy=power;data.color=c
    if kind=='AREA':data.shape='DISK';data.size=size
    else:data.angle=size
    ob=b.data.objects.new(n,data);s.collection.objects.link(ob);ob.location=p
    ob.rotation_euler=(Vector((0,0,1.3))-ob.location).to_track_quat('-Z','Y').to_euler()
lamp('Sol de tarde',(5,-4,7),3.5,(1,.9,.77),.103,'SUN')
lamp('Cielo',(2,2,6),520,(.72,.855,1),4.8)
lamp('Rebote',(-1,-3,4),170,(1,.87,.7),2.8)
def camera(name,p,aim,focal,fstop):
    b.ops.object.camera_add(location=p);cam=b.context.object;cam.name=name
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=focal;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=fstop
    cam.data.dof.focus_distance=(Vector((0,-.68,aim[2]))-cam.location).length
    return cam
full=camera('01 | Ciudad Vieja',(7.84,-1.3,1.83),(0,-.36,1.451),42,6.8)
close=camera('02 | Identidad',(2.64,-.45,2.38),(0,-.56,2.115),52,8.2)
s.camera=close if 'cara' in args else full
s.frame_set(46 if 'cara' in args else 1)
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
if 'guardar' in args:
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')))
b.ops.render.render(write_still=True)
if 'doble' in args:
    s.camera=close;s.frame_set(46)
    s.render.filepath=str(out.with_name(out.stem+'-Rostro.png'))
    b.ops.render.render(write_still=True)
