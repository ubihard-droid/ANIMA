float blinkGT(float t,float at){
    float u=t-at;
    return smoothstep(-.088,-.006,u)*(1.-smoothstep(.025,.159,u));
}
vec3 pantallaGT(vec3 d){
    float t=view.z;
    float closed=max(max(blinkGT(t,1.36),blinkGT(t,3.97)),max(blinkGT(t,4.28),max(blinkGT(t,7.3),blinkGT(t,10.76))));
    vec2 uv=objectPoint.zy;
    vec2 eye=vec2(abs(uv.x)-.145,uv.y-.01);
    float h=mix(.0665,.0075,closed);
    vec2 axes=vec2(.036,h);
    float r=min(axes.x,axes.y);
    float sdf=length(max(abs(eye)-axes+r,0.))-r;
    float rim=pow(1.-clamp(abs(dot(norm,d)),0.,1.),3.);
    vec3 glass=vec3(.003,.011,.026)+vec3(.009,.031,.064)*smoothstep(-.04,.16,uv.y);
    glass+=vec3(.10,.17,.21)*rim;
    glass+=vec3(.023,.033,.05)*smoothstep(.035,.044,uv.y+.14*uv.x);
    vec3 light=vec3(.033,1.55,2.95);
    float lit=smoothstep(.096,.11,objectPoint.x);
    return glass+light*lit*(1.-smoothstep(-.001,.001,sdf)+.065*exp(-max(sdf,0.)*56.));
}
