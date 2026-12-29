"""Variante de identidad visual. Ejecutar como proceso independiente."""
from pathlib import Path
import re,sys,runpy
folder=Path(__file__).resolve().parent
root=folder.parents[1]
sys.path.insert(0,str(root))
import escena
compile_base=escena.compile_scene
street='--calle' in sys.argv
if street:sys.argv.remove('--calle')
def mascota(path):
    src,meta=compile_base(path)
    names=list(escena.load(path)['objetos'])
    def node(name):return 'n'+str(names.index(name))
    def primitive(name,size):
        nonlocal src
        src,n=re.subn(r'primitive\('+node(name)+r',vec3\([^)]+\)',f'primitive({node(name)},vec3({size})',src)
        assert n==1
    primitive('cara','.224,.30,.622')
    primitive('panel','.066,.215,.407')
    primitive('estado','.048,.042,.246')
    for side in 'DI':
        src=re.sub('primitive\\('+node('ojo'+side)+r',.*?;','',src)
    src=src[:src.index('void boxHit(')]+(folder/'empalmes.glsl').read_text()+src[src.index('void primitive('):]
    src=src.replace('vec3 materialColor(vec3 p,vec3 d){',(folder/'ojos.glsl').read_text()+"""
vec3 materialColor(vec3 p,vec3 d){
    if(mat==13)return pantallaGT(d);
""")
    torso=node('torso')
    head='Frame '+node('cabeza')+'='
    if street:
        mood='vec3(0.,-24.*smoothstep(2.,3.7,view.z)+24.*smoothstep(7.,9.,view.z),5.)'
    else:
        mood='vec3(4.*sin(view.z*1.4),-25.*smoothstep(.54,1.45,view.z)+14.*smoothstep(4.1,5.3,view.z),2.-8.*exp(-pow(abs(view.z-3.95)/.29,2.)))'
    src=src.replace(head,f"""Frame giro=child({torso},vec3(0,.86,0),{mood},1.);
    Frame cabezaGT=child(giro,vec3(0,-.86,0),vec3(0),1.);
    {head}""")
    for name in ('cabeza','cara','orejaD','orejaI'):
        prefix='Frame '+node(name)+'=child('
        src=src.replace(prefix+torso+',',prefix+'cabezaGT,')
    for sign in ('','-'):
        k=src.index('Frame cabezaGT=')
        k=src.index(';',k)+1
        src=src[:k]+f"""
    primitive(child(cabezaGT,vec3(0,.86,{sign}.379),vec3(90,0,0),1.),vec3(.086,.016,1),2,12);
    primitive(child(cabezaGT,vec3(0,.86,{sign}.390),vec3(90,0,0),1.),vec3(.056,.012,1),2,11);
    primitive(child(cabezaGT,vec3(0,.86,{sign}.397),vec3(90,0,0),1.),vec3(.029,.008,1),2,14);
    """+src[k:]
    src=src.replace('return key+ambient+spec*envF*(1.-.50*rough)+base*emit;',"""
    spec=spec/(1.+spec*.27);
    vec3 soft=normalize(vec3(.8,.65,.42));
    float wrap=.5+.5*dot(n,soft);
    return key*.57+ambient+spec*envF*(1.-.50*rough)+base*emit+base*wrap*.33;
    """)
    if not street:
        for sign,side in ((1,'D'),(-1,'I')):
            for name,offset,turn in [
                ('paso'+side,[.07*sign,.145,.234*sign],[0,-8*sign,0]),
                ('hombro'+side,[0,.44,.444*sign],[sign*-9,0,-4+4*sign])]:
                vec=lambda v:'vec3('+','.join(map(str,v))+')'
                rule=r'(Frame '+node(name)+r'=child\(\w+,).*?;'
                src,n=re.subn(rule,lambda m:m[1]+vec(offset)+','+vec(turn)+',1.);',src)
                assert n==1
        src=re.sub(r'Frame n15=child\(n14,.*?;', 'Frame n15=child(n14,vec3(0,1.276,0),vec3(0),1.);',src)
        src=src.replace('vec3(0.0,0.0,-6.0)','vec3(0.0,0.0,-2.0)')
        meta.update(duration=6,fps=30)
        src=src[:src.index('Frame n0=child(')]+src[src.index('Frame n14=child('):]
        src=src[:src.index('        tm=t;')]+"""
        tm=2.25;
        float wide=smoothstep(2.35,5.82,t);
        float az=.63-.32*smoothstep(0.,3.,t)+.16*wide;
        vec3 target=vec3(.14,mix(2.2,1.33,wide),0);
        vec3 o=target+vec3(cos(az),.112+.042*wide,sin(az))*mix(2.36,8.65,wide);
        float dist=length(target-o);
"""+src[src.index('        vec3 f=normalize(target-o);'):]
        src=src.replace('if(HAS_TABLE && d.y<-.0001)','if(false)')
        src=src.replace('if(h.t>1e4)return c+weight*outside(o+glass,d,j);',"""
        if(h.t>1e4){
            vec2 uv=(gl_FragCoord.xy-.5*view.xy)/view.y;
            vec3 bg=mix(vec3(.003,.007,.018),vec3(.046,.113,.201),exp(-dot(uv,uv)*2.6));
            if(d.y<-.00001){
                vec2 q=(o+glass-d*(o.y+glass.y)/d.y).xz;
                bg*=1.-.85*exp(-dot(q,q)*2.);
            }
            return bg;
        }
        """)
    return src,meta
escena.compile_scene=mascota
if street:
    runpy.run_path(str(folder.parent/'Montevideo'/'rodaje.py'),run_name='__main__')
else:
    sys.argv.insert(1,str(root/'Bipedo.gt'))
    runpy.run_path(str(root/'render.py'),run_name='__main__')
