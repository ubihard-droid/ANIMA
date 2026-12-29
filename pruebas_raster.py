import unittest, subprocess, tempfile, sys, tomllib
from pathlib import Path
import raster_anima as r
import servidor_mcp as m
ROOT=Path(__file__).resolve().parent
class RasterTests(unittest.TestCase):
 def test_mcp(self):
  for name in ('Turbofan.gt','Pizarra.gt','Taller.gt'):
   self.assertIn('válida',m.call('validar_escena',{'escena':name})[0]['text'])
 def test_parameters(self):
  for k,v in [('rpm_alta',float('nan')),('corte',-1),('archivo','x'),('plano',25),('flujo',3),('palas',0),('torsion',2),('corte_final',0),('subtitulos',[[0,111]])]:
   d=tomllib.loads((ROOT/'Turbofan.gt').read_text('utf8'))
   d['raster'][k]=v
   with self.assertRaises(ValueError):r.validar(d)
 def test_board(self):
  d=tomllib.loads((ROOT/'Pizarra.gt').read_text('utf8'))
  d['raster']['pasos'][1][0]=0
  with self.assertRaises(ValueError):r.validar(d)
 def test_fan(self):
  from ideas.Turbofan.turbofan import geometria
  import numpy as np
  a=geometria(20);b=geometria(16,.6)
  self.assertTrue(np.isfinite(a).all())
  self.assertGreater(len(a),len(b))
  self.assertEqual(a.shape,(1191564,9))
 def test_render(self):
  with tempfile.TemporaryDirectory() as t:
   imgs=[]
   for j,scene in enumerate(('Turbofan.gt','Turbofan.gt','Pizarra.gt')):
    path=Path(t)/f'{j}.png'
    subprocess.run([sys.executable,ROOT/'render.py',ROOT/scene,path,'--width','320','--height','180','--start',str(90*j)],check=True)
    imgs.append(path.read_bytes())
   self.assertTrue(all(i.startswith(b'\x89PNG') and len(i)>1000 for i in imgs))
   self.assertEqual(len(set(imgs)),3)
if __name__=='__main__':unittest.main()
