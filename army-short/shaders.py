"""GLSL: вся картинка ролика (как шейдер-пак в игре, только без спешки)."""
HEAD = "#version 450\n"
FULL = HEAD + "out vec2 u; void main(){ u=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; gl_Position=vec4(u*2-1,0,1);}"

# ---------------------------------------------------------------- персонажи
CHAR_VS = HEAD + """
in vec3 p; in vec3 n; in vec2 uv; in vec3 sk; in vec2 bd; in float kind;   // sk: костьA, костьB, вес
uniform sampler2D INST; uniform mat4 VP; uniform int base;
out vec2 vuv; out vec3 vn; out vec3 vw; flat out vec4 vi; flat out float vk;
mat3x4 bone(int b,int i){ return mat3x4(texelFetch(INST,ivec2(b*3,i),0),texelFetch(INST,ivec2(b*3+1,i),0),texelFetch(INST,ivec2(b*3+2,i),0)); }
void main(){
  int i=gl_InstanceID+base; vec3 q=p, m=n;
  if(bd.x>-.5){                                  // плавный сгиб локтя/колена
    float a=texelFetch(INST,ivec2(21,i),0)[int(bd.x+.5)]*bd.y, z=bd.x<1.5?18.:6.;
    float c=cos(a), s=sin(a); q.z-=z; q.yz=vec2(c*q.y-s*q.z,s*q.y+c*q.z); q.z+=z; m.yz=vec2(c*m.y-s*m.z,s*m.y+c*m.z);
  }
  mat3x4 A=bone(int(sk.x+.5),i); vec3 w=vec4(q,1)*A, k=vec4(m,0)*A;
  if(sk.z>0.){ mat3x4 B=bone(int(sk.y+.5),i); w=mix(w,vec4(q,1)*B,sk.z); k=mix(k,vec4(m,0)*B,sk.z); }
  vuv=uv; vn=normalize(k); vw=w; vk=kind; vi=texelFetch(INST,ivec2(22,i),0); gl_Position=VP*vec4(w,1);
}"""
CHAR_FS = HEAD + """
in vec2 vuv; in vec3 vn; in vec3 vw; flat in vec4 vi; flat in float vk;
uniform sampler2DArray SK, AR, MK; uniform vec3 eye;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){
  vec4 c; float id=3., e=0.;
  if(vk<.5) c=texture(SK,vec3(vuv,vi.x));
  else { c=texture(AR,vec3(vuv,vi.y)); float t=texture(MK,vec3(vuv,vi.y)).r; id=4.; if(t>.5){ id=5.; e=vi.z; } }
  if(c.a<.5) discard;
  vec3 n=normalize(vn); if(dot(n,eye-vw)<0.) n=-n;
  o0=vec4(c.rgb,id/255.); o1=vec4(n,e);
}"""
DEPTH_FS = HEAD + "void main(){}"

# ------------------------------------------------------------------ оружие
ITEM_VS = HEAD + """
in vec3 p; in vec3 n; in vec2 uv; in vec4 r0; in vec4 r1; in vec4 r2; in float gl;
uniform mat4 VP; out vec2 vuv; out vec3 vn; out vec3 vw; out vec3 vl; flat out float vg;
void main(){ vec3 w=vec3(dot(r0,vec4(p,1)),dot(r1,vec4(p,1)),dot(r2,vec4(p,1)));
  vn=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n)); vuv=uv; vw=w; vl=p; vg=gl; gl_Position=VP*vec4(w,1); }"""
ITEM_FS = HEAD + """
in vec2 vuv; in vec3 vn; in vec3 vw; in vec3 vl; flat in float vg;
uniform sampler2D T, G; uniform vec3 eye; uniform float t;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec4 c=textureLod(T,vuv,0.); if(c.a<.5) discard; vec3 n=normalize(vn); if(dot(n,eye-vw)<0.) n=-n;
  float e=0.; if(vg>0.){ float g=texture(G,vl.yz*.55+vec2(t*.11,t*.05)).b+texture(G,vl.zy*.4-vec2(t*.07,-t*.09)).b; e=g*vg; }
  o0=vec4(c.rgb,6./255.); o1=vec4(n,e); }"""
