uniform sampler2DArray maps;
vec3 surfaceCoord;
mat3 surfaceFrame;
float surfaceScale;
float direct;
bool surfaceUV,tangentOK;
vec2 surfaceST;
vec3 surfaceT,surfaceB;

vec3 fetchMap(int index,vec2 uv,float lod){
    return textureLod(maps,vec3(uv+.5,float(index)),lod).rgb;
}
vec3 linearRGB(vec3 x){
    return mix(x/12.92,pow((x+.055)/1.055,vec3(2.4)),greaterThan(x,vec3(.04045)));
}
// Proyección local en tres ejes. Las bases tangentes tienen orientación OpenGL.
void planeMaps(vec3 u,vec3 v,vec3 pos,float w,ivec4 ids,float lod,
               inout vec3 albedo,inout vec3 delta,inout float metallic,inout float roughness){
    if(w<.0001)return;
    vec2 uv=vec2(dot(pos,u),dot(pos,v));
    if(ids.x>=0)albedo+=linearRGB(fetchMap(ids.x,uv,lod))*w;
    if(ids.y>=0){
        vec3 q=fetchMap(ids.y,uv,lod)*2.-1.;
        delta+=(u*q.x+v*q.y)*w/max(.24,q.z);
    }
    if(ids.z>=0)metallic+=fetchMap(ids.z,uv,lod).r*w;
    if(ids.w>=0)roughness+=fetchMap(ids.w,uv,lod).r*w;
}
vec3 fresnel(vec3 f0,float cosine){
    return f0+(vec3(1)-f0)*pow(1.-clamp(cosine,0.,1.),5.);
}
vec3 paintSurface(vec3 d,vec3 base,float metal,float rough,float emit,float lathe,
                  ivec4 ids,float period,float strength){
    vec3 n=norm;
    if(surfaceUV){
        // La textura se cargó con vflip y las UV tienen origen inferior izquierdo.
        vec2 uv=surfaceST/period;
        float lod=clamp(log2(512./view.y),0.,8.);
        if(ids.x>=0)base*=linearRGB(textureLod(maps,vec3(uv,ids.x),lod).rgb);
        if(ids.z>=0)metal*=textureLod(maps,vec3(uv,ids.z),lod).r;
        if(ids.w>=0)rough*=textureLod(maps,vec3(uv,ids.w),lod).r;
        if(ids.y>=0 && tangentOK && strength>0.){
            vec3 m=textureLod(maps,vec3(uv,ids.y),lod).rgb*2.-1.;
            n=normalize(n*max(.05,m.z)+strength*(m.x*surfaceT+m.y*surfaceB));
        }
    }else if(any(greaterThanEqual(ids,ivec4(0)))){
        vec3 local=n*surfaceFrame;
        vec3 s=mix(vec3(-1.),vec3(1.),greaterThanEqual(local,vec3(0)));
        vec3 weights=pow(abs(local),vec3(6.));
        weights/=dot(weights,vec3(1.));
        vec3 albedo=vec3(0),slope=vec3(0),p=surfaceCoord/period;
        float m=0.,r=0.;
        float lod=clamp(log2(max(.001,1024.*surfaceScale/(period*view.y))),0.,9.);
        planeMaps(vec3(0,0,-s.x),vec3(0,1,0),p,weights.x,ids,lod,albedo,slope,m,r);
        planeMaps(vec3(1,0,0),vec3(0,0,-s.y),p,weights.y,ids,lod,albedo,slope,m,r);
        planeMaps(vec3(s.z,0,0),vec3(0,1,0),p,weights.z,ids,lod,albedo,slope,m,r);
        if(ids.x>=0)base*=albedo;
        if(ids.y>=0)n=normalize(n+surfaceFrame*(slope-local*dot(local,slope))*strength);
        if(ids.z>=0)metal*=m;
        if(ids.w>=0)rough*=r;
    }
    // Cook-Torrance, GGX, visibilidad Smith correlacionada y Fresnel de Schlick.
    rough=clamp(rough,.065,1.);
    vec3 v=-d,l=normalize(sunDir),h=normalize(v+l);
    float nv=clamp(dot(n,v),.001,1.),nl=clamp(dot(n,l),0.,1.);
    float nh=clamp(dot(n,h),0.,1.);
    float a=rough*rough,a2=a*a;
    float k=nh*nh*(a2-1.)+1.;
    float D=a2/(3.14159265*k*k);
    float Vis=.5/max(.00001,nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2));
    vec3 f0=mix(vec3(.04),base,metal);
    vec3 F=fresnel(f0,dot(h,v));
    vec3 key=((1.-F)*(1.-metal)*base/3.14159265+D*Vis*F)*nl*direct*3.25;
    vec3 r=reflect(d,n);
    vec3 spec=studio(r);
    if(useEnv>0.){
        float lon=dot(r.xz,r.xz)<1e-12?0.:atan(r.z,r.x);
        vec2 uv=vec2(.5+lon/6.2831853+rotation/360.,acos(clamp(r.y,-1.,1.))/3.14159265);
        spec=textureLod(panorama,uv,mix(1.,8.5,sqrt(rough))).rgb*exp2(ev)+fillLight*spec;
    }
    // Acabado torneado opcional.
    if(lathe>0. && length(radial)>1e-5){
        vec3 t=normalize(cross(toolAxis,radial));
        float g=abs(dot(n,toolAxis));
        float sweep=pow(max(0.,1.-abs(dot(t,h))),3.);
        float second=pow(max(0.,1.-abs(dot(t,normalize(vec3(.8,.5,.3)-d)))),5.);
        float marks=.96+.04*cos(310.*length(radial));
        vec3 streak=vec3(.105,.13,.16)+sweep*vec3(1.75,1.69,1.63)+second*vec3(.69,.83,.92);
        spec=mix(spec,streak*marks,lathe*g*g);
    }
    vec3 envF=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-nv,5.);
    vec3 ambient=base*(1.-metal)*(1.-envF)*(.23+.13*n.y);
    return key+ambient+spec*envF*(1.-.50*rough)+base*emit;
}
