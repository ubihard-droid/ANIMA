"""Compilador de escenas .gt v7, datos TOML sin ejecutar expresiones."""
from pathlib import Path
import tomllib, math, re

ROOT=Path(__file__).resolve().parent
def check(ok,msg):
    if not ok: raise ValueError(msg)
def keys(d,allowed,place):
    check(isinstance(d,dict),f'{place} debe ser una tabla')
    extra=set(d)-set(allowed.split())
    check(not extra,f'{place}: campos desconocidos {sorted(extra)}')
def num(v,lo=-1e5,hi=1e5):
    check(type(v) in (int,float) and lo<=v<=hi,f'Valor fuera de rango [{lo},{hi}]: {v}')
    return float(v)
def vec(v,lo=-1e5):
    check(isinstance(v,list) and len(v)==3,f'Se esperaban tres coordenadas: {v}')
    return 'vec3('+','.join(str(num(x,lo)) for x in v)+')'
def trayectoria(data, field, initial, duration, name):
    """Interpolación por tramos en el tiempo de cada muestra del obturador."""
    result=vec(initial)
    start=0.0
    for key in data['claves']:
        keys(key,'t curva '+('desplazamiento' if field=='desplazamiento' else 'pos rot'),name)
        end=num(key.get('t'),0,duration)
        check(end-start>=.001,f'{name}: claves en orden, separadas al menos 1 ms desde t=0')
        curve=key.get('curva','suave')
        check(curve in ('suave','lineal'),name+': curva inválida')
        check(set(key)-{'t','curva'},name+': clave sin movimiento')
        if field in key:
            destination=vec(key[field])
            weight=(f'smoothstep({start},{end},tm)' if curve=='suave'
                    else f'clamp((tm-{start})/({end}-{start}),0.0,1.0)')
            result=f'mix({result},{destination},{weight})'
        start=end
    return result

def rgb(s):
    check(isinstance(s,str) and re.fullmatch('#[A-Fa-f0-9]{6}',s),f'Color inválido {s}')
    return vec([(int(s[i:i+2],16)/255)**2.2 for i in (1,3,5)])
def load(path):
    return tomllib.loads(path.read_text(encoding='utf-8-sig'))

