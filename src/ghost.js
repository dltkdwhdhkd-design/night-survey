// 귀신 형체 : 모델 불러오기, 동작, 머리카락·옷자락 물리
import { again, flat } from './retry.js';
import { ktxOf, Q as QL } from './env.js';
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const noise = (t, s = 0) => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return lerp(hash(i + s * 57), hash(i + 1 + s * 57), u) * 2 - 1; };
const eul = (x, y, z, o = 'YXZ') => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, o));

export async function loadGhost(base, { lite = false, renderer } = {}) {
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  const an = renderer ? Math.min(8, renderer.capabilities.getMaxAnisotropy()) : 4;
  const tex = (f, srgb, rep) => ktxOf(renderer).loadAsync(base + (lite ? 'lite/' : '') + f.replace('.webp', '.ktx2')).catch(() => again(() => new THREE.TextureLoader().loadAsync(base + f))).catch(() => flat(f.replace('.webp', ''))).then(t => { t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; t.anisotropy = an; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; });
  const [g, rig, han, nac, hc, hn, hr, lc, ln, lr, bc, bn, br, cc, cn, fc, hac, ec, tc, flc] = await Promise.all([
    again(() => loader.loadAsync(base + (lite ? 'ghost1-lite.glb' : 'ghost1.glb'))), fetch(base + 'ghost1.json').then(r => r.json()), tex('hair_n.webp'), tex('nail_c.webp', 1),
    tex('head_c.webp', 1, [1, 1]), tex('head_n.webp', 0, [1, 1]), tex('head_r.webp', 0, [1, 1]), tex('limbs_c.webp', 1), tex('limbs_n.webp'), tex('limbs_r.webp'), tex('torso_c.webp', 1), tex('torso_n.webp'), tex('torso_r.webp'),
    tex('cloth_c.webp', 1, [5, 5]), tex('cloth_n.webp', 0, [5, 5]), tex('fringe_c.webp', 1, [1, 1]), tex('hair_c.webp', 1), tex('eye_c.webp', 1), tex('teeth_c.webp', 1), tex('flesh_c.webp', 1, [2, 2])]);
  const Phys = o => { if (!QL.weak) return new THREE.MeshPhysicalMaterial(o); o = { ...o }; for (const k of ['clearcoat', 'clearcoatRoughness', 'specularIntensity', 'specularColor', 'anisotropy', 'anisotropyRotation']) delete o[k]; return new THREE.MeshStandardMaterial(o); };
  const P = o => Phys({ vertexColors: true, color: 0xffffff, ...o }), skin = (c, n, r, s) => P({ map: c, normalMap: n, roughnessMap: r, normalScale: new THREE.Vector2(s, s), roughness: 1, metalness: 0, clearcoat: .22, clearcoatRoughness: .42 });
  // 머릿결 : 빛이 가닥을 가로질러 길게 번지고, 멀어져도 가는 올이 사라지지 않게 한다
  const hair = Phys({ map: hac, normalMap: han, normalScale: new THREE.Vector2(.9, .9), vertexColors: true, roughness: .36, metalness: 0, specularIntensity: .34, specularColor: new THREE.Color(.80, .84, .92), anisotropy: .5, anisotropyRotation: 0, alphaTest: .40, side: THREE.DoubleSide, alphaToCoverage: true });
  hair.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
    { vec2 tx = vMapUv * vec2(textureSize(map, 0)); vec2 ax = dFdx(tx), ay = dFdy(tx); float lod = max(0., .5 * log2(max(dot(ax, ax), dot(ay, ay)))); diffuseColor.a = min(1., diffuseColor.a * (1. + lod * .30)); }`); };
  const M = {
    skin_head: skin(hc, hn, hr, .85), skin_limb: skin(lc, ln, lr, 1.0), skin_body: skin(bc, bn, br, 1.0),
    flesh: P({ map: flc, roughness: .28, clearcoat: .6, clearcoatRoughness: .2, side: THREE.DoubleSide }), teeth: P({ map: tc, roughness: .3, clearcoat: .5, clearcoatRoughness: .2 }),
    eye: P({ map: ec, roughness: .12, clearcoat: 1, clearcoatRoughness: .04, emissive: 0xffffff, emissiveMap: ec, emissiveIntensity: .015 }), nail: P({ map: nac, roughness: .42, side: THREE.DoubleSide }),
    wet: P({ color: 0x6a4a45, vertexColors: false, roughness: .10, clearcoat: 1, clearcoatRoughness: .05, specularIntensity: 1 }), lash: new THREE.MeshBasicMaterial({ color: 0x030202, side: THREE.DoubleSide }),
    cloth: new THREE.MeshStandardMaterial({ map: cc, normalMap: cn, normalScale: new THREE.Vector2(.9, .9), vertexColors: true, roughness: .93, side: THREE.DoubleSide }),
    fringe: new THREE.MeshStandardMaterial({ map: fc, vertexColors: true, roughness: .95, side: THREE.DoubleSide, alphaTest: .35, alphaToCoverage: !lite }), hairA: hair, hairB: hair };
  for (const k in M) if (!['nail', 'wet', 'lash'].includes(k)) { if (k === 'cloth' || k === 'fringe') M[k].color.setRGB(.47, .49, .53); else M[k].color.setScalar(k.startsWith('skin') ? 1.0 : k.startsWith('hair') ? .55 : 1.3); }
  if (lite) g.scene.traverse(o => { if (o.name === 'hairB') o.visible = false; });
  // 형체마다 다른 얼굴 : 눈구멍, 턱 길이, 검은 눈물, 찢어진 입가, 핏줄, 어둠 속에서 떠오르는 정도
  const U = { uE: { value: new THREE.Vector4(.033, 1.6, .15, 0) }, uA: { value: new THREE.Vector4() }, uB: { value: new THREE.Vector4() }, uC: { value: new THREE.Vector4() }, uW: { value: 0 } };
  const VS = `uniform vec4 uE,uA,uB,uC;varying vec3 vFr;`, VB = `vFr=position;{vec3 q=position;float ax=abs(q.x);vec2 e=vec2((ax-uE.x)/.021,(q.y-uE.y)/.016);float fr=smoothstep(uE.z-.05,uE.z-.015,q.z);
 transformed.z-=uA.x*.016*exp(-dot(e,e)*.8)*fr;                                   // 눈구멍을 안으로
 float dn=smoothstep(uE.y-.055,uE.y-.112,q.y)*smoothstep(uE.y-.17,uE.y-.118,q.y)*smoothstep(uE.z-.10,uE.z-.03,q.z);transformed.y-=uA.y*.034*dn;transformed.x*=1.-uA.y*.16*dn;   // 턱을 늘인다
 float ck=exp(-pow((ax-.050)/.018,2.)-pow((q.y-(uE.y-.062))/.026,2.))*fr;transformed.z-=uA.z*.013*ck;transformed.x-=sign(q.x)*uA.z*.007*ck;   // 볼을 꺼뜨린다
 }`;
  const FS = `uniform vec4 uE,uA,uB,uC;varying vec3 vFr;float fh(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float fn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(fh(i),fh(i+vec2(1,0)),f.x),mix(fh(i+vec2(0,1)),fh(i+1.),f.x),f.y);}`, FB = `{vec3 q=vFr;float ax=abs(q.x),fr=smoothstep(uE.z-.06,uE.z-.02,q.z);vec2 e=vec2((ax-uE.x)/.027,(q.y-uE.y+.002)/.021);float n=fn(q.xy*420.),n2=fn(q.xy*130.+7.),d=length(e)+(n2-.5)*.5;
 float so=(1.-smoothstep(.55,1.55,d))*fr;diffuseColor.rgb*=mix(vec3(1.),vec3(.012,.008,.010),so*uB.x);
 float tw=.0036+.0030*fn(vec2(q.y*90.,1.)),wx=(fn(vec2(q.y*70.,sign(q.x)*3.))-.5)*.006,len=smoothstep(uE.y-.022-.115*uB.y,uE.y-.030-.05*uB.y,q.y)*(1.-smoothstep(uE.y-.012,uE.y,q.y)),t1=1.-smoothstep(tw*.5,tw*1.5,abs(ax-uE.x-.003+wx)),t2=(1.-smoothstep(.0012,.0034,abs(ax-uE.x+.0095-wx*.7)))*smoothstep(uE.y-.085,uE.y-.05,q.y);diffuseColor.rgb*=mix(vec3(1.),vec3(.015,.010,.012),clamp(max(t1,t2)*len*fr*step(.01,uB.y),0.,1.)*.96);
 float mx=smoothstep(.022,.030,ax)*(1.-smoothstep(.030+.032*uB.z,.036+.034*uB.z,ax)),my=uE.y-.0725+max(ax-.024,0.)*.62+(n-.5)*.0014,cut=(1.-smoothstep(.0010,.0030+.0016*(1.-(ax-.024)/.04),abs(q.y-my)))*mx,sh=(1.-smoothstep(.002,.011,abs(q.y-my)))*mx;diffuseColor.rgb*=mix(1.,.45,sh*fr*uB.z);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.006,.003,.004),cut*fr*step(.01,uB.z));
 float v=abs(fn(q.xy*55.+vec2(q.z*30.,0.))-.5)+abs(fn(q.xy*120.-3.)-.5)*.45,ve=(1.-smoothstep(.012,.050,v))*smoothstep(.028,.050,ax+max(0.,q.y-uE.y-.03)*.6);diffuseColor.rgb*=mix(vec3(1.),vec3(.30,.26,.40),ve*uB.w*fr);
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33)))*vec3(1.02,1.03,1.08),uC.y);diffuseColor.rgb*=mix(1.,.55+.75*smoothstep(uE.y-.16,uE.y-.02,q.y)*fr,uC.z);vGl=diffuseColor.rgb*uC.x*fr;}`;
  { const m = M.skin_head, old = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { old?.call(m, s, r); Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VS).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + VB); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FS).replace('void main() {', 'vec3 vGl;\nvoid main() {').replace('#include <color_fragment>', '#include <color_fragment>\n' + FB).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vGl;'); }; }
  for (const k of ['lash', 'wet']) { const m = M[k]; m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VS).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + VB); }; }
  { const m = M.eye; m.onBeforeCompile = s => { s.uniforms.uW = U.uW; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uW;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.64,.66)*(.85+.15*diffuseColor.r),uW);'); }; }
  const G = new Ghost(g.scene, rig, M); G.U = U; { const L = G.rp('eye.L'), R = G.rp('eye.R'); U.uE.value.set(Math.abs(L.x - R.x) / 2, (L.y + R.y) / 2, (L.z + R.z) / 2, 0); } return G;
}

export class Ghost {
  constructor(scene, rig, M) {
    this.root = new THREE.Group(); this.root.add(scene); this.meshes = {}; this.B = {}; this.rest = {}; this.materials = M;
    scene.traverse(o => { if (o.isSkinnedMesh) { this.meshes[o.name] = o; o.material = M[o.name] || o.material; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } if (o.isBone) { this.B[o.name] = this.B[THREE.PropertyBinding.sanitizeNodeName(o.name)] = o; } });
    // GLTFLoader 는 이름의 점을 지운다 → 원래 이름으로도 찾게 한다
    this.b = n => this.B[n] || this.B[n.replace(/\./g, '')];
    scene.updateMatrixWorld(true); const m = V();
    this.bones = [...new Set(Object.values(this.B))]; for (const b of this.bones) { b.userData.rp = b.getWorldPosition(V()); b.userData.o = b.position.clone(); }
    this.rp = n => this.b(n).userData.rp;
    this.mode = 'idle'; this.t = 0; this.mt = 0; this.phase = 0; this.speed = 0; this.w = { idle: 1, stare: 0, walk: 0, chase: 0, scream: 0 }; this.look = V(0, 1.6, 5); this.wind = V(); this.neckKick = V(); this.neckAng = V(); this.nextCrack = 2; this.lookAmt = 0; this.eyeQ = Q();
    this.morph = { scream: 0, grin: 0, shut: 0 }; this.jaw = 0; this._chains(rig); this.stutter = 0; this.sim = true;
  }
  get boneCount() { return this.bones.length; }
  // 얼굴 넷 : 0 검은 눈물, 1 늘어진 턱과 흰 눈, 2 검은 눈의 웃는 아이, 3 눈이 감겨 꺼진 얼굴
  setFace(i) {
    const f = this.fc = [{ A: [.55, .10, .55], B: [.94, 1, 0, .25], C: [.055, .35, .5], w: 0, eye: [1, 1, 1], em: .10, es: .94, jaw: .05, grin: .25, shut: 0 }, { A: [.8, 1, 1], B: [.92, .35, 0, .55], C: [.050, .7, .6], w: 1, eye: [1, 1, 1], em: .16, es: 1, jaw: .42, grin: 0, shut: 0 }, { A: [0, 0, 0], B: [.45, 0, 1, .35], C: [.075, .6, .3], w: 0, eye: [.006, .006, .008], em: 0, es: 1.26, jaw: .02, grin: 1, shut: 0 }, { A: [1, .35, .9], B: [1, .55, .55, 1], C: [.060, .3, .5], w: 0, eye: [.02, .02, .02], em: 0, es: .7, jaw: .16, grin: 0, shut: 1 }][i || 0]; const U = this.U; U.uA.value.set(...f.A, 0); U.uB.value.set(...f.B); U.uC.value.set(...f.C, 0); U.uW.value = f.w; const e = this.materials.eye; e.color.setRGB(f.eye[0] * 1.3, f.eye[1] * 1.3, f.eye[2] * 1.3); e.emissiveIntensity = f.em; for (const s of ['eye.L', 'eye.R']) this.b(s).scale.setScalar(f.es);
  }
  setMode(m) { if (m === this.mode) return; this.mode = m; this.mt = 0; }
  _chains(rig) {
    const cp = n => this.b(n); this.chains = rig.chains.map(c => {
      const bones = c.bones.map(cp), par = cp(c.parent), n = bones.length; const pts = bones.map(b => b.getWorldPosition(V())); pts.push(pts[n - 1].clone().add(V(...c.tip)));
      const seg = []; for (let i = 0; i < n; i++) seg.push(pts[i + 1].clone().sub(pts[i]));
      const rel = pts.map(p => par.worldToLocal(p.clone())); const m = pts[Math.min(3, n)], out = V(c.kind === 'skirt' ? m.x : 0, 0, c.kind === 'skirt' ? m.z - .02 : 1).normalize(); return { out, kind: c.kind, front: c.kind === 'hair' && rel[Math.min(4, rel.length - 1)].z > .10, side: rel[Math.min(4, rel.length - 1)].x < -.004 ? -1 : 1, bones, par, n: n + 0, p: pts.map(p => p.clone()), q: pts.map(p => p.clone()), seg, len: seg.map(s => Math.max(1e-4, s.length())), dir: seg.map(s => s.clone().normalize()), rel, h: hash(bones[0].id) };
    });
    { const hd = this.b('head'), e = V(); let n = 0; for (const k of ['eye.L', 'eye.R']) if (this.bones?.[k] || this.b(k)) { e.add(hd.worldToLocal(this.b(k).getWorldPosition(V()))); n++; } this.eyeL = n ? e.multiplyScalar(1 / n) : V(0, .03, .08); }
    this.skirt = this.chains.filter(c => c.kind === 'skirt'); const s = this.skirt; this.ring = s.map((c, i) => c.p.map((p, k) => p.distanceTo(s[(i + 1) % s.length].p[k])));
    // 충돌체 : [뼈A, 뼈B, 반지름A, 반지름B]
    this.caps = [['head', 'head', .098, .098, V(0, .045, .008)], ['neck01', 'head', .060, .060], ['spine01', 'spine03', .125, .135], ['spine03', 'root', .135, .13], ['upperarm01.L', 'shoulder01.L', .062, .085], ['upperarm01.R', 'shoulder01.R', .062, .085], ['upperleg01.L', 'lowerleg01.L', .098, .066], ['lowerleg01.L', 'foot.L', .066, .050], ['upperleg01.R', 'lowerleg01.R', .098, .066], ['lowerleg01.R', 'foot.R', .066, .050], ['upperarm01.L', 'lowerarm01.L', .058, .045], ['upperarm01.R', 'lowerarm01.R', .058, .045]].map(c => ({ a: cp(c[0]), b: cp(c[1]), ra: c[2], rb: c[3], off: c[4], A: V(), B: V() }));
  }
  update(dt, ctx = {}) {
    dt = Math.min(dt, .05); this.t += dt; this.mt += dt; const t = this.t, W = this.w;
    for (const k in W) { const tg = k === this.mode ? 1 : 0, sp = this.mode === 'scream' || this.mode === 'chase' ? 7 : 3.2; W[k] += (tg - W[k]) * (1 - Math.exp(-sp * dt)); }
    const S = W.idle + W.stare + W.walk + W.chase + W.scream || 1; for (const k in W) W[k] /= S; if (ctx.look) this.look.lerp(ctx.look, 1 - Math.exp(-9 * dt));
    // 쫓아올 때는 동작이 뚝뚝 끊겨 보이게 한다
    this.stutter -= dt; const jerk = W.chase > .5 || W.walk > .5; if (!jerk || this.stutter <= 0) { this.stutter = W.chase > .5 ? .032 + .05 * hash(Math.floor(t * 9)) : .05 * hash(Math.floor(t * 5)); this.pt = t; this.pp = this.phase; }
    const cad = W.walk * .62 + W.chase * 2.35, ps = Math.floor(this.phase * 2); this.phase += cad * dt; if (cad > .2 && Math.floor(this.phase * 2) !== ps) this.onStep?.(W.chase > .5); this.speed = W.walk * .55 + W.chase * 3.0;
    this._pose(jerk ? this.pt : t, jerk ? this.pp : this.phase, dt); this.root.updateMatrixWorld(true);
    if (this.sim) { const n = dt > .022 ? 2 : 1; for (let i = 0; i < n; i++) this._sim(dt / n, i, n); this._fit(); }
  }
  // 모델 축 기준 절대 회전으로 팔다리를 놓는다
  _aim(name, dir, parentQ, roll = 0) { const b = this.b(name), a = b.userData; if (!a.d) a.d = null; return b; }
  _pose(t, ph, dt) {
    const W = this.w, b = this.b, id = W.idle, st = W.stare, wk = W.walk, ch = W.chase, sc = W.scream, tau = Math.PI * 2, s1 = Math.sin(ph * tau), c1 = Math.cos(ph * tau);
    // 목이 갑자기 꺾이는 움직임
    this.nextCrack -= dt; if (this.nextCrack < 0) { this.nextCrack = (ch > .5 ? .18 : wk > .5 ? .7 : 1.6) + Math.random() * (ch > .5 ? .35 : 2.8); const a = ch > .5 ? .30 : .34; this.onCrack?.(ch > .5); this.neckKick.set((Math.random() - .5) * a * .7, (Math.random() - .5) * a, (Math.random() - .5) * a * 1.7); }
    this.neckAng.lerp(this.neckKick, 1 - Math.exp(-(26) * dt));
    const br = Math.sin(t * 1.7) * .5 + Math.sin(t * .63) * .5, tr = noise(t * 17, 1) * .006 + noise(t * 31, 2) * .004;
    // 골반
    const root = b('root'), o = root.userData.o, drop = id * .035 + st * .02 + wk * .06 + ch * .15 + sc * .09, hip = V(0, 0, 0);
    hip.x = wk * .045 * s1 + ch * .03 * s1 + id * .012 * Math.sin(t * .5); hip.y = -drop + wk * .022 * Math.cos(ph * tau * 2) + ch * .045 * Math.cos(ph * tau * 2); hip.z = id * .005 * br;
    const pel = eul(wk * .10 + ch * .32 + sc * .10 + id * .05, wk * .16 * s1 + ch * .24 * s1, wk * (.09 * c1 - .05) + ch * .07 * c1 + id * .035); root.position.copy(o).add(hip); root.quaternion.copy(pel);
    // 등뼈 : 구부정하게, 한쪽으로 틀어지게
    const bend = id * .34 + st * .16 + wk * .42 + ch * .55 + sc * (.42 + .10 * Math.sin(t * 40) * ss(.15, .4, this.mt)), side = id * .13 + st * .05 + wk * (.16 + .13 * s1) + ch * .16 * Math.sin(ph * tau + .7), tw = -wk * .24 * s1 - ch * .42 * s1 + id * .08; const spq = pel.clone();
    for (const [n, k] of [['spine05', .12], ['spine04', .20], ['spine03', .24], ['spine02', .24], ['spine01', .20]]) { const q = eul(bend * k + br * .008 + tr, tw * k, side * k); b(n).quaternion.copy(q); spq.multiply(q); }
    // 목과 머리
    const face = this.look.clone(); this.root.worldToLocal(face); const hp = this._hp || (this._hp = V()); this.root.worldToLocal(b('head').getWorldPosition(hp)); hp.y += .05; const yaw = clamp(Math.atan2(face.x - hp.x, face.z - hp.z), -1.25, 1.25), pit = clamp(-Math.atan2(face.y - hp.y, Math.hypot(face.x - hp.x, face.z - hp.z)), -.75, .75);
    const la = clamp(st + sc + ch + wk * .55, 0, 1); this.lookAmt += (la - this.lookAmt) * (1 - Math.exp(-(sc > .5 || ch > .5 ? 9 : 1.6) * dt)); const L = this.lookAmt, k = this.neckAng;
    const down = eul(.62 + .05 * br, .12, .40), up = eul(pit, yaw, .30 * st + .42 * wk + .16 * ch + .10 * sc), headQ = down.clone().slerp(up, L); headQ.multiply(eul(k.x, k.y, k.z)); if (sc > .05) headQ.multiply(eul(noise(t * 38, 5) * .10 * sc, noise(t * 44, 6) * .16 * sc, noise(t * 41, 7) * .12 * sc)); headQ.multiply(eul(tr * 1.5, tr, tr));
    const rel = spq.clone().invert().multiply(headQ), I = Q(); let acc = Q(); for (const [n, f] of [['neck01', .20], ['neck02', .25], ['neck03', .25]]) { const q = I.clone().slerp(rel, f); b(n).quaternion.copy(q); acc.multiply(q); } b('head').quaternion.copy(acc.invert().multiply(rel));
    // 눈동자 : 늘 보는 사람을 향한다
    const ey = clamp((yaw - 0) * (1 - L) * .5, -.45, .45), ex = clamp(-.45 * (1 - L), -.5, .5); this.eyeQ.slerp(eul(ex + noise(t * 3, 9) * .03, ey + (Math.floor(t * 1.3) % 5 === 0 ? .10 : 0), 0), .35); for (const s of ['eye.L', 'eye.R']) b(s).quaternion.copy(this.eyeQ);
    // 턱과 표정
    const op = sc * ss(.02, .30, this.mt); const jt = op * .98 + ch * (.34 + .12 * noise(t * 9, 3)) + wk * .10 + st * .05 + id * .035 + (this.fc?.jaw || 0) * (1 - op) + Math.max(0, noise(t * 21, 4)) * .03; this.jaw += (jt - this.jaw) * (1 - Math.exp(-22 * dt)); b('jaw').quaternion.setFromAxisAngle(X, this.jaw); const m = this.morph; m.scream = op * 1.0 + ch * .5; const F = this.fc || { grin: 0, shut: 0 }; m.grin = Math.max(st * ss(1.2, 4.5, this.mt) * .58, F.grin * (1 - op * .7)); m.shut = Math.max(id * .10, F.shut); if (sc > .05) b('tongue01') && b('tongue01').quaternion.setFromAxisAngle(X, -.25 * op);
    for (const n of ['skin_head', 'flesh', 'wet', 'lash']) { const me = this.meshes[n]; if (me && me.morphTargetInfluences) { me.morphTargetInfluences[0] = m.scream; me.morphTargetInfluences[1] = m.grin; me.morphTargetInfluences[2] = m.shut; } }
    // 팔
    for (const [s, sg] of [['L', 1], ['R', -1]]) {
      const ua = b('upperarm01.' + s), rA = this.rp('upperarm01.' + s), rE = this.rp('lowerarm01.' + s), rW = this.rp('wrist.' + s), up = rE.clone().sub(rA).normalize(), lo = rW.clone().sub(rE).normalize(), sw = sg * s1;
      const hang = V(sg * .16, -1, .10 + .05 * Math.sin(t * .7 + sg)).normalize(), reach = V(sg * (.34 - .10 * sw), -.16 + .20 * noise(t * 2.2, 10 + sg), 1).normalize(), wd = V(sg * .22, -1, .16 + .34 * -sw).normalize(), scr = V(sg * .85, -.62, .42).normalize();
      const dU = V().addScaledVector(hang, id + st).addScaledVector(wd, wk).addScaledVector(reach, ch).addScaledVector(scr, sc).normalize();
      const hl = V(sg * .02, -1, .30), rl = V(sg * (-.05 + .12 * sw), .10 + .16 * noise(t * 2.7, 20 + sg), 1), wl = V(sg * -.05, -.85, .55), sl = V(sg * .35, -.25, .9); const dL = V().addScaledVector(hl.normalize(), id + st).addScaledVector(wl.normalize(), wk).addScaledVector(rl.normalize(), ch).addScaledVector(sl.normalize(), sc).normalize();
      const body = this.fr || (this.fr = Q()); // 몸통 방향을 절반만 따른다
      const Tq = I.clone().slerp(spq, ch * .25 + wk * .5 + (id + st) * .35 + sc * .5); dU.applyQuaternion(Tq); dL.applyQuaternion(Tq);
      const qU = Q().setFromUnitVectors(up, dU), qL = Q().setFromUnitVectors(lo, dL); const twist = Q().setFromAxisAngle(dL, sg * (id * -.9 + st * -.9 + wk * -.7 + ch * .25 + sc * .4)); qL.premultiply(twist);
      const shr = eul(0, 0, sg * (ch * .10 + sc * .22 + wk * .05 + .02 * br)); b('clavicle.' + s).quaternion.copy(shr); const pq = spq.clone().multiply(shr).multiply(b('shoulder01.' + s).quaternion);
      ua.quaternion.copy(pq.clone().invert().multiply(qU)); b('lowerarm01.' + s).quaternion.copy(qU.clone().invert().multiply(qL)); const wq = eul((id + st) * .25 + wk * .3 - ch * .55 - sc * .5, 0, sg * (.15 + .1 * noise(t * 1.5, 30 + sg))); b('wrist.' + s).quaternion.copy(wq);
      // 손가락 : 거미 다리처럼 따로 움직인다
      const hAx = this.rp('finger5-1.' + s).clone().sub(this.rp('finger2-1.' + s)).normalize().multiplyScalar(-sg);
      for (let f = 2; f <= 5; f++) { const tws = Math.max(0, noise(t * (2.2 + f * .3), f + sg * 9)) ** 2; const c0 = (id + st) * (.18 + .55 * tws) + wk * (.35 + .4 * tws) + ch * (-.12 + .55 * tws) + sc * (.05 + .35 * tws), c1_ = (id + st) * (.40 + .5 * tws) + wk * .55 + ch * (.62) + sc * .75; b(`finger${f}-1.${s}`).quaternion.setFromAxisAngle(hAx, -c0).premultiply(Q().setFromAxisAngle(Y, sg * (f - 3.4) * -(.05 + ch * .10 + sc * .12))); b(`finger${f}-2.${s}`).quaternion.setFromAxisAngle(hAx, -c1_); b(`finger${f}-3.${s}`).quaternion.setFromAxisAngle(hAx, -c1_ * .6); }
    }
    // 다리 : 발 위치를 정하고 무릎을 거꾸로 계산한다. 오른발은 끌린다
    const rootQ = pel, rootP = o.clone().add(hip);
    for (const [s, sg, lag] of [['L', 1, 0], ['R', -1, .5]]) {
      const H = this.rp('upperleg01.' + s), K = this.rp('lowerleg01.' + s), A = this.rp('foot.' + s), rr = this.rp('root'); const p = ((ph + lag) % 1 + 1) % 1, drag = s === 'R' ? 1 : 0; const stance = .58; let z, y, pitch;
      const len = wk * .30 + ch * .62, lift = wk * (drag ? .025 : .11) + ch * .24; if (p < stance) { const u = p / stance; z = lerp(len, -len, u); y = 0; pitch = lerp(-.18, .45, ss(.55, 1, u)); } else { const u = (p - stance) / (1 - stance), e = u * u * (3 - 2 * u); z = lerp(-len, len, e); y = Math.sin(u * Math.PI) * lift; pitch = lerp(.55, -.22, u); }
      const mv = wk + ch, foot = V(A.x * lerp(.62, .42, mv) + sg * 0, A.y + y, A.z + z * 1 + (1 - mv) * (sg * .035)); pitch *= mv; const toe = eul(pitch * (ch * 1.0 + wk * .7), sg * (.16 + wk * (drag ? -.55 : .1)) * (1), 0);
      const hw = H.clone().sub(rr).applyQuaternion(rootQ).add(rootP), d = foot.clone().sub(hw), l1 = K.distanceTo(H), l2 = A.distanceTo(K), D = clamp(d.length(), .2, (l1 + l2) * .9995), dn = d.clone().normalize(); const a = Math.acos(clamp((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1)); const kn = V(sg * -.10 * (1 - ch) - (drag ? wk * -.35 : 0), 0, 1); kn.addScaledVector(dn, -kn.dot(dn)).normalize(); const kp = hw.clone().addScaledVector(dn, Math.cos(a) * l1).addScaledVector(kn, Math.sin(a) * l1);
      const frame = (x, f) => { const yy = x.clone().normalize(), zz = f.clone().addScaledVector(yy, -f.dot(yy)).normalize(), xx = V().crossVectors(yy, zz); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(xx, yy, zz)); };
      const q1 = frame(kp.clone().sub(hw), kn).multiply(frame(K.clone().sub(H), Z).invert()), q2 = frame(foot.clone().sub(kp), kn).multiply(frame(A.clone().sub(K), Z).invert());
      b('upperleg01.' + s).quaternion.copy(rootQ.clone().invert().multiply(q1)); b('lowerleg01.' + s).quaternion.copy(q1.clone().invert().multiply(q2)); b('foot.' + s).quaternion.copy(q2.clone().invert().multiply(toe));
    }
  }
  _sim(dt, it, n) {
    for (const c of this.caps) { c.A.setFromMatrixPosition(c.a.matrixWorld); c.B.setFromMatrixPosition(c.b.matrixWorld); if (c.off) { c.B.copy(c.off).applyMatrix4(c.a.matrixWorld); c.A.copy(c.B); } }
    const g = -9.0 * dt * dt, tmp = this._tmp || (this._tmp = [V(), V(), V(), V(), Q()]), [v, tg, ab, ap] = tmp, W = this.w, sc = W.scream * ss(.05, .35, this.mt), t = this.t; const hd = this.b('head'), hm = this._hm || (this._hm = V()), h0 = this._h0 || (this._h0 = V().setFromMatrixPosition(hd.matrixWorld)); hm.setFromMatrixPosition(hd.matrixWorld).sub(h0); h0.add(hm); if (this._teleport || hm.lengthSq() > .25) hm.set(0, 0, 0); const hi = this._hi || (this._hi = new THREE.Matrix4()); hi.copy(hd.matrixWorld).invert(); const fw = this._fw || (this._fw = V()); fw.set(0, 0, 1).applyQuaternion(hd.getWorldQuaternion(tmp[4])); const rt = this._rt || (this._rt = V()); rt.set(1, 0, 0).applyQuaternion(tmp[4]);
    if (this._teleport) { this._teleport = false; for (const c of this.chains) c.p.forEach((p, i) => { p.copy(c.rel[i]).applyMatrix4(c.par.matrixWorld); c.q[i].copy(p); }); }
    for (const c of this.chains) {
      const hair = c.kind === 'hair', pw = c.par.matrixWorld, damp = Math.pow(hair ? .015 : .03, dt * 1.2);
      c.p[0].copy(c.rel[0]).applyMatrix4(pw); c.q[0].copy(c.p[0]);
      for (let i = 1; i < c.p.length; i++) {
        const p = c.p[i], q = c.q[i]; if (hair) { p.addScaledVector(hm, .86); q.addScaledVector(hm, .86); } v.copy(p).sub(q).multiplyScalar(damp); { const m = hair ? .022 : .1; if (v.lengthSq() > m * m) v.setLength(m); } q.copy(p); p.add(v); p.y += g * (hair ? 1 : 1); p.addScaledVector(this.wind, dt * dt);
        if (hair && sc > .01) { // 비명 : 머리카락 끝이 얼굴 양옆으로 조금 들썩인다
          const a = sc * dt * dt * 7 * (1 + .4 * noise(t * 9 + c.h * 40, i)); p.addScaledVector(rt, a * c.side); p.addScaledVector(fw, -a * .5); }
        // 뿌리 쪽은 모양을 지킨다
        const u = i / c.p.length, k = hair ? (i === 1 ? .92 : i === 2 ? .7 : i === 3 ? .45 : i === 4 ? .16 : .02) : c.kind === 'skirt' ? .16 * (1 - u) + .012 : .06 * (1 - u) + .004; tg.copy(c.rel[i]).applyMatrix4(pw); p.lerp(tg, 1 - Math.pow(1 - k, dt * 60));
      }
      const ow = this._ow || (this._ow = V()); if (!hair) ow.copy(c.out).transformDirection(pw);
      for (let r = 0; r < (hair ? 2 : 3); r++) {
        for (let i = 1; i < c.p.length; i++) { const a = c.p[i - 1], p = c.p[i]; v.copy(p).sub(a); const l = v.length() || 1e-5; p.copy(a).addScaledVector(v, c.len[i - 1] / l); }
        const j0 = hair ? 0 : c.kind === 'skirt' ? 2 : 0, j1 = hair ? 6 : this.caps.length; for (let i = hair ? 3 : 1; i < c.p.length; i++) { const p = c.p[i]; if (p.y < .02) p.y = .02; for (let j = j0; j < j1; j++) { const k = this.caps[j]; ab.copy(k.B).sub(k.A); const L2 = ab.lengthSq(); let u = L2 > 1e-8 ? clamp(v.copy(p).sub(k.A).dot(ab) / L2, 0, 1) : 0; ap.copy(k.A).addScaledVector(ab, u); v.copy(p).sub(ap); const R = lerp(k.ra, k.rb, u) + (hair ? .012 + .02 * c.h : c.kind === 'skirt' ? .036 : .024), d = v.length(); if (d < R) { if (hair) p.copy(ap).addScaledVector(v, R / (d || 1e-5)); else { const q0 = v.dot(ow); p.addScaledVector(ow, -q0 + Math.sqrt(Math.max(0, q0 * q0 - d * d + R * R))); } c.q[i].lerp(p, .35); } } }
        if (hair) for (let i = 2; i < c.p.length; i++) { const p = c.p[i]; v.copy(p).applyMatrix4(hi); const w = this._face(v); if (w > 0 && v.x * c.side < w) { v.x = c.side * w; ab.copy(p); p.copy(v).applyMatrix4(hd.matrixWorld); c.q[i].add(ab.subVectors(p, ab).multiplyScalar(.9)); } }
      }
    }
    const S = this.skirt, N = S.length; for (let r = 0; r < 2; r++) for (let i = 0; i < N; i++) { const a = S[i], b = S[(i + 1) % N]; for (let k = 1; k < a.p.length; k++) { v.copy(b.p[k]).sub(a.p[k]); const d = v.length() || 1e-5, L = this.ring[i][k], f = d > L * 1.12 ? (d - L * 1.12) / d : d < L * .45 ? (d - L * .45) / d : 0; if (f) { a.p[k].addScaledVector(v, f * .45); b.p[k].addScaledVector(v, -f * .45); } } }
  }
  // 얼굴 앞에는 머리카락이 들어오지 못한다 (머리 기준 자리 → 비워 둘 반너비)
  _face(v) { const e = this.eyeL, y = v.y - e.y; if (v.z < e.z - .055 || v.z > e.z + .16 || y > .055 || y < -.20) return 0; return y > .008 ? .055 * (1 - (y - .008) / .047) : y > -.12 ? .055 : .055 * (1 - (-.12 - y) / .08); }
  _fit() {
    const pq = this._pq || (this._pq = Q()), d = this._d || (this._d = V()), r = this._r || (this._r = V()), q = this._q || (this._q = Q()), inv = this._i || (this._i = Q());
    for (const c of this.chains) { c.par.getWorldQuaternion(pq); for (let i = 0; i < c.n; i++) { d.copy(c.p[i + 1]).sub(c.p[i]).normalize(); r.copy(c.dir[i]).applyQuaternion(pq); q.setFromUnitVectors(r, d).multiply(pq); inv.copy(pq).invert(); c.bones[i].quaternion.copy(inv.multiply(q)); pq.copy(q); } }
    for (const c of this.chains) c.bones[0].updateMatrixWorld(true);
  }
  teleport() { this._teleport = true; }
}
