"""Robot GT. Componente local de escenas TOML v7."""
from escena import ROOT, load, keys, check, num, vec

ART=ROOT/'ideas'/'Mascota'
def personaje(cfg,duration):
    keys(cfg,'pos rot escala claves accion mirada parpadeos','robot_gt')
    action=cfg.get('accion','reposo')
    check(action in ('reposo','caminar'),'robot_gt: accion debe ser reposo o caminar')
    gaze=cfg.get('mirada',[0,-12,2])
    vec(gaze)
    times=cfg.get('parpadeos',[1.36,3.97,4.28,7.3,10.76])
    check(isinstance(times,list) and len(times)<=32,'robot_gt: hasta 32 parpadeos')
    times=[num(t,0,3600) for t in times]
    data=load(ROOT/'Bipedo.gt')
    root={k:cfg[k] for k in ('pos','rot','escala','claves') if k in cfg}
    root['tipo']='grupo'
    parts={'GT':root}
    mats={'GT_'+n:m for n,m in data['materiales'].items()}
    for n,o in data['objetos'].items():
        if n.startswith(('marca','ojo')) or n=='linea':continue
        if n in ('cara','cabeza','orejaI','orejaD'):
            o['padre']='rostro'
            o['pos'][1]-=.86
        if n=='cara':o['tamano']=[.224,.30,.622]
        if n=='panel':o['tamano']=[.066,.215,.407]
        if n=='estado':o['tamano']=[.048,.042,.246]
        if action=='reposo':
            o.pop('claves',None)
            if n=='avance':o['pos']=[0,0,0]
            if n=='torso':o['rot']=[0,0,-2]
            if n=='cadera':o['pos']=[0,1.276,0]
            s=1 if n.endswith('D') else -1
            if n.startswith('paso'):o.update(pos=[.07*s,.145,.234*s],rot=[0,-8*s,0])
            if n.startswith('hombro'):o['rot']=[-9*s,0,-4+4*s]
            if n in ('pieD','pieI'):o['pos']=[0,0,0]
        else:
            check(duration>=.1,'robot_gt: caminar requiere al menos 0.1 s')
            for k in o.get('claves',[]):k['t']=min(duration,k['t']/data['duracion']*duration)
        o['padre']='GT_'+o['padre'] if 'padre' in o else 'GT'
        if 'ik' in o:o['ik']['objetivo']='GT_'+o['ik']['objetivo']
        if 'material' in o:o['material']='GT_'+o['material']
        parts['GT_'+n]=o
    parts['GT_rostro']=dict(tipo='grupo',padre='GT_torso',pos=[0,.86,0],rot=gaze)
    for s in (-1,1):
        for mat,z,r,h in [('plata',.379,.086,.016),('negro',.390,.056,.012),('led',.397,.029,.008)]:
            parts[f'GT_{s}_{mat}']=dict(tipo='cilindro',padre='GT_rostro',material='GT_'+mat,
                                      pos=[0,0,z*s],rot=[90,0,0],radio=r,altura=h)
    return dict(materiales=mats,objetos=parts),times

def shader(src,ids,times):
    face=ids['GT_visor']
    first=ids['GT_oro']
    last=ids['GT_led']
    eye=(ART/'ojos.glsl').read_text()
    blink='0.'
    for t in times:blink=f'max({blink},blinkGT(t,{t}))'
    eye=eye[:eye.index('    float closed=')]+'    float closed='+blink+';\n'+eye[eye.index('    vec2 uv='):]
    marker='vec3 materialColor(vec3 p,vec3 d){'
    src=src.replace(marker,eye+'\n'+marker+f'\n    if(mat=={face})return pantallaGT(d);')
    geom=(ART/'empalmes.glsl').read_text().replace('boxHit','boxGT').replace('cylinderHit','cylinderGT')
    for n,key in [(10,'oro'),(11,'negro'),(13,'visor')]:
        geom=geom.replace('id=='+str(n),'id=='+str(ids['GT_'+key]))
    geom=geom.replace('radius=.083','radius=.083*objectGTScale').replace('radius=.113','radius=.113*objectGTScale').replace('radius=.024','radius=.024*objectGTScale')
    geom=geom.replace('size.y>.2','size.y>.2*objectGTScale').replace('size.x<.04','size.x<.04*objectGTScale').replace('min(.014,','min(.014*objectGTScale,')
    src=src.replace('void primitive(Frame','float objectGTScale;\n'+geom+'\nvoid primitive(Frame')
    src=src.replace('if(kind==1)boxHit(dim*.5,id);',f'''bool mascota=id>={first} && id<={last};
    objectGTScale=obj.scale;
    if(kind==1){{if(mascota)boxGT(dim*.5,id);else boxHit(dim*.5,id);}}''')
    src=src.replace('if(kind==2)cylinderHit(dim.x,.5*dim.y,id);','if(kind==2){if(mascota)cylinderGT(dim.x,.5*dim.y,id);else cylinderHit(dim.x,.5*dim.y,id);}')
    return src.replace('return key+ambient+spec*envF*(1.-.50*rough)+base*emit;',f'''if(mat>={first} && mat<={last}){{
        spec=spec/(1.+spec*.27);
        float wrap=.5+.5*dot(n,normalize(vec3(.8,.65,.42)));
        return key*.57+ambient+spec*envF*(1.-.50*rough)+base*emit+base*wrap*.33;
    }}
    return key+ambient+spec*envF*(1.-.50*rough)+base*emit;''')
