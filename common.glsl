uniform sampler2D panorama;
uniform float fillLight, useEnv, rotation, ev, blur, backdrop, linearOut;
uniform float samples, bounces, shutter, aperture, focus, gi;
float hash12(vec2 p);
vec3 studio(vec3 d);

vec3 skyLight(vec3 d, int bounce){
    if(useEnv==0. || (bounce==0 && backdrop==0.))return studio(d);
    d=normalize(d);
    float lon=dot(d.xz,d.xz)<1e-12?0.:atan(d.z,d.x);
    vec2 uv=vec2(.5+lon/6.2831853+rotation/360.,acos(clamp(d.y,-1.,1.))/3.14159265);
    vec3 env=textureLod(panorama,uv,bounce==0 ? 0. : blur).rgb*exp2(ev);
    return bounce==0 ? env : env+fillLight*studio(d);
}
vec3 diffuseRay(vec3 n,vec2 seed){
    float a=6.2831853*hash12(seed+87.);
    float r=hash12(seed+91.);
    vec3 t=normalize(cross(n,abs(n.y)<.99?vec3(0,1,0):vec3(1,0,0)));
    return sqrt(r)*(cos(a)*t+sin(a)*cross(n,t))+sqrt(1.-r)*n;
}
// Monte Carlo mixture for the base surface. Preserve expected specular weight.
bool scatterBase(inout vec3 weight, inout vec3 o,inout vec3 d,
                 vec3 p,vec3 n,vec2 seed,float fall){
    if(gi==0.)return false;
    if(hash12(seed+182.)<.5){
        weight*=2.*vec3(.05,.055,.065)*fall;
        o=p+.003*n; d=diffuseRay(n,seed);
        return true;
    }
    weight*=2.;
    return false;
}
void lensRay(inout vec3 o,inout vec3 d,vec3 f,vec3 right,vec3 up,vec2 seed,float distanceToTarget){
    float angle=6.2831853*hash12(seed+11.);
    float radius=aperture*sqrt(hash12(seed+13.));
    vec3 delta=radius*(right*cos(angle)+up*sin(angle));
    float z=focus>0.?focus:distanceToTarget;
    o+=delta;
    d=normalize(d*z/max(dot(f,d),.001)-delta);
}
vec4 outputColor(vec3 c){
    c=max(c,vec3(0));
    if(linearOut>0.)return vec4(c,1.);
    c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
    return vec4(pow(c,vec3(.454545)),1.);
}
