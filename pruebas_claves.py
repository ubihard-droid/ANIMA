import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from escena import compile_scene, ROOT
from servidor_mcp import call

class Claves(unittest.TestCase):
    def compile_text(self, body):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'test.gt'
            path.write_text('version=7\nduracion=5\n[objetos.a]\ntipo="grupo"\n'+body)
            return compile_scene(path)[0]

    def test_curvas(self):
        src=self.compile_text('claves=[{t=1,pos=[1,2,3],curva="lineal"},{t=2,rot=[0,90,0]}]')
        self.assertIn('clamp((tm-0.0)/(1.0-0.0)',src)
        self.assertIn('smoothstep(1.0,2.0,tm)',src)

    def test_invalidas(self):
        for value in ('[]','1','[{t=1}]','[{t=0,pos=[0,1,2]}]',
                      '[{t=1,pos=[1]}]','[{t=6,rot=[0,1,2]}]',
                      '[{t=1,pos=[1,2,3]},{t=1,rot=[0,0,0]}]',
                      '[{t=1,pos=[0,1,2],curva="otra"}]',
                      '[{t=1,pos=[1,2,3]}]\nmasa=1',
                      '[{t=1,pos=[1,2,3]}]\nvelocidad=[0,1,2]'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.compile_text('claves='+value)

    def test_mcp(self):
        scene=(ROOT/'Cinematica.gt').read_text()
        for name in (scene,'Cinematica.gt'):
            self.assertIn('120 cuadros',call('validar_escena',dict(escena=name))[0]['text'])
