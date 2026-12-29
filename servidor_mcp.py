"""ANIMA. Servidor MCP por stdio, sin dependencias externas para Python 3.11+."""
import base64,json,struct,subprocess,sys,tempfile,tomllib,uuid,zlib
from pathlib import Path
import os,re
from escena import ROOT,compile_scene
from catalogo import CATALOGO,cargar

EXAMPLES={p.name for p in ROOT.glob("*.gt")}
SCENE={"type":"string","description":"Identificador idea-... de crear_escena, identificador de biblioteca, nombre .gt de la lista o texto TOML completo de una escena autónoma con primitivas."}
FRAME={"type":"integer","minimum":0,"maximum":29999,"default":0}
def tool(name,description,props):
    return dict(name=name,description=description,inputSchema=dict(type="object",properties=props,
                required=["escena"] if props else [],additionalProperties=False))
TOOLS=[
 tool("listar_escenas","Listá escenas y obtené una plantilla editable.",{}),
 tool("validar_escena","Comprobá la sintaxis y los datos sin renderizar.",{"escena":SCENE}),
 tool("crear_escena","Guardá una nueva escena autónoma en TOML. Pedí antes la plantilla a listar_escenas. Devuelve un identificador reutilizable.",{"escena":SCENE}),
 tool("exportar_video","Render local a MP4. Elegí una escena o usá una idea creada antes. Devuelve una ruta local. Sin audio salvo ambiente opcional de cine/bruma.",{
     "escena":SCENE,"cuadro":FRAME,"cuadros":{"type":"integer","minimum":1,"maximum":1440},
     "resolucion":{"type":"string","enum":["360p","720p","1080p"],"default":"720p"},
     "ambiente":{"type":"boolean","default":False}}),
 tool("renderizar","Generá una vista PNG de 640 × 360 y guardá el TOML nuevo. Para escenas importadas se requieren sus dependencias.",{"escena":SCENE,"cuadro":FRAME})]
GUIDE="""Escribí TOML v7. duracion se expresa en segundos. Para animar usá velocidad=[0,45,0] en grados/s en el objeto o bien orbita en camara. En v7, claves=[{t=1,pos=[1,0,0],rot=[0,90,0]}] en objetos sin masa ni velocidad, o claves=[{t=1,desplazamiento=[1,0,0]}] en camara. Hasta 16 claves, tiempos crecientes en segundos desde la pose inicial, curva="suave" o "lineal". Para IK 3D en un grupo v7 sin masa: ik={objetivo="punto",brazo=2,antebrazo=1.6,polo=[0,1,0]}. Definir punto como objeto independiente. En hijos del grupo usar tramo="brazo", "antebrazo" o "punta", con eje local +X. Ver BrazoIK.gt, Bipedo.gt y Terreno.gt. Para la mascota de marca, RobotGT.gt o RobotGT-Marcha.gt. En TOML v7 se admite [robot_gt] con accion="reposo" o "caminar", pos, rot, escala, mirada y parpadeos en segundos. Posiciones [x,y,z], con Y vertical. Tipos: esfera (radio), caja (tamano=[x,y,z]), cilindro (radio, altura), capsula (radio, largo) y grupo (sin material). Usá padre para vincular objetos. Materiales con color hexadecimal, metal y rugosidad de 0 a 1. Sin archivos ni código externo. Elegí crear_escena, renderizar y exportar_video en ese orden. Para la escena de la caminante usá cine/bruma."""
TEMPLATE="""version=7
duracion=4
fps=24
[camara]
desde=[4,3,9]
hacia=[0,1,0]
orbita=15
[mesa]
[materiales.azul]
color="#169EE4"
metal=0.5
[objetos.bola]
tipo="esfera"
radio=1
pos=[0,1,0]
material="azul"
"""
def text(s):
    return dict(type="text",text=s)

def png(raw,w,h):
    if len(raw)!=w*h*3:raise ValueError("Imagen incompleta")
    def chunk(k,data):
        return struct.pack(">I",len(data))+k+data+struct.pack(">I",zlib.crc32(k+data))
    rows=b''.join(b'\0'+raw[i:i+w*3] for i in range(0,len(raw),w*3))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))
            +chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))

