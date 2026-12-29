bool hasUV=false,validTangent=false;
vec2 meshUV;
vec3 meshT,meshB;
vec4 meshColor,meshParams;
ivec4 meshLayers;
vec3 objectPoint;mat3 objectBasis;float objectScale;
vec3 radial=vec3(0);
vec3 toolAxis=vec3(0);
struct Frame { vec3 p; mat3 r; float scale; };
mat3 angles(vec3 deg){
    vec3 c=cos(radians(deg)),s=sin(radians(deg));
    return mat3(c.z,s.z,0,-s.z,c.z,0,0,0,1)
          *mat3(c.y,0,-s.y,0,1,0,s.y,0,c.y)
          *mat3(1,0,0,0,c.x,s.x,0,-s.x,c.x);
}
Frame child(Frame parent,vec3 p,vec3 rotation,float scale){
    return Frame(parent.p+parent.r*p*parent.scale,parent.r*angles(rotation),scale*parent.scale);
}
// Dos eslabones en +X local. El polo elige el lado del codo.
void solveIK(Frame root,vec3 goal,float a,float b,vec3 pole,
             out Frame upper,out Frame lower,out Frame tip){
    vec3 delta=(goal-root.p)/root.scale;
    float dist=length(delta);
    vec3 x=dist>0.0 ? delta/dist : root.r[0];
    vec3 z=cross(x,root.r*normalize(pole));
    if(dot(z,z)<1e-10){
        vec3 fallback=abs(dot(x,root.r[2]))<0.9 ? root.r[2] : root.r[1];
        z=cross(x,fallback);
    }
    z=normalize(z);
    vec3 y=cross(z,x);
    float d=clamp(dist,abs(a-b),a+b);
    // Proyección del codo por ley de cosenos. Con longitudes iguales
    // y objetivo en el origen se pliega sobre el polo.
    vec3 u,v;
    if(dist>=a+b){u=x;v=x;}
    else if(dist<=abs(a-b) && a!=b){u=a>b ? x : -x;v=-u;}
    else if(d==0.0){u=y;v=-y;}
    else{
        float along=0.5*(d+(a-b)*(a+b)/d);
        float diff=abs(a-b);
        float height=0.5*sqrt((a+b-d)*(a+b+d)*(d-diff)*(d+diff))/d;
        u=normalize(along*x+height*y);
        v=normalize((d-along)*x-height*y);
    }
    upper=Frame(root.p,mat3(u,cross(z,u),z),root.scale);
    lower=Frame(root.p+u*(a*root.scale),mat3(v,cross(z,v),z),root.scale);
    tip=Frame(lower.p+v*(b*root.scale),lower.r,root.scale);
}
void candidate(float t,vec3 n,int id){
    if(t>E&&t<closest){closest=t;norm=n;mat=id;}
}
void boxHit(vec3 size,int id){
    vec3 safe=mix(rd,vec3(1e-12),lessThan(abs(rd),vec3(1e-12)));
    vec3 a=(-size-ro)/safe,b=(size-ro)/safe,lo=min(a,b),hi=max(a,b);
    float t=max(lo.x,max(lo.y,lo.z)),end=min(hi.x,min(hi.y,hi.z));
    if(t>end||end<E)return;
    t=t>E?t:end;
    vec3 q=(ro+t*rd)/size;
    vec3 n=abs(q.x)>abs(q.y)?vec3(sign(q.x),0,0):vec3(0,sign(q.y),0);
    if(abs(q.z)>max(abs(q.x),abs(q.y)))n=vec3(0,0,sign(q.z));
    candidate(t,n,id);
}
void cylinderHit(float r,float h,int id){
    float a=dot(rd.xz,rd.xz),b=dot(rd.xz,ro.xz);
    float det=b*b-a*(dot(ro.xz,ro.xz)-r*r);
    if(det>=0. && a>1e-10){
        for(int i=-1;i<=1;i+=2){
            float t=(-b+float(i)*sqrt(det))/a;
            vec3 p=ro+t*rd;
            if(abs(p.y)<=h)candidate(t,normalize(vec3(p.x,0,p.z)),id);
        }
    }
    if(abs(rd.y)>1e-8){
        for(int i=-1;i<=1;i+=2){
            float t=(float(i)*h-ro.y)/rd.y;
            if(length(ro.xz+rd.xz*t)<=r)candidate(t,vec3(0,i,0),id);
        }
    }
}
void primitive(Frame obj,vec3 dim,int kind,int id){
    vec3 orig=ro,dir=rd;
    ro=(ro-obj.p)*obj.r;rd=rd*obj.r;
    float prev=closest;dim*=obj.scale;
    if(kind==0)ball(vec3(0),dim.x,id);
    if(kind==1)boxHit(dim*.5,id);
    if(kind==2)cylinderHit(dim.x,.5*dim.y,id);
    if(kind==3)rod(vec3(0,-.5*dim.y,0),vec3(0,.5*dim.y,0),dim.x,id);
    if(closest<prev){
        hasUV=false;
        norm=obj.r*norm;
        objectPoint=(ro+rd*closest)/obj.scale;
        objectBasis=obj.r;
        objectScale=obj.scale;
        radial=obj.r*((ro+rd*closest)*vec3(1,0,1));
        toolAxis=obj.r[1];
    }
    ro=orig;rd=dir;
}
void objects(){
    Frame base=Frame(vec3(0),mat3(1.),1.);
    @OBJECTS@
}
const vec3 sunDir=vec3(-.5897,.573,.569);
float visibility(vec3 p){
    int old=mat;vec3 rad=radial,axis=toolAxis;
    vec3 n=norm;
    ro=p+sunDir*.001;rd=normalize(sunDir);closest=1e5;mat=0;
    objects();
    float vis=mat==0?1.:.13;
    mat=old;norm=n;radial=rad;toolAxis=axis;
    return vis;
}
@PBR@
vec3 materialColor(vec3 p,vec3 d){
    if(mat<10)return finishBot(p,d);
    surfaceCoord=objectPoint;surfaceFrame=objectBasis;
    surfaceScale=max(.001,closest*.48/objectScale);
    surfaceUV=hasUV;
    surfaceST=meshUV;surfaceT=meshT;surfaceB=meshB;
    tangentOK=validTangent;
    vec4 imported=meshColor;
    ivec4 layers=meshLayers;
    float importedRough=meshParams.x;
    direct=visibility(p);
    if(mat==200)return paintSurface(d,imported.rgb,imported.a,importedRough,0.,0.,layers,1.,1.);
    @MATERIALS@
    return vec3(1,0,1);
}
