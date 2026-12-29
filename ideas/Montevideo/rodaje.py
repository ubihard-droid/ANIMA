from pathlib import Path
import sys,runpy,re
folder=Path(__file__).resolve().parent
root=folder.parents[1]
sys.path.insert(0,str(root))
import escena
original=escena.compile_scene
def film(path):
    src,meta=original(path)
    meta.update(duration=12,maps=[folder/f'fachada{i}.png' for i in range(4)]+[folder/'inventos.png'])
    start=src.index('Frame n0=child(')
    src=src[:start]+src[src.index('Frame n14=child('):]
    src=src.replace('void objects(){',(folder/'recorrido.glsl').read_text()+'\nvoid objects(){')
    src=re.sub(r'(Frame n\d+=)(child\(base,.*?\));',r'\1around(\2);',src)
    src=src.replace('vec3 outside(',(folder/'calle.glsl').read_text()+'\nvec3 outside(')
    src=src.replace('if(HAS_TABLE && d.y<-.0001)','if(false)')
    src=src.replace('if(h.t>1e4)return c+weight*outside(o+glass,d,j);','if(h.t>1e4)return c+weight*streetMV(o+glass,d);')
    src=src[:src.index('        tm=t;')]+"""
        tm=mod(t,4.5);
        offsetX=(floor(t/4.5)*4.5-6.)*.9066666667+2.04;
        travel=(t-6.)*.9066666667;
        float heading;
        vec3 actor=route(travel,heading);
        float turn=smoothstep(1.5,10.5,t);
        float az=mix(.39,-1.23,turn);
        float rise=smoothstep(7.,12.,t);
        vec3 o=actor+vec3(6.1*sin(az),2.3+3.5*rise+2.6*(1.-smoothstep(0.,4.,t)),6.1*cos(az));
        vec3 target=actor+vec3(0.,1.76,0.);
        float dist=length(target-o);
"""+src[src.index('        vec3 f=normalize(target-o);'):]
    src=src.replace('radians(20.0*.5)','radians(42.0*.5)')
    src=src.replace('void objects(){',(folder/'decor.glsl').read_text()+'\nvoid objects(){decorMV();')
    src=src.replace('vec3 materialColor(vec3 p,vec3 d){',"""vec3 materialColor(vec3 p,vec3 d){
    if(mat>=31 && mat<=35){
        vec3 base=mat==31?vec3(.58,.19,.085):mat==32?vec3(.085,.24,.067):mat==33?vec3(.17,.35,.058):vec3(.032,.045,.059);
        if(mat==35)return vec3(1.6,.82,.25);
        return base*(.42+.89*max(0.,dot(norm,sunDir))+.14*norm.y);
    }
    """)
    return src,meta
escena.compile_scene=film
sys.argv.insert(1,str(root/'Bipedo.gt'))
runpy.run_path(str(root/'render.py'),run_name='__main__')
