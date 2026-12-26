"""Prueba de extremo a extremo. Ejecutar desde la raíz de ANIMA en Windows."""
import json, subprocess as sp, sys
from pathlib import Path
from servidor_mcp import TEMPLATE

def run():
    proc=sp.Popen([sys.executable,'servidor_mcp.py'],stdin=sp.PIPE,stdout=sp.PIPE)
    def rpc(method,params):
        req={'jsonrpc':'2.0','method':method,'params':params}
        if not method.startswith('notifications/'):
            req['id']=1
        proc.stdin.write(json.dumps(req).encode()+b'\n')
        proc.stdin.flush()
        if 'id' in req:
            return json.loads(proc.stdout.readline())['result']
    def call(name,error=False,**args):
        reply=rpc('tools/call',dict(name=name,arguments=args))
        assert reply['isError']==error,reply['content'][0]
        return reply['content'][0]['text']
    try:
        print(rpc('initialize',dict(protocolVersion='2025-06-18',clientInfo=dict(name='local',version='1'),capabilities={})))
        rpc('notifications/initialized',{})
        assert len(rpc('tools/list',{})['tools'])==5
        assert 'cine/bruma' in call('listar_escenas')
        idea=call('crear_escena',escena=TEMPLATE)
        assert idea.startswith('idea-')
        assert '96 cuadros' in call('validar_escena',escena=idea)
        png=Path(call('renderizar',escena=idea,cuadro=14))
        assert png.read_bytes().startswith(b'\x89PNG')
        for scene,frame,sound in [(idea,0,False),('cine/bruma',120,'--audio' in sys.argv)]:
            path=call('exportar_video',escena=scene,cuadro=frame,cuadros=12,resolucion='360p',ambiente=sound)
            streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',path]))['streams']
            assert int(streams[0]['nb_frames'])==12 and len(streams)==1+int(sound)
            print(scene,path)
        call('crear_escena',error=True,escena='biblioteca=["privado.gtlib"]')
        call('exportar_video',error=True,escena=idea,cuadros=97)
        call('exportar_video',error=True,escena=idea,cuadros=-1)
        call('exportar_video',error=True,escena=idea,ambiente=True)
        call('exportar_video',error=True,escena='../otro.gt')
        print('MCP OK')
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)

if __name__=='__main__':
    run()
