"""GLSL ролика «Побег из льда»: блоки, лёд с преломлением, сияние, дым, искры, свет, пост."""
HEAD = "#version 450\n"
FULL = HEAD + "out vec2 u; void main(){ u=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; gl_Position=vec4(u*2-1,0,1);}"
OUT3 = "layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;\n"

# ---------------------------------------------------------------- персонажи
CHAR_VS = HEAD + """
in vec3 p; in vec3 n; in vec2 uv; in vec3 sk; in vec2 bd;
uniform sampler2D INST; uniform mat4 VP; out vec2 vuv; out vec3 vn; out vec3 vw; flat out vec4 vi;
mat3x4 bone(int b,int i){ return mat3x4(texelFetch(INST,ivec2(b*3,i),0),texelFetch(INST,ivec2(b*3+1,i),0),texelFetch(INST,ivec2(b*3+2,i),0)); }
void main(){
  int i=gl_InstanceID; vec3 q=p, m=n;
  if(bd.x>-.5){ float a=texelFetch(INST,ivec2(21,i),0)[int(bd.x+.5)]*bd.y, z=bd.x<1.5?18.:6.;
    float c=cos(a), s=sin(a); q.z-=z; q.yz=vec2(c*q.y-s*q.z,s*q.y+c*q.z); q.z+=z; m.yz=vec2(c*m.y-s*m.z,s*m.y+c*m.z); }
  mat3x4 A=bone(int(sk.x+.5),i); vec3 w=vec4(q,1)*A, k=vec4(m,0)*A;
  if(sk.z>0.){ mat3x4 B=bone(int(sk.y+.5),i); w=mix(w,vec4(q,1)*B,sk.z); k=mix(k,vec4(m,0)*B,sk.z); }
  vuv=uv; vn=normalize(k); vw=w; vi=texelFetch(INST,ivec2(22,i),0); gl_Position=VP*vec4(w,1);
}"""
CHAR_FS = HEAD + """
in vec2 vuv; in vec3 vn; in vec3 vw; flat in vec4 vi; uniform sampler2DArray SK, EM; uniform vec3 eye;
""" + OUT3 + """
float h21(vec2 p){ p=fract(p*vec2(.1031,.1030)+.17); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
void main(){
  vec4 c=texture(SK,vec3(vuv,vi.x)); if(c.a<.5) discard;
  float e=texture(EM,vec3(vuv,vi.x)).r*vi.z; vec3 al=c.rgb;
  if(vi.w>0.){ float h=h21(floor(vuv*64.)+3.)*.8+.2*h21(floor(vuv*32.)+9.); if(h<vi.w) discard; float g=1.-smoothstep(0.,.14,h-vi.w); if(g>0.){ al=mix(al,vec3(.62,.35,1.),g); e=max(e,g*5.); } }
  vec3 n=normalize(vn); if(dot(n,eye-vw)<0.) n=-n;
  o0=vec4(al,(e>.01?11.:3.)/255.); o1=vec4(n,e); o2=vec4(0,0,0,1);
}"""
CHAR_SH_FS = HEAD + """in vec2 vuv; flat in vec4 vi; void main(){ if(vi.w>.55) discard; }"""

# ------------------------------------------------------------------ оружие
ITEM_VS = HEAD + """
in vec3 p; in vec3 n; in vec2 uv; in vec4 r0; in vec4 r1; in vec4 r2; in vec4 gl;
uniform mat4 VP; out vec2 vuv; out vec3 vn; out vec3 vw; out vec3 vl; flat out vec4 vg;
void main(){ vec3 w=vec3(dot(r0,vec4(p,1)),dot(r1,vec4(p,1)),dot(r2,vec4(p,1)));
  vn=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n)); vuv=uv; vw=w; vl=p; vg=gl; gl_Position=VP*vec4(w,1); }"""
