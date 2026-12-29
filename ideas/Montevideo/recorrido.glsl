float travel;
float offsetX;
vec3 route(float s,out float a){
    float rad=1.65;
    float q=rad*.78539816;
    a=clamp((s+q)/rad,0.,1.57079633);
    return vec3(-rad+rad*sin(a)+min(0.,s+q),0.,rad-rad*cos(a)+max(0.,s-q));
}
Frame around(Frame f){
    float a;
    vec3 center=route(f.p.x+offsetX,a);
    mat3 m=angles(vec3(0,-degrees(a),0));
    return Frame(center+m*vec3(0,f.p.yz),m*f.r,f.scale);
}
