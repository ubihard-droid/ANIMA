"""Biblioteca local de ANIMA. MCP solo puede elegir entradas registradas."""
from pathlib import Path
import re
import tomllib

BASE = Path(__file__).resolve().parent / "biblioteca"
CATALOGO = tomllib.loads((BASE / "catalogo.toml").read_text(encoding="utf-8-sig"))


def cargar(nombre):
    if nombre not in CATALOGO or not re.fullmatch(r"[a-z0-9_-]+/[a-z0-9_-]+", nombre):
        raise ValueError("Escena desconocida")
    datos = CATALOGO[nombre]
    fps, cuadros = datos.get("fps"), datos.get("cuadros")
    if type(fps) != int or type(cuadros) != int or not (1 <= fps <= 240 and cuadros > 0):
        raise ValueError("Revisá fps y cuadros en el catálogo")
    ruta = (BASE / (nombre + ".frag")).resolve()
    if not ruta.is_relative_to(BASE):
        raise ValueError("Ruta fuera de la biblioteca")
    fuente = ruta.read_text(encoding="utf-8-sig")
    if not re.search(r"\buniform\s+vec3\s+view\s*;", fuente) or not re.search(r"\bvoid\s+main\s*\(", fuente):
        raise ValueError("El shader requiere uniform vec3 view y main()")
    return fuente, fps, cuadros
