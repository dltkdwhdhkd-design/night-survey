// 학교 와이파이처럼 끊기는 곳에서 파일 하나를 놓쳤다고 게임이 멈추지 않게 한다
import * as THREE from 'three';
const nap = ms => new Promise(r => setTimeout(r, ms)), raw = globalThis.fetch.bind(globalThis), WAIT = [500, 1500, 3500];
const once = (u, o) => new Promise((ok, no) => { const t = setTimeout(() => no(new Error('응답 없음')), 25000); raw(u instanceof Request ? u.clone() : u, o).then(ok, no).finally(() => clearTimeout(t)); });
globalThis.fetch = async (u, o) => {
  const s = u instanceof Request ? u.url : String(u); if ((o?.method || u.method || 'GET') !== 'GET' || new URL(s, location.href).origin !== location.origin) return raw(u, o);
  for (let i = 0; ; i++) { try { const r = await once(u, o); if (i >= WAIT.length || r.status < 500 && r.status !== 429 && r.status !== 408) return r; } catch (e) { if (i >= WAIT.length || e?.name === 'AbortError') throw e; } await nap(WAIT[i]); }
};
// 받다가 끊긴 큰 파일은 처음부터 다시 받는다
export const again = async (f, n = 2) => { for (; ;) try { return await f(); } catch (e) { if (n-- < 1) throw e; await nap(1200); } };
// 끝내 못 받은 그림은 민무늬로 채우고 넘어간다
export const lost = []; export const flat = n => { lost.push(n); console.warn('그림을 못 받음', n); const c = /_n$/.test(n) ? [128, 128, 255, 255] : /_r$|ao\d?$/.test(n) ? [235, 235, 235, 255] : /moon|emask/.test(n) ? [0, 0, 0, 255] : [104, 98, 88, 255], t = new THREE.DataTexture(new Uint8Array(c), 1, 1); t.needsUpdate = true; return t; };