ITEM_SH_FS = HEAD + "in vec2 vuv; uniform sampler2D T; void main(){ if(textureLod(T,vuv,0.).a<.5) discard; }"

# ----------------------------------------------------------------- знамёна
FLAG_VS = HEAD + """
in vec3 p; in vec3 n; in vec2 uv; in float cl; in vec4 a; in vec4 b; in vec4 c;   // a: низ древка + слой; b: ось древка + разворот; c: скорость xyz, фаза
uniform mat4 VP; uniform float t; uniform vec2 wd; out vec2 vuv; out vec3 vn; out vec3 vw; flat out float vl; flat out float vc;
void main(){ vec3 k=normalize(b.xyz); float cy=cos(b.w), sy=sin(b.w); vec3 r=normalize(vec3(cy,sy,0)-k*dot(vec3(cy,sy,0),k)), f=cross(k,r);
  vec3 w,m; if(cl<.5){ w=a.xyz+r*p.x+f*p.y+k*p.z; m=r*n.x+f*n.y+k*n.z; }
  else { float s=-p.z; vec3 air=vec3(wd,0)*(1.+.25*sin(t*1.9+c.w))-c.xyz; float q=clamp(dot(air,f)*.135,-1.15,1.15); float ph=t*7.5+c.w*6.-s*5.2; float wv=sin(ph)*.07+sin(ph*1.7+p.x*2.1)*.035;
    float an=q+wv*3.*s*.35; vec3 dn=normalize(-vec3(0,0,1)*cos(an)+f*sin(an)); vec3 nr=normalize(cross(r,dn));
    w=a.xyz+k*4.2+r*p.x+f*.07+dn*s+nr*(wv*s*1.1+sin(p.x*3.+ph*.8)*.03*s); float dw=cos(ph)*.36*s; m=normalize(nr+dn*dw); }
  vuv=uv; vn=m; vw=w; vl=a.w; vc=cl; gl_Position=VP*vec4(w,1); }"""
FLAG_FS = HEAD + """
in vec2 vuv; in vec3 vn; in vec3 vw; flat in float vl; flat in float vc; uniform sampler2DArray T; uniform vec3 eye;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec4 c=vc<.5?vec4(.20,.13,.085,1):texture(T,vec3(vuv,vl)); vec3 n=normalize(vn); if(dot(n,eye-vw)<0.) n=-n; o0=vec4(c.rgb,3./255.); o1=vec4(n,0); }"""

# ----------------------------------------------------------------- пшеница
WHEAT_LIB = """
uniform sampler2D TR; uniform vec4 trR; uniform float t; uniform float wind;
float h21(vec2 p){ p=fract(p*vec2(.1031,.1030)+.17); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
vec3 wheat(vec3 p, vec2 o, out float fl){
  vec3 q=vec3(o+p.xy,p.z); float h=p.z; vec4 tr=texture(TR,(q.xy-trR.xy)/trR.zw);
  fl=1.-exp(-tr.r); vec2 d=tr.gb/max(tr.r,.05);
  float g=.5+.25*sin(dot(q.xy,vec2(.105,.062))-t*1.9)+.25*sin(dot(q.xy,vec2(-.046,.15))-t*1.3);
  float s=sin(q.x*1.1+q.y*.7-t*4.6)*.35+sin(q.x*2.3-q.y*1.9-t*7.1)*.15;
  q.xy+=vec2(.92,.38)*wind*(.03+.17*g*g)*(1.+s)*h*h*(1.-fl);
  q.xy+=d*h*.8*fl;
  q.z=h*(.80+.16*h21(o))*(1.-.80*fl);
  return q; }"""