ITEM_FS = HEAD + """
in vec2 vuv; in vec3 vn; in vec3 vw; in vec3 vl; flat in vec4 vg;       // vg: блеск зачарования, своё свечение, порог яркости
uniform sampler2D T, G; uniform vec3 eye; uniform float t;
""" + OUT3 + """
void main(){ vec4 c=textureLod(T,vuv,0.); if(c.a<.5) discard; vec3 n=normalize(vn); if(dot(n,eye-vw)<0.) n=-n;
  float e=0., id=6.; if(vg.x>0.){ float g=texture(G,vl.yz*.55+vec2(t*.11,t*.05)).b+texture(G,vl.zy*.4-vec2(t*.07,-t*.09)).b; e=g*vg.x; }
  float l=max(c.r,max(c.g,c.b)); if(vg.y>0.&&l>vg.z){ id=11.; e=vg.y*smoothstep(vg.z,1.,l); }
  o0=vec4(c.rgb,id/255.); o1=vec4(n,e); o2=vec4(0,0,0,1); }"""
ITEM_SH_FS = HEAD + "in vec2 vuv; uniform sampler2D T; void main(){ if(textureLod(T,vuv,0.).a<.5) discard; }"

# ------------------------------------------------------------------- блоки
SET_VS = HEAD + """
in vec3 p; in vec3 n; in vec3 uv; in vec4 li; in vec2 ex;      // uv+слой, свет блоков+AO, (отражение|свечение, вид)
uniform mat4 VP; uniform float t; out vec3 vuv; out vec3 vn; out vec3 vw; out vec4 vl; flat out vec2 ve;
void main(){ vuv=uv; if(ex.y>1.5) vuv.z+=mod(floor(t*7.),20.); vn=n; vw=p; vl=li; ve=ex; gl_Position=VP*vec4(p,1); }"""
SET_FS = HEAD + """
in vec3 vuv; in vec3 vn; in vec3 vw; in vec4 vl; flat in vec2 ve; uniform sampler2DArray BT; uniform vec3 eye;
""" + OUT3 + """
void main(){ vec4 c=texture(BT,vuv); if(c.a<.5) discard; vec3 n=normalize(vn); if(dot(n,eye-vw)<0.) n=-n;
  o0=vec4(c.rgb,(ve.y>.5?11.:1.)/255.); o1=vec4(n,ve.x); o2=vec4(sqrt(clamp(vl.rgb,0.,1.)),vl.a); }"""
SET_SH_FS = HEAD + "in vec3 vuv; uniform sampler2DArray BT; void main(){ if(textureLod(BT,vuv,0.).a<.5) discard; }"
# летящие блоки: куб −½…½
DEB_VS = HEAD + """
in vec3 p; in vec3 n; in vec2 uv; in vec4 r0; in vec4 r1; in vec4 r2; in vec4 mi;   // mi: слой верха, слой бока, свечение, доля текстуры
uniform mat4 VP; out vec3 vuv; out vec3 vn; out vec3 vw; out vec4 vl; flat out vec2 ve;
void main(){ vec3 w=vec3(dot(r0,vec4(p,1)),dot(r1,vec4(p,1)),dot(r2,vec4(p,1))); vn=normalize(vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n)));
  vuv=vec3(uv*mi.w,abs(n.z)>.5?mi.x:mi.y); vw=w; vl=vec4(0,0,0,1); ve=vec2(mi.z,mi.z>0.?1.:0.); gl_Position=VP*vec4(w,1); }"""
HILL_VS = HEAD + "in vec3 p; in vec3 n; in vec3 c; uniform mat4 VP; uniform vec3 hz; out vec3 vn; out vec3 vc; void main(){ vn=n; vc=c; gl_Position=VP*vec4(p+hz,1); }"
HILL_FS = HEAD + "in vec3 vn; in vec3 vc;" + OUT3 + "void main(){ o0=vec4(vc*.55,1./255.); o1=vec4(vn,0); o2=vec4(0,0,0,1); }"

