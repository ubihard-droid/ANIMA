"""Export FreeCAD solids into a stackless binary BVH, in millimetres."""
import struct
from pathlib import Path
import FreeCAD as App
import Part

def demo(path, bore):
    d=App.newDocument()
    try:
        body=d.addObject('Part::Cylinder','Brida')
        body.Radius=50
        body.Height=12
        for i,(x,y,r) in enumerate([(0,0,bore),(35,0,5),(-35,0,5),(0,35,5),(0,-35,5)]):
            tool=d.addObject('Part::Cylinder','Centro' if not i else 'Taladro')
            tool.Radius=r
            tool.Height=14
            tool.Placement=App.Placement(App.Vector(x,y,-1),App.Rotation())
            cut=d.addObject('Part::Cut','Corte')
            cut.Base=body
            cut.Tool=tool
            body.Visibility=False
            tool.Visibility=False
            body=cut
        d.recompute()
        assert body.Shape.isValid()
        d.saveAs(str(path))
        if not path.is_file(): raise RuntimeError(path)
    finally:
        App.closeDocument(d.Name)

def export(path,out,objects,tolerance):
    doc=App.openDocument(str(path))
    try:
        doc.recompute()
        if objects:
            parts=[doc.getObject(k) for k in objects]
        else:
            parts=[x for x in doc.RootObjects if x.Visibility and hasattr(x,'Shape') and x.Shape.Solids]
        if not parts or None in parts:
            raise ValueError('Seleccioná los sólidos por nombre interno con --object')
        tris=[]
        for obj in parts:
            shape=obj.Shape.copy()
            shape.Placement=obj.getGlobalPlacement()
            pts,faces=shape.tessellate(tolerance)
            xyz=[(v.x,v.z,-v.y) for v in pts]
            tris.extend(tuple(xyz[j] for j in face) for face in faces)
        if not tris: raise ValueError('Sin caras')
        records=[]
        def tree(items):
            idx=len(records)
            lo=[min(p[k] for t in items for p in t) for k in range(3)]
            hi=[max(p[k] for t in items for p in t) for k in range(3)]
            leaf=len(items)<=6
            records.extend([None,(*hi,len(items) if leaf else 0)])
            if leaf:
                for t in items:
                    records.extend((*p,0) for p in t)
            else:
                axis=max(range(3),key=lambda k:hi[k]-lo[k])
                items.sort(key=lambda t:sum(p[axis] for p in t))
                m=len(items)//2
                tree(items[:m])
                tree(items[m:])
            records[idx]=(*lo,len(records))
        tree(tris)
        if len(records)>4194304: raise ValueError('Malla demasiado grande. Aumentá --tolerance')
        with open(out,'wb') as f:
            for r in records: f.write(struct.pack('<4f',*r))
        print([x.Name for x in parts],len(tris),'triangles',records[:2])
    finally:
        App.closeDocument(doc.Name)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('file',type=Path)
    parser.add_argument('--demo-radius',type=float)
    parser.add_argument('--out')
    parser.add_argument('--object',action='append')
    parser.add_argument('--tolerance',type=float,default=.1)
    a=parser.parse_args()
    p=a.file.resolve()
    if a.demo_radius is not None:
        if p.exists() or not 0<a.demo_radius<30: raise ValueError('Usá otro nombre y radio entre 0 y 30 mm')
        demo(p,a.demo_radius)
    if a.out: export(p,a.out,a.object,a.tolerance)
