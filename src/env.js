// 폐교 안팎 : 모델, 겹친 외벽 재질, 구운 조명
import * as THREE from 'three';
import { again, flat } from './retry.js';
import { KTX2Loader } from '../vendor/KTX2Loader.js';
import { tier } from './tier.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';
const cache = new Map();
// 그림은 그래픽 카드가 바로 읽는 압축 형식(KTX2)으로 받는다. 메모리를 여덟 배쯤 덜 쓴다
let ktx = null; const R8 = /(^|\/)(ao\d?|emaskb)$/; export const ktxOf = r => { if (!ktx) { ktx = new KTX2Loader(); ktx.setWorkerLimit(Math.max(1, Math.min(3, (navigator.hardwareConcurrency || 4) - 1))); ktx.detectSupport(r); if (Q.soft) for (const k in ktx.workerConfig) ktx.workerConfig[k] = false; } return ktx; };
export function maker(lite, renderer) {
  const an = Math.min(Q.weak ? 1 : lite ? 4 : 12, renderer.capabilities.getMaxAnisotropy()), tl = new THREE.TextureLoader();
  return (n, sr, o = {}) => {
    const key = n + (sr ? 1 : 0) + JSON.stringify(o); if (cache.has(key)) return cache.get(key); if (Q.weak && !sr && /_[nr]$/.test(n)) return Promise.resolve(null);
    const u = './' + (n.includes('/') ? n : (lite ? 'tex/lite/' : 'tex/') + n), g = R8.test(n), web = () => again(() => tl.loadAsync(u + '.webp')).catch(e => { if (u.includes('tex/lite/')) return tl.loadAsync(u.replace('lite/', '') + '.webp'); throw e; }), p = (g ? web() : ktxOf(renderer).loadAsync(u + '.ktx2').catch(web)).catch(() => flat(n)).then(t => { t.flipY = false; if (g && !t.isDataTexture) t.format = THREE.RedFormat; t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.anisotropy = an; t.colorSpace = sr ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (o.uv1) t.channel = 1; t.needsUpdate = true; return t; }); cache.set(key, p); return p;
  };
}
// 가장 가벼운 설정에서는 요철과 반짝임을 빼고 셈이 싼 재질을 쓴다
export const Q = { weak: false, get soft() { return /SwiftShader|llvmpipe|Basic Render/i.test(tier.gpu || ''); } }; const DROP = ['normalMap', 'normalScale', 'roughness', 'roughnessMap', 'metalness', 'envMapIntensity']; export const Std = o => { if (!Q.weak) return new THREE.MeshStandardMaterial(o); o = { ...o }; for (const k of DROP) delete o[k]; return new THREE.MeshLambertMaterial(o); };
// 손전등 빛에도 구석 그늘이 남게 한다
export const occ = (s, k) => { if (!s.fragmentShader.includes('aoMap')) return; s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n#ifdef USE_AOMAP\n diffuseColor.rgb*=mix(1.,texture2D(aoMap,vAoMapUv).r,${k.toFixed(2)});\n#endif`); };
const mipA = s => { s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', `{vec2 q=vMapUv*vec2(textureSize(map,0));vec2 dx=dFdx(q),dy=dFdy(q);diffuseColor.a*=1.+.28*max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))));}\n#include <alphatest_fragment>`); };
const BOXUV = `vec3 Ng=normalize(vWn),an=abs(Ng),T,B;vec2 q;if(an.x>.62){q=vec2(vWp.z,-vWp.y);T=vec3(0,0,1);B=vec3(0,1,0);}else if(an.z>.62){q=vec2(vWp.x,-vWp.y);T=vec3(1,0,0);B=vec3(0,1,0);}else{q=vWp.xz;T=vec3(1,0,0);B=vec3(0,0,-1);}`;
const world = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;varying vec3 vWn;').replace('#include <project_vertex>', '#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;vWn=mat3(modelMatrix)*objectNormal;'); };
const wet = 'vec3 nm(vec4 t){return t.xyz*2.-1.;}\n';
function extWall(t) {
  const m = Std({ vertexColors: true, aoMap: t.ao, roughness: 1 });
  m.onBeforeCompile = s => {
    world(s); for (const k of ['pc', 'pn', 'cc', 'cn', 'bc', 'bn', 'chip', 'mk', 'mb']) s.uniforms['t_' + k] = { value: t[k] };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWp;varying vec3 vWn;uniform sampler2D t_pc,t_pn,t_cc,t_cn,t_bc,t_bn,t_chip,t_mk,t_mb;${wet}
vec3 relief(vec3 N,float h){vec3 a=dFdx(vWp),b=dFdy(vWp),r1=cross(b,N),r2=cross(N,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*N-g);}`)
      .replace('#include <map_fragment>', `${BOXUV}
 vec2 uv=q*.5;vec4 ch=texture2D(t_chip,uv),c2=texture2D(t_chip,uv*.313+vec2(.37,.11));
 vec4 mk;bool flat_=an.y>.62;if(flat_)mk=Ng.y>0.?vec4(.24,.0,.62,0.):vec4(.10,.0,.30,0.);else{vec2 mu=an.x>.62?vec2((vWp.z+20.5)/41.,(8.75-vWp.y)/20.48):vec2((vWp.x+(vWp.z>0.?10.:26.))/41.,.5+(8.75-vWp.y)/20.48);mk=vec4(texture2D(t_mk,mu).rgb,texture2D(t_mb,mu).r);}
 float f=clamp((ch.r*.46+c2.r*.32+ch.g*.22-.5)*1.75+.5,0.,1.),L=max(mk.r*.95+.045,vColor.g),p=f-L,aa=fwidth(p)*.7+.008;
 float top=smoothstep(-aa,aa,p),p2=p+.085+.16*(ch.b-.45),mid=smoothstep(-aa,aa,p2)*(1.-top)*step(vColor.g,.86),pb=mk.a*1.32-.40-(1.-c2.r)*.30-(1.-ch.r)*.34-ch.g*.10,br=smoothstep(-aa,aa,pb)*(1.-top)*(1.-mid);
 float band=(1.-smoothstep(1.405,1.42,vWp.y+(ch.b-.5)*.02))*step(.5,an.x+an.z)*step(vWp.x,.16);
 vec3 pc=texture2D(t_pc,uv).rgb,tint=mix(vec3(1.02,.985,.86),vec3(.40,.56,.53),band);tint=mix(tint,tint*vec3(.80,.90,.92),smoothstep(.35,.85,c2.b)*.5);
 vec3 paint=pc*tint*vColor.r,old=pc*mix(vec3(.60,.78,.82),vec3(.72,.66,.46),band)*.86,conc=texture2D(t_cc,uv).rgb*vColor.r,brick=texture2D(t_bc,uv).rgb;
 float edge=top*(1.-smoothstep(.0,.085,p)),under=smoothstep(-.10,0.,p)*(1.-top);paint*=1.+.22*edge;conc*=1.-.50*under;old*=1.-.35*under;brick*=1.-.62*smoothstep(.16,0.,pb);
 vec3 C=mix(mix(mix(conc,brick,br),old,mid),paint,top);
 float st=mk.g*(.45+.75*ch.b);C*=mix(vec3(1.),vec3(.40,.335,.24),clamp(st,0.,1.)*.88);C*=mix(vec3(1.),vec3(.66,.60,.49),smoothstep(.42,.95,c2.b)*.55);C*=1.-.34*mk.b;
 float ms=smoothstep(.62,.92,mk.b*.62+ch.a*.62-.10*br);C=mix(C,vec3(.034,.044,.018)*(.55+1.1*ch.b),ms*.86);if(flat_&&Ng.y>0.){float g2=smoothstep(.35,.8,c2.b*.6+ch.a*.5);C=mix(C,vec3(.052,.050,.030),g2*.75);}
 #ifdef USE_AOMAP
 C*=mix(1.,texture2D(aoMap,vAoMapUv).r,.62);
 #endif
 diffuseColor.rgb=C;float eR=mix(.93,.80,top)-.22*st*top;eR=mix(eR,.97,ms);
${Q.weak?'':` vec3 n3=mix(mix(nm(texture2D(t_cn,uv)),nm(texture2D(t_bn,uv)),br),nm(texture2D(t_pn,uv)),max(top,mid));n3.xy*=1.15;vec3 eN=normalize(T*n3.x+B*n3.y+Ng*n3.z);
 float fade=1./(1.+dot(fwidth(q),vec2(1.))*70.);eN=relief(eN,(top*.0032+mid*.0016-br*.014+ms*ch.a*.004)*fade);`}`)
      .replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=eR;').replace('#include <normal_fragment_maps>', Q.weak ? '' : 'normal=normalize((viewMatrix*vec4(eN,0.)).xyz);');
  }; return m;
}
function ground(t) {
  const m = Std({ vertexColors: true, aoMap: t.ao, roughness: 1 });
  m.onBeforeCompile = s => {
    world(s); for (const k of ['gc', 'gn', 'mc', 'mn', 'chip', 'gh']) s.uniforms['t_' + k] = { value: t[k] };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWp;varying vec3 vWn;uniform sampler2D t_gc,t_gn,t_mc,t_mn,t_chip,t_gh;${wet}`)
      .replace('#include <map_fragment>', `vec3 Ng=normalize(vWn);vec2 q=vWp.xz,u=q/3.,u2=mat2(.8,.6,-.6,.8)*q*.41;vec4 a=texture2D(t_chip,q*.043),b=texture2D(t_chip,q*.21+.3);
 float h=mix(texture2D(t_gh,u).r,texture2D(t_gh,u2).r,.4),mixk=smoothstep(.35,.65,b.b);vec3 gc=mix(texture2D(t_gc,u).rgb,texture2D(t_gc,u2).rgb,mixk)${Q.weak?'':',gn=mix(nm(texture2D(t_gn,u)),nm(texture2D(t_gn,u2)),mixk)'};
 float gr=smoothstep(.44,.60,a.b*.62+b.a*.38+(vColor.g-.85)*.7-(h-.5)*.22);vec3 C=mix(gc,texture2D(t_mc,q*.5).rgb*1.5,gr);${Q.weak?'vec3 n3=vec3(0,0,1);':'vec3 n3=mix(gn,nm(texture2D(t_mn,q*.5)),gr);'}
 float w=smoothstep(.50,.66,a.r*.55+vColor.b*.75+(1.-vColor.g)*.22-(h-.45)*.30-gr*.22),pd=smoothstep(.72,.90,w);C*=mix(1.,.42,w)*mix(vec3(1.),vec3(.80,.84,.92),smoothstep(.3,.8,b.r)*.5);n3=normalize(mix(n3,vec3(0,0,1),pd*.97));
 #ifdef USE_AOMAP
 C*=mix(1.,texture2D(aoMap,vAoMapUv).r,.6);
 #endif
 diffuseColor.rgb=C;float eR=mix(mix(.95,.62,w),.045,pd);vec3 eN=normalize(vec3(1,0,0)*n3.x+vec3(0,0,-1)*n3.y+Ng*n3.z);`)
      .replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=eR;').replace('#include <normal_fragment_maps>', Q.weak ? '' : 'normal=normalize((viewMatrix*vec4(eN,0.)).xyz);');
  }; return m;
}
export async function glb(url, cb) { const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder); const g = (await again(() => l.loadAsync(url))).scene; const out = []; g.traverse(o => o.isMesh && out.push(o)); g.updateMatrixWorld(true); for (const o of out) cb(o, (o.name || o.parent.name).replace(/_\d+.*$/, '')); return g; }
export async function loadSchool({ lite, renderer }) {
  const T = maker(lite, renderer), P = async n => { const [map, normalMap, roughnessMap] = await Promise.all([T(n + '_c', 1), T(n + '_n'), T(n + '_r')]); return { map, normalMap, roughnessMap }; };
  const [ao, lm, fl, tr, wa, ce, me, gl, pa, de, ni, pk, pn] = await Promise.all([T('models/school/ao', 0, { uv1: 1, clamp: 1, full: 1 }), T('models/school/moon', 1, { uv1: 1, clamp: 1, full: 1 }), P('floor'), P('trim'), P('wall'), P('ceil'), P('metal'), P('glass'), P('paper'), T('debris_c', 1, { clamp: 1 }), T('night_c', 1), T('plank_c', 1), T('plank_n')]);
  const st = (o, k = .5, lmI = 1) => { const m = Std({ vertexColors: true, color: new THREE.Color(2, 2, 2), aoMap: ao, lightMap: lm, lightMapIntensity: .776 * Math.PI * 2.6 * lmI, roughness: 1, ...o }); m.onBeforeCompile = s => occ(s, k); return m; };
  const M = { floor: st({ ...fl, roughness: .92 }), trim: st(tr), wall: st(wa), ceil: st(ce), metal: st({ ...me, metalness: 0 }), board: st({ roughness: .72 }), plank: st({ map: pk, normalMap: pn, roughness: .92 }), paper: st({ ...pa, aoMap: null, lightMap: null, side: THREE.DoubleSide, emissive: 0x20262e, emissiveIntensity: .10 }), debris: st({ map: de, aoMap: null, lightMap: null, alphaTest: .42, side: THREE.DoubleSide, roughness: .85, emissive: 0x20262e, emissiveIntensity: .05 }), decal: st({ map: de, aoMap: null, lightMap: null, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), glass: st({ ...gl, aoMap: null, lightMap: null, transparent: true, opacity: .30, roughness: .55, envMapIntensity: 2.5, side: THREE.DoubleSide, depthWrite: false }), tube: st({ aoMap: null, lightMap: null, roughness: .25 }), wire: st({ aoMap: null, lightMap: null, color: 0x0a0a0a, roughness: .6 }), mirror: st({ aoMap: null, lightMap: null, color: 0x8a9290, metalness: 1, roughness: .12, roughnessMap: gl.roughnessMap }), black: new THREE.MeshBasicMaterial({ color: 0 }), night: new THREE.MeshBasicMaterial({ map: ni, vertexColors: true, color: new THREE.Color(1.5, 1.5, 1.5), fog: false }) };
  const g = await glb('./models/school/school' + (lite ? '-lite' : '') + '.glb', (o, n) => { o.material = M[n] || M.board; o.receiveShadow = !['night', 'black'].includes(n); o.castShadow = ['trim', 'metal', 'board', 'plank', 'wall', 'ceil', 'paper'].includes(n) || (!lite && ['wire', 'debris', 'floor'].includes(n)); if (n === 'decal') o.renderOrder = 1; if (n === 'glass') o.renderOrder = 2; });
  g.userData.M = M; return g;
}
export async function loadExterior({ lite, renderer }) {
  const T = maker(lite, renderer), N = async (o) => Object.fromEntries(await Promise.all(Object.entries(o).map(async ([k, v]) => [k, await v])));
  const t = await N({ pc: T('epaint_c', 1), pn: T('epaint_n'), cc: T('econc_c', 1), cn: T('econc_n'), bc: T('ebrick_c', 1), bn: T('ebrick_n'), chip: T('echip'), mk: T('emask', 0, { clamp: 1 }), mb: T('emaskb', 0, { clamp: 1 }), gc: T('eground_c', 1), gn: T('eground_n'), gh: T('eground_h'), mc: T('emoss_c', 1), mn: T('emoss_n'), ao: T('models/ext/ao', 0, { uv1: 1, clamp: 1, full: 1 }), leaf: T('eleaf_c', 1, { clamp: 1 }), crack: T('ecrack', 1, { clamp: 1 }), rc: T('erust_c', 1), rn: T('erust_n'), rr: T('erust_r'), kc: T('ebark_c', 1), kn: T('ebark_n'), tc: T('trim_c', 1), tn: T('trim_n'), tr: T('trim_r'), gc2: T('glass_c', 1), gl_n: T('glass_n'), gl_r: T('glass_r'), wc: T('wall_c', 1), wn: T('wall_n'), fc: T('floor_c', 1), ec: T('ceil_c', 1), pp: T('paper_c', 1), pq: T('paper_n'), de: T('debris_c', 1, { clamp: 1 }), kpc: T('plank_c', 1), kpn: T('plank_n') });
  const st = (o, k = .5) => { const m = Std({ vertexColors: true, color: new THREE.Color(2, 2, 2), aoMap: t.ao, roughness: 1, ...o }); m.onBeforeCompile = s => occ(s, k); return m; };
  const leaf = st({ map: t.leaf, color: new THREE.Color(3.4, 3.4, 3.2), aoMap: null, alphaTest: .42, side: THREE.DoubleSide, roughness: .82, alphaToCoverage: true }); leaf.onBeforeCompile = s => { mipA(s); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;'); };
  const M = { ewall: extWall(t), ground: ground(t), erust: st({ map: t.rc, normalMap: t.rn, roughnessMap: t.rr }), trim: st({ map: t.tc, normalMap: t.tn, roughnessMap: t.tr }), ebrickb: st({ map: t.bc, normalMap: t.bn, aoMap: null, roughness: .92 }), bark: st({ map: t.kc, normalMap: t.kn, aoMap: null, roughness: .95 }), leaf, glass: st({ map: t.gc2, normalMap: t.gl_n, roughnessMap: t.gl_r, normalScale: new THREE.Vector2(.25, .25), aoMap: null, transparent: true, opacity: .52, roughness: .42, metalness: 0, envMapIntensity: 5, side: THREE.DoubleSide, depthWrite: false }), board: st({ roughness: .8 }), plank: st({ map: t.kpc, normalMap: t.kpn, roughness: .92 }), cloth: st({ map: t.cc, color: new THREE.Color(3.2, 3.2, 3.2), aoMap: null, roughness: .95, side: THREE.DoubleSide }), paper: st({ map: t.pp, normalMap: t.pq, aoMap: null, side: THREE.DoubleSide, roughness: .9 }), debris: st({ map: t.de, aoMap: null, alphaTest: .42, side: THREE.DoubleSide, roughness: .85 }), decal: st({ map: t.de, aoMap: null, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), crack: st({ map: t.crack, aoMap: null, color: 0xffffff, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), floor: st({ map: t.fc, aoMap: null, roughness: .8 }), ceil: st({ map: t.ec }), wall: st({ map: t.wc, normalMap: t.wn, roughness: .85 }), wire: st({ aoMap: null, color: 0x0a0a0a, roughness: .6 }), black: new THREE.MeshBasicMaterial({ color: 0 }) };
  const cast = ['ewall', 'trim', 'erust', 'board', 'plank', 'bark', 'cloth', 'leaf', 'ebrickb', 'wire', 'wall'];
  const g = await glb('./models/ext/ext' + (lite ? '-lite' : '') + '.glb', (o, n) => { o.material = M[n] || M.board; o.receiveShadow = n !== 'black'; o.castShadow = cast.includes(n); o.userData.kind = n; if (n === 'decal' || n === 'crack') o.renderOrder = 1; if (n === 'glass') o.renderOrder = 2; });
  g.userData.M = M; return g;
}
export async function sky({ lite, renderer }, L) {      // 달이 빛 방향과 맞도록 돌린다
  const t = await maker(lite, renderer)('esky', 1, { clamp: 1, full: !lite }); t.wrapS = THREE.RepeatWrapping; const m = new THREE.Mesh(new THREE.SphereGeometry(140, 64, 40, 0, Math.PI * 2, 0, Math.PI * 100 / 180), new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(2.3, 2.3, 2.3), side: THREE.BackSide, fog: false, depthWrite: false })); const ph = 318 / 360 * Math.PI * 2, a0 = Math.atan2(Math.sin(ph), -Math.cos(ph)), a1 = Math.atan2(L.z, L.x); m.rotation.y = a0 - a1; m.renderOrder = -10; m.frustumCulled = false; return m;
}