# --------------------------------------------------------------------- свет
SKYF = """
const float PI=3.14159265;
vec3 pano(vec3 d,float lod){ float az=atan(d.x,d.y)-sunYaw; float el=asin(clamp(d.z,-1.,1.))/(PI*.5);
  return textureLod(PANO,vec2(az/(2.*PI)+.5,sqrt(clamp(el,.0005,.999))),lod).rgb*skyG; }
"""
LIGHT = HEAD + """
in vec2 u; out vec4 o;
uniform sampler2D A, B, C, D, PANO, PREV; uniform sampler2DShadow S0, S1; uniform sampler3D N3;
uniform mat4 IVP, VP, SV0, SV1; uniform vec3 eye, L, sunC, skyC, gndC, fogC; uniform vec2 res;
uniform float k, t, haze, sunYaw, fogD, fogP, texel0, texel1, skyG, stars, blk, ssr, shafts; uniform int steps, nL;
uniform vec4 LP[14]; uniform vec4 LC[14];
""" + SKYF + """
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
vec4 w00, wdx, wdy, wdz; void wini(){ w00=IVP*vec4(-1,-1,-1,1); wdx=IVP[0]*2.; wdy=IVP[1]*2.; wdz=IVP[2]*2.; }
vec3 wpos(vec2 uv,float d){ vec4 h=w00+wdx*uv.x+wdy*uv.y+wdz*d; return h.xyz/h.w; }
float sh(vec3 p,float rnd,float rad,int n){
  vec4 a=SV0*vec4(p,1); vec3 c=a.xyz*.5+.5; bool near=all(greaterThan(c.xy,vec2(.01)))&&all(lessThan(c.xy,vec2(.99)))&&c.z<1.;
  if(!near){ a=SV1*vec4(p,1); c=a.xyz*.5+.5; if(any(lessThan(c.xy,vec2(.002)))||any(greaterThan(c.xy,vec2(.998)))||c.z>1.) return 1.; }
  float s=0., rr=near?rad/texel0:rad/texel1;
  for(int i=0;i<n;i++){ float an=2.*PI*(rnd+float(i)*.61803), r=sqrt((float(i)+fract(rnd*7.13))/float(n))*rr; vec2 q=c.xy+vec2(cos(an),sin(an))*r;
    s+=near?texture(S0,vec3(q,c.z)):texture(S1,vec3(q,c.z)); }
  return s/float(n); }
float hg(float c,float g){ return (1.-g*g)/(4.*PI*pow(1.+g*g-2.*g*c,1.5)); }
void main(){
  wini(); float d=textureLod(D,u,0.).r; vec3 p=wpos(u,d), v=p-eye; float dist=length(v); vec3 V=v/dist;
  float r=fract(ign(gl_FragCoord.xy)+k*.61803399), r2=fract(ign(gl_FragCoord.yx+17.3)+k*.7548777);
  vec3 col; float mu=dot(V,L); bool sky=d>=1.;
  if(sky){ col=pano(V,0.); dist=900.;
    if(stars>0.&&V.z>0.){ vec3 q=V*170., i=floor(q); float h=h31(i); if(h>.982){ vec3 f=fract(q)-.5-(vec3(h31(i+7.),h31(i+13.),h31(i+29.))-.5)*.6; float s=exp(-dot(f,f)*(90.+500.*h31(i+3.))); col+=stars*s*mix(vec3(.7,.85,1.),vec3(1.,.8,.9),h31(i+5.))*(.4+3.*pow(h31(i+11.),6.))*(.75+.25*sin(t*3.+h*900.))*smoothstep(0.,.25,V.z); } }
  } else {
    vec4 a=textureLod(A,u,0.), b=textureLod(B,u,0.), g=textureLod(C,u,0.); int id=int(a.a*255.+.5); vec3 al=pow(a.rgb,vec3(2.2)); vec3 n=normalize(b.xyz); float nl=max(dot(n,L),0.);
    if(id==7) col=al*b.w;
    else{
      float s=nl>0.?sh(p+n*.02+L*.012,r,.03,3):0.;
      float ao=1.; if(dist<45.){ ao=0.; float R=clamp(.40/dist*res.y*.9,3.,110.);
        for(int i=0;i<4;i++){ float an=2.*PI*(r+float(i)*.381966), rr=sqrt((float(i)+r2)/4.)*R; vec2 q=u+vec2(cos(an),sin(an))*rr/res; vec3 w=wpos(q,textureLod(D,q,0.).r)-p; float l=dot(w,w);
          ao+=max(dot(w,n)-.012,0.)/(sqrt(l)+.02)*smoothstep(.34,.0,l); }
        ao=clamp(1.-ao/4.*1.6,.10,1.); }
      ao*=g.a;
      vec3 amb=mix(gndC,skyC,n.z*.5+.5)*ao+g.rgb*g.rgb*blk*mix(.55,1.,ao);
      vec3 sp=vec3(0); float gl=id==6?.55:id==11?.4:id==3?.10:.10;
      vec3 dl=sunC*nl*s; { vec3 H=normalize(L-V); sp+=sunC*s*pow(max(dot(n,H),0.),id==6?46.:24.)*gl*1.4*step(.001,nl); }
      for(int i=0;i<nL;i++){ vec3 w=LP[i].xyz-p; float l2=dot(w,w); if(l2>LP[i].w*LP[i].w) continue; float l=sqrt(l2); w/=l; float q=l/LP[i].w; q=1.-q*q*q*q; float f=q*q/(l2+.06);
        float nn=max((dot(n,w)+LC[i].w)/(1.+LC[i].w),0.); dl+=LC[i].rgb*f*nn*mix(.45,1.,ao); if(dot(n,w)>0.){ vec3 H=normalize(w-V); sp+=LC[i].rgb*f*pow(max(dot(n,H),0.),32.)*gl*.9; } }
      col=al*(dl+amb)+sp*mix(vec3(1),al*1.5+.1,id==6?.7:.35);
      if(id==6){ vec3 R=reflect(V,n); R.z=abs(R.z); float f=pow(1.-max(dot(n,-V),0.),5.); col+=mix(vec3(.6),al*1.6+.1,.7)*pano(R,5.)*(.20+.5*f)*ao; col+=vec3(.42,.17,.95)*b.w*b.w*.62; }
      if(id==11) col+=al*b.w;
      if(id==3){ vec3 R=V; float f=pow(1.-max(dot(n,-V),0.),4.); col+=(al*.6+.02)*pano(vec3(V.xy,abs(V.z)+.25),5.)*f*.9*ao; }
      if(id==1&&b.w>0.&&dist<60.){                                              // мокрый/полированный пол: отражения
        vec3 nn=normalize(n+vec3(textureLod(N3,p*.37,0.).r-.5,textureLod(N3,p.yxz*.41+.3,0.).r-.5,0)*.05); vec3 R=reflect(V,nn); float f=.05+.95*pow(1.-max(dot(nn,-V),0.),5.);
        vec3 rc=pano(vec3(R.xy,abs(R.z)),3.)*g.a*.8;
        if(ssr>0.){ float st=.10; vec3 q=p+n*.02+R*st*r2; for(int i=0;i<18;i++){ q+=R*st; st*=1.24; vec4 h=VP*vec4(q,1); if(h.w<.05) break; vec2 w=h.xy/h.w*.5+.5; if(any(lessThan(w,vec2(0)))||any(greaterThan(w,vec2(1)))) break;
          vec4 z=textureLod(PREV,w,0.); float dq=distance(q,eye); if(z.a<dq-.015&&z.a>dq-st*1.6-.25){ vec2 e=smoothstep(vec2(0),vec2(.08),w)*smoothstep(vec2(0),vec2(.08),1.-w); rc=mix(rc,min(z.rgb,vec3(6)),e.x*e.y); break; } } }
        float m=.55+.45*dot(al,vec3(1.2)); col+=rc*f*b.w*m; }
    } }
  // --- объём: дымка с лучами и свечение вокруг огней
  float far=min(dist,70.), T=1.; vec3 add=vec3(0);
  if(haze>0.){ float dt=far/float(steps), ph=hg(mu,.55)*.9+hg(mu,.1)*.5; float nz=shafts>0.?.6+.8*textureLod(N3,(eye+V*far*r2*r2)*.05+vec3(t*.01,0,-t*.006),0.).r:1.; for(int i=0;i<steps;i++){ float s=(float(i)+r)*dt; vec3 q=eye+V*s; float dn=haze*(.4+1.4*exp(-max(q.z,0.)/3.));
      dn*=nz; float vis=sh(q,r2,.02,1), ex=dn*dt, w=1.-exp(-ex); add+=T*w*(sunC*vis*ph*shafts+skyC*.12+gndC*.10); T*=exp(-ex); }
    for(int i=0;i<nL;i++){ vec3 w=LP[i].xyz-eye; float b0=dot(w,V), h=sqrt(max(dot(w,w)-b0*b0,.03)); add+=LC[i].rgb*haze*.10*(atan((far-b0)/h)+atan(b0/h))/h; } }
  if(!sky){ float f=1.-exp(-pow(max(dist-12.,0.)*fogD,1.3)); vec3 h=mix(fogC,pano(normalize(vec3(V.xy,.06)),4.)*.8,fogP); col=mix(col,h,f); }
  o=vec4(col*T+add,min(dist,400.));
}"""