WHEAT_VS = HEAD + "in vec3 p; in vec2 uv; in vec2 o; uniform mat4 VP; out vec2 vuv; out vec3 vq; flat out vec2 vo;" + WHEAT_LIB + """
void main(){ float fl; vec3 q=wheat(p,o,fl); vuv=vec2(h21(o+7.3)>.5?uv.x:1.-uv.x,uv.y); vq=vec3(p.z,fl,h21(o+3.1)); vo=o; gl_Position=VP*vec4(q,1); }"""
WHEAT_FS = HEAD + """
in vec2 vuv; in vec3 vq; flat in vec2 vo; uniform sampler2D T, T2;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec4 c=vq.z<.78?texture(T,vuv):texture(T2,vuv); if(c.a<.45) discard;
  vec3 a=c.rgb*vec3(1.04,.95,.84)*(.88+.17*fract(vq.z*7.7)); o0=vec4(a,2./255.); o1=vec4(0,0,1,vq.x*(1.-.35*vq.y)); }"""
WHEAT_SH_FS = HEAD + "in vec2 vuv; uniform sampler2D T; void main(){ if(texture(T,vuv).a<.45) discard; }"

# земля (грядки), дальнее поле и холмы
GROUND_VS = HEAD + "in vec3 p; uniform mat4 VP; out vec3 vw; void main(){ vw=p; gl_Position=VP*vec4(p,1); }"
GROUND_FS = HEAD + """
in vec3 vw; uniform sampler2D T; uniform vec3 eye; uniform int far; uniform float t;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
float h21(vec2 p){ p=fract(p*vec2(.1031,.1030)+.17); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
void main(){ if(far==0){ o0=vec4(texture(T,vw.xy).rgb,1./255.); o1=vec4(0,0,1,0); return; }
  float d=distance(eye.xy,vw.xy); if(d<92.+52.*h21(floor(vw.xy*3.)+.5)) discard;
  float k=exp(-(d-95.)/120.); float v=mix(.5,h21(floor(vw.xy*2.)),k), r=mix(.5,h21(vec2(floor(vw.x),3.)),k);
  float g=.5+.25*sin(dot(vw.xy,vec2(.105,.062))-t*1.9)+.25*sin(dot(vw.xy,vec2(-.046,.15))-t*1.3);
  o0=vec4(vec3(.80,.665,.345)*(.80+.22*v+.06*r+.12*g),2./255.); o1=vec4(0,0,1,.93); }"""
HILL_VS = HEAD + "in vec3 p; in vec3 n; in vec3 c; uniform mat4 VP; out vec3 vn; out vec3 vc; void main(){ vn=n; vc=c; gl_Position=VP*vec4(p,1); }"
HILL_FS = HEAD + "in vec3 vn; in vec3 vc; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; void main(){ o0=vec4(vc,1./255.); o1=vec4(vn,0); }"

# частицы: кусочки колосьев и земли (квадратики, как в игре)
PART_VS = HEAD + """
in vec2 q; in vec4 a; in vec4 b;               // a: xyz, размер; b: uv0, поворот, вид
uniform mat4 VP; uniform vec3 R, U; out vec2 vuv; flat out float vk;
void main(){ float c=cos(b.z), s=sin(b.z); vec2 r=vec2(c*q.x-s*q.y,s*q.x+c*q.y)*a.w; vuv=b.xy+(q+.5)*.25; vk=b.w;
  gl_Position=VP*vec4(a.xyz+R*r.x+U*r.y,1); }"""
PART_FS = HEAD + """
in vec2 vuv; flat in float vk; uniform sampler2D T, D; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ if(vk>1.5){ o0=vec4(1.,.8,.45,7./255.); o1=vec4(0,0,1,vk); return; }
  vec4 c=vk<.5?textureLod(T,vuv,0.):textureLod(D,vuv,0.); if(c.a<.5) discard; o0=vec4(c.rgb,2./255.); o1=vec4(0,0,1,.95); }"""

# карта примятости (r, gb — куда лёг колос) и пыли (a)
SPLAT_VS = HEAD + """
in vec2 q; in vec4 a; in vec4 b; uniform vec4 trR; out vec2 vq; flat out vec4 vb; flat out float m;
void main(){ vq=q*2.; vb=b; m=a.w; vec2 w=a.xy+q*2.*a.z; gl_Position=vec4((w-trR.xy)/trR.zw*2.-1.,0,1); }"""
SPLAT_FS = HEAD + """
in vec2 vq; flat in vec4 vb; flat in float m; out vec4 o;
void main(){ float r=dot(vq,vq); if(r>1.) discard; float f=(1.-r)*(1.-r);
  if(m<.5){ float k=vb.x*f*4.; vec2 d=vb.yz+normalize(vq+1e-4)*.55; o=vec4(k,k*d,0); } else o=vec4(0,0,0,vb.w*f); }"""

