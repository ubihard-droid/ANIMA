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

in vec3 n,q,id;out vec4 frag;
void main(){
 int z=int(id.z+.5),m=int(id.x+.5);
 bool shafts=scene>=12&&scene<=14||scene==22;
 if(m==9&&param.y>.01)discard;
 if(shafts&&(z==1||z==3||z==4||z==8||z==10||((z==7||z==9)&&id.y<.5)))discard;
 if(!shafts&&z!=5&&q.z>param.y&&!(z==2&&param.z>.5))discard;
 if(shafts&&z==6&&q.z>0.&&(scene==12||scene==14||scene==22))discard;
 vec3 N=normalize(n);if(N.z<0)N=-N;
 vec3 r=reflect(vec3(0,0,-1),N);
 float l=.18+.47*max(0.,dot(N,normalize(vec3(-.42,.79,.45))))+.15*N.z;
 float spec=.63*exp(-18.*abs(r.y-.61))+.39*exp(-16.*abs(r.y+.45))+.51*exp(-12.*abs(r.x+.69));
 spec+=.21*smoothstep(.72,.9,r.y)+.14*smoothstep(.6,.95,-r.x);
 float rad=length(q.yz);
 vec3 base=m==1?vec3(.75,.84,.92):m==2?vec3(.11,.25,.38):m==3?vec3(.16,.21,.28):m==4?vec3(1,.71,.05):m==5?vec3(.41,.51,.62):m==6?vec3(.09,.78,1):m==7?vec3(1,.62,.07):vec3(.82,.55,.34);
 if(shafts&&id.y>.5)base=mix(base,id.y<1.5?vec3(.025,.71,1):vec3(1,.65,.055),.81);
 float ao=.76+.24*smoothstep(.0,.21,abs(length(q.yz)-.8));
 if(m==9){
 base=vec3(.35,.43,.52)+.08*smoothstep(.25,.45,fract((q.x+rad)*39.));
 }
 if(z==2&&m==3&&q.x< -3.47){
 float spiral=cos(atan(q.z,q.y)-T*.71-16.*rad);
 base=mix(base,vec3(.96,.97,.98),smoothstep(.86,.93,spiral));
 }
 if(z==1&&m==2){
 float arc=atan(q.z,q.y);
 base*=1.-.48*smoothstep(.985,.998,cos(arc*9.));
 if(cos(q.x*66.)>.85&&cos(arc*9.)>.964)base+=.19;
 }
 if(z==7&&scene==7)base=id.y>.5?vec3(.11,.75,.97):vec3(.87,.68,.3);
 if(z==7&&scene==8)base=mix(base,vec3(.92,.55,.2),.59*smoothstep(-2.5,.0,q.x));
 float grain=sin(1524.*q.x+sin(q.x*380.))*.014;
 vec3 col=(base*(l+.085+grain)+spec*(.26+.38*base)+vec3(.17,.26,.35)*pow(1.-N.z,3.))*ao;
 if(z==2&&m==1)col*=.60+.45*smoothstep(.49,1.92,rad);
 if(z==7||z==9)col*=.73+.28*smoothstep(.62,1.02,rad);
 if(z==1&&m==2)col+=vec3(.03,.065,.12)*smoothstep(.67,.96,r.y);

 if(shafts&&id.y>.5){
 bool active=scene==12||(scene==13?id.y>1.5:id.y<1.5);
 col=active?col+base*(.12+.24*pow(.5+.5*cos(3.*q.x+T*6.),6.)):col*.38;
 }
 if(z==8||z==9)col+=vec3(.31,.074,.006)*exp(-abs(q.x-.83)*2.);
 if(z==1&&q.z<0.&&param.y<.1)col*=.82;
 frag=vec4(col,1);
}