# ---------------------------------------------------------------- лёд (вперёд, с преломлением)
ICE_VS = HEAD + """
in vec3 p; in vec3 n; in vec3 b; in vec4 r0; in vec4 r1; in vec4 r2; in vec4 mi;     // mi: зерно, трещины, вуаль, преломление
uniform mat4 VP; out vec3 vn; out vec3 vw; out vec3 vb; out vec3 vl; flat out vec4 vm;
void main(){ vec3 w=vec3(dot(r0,vec4(p,1)),dot(r1,vec4(p,1)),dot(r2,vec4(p,1))); vn=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n)); vw=w; vb=b; vl=p*vec3(length(r0.xyz),length(r1.xyz),length(r2.xyz)); vm=mi; gl_Position=VP*vec4(w,1); }"""
ICE_FS = HEAD + """
in vec3 vn; in vec3 vw; in vec3 vb; in vec3 vl; flat in vec4 vm; out vec4 o;
uniform sampler2D CP, PANO; uniform sampler3D N3; uniform mat4 V4; uniform vec3 eye, L, sunC, skyC, gndC, crC; uniform vec2 res; uniform float sunYaw, skyG, k, t; uniform int nL; uniform vec4 LP[14]; uniform vec4 LC[14];
""" + SKYF + """
float n3(vec3 p){ return textureLod(N3,p,0.).r; }
vec3 h33(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float crack(vec3 p){ vec3 i=floor(p), f=p-i; float a=9., b=9.; for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){ vec3 g=vec3(x,y,z), q=g+h33(i+g)-f; float d=dot(q,q); if(d<a){ b=a; a=d; } else if(d<b) b=d; } return sqrt(b)-sqrt(a); }
void main(){ vec3 V=normalize(vw-eye); vec3 N=normalize(vn); if(dot(N,V)>0.) discard; float dist=distance(vw,eye);
  vec3 q=vl*2.1+vm.x*7.; vec3 bm=vec3(n3(q*.35),n3(q*.35+.33),n3(q*.35+.66))-.5; vec3 Nb=normalize(N+bm*.34);
  vec2 uv=gl_FragCoord.xy/res; vec3 nv=mat3(V4)*Nb; float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23))+k*3.7)*43758.5);
  vec2 off=-nv.xy*vm.w*(.8+.4*j)/(1.+dist*.12); vec4 bg=textureLod(CP,uv+off,0.); if(bg.a<dist-.3) bg=textureLod(CP,uv,0.);
  float f=.04+.96*pow(1.-max(dot(Nb,-V),0.),5.); vec3 env=min(pano(vec3(reflect(V,Nb).xy,abs(reflect(V,Nb).z)),3.),vec3(1.1));
  float vein=n3(vl*.55+vm.x)*.6+n3(vl*1.9+vm.x)*.4; vein=smoothstep(.42,.80,vein);
  vec3 lit=skyC*.8+gndC*.4+sunC*(.10+.32*max(dot(Nb,L),0.)); vec3 sp=sunC*pow(max(dot(Nb,normalize(L-V)),0.),160.)*1.4;
  for(int i=0;i<nL;i++){ vec3 w=LP[i].xyz-vw; float l2=dot(w,w); if(l2>LP[i].w*LP[i].w) continue; float l=sqrt(l2), z=l/LP[i].w; z=1.-z*z*z*z; float a=z*z/(l2+.06); w/=l; lit+=LC[i].rgb*a*(.25+.4*max(dot(Nb,w),0.)); sp+=min(LC[i].rgb*a,vec3(2.))*pow(max(dot(Nb,normalize(w-V)),0.),120.)*1.3; }
  vec3 ice=vec3(.62,.82,.96); float e=min(vb.x,min(vb.y,vb.z)); float ed=(1.-smoothstep(0.,.020+.004*dist,e))*(vm.y>0.?.45:1.);
  float ve=clamp(vm.z*(.35+1.1*vein)+ed*.35,0.,1.);
  vec3 c=bg.rgb*mix(vec3(1),ice,.55)*(1.-f)*(1.-ve)+ice*lit*ve*.85+env*f*1.3+sp+ice*lit*ed*.5;
  if(vm.y>0.){ float cr=crack(vl*1.7+vm.x), cr2=crack(vl*4.3+3.); float g=n3(vl*.33+vm.x*.31+.2); float on=smoothstep(1.-vm.y*1.15,1.-vm.y*1.15+.10,g);
    float w=(.008+.012*vm.y)*clamp(dist*.28,.45,1.4); float s=(1.-smoothstep(w*.3,w,cr))*on+(1.-smoothstep(0.,w,cr2))*on*.22; c+=crC*s*(.5+1.5*vm.y*vm.y); c+=crC*exp(-cr*9.)*on*.10*vm.y; }
  o=vec4(c,dist); }"""

