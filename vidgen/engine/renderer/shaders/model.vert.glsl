in vec3 pos,nrm,uv3;
in float kind,seed;
out vec3 P,N,Q;
flat out int k,finishKind;
flat out float seedValue;
void main(){
    finishKind=int(kind);
    k=(finishKind>=91&&finishKind<=99)?18:finishKind;seedValue=seed;
    P=pos;Q=uv3;N=nrm;
    if(k==20)deform(P,N);
    if(hull>0.){
        // Ink contour for painted props: the same inverted hull the cast wears,
        // held to a steady width on screen so a pen and a bus read alike.
        if(k!=18||finishKind>=95||seed<0.){gl_Position=vec4(0.,0.,2.,1.);return;}
        P+=normalize(N)*clamp(length(eye-P)*lens*.014,.0018,.028)*hull;
        k=3;
    }
    gl_Position=vp*vec4(P,1.);
}
