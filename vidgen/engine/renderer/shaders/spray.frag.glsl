in vec2 st;
flat in vec4 attrs;
flat in vec3 world;
flat in vec3 hue;
out vec4 color;
vec2 spin(vec2 p,float angle){
    float s=sin(angle),c=cos(angle);
    return vec2(c*p.x-s*p.y,s*p.x+c*p.y);
}
// Story particles: kinds 4 and up carry their own color and, for streaks, a world axis.
vec4 story(float kind,float r){
    float a=attrs.y,seed=attrs.w;
    vec3 c=hue;
    bool ambient=false;
    if(kind<4.5){
        // Streak: rain and speed lines. Bright head, fading tail.
        a*=(1.-smoothstep(.15,1.,abs(st.x)))*(1.-smoothstep(.5,1.,abs(st.y)))*mix(.3,1.,.5-.5*st.y);
        c*=1.15;ambient=true;
    }else if(kind<5.5){
        // Glow dot: fireflies, embers and dust in a sunbeam.
        a*=exp(-r*4.6);
        c*=1.+2.4*exp(-r*22.);
    }else if(kind<6.5){
        // Four-point sparkle that twinkles on its own clock.
        float tw=.5+.5*sin(tm*8.+seed*53.);
        vec2 q=spin(st,.4*sin(tm*1.7+seed*9.));
        float star=exp(-abs(q.x)*30.-abs(q.y)*3.4)+exp(-abs(q.y)*30.-abs(q.x)*3.4)+.9*exp(-r*16.);
        a*=min(1.,star)*(.25+.75*tw)*(1.-smoothstep(.6,1.,r));
        c=mix(c,vec3(1.),.6*exp(-r*18.))*2.3;
    }else if(kind<7.5){
        // Flame puff: noise eats the rim. The seed is age, so color cools as it rises.
        vec2 p=st*.19+vec2(seed*3.7,seed*1.9)+vec2(0.,-.42)*tm;
        float f=noise(p)*.62+noise(p*2.4)*.38;
        float body=1.-smoothstep(.12,.92,r+1.5*(f-.5)+.22*st.y);
        a*=body;
        vec3 core=mix(c,vec3(1.),.62)*2.7,mid=c*2.1,ash=c*c*vec3(.75,.5,.4);
        float heat=sat(seed*1.15+.42*r);
        c=mix(mix(core,mid,smoothstep(0.,.5,heat)),ash,smoothstep(.5,1.,heat));
    }else if(kind<9.5){
        // Confetti (8) and leaves (9): a tumbling card that flashes as it turns over.
        vec2 q=spin(st,tm*(1.6+3.*seed)+seed*41.);
        float flip=cos(tm*(4.+5.*seed)+seed*17.);
        q.x/=max(.16,abs(flip));
        float inside;
        if(kind<8.5)inside=step(abs(q.x),.82)*step(abs(q.y),.5);
        else{
            inside=1.-smoothstep(.0,.08,abs(q.x)-.52*(1.-q.y*q.y)*(1.-.25*q.y));
            inside*=step(abs(q.y),.98);
            c*=1.-.3*exp(-abs(q.x)*14.);
        }
        if(inside<.01)discard;
        a*=inside;
        c*=flip>0.?1.08:.66;ambient=true;
    }else if(kind<10.5){
        // Heart with a soft gloss.
        vec2 q=vec2(st.x,st.y+.12)*1.28;
        float h=q.x*q.x+q.y*q.y-1.;
        h=h*h*h-q.x*q.x*q.y*q.y*q.y;
        a*=1.-smoothstep(-.035,.0,h);
        c*=.86+.3*st.y;
        c+=.55*exp(-dot(st-vec2(-.32,.34),st-vec2(-.32,.34))*16.);
    }else if(kind<11.5){
        // Light shaft: soft across, fading from the source at st.y=-1 to the far end.
        float shimmer=.75+.25*noise(vec2(st.x*.05+seed,tm*.03+seed*3.));
        a*=pow(1.-abs(st.x),1.7)*(1.-smoothstep(-.35,1.,st.y))*smoothstep(-1.,-.86,st.y)*shimmer;
        c*=1.5;
    }else if(kind<12.5){
        // Fog: wide, soft and lit from above.
        vec2 drift=st*.11+vec2(seed*5.3,seed*2.1)+vec2(.012,-.004)*tm;
        float density=.62*noise(drift)+.38*noise(2.3*drift);
        a*=sq(1.-r)*clamp(.3+1.1*density,.2,1.3);
        c*=mix(.72,1.1,sat(.5+.5*st.y));ambient=true;
    }else{
        // Shock ring for impacts.
        float rad=sqrt(r);
        a*=exp(-sq((rad-.84)/.06))+.1*exp(-sq((rad-.66)/.16));
        c*=1.9;
    }
    if(ambient)c*=mix(vec3(1.),vec3(.49,.647,.99),storm)*mix(lookShade,lookKey,.6);
    return vec4(c,a);
}
void main(){
    float r=dot(st,st);
    if(attrs.z>3.5){
        if(r>1.&&(attrs.z<3.5||(attrs.z>4.5&&attrs.z<7.5)||attrs.z>11.5))discard;
        color=story(attrs.z,r);
        return;
    }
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