# ---------------------------------------------------------------- дым
SMOKE_VS = HEAD + """
in vec2 q; in vec4 a; in vec4 b; in vec4 c;     // a: место, размер; b: цвет, плотность; c: зерно, поворот, своё свечение (0 — тень/пыль), рваность
uniform mat4 VP; uniform vec3 R, U; out vec2 vq; out vec3 vw; flat out vec4 vb; flat out vec4 vc;
void main(){ float s=sin(c.y), k=cos(c.y); vec2 r=vec2(k*q.x-s*q.y,s*q.x+k*q.y)*a.w*2.; vq=q*2.; vb=b; vc=c; vw=a.xyz+R*r.x+U*r.y; gl_Position=VP*vec4(vw,1); }"""
SMOKE_FS = HEAD + """
in vec2 vq; in vec3 vw; flat in vec4 vb; flat in vec4 vc; out vec4 o; uniform sampler2D CP; uniform sampler3D N3; uniform vec3 eye; uniform vec2 res;
void main(){ float r=length(vq); if(r>1.) discard; float n=textureLod(N3,vec3(vq*.21+vc.x,vc.x*3.7),0.).r*.6+textureLod(N3,vec3(vq*.55+vc.x*2.,vc.x*1.3),0.).r*.4;
  float a=smoothstep(0.,.55,(1.-r)*1.25+(n-.5)*vc.w-.12); float d=distance(vw,eye), z=textureLod(CP,gl_FragCoord.xy/res,0.).a;
  a*=clamp((z-d)/.22+.15,0.,1.)*clamp((d-.25)/.6,0.,1.)*vb.a; if(a<.003) discard; float sh=.65+.7*(n-.35)+.18*vq.y; o=vec4(vb.rgb*sh*a,a*(1.-vc.z)); }"""

