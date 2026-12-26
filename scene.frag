#version 330 compatibility
uniform vec3 view;
uniform float waterLevel;
uniform sampler2D nodes; // textura de flujo incidente en la mesa
#include "common.glsl"
// Y vertical. Radios y alturas en unidades del radio exterior.
const float R=.932,H=2.75,B=.223,E=.00008;
float W;
float hash12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise2(vec2 p){
    vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);
    return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+1.),f.x),f.y);
}
float bell(float t){return exp(-t*t);}
float band(float t,float r,float s){return 1.-smoothstep(r,r+s,abs(t));}
vec3 studio(vec3 d){
    float a=atan(d.x,d.z);
    float win=band(a+1.88,.37,.025)*band(d.y-.27,.63,.06);
    float pane=1.-.93*band(a+1.84,.013,.006);
    vec3 c=vec3(.04,.06,.085)+vec3(8.,9.,10.)*win*pane;
    c+=vec3(7.,5.8,4.2)*band(a-1.62,.073,.012)*band(d.y-.32,.6,.1);
    c+=vec3(2.8,3.5,4.2)*band(a+.65,.09,.025)*band(d.y-.36,.48,.1);
    c+=vec3(5.5,5.9,6.8)*band(a-1.31,.018,.009)*band(d.y,.76,.08);return c+vec3(.52)*smoothstep(.62,.85,d.y);
}
vec3 room(vec3 d){
    float x=d.x/max(.1,-d.z),y=d.y;
    float k=smoothstep(-.88,.36,x);
    vec3 c=mix(vec3(.13,.21,.235),vec3(.009,.016,.022),k);
    c+=vec3(.8,1.,1.08)*band(x+.84,.147,.09);
    c+=vec3(.28,.39,.45)*band(x+.39,.026,.06);
    c+=vec3(.55,.27,.095)*band(x-.63,.034,.067);
    c+=vec3(.28,.13,.055)*band(x-.81,.016,.035);
    c*=.55+.45*smoothstep(-.28,.45,y);
    c*=.36+.26*smoothstep(-.18,.11,y);
    c+=vec3(.71,.28,.073)*band(x-.32,.013,.023);
    c+=vec3(.05,.15,.205)*band(y+.14,.005,.012);
    for(int i=0;i<7;i++){
        float a=float(i);
        vec2 pos=vec2(.20+.061*mod(a,4.),-.044-.053*floor(a*.25)+.012*sin(8.*a));
        float radius=length(vec2(x,y)-pos);
        c+=mix(vec3(.63,.23,.045),vec3(.05,.39,.61),step(4.,a))*bell(radius/.008);
    }
    return c;
}
const bool HAS_TABLE=@HAS_TABLE@,HAS_GLASS=@HAS_GLASS@,HAS_ROBOT=@HAS_ROBOT@,ACTION=@ACTION@;
const vec3 GLASS_POS=@GLASS_POS@;
const float EDGE=@TABLE_EDGE@;
@ROBOT@
@GEOMETRY@
vec3 wood(vec2 p,vec3 d){
    vec2 uv=mat2(.97,.24,-.24,.97)*p;
    float plank=floor((uv.y+.52)/1.46);
    float seam=abs(fract((uv.y+.52)/1.46)-.5);
    float id=hash12(vec2(plank,19.));
    vec2 q=uv+id*41.;
    float warp=noise2(q*vec2(.45,1.3))+.35*noise2(q*vec2(.94,3.));
    q.y+=warp*.11+.025*sin(q.x*1.6);
    float rings=length(vec2(.21*q.x-8.*id,q.y-41.*id+1.6));
    float grain=noise2(q*vec2(1.6,78.))+.55*noise2(q*vec2(7.,310.));
    float fibers=noise2(q*vec2(.55,18.));
    float lines=.5+.5*sin(rings*51.+3.*fibers);
    vec3 base=mix(vec3(.091,.032,.013),vec3(.42,.177,.059),
                  clamp(.34*grain+.39*fibers+.17*lines+.16*id,0.,1.));
    base*=1.-.57*smoothstep(.497,.5,seam);
    float r=length(p-glass.xz);
        vec2 off=p-glass.xz;
    float x=dot(off,vec2(.82,.572))-glass.y*1.42,y=dot(off,vec2(-.572,.82));
    vec2 mapUV=(vec2(x,y)+vec2(1.5,2.))/vec2(8.,4.);
    vec2 edge=abs(mapUV-.5);
    float flux=mix(texelFetch(nodes,clamp(ivec2(mapUV*1024.),ivec2(0),ivec2(1023)),0).r,1.,smoothstep(.45,.5,max(edge.x,edge.y)));
    float sun=.24+.78*band(p.x-.41*p.y+.6,3.65,.55);
    float ao=.22+.78*smoothstep(.82,1.35,r);
    float sheen=bell((p.x+2.5)/1.15)*.14+bell((p.x-2.3)/.43)*.09;
    vec3 color=base*sun*(.27+.73*min(flux,12.))+vec3(.87,.91,1.)*sheen*(.5+grain*.48);
    color+=vec3(.037,.06,.09)*pow(1.-abs(d.y),4.);
        if(!HAS_GLASS)color=base*sun+vec3(.87,.91,1.)*sheen*(.5+grain*.48);
    float shadow=HAS_GLASS?mix(ao,1.,lift):1.;
    if(HAS_ROBOT){
    shadow*=1.-.84*bell(length((p-rest.xz-vec2(-.2,.59))*vec2(.81,.98)));
    shadow*=1.-.6*bell(length(p-palm.xz)/1.26)*exp(-.63*palm.y);
    }
    if(@TABLE_ID@>0){
        hasUV=false;mat=@TABLE_ID@;norm=vec3(0,1,0);
        objectBasis=mat3(1.);objectPoint=vec3(p.x,0,p.y);objectScale=1.;
        radial=vec3(0);closest=12.;
        color=materialColor(objectPoint,d);
        if(HAS_GLASS)color*=.27+.73*min(flux,12.);
        return color*@TABLE_TINT@*shadow;
    }
    return color*@TABLE_TINT@*shadow*.75*mix(.46,1.,visibility(vec3(p.x,0,p.y)));
}
vec3 outside(vec3 o,vec3 d,int j){
    if(d.y<-.0001){
        vec2 p=o.xz-d.xz*(o.y/d.y);
        float dist=-p.y;
        if(HAS_TABLE && -dist>EDGE)return wood(p,d);
    }
    if(j==0 && backdrop==0.)return @FLAT@ ? @BACK_COLOR@ : room(d);
    return mix(room(d),skyLight(d,j),.72)+.52*studio(d);
}
// Candidatos analíticos de las fronteras aire/vidrio/agua.
struct Hit{float t;vec3 n;int next;};
void wall(vec3 o,vec3 d,float radius,float bottom,bool inner,int m,inout Hit h){
    float a=dot(d.xz,d.xz),b=dot(o.xz,d.xz);
    float discr=b*b-a*(dot(o.xz,o.xz)-radius*radius);
    if(discr<=0.||a<1e-10)return;
    float t=(-b-sqrt(discr))/a;
    if(t<E)t=(-b+sqrt(discr))/a;
    if(t<E||t>=h.t)return;
    vec3 p=o+d*t;
    if(p.y<bottom||p.y>H)return;
    vec3 n=normalize(vec3(p.x,0,p.z))*(inner?-1.:1.);
    float top=smoothstep(H-.035,H,p.y);
    float low=1.-smoothstep(bottom,bottom+.048,p.y);
    n=normalize(n+vec3(0,top*(1.-.45*top)+(inner?1.:-1.)*.9*low,0));
    int hole=p.y<W?2:0;
    h=Hit(t,n,m==1?(inner?hole:0):1);
}
void cap(vec3 o,vec3 d,float y,float ri,float ro,int medium,inout Hit h){
    if(abs(d.y)<1e-8)return;
    float t=(y-o.y)/d.y;
    if(t<E||t>=h.t)return;
    vec2 p=o.xz+t*d.xz;float r=length(p);
    if(r<ri||r>ro)return;
    vec3 n=vec3(0,1,0);
    if(y==H)n=normalize(vec3(p.x,(1.-R)*.45,p.y)*vec3(r-(1.+R)*.5,1.,r-(1.+R)*.5));
    else if(y==W)n=normalize(n-vec3(p.x,0,p.y)*.24*smoothstep(R-.055,R,r));
    else n=normalize(n+vec3(p.x,0,p.y)*.85*smoothstep(ro-.045,ro,r));
    h=Hit(t,n,medium);
}
float indexOf(int m){return m==1?1.52:m==2?1.333:1.;}

