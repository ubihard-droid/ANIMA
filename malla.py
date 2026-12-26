"""Conversor local OBJ / glTF 2.0 / GLB a triángulos para ANIMA."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import trimesh

class Maps:
    def __init__(self,folder,base):
        self.folder=folder
        self.base=base
        self.layers={}
    def add(self,image,channel=None):
        if image is None:return -1
        image=image.convert('RGB')
        if channel is not None:image=image.getchannel(channel)
        key=hashlib.sha256(str((image.mode,image.size)).encode()+image.tobytes()).hexdigest()
        if key not in self.layers:
            index=self.base+len(self.layers)
            if index>=16:raise ValueError('Más de 16 mapas en la escena')
            self.layers[key]=index
            image.save(self.folder/f'uv{index}.png')
        return self.layers[key]

def material(vis,maps):
    mat=getattr(vis,'material',None)
    if mat is None:return [0.55,0.59,0.63,0.,-1,-1,-1,-1,.55,0,0,0]
    if isinstance(mat,trimesh.visual.material.SimpleMaterial):
        color=(np.asarray(mat.diffuse[:3],float)/255.)**2.2
        if mat.image is not None and np.all(mat.diffuse[:3]==102):color=np.ones(3)
        rough=float(np.sqrt(2/(max(float(mat.glossiness),0)+2)))
        return [*color,0.,maps.add(mat.image),-1,-1,-1,rough,0,0,0]
    if not isinstance(mat,trimesh.visual.material.PBRMaterial):
        raise ValueError('Material no soportado. Separá la malla por materiales.')
    c=np.ones(3) if mat.baseColorFactor is None else np.asarray(mat.baseColorFactor[:3],float)/255.
    mr=mat.metallicRoughnessTexture
    metal=1 if mat.metallicFactor is None else mat.metallicFactor
    rough=1 if mat.roughnessFactor is None else mat.roughnessFactor
    return [*c,metal,maps.add(mat.baseColorTexture),maps.add(mat.normalTexture),
            maps.add(mr,2),maps.add(mr,1),rough,0,0,0]

def write_tree(tri,path):
    if not len(tri) or not np.isfinite(tri).all():raise ValueError('Geometría vacía o no finita')
    # Tres vec4 de posiciones/U, tres de normales/V y tres de material.
    if len(tri)>440000:raise ValueError('Reducí la malla antes de importar')
    xyz=tri[:,:3,:3]
    centers=xyz.mean(axis=1)
    data=np.empty((len(tri)*11,4),dtype='<f4')
    def tree(indices,i):
        start=i
        pts=xyz[indices]
        lo=pts.min(axis=(0,1));hi=pts.max(axis=(0,1))
        n=len(indices)
        data[i+1]=(*hi,n if n<=6 else 0)
        i+=2
        if n<=6:
            data[i:i+n*9]=tri[indices].reshape(-1,4)
            i+=n*9
        else:
            m=n//2
            order=indices[np.argpartition(centers[indices,np.argmax(hi-lo)],m)]
            i=tree(order[:m],i)
            i=tree(order[m:],i)
        data[start]=(*lo,i)
        return i
    count=tree(np.arange(len(tri)),0)
    data[:count].tofile(path)

def convert(source,dst,maps,need_material):
    sc=trimesh.load_scene(source,process=False,allow_remote=False)
    chunks=[]
    for node in sc.graph.nodes_geometry:
        matrix,geom=sc.graph[node]
        mesh=sc.geometry[geom]
        if not isinstance(mesh,trimesh.Trimesh) or not len(mesh.faces):continue
        faces=np.asarray(mesh.faces)
        if sum(map(len,chunks))+len(faces)>440000:raise ValueError('Demasiados triángulos')
        vertices=trimesh.transform_points(mesh.vertices,matrix)
        normals=mesh.vertex_normals@np.linalg.inv(matrix[:3,:3])
        normals/=np.maximum(1e-12,np.linalg.norm(normals,axis=1,keepdims=True))
        uv=getattr(mesh.visual,'uv',None)
        has_uv=uv is not None and len(uv)==len(vertices)
        block=np.zeros((len(faces),9,4),dtype='<f4')
        block[:,:3,:3]=vertices[faces]
        block[:,3:6,:3]=normals[faces]
        if has_uv:
            block[:,:3,3]=uv[faces,0]
            block[:,3:6,3]=uv[faces,1]
        if need_material:
            block[:,6:9]=np.asarray(material(mesh.visual,maps)).reshape(3,4)
            if mesh.visual.kind in ('face','vertex'):
                block[:,6,:3]=(mesh.visual.face_colors[:,:3].astype(float)/255.)**2.2
        block[:,8,1]=float(has_uv)
        chunks.append(block)
    if not chunks:raise ValueError(f'Sin triángulos en {source}')
    tri=np.concatenate(chunks)
    write_tree(tri,dst)
    print(source.name,len(tri),'triángulos',len(chunks),'mallas')

if __name__=='__main__':
    folder=Path(sys.argv[1])
    tasks=json.loads((folder/'tasks.json').read_text(encoding='utf8'))
    maps=Maps(folder,tasks['base'])
    for i,file,native in tasks['jobs']:
        convert(Path(file),folder/f'mesh{i}.bin',maps,native)
    (folder/'count.txt').write_text(str(len(maps.layers)))