def check_inline(data):
    if isinstance(data,dict):
        for key,val in data.items():
            if key in {'archivo','biblioteca','masa','fisica','vaso','androide'} or key.startswith('mapa_'):
                raise ValueError('Usá primitivas sin referencias externas, física ni personajes en escenas nuevas.')
            check_inline(val)
    elif isinstance(data,list):
        for val in data:check_inline(val)

def preview(folder,path,src,meta,frame):
    out=folder/'vista.png'
    cmd=[sys.executable,ROOT/'render.py',path,out,'--width','640','--height','360','--start',str(frame),'--samples','6']
    subprocess.run(cmd,check=True,cwd=ROOT,stdout=subprocess.DEVNULL,timeout=240)
    return out.read_bytes()

def outputs():
    folder=ROOT/'Salidas'
    folder.mkdir(exist_ok=True)
    if folder.resolve()!=folder:
        raise ValueError('Carpeta de salida no válida')
    return folder

def export_video(args,scene,path,folder,frame,count,fps):
    sizes={'360p':(640,360),'720p':(1280,720),'1080p':(1920,1080)}
    label=args.get('resolucion','720p')
    length=args.get('cuadros',count-frame)
    sound=args.get('ambiente',False)
    if not isinstance(label,str) or label not in sizes:
        raise ValueError('Resolución no admitida')
    if type(length)!=int or not 1<=length<=1440 or length+frame>count:
        raise ValueError('Revisá el tramo solicitado. Hasta 1440 cuadros por llamada.')
    if type(sound)!=bool or (sound and scene!='cine/bruma'):
        raise ValueError('El ambiente solo está disponible para cine/bruma')
    w,h=sizes[label]
    movie=folder/'toma.mp4'
    source=scene if scene in CATALOGO else path
    cmd=[sys.executable,ROOT/'render.py',source,movie,'--width',str(w),'--height',str(h),
         '--start',str(frame),'--frames',str(length)]
    subprocess.run(cmd,cwd=ROOT,stdout=subprocess.DEVNULL,check=True)
    if sound:
        wav=folder/'pasos.wav'
        exe=os.environ.get('GT_AUDIO_PYTHON')
        exe=exe or sys.executable
        subprocess.run([exe,ROOT/'biblioteca/cine/bruma_ambiente.py',wav],check=True,stdout=subprocess.DEVNULL)
        dubbed=folder/'con-ambiente.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-i',movie,'-ss',str(frame/fps),'-i',wav,
                        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k',
                        '-t',str(length/fps),'-movflags','+faststart',dubbed],check=True,stdout=subprocess.DEVNULL)
        movie=dubbed
    dest=outputs()/(uuid.uuid4().hex+'.mp4')
    movie.rename(dest)
    if scene not in CATALOGO and scene not in EXAMPLES:
        dest.with_suffix('.gt').write_text(scene,encoding='utf8')
    return [text(str(dest)),text(f'{w} x {h}, {length} cuadros a {fps} fps')]