// Un rebote difuso para GI: devuelve la luz que llega desde el entorno y la mesa sin entrar al objeto.
vec3 giTrace(vec3 o,vec3 n,vec2 seed){
    vec3 d=diffuseRay(n,seed);
    // Buscar si el rayo toca la mesa (plano y=0) o un objeto: sólo suma la iluminación de ese segundo golpe.
    vec3 c=vec3(0.);
    float floorT=1e5;
    if(HAS_TABLE && d.y<-.0001){
        float t=-o.y/d.y;
        if(t>0.)floorT=t;
    }
    // Si hay objeto antes que la mesa, se ignora (evita la recursión).
    vec3 so=o+glass;
    ro=so;rd=d;mat=0;closest=floorT;
    objects();
    if(mat!=0) return vec3(0.);
    if(floorT<1e4) return wood(so.xz+floorT*d.xz,d);
    return outside(so,d,1);
}
vec3 trace(vec3 o,vec3 d,vec2 seed){
    o-=glass;
    vec3 c=vec3(0),weight=vec3(1);
    int m=0;
    for(int j=0;j<int(bounces);j++){
        Hit h=Hit(1e5,vec3(0),0);
        if(HAS_GLASS){
        if(m!=2)wall(o,d,1.,.002,false,m,h);
        wall(o,d,R,B,true,m,h);
        if(m!=2){
            cap(o,d,H,R,1.,m==1?0:1,h);
            cap(o,d,.002,0.,1.,m==1?0:1,h);
        }
        cap(o,d,B,0.,R,m==1?(waterLevel>0.?2:0):1,h);
        if(m!=1 && waterLevel>0.)cap(o,d,W,0.,R,m==0?2:0,h);
        }
        if(m==0){
            vec3 world=o+glass;
            float floorT=1e5;
            if(HAS_TABLE && d.y<-.0001){
                float t=-world.y/d.y;
                if(t>0.&&world.z+t*d.z> EDGE)floorT=t;
            }
            if(HAS_ROBOT)robot(world,d,min(h.t,floorT));
            else {ro=world;rd=d;mat=0;closest=min(h.t,floorT);}
            objects();
            if(mat!=0){
                vec3 hp=world+d*closest;
                vec3 col=c+weight*materialColor(hp,d);
                if(gi>0. && j==0){
                    // Rebote difuso ponderado: suma la luz que llega desde la mesa y el entorno.
                    vec3 nrm=dot(norm,d)>0.?-norm:norm;
                    col+=weight*vec3(.35,.36,.38)*materialColor(hp,d)*giTrace(hp+0.02*nrm,nrm,seed+3.7);
                }
                return col;
            }
            if(floorT<h.t)return c+weight*wood(world.xz+floorT*d.xz,d);
        }
        if(h.t>1e4)return c+weight*outside(o+glass,d,j);
        o+=d*h.t;
        if(m==1)weight*=exp(-vec3(.17,.038,.075)*h.t);
        if(m==2)weight*=exp(-vec3(.26,.06,.01)*h.t);
        vec3 n=dot(h.n,d)>0.?-h.n:h.n;
        float a=indexOf(m),b=indexOf(h.next),mu=-dot(n,d);
        vec3 transmitted=refract(d,n,a/b),mirror=reflect(d,n);
        if(dot(transmitted,transmitted)<.01){d=mirror;continue;}
        float ct=abs(dot(n,transmitted));
        float rs=(a*mu-b*ct)/(a*mu+b*ct),rp=(a*ct-b*mu)/(a*ct+b*mu);
        float fres=.5*(rs*rs+rp*rp);
        vec3 reflection=outside(o+glass,mirror,j+1);
        if(m==0 && abs(n.y)<.2)reflection+=studio(mirror)*1.2;
        c+=weight*fres*reflection*(m==0?1.:.59);
        weight*=1.-fres;
        d=normalize(transmitted);m=h.next;
    }
    return c+weight*.025;
}
void main(){
    W=mix(B,H-.05,waterLevel);
    vec3 c=vec3(0);
    for(int i=0;i<int(samples);i++){
        vec2 seed=gl_FragCoord.xy+float(i)*29.3;
        float t=view.z+(hash12(seed+3.)-.5)*shutter;
        pose(10.*t/@PERIOD@);
        tm=t;
        vec3 target=@TARGET@;
        vec3 o=target+angles(vec3(0.,@ORBIT@*t,0.))*(@EYE@-target);
        float dist=length(target-o);
        vec3 f=normalize(target-o);
        vec3 right=normalize(cross(f,vec3(0,1,0))),up=cross(right,f);
        vec2 uv=(gl_FragCoord.xy+vec2(hash12(seed+5.),hash12(seed+9.))-.5-view.xy*.5)/view.y;
        vec3 d=normalize(f*(.5/tan(radians(@FOV@*.5)))+right*uv.x-up*uv.y);
        lensRay(o,d,f,right,up,seed,dist);
        c+=trace(o,d,seed);
    }
    gl_FragColor=outputColor(c/float(samples));
}
