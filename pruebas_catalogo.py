"""Pruebas locales de ANIMA. Usá --gpu para probar cada shader en serie."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import servidor_mcp as mcp
from catalogo import CATALOGO, cargar


class Biblioteca(unittest.TestCase):
    def test_catalogo(self):
        listado = mcp.call("listar_escenas", {})[0]["text"]
        for nombre in CATALOGO:
            self.assertIn(nombre, listado)
            _, fps, cuadros = cargar(nombre)
            resultado = mcp.call("validar_escena", {"escena": nombre})
            self.assertIn(f"{cuadros} cuadros a {fps} fps", resultado[0]["text"])
        mcp.call("validar_escena", {"escena": "Planetario.gt"})
        mcp.call("validar_escena", {"escena": mcp.TEMPLATE})

    def test_limites(self):
        with self.assertRaises(ValueError):
            cargar("../privado")
        with self.assertRaises(ValueError):
            mcp.call("renderizar", {"escena": "arte/aurora", "cuadro": 240})
        with self.assertRaises(ValueError):
            mcp.call("validar_escena", {"escena": "../privado.frag"})

    @unittest.skipUnless("--gpu" in sys.argv, "requiere GPU")
    def test_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            for nombre in CATALOGO:
                out = Path(tmp) / (nombre.split("/")[-1] + ".png")
                subprocess.run([sys.executable, mcp.ROOT / "render.py", nombre, out,
                                "--width", "128", "--height", "72", "--start", "37"], check=True)
                self.assertTrue(out.read_bytes().startswith(b"\x89PNG"))
            with patch.object(mcp, "ROOT", Path(tmp)):
                # El ejecutable se busca en ROOT. Usar una copia local para aislar Salidas.
                import shutil
                shutil.copy2(Path(__file__).with_name("ANIMA-GPU.exe"), tmp)
                result = mcp.call("renderizar", {"escena": "arte/aurora"})
                self.assertEqual(result[1]["mimeType"], "image/png")
                self.assertEqual(len(list((Path(tmp)/"Salidas").iterdir())), 1)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1], verbosity=2)
