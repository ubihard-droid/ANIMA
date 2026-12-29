"""Pruebas de la cinematica inversa. ANIMA_TEST_GPU=1 para probar el GLSL."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from escena import ROOT, compile_scene
from servidor_mcp import call

class TestIK(unittest.TestCase):
    def test_ejemplo(self):
        path=ROOT/'BrazoIK.gt'
        src,_=compile_scene(path)
        self.assertIn('solveIK(n',src)
        for scene in (path.name,path.read_text()):
            self.assertIn('144 cuadros',call('validar_escena',{'escena':scene})[0]['text'])

    def test_invalidos(self):
        demo=(ROOT/'BrazoIK.gt').read_text()
        for old,new in [('brazo=2','brazo=0'),('polo=[0,1,0]','polo=[0,0,0]'),
                        ('objetivo="punto"','objetivo="robot"'),
                        ('objetivo="punto"','objetivo="muneca"'),
                        ('objetivo="punto"','objetivo="ausente"'),
                        ('tramo="punta"','tramo="otro"'),
                        ('padre="robot"','padre="base"')]:
            with self.subTest(new=new),self.assertRaises(ValueError):
                call('validar_escena',dict(escena=demo.replace(old,new)))

    @unittest.skipUnless(os.getenv('ANIMA_TEST_GPU')=='1','requiere GPU')
    def test_gpu(self):
        code=(ROOT/'objetos.glsl').read_text(encoding='utf8')
        shader='#version 330 compatibility\n'+code[code.index('struct Frame'):code.index('void candidate')]+"""
void main(){
    int i=int(gl_FragCoord.x);
    int j=int(gl_FragCoord.y);
    Frame root=Frame(vec3(1,2,3),angles(vec3(30,10,40)),1.5);
    float a=j%3==0 ? 1.0 : 2.0;
    float b=j%3==1 ? 1.0 : 2.0;
    float d=float(i)/64.0;
    vec3 dir=i==0 ? root.r[0] : (j<3 ? root.r[1] : normalize(vec3(1,-2,3)));
    vec3 goal=root.p+dir*d*root.scale;
    Frame arm,fore,tip;
    solveIK(root,goal,a,b,vec3(0,1,0),arm,fore,tip);
    vec3 expected=root.p+dir*clamp(d,abs(a-b),a+b)*root.scale;
    bool valid=distance(expected,tip.p)<0.0001 &&
        abs(distance(arm.p,fore.p)-a*root.scale)<0.0001 &&
        abs(distance(fore.p,tip.p)-b*root.scale)<0.0001 &&
        abs(determinant(arm.r)-1.)<0.0001 && abs(determinant(fore.r)-1.)<0.0001;
    gl_FragColor=valid ? vec4(1) : vec4(0);
}
"""
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.frag'
            path.write_text(shader,encoding='utf8')
            result=subprocess.run([ROOT/'ANIMA-GPU.exe',path,'320','6','1','24','0','-','-','-'],
                                  cwd=ROOT,stdout=subprocess.PIPE,check=True)
            self.assertEqual(len(result.stdout),320*6*3)
            self.assertEqual(result.stdout.count(255),len(result.stdout))

if __name__=='__main__':
    unittest.main()
