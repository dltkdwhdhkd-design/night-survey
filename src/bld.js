// 폐교 건물 : 방마다 나눈 모형, 구운 달빛, 방 전등(벽 너머로 새지 않는 빛)
import * as THREE from 'three';
import { maker, occ, glb, Std, Q } from './env.js';
const V4 = () => new THREE.Vector4(), N = 5;
export const RL = { a: { value: Array.from({ length: N }, V4) }, b: { value: Array.from({ length: N }, V4) }, l: { value: Array.from({ length: N }, V4) }, moon: { value: 1 } };
const FN = () => { const N = Q.weak ? 3 : 5; return `uniform vec4 rlA[${N}],rlB[${N}],rlL[${N}];varying vec3 vRw;
vec3 roomLight(vec3 p,vec3 n){vec3 s=vec3(0.);for(int i=0;i<${N};i++){float I=rlL[i].w;if(I<=0.)continue;vec3 lo=rlA[i].xyz,hi=rlB[i].xyz;if(p.y<lo.y-.12||p.y>hi.y+.12)continue;vec2 o=max(max(lo.xz-p.xz,p.xz-hi.xz),0.);float d=length(o),k=1.;if(d>.012){if(rlA[i].w<.5&&p.x>lo.x-.01)continue;k=(rlA[i].w<.5?.34:.16)*exp(-d*.8);}
 vec3 L=vec3(rlL[i].x,hi.y-.12,clamp(p.z,rlL[i].y,rlL[i].z))-p;float r=dot(L,L);s+=vec3(1.,.95,.80)*I*k*(max(dot(n,L)/sqrt(r),0.)*.86+(d>.012?0.:.14))/(1.+r*.24);}return s;}`; };
