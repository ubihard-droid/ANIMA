"""Escalera doble. Posiciones en metros. Eje X de avance y Z vertical."""
from math import sin,cos,pi,dist,sqrt,radians
FPS=15
N=26
H=.30
RUN=.202
levels=[0,1,2,3,4,5,5,4,3,2,1,0]
rungs=[(-.626-(4-i)*RUN,i*H) for i in range(1,5)]
rungs+=[(-x,z) for x,z in reversed(rungs)]
feet=[(-1.67,0)]+[(x-.245,z) for x,z in rungs[:4]]+[(-.29,1.5),(.152,1.5)]+[(x+.064,z) for x,z in rungs[4:]]+[(1.515,0)]
# Un asidero independiente por cada estacion a ambos lados.
grips=[(-1.57,1.36),(-1.35,1.66),(-1.14,1.96),(-.93,2.26),(-.71,2.56),(-.365,2.83),(.083,2.91),(.49,2.83),(.82,2.54),(1.10,2.24),(1.3,1.94),(1.53,1.64)]
moves=len(feet)
frames=moves*N+1
def smooth(u):
    u=max(0,min(1,u));return u*u*(3-2*u)
def mix(a,b,t):return a+(b-a)*t
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(v):return mul(v,1/sqrt(dot(v,v)))
def solve(a,b,L,pole):
    axis=unit(sub(b,a))
    bend=unit(sub(pole,mul(axis,dot(axis,pole))))
    height=sqrt(max(0,L*L-dist(a,b)**2/4))
    return add(mul(add(a,b),.5),mul(bend,height))
def motion(t):
    step=min(int(t/N),moves-1)
    u=t/N-step
    lead=1 if step%2 else -1
    i=max(0,step-1);j=step;k=min(step+1,len(feet)-1)
    if j==moves-1:k=j
    a=smooth(u/.38);f=max(0,min(1,(u-.4)/.6))
    positions={}
    for side in (1,-1):
        active=side==lead
        m,n=(i,k) if active else (j,j)
        x0,z0=feet[m];x1,z1=feet[n]
        fx=mix(x0,x1,smooth((f-.19)/.62))
        top=max(z0,z1,feet[j][1])+.11
        z=mix(z0,top,smooth(f/.27)) if f<.5 else mix(top,z1,smooth((f-.73)/.27))
        if not active:z=z0
        m,n=(i,k) if not active else (j,j)
        g0,g1=grips[m],grips[n]
        lift=sin(pi*a) if not active else 0
        wrist=(mix(g0[0],g1[0],a),side*(.64-.181*min(1,lift*1.6)),mix(g0[1],g1[1],a)+.165*lift)
        positions[side]=[(fx,side*.212,z+.152),wrist,lift]
    x,z0=feet[j]
    # Cadera baja en el cambio de apoyo. Estimar la posicion mas alta alcanzable.
    px=-.027+mix((feet[i][0]+x)/2,(x+feet[k][0])/2,smooth((u-.12)/.88))
    py=-lead*.057*sin(pi*u)
    lo=min(feet[i][1],z0);hi=min(z0,feet[k][1])
    pz=1.227+mix(lo,hi,smooth((u-.32)/.62))+.021*sin(pi*u)**2
    theta=radians(10-4*smooth(t/N-5))
    hip=(px,py,pz)
    for side,(ankle,wrist,lift) in positions.items():
        start=add(hip,(0,side*.203,0))
        knee=solve(start,ankle,.59,(1,0,0))
        shoulder=add(hip,(.55*sin(theta),side*.39,.55*cos(theta)))
        elbow=solve(shoulder,wrist,.45,(-1.,side*.28,.25))
        positions[side]=(start,knee,ankle,shoulder,elbow,wrist,lift)
    return hip,theta,positions
if __name__=='__main__':
    checks=[]
    for q in range((frames-1)*4+1):
        h,ang,poses=motion(q/4)
        for side,(a,b,c,d,e,f,l) in poses.items():
            bottom=c[2]-.152
            clearance=min([bottom]+[bottom-z for x,z in rungs+[(0,1.5)] if c[0]+.307>x-(.41 if x==0 else .072) and c[0]-.173<x+(.41 if x==0 else .072)])
            checks.append((dist(d,f),dist(a,c),-clearance,q/4,side))
    for i in range(3):print(max(checks,key=lambda p:p[i]))
    print(frames,frames/FPS)
