#version 330
uniform mat4 vp,solar,localSun;
uniform mat3 basis;
uniform vec3 eye;
uniform float lens,tm,sec,storm,dawn,flash,wide;
uniform sampler2D signs;
uniform sampler2D field,letters;
uniform sampler2DShadow shade,actor;
uniform vec3 light,burst;
uniform float rimGain,glint,normalBlend,hull;
// Optional look for the active light. Neutral values leave the original presets unchanged.
uniform vec4 lookZenith,lookHorizon,lookSky,lookHaze,lookRim;
uniform vec3 lookKey,lookShade;
uniform float lookFog;

#define sun light
const vec3 air=vec3(.757,.868,1.);
const vec3 gold=vec3(1.,.817,.53);
const vec3 ink=vec3(.141,.083,.167);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
vec3 ray(vec2 uv){return normalize(basis*vec3((uv*2.-1.)*vec2(.5625,1.)*lens,-1.));}
float noise(vec2 p){return textureLod(field,p,0.).x;}
float hash(vec2 p){
    vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
vec3 sky(vec3 d){
    float h=d.y;
    vec3 col=mix(vec3(.937,.962,1.),vec3(.183,.618,.995),smoothstep(-.05,.435,h));
    col=mix(col,vec3(.029,.283,.826),smoothstep(.31,.98,h));
    vec2 p=d.xz/max(h,.025);
    float a=noise(p*.107+tm*.0019)*.69+noise(p*.23)*.23+noise(p*.48)*.08;
    float cover=smoothstep(.605,.632,a)*smoothstep(.045,.16,h)*.86*min(1.,lookSky.x);
    col=mix(col,mix(vec3(.796,.883,1.),vec3(1.09,1.074,1.02),smoothstep(.607,.712,a)),cover);
    float l=length(d-sun);
    col=mix(col,mix(vec3(1.09,.575,.328),vec3(.375,.32,.697),smoothstep(.08,.58,h)),dawn*.81);
    col=mix(col,vec3(.049,.098,.254)+.185*a,storm);
    if(lookZenith.a>0.){
        // Graded dome: a soft horizon band, then cloud banks lit from the horizon color.
        vec3 dome=mix(lookHorizon.rgb,lookZenith.rgb,pow(smoothstep(-.06,.82,h),.62));
        dome=mix(dome,lookHorizon.rgb*.82,.55*(1.-smoothstep(-.3,.0,h)));
        dome=mix(dome,mix(dome*.74,dome*1.22+lookHorizon.rgb*.3,smoothstep(.607,.712,a)),cover);
        dome+=(.035*(a-.5))*(lookHorizon.rgb+lookZenith.rgb);
        col=mix(col,dome,lookZenith.a);
    }
    if(lookSky.y>0.&&h>-.05){
        vec2 sp=vec2(atan(d.x,d.z)*(.35+.65*sqrt(max(0.,1.-h*h))),asin(clamp(h,-1.,1.)))*46.;
        for(int i=0;i<2;i++){
            vec2 cell=floor(sp),f=fract(sp)-.5;
            float rnd=hash(cell+float(i)*17.3);
            vec2 off=vec2(hash(cell+3.1),hash(cell+7.7))*.6-.3;
            float mag=smoothstep(.9,1.,rnd);
            float twinkle=.72+.28*sin(sec*(1.6+4.*rnd)+rnd*90.);
            col+=mix(vec3(.75,.86,1.25),vec3(1.2,1.02,.8),hash(cell+1.7))*lookSky.y*twinkle*smoothstep(-.02,.12,h)
                *(1.-.8*cover)*mag*(1.5*exp(-dot(f-off,f-off)*(260.-170.*mag))+.02*exp(-dot(f-off,f-off)*22.));
            sp=sp*2.13+11.;
        }
    }
    if(lookSky.z>0.){
        float disc=1.-smoothstep(.066,.071,l);
        float mare=.82+.18*noise(d.xy*3.1+.37)-.2*smoothstep(.5,.62,noise(d.zy*2.3+.11));
        col=mix(col,vec3(1.06,1.1,1.16)*mare,disc*lookSky.z);
        col+=lookSky.z*vec3(.36,.5,.82)*(.34*exp(-l*5.)+.2*exp(-l*1.5));
    }
    return col+(1.-storm)*lookSky.w*gold*(.18*exp(-l*2.7)+.96*exp(-l*10.)+1.4*(1.-smoothstep(.059,.061,l)));
}

#scene
