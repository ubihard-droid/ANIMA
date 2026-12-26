import unittest, tempfile, subprocess, sys, os
from pathlib import Path
from escena import compile_scene,ROOT
from contextlib import contextmanager

@contextmanager
def temp_gt(text):
    with tempfile.TemporaryDirectory() as folder:
        f=Path(folder)/'escena.gt'
        f.write_text('version=4\n'+text,encoding='utf8')
        yield f

class SceneTests(unittest.TestCase):
    def test_invalid(self):
        for text,err in [
            ('[objetos.a]\ntipo="grupo"\npadre="a"','Ciclo'),
            ('[objetos.a]\ntipo="esfera"\nradio=2\nmaterial="x"','falta material'),
            ('[vaso]\nagua=2','rango'),('[mesa]\ntono=0','desconocidos'),
            ('[camara]\ndesde=[0,3,0]','vertical'),('[androide]\naccion="levantar"','requiere'),
            ('[mesa]\nborde=nan','rango')]:
            with self.subTest(text=text),temp_gt(text) as f,self.assertRaisesRegex(ValueError,err):
                compile_scene(f)

    def test_examples(self):
        for name in ['Taller','Planetario']:
            src,meta=compile_scene(ROOT/(name+'.gt'))
            self.assertNotIn('@',src)
            self.assertIn('primitive(n',src)
            self.assertEqual(meta['glass'],name=='Taller')
            self.assertEqual(meta['duration']*meta['fps'],180)

    def test_hierarchy(self):
        with temp_gt('[objetos.a]\ntipo="grupo"\npadre="b"\n[objetos.b]\ntipo="grupo"') as f:
            code,_=compile_scene(f)
            self.assertIn('Frame n1=child(n0',code)

    @unittest.skipUnless('--gpu' in sys.argv,'usar --gpu para renderizar')
    def test_gpu(self):
        with tempfile.TemporaryDirectory() as tmp:
            def picture(color,x):
                with temp_gt(f"""[materiales.uno]
color="{color}"
[objetos.cubo]
tipo="caja"
material="uno"
tamano=[2,2,2]
pos=[{x},1,0]
rot=[0,30,0]
""") as f:
                    out=Path(tmp)/(color+str(x)+'.png')
                    subprocess.run([sys.executable,ROOT/'render.py',f,out,'--width','256','--height','144','--samples','4'],check=True)
                    return subprocess.check_output(['ffmpeg','-v','error','-i',out,'-f','rawvideo','-pix_fmt','rgb24','-'])
            red=picture('#ff0000',0)
            blue=picture('#0000ff',0)
            moved=picture('#0000ff',3)
            i=(72*256+128)*3
            self.assertGreater(red[i],red[i+2])
            self.assertGreater(blue[i+2],blue[i])
            self.assertNotEqual(blue[i:i+3],moved[i:i+3])

if __name__=='__main__':unittest.main(argv=sys.argv[:1],verbosity=2)