# ---------------------------------------------------------------- искры/огоньки/молнии
GLOW_VS = HEAD + """
in vec2 q; in vec4 a; in vec4 b; in vec4 c;     // a: место, радиус; b: ось черты (м), вид; c: цвет
uniform mat4 VP; uniform vec3 R, U, eye; out vec2 vq; out float vd; flat out vec4 vc; flat out float vk;
void main(){ vec3 w; float l=length(b.xyz); if(l>1e-4){ vec3 e=normalize(a.xyz-eye), ax=b.xyz/l, s=normalize(cross(ax,e)+1e-6); w=a.xyz+ax*q.x*(l+a.w*2.)+s*q.y*a.w*2.; }
  else w=a.xyz+(R*q.x+U*q.y)*a.w*2.; vq=q*2.; vc=c; vk=l>1e-4?1.:0.; vd=distance(w,eye); gl_Position=VP*vec4(w,1); }"""
GLOW_FS = HEAD + """
in vec2 vq; in float vd; flat in vec4 vc; flat in float vk; out vec4 o;
void main(){ float a=vk>.5?(1.-vq.y*vq.y)*(1.-vq.x*vq.x*vq.x*vq.x):1.-dot(vq,vq); if(a<=.04) discard; a=vk>.5?a:a*a; o=vec4(vc.rgb*a,vd); }"""
# ---------------------------------------------------------------- след клинка
RIB_VS = HEAD + "in vec3 p; in vec4 c; in vec2 uv; uniform mat4 VP; out vec4 vc; out vec2 vu; void main(){ vc=c; vu=uv; gl_Position=VP*vec4(p,1); }"
RIB_FS = HEAD + "in vec4 vc; in vec2 vu; out vec4 o; void main(){ float a=vc.a*pow(vu.y,2.2)*smoothstep(1.,.93,vu.y); o=vec4(vc.rgb*a,a*.12); }"

