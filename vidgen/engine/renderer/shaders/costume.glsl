vec3 expression(vec2 p,vec3 c,float who){
    vec2 q=vec2(abs(p.x),p.y);
    bool mayor=who==4.;
    bool scared=mood==2;
    bool squint=mood==3;
    bool shut=mood==5;
    float side=sign(p.x);
    vec2 delta=q-vec2(.136,-.057);
    float brow=scared?.104:.077;
    float slant=(who==5.||mayor||who==3.)?.025:-.015;
    if(bar(q,vec2(.082,brow-slant),vec2(.207,brow+slant-.016*side))<.016)c=ink;
    if(squint){
        if(abs(abs(delta.y)-(.038-.47*delta.x))<.018&&abs(delta.x)<.074)c=ink;
    }else if(shut){
        if(abs(delta.y+.02-2.*sq(delta.x))<.015&&abs(delta.x)<.07)c=ink;
    }else if(scared||who==6.){
        float r=length(delta);
        if(r<.092)c=ink;
        if(r<.071)c=vec3(1.);
        if(length(delta+vec2(.025*side,-.013))<.028)c=ink;
    }else{
        float y=delta.y+.019*side*delta.x;
        if((length(delta*vec2(1.,.64))<.039&&y<.014)||bar(delta,vec2(-.067,.006),vec2(.067,.016))<.014)c=ink;
    }
    if(squint){
        if(length((p+vec2(0.,.268))*vec2(.72,1.))<.073)c=ink;
        if(length((p+vec2(0.,.268))*vec2(.72,1.))<.055&&abs(p.y+.268)>.009&&mod(q.x+.026,.059)>.012)c=vec3(.99);
    }else if(scared||who==5.){
        float talk=mayor?.026*cos(sec*32.):0.;
        vec2 d=(p+vec2(0.,.273))*vec2(mayor?.67:1.04,1.);
        float r=(who==5.?.04:.08)+talk;
        if(length(d)<r)c=ink;
        if(length(d)<r*.86&&length(d-vec2(0.,-.039))<r*.57)c=vec3(.88,.24,.31);
    }else{
        float h=p.y+(mayor||who==10.?.267:.222)-.179*p.x;
        if(who==3.||who==8.||who==9.){
            if(q.x<.067&&abs(h+2.7*sq(q.x))<.015)c=ink;
        }else{
        if(q.x<.107&&h<.014&&h>3.8*sq(p.x)-.049)c=ink;
        if(q.x<.068&&h<-.003&&h>3.8*sq(p.x)-.029)c=vec3(1.);
    }
    }
    if(mayor||who==5.||who==10.){
        vec2 d=q-vec2(.076,-.169);
        float must=length(vec2(d.x*.61,d.y+.25*d.x+.018*sin(q.x*20.)));
        if(must<(mayor?.043:.036))c=ink+vec3(.112,.051,.035)*smoothstep(.72,.88,fract(q.x*28.));
    }
    if((mayor||who==8.)&&scared&&p.x>.241){
        vec2 d=p-vec2(.302,.019+.046*sin(sec*8.));
        float r=length(d*vec2(1.,.58))+.24*d.y;
        if(r<.047)c=ink;
        if(r<.036)c=vec3(.34,.79,1.);
        if(length(d-vec2(-.008,-.019))<.012)c=vec3(1.);
    }
    return c;
}
vec3 clothes(float who){
    vec3 coal=vec3(.123,.125,.246),blue=vec3(.194,.62,.919),milk=vec3(1.,.964,.886);
    vec3 red=vec3(.959,.109,.145);
    vec3 c=who==3.?vec3(.047,.543,.538):who==4.?blue:who==5.?coal:who==6.||who==7.?milk:
        who==8.?red:who==9.?vec3(.974,.57,.058):who==10.?vec3(.05,.655,.568):vec3(.641,.244,.735);
    if(k==5){
        if(who==4.){
            c=mix(blue,milk,smoothstep(.04,.08,sin(39.*Q.x+3.*Q.z)));
            if(Q.y<.084||abs(Q.y-.89+.46*abs(Q.x))<.029)c=coal;
        }
        else{
            if(Q.y<.129)c=coal;
            if(who==5.||who==6.){
                if(Q.y>.38+2.01*abs(Q.x)&&Q.z>0.)c=who==6.?coal:milk;
                if(abs(Q.x)<.032&&Q.y>.45)c=red;
            }
            if(who==3.&&abs(Q.x)>.188)c=vec3(.18,.216,.349);
            if(who==3.&&abs(abs(Q.x)-.21)<.008&&fract(Q.y*13.)>.28)c=gold;
            if(Q.y>.83&&who>=9.)c=milk;
            if(who==7.&&abs(Q.x)<.175&&abs(Q.y-.35)<.136)c=vec3(.774,.834,.948);
        }
        if(who>=9.)c*=1.+.065*sin(44.*Q.x)*sin(44.*Q.y)+.046*cos(22.*Q.y);
        if(abs(Q.y-.108)<.006&&fract(Q.x*24.)>.29)c=milk;
        if(Q.z>0.){
            if(abs(Q.x)<.015)c=coal;
            if(length(vec2(Q.x-.049,mod(Q.y+.014,.211)-.105))<.032)c=gold;
            if(abs(abs(Q.x)-.212)<.083&&abs(Q.y-.392)<.015)c=ink;
        }
    }else if(k==6){
        if(who==4.)c=mix(blue,milk,step(0.,sin(38.*Q.x+3.*Q.y)));
        if(who==3.){
            c=vec3(.411,.147,.084)+.048*sin(atan(Q.x,Q.z)*18.);
            if(Q.z>.42)c=vec3(.324,.114,.068);
            if(abs(Q.y-.29)<.012)c=gold;
        }
        if(who==12.)c=red+.06*sin(Q.y*86.);
        if(who==10.)c=Q.y<.269?vec3(.88,.514,.119):coal;
        if(who==11.&&Q.y<.34)c=coal;
        if(who==9.)c=vec3(.758,.342,.101);
        if(who==7.)c=milk+.031*sin(81.*Q.x);
    }else if(k==7){
        c=(who==3.)?vec3(.976,.698,.373):milk;
        if(who==4.&&length(Q)<.84&&abs(Q.y-.21)<.018)c=blue;
        if(who==9.)c=vec3(.353,.135,.081);
        if(who==10.)c=coal;
        if(who==11.)c=vec3(.418,.163,.505);
    }
    return c;
}


