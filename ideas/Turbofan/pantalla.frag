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

in vec2 uv;out vec4 frag;
uniform sampler2D tex,hud,depth;
float hash(vec2 v){vec3 p=fract(v.xyx*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float noise(vec2 v){vec2 i=floor(v),u=fract(v);u=u*u*(3.-2.*u);return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+1.),u.x),u.y);}
float bell(float x){return exp(-x*x);}
void main(){
 vec2 v=(uv-.5)*vec2(1,size.y/size.x)*S;
 vec2 w=v/vec2(C,1)+cam.xy;float x=w.x,y=abs(w.y);
 vec3 bg=mix(vec3(.023,.042,.081),vec3(.094,.177,.25),exp(-4.*dot(uv-.5,uv-.5)));
 vec2 grid=abs(fract(v*2.)-.5)/fwidth(v*2.);
 bg+=.021*(1.-smoothstep(0.,1.,min(grid.x,grid.y)));
 vec4 obj=texture(tex,uv);
 float z=texture(depth,uv).r;
 float occ=0.;
 if(z<.99){
 vec2 dir=vec2(.96,.28);
 for(int i=1;i<=16;i++){
 dir=mat2(-.737,.676,-.676,-.737)*dir;
 float s=.003+float(i)*.005;
 float dz=(z-texture(depth,uv+dir*s*size.x/(S*size)).r)*16.67;
 occ+=smoothstep(.001,.009,dz)*(1.-smoothstep(.03,.29,dz));
 }}
 vec3 col=bg*(1.-obj.a)+pow(obj.rgb,vec3(.84))*1.09*(1.-.039*occ);
 col+=vec3(.03,.06,.083)*bell((uv.y-.55)*3.)*(1.-obj.a);

 if(param.y<.3&&!(scene>=12&&scene<=14||scene==22)){
 float k=clamp((x-.19)/.99,0.,1.);
 if(x>-.15&&x<2.6&&y>.36&&y<1.45){
 vec2 st=vec2((x-.21)*4.-T*3.8,(y-.89)*15.);
 st.y+=.49*noise(st*1.64)+.2*sin(x*17.-T*6.);
 float fbm=.0,amp=.62;
 for(int j=0;j<5;j++){
 fbm+=amp*noise(st);
 st=mat2(1.65,1.23,-1.23,1.65)*st+vec2(T*1.4,4.);
 amp*=.53;
 }
 float r=abs(y-.89+.022*sin(12.*x-6.*T)+.05*(fbm-.56));
 float width=.014+.141*pow(max(0.,sin(k*3.14)),.67);
 float heat=bell(r/width)*(1.-smoothstep(.73,1.19,x))*smoothstep(.19,.24,x);
 float f=clamp(heat*(.34+fbm*.94)+.84*(fbm-.64)*sqrt(heat),0.,1.);
 col+=vec3(.47,.093,.014)*bell((x-.72)*2.52)*bell((y-.89)*4.9);
 vec3 fire=mix(vec3(1.,.124,.012),vec3(1.,.65,.055),smoothstep(.2,.65,f));
 fire=mix(fire,vec3(1.,.984,.79),smoothstep(.62,.96,f));
 col=mix(col,fire,smoothstep(.046,.39,f));
 col+=vec3(.08,.23,.57)*bell((x-.277)*18.)*bell((r-.043)*73.);
 }
 if(scene==10&&x>.05&&x<1.18){
 float r=(x-.05)/1.13;
 float q=abs(y-.89)-.196*pow(sin(3.14159*r),.5);
 col+=vec3(.13,.65,1)*bell(q/.008)*(.45+pow(fract(x*3.-T*1.75),3.));
 }
 float bypass=scene==6||scene==7||scene==8||scene==9||scene==10||scene==11||scene==15||scene==21?0.:1.;
 float core=scene==10||scene==9||scene==7||scene==3||scene==4||scene==20?0.:1.;
 for(int j=0;j<2;j++){
 float h=float(j);
 float mid=j==0?1.49+.16*smoothstep(-3.1,-1.8,x)-.134*smoothstep(.2,3.,x):.79+.135*clamp((x+2.48)/2.48,0.,1.)-.04*smoothstep(.0,1.,x)-.197*clamp((x-1.26)/1.74,0.,1.);
 float width=j==0?.37-.135*smoothstep(-3.,-1.9,x)+.045*smoothstep(.6,4.,x):.161-.111*clamp((x+2.5)/2.5,0.,1.)+.143*clamp((x-1.36)/1.64,0.,1.);
 float dy=(y-mid)/width;
 if(abs(dy)<1.4){
 float freq=j==0?2.:1.;
 float lane=round(dy*freq);float q=(dy*freq-lane)*width/freq;
 float b=fract((x+6.)*(j==0?1.14:1.85)-T*(j==0?1.31:1.56)+lane*1.237+sign(w.y)*.2);
 float a=bell(q/.006)*(.39+.74*pow(b,4.))+bell(q/.015)*smoothstep(.78,.97,b)+.093*bell(q/.05);
 if(j==1)a*=1.-.97*smoothstep(.0,.2,x)*(1.-smoothstep(1.08,1.28,x));
 if(scene==0&&x< -2.42)a*=smoothstep(-3.0,-2.42,x);
 if(scene==11&&x<1.12)a=0.;
 if(scene==16||scene==17){
 if(j==0)a*=1.4;else a*=.53;
 }
 if(j==0&&x>-.45&&x<3.4)a*=smoothstep(1.31,1.38,y);


 vec3 tint=j==0?vec3(.08,.72,1):mix(vec3(.22,1,.85),vec3(1,.31,.035),smoothstep(.02,.24,x));
 col+=flujo*tint*a*.86*(j==0?bypass:core)*(1.-smoothstep(1.,1.18,abs(dy)))*smoothstep(-5.8,-4.,x)*(1.-smoothstep(4.3,6.2,x));
 }}
 }
 if(size.x>size.y){
 float shadow=max((1.-smoothstep(.0,.28,uv.y)),smoothstep(.70,1.,uv.y));
 col=mix(col,vec3(.037,.067,.118),shadow*.93);
 }
 if(scene==5&&uv.y>.79&&uv.y<.85){
 for(int j=0;j<11;j++){
 vec2 dd=(uv-vec2(.585+float(j)*.021+(j==10?.019:0.),.82))*vec2(1.7778,1.);
 float radius=length(dd);
 float glow=1.-smoothstep(0.,.019,radius);
 vec3 color=j==10?vec3(.16,1.,.76):vec3(.12,.75,1.);
 col=mix(col,color,(1.-smoothstep(.009,.011,radius))*.97);
 }}
 vec4 label=texture(hud,vec2(uv.x,1.-uv.y));
 frag=vec4(mix(clamp(col,0.,1.),label.rgb,label.a)*param.w,1);
}