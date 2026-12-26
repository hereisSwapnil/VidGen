in vec3 center;
in vec4 settings;
in vec3 axis;
in float tint;
out vec2 st;
flat out vec4 attrs;
flat out vec3 world;
flat out vec3 hue;
void main(){
    st=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;
    attrs=settings;
    world=center;
    int rgb=int(tint);
    hue=vec3((rgb>>16)&255,(rgb>>8)&255,rgb&255)/255.;
    vec3 offset=basis*vec3(st*settings.x,0.);
    if(dot(axis,axis)>0.){
        // Streaks and beams: the quad runs along a world axis and turns its face to the lens.
        vec3 side=normalize(cross(axis,eye-center)+vec3(1e-6,0.,0.));
        offset=side*st.x*settings.x+axis*st.y;
    }
    gl_Position=vp*vec4(center+offset,1.);
}
