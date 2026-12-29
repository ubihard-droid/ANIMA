"""Plano de prueba de la escalera A. Usa el modelo industrial de Robot GT."""
import sys
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
import paso as g
master=(folder.parent/'Mascota/cycles.py').read_text(encoding='utf8')
# La geometria estatica de la marca se comparte con el render de Ciudad Vieja.
exec(master[:master.index('for side in (-1,1):\n    hip=')])
from mathutils import Quaternion
s.render.fps=g.FPS;s.frame_end=g.frames
s.render.threads=16;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
s.cycles.use_adaptive_sampling=False
s.render.use_persistent_data=True
s.render.resolution_y=round(s.render.resolution_x*9/16)
robot.name='Torso y casco'
# Adelantar los parpadeos a lo largo del cruce.
for o in list(robot.children_recursive):
    if o.animation_data and o.animation_data.action:
        for layer in o.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        mod=fc.modifiers.new('CYCLES')
                        mod.mode_after='REPEAT'
parts={}
def group(n):
    ob=empty(n,(0,0,0));parts[n]=ob
    return ob
for side in [-1,1]:
    suffix='I' if side>0 else 'D'
    for n,L,w,paint in [('Muslo',.59,.177,steel),('Tibia',.59,.174,gold),('Brazo',.45,.166,gold),('Antebrazo',.45,.14,steel)]:
        linkbar(n,(0,0,0),(0,0,L),w,paint,group(n+suffix))
    for n,r in [('Cadera',.123),('Rodilla',.113),('Tobillo',.094),('Hombro',.153),('Codo',.094),('Muneca',.08)]:
        joint(group(n+suffix),(0,0,0),r,side)
    foot=parts['Tobillo'+suffix]
    box('Suela',(.067,0,-.112),(.48,.271,.078),rub,.02,foot)
    box('Bota',(.067,0,-.049),(.463,.259,.103),gold,.035,foot)
    for j in range(7):box('Taco',(-.115+.061*j,0,-.14),(.044,.256,.024),rub,.005,foot)
    hand=parts['Muneca'+suffix]
    box('Palma',(0,0,-.07),(.164,.115,.058),dark,.013,hand)
    for k in [-1,1]:
        jaw=group('Pinza'+str(k)+suffix);jaw.parent=hand
        box('Dedo',(0,0,-.13),(.029,.102,.112),gold,.009,jaw)
        box('Mordaza',(-.012*k,0,-.184),(.042,.098,.018),rub,.005,jaw)
def pos(o,v,f):
    o.location=v;o.keyframe_insert('location',frame=f)
def orient(o,q,f):
    o.rotation_mode='QUATERNION'
    if q.dot(o.rotation_quaternion)<0:q.negate()
    o.rotation_quaternion=q;o.keyframe_insert('rotation_quaternion',frame=f)
import json
elbows=json.loads((folder/"codos.json").read_text())
for t in range(g.frames):
    hip,angle,pose=g.motion(t)
    f=t+1
    turn=Quaternion((0,1,0),angle)
    pos(robot,Vector(hip)-turn@Vector((0,0,1.2)),f);orient(robot,turn,f)
    for side,suffix in [(-1,'D'),(1,'I')]:
        a,k,c,d,e,w,opening=pose[side]
        e=elbows[int(side<0)][t]
        for n,p in zip(('Cadera','Rodilla','Tobillo','Hombro','Codo','Muneca'),(a,k,c,d,e,w)):
            pos(parts[n+suffix],p,f)
        for n,p,q in [('Muslo',a,k),('Tibia',k,c),('Brazo',d,e),('Antebrazo',e,w)]:
            ob=parts[n+suffix];pos(ob,p,f)
            v=Vector(q)-Vector(p)
            orient(ob,v.to_track_quat('Z','Y'),f)
        for sign in [-1,1]:
            pos(parts['Pinza'+str(sign)+suffix],(sign*(.048+.045*min(1,opening*4)),0,0),f)

# Caballete de aluminio con plataforma, bisagras, traviesas y topes de goma.
alloy=mat('Aluminio cepillado',(.44,.49,.55),.77,.37,260)
red=mat('Anclajes',(.73,.082,.018),.3,.33,140)
def beam(n,p,q,w,h,m):
    v=Vector(q)-Vector(p)
    return box(n,(Vector(p)+Vector(q))*.5,(w,h,v.length),m,.006,rot=v.to_track_quat('Z','Y').to_euler())
for x,z in g.rungs+[(0,1.5)]:
    w=.82 if x==0 else .144
    box('Peldano',(x,0,z-.026),(w,1.14,.052),alloy,.006)
    for j in range(5 if x else 25):
        box('Estria',(x-w*.44+j*.032,0,z-.0005),(.01,1.07,.001),rub,.0003)
