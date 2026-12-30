// 문, 장비, 금기 물건, 조사 차량의 모형
import * as THREE from 'three';
import { maker, glb } from './env.js';
import { lit } from './bld.js';
export async function loadProps({ lite, renderer }) {
  const T = maker(lite, renderer), P = async n => { const [map, normalMap, roughnessMap] = await Promise.all([T(n + '_c', 1), T(n + '_n'), T(n + '_r')]); return { map, normalMap, roughnessMap }; };
  const [tr, me, gl, pa, sg, cc, cn] = await Promise.all([P('trim'), P('metal'), P('glass'), P('paper'), T('sign_c', 1, { clamp: 1 }), T('models/ghost1/cloth_c', 1), T('models/ghost1/cloth_n')]);
  const st = o => lit(new THREE.MeshStandardMaterial({ vertexColors: true, color: new THREE.Color(2, 2, 2), roughness: 1, ...o }));
  const M = { trim: st(tr), metal: st(me), board: st({ roughness: .55 }), paper: st({ ...pa, side: THREE.DoubleSide }), sign: st({ map: sg, roughness: .85 }), cloth: st({ map: cc, normalMap: cn, side: THREE.DoubleSide }), wire: st({ roughness: .7 }), mirror: st({ color: 0x8a9290, metalness: 1, roughness: .10 }), glass: st({ ...gl, transparent: true, opacity: .34, roughness: .5, envMapIntensity: 2.5, side: THREE.DoubleSide, depthWrite: false }), tube: new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(2, 2, 2) }), black: new THREE.MeshBasicMaterial({ color: 0 }) };
  const lib = {}; await glb('./models/bld/props.glb', o => { const [m, k] = (o.name || o.parent.name).split('__'); o.updateWorldMatrix(true, false); (lib[k] ||= []).push({ geo: o.geometry, mat: M[m] || M.board, mx: o.matrixWorld.clone(), m }); });
  const make = k => { const g = new THREE.Group(); g.name = k; for (const p of lib[k] || []) { const o = new THREE.Mesh(p.geo, p.mat); o.applyMatrix4(p.mx); o.castShadow = !['glass', 'tube'].includes(p.m); o.receiveShadow = true; o.userData.m = p.m; g.add(o); } return g; };
  return { make, M, lib };
}