# --------------------------------------------------------------------- свет
LIGHT = HEAD + """
in vec2 u; out vec4 o;
uniform sampler2D A, B, D, PANO, TR; uniform sampler2DShadow S0, S1; uniform sampler3D N3;
uniform mat4 IVP, SV0, SV1; uniform vec3 eye, L, sunC, skyC, gndC, dustC; uniform vec4 trR; uniform vec2 res;
uniform float k, t, haze, sunYaw, dustK, fogD, texel0, texel1, skyG; uniform int steps;
const float PI=3.14159265;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
vec3 wpos(vec2 uv,float d){ vec4 h=IVP*vec4(vec3(uv,d)*2.-1.,1); return h.xyz/h.w; }
vec3 pano(vec3 d,float lod){ float az=atan(d.x,d.y)-sunYaw; float el=asin(clamp(d.z,-1.,1.))/(PI*.5);
  return textureLod(PANO,vec2(az/(2.*PI)+.5,sqrt(clamp(el,.0005,.999))),lod).rgb*skyG; }
float sh(vec3 p,float rnd,float rad,int n){
  vec4 a=SV0*vec4(p,1); vec3 c=a.xyz*.5+.5; bool near=all(greaterThan(c.xy,vec2(.01)))&&all(lessThan(c.xy,vec2(.99)))&&c.z<1.;
  if(!near){ a=SV1*vec4(p,1); c=a.xyz*.5+.5; if(any(lessThan(c.xy,vec2(.002)))||any(greaterThan(c.xy,vec2(.998)))||c.z>1.) return 1.; }
  float s=0., rr=near?rad/texel0:rad/texel1;
  for(int i=0;i<n;i++){ float an=2.*PI*(rnd+float(i)*.61803), r=sqrt((float(i)+fract(rnd*7.13))/float(n))*rr; vec2 q=c.xy+vec2(cos(an),sin(an))*r;
    s+=near?texture(S0,vec3(q,c.z)):texture(S1,vec3(q,c.z)); }
  return s/float(n); }
float hg(float c,float g){ return (1.-g*g)/(4.*PI*pow(1.+g*g-2.*g*c,1.5)); }
void main(){
  float d=textureLod(D,u,0.).r; vec3 p=wpos(u,d), v=p-eye; float dist=length(v); vec3 V=v/dist;
  float r=fract(ign(gl_FragCoord.xy)+k*.61803399); float r2=fract(ign(gl_FragCoord.yx+17.3)+k*.7548777);
  vec3 col; float mu=dot(V,L); bool sky=d>=1., bolt=false;
  if(sky){ col=pano(V,0.); col+=sunC*(pow(max(mu,0.),700.)*.9+pow(max(mu,0.),60.)*.10)*smoothstep(-.01,.03,V.z); dist=2500.; }
  else{
    vec4 a=textureLod(A,u,0.), b=textureLod(B,u,0.); int id=int(a.a*255.+.5); bolt=id==7&&b.w>2.5; vec3 al=pow(a.rgb,vec3(2.2)); al=al*.86/(1.+al*.18); vec3 n=normalize(b.xyz); if(id==4) al*=.66; float nl=max(dot(n,L),0.);
    vec3 amb=mix(gndC,skyC,n.z*.5+.5)+sunC*.055*max(dot(n,normalize(vec3(L.xy,.15))),0.);
    if(id==2){                                                       // колосья: просвет и тень по высоте
      float h=b.w; float s=sh(p+L*.05+vec3(0,0,.03),r,.05,3);
      s*=mix(.30,1.,smoothstep(.15,.95,h));
      float tr=pow(max(mu,0.),5.)*1.7+.42; float df=.40+.22*max(L.z,0.);
      col=al*(sunC*s*(df+tr*vec3(1.,.86,.5)*.62)+amb*mix(.18,1.,h*h));
    } else if(id==7){ col=b.w>2.5?vec3(.72,.84,1.)*9.:vec3(1.,.66,.30)*b.w*4.; }
    else{
      float s=nl>0.?sh(p+n*.022+L*.012,r,.035,4):0.;
      float ao=0.; if(dist<60.){ float R=clamp(.42/dist*res.y*.9,3.,90.); 
        for(int i=0;i<6;i++){ float an=2.*PI*(r+float(i)*.381966), rr=sqrt((float(i)+r2)/6.)*R; vec2 q=u+vec2(cos(an),sin(an))*rr/res; vec3 w=wpos(q,textureLod(D,q,0.).r)-p; float l=dot(w,w);
          ao+=max(dot(w,n)-.012,0.)/(sqrt(l)+.02)*smoothstep(.36,.0,l); }
        ao=clamp(1.-ao/6.*1.55,.12,1.); } else ao=.85;
      if(p.z<1.2&&id>2) ao*=mix(.42,1.,smoothstep(0.,1.,p.z));
      if(id==1&&dist<140.) ao*=.55;
      col=al*(sunC*nl*s+amb*ao);
      if(id>=4){ vec3 H=normalize(L-V); float f=pow(1.-max(dot(n,-V),0.),5.), g=id==6?.55:id==5?.50:.13; vec3 rf=reflect(V,n); rf.z=abs(rf.z);
        vec3 env=pano(rf,5.5)*ao; vec3 sp=mix(vec3(.6),al*1.6+.1,id==4?.2:.75);
        col+=sp*(sunC*s*pow(max(dot(n,H),0.),id==4?26.:46.)*g*1.6+env*(g*.35+f*.45));
        if(id==5) col+=al*b.w*1.25;                                    // узор чуть светится
        if(id==6) col+=vec3(.42,.17,.95)*b.w*b.w*.62; }                // зачарование
      else if(id==3){ float f=pow(1.-max(dot(n,-V),0.),4.); col+=al*sunC*f*.35*max(mu,0.); }
    } }
  // --- объём: дымка, лучи, пыль из-под ног
  float far=min(dist,120.), dt=far/float(steps), T=1.; vec3 add=vec3(0); float ph=hg(mu,.68)*.80+hg(mu,.2)*.45; float ph2=hg(mu,.45)*1.1+.055;
  for(int i=0;i<steps;i++){ float s=(float(i)+r)*dt; vec3 q=eye+V*s; if(q.z>26.){ if(V.z>0.) break; continue; }
    float z=max(q.z,0.); float dn=haze*(.35+1.7*exp(-z/3.5)); float ds=0.;
    if(dustK>0.){ float m=textureLod(TR,(q.xy-trR.xy)/trR.zw,1.).a; if(m>.002){ float nz=textureLod(N3,vec3(q.xy*.16-vec2(t*.12,0),q.z*.22-t*.08),0.).r; ds=m*dustK*exp(-z/1.15)*smoothstep(.22,.75,nz)*1.5; } }
    float vis=sh(q,r2,.02,1); float ex=(dn+ds)*dt; float w=1.-exp(-ex);
    vec3 c=(sunC*vis*(ph*dn+ph2*ds)+(skyC*.10+gndC*.06)*dn+(skyC*.55+gndC*.5)*dustC*ds)/max(dn+ds,1e-5)*mix(vec3(1),dustC*1.4,ds/(dn+ds+1e-5));
    add+=T*w*c; T*=exp(-ex); }
  // --- даль: воздух цвета горизонта
  if(!sky&&!bolt){ float f=1.-exp(-pow(max(dist-25.,0.)*fogD,1.25)); vec3 h=pano(normalize(vec3(V.xy,.035)),3.5)*1.0+sunC*pow(max(mu,0.),14.)*.10; col=mix(col,h,f); }
  o=vec4(col*T+add,min(dist,400.));
}"""

