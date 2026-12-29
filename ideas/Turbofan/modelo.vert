#version 330
uniform vec2 rpm;
uniform float flujo;
uniform vec4 cam;
uniform vec4 param;
uniform vec2 size;
uniform int scene;
#define T param.x
#define A cam.w
#define S cam.z
#define C cos(A)
#define D sin(A)

in vec3 pos,nor,tag;
out vec3 n,q,id;
vec3 turn(vec3 v,float a){return vec3(v.x,v.y*cos(a)-v.z*sin(a),v.z*cos(a)+v.y*sin(a));}
vec3 eye(vec3 v){return vec3(C*v.x+D*v.z,v.y,C*v.z-D*v.x);}
void main(){
 float a=T*(tag.y==1?rpm.x*.104719755:tag.y==2?rpm.y*.104719755:0.);
 q=turn(pos,a);n=eye(turn(nor,a));id=tag;
 vec3 v=eye(q-vec3(cam.xy,0));
 gl_Position=vec4(v.xy*vec2(1,size.x/size.y)*2/S,-v.z*.12,1);
}