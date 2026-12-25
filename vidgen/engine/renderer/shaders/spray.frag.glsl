in vec2 st;
flat in vec4 attrs;
flat in vec3 world;
out vec4 color;
void main(){
    float r=dot(st,st);
    if(r>1.)discard;
    float a=attrs.y;
    vec3 c=vec3(1.18,1.21,1.23);
    if(attrs.z==1.){
        vec2 p=st*.137+attrs.ww+vec2(.02,.11)*tm;
        float f=noise(p)*.65+noise(p*2.7)*.23+noise(p*5.7)*.12;
        float edge=r+.84*(f-.47);
        vec3 normal=basis*vec3(st,sqrt(1.-r));
        float sunlit=dot(normal,light)*.47+.139+.074*(world.y+.28*world.z)/max(.6,attrs.x)-.81*(f-.5);
        c=mix(vec3(.287,.325,.639),vec3(1.276,1.19,1.08),sat(sunlit+.073));
        c+=vec3(.993,.824,.652)*smoothstep(.19,.89,edge)*sat(.77+dot(normal,light));
        a*=1.-smoothstep(.006,1.,edge);
    }else if(attrs.z>=2.){
        // Advect the density texture with each puff rather than hardening its rim.
        vec2 drift=st*.13+attrs.ww+vec2(.017,-.034)*tm;
        float density=.67*noise(drift)+.33*noise(2.6*drift);
        a*=sq(1.-r)*clamp(.52+density,.35,1.36);
        if(attrs.z>2.5)c=mix(vec3(.481,.554,.718),vec3(.963,.935,.957),sat(.42+st.y+.2*st.x));
    }
    else {
        float angle=atan(st.y,st.x)+tm*.64+attrs.w*6.;
        float rays=pow(abs(cos(angle*3.)),4.);
        float crystal=smoothstep(.018,.036,attrs.x);
        a*=1.-smoothstep(.25,mix(1.,.4+.60*rays,crystal),r);
    }
    c*=mix(vec3(1.),vec3(.49,.647,.99),storm);
    if(attrs.z>2.5)c+=vec3(.246,.102,.018)*dawn*sat(.62+st.y-st.x);
    c+=flash*vec3(2.23,1.24,.39)*exp(-length(world-burst)*.21);
    color=vec4(c,a);
}
