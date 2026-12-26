#version 330 compatibility
uniform vec3 view;
const float TAU=6.28318530718;

float hash(vec2 p){
    vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    v+=dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
void main(){
    vec2 p=(gl_FragCoord.xy-.5*view.xy)/view.y;
    p.y=-p.y;
    float t=TAU*view.z/8.;
    vec2 drift=vec2(cos(t),sin(t));
    vec3 col=mix(vec3(.046,.117,.21),vec3(.012,.015,.078),smoothstep(-.2,.5,p.y));
    vec2 grid=p*95.;
    float star=hash(floor(grid));
    col+=smoothstep(.97,1.,star)*exp(-110.*dot(fract(grid)-.5,fract(grid)-.5))*(.7+.3*sin(t+star*600.));
    for(int k=0;k<3;k++){
        float layer=float(k);
        float x=p.x+.17*layer+.09*sin(t+layer)+.14*p.y;
        float y=p.y-.025-.073*layer-.095*sin(4.*x+t)-.045*sin(x*9.-t)-.025*noise(vec2(x*18.,layer)+drift);
        float ray=.25+.55*noise(vec2(45.*x,layer)+drift)+.2*noise(vec2(155.*x,layer)+drift);
        vec3 tint=mix(vec3(.04,.95,.67),vec3(.52,.16,.93),smoothstep(.0,.19,y+.045*sin(5.*x)));
        col+=tint*ray*exp(-max(y,0.)*10.)*smoothstep(-.02,.012,y)*.85;
    }
    float ridge=-.16+.14*abs(p.x)+.11*(noise(vec2(p.x*6.,3.))-.5)+.04*noise(vec2(p.x*33.,5.));
    col=mix(col,vec3(.024,.046,.106),1.-smoothstep(ridge-.002,ridge,p.y));
    if(p.y<-.19){
        float d=-p.y-.19;
        float s=noise(vec2(p.x*15.,d*165.)+drift);
        col=vec3(.02,.05,.11)+vec3(.06,.45,.46)*s*s*(.6+.4*cos(7.*p.x+t+d*4.))*exp(-4.*d);
    }
    gl_FragColor=vec4(col,1.);
}