// Faces of the customisable cast are drawn from palette rows 9 and up, which
// engine/characters/faces.py blends per frame: brows, lids, pupils and mouth.
float soft(float d,float w){return 1.-smoothstep(-w,w,d);}
float heartShape(vec2 p){
    p.x=abs(p.x);
    if(p.y+p.x>1.)return length(p-vec2(.25,.75))-.3536;
    vec2 a=p-vec2(0.,1.),b=p-.5*max(p.x+p.y,0.);
    return sqrt(min(dot(a,a),dot(b,b)))*sign(p.x-p.y);
}
float dropShape(vec2 d,float r){
    return d.y>0.?abs(d.x)-r*(1.-d.y/(2.3*r)):length(d)-r;
}
vec3 beanFace(vec2 p,vec3 c,float who){
    float aa=.7*(length(dFdx(p))+length(dFdy(p)))+.0004;
    float side=p.x<0.?-1.:1.;
    vec2 q=vec2(abs(p.x),p.y);
    vec3 eyeInk=palette[slot+7],lips=palette[slot+8],skin=palette[slot+1],hairTint=palette[slot+4];
    vec3 fa=palette[slot+9],fb=palette[slot+10],fc=palette[slot+11],fd=palette[slot+12],fe=palette[slot+13];
    vec3 ff=palette[slot+14],fg=palette[slot+15],fh=palette[slot+16],fi=palette[slot+17];
    int flags=int(fi.z+.5);
    bool whites=(flags&1)!=0,lashes=(flags&2)!=0,full=(flags&4)!=0,elder=(flags&8)!=0;
    vec2 e=q-vec2(.148,-.014);

    // Cheeks: a wider flush, then three hatch strokes when it is strong.
    c=mix(c,palette[slot+6],.6*fh.y*exp(-sq((q.x-.262)/.085)-sq((q.y+.135)/.05)));
    if(fh.y>.5){
        vec2 h=q-vec2(.262,-.137);
        float u=h.x-.5*h.y;
        float stroke=max(abs(u-.042*clamp(floor(u/.042+.5),-1.,1.))-.006,abs(h.y)-.027);
        c=mix(c,palette[slot+6]*.82,.75*sat(2.*fh.y-1.)*soft(stroke,aa));
    }
    if(elder){
        float d=min(abs(p.y-.243+.5*sq(p.x))+step(.15,q.x),abs(p.y-.198+.5*sq(p.x))+step(.1,q.x));
        d=min(d,bar(e,vec2(.108,.012),vec2(.146,.032)));
        d=min(d,bar(e,vec2(.11,-.022),vec2(.148,-.038)));
        d=min(d,abs(e.y+.122-1.3*sq(e.x))+step(.062,abs(e.x)));
        d=min(d,bar(q,vec2(.098,-.115),vec2(.128,-.2)));
        c=mix(c,c*.78,soft(d-.0052,aa));
    }
    if((flags&32)!=0)
        c=mix(c,hairTint*(.93+.07*sin(q.x*95.+p.y*38.)),soft(p.y+.262-1.25*sq(q.x),aa));
    if((flags&16)!=0){
        vec2 d=q-vec2(.07,-.148);
        c=mix(c,hairTint*.94,soft(length(vec2(d.x*.58,d.y+.3*d.x+.012*sin(q.x*20.)))-.04,aa));
    }

    // Brows.
    float lift=fa.x+fa.z*(side>0.?1.:-.4)+.07*(fb.y-1.);
    float curve=who==17.?2.9:lashes?1.7:elder?.9:0.;
    float reach=who==17.?.088:.076;
    float bx=clamp(e.x,-reach,reach);
    float by=.125+lift+fa.y*bx-curve*(bx*bx-.35*reach*reach);
    float db=length(vec2(e.x-bx,(e.y-by)/sqrt(1.+sq(fa.y-2.*curve*bx))))-(who==17.?.024:lashes?.0108:.015);
    c=mix(c,who==17.?hairTint:elder?mix(hairTint,eyeInk,.3):lashes?mix(eyeInk,skin,.16):eyeInk,soft(db,aa));

    // Eyes: the visible opening is an ellipse cut by two lids that meet on a
    // curved line when shut.
    float es=fb.y;
    vec2 r=es*vec2(.073,.081);
    float wk=side>0.?fe.x:0.;
    float open=sat(fb.x*(1.-wk));
    float nx=e.x/r.x;
    float y0=mix(fc.y,1.,wk)*.036*(1.-2.*min(nx*nx,1.4));
    float lidSlope=.9*fa.y*sat(5.*fb.z);
    float lidTop=r.y*(1.-2.*fb.z);
    float yt=mix(y0,lidTop+lidSlope*e.x,open);
    float yb=mix(y0,-r.y*(1.-2.*fc.x)-.5*fc.x*r.y*nx*nx,open);
    float region=max((length(e/r)-1.)*r.x,max(e.y-yt,yb-e.y));
    float rim=mix(.0135,.0215,open);
    float eyeA=1.-fc.z;
    if(whites){
        c=mix(c,eyeInk,eyeA*soft(region-rim-(lashes&&e.y>.5*(yt+yb)?.009:0.),aa));
        c=mix(c,vec3(1.),eyeA*soft(region,aa));
    }else if(fb.z>.02||open<.98)
        c=mix(c,eyeInk,eyeA*soft(max(abs(e.y-yt)-.013,abs(e.x)-1.27*r.x),aa));
    float inside=eyeA*soft(region,aa);
    vec2 pr=fd.x*vec2(.047,.06)*mix(1.,es,.6);
    vec2 pd=e-vec2(side*(-.011+.03*fd.y),-.008+.027*fd.z)*es;
    float iris=inside*(1.-fh.z)*soft((length(pd/pr)-1.)*pr.x,aa);
    c=mix(c,eyeInk,iris);
    c=mix(c,eyeInk+vec3(.34,.22,.17),.6*iris*smoothstep(-.15,-.95,pd.y/pr.y)*step(.6,fd.x));
    c=mix(c,vec3(1.),inside*(1.-fh.z)*soft(length(pd-vec2(-.012*side,.024)*fd.x)-.0145*fd.x,aa));
    c=mix(c,vec3(1.),.85*iris*soft(length(pd-vec2(.017*side,-.027)*fd.x)-.0065*fd.x,aa));
    if(fh.z>0.){
        float dh=heartShape((e-vec2(0.,-.066*es))/(.128*es))*.128*es;
        c=mix(c,vec3(.97,.19,.36),fh.z*eyeA*soft(dh,aa));
        c=mix(c,vec3(1.,.8,.85),fh.z*eyeA*soft(length(e-vec2(-.032*side,.03)*es)-.011,aa));
    }
    if(fc.z>0.)
        c=mix(c,eyeInk,fc.z*soft(max(abs(abs(e.y)-(.038-.47*e.x))-.016,abs(e.x)-.074),aa));
    if(lashes){
        float dl=1.;
        for(int i=0;i<3;i++){
            float fx=(.46+.26*float(i))*r.x;
            float fn=fx/r.x;
            float base=min(r.y*sqrt(max(0.,1.-fn*fn)),
                mix(mix(fc.y,1.,wk)*.036*(1.-2.*fn*fn),lidTop+lidSlope*fx,open))+.5*rim;
            vec2 dir=normalize(vec2(.4+.32*float(i),mix(-.55,1.-.34*float(i),open)));
            dl=min(dl,bar(e,vec2(fx,base),vec2(fx,base)+dir*(.031+.007*float(i)))-.0056);
        }
        c=mix(c,eyeInk,eyeA*soft(dl,aa));
    }
    if(fh.x>0.){
        vec3 water=vec3(.45,.8,1.);
        float fall=fract(sec*.55+.37*side);
        vec2 d=q-vec2(.176,-.118-.17*fall);
        float fade=fh.x*(1.-smoothstep(.72,1.,fall));
        c=mix(c,mix(c,water,.5),fh.x*soft(bar(q,vec2(.176,-.085),vec2(.176,-.118-.17*fall))-.0075,aa));
        float dd=dropShape(d,.023);
        c=mix(c,water*.6,fade*soft(dd-.0075,aa));
        c=mix(c,water,fade*soft(dd,aa));
        c=mix(c,vec3(1.),fade*soft(length(d-vec2(-.008,-.004))-.0065,aa));
    }
    if(fi.x>0.&&side>0.){
        vec2 d=p-vec2(.3,.12-.012*sin(sec*5.));
        float dd=dropShape(d,.024);
        c=mix(c,vec3(.27,.5,.8),fi.x*soft(dd-.0075,aa));
        c=mix(c,vec3(.66,.89,1.),fi.x*soft(dd,aa));
        c=mix(c,vec3(1.),fi.x*soft(length(d-vec2(-.009,-.004))-.007,aa));
    }

    // Noses.
    if(who==14.){
        if(length((p+vec2(0.,.079))*vec2(.8,1.))<.032)c=lips;
        if(length((p+vec2(0.,.079))*vec2(.8,1.))<.021)c=vec3(.93,.52,.27);
        if(length(vec2(mod(q.x-.007,.038)-.019,q.y+.108+.011*cos(85.*q.x)))<.009&&abs(q.x-.268)<.054)c=vec3(.71,.248,.126);
    }else if(who==15.)c=mix(c,eyeInk,soft(bar(p,vec2(.005,-.044),vec2(-.013,-.106))-.009,aa));
    else if((flags&128)!=0)c=mix(c,c*.8,soft(bar(p,vec2(.012,-.064),vec2(-.005,-.1))-.0078,aa));

    // Mouth: one outline that opens between an upper and a lower curve.
    float mw=fe.y,mo=ff.x,mr=ff.y;
    vec2 m=vec2(p.x-fg.z,p.y+.195);
    float xc=clamp(m.x,-mw,mw),tn=xc/mw;
    float base=fe.z*(tn*tn-.35)+fg.x*xc+.012*fg.y*sin(62.*xc+1.);
    float prof=mix(1.-tn*tn,sqrt(max(0.,1.-tn*tn)),mr);
    float up=base+.5*mo*mr*prof,lo=base-mo*(1.-.5*mr)*prof;
    float line=.0125,lipU=0.,lipL=0.;
    if(full){
        float body=pow(max(0.,1.-tn*tn),.6);
        lipU=.023*body*(1.-.36*exp(-sq(tn/.2)));
        lipL=.031*body;
        line=.0035;
    }
    vec2 gap=vec2(abs(m.x)-mw,max(m.y-up,lo-m.y));
    vec2 lip=vec2(gap.x-line,max(m.y-up-lipU,lo-lipL-m.y)-line);
    c=mix(c,lips,soft(length(max(lip,0.))+min(max(lip.x,lip.y),0.),aa));
    if(full)c=mix(c,lips*.52,(1.-smoothstep(0.,.012,mo))*soft(max(abs(m.y-base)-.0034,abs(m.x)-.9*mw),aa));
    if(mo>.002){
        vec3 cave=vec3(.31,.07,.13);
        vec2 tr=vec2(.62*mw,.42*mo);
        vec2 tc=vec2(0.,-.35*fe.z-mo*(1.-.5*mr)+.3*mo);
        cave=mix(cave,vec3(.95,.43,.48),fi.y*soft((length((m-tc)/tr)-1.)*tr.x,aa));
        float bite=soft(mix(up,lo,ff.z)-m.y,aa)*step(.01,ff.z);
        vec3 tooth=vec3(1.);
        if((flags&64)!=0&&(abs(fract(m.x*23.)-.5)<.075||abs(m.y-.5*(up+lo))<.0045))tooth=vec3(.5,.42,.5);
        cave=mix(cave,tooth,bite);
        c=mix(c,cave,smoothstep(.002,.014,mo)*soft(length(max(gap,0.))+min(max(gap.x,gap.y),0.),aa));
    }
    return c;
}
vec3 beanClothes(float who){
    vec3 base=palette[slot+2],trim=palette[slot+3];
    if(k==6){
        if(who==14.)return palette[slot+5]*(.7+.3*smoothstep(.03,.07,abs(sin(atan(Q.x,Q.z)*9.))));
        return palette[slot+4]+vec3(.24,.16,.13)*smoothstep(.15,.43,Q.y)*smoothstep(.13,.5,Q.z);
    }
    if(k==7){
        vec3 c=palette[slot+5]+.16*smoothstep(.05,.4,Q.x);
        if(abs(Q.x+.161)<.06&&Q.z>.27)c=abs(Q.x+.161)>.045?ink:vec3(1.,.94,.76);
        if(abs(Q.y-.288)<.005)c+=.25;
        return c;
    }
    // Clothing coordinates are local to the moving torso. Keep the original
    // winter costumes and plain CharacterSpec presets on their original path.
    if(wardrobe>0){
        float x=abs(Q.x),y=Q.y;
        bool front=Q.z>0.;
        float seam=abs(x-.21);
        if(y<.12&&wardrobe<9)base*=.68;
        if(wardrobe==9){ // dress: scoop neck, sash and a hem band
            if(abs(y-.53)<.034)base=trim;
            if(abs(y-.53)<.034&&front&&length(Q.xy-vec2(.1,.53))<.03)base=trim*.8;
            if(y<-.25&&fract(y*9.2+.2)<.2)base=mix(base,trim,.85);
            if(front){
                float scoop=length(vec2(x,(y-1.07)*.86));
                if(scoop<.2)base=trim;
                if(scoop<.172)base=palette[slot+1];
            }
        }else if(wardrobe==10){ // blouse over a pleated skirt
            if(y<.53){
                base=trim*(.9+.1*sin(atan(Q.x,Q.z)*18.));
                if(y>.47)base=ink;
                if(fract(y*7.+.1)<.1&&y<-.05)base*=.72;
            }else if(front){
                float collar=(y-.78)*.8;
                if(x<collar)base=palette[slot+1];
                if(abs(x-collar)<.03&&y>.76)base=vec3(1.,.96,.9);
                if(x<.011&&y<.78)base*=.7;
                if(length(vec2(x,mod(y,.11)-.055))<.017&&y<.76)base=trim;
            }
        }else if(wardrobe==11){ // kurta: placket, border and side slits
            if(y<-.36)base=trim;
            if(y<-.3&&y>-.36&&fract(atan(Q.x,Q.z)*5.)<.5)base=trim;
            if(abs(Q.z)<.03&&y<-.08)base*=.45;
            if(front){
                if(x<.036&&y>.55)base=trim;
                if(x<.008&&y>.55)base*=.6;
                float scoop=length(vec2(x,(y-1.07)*.9));
                if(scoop<.18)base=trim;
                if(scoop<.15)base=palette[slot+1];
                if(length(vec2(x,mod(y,.1)-.05))<.013&&y>.56&&y<.86)base=ink;
            }
        }else if(wardrobe==1){ // cardigan, V-neck, ribbed bands and patch pockets
            if(y<.15||y>.96)base=mix(base,trim,.46);
            if(front){
                float neck=(y-.71)*.74;
                if(x<neck)base=vec3(1.,.93,.82);
                if(abs(x-neck)<.024||x<.024)base=trim;
                if(seam<.092&&y>.25&&y<.453)base*=.81;
                if(seam<.093&&abs(y-.451)<.014)base=trim;
            }
        }else if(wardrobe==2){
            if(y<.153||abs(y-.843)<.028)base=trim;
            if(front&&y>.21&&y<.51&&x<.344-.33*y){
                base*=.8;
                if(abs(x-(.344-.33*y))<.012||y>.483)base=trim;
            }
            if(front&&length(Q.xy-vec2(0.,.61))<.067)base=trim;
        }else if(wardrobe==3){
            if(x>.288||y<.161)base*=.48;
            if(front){
                if(x<.013||abs(y-.88+.35*x)<.018)base=trim;
                vec2 d=Q.xy-vec2(.154,.637);
                if(abs(d.y)<.086&&abs(d.x)<.092+min(0.,d.y)*.66)base=trim;
                if(length(d)<.036)base=ink;
            }
        }else if(wardrobe==4||wardrobe==5){
            if(front){
                float collar=(y-.51)*.49;
                if(x<collar)base=wardrobe==4?vec3(1.,.96,.89):trim;
                if(abs(x-collar)<.024||x<.009)base*=.59;
                if(wardrobe==4&&y>.56&&x<.043)base=trim;
                if(seam<.083&&abs(y-.46)<.019)base=trim;
                if(wardrobe==5&&x>.12&&x<.29&&y>.24&&y<.45)base*=.9;
            }
        }else if(wardrobe==6){
            if(y>.82&&seam>.034)base=trim;
            if(abs(y-.49)<.034)base=ink;
            if(front&&x<.21&&abs(y-.36)<.018)base=trim;
        }else if(wardrobe==7){
            if(front&&x<.089+.08*y)base=trim;
            if(front&&abs(x-.089-.08*y)<.021)base=ink;
            if(abs(y-.17)<.017)base=trim;
        }else if(wardrobe==8){
            if(abs(y-.47)<.058||abs(y-.76)<.029)base=trim;
            if(front&&x<.021)base=ink;
        }
        float rib=sin(atan(Q.x,Q.z)*76.);
        return base*(1.+.039*rib*(1.-smoothstep(.02,.07,length(fwidth(Q)))));
    }
    if(who==13.){
        if(Q.z>0.){
            vec2 d=Q.xy-vec2(0.,.701);
            if(length(d)<.145)base=vec3(1.,.92,.74);
            if(length(d)<.124&&abs(d.y+.031)>.012&&abs(d.y+.081)>.008)base=trim;
        }
        if(Q.y<.122)base*=.54;
        if(Q.y>.87&&abs(Q.x)>.21)base=vec3(1.,.89,.69);
    }else if(who==14.){
        base=mix(base,trim,step(0.,sin(29.*Q.y)));
    }else if(who==15.){
        if(abs(Q.x+.68*(Q.y-.88))<.061)base=vec3(.98,.874,.691);
        float sash=abs(Q.x-.52*(Q.y-.55));
        if(sash<.102)base=sash<.079?trim:ink;
        if(Q.y<.175)base=vec3(.708,.255,.128);
        if(Q.y<.15&&abs(Q.x)<.084&&Q.z>0.)base=trim;
    }
    if(who==16.&&(Q.y<.122||Q.y>.9))base=trim;
    if(who==17.){
        if(Q.y<.14||(Q.z>0.&&abs(Q.x)<.055))base=trim;
        if(abs(Q.y-.43)<.089)base=ink;
    }
    return base;
}