def call(name,args):
    spec=next((t for t in TOOLS if t['name']==name),None)
    if not spec or not isinstance(args,dict) or args.keys()-spec['inputSchema']['properties'].keys():
        raise ValueError("Herramienta o argumentos desconocidos")
    if name=='listar_escenas':
        return [text(', '.join(sorted(EXAMPLES | set(CATALOGO)))+'\n'+GUIDE+'\nTambién podés usar Turbofan.gt y Pizarra.gt. Consultá ideas/Turbofan/README.md.\nPlantilla editable\n'+TEMPLATE)]
    scene=args.get('escena')
    if not isinstance(scene,str) or len(scene)>24000:raise ValueError("Falta escena o supera 24000 caracteres")
    if name=='crear_escena' and (scene in CATALOGO or scene in EXAMPLES or scene.startswith('idea-')):
        raise ValueError('Mandá el texto TOML de la escena nueva')
    if re.fullmatch('idea-[0-9a-f]{32}',scene):
        saved=outputs()/(scene+'.gt')
        if not saved.is_file() or saved.resolve()!=saved or saved.stat().st_size>96000:
            raise ValueError('Idea no disponible')
        scene=saved.read_text(encoding='utf8')
        if len(scene)>24000 or scene in CATALOGO or scene in EXAMPLES:
            raise ValueError('Contenido de idea no válido')
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        folder=Path(temp)
        if scene in CATALOGO:
            src,fps,count=cargar(scene)
        else:
            if scene in EXAMPLES:
                path=ROOT/scene
            else:
                check_inline(tomllib.loads(scene))
                path=folder/'idea.gt'
                path.write_text(scene,encoding='utf8')
            raw=path.read_text(encoding='utf-8-sig')
            if 'raster' in raw and 'raster' in (doc:=tomllib.loads(raw)):
                from raster_anima import validar
                fps,count,_=validar(doc)
                src,meta=None,None
            else:
                src,meta=compile_scene(path)
                count=max(1,round(meta['fps']*meta['duration']))
                fps=meta['fps']
        if name=='crear_escena':
            uid='idea-'+uuid.uuid4().hex
            saved=outputs()/(uid+'.gt')
            with saved.open('x',encoding='utf8') as file:file.write(scene)
            return [text(uid),text(str(saved)),text(f'{count} cuadros a {fps} fps')]
        if name=='validar_escena':return [text(f"Escena válida. {count} cuadros a {fps} fps.")]
        frame=args.get('cuadro',0)
        if type(frame)!=int or not 0<=frame<min(count,30000):raise ValueError("Cuadro fuera de rango")
        if name=='exportar_video':
            return export_video(args,scene,None if scene in CATALOGO else path,folder,frame,count,fps)
        if scene in CATALOGO:
            shader=folder/'vista.frag'
            shader.write_text(src,encoding='utf8')
            cmd=[ROOT/'ANIMA-GPU.exe',shader,'640','360','1',str(fps),str(frame),'-','-','-']
            data=png(subprocess.check_output(cmd,cwd=ROOT,timeout=120),640,360)
        else:
            data=preview(folder,path,src,meta,frame)
        target=outputs()
        dest=target/(uuid.uuid4().hex+'.png')
        dest.write_bytes(data)
        if scene not in EXAMPLES and scene not in CATALOGO:dest.with_suffix('.gt').write_text(scene,encoding='utf8')
        return [text(str(dest)),dict(type='image',mimeType='image/png',data=base64.b64encode(data).decode())]

def dispatch(msg):
    method=msg['method']
    params=msg.get('params',{})
    if method=='initialize':
        versions=('2025-11-25','2025-06-18','2025-03-26','2024-11-05')
        version=params.get('protocolVersion')
        return dict(protocolVersion=version if version in versions else versions[0],
                    capabilities={'tools':{'listChanged':False}},serverInfo={'name':'ANIMA','version':'8.0.0-alpha.4'})
    if method=='ping':return {}
    if method=='tools/list':return dict(tools=TOOLS)
    if method=='tools/call':
        try:return dict(content=call(params['name'],params.get('arguments',{})),isError=False)
        except Exception as e:return dict(content=[text(str(e))],isError=True)
    raise LookupError(method)

def main():
    for line in sys.stdin.buffer:
        reply=dict(jsonrpc='2.0',id=None)
        try:
            msg=json.loads(line)
            if not isinstance(msg,dict) or msg.get('jsonrpc')!='2.0' or not isinstance(msg.get('method'),str):
                raise ValueError("Solicitud inválida")
            if 'id' not in msg:continue
            reply['id']=msg['id']
            reply['result']=dispatch(msg)
        except json.JSONDecodeError:reply['error']=dict(code=-32700,message='JSON inválido')
        except LookupError:reply['error']=dict(code=-32601,message='Método desconocido')
        except Exception as e:reply['error']=dict(code=-32600,message=str(e))
        print(json.dumps(reply,ensure_ascii=True),flush=True)
if __name__=='__main__':main()