# ---------------------------------------------------------------------- небо
SKY = HEAD + """
in vec2 u; out vec4 o; uniform sampler3D N3; uniform float elev, seed; uniform vec2 uvo, uvs; const float PI=3.14159265;
float n3(vec3 p){ return textureLod(N3,p,0.).r; }
float fb(vec3 p){ return n3(p)*.50+n3(p*2.03+.17)*.26+n3(p*4.1+.41)*.15+n3(p*8.3+.77)*.09; }
// низкая грозовая облачность: слой 520–1500 м, рваный низ, просветы у горизонта
float dens(vec3 p,int hi){ float h=(p.z-520.)/980.; if(h<0.||h>1.) return 0.; vec3 q=vec3(p.xy*.000115,p.z*.00030)+seed;
  float big=n3(vec3(q.xy*.42,.37)); vec3 wq=q+vec3(n3(q*1.7+.3)-.5,n3(q*1.7+.6)-.5,0)*.10; float b=n3(wq)*.58+n3(wq*2.6+.21)*.42;
  float low=.10+.42*(1.-b); float prof=smoothstep(low*.55,low,h)*(1.-smoothstep(.62,1.,h)); float d=clamp((b*.80+big*.42-.335)*1.9,0.,1.)*prof;
  if(d<=0.) return 0.; if(hi>0){ float e=n3(q*11.)*.6+n3(q*27.)*.4; d=clamp(d-(1.-e)*.42*(1.-d),0.,1.); } return d; }
float hg(float c,float g){ return (1.-g*g)/(4.*PI*pow(1.+g*g-2.*g*c,1.5)); }
void main(){ vec2 w=uvo+u*uvs; float az=(w.x-.5)*2.*PI, el=w.y*w.y*PI*.5; vec3 V=vec3(sin(az)*cos(el),cos(az)*cos(el),sin(el)); vec3 L=vec3(0,cos(elev),sin(elev));
  float mu=dot(V,L), z=max(V.z,0.), a=mu*.5+.5;
  // над тучами светло; у горизонта — холодная полоса просвета, со стороны солнца чуть теплее
  vec3 c=mix(vec3(.50,.58,.66),vec3(.30,.36,.45),1.-exp(-z*3.)); c+=vec3(1.05,.80,.56)*(pow(a,7.)*.50*exp(-z*3.)+pow(max(mu,0.),30.)*1.1);
  if(V.z>.006){ float t0=520./V.z, t1=min(1500./V.z,t0+7000.); const int N=80; float dt=(t1-t0)/float(N), T=1.; vec3 S=vec3(0); float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));
    float ph=mix(hg(mu,.70),hg(mu,-.15),.5)*2.2+.10; float td=0.,tw=0.;
    for(int i=0;i<N;i++){ float s=t0+(float(i)+j)*dt; vec3 p=V*s; float d=dens(p,1); if(d<=0.) continue; float od=0.; for(int m=1;m<=5;m++) od+=dens(p+vec3(L.xy*.75,L.z+.35)*float(m*m)*15.,0)*float(2*m-1)*15.;
      float h=clamp((p.z-520.)/980.,0.,1.); vec3 sun=vec3(1.22,1.04,.86)*2.5*(exp(-od*.020)+.20*exp(-od*.0045)); vec3 am=mix(vec3(.050,.066,.088),vec3(.27,.33,.41),h*h*1.2)*(1.-.45*d);
      float e=exp(-d*dt*.012); S+=T*(1.-e)*(sun*ph+am); td+=T*(1.-e)*s; tw+=T*(1.-e); T*=e; if(T<.01) break; }
    float ds=tw>0.?td/tw:0.; float fg=1.-exp(-pow(ds*.000125,1.5)); vec3 hz=mix(vec3(.27,.335,.40),vec3(.84,.72,.60),pow(a,7.)*.8); S=mix(S,hz*(1.-T),fg*.92); c=c*T+S; }
  float hb=max(exp(-z*11.)*.85,1.-smoothstep(.02,.10,z)); c=mix(c,mix(vec3(.27,.335,.40),vec3(.84,.72,.60),pow(a,7.)*.8),hb);
  o=vec4(c,1); }"""

