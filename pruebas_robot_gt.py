import unittest
from escena import ROOT,compile_scene
from servidor_mcp import call
from robot_gt import personaje

class RobotGT(unittest.TestCase):
    def test_cadera(self):
        for pose in ('reposo','caminar'):
            parts=personaje(dict(accion=pose),6)[0]['objetos']
            for s,side in ((1,'D'),(-1,'I')):
                self.assertEqual(parts['GT_pierna'+side]['pos'],[0,0,s*.215])
                self.assertEqual(parts['GT_pie'+side]['padre'],'GT_paso'+side)

    def test_escenas(self):
        for name in ('RobotGT.gt','RobotGT-Marcha.gt'):
            src,meta=compile_scene(ROOT/name)
            self.assertIn('pantallaGT(d)',src)
            self.assertIn('if(mascota)boxGT',src)
            self.assertIn('cuadros',call('validar_escena',{'escena':name})[0]['text'])
        self.assertNotIn('pantallaGT',compile_scene(ROOT/'Bipedo.gt')[0])

    def test_inline(self):
        for cfg in ['accion="correr"','parpadeos=[-1]','escala=0','mirada=[0,1]']:
            with self.assertRaises(ValueError):
                call('validar_escena',dict(escena='version=7\n[robot_gt]\n'+cfg))
        call('validar_escena',dict(escena='version=7\n[robot_gt]\nparpadeos=[]'))
