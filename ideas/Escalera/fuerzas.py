"""Equilibrio inverso de un modelo de masas puntuales. Resultados en unidades de peso del robot."""
from pathlib import Path
import numpy as np
import json, csv
from scipy.optimize import linprog
from paso import motion,frames,FPS,feet,grips,rungs
base=Path(__file__).parent
elbows=np.array(json.loads((base/'codos.json').read_text()))
# Se toma 1 kg de referencia y se divide la fuerza por el peso total.
# Los centros son aproximados. No se presupone capacidad de motor o de pinza.
def samples(t):
    hip,ang,poses=motion(t)
    masses=[(.32,np.array(hip)+np.array([.39*np.sin(ang),0,.39*np.cos(ang)])),
            (.16,np.array(hip)+np.array([1.025*np.sin(ang),0,1.025*np.cos(ang)]))]
    contacts=[];error=0;gap=10.
    for i,(side,pose) in enumerate(poses.items()):
        a,k,c,d,_,w,opening=pose
        a,k,c,d,w=map(np.array,(a,k,c,d,w));e=elbows[i,t]
        for pt,q,L,m in [(a,k,.59,.068),(k,c,.59,.05),(d,e,.45,.045),(e,w,.45,.038)]:
            error=max(error,abs(np.linalg.norm(pt-q)-L))
            masses.append((m,(pt+q)/2))
        masses.extend([(.036,c+[.067,0,-.065]),(.023,w-[0,0,.065])])
        # Solo cuenta un pie si la suela solapa fisicamente con la huella.
        foot=[]; sole=c[2]-.152
        for x,z,r in [(x,z,.072) for x,z in rungs]+[(0.,1.5,.41),(0.,0.,10.)]:
            left=max(x-r,c[0]-.173);right=min(x+r,c[0]+.307)
            if left<right:
                gap=min(gap,sole-z)
                if abs(sole-z)<1e-6:
                    foot.extend([[xx,c[1]+yy,z] for xx in (left+.005,right-.005) for yy in (-.113,.113)])
        if foot:contacts.append(('pie',side,foot))
        hand=w-[0,0,.133]
        if opening<1e-7 and any((j in (0,11) or j%2==(1 if side>0 else 0)) and
            abs(x-hand[0])<1e-6 and abs(z-.133-hand[2])<1e-6 for j,(x,z) in enumerate(grips)):
            contacts.append(('mano',side,[hand]))
    weights,pos=zip(*masses)
    return np.array(weights),np.array(pos),contacts,error,gap

def skew(p):
    x,y,z=p
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def equilibrium(pts,force,contacts):
    # Caja de friccion inscrita en el cono de Coulomb para cada vertice de la suela.
    mu=.55/np.sqrt(2)
    b=np.r_[force.sum(axis=0),np.cross(pts,force).sum(axis=0)]
    links=[(name,side,p) for name,side,ps in contacts for p in ps]
    # Patas, peso propio centrado (0.25 veces el del robot) y reacciones en el piso.
    links.extend(('base',0,(x,y,0.)) for x in (-1.415,1.415) for y in (-.55,.55))
    b=np.r_[b,0,0,.25,0,0,0]
    n=len(links)*3+1
    A=np.zeros((12,n));ineq=[];bounds=[]
    for i,(what,side,p) in enumerate(links):
        col=i*3
        jac=np.vstack((np.eye(3),skew(p)))
        if what=='base':
            A[6:,col:col+3]=jac
        else:
            A[:6,col:col+3]=jac
            if what=='mano' or p[2]>.0001:
                A[6:,col:col+3]=-jac
        if what!='mano':
            bounds.extend([(None,None),(None,None),(0,None)])
            for axis in (0,1):
                for sign in (-1,1):
                    row=np.zeros(n);row[col+axis]=sign;row[col+2]=-mu;ineq.append(row)
        else:
            bounds.extend([(None,None)]*3)
            for mask in range(8):
                row=np.zeros(n);row[-1]=-1
                row[col:col+3]=[1 if mask & (1<<j) else -1 for j in range(3)]
                ineq.append(row)
    obj=np.zeros(n);obj[-1]=1;bounds.append((0,None))
    res=linprog(obj,A_ub=ineq,b_ub=np.zeros(len(ineq)),A_eq=A,b_eq=b,bounds=bounds,method='highs')
    if not res.success:return None
    return res.x[-1],np.max(abs(A@res.x-b)),sum(res.x[-11:-1:3])

def run():
    states=[samples(t) for t in range(frames)]
    pts=np.array([row[1] for row in states])
    weights=states[0][0];assert np.isclose(weights.sum(),1)
    acc=np.diff(pts,2,axis=0,prepend=pts[:1],append=pts[-1:])*FPS**2
    rows=[]
    for t,(m,x,c,err,gap) in enumerate(states):
        loads=(acc[t]/9.81+np.array([0,0,1]))*m[:,None]
        result=equilibrium(x,loads,c)
        names=' '.join(kind+('I' if side==1 else 'D') for kind,side,_ in c)
        rows.append([t+1,t/FPS,len(c),names,err,gap,*(result or ('','',''))])
    dest=base/'contactos.csv'
    with dest.open('w',newline='',encoding='utf8') as file:
        out=csv.writer(file)
        out.writerow(['cuadro','segundos','apoyos','contactos','error_largo_m','holgura_min_m','minimo_max_fuerza_pinza_L1_en_pesos','residuo_max','normal_total_base_en_pesos'])
        out.writerows(rows)
    print('cuadros',len(rows),'apoyos',min(r[2] for r in rows),'a',max(r[2] for r in rows))
    print('largo error',max(r[4] for r in rows),'penetracion',min(r[5] for r in rows))
    print('sin equilibrio',[r[0] for r in rows if r[6]==''])
    print('pico pinza',max((r[6],r[0]) for r in rows if r[6]!=''))
    print('residuo',max(r[7] for r in rows if r[7]!=''))
    print('contactos',sorted(set(r[3] for r in rows)))
if __name__=='__main__':run()