# --------------------------------------------------------------------- пост
DOWN = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 px; uniform float pre;
void main(){ vec3 c=texture(T,u).rgb*.125; for(int i=0;i<4;i++){ vec2 q=vec2(i&1,i>>1)*2.-1.; c+=texture(T,u+q*px).rgb*.125+texture(T,u+q*px*2.).rgb*.0625+texture(T,u+vec2(i<2?q.x*2.:0.,i<2?0.:q.x*2.)*px).rgb*.03125; }
 if(pre>0.) { c=min(c,vec3(30)); float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.55,2.2,l); } o=vec4(c,1); }"""
UP = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 px;
void main(){ vec3 c=texture(T,u).rgb*4.; c+=(texture(T,u+vec2(px.x,0)).rgb+texture(T,u-vec2(px.x,0)).rgb+texture(T,u+vec2(0,px.y)).rgb+texture(T,u-vec2(0,px.y)).rgb)*2.; for(int i=0;i<4;i++) c+=texture(T,u+(vec2(i&1,i>>1)*2.-1.)*px).rgb; o=vec4(c/16.,1); }"""
DOF = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 res; uniform float focus, ap, mx;
float coc(float d){ return clamp(ap*abs(1./focus-1./max(d,.05)),0.,mx); }
void main(){ vec4 c=textureLod(T,u,0.); float c0=coc(c.a); vec3 s=c.rgb; float w=1.; float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;
 for(int i=1;i<56;i++){ float r=sqrt(float(i)/56.)*mx, a=float(i)*2.399963+j; vec2 q=u+vec2(cos(a),sin(a))*r/res; vec4 t=textureLod(T,q,0.); float cc=coc(t.a); if(t.a>c.a+.1) cc=min(cc,c0*1.2+.5); float k=smoothstep(r-1.,r+1.,cc)/max(cc*cc,1.); s+=min(t.rgb,vec3(24))*k*max(c0*c0,1.); w+=k*max(c0*c0,1.); }
 o=vec4(s/w,c.a); }"""
POST = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T, BL; uniform vec2 res, sun; uniform float expo, bloom, vig, flare, ca, white, black, sat, seed; uniform vec3 tint;
vec3 aces(vec3 x){ const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=a*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(b*x,0.,1.); }
void main(){ vec2 c=u-.5; float asp=res.x/res.y; float r2=dot(c*vec2(asp,1),c*vec2(asp,1));
 vec3 x=ca>0.?vec3(texture(T,u-c*r2*ca).r,texture(T,u).g,texture(T,u+c*r2*ca).b):texture(T,u).rgb;
 vec2 e=1./res; vec3 bl4=(texture(T,u+vec2(e.x,0)).rgb+texture(T,u-vec2(e.x,0)).rgb+texture(T,u+vec2(0,e.y)).rgb+texture(T,u-vec2(0,e.y)).rgb)*.25; x=max(x+clamp((x-bl4)*.35,-.12,.12),0.);
 x+=texture(BL,u).rgb*bloom;
 if(flare>0.){ vec2 s=sun-.5; for(int i=0;i<5;i++){ float f=float[5](-.35,-.62,.45,-1.05,.72)[i], z=float[5](.05,.09,.035,.16,.06)[i]; vec2 q=(c-s*f)*vec2(asp,1); float k=smoothstep(z,z*.72,length(q)); x+=vec3[5](vec3(1.,.5,.2),vec3(.3,.7,.4),vec3(1.,.8,.4),vec3(.3,.4,.9),vec3(.9,.4,.5))[i]*k*.035*flare; }
   float st=abs(c.y-s.y); x+=vec3(1.,.55,.25)*flare*.16*exp(-st*res.y*.12)*exp(-abs(c.x-s.x)*3.); }
 x*=expo*tint; x*=1.-vig*smoothstep(.12,1.05,r2); x=aces(x*1.55);
 float l=dot(x,vec3(.2126,.7152,.0722)); x=max(mix(vec3(l),x,sat),0.); x=mix(x,x*x*(3.-2.*x),.22); x+=vec3(-.004,.002,.012)*(1.-l)*.8;
 x=pow(clamp(x,0.,1.),vec3(1./2.2)); x=mix(x,vec3(1.,.97,.92),white)*(1.-black); 
 float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+seed)*43758.5453)-.5; o=vec4(x+n/255.,1); }"""
