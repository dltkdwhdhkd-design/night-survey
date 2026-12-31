// 방을 연 기기가 맡는 일 : 조마다 판을 굴리고, 들어온 요청을 처리해 바뀐 것을 알린다
import { Net, every } from './net.js';
import { Sim } from './sim.js';
const store = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { } }, del(k) { try { localStorage.removeItem(k); } catch { } } }; export { store };
export const MAXG = 4, MAXP = 4, MAXA = MAXG * MAXP; const clean = t => String(t || '').replace(/[<>&"]/g, '').replace(/\s+/g, ' ').trim().slice(0, 8) || '이름 없음';
export class Host {
  // kind : solo 혼자, room 조 하나, class 선생님 방
  constructor(kind, nav) { Object.assign(this, { kind, nav, key: 'ns-host-' + kind, cls: kind === 'class', on: false, hold: false, N: kind === 'class' ? MAXG : 1, P: new Map, G: Array.from({ length: MAXG + 1 }, () => ({ sim: null, seq: 0, dif: 1 })), ids: 0, code: '', net: null, same: false, lv: 1, view() { }, last: performance.now() }); this.stop = every(100, () => this.step()); this._ph = () => this.save(); addEventListener('pagehide', this._ph); }
  static saved(kind) { const s = store.get('ns-host-' + kind); return s && Date.now() - s.ts < 36e5 && s.on ? s : null; }
  load(s) { this.on = s.on; this.N = Math.min(MAXG, s.N); this.ids = s.ids; this.lock = !!s.lock; this.code = s.code; this.ep = s.ep ? s.ep + 1 : 0; s.G.forEach((g, i) => { if (i > MAXG) return; this.G[i].dif = g.dif; this.G[i].sim = g.sim ? Sim.resume(this.nav, g.sim) : null; }); for (const p of s.P) this.P.set(p.sid, { ...p, g: p.g > MAXG ? 0 : p.g, on: false, link: null }); for (const g of this.G) if (g.sim) for (const p of g.sim.pids()) g.sim.leave(p); }
  save() { if (!this.on || this.kind === 'solo') return; store.set(this.key, { ts: Date.now(), code: this.code, ep: this.ep, on: this.on, N: this.N, lock: !!this.lock, ids: this.ids, G: this.G.map(g => ({ dif: g.dif, sim: g.sim?.save() || null })), P: [...this.P.values()].map(p => ({ sid: p.sid, id: p.id, n: p.n, g: p.g, c: p.c })) }); }
  async start() { if (this.kind === 'solo') return ''; const n = this.net = new Net; n.on = { ...n.on, msg: (l, m) => this.msg(l, m), leave: l => this.leave(l), moved: () => this.moved?.() }; this.code = await n.open(this.code, this.ep); this.ep = n.ep; return this.code; }
  list(g) { return [...this.P.values()].filter(p => p.g === g); } live(g) { return this.list(g).filter(p => p.on); }
  tell(p, m) { if (!p.on) return; if (p.local) { const s = JSON.stringify(m); queueMicrotask(() => p.local?.(JSON.parse(s))); } else p.link?.send(JSON.stringify(m), m[0] === 'ps'); }
  step() {
    const n = performance.now(), dt = Math.min(.5, (n - this.last) / 1000); this.last = n;
    if (this.on && !this.hold) for (let g = 1; g <= this.N; g++) { const q = this.G[g], s = q.sim; if (!s) continue; const L = this.live(g); if (L.length) for (let k = dt; k > 0; k -= .1) s.step(Math.min(.1, k)); this.out(g, L, n); }
    for (const p of this.P.values()) if (p.on && n - (p.hb || 0) > (p.hq ? 500 : p.link?.via === '중계' ? 2600 : 1300)) { p.hb = n; p.hq = Math.max(0, (p.hq || 0) - 1); const q = this.on && p.g ? this.G[p.g] : null; this.tell(p, q?.sim ? ['hb', this.lv, q.seq, Math.round(q.sim.now * 10) / 10, q.sim.sn || {}, this.hold ? 1 : 0] : ['hb', this.lv]); }
    if (this.on && n - (this.sv || 0) > 4000) { this.sv = n; this.save(); } if (this.cls && n - (this.vw || 0) > 700) { this.vw = n; this.view(1); }
  }
  out(g, L, n) {
    const q = this.G[g], s = q.sim, d = s.flush(), wt = this.wt?.g === g ? this.wt : null; if (d) { q.seq++; const m = ['d', q.seq, d]; wt?.rx(JSON.parse(JSON.stringify(m))); for (const p of L) { this.tell(p, m); if (p.link?.via === '중계') p.hq = 3; } }
    if (s.ev.length) { if (wt) for (const [to, m] of s.ev) if (!to || to === wt.id) wt.rx(m); for (const [to, m] of s.ev) for (const p of L) if (!to || to === String(p.id)) this.tell(p, m); s.ev.length = 0; }
    const w = this.wt?.g === g ? this.wt : null;
    const gh = s.ghost(), sp = [+s.G.x.toFixed(2), +s.G.y.toFixed(2), +s.G.z.toFixed(2), +(s.G.yaw || 0).toFixed(2)]; let m; const mk = () => ['ps', gh, L.filter(p => s.pos[p.id]).map(p => { const o = s.pos[p.id]; return [p.id, +o.x.toFixed(2), +o.y.toFixed(2), +o.z.toFixed(2), +(o.yaw || 0).toFixed(2), +(o.pit || 0).toFixed(2), o.fl, p.sel || 0]; })]; if (w && n - (w.pl || 0) > 90) { w.pl = n; const x = mk(); w.rx(!gh && s.S['P:' + w.id]?.st === 2 ? ['ps', sp, x[2]] : x); } for (const p of L) if (n - (p.pl || 0) > (p.link?.via === '중계' ? 300 : 125)) { p.pl = n; m ??= mk(); if (gh || L.length > 1) this.tell(p, !gh && s.S['P:' + p.id]?.st === 2 ? ['ps', sp, m[2]] : m); }
  }
  lobby() { return { c: this.cls ? 1 : 0, lk: this.lock ? 1 : 0, on: this.on ? 1 : 0, N: this.N, code: this.code, dif: this.G.map(g => g.dif), k: this.kind, m: [...this.P.values()].map(p => [p.id, p.n, p.g, p.on ? 1 : 0, p.c | 0]), lead: [...this.P.values()].find(p => p.local)?.id || 0 }; }
  push() { this.lv++; const m = ['lb', this.lobby()]; for (const p of this.P.values()) this.tell(p, m); this.view(); }
  full(p) { const q = this.G[p.g]; if (this.on && p.g && q.sim) this.tell(p, ['S', q.seq, q.sim.S, Math.round(q.sim.now * 10) / 10, p.id]); }
  find(sid, name) { let p = this.P.get(sid); if (p) return p; const n = clean(name); p = [...this.P.values()].find(q => !q.on && !q.local && q.n === n); if (p) { this.P.delete(p.sid); p.sid = sid; this.P.set(sid, p); return p; } return null; }
  enter(sid, a, link, local) {
    if (link && this.P.get(sid)?.local) sid += '-2'; let p = this.find(sid, a.n);
    if (!p) { const g = this.cls ? 0 : 1; if ((this.cls && [...this.P.values()].filter(q => q.on).length >= MAXA) || (!this.cls && this.live(1).length >= MAXP)) { link?.send(JSON.stringify(['full', this.cls ? 'class' : ''])); return null; } if (!this.cls && this.list(1).length >= MAXP) { const x = this.list(1).find(q => !q.on); if (x) this.P.delete(x.sid); } p = { sid, id: ++this.ids, g }; this.P.set(sid, p); this.hue(p); }
    if (p.link && p.link !== link) { const o = p.link; o.pid = null; if (p.i && a.i && p.i !== a.i) o.send('["dup"]'); } p.i = a.i; p.done ??= []; p.n = clean(a.n); p.link = link || null; p.local = local || null; p.on = true; if (link) link.pid = sid; if (this.cls && this.lock && !this.on && !p.g) { let b = 0, n = MAXP; for (let g = 1; g <= this.N; g++) { const c = this.list(g).length; if (c < n) { n = c; b = g; } } p.g = b; this.hue(p); } this.tell(p, ['hi', { i: p.id, ...this.lobby() }]); this.seat(p); this.push(); this.full(p); return p;
  }
  hue(p) { const u = this.list(p.g).filter(q => q !== p).map(q => q.c); p.c = p.g ? [0, 1, 2, 3, 4, 5].find(c => !u.includes(c)) ?? 0 : 5; }   // 한 조 안에서 옷 색이 겹치지 않게
  seat(p) { const s = this.on && p.g ? this.G[p.g].sim : null; if (s) s.join(String(p.id), p.n, p.c); }
  msg(l, m) { const [k, a] = m; if (k === 'hello') return void this.enter(String(a?.sid || l.id).slice(0, 20), a || {}, l); const p = this.P.get(l.pid); if (p && p.link === l) this.req(p, m); else l.send('["who"]'); }
  req(p, m) {
    const [k, a, id] = m; const s = this.on && p.g && !this.hold ? this.G[p.g].sim : null;
    if (k === 'o') { if (id) { this.tell(p, ['ak', id]); if (p.done.includes(id)) return; p.done.push(id); if (p.done.length > 200) p.done.splice(0, 80); } if (s && Array.isArray(a)) { s.op(String(p.id), a); this.out(p.g, this.live(p.g), performance.now()); } return; }
    if (k === 'p') { if (s) { s.move(String(p.id), a); p.sel = a[6] || 0; } return; } if (k === 'lb') return this.tell(p, ['lb', this.lobby()]); if (k === 'g') return this.moveTo(p, a | 0, true); if (k === 'full') return this.full(p);
  }
  moveTo(p, g, self) { if (!this.cls || g < 0 || g > this.N || g === p.g || (self && (this.lock || this.on) && p.g)) return; if (g && this.list(g).length >= MAXP) { const x = this.list(g).find(q => !q.on); if (!x) return this.tell(p, ['no', '그 조는 네 명이 찼습니다.']); x.g = 0; } if (p.g && this.G[p.g].sim) this.G[p.g].sim.leave(String(p.id)); p.g = g; this.hue(p); this.seat(p); this.push(); this.full(p); }
  leave(l) { const p = this.P.get(l.pid); if (!p || p.link !== l) return; p.on = false; p.cut = (p.cut || 0) + 1; if (this.on && p.g) this.G[p.g].sim?.leave(String(p.id)); if (!this.on) setTimeout(() => { if (!p.on && !this.on) { this.P.delete(p.sid); this.push(); } }, 20000); this.push(); }
  spread() { for (const p of this.P.values()) if (!p.g && p.on) { let b = 0, n = 99; for (let g = 1; g <= this.N; g++) { const c = this.list(g).length; if (c < n && c < MAXP) { n = c; b = g; } } if (b) this.moveTo(p, b); } }
  // 무작위로 섞기 : 인원을 고르게 나누고, 전에 같은 조였던 짝은 되도록 떼어 놓는다
  shuffle() {
    if (!this.cls || this.on) return; const A = [...this.P.values()], L = A.filter(p => p.on), key = (a, b) => a.id < b.id ? a.id + ':' + b.id : b.id + ':' + a.id, met = this.met ||= {}; if (!L.length) return; this.N = Math.min(MAXG, Math.max(this.N, Math.ceil(L.length / MAXP)));
    for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) if (L[i].g && L[i].g === L[j].g) { const k = key(L[i], L[j]); met[k] = (met[k] || 0) + 1; }
    let best = null, bs = 1e9; for (let t = 0; t < 300 && bs > 0; t++) { const q = [...L]; for (let i = q.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [q[i], q[j]] = [q[j], q[i]]; } let s = 0; for (let i = 0; i < q.length; i++) for (let j = i + this.N; j < q.length; j += this.N) s += met[key(q[i], q[j])] || 0; if (s < bs) { bs = s; best = q; } }
    const no = Array.from({ length: this.N }, (_, i) => i + 1).sort(() => Math.random() - .5); for (const p of A) p.g = 0; best.forEach((p, i) => { p.g = no[i % this.N]; this.hue(p); }); this.lock = true; this.push();
  }
  // 판 시작. 조마다 다른 귀신이 기본이고, 겨룰 때는 같은 귀신으로 맞춘다
  begin() { const all = [...Array(12).keys()].sort(() => Math.random() - .5); this.on = true; let i = 0; for (let g = 1; g <= this.N; g++) { const q = this.G[g], L = this.list(g).filter(p => p.on); if (!L.length && this.cls) { q.sim = new Sim(this.nav, { dif: q.dif, ghost: this.same ? all[0] : all[i++ % 12] }); q.seq = 0; continue; } q.sim = new Sim(this.nav, { dif: q.dif, ghost: this.fix ?? (this.same ? all[0] : all[i++ % 12]), solo: L.length === 1 }); q.seq = 0; for (const p of L) q.sim.join(String(p.id), p.n, p.c); q.sim.dirty.clear(); } this.push(); for (const p of this.P.values()) this.full(p); }
  again() { this.on = false; this.hold = false; for (const g of this.G) { g.sim = null; g.seq = 0; } for (const p of [...this.P.values()]) if (!p.on) this.P.delete(p.sid); store.del(this.key); this.push(); }
  endAll() { for (let g = 1; g <= this.N; g++) { const s = this.G[g].sim; if (s && this.live(g).length && s.S.ph !== 'over') { if (s.S.ph === 'ready') s.begin(); s.finish(); this.out(g, this.live(g), performance.now()); } } this.view(); }
  setHold(v) { this.hold = v; this.push(); }
  kick(p) { this.tell(p, ['kick']); if (p.g) this.G[p.g].sim?.leave(String(p.id)); this.P.delete(p.sid); if (p.link) p.link.pid = null; this.push(); }
  close() { this.stop(); removeEventListener('pagehide', this._ph); store.del(this.key); this.net?.close(); }
}