for side in [-1,1]:
    y=side*.55
    for sign in [-1,1]:
        beam('Larguero A',(sign*1.427,y,.041),(sign*.409,y,1.504),.112,.072,alloy)
        box('Zapata',(sign*1.415,y,.048),(.199,.123,.096),rub,.013)
        cyl('Bisagra',(sign*.409,y,1.454),.091,.103,red,'y')
        bolt((sign*.409,y+side*.056,1.454),None,'y',.037)
    for x,z in g.rungs:bolt((x,y+side*.037,z-.026),None,'y',.02)
    beam('Tensor',(-.942,y,.77),(.942,y,.77),.044,.03,steel)
    cyl('Seguro',(0,y,.77),.064,.062,red,'y')
    # Estaciones de agarre explicitas. Centro del asa 13.3 cm bajo la muneca.
    y=side*.986
    for idx,(x,z) in enumerate(g.grips):
        if idx:
            x0,z0=g.grips[idx-1]
            beam('Baranda',(x0,y,z0-.133),(x,y,z-.133),.043,.045,dark)
        if idx%2==(1 if side==1 else 0) or idx in (0,11):
            cyl('Agarre',(x,side*.776,z-.133),.032,.459,rub,'y')
            cyl('Tope',(x,side*.558,z-.133),.042,.022,red,'y')
        if idx in (0,4,7,11):
            baseX,baseZ=g.rungs[0 if idx==0 else 3 if idx==4 else 4 if idx==7 else -1]
            beam('Soporte',(baseX,side*.57,baseZ-.045),(x,y,z-.133),.042,.042,alloy)

floor=mat('Hormigon',(.65,.68,.7),tex='brushed_concrete',scale=.51)
plaster=mat('Pared',(.32,.41,.49),tex='clay_plaster',scale=.3)
steelblue=mat('Azul taller',(.019,.047,.09),.42,.46,172)
box('Taller',(0,0,-.11),(60,50,.22),floor,0)
box('Fondo',(0,4.2,3),(42,.27,9),plaster,0)
box('Zocalo',(0,4,1.02),(40,.15,2.04),steelblue,0)
box('Banda',(0,3.916,1.96),(40,.012,.053),gold,0)
for x in range(-12,13,3):
    box('Perfil',(x,3.92,3),(.149,.28,7),dark,.014)
    box('Perfil',(x,3.78,3),(.24,.042,7),steel,.005)
for x in [-3,3]:
    box('Mesa',(x,2.8,.89),(2.6,.83,.10),steel,.014)
    for v in [-.94,.94]:box('Pie',(x+v,2.8,.44),(.18,.71,.88),dark)
    for i in range(4):box('Gaveta',(x,2.78,.14+.2*i),(1.66,.69,.17),steelblue)
    for i in range(4):box('Manija',(x,2.416,.14+.2*i),(.62,.04,.038),alloy)
    for i in range(4):cyl('Lata',(x-.56+.33*i,2.83,1.11),.11,.34,red if i%2 else alloy)
logo=empty('Cartel',(-1.5,3.828,3.37));logo.rotation_euler.z=-pi/2
box('Letrero',(0,0,0),(.076,2.72,.61),steelblue,.018,logo)
text('GT',(.052,-.9,0),.42,gold,logo,.012)
text('inventos',(.052,.295,0),.425,alloy,logo,.012)
for x in (-2.2,2.2):box('Linea de piso',(x,0,.0004),(.048,10,.0008),gold,0)
exec(master[master.index("world=b.data.worlds.new"):master.index("lamp('Sol de tarde'")])
lamp('Ventanal',(-3,-3,6),830,(1,.91,.79),3.9)
lamp('Claridad',(4,-2,4.8),690,(.75,.86,1),3.4)
lamp('Borde',(1,2.42,5),740,(1,.91,.81),2.4)
exec(master[master.index('def camera('):master.index("full=camera(")])
cam=camera('Seguimiento',(4.7,-9,3.1),(0,0,1.92),43,6)
s.camera=cam
for t in range(g.frames):
    hip,ang,pose=g.motion(t)
    factor=t/(g.frames-1)
    az=.42+.23*cos(factor*pi)
    aim=Vector((hip[0]*.46,0,hip[2]*.56+.68))
    pos(cam,aim+Vector((sin(az)*9,-cos(az)*9,1.28+1.87*sin(pi*factor))),t+1)
    orient(cam,(aim-cam.location).to_track_quat('-Z','Y'),t+1)
cam.data.dof.focus_distance=9.1
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.frame_set(int(args[3]))
if 'guardar' in args:
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')))
b.ops.render.render(write_still=True)