export function lit(m, k = 0, glow = 0) {
  if (m.userData.rl) return m; m.userData.rl = 1; const old = m.onBeforeCompile; m.onBeforeCompile = (s, r) => {
    old?.call(m, s, r); if (k) occ(s, k); Object.assign(s.uniforms, { rlA: RL.a, rlB: RL.b, rlL: RL.l });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRw;').replace('#include <project_vertex>', '#include <project_vertex>\nvRw=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FN()).replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 {vec3 rn=inverseTransformDirection(normal,viewMatrix);vec3 e=roomLight(vRw,rn);
 #ifdef USE_AOMAP
 e*=texture2D(aoMap,vAoMapUv).r;
 #endif
 reflectedLight.directDiffuse+=e*BRDF_Lambert(material.diffuseColor);${glow ? 'totalEmissiveRadiance+=vec3(1.,.97,.86)*max(e.r*0.,0.)+vec3(1.,.97,.86)*glowAt(vRw)*' + glow.toFixed(1) + ';' : ''}}`);
    if (glow) s.fragmentShader = s.fragmentShader.replace('void main() {', `float glowAt(vec3 p){float g=0.;for(int i=0;i<${Q.weak ? 3 : 5};i++){vec3 lo=rlA[i].xyz,hi=rlB[i].xyz;if(rlL[i].w>0.&&all(greaterThan(p,lo-.05))&&all(lessThan(p,hi+.05)))g=max(g,rlL[i].w/9.);}return g;}\nvoid main() {`);
  }; m.customProgramCacheKey = () => 'rl' + k + '_' + glow + (old ? String(old).length : 0); return m;
}
export async function loadBuilding({ lite, renderer }) {
  const T = maker(lite, renderer), P = async n => { const [map, normalMap, roughnessMap] = await Promise.all([T(n + '_c', 1), T(n + '_n'), T(n + '_r')]); return { map, normalMap, roughnessMap }; }, big = { uv1: 1, clamp: 1, full: 1 };
  const [map, ao1, ao2, lm1, lm2, fl, tr, wa, ce, me, gl, pa, ti, de, ni, pk, pn, sg, cc, cn] = await Promise.all([fetch('./models/bld/map.json').then(r => r.json()), T('models/bld/ao1', 0, big), T('models/bld/ao2', 0, big), T('models/bld/moon1', 1, big), T('models/bld/moon2', 1, big), P('floor'), P('trim'), P('wall'), P('ceil'), P('metal'), P('glass'), P('paper'), P('tile'), T('debris_c', 1, { clamp: 1 }), T('night_c', 1), T('plank_c', 1), T('plank_n'), T('sign_c', 1, { clamp: 1 }), T('models/ghost1/cloth_c', 1), T('models/ghost1/cloth_n')]);
  const mk = (ao, lm) => {
    const st = (o, k = .5) => lit(Std({ vertexColors: true, color: new THREE.Color(2, 2, 2), aoMap: ao, lightMap: lm, lightMapIntensity: .776 * Math.PI * 2.6, roughness: 1, ...o }), k), no = { aoMap: null, lightMap: null }, em = { emissive: 0x20262e, emissiveIntensity: .08 };
    return { floor: st({ ...fl, roughness: .92 }), tile: st({ ...ti }), trim: st(tr), wall: st(wa), ceil: st(ce), metal: st({ ...me }), board: st({ roughness: .72 }), plank: st({ map: pk, normalMap: pn, roughness: .92 }), cloth: st({ map: cc, normalMap: cn, side: THREE.DoubleSide, roughness: .95 }), sign: st({ ...no, map: sg, roughness: .85, ...em }), paper: st({ ...pa, ...no, side: THREE.DoubleSide, ...em }), debris: st({ map: de, ...no, alphaTest: .42, side: THREE.DoubleSide, roughness: .85, ...em }), decal: st({ map: de, ...no, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), glass: st({ ...gl, ...no, transparent: true, opacity: .30, roughness: .55, envMapIntensity: 2.5, side: THREE.DoubleSide, depthWrite: false }), wire: st({ ...no, color: 0x0a0a0a, roughness: .6 }), mirror: st({ ...no, color: 0x8a9290, metalness: 1, roughness: .12, roughnessMap: gl.roughnessMap }), tube: lit(Std({ vertexColors: true, color: new THREE.Color(2, 2, 2), roughness: .25 }), 0, 5), black: new THREE.MeshBasicMaterial({ color: 0 }), night: new THREE.MeshBasicMaterial({ map: ni, vertexColors: true, color: new THREE.Color(1.5, 1.5, 1.5), fog: false }) };
  };
  const M = [mk(ao1, lm1), mk(ao2, lm2)], chunk = {}, cast = ['trim', 'metal', 'board', 'plank', 'wall', 'ceil', 'cloth', 'tile', ...(lite ? [] : ['paper', 'wire', 'debris'])];
  const g = await glb('./models/bld/bld' + (lite ? '-lite' : '') + '.glb', o => { const [n, k] = (o.name || o.parent.name).split('__'), key = k.replace(/_$/, ''), f = +(key.match(/_(\d)$/)?.[1] || key[1]) - 1; o.material = M[f][n] || M[f].board; o.receiveShadow = !['night', 'black'].includes(n); o.castShadow = cast.includes(n); o.renderOrder = n === 'decal' ? 1 : n === 'glass' ? 2 : 0; o.userData.k = n; (chunk[key] ||= []).push(o); });
  const box = {}, sp = new THREE.Sphere(), B = {}; for (const k in chunk) { const b = new THREE.Box3(); for (const o of chunk[k]) b.expandByObject(o); B[k] = b; }
  const near = (b, p) => Math.hypot(Math.max(b.min.x - p.x, 0, p.x - b.max.x), Math.max(b.min.z - p.z, 0, p.z - b.max.z));
  // 지금 자리에서 보일 수 있는 덩어리만 남긴다
  function cull(p, room, far = Q.weak ? 13 : lite ? 17 : 24) {
    const f = p.y > map.FL / 2 ? 1 : 0, st = room?.st, inC = !room || room.id[0] === 'c' && /^c\d$/.test(room.id);
    for (const k in chunk) {
      const kf = +(k.match(/_(\d)$/)?.[1] || k[1]) - 1, d = near(B[k], p); let v;
      if (/^n\d/.test(k)) v = kf === f; else if (/^c\d\d/.test(k)) v = (kf === f || st) && d < (kf === f && (inC || room?.id === 'hall') ? 99 : far); else { const id = k.slice(0, -2), r = map.rooms.find(r => r.id === id && r.f === kf); v = id === room?.id || (kf === f && inC && d < far * .7) || (r?.st && (id === room?.id || inC && d < far * .7)) || (kf === f && st && near(B[k], p) < .4 && false); }
      for (const o of chunk[k]) o.visible = v;
    }
  }
  return { g, map, chunk, cull, M };
}