COPY = HEAD + "in vec2 u; out vec4 o; uniform sampler2D T; void main(){ o=textureLod(T,u,0.); }"

ACC = HEAD + "in vec2 u; out vec4 o; uniform sampler2D T; uniform float w; void main(){ o=textureLod(T,u,0.)*w; }"

# ---------------------------------------------------------------------- небо: северное сияние
AURORA = HEAD + """
in vec2 u; out vec4 o; uniform sampler3D N3; uniform float seed, pink; uniform vec2 uvo, uvs; const float PI=3.14159265;
float n3(vec3 p){ return textureLod(N3,p,0.).r; }
float fb(vec3 p){ return n3(p)*.5+n3(p*2.03+.17)*.27+n3(p*4.1+.41)*.15+n3(p*8.3+.77)*.08; }
float cur(vec2 p){ vec2 w=vec2(n3(vec3(p*.10,.2)),n3(vec3(p*.10+.4,.7)))-.5; p+=w*1.9; float a=n3(vec3(p*vec2(.16,.085),.31)); float r=1.-abs(a-.5)*2.; r=pow(max(r,0.),9.); float f=n3(vec3(p*vec2(1.3,.35),.6)); return r*(.55+.75*f)*smoothstep(.25,.6,n3(vec3(p*.05+.3,.9))); }
void main(){ vec2 w=uvo+u*uvs; float az=(w.x-.5)*2.*PI, el=w.y*w.y*PI*.5; vec3 V=vec3(sin(az)*cos(el),cos(az)*cos(el),sin(el)); float z=max(V.z,0.);
  float side=.5+.5*sin(az+pink);                                                    // 1 — розовая сторона, 0 — бирюзовая
  vec3 c=mix(vec3(.010,.020,.045),vec3(.006,.009,.026),smoothstep(0.,.7,z)); c+=mix(vec3(.012,.085,.095),vec3(.11,.028,.085),side)*exp(-z*4.2)*.62;
  float nb=fb(V*.55+seed), nb2=fb(V*.9+seed+.5); c+=mix(vec3(.02,.12,.16),vec3(.22,.05,.17),clamp(side*1.3-.15+(nb2-.5),0.,1.))*pow(smoothstep(.38,.85,nb),1.8)*(.4+.9*exp(-z*1.6))*.55;
  vec3 s=vec3(0); float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));
  for(int i=0;i<70;i++){ float q=(float(i)+j)/70.; float h=1.+q*1.35; vec2 p=V.xy/(z+.16)*h*2.3+seed*9.; float d=cur(p); vec3 g=mix(vec3(.05,1.,.45),vec3(.04,.50,.95),smoothstep(0.,.45,q)); g=mix(g,vec3(.95,.10,.62),smoothstep(.12,.75,q+side*.55-.18)); s+=g*d*exp(-q*2.7)*smoothstep(0.,.05,q); }
  c+=s/70.*7.5*smoothstep(.0,.16,z)*(1.-.45*smoothstep(.6,1.,z));
  float cl=smoothstep(.50,.78,fb(vec3(V.xy/(z+.10)*.055,seed+.3)))*smoothstep(0.,.10,z)*exp(-z*1.8); c=mix(c,c*.35+mix(vec3(.018,.030,.045),vec3(.045,.024,.045),side),cl*.75);
  o=vec4(c,1); }"""

