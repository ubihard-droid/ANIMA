#version 330
in vec2 uv;
uniform vec4 cam,param;
uniform sampler2D tex,hud;
uniform vec2 size;
out vec4 frag;
void main(){
 vec2 p=vec2(uv.x,1.-uv.y);
 vec3 c=texture(tex,uv).rgb+vec3(.014,.047,.069)*exp(-6.*dot(uv-.5,uv-.5));
 vec2 grid=abs(fract(p*vec2(32,18))-.5)/fwidth(p*vec2(32,18));
 c+=.017*(1.-smoothstep(0.,1.25,min(grid.x,grid.y)));
 float y=p.y;
 int line=clamp(int(floor((y-.27)/.154)),0,3);
 float age=param.x-cam[line];
 float show=y<.26?1.:smoothstep(-.02,.42,age);
 if(y>.27&&y<.882&&p.x>.059&&p.x<.941){
    float v=fract((y-.27)/.154);
    c+=vec3(.028,.067,.085)*show*(1.-smoothstep(.0,.64,age-3.))*(1.-smoothstep(.45,.5,abs(v-.5)));
    if(abs(v-.985)<.003&&p.x<.06+.88*smoothstep(0.,.9,age))c+=vec3(.1,.26,.33);
 }
 vec4 label=texture(hud,p);
 c=mix(c,label.rgb,label.a*show);
 if(y>.908&&y<.923&&p.x>.068&&p.x<.932){
   float u=(p.x-.068)/.864;
   c=mix(vec3(.15,.22,.31),u<param.y?vec3(.15,.74,.98):vec3(1.,.77,.11),1.-smoothstep(param.z-.01,param.z,u));
 }
 frag=vec4(c*param.w,1);
}