def compile_scene(path):
    path=Path(path).resolve()
    if path.suffix.lower() in ('.obj','.gltf','.glb'):
        d={'version':6,'duracion':6,'fps':30,
           'camara':{'desde':[1.8,2.9,10],'hacia':[0,1.9,0],'campo':27},
           'entorno':{'fondo':'color','color':'#162538','ev':-.4},
           'mesa':{'color':'#acc5df','borde':-5},
           'objetos':{'vista':{'tipo':'malla','archivo':path.name,'pivote':'auto','velocidad':[0,60,0]}}}
    else:
        d=load(path)
    keys(d,'version duracion fps camara entorno mesa vaso androide materiales objetos biblioteca fisica robot_gt','escena')
    check(d.get('version') in (4,5,6,7),'Se requiere version = 4, 5, 6 o 7')
    duration=num(d.get('duracion',6),.01,3600)
    fps=d.get('fps',30)
    check(type(fps)==int and 1<=fps<=240,'fps inválido')
    cam=d.get('camara',{})
    def animate(data,name):
        if 'claves' not in data:return False
        check(d['version']==7 and isinstance(data['claves'],list) and 1<=len(data['claves'])<=16,
              name+': usá de 1 a 16 claves con version=7')
        check('masa' not in data and 'velocidad' not in data,name+': claves incompatibles con masa o velocidad')
        return True
    keys(cam,'desde hacia campo orbita apertura foco claves','camara')
    eye=cam.get('desde',[4,4,12]);target=cam.get('hacia',[0,1,0])
    eyeGL,targetGL=vec(eye),vec(target)
    if animate(cam,'camara'):
        offset=trayectoria(cam,'desplazamiento',[0,0,0],duration,'camara')
        eyeGL=f'({eyeGL}+{offset})'
        targetGL=f'({targetGL}+{offset})'
    check(math.hypot(eye[0]-target[0],eye[2]-target[2])>.001,'Cámara vertical o nula')
    env=d.get('entorno',{})
    keys(env,'archivo giro ev fondo color gi','entorno')
    file=env.get('archivo','estudio')
    check(isinstance(file,str),'Archivo HDRI inválido')
    panorama=ROOT/'studio.exr' if file=='estudio' else (path.parent/file).resolve()
    check(panorama.is_file() and panorama.suffix.lower() in ['.exr','.hdr'],f'Panorama inválido: {panorama}')
    fondo=env.get('fondo','sala')
    check(fondo in ('sala','color','hdri'),'Fondo desconocido')
    table=d.get('mesa',{})
    keys(table,'color borde material','mesa')
    glass=d.get('vaso',{})
    keys(glass,'pos agua','vaso')
    water=num(glass.get('agua',.64),0,1)
    bot=d.get('androide',{})
    keys(bot,'accion color','androide')
    action=bot.get('accion','reposo')
    check(action in ('reposo','levantar'),'Acción inválida')
    active=action=='levantar'
    check(not active or ('vaso' in d and 'mesa' in d),'Levantar requiere vaso y mesa')
    base=glass.get('pos',[-1.5,0,.67] if active else [0,0,0])
    baseGL=vec(base)
    check(not active or base==[-1.5,0,.67],'El agarre requiere pos = [-1.5,0,0.67]')
    folders={};maps={};mats={};objs={};assets={};origins={}
    def merge(data,folder):
        for source,dst in [('materiales',mats),('objetos',objs)]:
            group=data.get(source,{})
            check(isinstance(group,dict),source+' debe ser una tabla')
            for name,obj in group.items():
                check(name not in dst,'Nombre repetido: '+name)
                dst[name]=obj
                if source=="objetos":origins[name]=folder
                else: folders[name]=folder
    files=d.get('biblioteca',[])
    check(isinstance(files,list),'biblioteca debe ser una lista')
    for file in files:
        check(isinstance(file,str) and file.endswith('.gtlib'),'Se requiere archivo .gtlib')
        lib=load(path.parent/file)
        keys(lib,'materiales objetos',file);merge(lib,(path.parent/file).parent)
    merge(d,path.parent)
    if 'robot_gt' in d:
        check(d['version']==7,'robot_gt requiere version=7')
        import robot_gt
        rig,blinks=robot_gt.personaje(d['robot_gt'],duration)
        merge(rig,ROOT)
    check(len(objs)<=96 and len(mats)<=96,'Máximo 96 objetos y 96 materiales')
    props=[];ids={}
    for i,(name,m) in enumerate(mats.items(),10):
        keys(m,'color metal rugosidad emision torneado mapa_color mapa_normal mapa_metal mapa_rugosidad periodo relieve',name)
        def layer(key):
            if key not in m:return -1
            file=m[key]
            check(isinstance(file,str),name+': ruta inválida')
            image=(folders[name]/file).resolve()
            check(image.is_file() and image.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.tga','.tiff','.tif'),f'{name}: mapa inválido {image}')
            return maps.setdefault(image,len(maps))
        layers=[layer(k) for k in ('mapa_color','mapa_normal','mapa_metal','mapa_rugosidad')]
        check(len(maps)<=16,'Máximo 16 archivos de textura distintos')
        indices='ivec4('+','.join(str(i) for i in layers)+')'
        period=num(m.get('periodo',1),.0001)
        strength=num(m.get('relieve',1),0,5)
        ids[name]=i
        props.append(f"if(mat=={i})return paintSurface(d,{rgb(m.get('color','#ffffff'))},{num(m.get('metal',1 if layers[2]>=0 else 0),0,1)},{num(m.get('rugosidad',1 if layers[3]>=0 else .4),0,1)},{num(m.get('emision',0),0,100)},{num(m.get('torneado',0),0,1)},{indices},{period},{strength});")
    if 'material' in table:check(table['material'] in ids,'Material de mesa desconocido')
    physics=d.get('fisica',{})
    keys(physics,'gravedad subpasos friccion rebote','fisica')
    bodies=[]
    config=dict(gravity=num(physics.get('gravedad',9.81),0,100),
                steps=physics.get('subpasos',12),edge=num(table.get('borde',-3.38)) if 'mesa' in d else None,
                friction=num(physics.get('friccion',.55),0,1),bounce=num(physics.get('rebote',.8),0,1))
    check(type(config['steps']) is int and 1<=config['steps']<=100,'subpasos de 1 a 100')
    native=set();lines=[];done={};visiting=set()
    def build(name):
        check(isinstance(name,str) and name in objs,f'Objeto desconocido {name}')
        if name in done:return done[name]
        check(name not in visiting,'Ciclo de padres en '+name)
        visiting.add(name)
        o=objs[name]
        keys(o,'tipo padre pos rot velocidad claves escala material radio tamano altura largo archivo piezas tolerancia pivote masa friccion rebote colision ik tramo',name)
        parent=build(o['padre']) if 'padre' in o else 'base'
        if 'tramo' in o:
            check('padre' in o and 'ik' in objs[o['padre']],name+': tramo requiere padre con ik')
            check(o['tramo'] in ('brazo','antebrazo','punta'),name+': tramo inválido')
            parent+='_'+o['tramo']
        if 'ik' in o:
            check(d['version']==7 and o.get('tipo')=='grupo' and 'masa' not in o,
                  name+': ik requiere grupo v7 sin masa')
            ik=o['ik']
            keys(ik,'objetivo brazo antebrazo polo',name+'.ik')
            target_frame=build(ik.get('objetivo'))
            a=num(ik.get('brazo'),.001,10000)
            b=num(ik.get('antebrazo'),.001,10000)
            pole=ik.get('polo',[0,1,0])
            pole_gl=vec(pole)
            check(math.hypot(*pole)>.0001,name+': polo nulo')
        v='n'+str(len(done))
        pos=vec(o.get('pos',[0,0,0])); rot=vec(o.get('rot',[0,0,0]));speed=vec(o.get('velocidad',[0,0,0]))
        if animate(o,name):
            pos=trayectoria(o,'pos',o.get('pos',[0,0,0]),duration,name)
            rot=trayectoria(o,'rot',o.get('rot',[0,0,0]),duration,name)
        scale=num(o.get('escala',1),.001,100)
        lines.append(f'Frame {v}=child({parent},{pos},{rot}+{speed}*tm,{scale});')
        if 'ik' in o:
            lines.append(f'Frame {v}_brazo,{v}_antebrazo,{v}_punta;')
            lines.append(f'solveIK({v},{target_frame}.p,{a},{b},{pole_gl},{v}_brazo,{v}_antebrazo,{v}_punta);')
        kind=o.get('tipo')
        check(kind in ('grupo','esfera','caja','cilindro','capsula','freecad','malla'),f'{name}: tipo desconocido')
        fields={'esfera':{'radio'},'caja':{'tamano'},'cilindro':{'radio','altura'},'capsula':{'radio','largo'},'grupo':set(),'freecad':set(),'malla':set()}[kind]
        check(set(o)&{'radio','tamano','altura','largo'}==fields,f'{name}: dimensiones requeridas {fields}')
        if kind not in ('freecad','malla'):
            check(not set(o)&{'archivo','piezas','tolerancia','pivote'},name+': propiedades exclusivas de FreeCAD')
        if set(o)&{'masa','friccion','rebote','colision'}:
            check(d['version']==7 and 'masa' in o,name+': física requiere version=7 y masa')
            check('padre' not in o and 'velocidad' not in o,name+': cuerpo físico requiere raíz sin velocidad angular')
            shape=o.get('colision')
            if kind=='grupo':
                vec(shape,.001)
                dims=shape
            else:
                check(shape is None and 'colision' not in o and kind in ('esfera','caja','cilindro','capsula'),name+': usá una primitiva o grupo con colision')
                if kind=='caja':
                    dims=o.get('tamano')
                    vec(dims,.001)
                else:
                    dims=[num(o['radio'],.001),num(o.get('altura',o.get('largo',1)),.001)]
            idx=len(bodies)*4
            bodies.append(dict(kind=kind,size=[scale*x for x in dims],
                pos=o.get('pos',[0,0,0]),rot=o.get('rot',[0,0,0]),mass=num(o['masa'],0,10000),
                friction=num(o.get('friccion',.5),0,1),bounce=num(o.get('rebote',.2),0,1)))
            lines[-1]=f'Frame {v}=Frame(gtPose[{idx}],mat3(gtPose[{idx+1}],gtPose[{idx+2}],gtPose[{idx+3}]),{scale});'
        if kind!='grupo':
            material=o.get('material')
            if kind=='malla' and material is None:mid=200
            else:
                check(isinstance(material,str) and material in ids,f'{name}: falta material {material}')
                mid=ids[material]
            if kind=='freecad':
                file=o.get('archivo')
                check(isinstance(file,str) and file.lower().endswith('.fcstd'),name+': falta archivo .FCStd')
                source=(origins[name]/file).resolve()
                check(source.is_file(),f'{name}: no existe {source}')
                parts=o.get('piezas',[])
                check(isinstance(parts,list) and all(isinstance(k,str) and k and not k.startswith('-') for k in parts),name+': piezas inválidas')
                pivot=o.get('pivote','origen')
                pivots=['origen','centro','base']
                check(pivot in pivots,name+': pivote desconocido')
                key=(source,tuple(parts),num(o.get('tolerancia',.1),.0001,100))
                slot=assets.setdefault(key,len(assets))
                lines.append(f'cadHit({v},{slot},{pivots.index(pivot)},{mid});')
            elif kind=='malla':
                check(not set(o)&{'piezas','tolerancia'},name+': propiedades exclusivas de FreeCAD')
                file=o.get('archivo')
                check(isinstance(file,str) and Path(file).suffix.lower() in ('.obj','.gltf','.glb'),name+': se requiere OBJ, glTF o GLB')
                source=(origins[name]/file).resolve()
                check(source.is_file(),f'{name}: no existe {source}')
                pivot=o.get('pivote','origen')
                pivots=['origen','centro','base','auto']
                check(pivot in pivots,name+': pivote desconocido')
                slot=assets.setdefault((source,None,None),len(assets))
                if mid==200:native.add(slot)
                lines.append(f'cadHit({v},{slot},{pivots.index(pivot)},{mid});')
            elif kind=='caja': size=vec(o['tamano'],.0001)
            else: size=vec([num(o['radio'],.0001),num(o.get('altura',o.get('largo',1)),.0001),1])
            if kind not in ('freecad','malla'):lines.append(f'primitive({v},{size},{["esfera","caja","cilindro","capsula"].index(kind)},{mid});')
        else:check('material' not in o,'Los grupos no llevan material')
        visiting.remove(name);done[name]=v
        return v
    for name in objs:build(name)
    check(lines or any(k in d for k in ['vaso','androide','mesa']),'Escena vacía')
    params=dict(TABLE_ID=ids.get(table.get('material'),0),EYE=eyeGL,TARGET=targetGL,FOV=num(cam.get('campo',32),5,130),ORBIT=num(cam.get('orbita',0)),
                HAS_TABLE='mesa' in d,HAS_GLASS='vaso' in d,HAS_ROBOT='androide' in d,
                ACTION=active,PERIOD=duration,GLASS_POS=baseGL,TABLE_EDGE=num(table.get('borde',-3.38)),
                TABLE_TINT=rgb(table.get('color','#ffffff')),BOT_TINT=rgb(bot.get('color','#dae2e7')),
                BACK_COLOR=rgb(env.get('color','#112034')),FLAT=fondo=='color')
    src=(ROOT/'scene.frag').read_text(encoding='utf8')
    for label,file in [('ROBOT','robot.glsl'),('GEOMETRY','objetos.glsl'),('PBR','pbr.glsl')]:
        src=src.replace('@'+label+'@',(ROOT/file).read_text(encoding='utf8'))
    check('fisica' not in d or bodies,'La sección fisica requiere cuerpos con masa')
    if bodies:
        check(len(bodies)<=32 and round(duration*fps)<=30000,'Máximo 32 cuerpos y 30000 cuadros físicos')
        src=src.replace('void objects(){',f'uniform vec3 gtPose[{4*len(bodies)}];\nvoid objects(){{')
    if assets:
        src=src.replace('void objects(){',(ROOT/'cad.glsl').read_text(encoding='utf8')+'\nvoid objects(){')
    for key,value in params.items():
        src=src.replace('@'+key+'@',str(value).lower())
    src=src.replace('@OBJECTS@','\n'.join(lines)).replace('@MATERIALS@','\n'.join(props))
    if 'robot_gt' in d:src=robot_gt.shader(src,ids,blinks)
    check('@' not in src,'Plantilla incompleta')
    return src,dict(physics=dict(config,bodies=bodies) if bodies else None,native=native,maps=list(maps),assets=list(assets),duration=duration,fps=fps,panorama=panorama,water=water,glass='vaso' in d,
        uniforms=dict(rotation=num(env.get('giro',25)),ev=num(env.get('ev',-1),-20,20),
        backdrop=int(fondo=='hdri'),aperture=num(cam.get('apertura',0),0,10),focus=num(cam.get('foco',0),0),gi=num(env.get('gi',0),0,1)))
