// 조사원 : 다른 조원의 모습. 걷기, 손전등 들기, 쓰러지기
import { again } from './retry.js';
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';
import { maker, Std } from './env.js';
import { lit } from './bld.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), X = V(1), Y = V(0, 1), eul = (x, y, z) => Q().setFromEuler(new THREE.Euler(x, y, z, 'YXZ')), cl = (x, a, b) => Math.min(b, Math.max(a, x));
export const COL = ['#d0452f', '#3f86c4', '#d9a52b', '#4f9a5a', '#a25cc0', '#3aa79c'];
let src;
export async function loadCrew({ lite, renderer }) {
  const T = maker(lite, renderer), l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder); const [g, cc, cn] = await Promise.all([again(() => l.loadAsync('./models/bld/crew.glb')), T('models/ghost1/cloth_c', 1), T('models/ghost1/cloth_n')]);
  src = { g: g.scene, cc, cn }; return src;
}
function mats(col) {
  const c = new THREE.Color(col), st = o => lit(Std({ vertexColors: true, roughness: .85, ...o })), cloth = { map: src.cc, normalMap: src.cn, normalScale: new THREE.Vector2(.5, .5) }, k = new THREE.Color(1.5, 1.5, 1.5).lerp(c.clone().multiplyScalar(4.2), .55);
  return { skin: st({ roughness: .55 }), jacket: st({ ...cloth, color: k }), pants: st({ ...cloth, color: new THREE.Color(2.2, 2.2, 2.2) }), boot: st({ roughness: .45 }), glove: st({ roughness: .8 }), mask: st({ ...cloth, color: new THREE.Color(1.7, 1.7, 1.7) }), eye: st({ roughness: .1 }), lamp: new THREE.MeshBasicMaterial({ color: 0x555044, vertexColors: true }) };
}
export class Crew {
  constructor(i = 0, col = COL[i % COL.length]) {
    const tag = i % 2 ? 'f' : 'm', old = [], map = new Map(); src.g.traverse(o => { if (o.isSkinnedMesh && o.name.endsWith('__' + tag)) old.push(o); }); this.root = new THREE.Group(); this.root.rotation.order = 'YXZ'; this.M = mats(col); this.B = {};
    const cp = b => { const n = new THREE.Bone(); n.name = b.name; n.position.copy(b.position); n.quaternion.copy(b.quaternion); n.scale.copy(b.scale); map.set(b, n); this.B[b.name.replace(/_[mf]$/, '')] = n; for (const c of b.children) if (c.isBone) n.add(cp(c)); return n; };
    const sk = old[0].skeleton, rb = sk.bones.find(b => !b.parent.isBone); this.body = new THREE.Group(); this.root.add(this.body); this.body.add(cp(rb)); this.body.updateMatrixWorld(true); this.r = {}; for (const k in this.B) this.r[k] = this.B[k].getWorldPosition(V()); this.o = this.B.root.position.clone();
    const S = new THREE.Skeleton(sk.bones.map(b => map.get(b)), sk.boneInverses.map(m => m.clone())); this.sk = S;
    for (const o of old) { const m = new THREE.SkinnedMesh(o.geometry, this.M[o.name.split('__')[0]]); m.bind(S, o.bindMatrix.clone()); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; this.body.add(m); }
    this.b = k => this.B[k] || this.B[k.replace('.', '')]; this.rp = k => this.r[k] || this.r[k.replace('.', '')]; this.hand = new THREE.Group(); this.b('hand.R').add(this.hand); this.hand.position.set(-.02, -.09, .03); this.ph = Math.random(); this.v = 0; this.dn = 0; this.crouch = 0; this.root.visible = false;
  }
  // s: {v 속도, pit 시선, arm 물건을 들었나, down 쓰러짐, crouch 숨음}
  pose(dt, s) {
    const b = this.b, e = k => 1 - Math.exp(-dt * k); this.v += (Math.min(4, s.v || 0) - this.v) * e(8); const w = cl(this.v / 1.8, 0, 1), run = cl((this.v - 2.4) / 1.2, 0, 1); this.ph += dt * (this.v * .55 + .0); this.dn += ((s.down ? 1 : 0) - this.dn) * e(5); this.crouch += ((s.crouch ? 1 : 0) - this.crouch) * e(6); this.arm = (this.arm || 0) + ((s.arm ? 1 : 0) - (this.arm || 0)) * e(9);
    const t = performance.now() / 1000, a = this.ph * Math.PI * 2, s1 = Math.sin(a), c1 = Math.cos(a), br = Math.sin(t * 1.6) * .012, cr = this.crouch, hip = V(0, -.012 * w + Math.abs(c1) * .03 * w - .42 * cr, 0), pel = eul(.05 * w + .12 * run + .35 * cr, .10 * s1 * w, 0);
    b('root').position.copy(this.o).add(hip); b('root').quaternion.copy(pel); const sp = pel.clone(); for (const [k, f] of [['spine', .5], ['chest', .5]]) { const q = eul((.10 + .08 * run + .5 * cr) * f + br, -.16 * s1 * w * f, 0); b(k).quaternion.copy(q); sp.multiply(q); }
    const look = eul(-cl(s.pit || 0, -.8, .8) * .85, 0, 0), rel = sp.clone().invert().multiply(look); b('neck').quaternion.copy(Q().slerp(rel, .4)); b('head').quaternion.copy(b('neck').quaternion.clone().invert().multiply(rel));
    for (const [k, sg] of [['L', 1], ['R', -1]]) {
      const A = this.rp('ua.' + k), E = this.rp('la.' + k), H = this.rp('hand.' + k), u = E.clone().sub(A).normalize(), l = H.clone().sub(E).normalize(), sw = sg * s1 * w, up = k === 'R' ? this.arm : 0, pit = s.pit || 0;
      const dU = V(sg * .17, -1, .06 - sw * (.5 + .3 * run)).lerp(V(sg * .22, -.92, .30 + pit * .3), up).normalize(), dL = V(sg * .02, -1 + .6 * run, .26 + .25 * w - sw * .5 + run * .8).lerp(V(sg * -.05, .10 + pit, 1), up).normalize(); dU.applyQuaternion(Q().slerp(sp, .5)); dL.applyQuaternion(Q().slerp(sp, .4));
      const qU = Q().setFromUnitVectors(u, dU), qL = Q().setFromUnitVectors(l, dL); b('clav.' + k).quaternion.identity(); b('ua.' + k).quaternion.copy(sp.clone().invert().multiply(qU)); b('la.' + k).quaternion.copy(qU.clone().invert().multiply(qL)); b('hand.' + k).quaternion.identity();
    }
    for (const [k, sg, lag] of [['L', 1, 0], ['R', -1, .5]]) {
      const H = this.rp('ul.' + k), K = this.rp('ll.' + k), F = this.rp('ft.' + k), p = ((this.ph + lag) % 1 + 1) % 1, len = w * (.26 + .16 * run), st = .56; let z, y = 0, pt; if (p < st) { z = len - 2 * len * p / st; pt = .4 * cl((p / st - .6) / .4, 0, 1); } else { const q = (p - st) / (1 - st); z = -len + 2 * len * q * q * (3 - 2 * q); y = Math.sin(q * Math.PI) * (.10 + .10 * run) * w; pt = .4 - .6 * q; }
      const hw = H.clone().sub(this.r.root).applyQuaternion(pel).add(this.o).add(hip), foot = V(F.x * .75, F.y + y, F.z + z + (1 - w) * sg * .03), d = foot.sub(hw), l1 = K.distanceTo(H), l2 = F.distanceTo(K), D = cl(d.length(), .2, (l1 + l2) * .999), n = d.normalize(), ca = cl((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1), kn = V(sg * .10, 0, 1); kn.addScaledVector(n, -kn.dot(n)).normalize(); const kp = hw.clone().addScaledVector(n, ca * l1).addScaledVector(kn, Math.sqrt(1 - ca * ca) * l1);
      const ft = hw.clone().addScaledVector(n, D), q1 = Q().setFromUnitVectors(K.clone().sub(H).normalize(), kp.clone().sub(hw).normalize()), q2 = Q().setFromUnitVectors(F.clone().sub(K).normalize(), ft.sub(kp).normalize()); b('ul.' + k).quaternion.copy(pel.clone().invert().multiply(q1)); b('ll.' + k).quaternion.copy(q1.clone().invert().multiply(q2)); b('ft.' + k).quaternion.copy(q2.clone().invert().multiply(eul(pt * w, sg * .1, 0)));
    }
    this.body.rotation.x = -this.dn * 1.5; this.body.position.y = this.dn * .16; this.body.position.z = this.dn * .7;
  }
  dispose() { this.root.removeFromParent(); for (const k in this.M) this.M[k].dispose(); this.sk.dispose(); }
}
