void boxHit(vec3 size,int id){
    vec3 safe=mix(rd,vec3(1e-12),lessThan(abs(rd),vec3(1e-12)));
    vec3 a=(-size-ro)/safe,b=(size-ro)/safe,lo=min(a,b),hi=max(a,b);
    float t=max(max(lo.x,max(lo.y,lo.z)),E),end=min(closest,min(hi.x,min(hi.y,hi.z)));
    if(t>end)return;
    float radius=min(size.x,min(size.y,size.z))*.50;
    if(id==13)radius=.083;
    if(id==10 && size.y>.2)radius=.113;
    if(id==11 && size.x<.04)radius=.024;
    radius=min(radius,min(size.x,min(size.y,size.z)));
    vec3 core=size-radius;
    for(int i=0;i<48;i++){
        vec3 q=ro+t*rd;
        vec3 n=q-clamp(q,-core,core);
        float dist=length(n)-radius;
        if(dist<.000018){
            candidate(t,normalize(n),id);
            return;
        }
        t+=dist;
        if(t>end)return;
    }
}
void cylinderHit(float r,float h,int id){
    vec3 size=vec3(r,h,r);
    vec3 safe=mix(rd,vec3(1e-12),lessThan(abs(rd),vec3(1e-12)));
    vec3 a=(-size-ro)/safe,b=(size-ro)/safe,lo=min(a,b),hi=max(a,b);
    float t=max(max(lo.x,max(lo.y,lo.z)),E),end=min(closest,min(hi.x,min(hi.y,hi.z)));
    if(t>end)return;
    float bevel=min(.014,min(r,h)*.55);
    for(int i=0;i<48;i++){
        vec3 q=ro+t*rd;
        vec3 core=vec3(q.x,clamp(q.y,bevel-h,h-bevel),q.z);
        core.xz*=min(1.,(r-bevel)/max(length(core.xz),1e-8));
        vec3 n=q-core;
        float dist=length(n)-bevel;
        if(dist<.000018){candidate(t,normalize(n),id);return;}
        t+=dist;
        if(t>end)return;
    }
}
