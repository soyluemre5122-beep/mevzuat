// Kalabalık çizici: poz dokusu + örnekleme. Her örnek iki poz arasında karışır; tek çizimde binlerce hayvan.
import * as THREE from 'three'; import * as O from '/sinema.js';
const yukle = async ad => { const b = await (await fetch(`/model/${ad}.bin`)).arrayBuffer(), [n, m, P] = new Uint32Array(b, 0, 3); return { n, P, v: new Float32Array(b, 12, n * P * 6), ix: new Uint32Array(b, 12 + n * P * 24, m) }; };
const GL = `attribute vec4 aP;attribute vec3 aR;attribute vec3 aS;attribute float aI;uniform highp sampler2D uV;uniform int uS;varying vec3 vRst,vRk,vRs;
vec3 pz(float p,float o){return texelFetch(uV,ivec2(int(aI)%4096,(int(p)*2+int(o))*uS+int(aI)/4096),0).xyz;}
vec3 kar(float o){return mix(pz(aP.x,o),pz(aP.y,o),aP.z);}`;
export async function suru(ad, kap, malzeme, golgelendir) { // kap: LOD başına en çok örnek
  const L = [];
  for (let j = 0; j < 3; j++) {
    const d = await yukle(ad + j), g = new THREE.BufferGeometry(), r = new Float32Array(d.n * 3), st = Math.ceil(d.n / 4096), T = new Float32Array(4096 * st * d.P * 2 * 4), I = new Float32Array(d.n); for (let i = 0; i < d.n; i++) { I[i] = i; for (let k = 0; k < 3; k++) r[i * 3 + k] = d.v[i * 6 + k]; for (let p = 0; p < d.P; p++) for (let o = 0; o < 2; o++) for (let k = 0; k < 3; k++) T[((p * 2 + o) * st * 4096 + i) * 4 + k] = d.v[(p * d.n + i) * 6 + o * 3 + k]; }
    g.setAttribute('position', new THREE.BufferAttribute(r, 3)); g.setAttribute('normal', new THREE.BufferAttribute(r.slice(), 3)); g.setAttribute('aI', new THREE.BufferAttribute(I, 1)); g.setIndex(new THREE.BufferAttribute(d.ix, 1));
    const at = {}; for (const [k, s] of [['aP', 4], ['aR', 3], ['aS', 3]]) { at[k] = new THREE.InstancedBufferAttribute(new Float32Array(kap[j] * s), s); at[k].setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, at[k]); }
    const doku = new THREE.DataTexture(T, 4096, d.P * 2 * st, THREE.RGBAFormat, THREE.FloatType); doku.needsUpdate = true; const uV = { value: doku }, uS = { value: st };
    const m = malzeme.clone(); m.onBeforeCompile = q => { q.uniforms.uV = uV; q.uniforms.uS = uS; q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\n' + GL).replace('#include <beginnormal_vertex>', 'vec3 objectNormal=normalize(kar(1.));').replace('#include <begin_vertex>', 'vec3 transformed=kar(0.);vRst=position;vRk=aR;vRs=aS;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRst,vRk,vRs;' + golgelendir.ust).replace('#include <color_fragment>', golgelendir.renk).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + (golgelendir.puruz || '')).replace('#include <normal_fragment_maps>', window.DUZ ? '' : (golgelendir.normal || '')); };
    m.customProgramCacheKey = () => ad; const dm = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); dm.onBeforeCompile = q => { q.uniforms.uV = uV; q.uniforms.uS = uS; q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\n' + GL).replace('#include <begin_vertex>', 'vec3 transformed=kar(0.);'); };
    dm.customProgramCacheKey = () => 'g' + ad; const o = new THREE.InstancedMesh(g, m, kap[j]); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.customDepthMaterial = dm; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.count = 0; O.scene.add(o); L.push({ o, at, d, kap: kap[j] });
  }
  const R = { L, sifir() { for (const l of L) l.o.count = 0; }, ekle(lod, M, a, b, k, rk, ds) { while (lod < 2 && L[lod].o.count >= L[lod].kap) lod++; const l = L[lod], i = l.o.count; if (i >= l.kap) return; l.o.count++; l.o.setMatrixAt(i, M); l.at.aP.setXYZW(i, a, b, k, 0); l.at.aR.setXYZ(i, ...rk); l.at.aS.setXYZ(i, ...ds); }, bitir() { for (const l of L) { l.o.instanceMatrix.needsUpdate = true; for (const k in l.at) l.at[k].needsUpdate = true; l.o.visible = l.o.count > 0; } },
    nokta(i, a, b, k, o, hedef) { const { v, n } = L[1].d, p = (a * n + i) * 6 + o, q = (b * n + i) * 6 + o; return hedef.set(v[p] + (v[q] - v[p]) * k, v[p + 1] + (v[q + 1] - v[p + 1]) * k, v[p + 2] + (v[q + 2] - v[p + 2]) * k); } };
  return R;
}
export const G3 = `float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
export const EGRI = k => `{vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float h=${k};vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 g=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2);normal=normalize(abs(dt)*normal-g);}`;
// aR: ana renk · aS: (desen 0 düz / 1 tekir / 2 beyazlı, göz tonu, rastgele)
export const KEDI = { ust: G3 + 'float ozel;', renk: `vec3 p=vRst;float ax=abs(p.x);vec3 c=vRk;ozel=0.;float kl=ns(p*vec3(420.,420.,150.)+vRs.z*40.);
if(vRs.x>.5&&vRs.x<1.5){float s=sin(p.z*105.+ns(p*26.+vRs.z*9.)*5.+p.y*16.);float y=smoothstep(.05,.7,s)*smoothstep(.10,.2,p.y+.04);if(p.z>.19)y=smoothstep(.2,.8,sin(ax*230.))*smoothstep(.345,.36,p.y);if(p.y<.18)y=smoothstep(.2,.8,sin(p.y*150.))*.7;c=mix(c,c*.26,y*.85);}
float bz=0.;if(vRs.x>1.5){float n=ns(p*11.+vRs.z*23.);bz=smoothstep(.02,-.02,p.y-.13-.2*(n-.35));if(p.z>.17)bz=max(bz,smoothstep(.012,.0,ax-.013-.25*max(0.,.335-p.y)));}
bz=max(bz,.55*smoothstep(.29,.25,p.z)*0.+.6*smoothstep(.05,.0,length((p-vec3(0.,.305,.275))*vec3(1.,1.4,1.)))*step(.2,p.z));c=mix(c,vec3(.86,.82,.76),bz);
c*=.72+.5*kl;c*=mix(.72,1.,smoothstep(.0,.2,p.y));
vec3 ki=vec3(ax,p.yz)-vec3(.040,.395,.232);if(length(ki*vec3(1.1,.62,.8))<.0125&&p.z>.216)c=mix(c,vec3(.62,.30,.27),.8);
if(length((p-vec3(0.,.3265,.2895))*vec3(1.,1.35,.6))<.0056){c=vec3(.52,.2,.18);ozel=.5;}
vec3 g=vec3(ax,p.yz)-vec3(.0215,.3435,.269);float gd=length(g.xy*vec2(1.,1.12));if(gd<.0118&&p.z>.25){ozel=1.;c=mix(vec3(.62,.5,.06),vec3(.12,.45,.2),vRs.y);c=mix(c,vec3(.004),smoothstep(.0052,.0042,length(g.xy*vec2(1.7,.8))));c=mix(c,vec3(.01),smoothstep(.0098,.0112,gd));float pr=length(vec2(p.x,p.y)-vec2(sign(p.x)*.0215-.003,.3475));c=mix(c,vec3(3.),smoothstep(.0022,.0012,pr));}
diffuseColor.rgb=c;`, puruz: 'roughnessFactor=mix(.86,.12,ozel);', normal: EGRI('.0011*ns(vRst*vec3(420.,420.,150.))*(1.-ozel)') };
export const GORIL = { ust: G3 + 'float ozel;', renk: `vec3 p=vRst;float ax=abs(p.x);ozel=0.;float kl=ns(p*vec3(120.,34.,60.)),k2=ns(p*vec3(240.,70.,120.)+7.);vec3 c=mix(vec3(.012,.011,.011),vec3(.060,.052,.049),kl*.6+k2*.4);
float sr=smoothstep(.80,.95,p.y+.10*kl)*smoothstep(.26,.05,p.z)*smoothstep(-.66,-.5,p.z)*vRs.x;c=mix(c,vec3(.36,.35,.34)*(.55+.7*k2),sr*.9);c=mix(c,vec3(.11,.055,.035)*(.5+k2),.6*smoothstep(1.38,1.46,p.y)*step(.35,p.z));
float yz=smoothstep(.02,-.02,length((p-vec3(0.,1.235,.74))*vec3(1.05,.86,1.))-.128+.02*kl);float el=smoothstep(.155,.12,p.y+.02*kl);float gg=smoothstep(.03,-.03,length((p-vec3(0.,.93,.50))*vec3(.8,1.,1.))-.17)*step(.3,p.z)*step(p.y,1.05);float d=max(yz,max(el,gg*.8));c=mix(c,vec3(.052,.044,.043)*(.8+.5*ns(p*55.)),d);ozel=d*.45;
if(length((vec3(ax,p.yz)-vec3(.026,1.228,.80))*vec3(1.,1.2,.7))<.012)c=vec3(.004);if(abs(p.y-1.155-.12*ax*ax*8.)<.006&&ax<.06&&p.z>.76)c*=.25;
vec3 g=vec3(ax,p.yz)-vec3(.050,1.292,.728);if(length(g*vec3(1.,1.25,.6))<.0195){ozel=1.;c=vec3(.13,.05,.018);c=mix(c,vec3(.003),smoothstep(.0085,.0065,length(g.xy)));c=mix(c,vec3(.02,.012,.01),smoothstep(.013,.016,length(g.xy)));float pr=length(p.xy-vec2(sign(p.x)*.050-.005,1.298));c=mix(c,vec3(3.),smoothstep(.0042,.0026,pr));}
{float ag=smoothstep(.0085,.004,abs(p.y-1.155))*step(ax,.062)*step(.62,p.z)*step(p.z,.795);c=mix(c,vec3(.035,.006,.006),ag);}
diffuseColor.rgb=c*vRk;`, puruz: 'roughnessFactor=mix(.74,.16,ozel);', normal: EGRI('.0055*(ns(vRst*vec3(120.,34.,60.))*.6+ns(vRst*vec3(240.,70.,120.)+7.)*.4)*(1.-ozel)') };
