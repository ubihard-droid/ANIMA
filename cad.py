"""Adaptación de sólidos FreeCAD para escenas ANIMA con varias instancias."""
from pathlib import Path
import json,os, struct, subprocess, shutil

ROOT=Path(__file__).resolve().parent
MAX_RECORDS=4194304

def prepare(temp,flux,assets,python=None,meta=None):
    if not assets:
        return flux
    py=Path(python or os.environ.get('FREECAD_PYTHON') or
            Path.home()/'AppData/Local/Programs/FreeCAD 1.1/bin/python.exe')
    jobs=[(i,str(source),i in meta['native']) for i,(source,objects,_) in enumerate(assets) if objects is None]
    if jobs:
        exe=Path(os.environ.get('GT_MESH_PYTHON') or Path.home()/'venvs/ia3d/Scripts/python.exe')
        if not exe.is_file():raise ValueError('Falta el Python con trimesh. Definí GT_MESH_PYTHON')
        base=len(meta['maps'])
        (temp/'tasks.json').write_text(json.dumps(dict(base=base,jobs=jobs)),encoding='utf8')
        subprocess.run([exe,ROOT/'malla.py',temp],check=True)
        count=int((temp/'count.txt').read_text())
        meta['maps'].extend(temp/f'uv{i}.png' for i in range(base,base+count))
    if len(jobs)!=len(assets) and not py.is_file():
        raise ValueError('Indicá el Python de FreeCAD con --freecad-python o FREECAD_PYTHON')
    path=temp/'scene.bin'
    with path.open('w+b') as f:
        # Primeras 1024 filas reservadas a la luz del vaso, solo si hay vaso.
        if flux!='-':
            with flux.open('rb') as stream:shutil.copyfileobj(stream,f)
            if f.tell()!=1024*1024*16:raise ValueError('Mapa de cáusticas incompleto')
        start=f.tell()
        f.write(bytes(16*len(assets)))
        for i,(source,objects,tol) in enumerate(assets):
            data=temp/f'mesh{i}.bin'
            if objects is not None:
                cmd=[py,ROOT/'freecad_bridge.py',source,'--out',data,'--tolerance',str(tol)]
                for name in objects:cmd+=['--object',name]
                subprocess.run(cmd,check=True)
            offset=f.tell()//16
            count,rem=divmod(data.stat().st_size,16)
            with data.open('rb') as stream:
                if rem or count<5 or struct.unpack('<4f',stream.read(16))[3]!=count:
                    raise ValueError('Árbol de triángulos incompleto')
                if offset+count>MAX_RECORDS:
                    raise ValueError('La escena supera el límite de mallas. Aumentá tolerancia.')
                f.seek(start+i*16)
                f.write(struct.pack('<4f',offset,count,9 if objects is None else 3,0))
                f.seek(offset*16)
                stream.seek(0)
                shutil.copyfileobj(stream,f)
    return path
