"""Prueba opcional con el SDK Python mcp como cliente externo."""
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from pathlib import Path
import asyncio,sys,base64
from servidor_mcp import TEMPLATE
async def main():
    params=StdioServerParameters(command=sys.executable,args=[str(Path(__file__).with_name('servidor_mcp.py').resolve())])
    async with stdio_client(params) as conn, ClientSession(*conn) as client:
        print((await client.initialize()).serverInfo)
        tools=await client.list_tools()
        assert {'listar_escenas','validar_escena','renderizar','crear_escena','exportar_video'} == {t.name for t in tools.tools}
        print((await client.call_tool('listar_escenas',{})).content[0].text)
        for scene in ['Planetario.gt',TEMPLATE,TEMPLATE.replace('169EE4','FF5800')]:
            val=await client.call_tool('validar_escena',{'escena':scene})
            assert not val.isError,val.content
            result=await client.call_tool('renderizar',{'escena':scene})
            assert not result.isError,result.content[0]
            data=base64.b64decode(result.content[1].data)
            assert data.startswith(b'\x89PNG') and Path(result.content[0].text).read_bytes()==data
            print(result.content[0].text)
        for s in ['../privado.gt','biblioteca=["fuera.gtlib"]','version=7\n[entorno]\narchivo="fuera.hdr"']:
            assert (await client.call_tool('validar_escena',{'escena':s})).isError
        print('MCP OK')
if __name__=='__main__':asyncio.run(main())
