#version 330 compatibility
uniform vec3 view;
// Fully developed steady Poiseuille flow. SI inputs, display coordinates in mm.
const float radius=.010, viscosity=.001, gradient=2.;
float velocity(float r){
 return gradient*max(0.,radius*radius-r*r)/(4.*viscosity);
}
float H(float x){return fract(sin(x*273.284)*4375.583);}
float gauss(float u,float s){return exp(-u*u/(s*s));}
vec3 metal(float h,float u){
 float a=asin(clamp(h,-1.,1.));
 vec3 c=vec3(.22,.31,.39)+vec3(.45,.48,.5)*gauss(a-.35,.42);
 c+=vec3(.64,.77,.92)*gauss(a+.77,.14)+.32*gauss(a+.33,.18);
 c*=1.-.86*gauss(a+.05,.14);
 c+=.52*gauss(a-.68,.08)+.6*gauss(a-1.2,.18);
 return c*(.95+.08*H(floor(u*38.))+.016*sin(u*37.));
}
void main(){
 vec2 p=(gl_FragCoord.xy-.5*view.xy)/view.x*114.;
 p.y=-p.y;
 float t=view.z,x=p.x,y=p.y,r=abs(y),u=abs(x);
 vec3 cyan=vec3(.18,.84,1.),gold=vec3(1,.67,.16);
 vec3 c=vec3(.023,.048,.081)+vec3(.018,.081,.127)*exp(-.0013*dot(p,p));
 vec2 grid=abs(mod(p+2.5,5.)-2.5);
 c+=.021*(1.-smoothstep(.01,.092,min(grid.x,grid.y)));
 c*=1.-.31*gauss(y+14.,1.5);
 if(r<11.6){
  c=vec3(.021,.103,.17)+vec3(.026,.12,.145)*gauss(y+5.,4.);
  c+=vec3(.058,.245,.29)*pow(r/11.6,3.);
  if(r<10.){
   // Optical section through the axis. Each stream follows its own physical radius.
   for(int i=0;i<43;i++){
    float k=float(i),b=(k-21.)*.468;
    float s=velocity(abs(b)*.001)*1000.;
    float z=mod(x-t*s+H(k+6.)*25.,11.+H(k)*16.);
    float w=.28+s*.058;
    float line=gauss(y-b,.048);
    c+=cyan*(.16*line+(.36+.47*H(k+7.))*gauss(y-b,.075)*gauss(z-4.,w));
    c+=vec3(.51,.93,1.)*gauss(y-b,.081)*gauss(z-4.,.128);
   }
   // A sheet of dye is injected every two seconds at x = -40 mm.
   float age=mod(t+.11,2.);
   float v=velocity(y*.001)*1000.;
   float slope=-gradient*y*.001/(2.*viscosity)*age;
   float dx=(x+40.-age*v)/sqrt(1.+slope*slope);
   float alpha=smoothstep(0.,.07,age)*(1.-smoothstep(1.57,2.,age));
   c+=gold*alpha*(.49*gauss(dx,.59)+1.06*gauss(dx,.117));
   c+=vec3(.75,.28,.045)*alpha*gauss(dx,1.6)*.34;
   c+=.23*cyan*gauss(r-9.94,.07);
  }else{
   c=mix(c,metal(y/11.6,x),.43);
   c+=.58*gauss(r-10.1,.09);
  }
  c+=vec3(.5,.76,.94)*(.59*gauss(y-9.,.26)+.29*gauss(y+8.96,.16)+.78*gauss(r-11.36,.09));
  c+=.16*gauss(y-7.98,.55);
  c*=1.-.6*smoothstep(40.,44.,u);
 }
 if(u>43.&&r<13.2){
  float v=u-43.;
  c=metal(y/13.2,x);
  c*=.47+.53*smoothstep(0.,.6,v);
  if(v>4.&&v<6.)c*=.19;
  if(v>9.)c*=.68+.12*sin(v*13.);
  c+=.55*gauss(v-.37,.18)+.32*gauss(v-6.4,.17);
  if(abs(v-2.)<.24)c*=.33;
 }
 if(u>50.&&u<52.6&&r<15.2)c=metal(y/15.2,x)*(.5+.5*smoothstep(50.,50.5,u));
 if(u<40.1&&y< -12.55&&y> -14.){
  float tick=abs(mod(x+1.,2.)-1.);
  float h=abs(mod(x+5.,10.)-5.)<.12?1.35:.55;
  if(tick<.065&&-y-12.55<h)c+=cyan*.65;
 }
 gl_FragColor=vec4(c,1.);
}
