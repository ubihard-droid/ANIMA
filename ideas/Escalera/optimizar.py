from pathlib import Path
import paso as p,numpy as np,json
T=p.frames
poses=np.array([[pose[:6] for pose in p.motion(t)[2].values()] for t in range(T)])
def norm(x):return np.linalg.norm(x,axis=-1,keepdims=True)
def solve(idx):
    a=poses[:,idx,3].copy();b=poses[:,idx,5].copy()
    if idx:a[:,1]*=-1;b[:,1]*=-1
    axis=(b-a)/norm(b-a)
    l=.45
    h=np.sqrt(l**2-norm(b-a)**2/4)
    v1=np.cross(axis,[0,0,1]);v1/=norm(v1);v2=np.cross(axis,v1)
    angles=np.arange(96)*np.pi/48
    e=(a+b)[:,None,:]/2+h[:,None,:]*(v1[:,None,:]*np.cos(angles)[None,:,None]+v2[:,None,:]*np.sin(angles)[None,:,None])
    v=np.linspace(0,1,13)[None,None,:,None]
    xyz=np.concatenate([a[:,None,None,:]*(1-v)+e[:,:,None,:]*v,e[:,:,None,:]*(1-v)+b[:,None,None,:]*v],2)
    x,y,z=np.moveaxis(xyz,-1,0)
    dmin=np.full(e.shape[:2],2.)
    for j,(rx,rz) in enumerate(p.grips):
        if j%2!=1-idx and j not in (0,11):continue
        d=np.sqrt((x-rx)**2+(z-rz+.133)**2+np.maximum(0,.55-y)**2)
        dmin=np.minimum(dmin,d.min(axis=2))
    score=np.maximum(0,.124-dmin)**2*3200+np.maximum(0,.355-y.min(axis=2))**2*3200+np.maximum(0,y.max(axis=2)-.855)**2*2000
    score+=.014*((e[:,:,1]-.49)**2+(e[:,:,2]-a[:,None,2]+.26)**2)
    costs=score[0];paths=[]
    for i in range(1,len(e)):
        delta=np.sum((e[i-1,:,None]-e[i,None,:])**2,axis=2)
        totals=costs[:,None]+delta+delta**2*90
        paths.append(np.argmin(totals,axis=0));costs=totals.min(axis=0)+score[i]
    j=costs.argmin();ix=[j]
    for path in reversed(paths):
        j=path[j];ix.insert(0,j)
    sel=e[np.arange(T),ix]
    print('min shaft',dmin[np.arange(T),ix].min(),'width',sel[:,1].min(),sel[:,1].max(),'speed',norm(np.diff(sel,axis=0)).max())
    if idx:sel[:,1]*=-1
    return sel.tolist()
with open(Path(__file__).with_name('codos.json'),'w') as f:json.dump([solve(i) for i in range(2)],f)