# --------------------------------------------------------------------- пост
DOWN = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 px; uniform float pre;
void main(){ vec3 c=texture(T,u).rgb*.125; for(int i=0;i<4;i++){ vec2 q=vec2(i&1,i>>1)*2.-1.; c+=texture(T,u+q*px).rgb*.125+texture(T,u+q*px*2.).rgb*.0625+texture(T,u+vec2(i<2?q.x*2.:0.,i<2?0.:q.x*2.)*px).rgb*.03125; }
 if(pre>0.) { c=min(c,vec3(24)); float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.35,1.7,l); } o=vec4(c,1); }"""
UP = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 px;
void main(){ vec3 c=texture(T,u).rgb*4.; c+=(texture(T,u+vec2(px.x,0)).rgb+texture(T,u-vec2(px.x,0)).rgb+texture(T,u+vec2(0,px.y)).rgb+texture(T,u-vec2(0,px.y)).rgb)*2.; for(int i=0;i<4;i++) c+=texture(T,u+(vec2(i&1,i>>1)*2.-1.)*px).rgb; o=vec4(c/16.,1); }"""
DOF = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 res; uniform float focus, ap, mx;
float coc(float d){ return clamp(ap*abs(1./focus-1./max(d,.05)),0.,mx); }
void main(){ vec4 c=textureLod(T,u,0.); float c0=coc(c.a); vec3 s=c.rgb; float w=1.; float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;
 for(int i=1;i<64;i++){ float r=sqrt(float(i)/64.)*mx, a=float(i)*2.399963+j; vec2 q=u+vec2(cos(a),sin(a))*r/res; vec4 t=textureLod(T,q,0.); float cc=coc(t.a); if(t.a>c.a+.1) cc=min(cc,c0*1.2+.5); float k=smoothstep(r-1.,r+1.,cc)/max(cc*cc,1.); s+=min(t.rgb,vec3(24./max(1.,cc*.6)))*k*max(c0*c0,1.); w+=k*max(c0*c0,1.); }
 o=vec4(s/w,c.a); }"""
# смаз склейки: рывок камеры (dir) и «въезд» (zoom)
WHIP = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T; uniform vec2 dir, zc; uniform float zoom;
void main(){ vec3 s=vec3(0); float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))), w=0.; for(int i=0;i<40;i++){ float k=(float(i)+j)/40.-.5; vec2 q=u+dir*k; q=zc+(q-zc)*(1.-zoom*(k+.5)); q=abs(q); q=1.-abs(1.-q); s+=min(textureLod(T,q,0.).rgb,vec3(12)); w+=1.; } o=vec4(s/w,textureLod(T,u,0.).a); }"""
POST = HEAD + """in vec2 u; out vec4 o; uniform sampler2D T, BL; uniform vec2 res; uniform float expo, bloom, vig, ca, white, black, sat, seed, con, inv; uniform vec3 tint, shad;
vec3 aces(vec3 x){ const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=a*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(b*x,0.,1.); }
void main(){ vec2 c=u-.5; float asp=res.x/res.y; float r2=dot(c*vec2(asp,1),c*vec2(asp,1));
 vec3 x=ca>0.?vec3(texture(T,u-c*r2*ca).r,texture(T,u).g,texture(T,u+c*r2*ca).b):texture(T,u).rgb;
 vec2 e=1./res; vec3 bl4=(texture(T,u+vec2(e.x,0)).rgb+texture(T,u-vec2(e.x,0)).rgb+texture(T,u+vec2(0,e.y)).rgb+texture(T,u-vec2(0,e.y)).rgb)*.25; x=max(x+clamp((x-bl4)*.35,-.12,.12),0.);
 x+=texture(BL,u).rgb*bloom; x*=expo*tint; x*=1.-vig*smoothstep(.12,1.05,r2); x=aces(x*1.55);
 float l=dot(x,vec3(.2126,.7152,.0722)); x=max(mix(vec3(l),x,sat),0.); x=mix(x,x*x*(3.-2.*x),con); x+=shad*(1.-l)*(1.-l);
 x=pow(clamp(x,0.,1.),vec3(1./2.2)); if(inv>0.){ float g=dot(x,vec3(.3,.59,.11)); g=1.-smoothstep(.18,.42,g); x=mix(x,vec3(g)*vec3(.92,.96,1.),inv); }
 x=mix(x,vec3(.95,.98,1.),white)*(1.-black); float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+seed)*43758.5453)-.5; o=vec4(x+n/255.,1); }"""
