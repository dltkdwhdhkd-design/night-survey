// 한 조의 판을 굴리는 심판. 방장 기기에서만 돈다. 바뀐 것은 S 에 적고, 바뀐 칸만 조원에게 보낸다
import { GH, GI, TOOL, DIF, INV, REP, HAVE, WORDS } from './data.js';
const R = Math.random, pick = a => a[Math.floor(R() * a.length)], D2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), rr = (a, b) => a + R() * (b - a), r2 = v => Math.round(v * 100) / 100;
const D3 = (a, b) => D2(a, b) + (Math.abs(a.y - b.y) > 1.7 ? 50 : 0);
export class Sim {
  constructor(nav, o = {}) {
    this.nav = nav; this.S = {}; this.dirty = new Set(); this.ev = []; this.pos = {}; this.id = 0;
    const d = this.dif = o.dif ?? 1; const g = o.ghost ?? Math.floor(R() * 12), rooms = nav.rooms.filter(r => !r.st && !/^c\d$/.test(r.id) && r.id !== 'hall').map(r => r.id);
    let show = [...GH[g].e]; if (DIF[d].ev === 2) show.splice(Math.floor(R() * 3), 1); if (GH[g].f != null) show.push(GH[g].f);
    this.x = { g, ev: show, fr: pick(rooms), rooms, form: Math.floor(R() * 6), t: 0, tr: 0, act: 6, mv: 0, chk: 0, cool: 0, calm: 0, mani: rr(50, 90), hop: 90, mim: 0, mimT: 0, call: rr(60, 90), steal: rr(60, 90), tap: rr(30, 60), log: [], san: {}, cap: {}, H: null, bad: Math.floor(R() * 6), pins: 0, tT: 0, sT: 0, solo: !!o.solo, tgt: 0, n: { hunt: 0, down: 0 }, seenT: {} };
    this.G = nav.rand(this.x.fr); this.G.yaw = 0; this.path = []; const m = nav.m, bi = Math.floor(R() * m.brk.length), cu = pick(m.curse);
    Object.assign(this.S, { ph: 'ready', dif: d, br: 0, bk: bi, H: 0, CU: { k: pick(['ouija', 'doll', 'mirror']), r: cu.r, x: cu.x, y: r2(cu.y + cu.f * nav.FL), z: cu.z, f: cu.f }, tp: this.temps(true), RP: { g: -1, e: [], h: -1 }, nb: [0, 0, 0, 0, 0, 0], form: this.x.form });
    for (const r of nav.rooms) if (!r.st && R() < .16) this.S['L:' + r.id] = 1; for (const q of m.doors) this.S['D:' + q.id] = R() < .45 ? 1 : 0;
    let i = 0; for (const k in TOOL) for (let n = 0; n < TOOL[k].n; n++) this.S['I:' + i++] = { k, h: 0, v: 1, u: TOOL[k].u || 0 };
    this.log('귀신이 ' + nav.byId[this.x.fr].name + '에 자리를 잡고 있었다');
  }
  static resume(nav, j) { const s = Object.create(Sim.prototype); s.open = id => !!s.S['D:' + id]; return Object.assign(s, { nav, S: j.S, x: j.x, dif: j.S.dif, G: j.G, path: [], dirty: new Set(), ev: [], pos: j.pos || {}, id: j.id }); }
  save() { return { S: this.S, x: this.x, G: this.G, id: this.id, pos: this.pos }; }
  set(k, v) { if (v === undefined) { if (k in this.S) { delete this.S[k]; this.dirty.add(k); } return; } this.S[k] = v; this.dirty.add(k); }
  mod(k, o) { this.set(k, { ...this.S[k], ...o }); }
  log(t) { this.x.log.push([Math.round(this.x.t), t]); if (this.x.log.length > 80) this.x.log.splice(1, 1); }
  say(n, o, to) { this.ev.push([to || 0, ['ev', n, o || {}]]); }
  get now() { return this.x.t; }
  open = id => !!this.S['D:' + id];
  P(p) { return this.S['P:' + p]; }
  pids(f) { return Object.keys(this.S).filter(k => k.startsWith('P:') && (!f || f(this.S[k], k.slice(2)))).map(k => k.slice(2)); }
  alive() { return this.pids(p => p.st === 0 && p.on); }
  inside() { return this.pids(p => p.st === 0 && p.on && p.in); }
  lit(r) { return !!(this.S.br && this.S['L:' + r] && this.S.H === 0); }
  roomOf(p) { return this.nav.room(p.x, p.z, p.y); }
  nm(r) { return this.nav.byId[r]?.name || ''; }
  has(e) { return this.x.ev.includes(e); }
  is(id) { const g = this.x.g; return g === GI[id] || (g === GI.jangsan && this.x.mim === GI[id]); }
  /* ───── 사람 ───── */
  join(p, n, c = 0) { const o = this.x.off?.[p]; if (o) { delete this.x.off[p]; if (o.at && this.P(p)?.in && !this.P(p).st) { this.pos[p] = { ...o.at, t: this.now, v: 0 }; this.say('at', o.at, p); } } const k = 'P:' + p; if (this.S[k]) this.mod(k, { on: 1, n, c }); else { this.set(k, { n, c, st: 0, in: 0, on: 1, hid: '', rev: 0, rv: 0 }); this.x.san[p] = 100; } }
  leave(p) { if (!this.P(p)) return; const q = this.pos[p]; (this.x.off ||= {})[p] = { t: 45, at: q ? { x: q.x, y: q.y, z: q.z, yaw: q.yaw || 0 } : null }; this.mod('P:' + p, { on: 0, hid: '' }); delete this.pos[p]; this.okCheck(); }
  // 끊긴 사람의 물건은 45초 동안 맡아 두었다가, 돌아오지 않으면 있던 자리에 내려놓는다
  away(dt) { for (const p in this.x.off || {}) { const o = this.x.off[p]; if ((o.t -= dt) > 0 || o.done) continue; o.done = 1; for (const k of this.items(p)) this.drop(p, k, o.at || (this.P(p)?.in ? { x: 6.4, y: 0, z: -.2 } : null)); } }
  items(p) { return Object.keys(this.S).filter(k => k.startsWith('I:') && this.S[k].h === p); }
  move(p, a) { const P = this.P(p); if (!P || !Array.isArray(a)) return; const [x, y, z, yaw, pit, fl] = a.map(Number), o = this.pos[p], t = this.now; if (![x, y, z, yaw].every(Number.isFinite)) return; let v = o?.v || 0; if (o && t > o.t + .02) { v = Math.min(6, Math.hypot(x - o.x, z - o.z) / (t - o.t)); v = o.v * .4 + v * .6; } this.pos[p] = { x, y, z, yaw, pit, t: o && t <= o.t + .02 ? o.t : t, v, fl: fl | 0 }; }
  drop(p, k, at) { const q = at || this.pos[p] || { x: 0, y: 0, z: 0 }, P = this.P(p); if (!P?.in) return this.set(k, { ...this.S[k], h: 0, v: 1, on: 0, x: undefined, y: undefined, z: undefined }); this.set(k, { ...this.S[k], h: 0, v: 0, x: r2(q.x), y: r2(q.y), z: r2(q.z), a: r2(q.a ?? q.yaw ?? 0) }); }
  /* ───── 요청 ───── */
  op(p, o) {
    const P = this.P(p), S = this.S, [k, a, b] = o; if (!P || !P.on) return; const me = this.pos[p], n = P.n, near = (q, d = 3) => me && Math.hypot(q.x - me.x, q.z - me.z) < d && Math.abs((q.y ?? me.y) - me.y) < 2.4 && this.nav.touch(me, { x: q.x, z: q.z, y: q.y ?? me.y }, this.open, q.r), over = S.ph === 'over';
    if (k === 'nb') { const v = [...S.nb]; if (a >= 0 && a < 6) { v[a] = (v[a] + 1) % 3; this.set('nb', v); } return; }
    if (k === 'rp') { if (over || !Number.isInteger(b) || b < 0 || b > (a === 'e' ? 5 : 11)) return; const r = { ...S.RP }; if (a === 'g') r.g = b | 0; if (a === 'h') r.h = b | 0; if (a === 'e') { const i = r.e.indexOf(b); r.e = i >= 0 ? r.e.filter(v => v !== b) : r.e.length < 4 ? [...r.e, b] : r.e; } this.set('RP', r); for (const q of this.pids(q => q.ok)) this.mod('P:' + q, { ok: 0 }); return; }
    if (k === 'ok') { if (over || S.ph === 'ready') return; if (P.st === 0 && P.in) return this.say('msg', { t: '차량에서 내야 합니다' }, p); this.mod('P:' + p, { ok: a ? 1 : 0 }); return this.okCheck(); }
    if (over) return;
    if (k === 'caught') { const h = this.x.H; if (S.H === 2 && h && this.now > h.pause && P.st === 0 && !P.hid && me && D3(this.G, me) < 2.2 && (!h.only || h.only === p) && !(this.is('dalgyal') && me.v < .3) && this.now > h.blind) this.catch(p); return; }
    // 혼이 된 사람은 두드려서 신호를 보낼 수 있다
    if (k === 'sp') { if (P.st !== 2 || !P.in || ![a, b, o[3]].every(Number.isFinite) || this.now < (this.x.sp?.[p] || 0)) return; (this.x.sp ||= {})[p] = this.now + 6; return this.say('sp', { x: a, y: b, z: o[3], n }); }
    if (P.st !== 0) return;
    switch (k) {
      case 'in': { if (a) { if (S.H || S.ph === 'rep') return this.say('msg', { t: S.H ? '문이 잠겼다' : '시간이 다 됐습니다' }, p); if (S.ph === 'ready') this.begin(); this.mod('P:' + p, { in: 1, hid: '' }); } else { if (S.H) return this.say('msg', { t: '문이 열리지 않는다' }, p); this.mod('P:' + p, { in: 0, hid: '' }); } delete this.pos[p]; this.say('go', { in: a ? 1 : 0 }, p); return; }
      case 'take': { const I = S['I:' + a]; if (!I || I.h || this.items(p).length >= 3) return this.items(p).length >= 3 && this.say('msg', { t: '세 개까지만 들 수 있습니다' }, p); if (I.v ? P.in : !near(I, 3.2)) return; if (I.gone) return; this.set('I:' + a, { k: I.k, u: I.u, on: I.on, w: I.w, h: p }); return; }
      case 'ret': { const I = S['I:' + a]; if (!I || I.h !== p || P.in) return; this.set('I:' + a, { k: I.k, u: I.u, w: I.w, h: 0, v: 1 }); return; }
      case 'put': { const I = S['I:' + a]; if (!I || I.h !== p || !P.in || !me) return; const q = Array.isArray(b) && b.every(Number.isFinite) && Math.hypot(b[0] - me.x, b[2] - me.z) < 4.5 ? { x: b[0], y: b[1], z: b[2], a: b[3] } : { ...me, a: me.yaw }; this.drop(p, 'I:' + a, q); if (o[3]) { this.say('throw', { k: I.k, x: q.x, y: q.y, z: q.z, p }); this.x.lure = { x: q.x, z: q.z, y: Math.round(q.y / 3.3) * 3.3, t: this.now }; } return; }
      case 'on': { const I = S['I:' + a]; if (!I || (I.h !== p && !(I.h === 0 && !I.v && near(I)))) return; this.mod('I:' + a, { on: b ? 1 : 0 }); return; }
      case 'use': return this.use(p, a, b);
      case 'door': { const d = this.nav.doors.find(d => d.id === a); if (!d || !near({ x: d.x, z: d.z, y: d.f * this.nav.FL, r: /^c\d$/.test(this.roomOf(me || d).id) ? 'c' + (d.f + 1) : d.r }, 3)) return; this.set('D:' + a, S['D:' + a] ? 0 : 1); this.say('door', { id: a, o: S['D:' + a], p }); return; }
      case 'sw': { const s = this.nav.m.sw.find(s => s.r === a); if (!s || !near({ x: s.x, z: s.z, y: s.f * this.nav.FL, r: s.r })) return; const on = !S['L:' + a]; this.set('L:' + a, on ? 1 : undefined); this.say('sw', { r: a, p }); if (on && S.br && this.nav.rooms.filter(r => S['L:' + r.id]).length > 6) { this.set('br', 0); this.say('trip'); } return; }
      case 'br': { const s = this.nav.m.brk[S.bk]; if (!near({ x: s.x, z: s.z, y: s.f * this.nav.FL, r: s.r })) return; if (!S.br && this.nav.rooms.filter(r => S['L:' + r.id]).length > 6) return this.say('msg', { t: '켜진 전등이 너무 많아 다시 떨어졌다' }, p); this.set('br', S.br ? 0 : 1); this.say('br', { on: S.br }); if (S.br && !this.x.brL) { this.x.brL = 1; this.set('BF', 1); this.log(`${n}: ${this.nm(s.r)}에서 배전반을 올렸다`); } return; }
      case 'tap': { const s = this.nav.m.tap.find(s => s.id === a); if (!s || !near({ x: s.x, z: s.z, y: s.f * this.nav.FL, r: s.r })) return; this.set('T:' + a, S['T:' + a] ? undefined : 1); return; }
      case 'hide': { const s = this.nav.m.hide.find(s => s.id === a); if (!s || !near({ x: s.x, z: s.z, y: s.f * this.nav.FL, r: s.r }) || this.pids(q => q.hid === a).length) return; this.mod('P:' + p, { hid: a }); if (S.H === 2 && this.now - (this.x.seenT[p] || -9) < 1.3) this.x.H.pull = { p, id: a }; return; }
      case 'unhide': return this.mod('P:' + p, { hid: '' });
      case 'answer': { if (this.x.callP !== p) return; this.x.callP = 0; if (a) { this.hurt(p, 15); this.say('ans', { p }); this.log(`${n}: 부르는 소리에 대답했다`); } return; }
      case 'cu': return this.curse(p, a, b);
    }
  }
  use(p, i, b) {
    const I = this.S['I:' + i], P = this.P(p), me = this.pos[p], x = this.x; if (!I || I.h !== p) return; const k = I.k, spend = () => { const u = I.u - 1; u > 0 ? this.mod('I:' + i, { u }) : this.set('I:' + i, { k, h: 0, v: 1, u: 0, gone: 1 }); };
    if (k === 'pill') { x.san[p] = Math.min(100, x.san[p] + 25); spend(); return this.say('pill', {}, p); } if (!P.in || !me) return;
    if (k === 'incense') { spend(); const d = D3(this.G, me), half = this.is('dueok') ? 45 : 90; this.say('smoke', { x: me.x, y: me.y, z: me.z }); if (this.S.H === 2) { if (d < 6) { x.H.blind = this.now + 5; x.H.tgt = 0; } x.calm = Math.max(x.calm, this.now + 5); } else if (d < 8 || this.roomOf(me).id === x.fr) { x.calm = this.now + half; this.log(`${P.n}: ${this.nm(this.roomOf(me).id)}에서 향을 피웠다`); } return; }
    if (k === 'beans') { spend(); const q = Array.isArray(b) && b.every(Number.isFinite) && Math.hypot(b[0] - me.x, b[2] - me.z) < 4 ? { x: b[0], z: b[2] } : me; this.set('B:' + this.id++, { x: r2(q.x), z: r2(q.z), y: r2(me.y), n: 0, a: 0 }); return this.say('beans', { x: q.x, y: me.y, z: q.z }); }
    if (k === 'radio') { if (this.now < (x.ask || 0)) return; x.ask = this.now + 4.2; const r = this.roomOf(me), ok = !this.lit(r.id) && this.has(3) && this.S.H === 0 && (r.id === this.roomOf(this.G).id ? D3(this.G, me) < 6 : D3(this.G, me) < 3.2) && R() < .42; this.say('voice', { i, p, q: Math.floor(R() * 4), dark: this.lit(r.id) ? 0 : 1, w: ok ? pick(WORDS) : '' }); if (ok) this.found(3, `${P.n}: ${r.name}에서 라디오가 대답했다`); }
  }
  found(e, t) { const f = this.x.fnd ||= {}; if (f[e]) return; f[e] = 1; this.log(t); }
  hurt(p, n) { const s = this.x.san; s[p] = Math.max(this.S.ph === 'prep' ? 50 : 0, (s[p] ?? 100) - n); }
  curse(p, a, b) {
    const S = this.S, C = S.CU, x = this.x, me = this.pos[p]; if (!me || Math.hypot(C.x - me.x, C.z - me.z) > 3.4 || S.H || S.ph === 'rep' || !this.nav.touch(me, C, this.open)) return; const nm = this.P(p).n;
    if (C.k === 'ouija') { if (a === 'end') { x.oui = 0; return; } if (a === 'cut') { if (x.oui) { x.oui = 0; this.log(`${nm}: 인사 없이 손을 뗐다`); this.hunt(true); } return; } x.oui = p; this.hurt(p, 15); this.log(`${nm}: 분신사바에게 물었다`); return this.say('oui', { q: a, a: a === 'room' ? this.nm(this.x.fr) : a === 'san' ? `평균 ${Math.round(this.avg())}` : pick(['가까이', '뒤에', '위에', '모두']) }, p); }
    if (C.k === 'doll') { if (x.pins >= 6) return; const i = x.pins++; this.hurt(p, 5); this.set('CU', { ...C, n: x.pins }); this.say('pin', { n: x.pins }); if (i === x.bad) { this.log(`${nm}: 짚인형의 마지막 바늘을 건드렸다`); return this.hunt(true); } this.act(true); return; }
    if (C.k === 'mirror') { if (a === 'on') { x.mir = p; this.say('mir', { r: this.x.fr }, p); } else x.mir = 0; }
  }
  avg() { const A = this.alive(); return A.length ? A.reduce((s, p) => s + this.x.san[p], 0) / A.length : 0; }
  begin() { this.set('ph', 'prep'); this.x.t = 0; this.x.log.forEach(l => l[0] = 0); this.log('현관문이 열렸다'); this.say('start'); }
  okCheck() { const L = this.pids(p => p.on); if (this.S.ph !== 'over' && this.S.ph !== 'ready' && L.length && L.every(p => this.P(p).ok)) this.finish(); }
  finish() {
    if (this.S.ph === 'over') return; const x = this.x, r = this.S.RP, g = GH[x.g], E = HAVE(x.g), ps = this.pids(), safe = ps.filter(p => this.P(p).st === 0), hit = r.e.filter(e => E.includes(e)).length, wrong = r.e.length - hit; this.set('H', 0);
    const sc = { g: r.g === x.g ? 500 : 0, e: Math.max(0, Math.min(3, hit) - wrong) * 50, h: r.h === x.g ? 150 : 0, s: Math.round(safe.length / Math.max(1, ps.length) * 200) }; this.log(r.g === x.g ? '정체를 밝혔다' : '정체를 밝히지 못했다');
    this.set('RES', { g: x.g, fr: x.fr, ev: x.ev, sc, tot: sc.g + sc.e + sc.h + sc.s, r, log: x.log, t: Math.round(x.t), safe: safe.length, all: ps.length, hunts: x.n.hunt, form: x.form }); this.set('ph', 'over'); this.set('GH', undefined);
  }
  /* ───── 온도 ───── */
  temps(first) { const o = {}; for (const r of this.nav.rooms) if (!r.st) o[r.id] = first ? r2(rr(9, 12)) : this.S.tp[r.id]; return o; }
  cool(dt) { const x = this.x, o = { ...this.S.tp }, fr = x.fr, low = this.has(1) ? -5 : 1.6; for (const r in o) { const base = 10.5 + (this.S.br && this.S['L:' + r] ? 1.5 : 0); if (r === fr) { const f = o[r] > 6 ? .075 : .045; o[r] = Math.max(low + .8 * Math.sin(this.now * .2), o[r] - f * dt); } else o[r] += Math.sign(base - o[r]) * Math.min(Math.abs(base - o[r]), .06 * dt); o[r] = r2(o[r]); } this.set('tp', o); }
  /* ───── 한 걸음 ───── */
  step(dt) {
    const x = this.x, S = this.S; if (S.ph === 'over') return; this.away(dt); if (S.ph === 'ready') { x.w0 = (x.w0 || 0) + dt; if (x.w0 > 150) this.begin(); return; } x.t += dt; const d = DIF[this.dif], t = x.t;
    if (S.ph === 'prep' && t >= d.prep) { this.set('ph', 'inv'); this.say('inv'); this.log('귀신이 깨어났다'); x.chk = t + 10; }
    if (S.ph === 'inv' && t >= d.prep + INV && !S.H) this.home('시간이 다 됐다'); if (S.ph === 'rep' && t >= x.repT) return this.finish();
    if (S.ph === 'rep') return; const A = this.alive(), I = this.inside(); if (!A.length && !S.H) { if (!this.pids(p => p.on && p.st === 1 && !p.rev).length || !x.solo) return this.home('모두 쓰러졌다'); }
    for (const p of I) { const q = this.pos[p]; if (!q) continue; if (!this.lit(this.roomOf(q).id)) this.hurt(p, d.dr * dt * (x.solo ? .5 : 1)); }
    if (x.mir) { this.hurt(x.mir, 7 * dt); if (!this.P(x.mir) || this.P(x.mir).st || S.H) x.mir = 0; else if (x.san[x.mir] <= 0 && S.ph === 'inv') { x.mir = 0; this.log('깨진 거울이 완전히 갈라졌다'); this.hunt(true); } }
    const ob = this.has(5) ? x.fr : undefined; if (S.OB !== ob) this.set('OB', ob); if ((x.tT += dt) > 2) { this.cool(x.tT); x.tT = 0; } for (const k in S) { if (k[1] !== ':') continue; if ((k[0] === 'E' && t > S[k].t + 20) || (k[0] === 'F' && t > S[k].t + 100)) this.set(k, undefined); }
    this.wet(dt); this.revive(dt); if (x.callP && t > x.callE) x.callP = 0;
    if (S.H) this.hunting(dt); else { if (!S.GH) this.roam(dt); this.habits(dt, I); if (S.ph === 'inv' && t > x.chk) { x.chk = t + 10; const a = this.avg(), th = GH[x.g].s.th; if (I.length && a <= th && t > x.calm && t > x.cool && R() < .25 - .17 * a / th + (x.solo ? .03 : 0)) this.hunt(); } }
    if ((x.sT += dt) > 1) { x.sT = 0; const o = {}; for (const p in x.san) o[p] = Math.round(x.san[p]); this.sn = o; }
  }
  home(t) { const x = this.x; if (this.S.ph === 'rep') return; this.log(t); this.set('H', 0); this.set('GH', undefined); this.set('ph', 'rep'); x.repT = x.t + REP; this.set('rt', REP); for (const p of this.pids(p => p.in)) { this.mod('P:' + p, { in: 0, hid: '' }); delete this.pos[p]; } this.say('home', { t }); }
  // 쓰러진 조원 곁(2.6m)에 4초 있으면 깨어난다. 움직여도, 추격 중이어도 된다. 자리를 비우면 천천히 줄어든다
  revive(dt) {
    const x = this.x; for (const p of this.pids(p => p.st === 1)) { const P = this.P(p), at = x.cap[p]; if (!at) continue; let v = at.v || 0; if (x.solo) { if (!this.S.H) v += dt; } else { const n = this.inside().some(q => this.pos[q] && D2(this.pos[q], at) < 2.6 && Math.abs(this.pos[q].y - at.y) < 1.6 && this.nav.touch(this.pos[q], at, this.open)); v = n ? v + dt : Math.max(0, v - dt * .3); } at.v = v; const s = Math.min(4, Math.floor(v)); if (s !== P.rv) this.mod('P:' + p, { rv: s }); if (v >= 4) { delete x.cap[p]; x.san[p] = Math.max(45, x.san[p]); this.mod('P:' + p, { st: 0, rev: 1, rv: 0 }); if (x.H) { x.H.blind = Math.max(x.H.blind || 0, this.now + 4); x.H.tgt = 0; x.H.last = null; } this.say('up', { p, x: at.x, y: at.y, z: at.z }); this.log(`${P.n}: 정신을 차렸다`); } }
  }
  catch(p) {
    const P = this.P(p), x = this.x, q = this.pos[p]; if (!P || P.st) return; for (const k of this.items(p)) this.drop(p, k); x.n.down++; const last = P.rev; if (last) this.mod('P:' + p, { st: 2, hid: '' }); else { this.mod('P:' + p, { st: 1, hid: '', rv: 0 }); x.cap[p] = { x: q.x, y: q.y, z: q.z, v: 0 }; } this.log(`${P.n}: ${this.nm(this.roomOf(q).id)}에서 ${last ? '다시 붙잡혔다' : '붙잡혀 쓰러졌다'}`); this.say('caught', { p, last: last ? 1 : 0 }); if (x.H) { x.H.pause = this.now + 3.2; x.H.tgt = 0; x.H.pull = null; x.H.last = null; }
  }
  /* ───── 평소의 귀신 ───── */
  roam(dt) {
    const x = this.x, G = this.G; if (this.x.stop > this.now) return; if (this.path.length) { const o = { x: G.x, z: G.z }; this.nav.walk(G, this.path, .85 * dt); this.trace(o); return; }
    if ((x.mv -= dt) > 0) return; x.mv = rr(4, 11); let id = x.fr; const out = this.roomOf(G).id !== x.fr; if (!out && R() < .16) id = 'c' + (this.nav.byId[x.fr].f + 1); const q = this.nav.rand(id); if (/^c/.test(id) && id.length < 3) { const L = this.nav.node[id].filter(([a, z]) => Math.hypot(a - G.x, z - G.z) < 6); if (L.length) [q.x, q.z] = pick(L); } this.path = this.nav.path(G, q);
  }
  trace(o) {      // 방울줄, 팥, 체
    const G = this.G, S = this.S, t = this.now; for (const k in S) {
      if (k[1] !== ':') continue; if (k[0] === 'I') { const I = S[k]; if (I.v || I.h || I.x == null) continue; if (I.k === 'bells' && D3(G, I) < .75 && t > (I.r || 0) + 3) { this.mod(k, { r: Math.round(t) }); this.say('ring', { x: I.x, y: I.y, z: I.z }); } if (I.k === 'sieve' && this.is('yagwang') && D3(G, I) < 2.4 && t > (this.x.sv || 0)) { this.x.sv = t + 40; this.x.stop = t + 8; this.say('sieve', { x: I.x, y: I.y, z: I.z }); this.log(`체 앞에서 구멍을 세느라 멈췄다 (${this.nm(this.roomOf(I).id)})`); } }
      else if (k[0] === 'B') { const B = S[k]; if (Math.abs(B.y - G.y) < 1 && D2(G, B) < .55 && t > (this.x.bt || 0)) { this.x.bt = t + .7; this.set(k, { ...B, n: B.n + 1, a: r2(G.yaw || 0) }); if (B.n === 1) this.say('step', { x: B.x, y: B.y, z: B.z }); } }
    }
  }
  emf(at, lv, e5 = .30) { const five = this.has(0) && R() < e5; this.set('E:' + this.id++, { x: r2(at.x), y: r2(at.y), z: r2(at.z), l: five ? 5 : lv, t: Math.round(this.now) }); if (five) this.found(0, `${this.nm(this.roomOf(at).id)}에 전자기 5단계가 남았다`); }
  print(at, w) { if (!this.has(2) || R() > .8) return; const low = this.is('saetani'); this.set('F:' + this.id++, { ...at, y: r2(at.y + (low ? .62 : 1.38) + rr(-.08, .08)), w, t: Math.round(this.now), s: Math.floor(R() * 2), a: r2(rr(-.4, .4)), l: low ? 1 : 0 }); this.found(2, `${this.nm(at.r)}에 손자국이 남았다`); }
  things(d = 3.4) {
    const G = this.G, S = this.S, m = this.nav.m, f = this.nav.floor(G.x, G.z, G.y), Y = f * this.nav.FL, L = []; const c = (o, r = d) => o.f === f && Math.hypot(o.x - G.x, o.z - G.z) < r, rm = this.roomOf(G).id;
    for (const o of m.doors) if (c(o, d + .6)) L.push(['door', o]); for (const o of m.sw) if (c(o, d + .6) && (o.r === rm || R() < .3)) L.push(['sw', o]); for (const o of m.throw) if (o.r === rm) L.push(['throw', o]); if (this.is('mul')) for (const o of m.tap) if (o.r === rm && !S['T:' + o.id]) L.push(['tap', o]); const r = this.nav.byId[rm]; if (r && !r.st && !/^c\d$/.test(rm)) L.push(['win', { x: r.x1, z: rr(r.z0 + 1, r.z1 - 1), y: Y, f, r: rm }]);
    for (const k in S) if (k[0] === 'I' && k[1] === ':') { const I = S[k]; if (!I.v && !I.h && I.x != null && D3(I, G) < d) L.push([I.k === 'book' ? 'book' : 'item', { ...I, id: k }]); } return L;
  }
  act(force) {
    const S = this.S, L = this.things(force ? 5 : 3.4), G = this.G, FL = this.nav.FL; if (!L.length) return; const bk = L.filter(l => l[0] === 'book' && !l[1].w); let [k, o] = bk.length && R() < (force ? .7 : .42) ? pick(bk) : pick(L); const y = (o.f ?? 0) * FL;
    if (k === 'book') { if (this.has(4) && R() < .72) { this.mod(o.id, { w: 1 + Math.floor(R() * 4) }); this.emf(o, 2); this.say('write', { x: o.x, y: o.y, z: o.z }); this.found(4, `${this.nm(this.roomOf(o).id)}의 공책에 글씨가 생겼다`); return; } k = 'item'; }
    if (k === 'door') { this.set('D:' + o.id, S['D:' + o.id] ? 0 : 1); const p = { x: o.x, y, z: o.z }; this.emf({ ...p, y: y + 1 }, 2); this.print({ x: o.x, y, z: r2(o.z + rr(-.2, .2)), r: o.r }, 'd:' + o.id); return this.say('gdoor', { id: o.id, o: S['D:' + o.id] }); }
    if (k === 'sw') { this.set('L:' + o.r, S['L:' + o.r] ? undefined : 1); this.emf({ x: o.x, y: y + 1.2, z: o.z }, 2); this.print({ x: o.x, y, z: r2(o.z + .16), r: o.r }, 's'); if (S.br && R() < .05) { this.set('br', 0); this.say('trip'); } return this.say('sw', { r: o.r }); }
    if (k === 'win') { this.print({ x: r2(o.x), y, z: r2(o.z), r: o.r }, 'w'); this.emf({ x: o.x, y: y + 1.4, z: o.z }, 2); return this.say('knock', { x: o.x, y: y + 1.4, z: o.z }); }
    if (k === 'tap') { this.set('T:' + o.id, 1); this.emf({ x: o.x, y: y + 1, z: o.z }, 2); this.log(`${this.nm(o.r)}의 수도꼭지를 틀었다`); return this.say('tap', { id: o.id }); }
    const n = this.is('dokkaebi') && R() < .6 ? 3 + Math.floor(R() * 3) : 1, T = k === 'throw' ? { x: o.x, y: y + o.y, z: o.z } : { x: o.x, y: o.y, z: o.z }; if (n > 1) this.found('d' + Math.floor(this.now / 60), `${this.nm(this.roomOf(G).id)}에서 물건 ${n}개를 한꺼번에 던졌다`); const fly = []; for (let i = 0; i < n; i++) { const a = rr(0, 6.28), l = rr(1.2, 2.6); fly.push([r2(T.x + rr(-.4, .4)), r2(T.y), r2(T.z + rr(-.4, .4)), r2(T.x + Math.cos(a) * l), r2(T.z + Math.sin(a) * l)]); }
    if (k === 'item') { const s = this.nav.snap(this.nav.floor(o.x, o.z, o.y), fly[0][3], fly[0][4]), [F, i, j] = this.nav.un(s), X = this.nav.cx(i), Z = this.nav.cz(j); fly[0][3] = r2(X); fly[0][4] = r2(Z); this.mod(o.id, { x: r2(X), z: r2(Z), y: r2(this.nav.y(X, Z, F)), a: r2(rr(0, 6)) }); } this.emf(T, 3); this.say('fly', { L: fly, k: k === 'item' ? o.k : '' });
  }
  near(G) { return this.inside().filter(p => this.pos[p]).map(p => [D3(this.pos[p], G), p]).sort((a, b) => a[0] - b[0]); }
  habits(dt, I) {
    const x = this.x, S = this.S, G = this.G, t = this.now, a = this.avg(); let r = GH[x.g].s.act * (1 + (100 - a) / 160) + (S.ph === 'inv' ? .15 : 0);
    if (this.is('mongdal')) { const N = this.near(G), P = I.map(p => this.pos[p]).filter(Boolean), all = P.length > 1 && P.every(p => D3(p, P[0]) < 6) && P.length === this.alive().length; r *= all ? .12 : N[0]?.[0] < 7 && P.filter(p => D3(p, this.pos[N[0][1]]) < 6).length === 1 ? 2.1 : .85; }
    if (I.length && (x.act -= dt * r) < 0) { x.act = rr(6, 13); this.act(); }
    if (this.x.g === GI.jangsan && t > x.mimT) { x.mimT = t + 120; const L = GH.map((g, i) => i).filter(i => i !== x.g && i !== x.mim); x.mim = pick(L); this.log(`${GH[x.mim].n} 흉내를 내기 시작했다`); }
    if (this.is('gaek') && (x.hop -= dt) < 0) { x.hop = 90; x.fr = pick(x.rooms.filter(r => r !== x.fr)); this.path = this.nav.path(G, this.nav.rand(x.fr)); this.log(`${this.nm(x.fr)}로 자리를 옮겼다`); }
    if (this.is('chang') && I.length && (x.call -= dt) < 0) { x.call = rr(55, 85); const L = I.filter(p => p !== x.callL), p = pick(L.length ? L : I); x.callP = p; x.callL = p; x.callE = t + 9; const q = this.pos[p], b = q ? { x: q.x + Math.sin(q.yaw) * 2.4, y: q.y + 1.5, z: q.z + Math.cos(q.yaw) * 2.4 } : G; this.say('call', { p, n: this.P(p).n, ...b }); this.log(`${this.P(p).n}의 이름을 불렀다`); }
    if (this.is('yagwang') && (x.steal -= dt) < 0) { x.steal = rr(55, 85); const K = Object.keys(S).filter(k => k[0] === 'I' && k[1] === ':' && !S[k].v && !S[k].h && S[k].x != null && S[k].k !== 'sieve' && !Object.keys(S).some(q => q[0] === 'I' && S[q].k === 'sieve' && S[q].x != null && !S[q].h && D3(S[q], S[k]) < 3.5)); if (K.length) { const k = pick(K), id = pick(x.rooms.filter(r => r !== this.roomOf(S[k]).id)), q = this.nav.rand(id); this.emf(S[k], 3); this.say('steal', { k: S[k].k, x: S[k].x, y: S[k].y, z: S[k].z }); this.log(`${TOOL[S[k].k].t}을(를) 훔쳐 ${this.nm(id)}에 숨겼다`.replace('을(를)', /[가-힣]$/.test(TOOL[S[k].k].t) && (TOOL[S[k].k].t.charCodeAt(TOOL[S[k].k].t.length - 1) - 0xAC00) % 28 ? '을' : '를')); this.mod(k, { x: r2(q.x), y: r2(q.y), z: r2(q.z) }); } }
    if (S.GH && x.bk?.length && t > x.bk[0]) { x.bk.shift(); const q = this.pos[x.maniP]; if (q && Math.abs(q.y - G.y) < 1) { const d = D2(q, G), f = Math.min(.5, Math.max(0, d - 1.7) / d), n = { x: G.x + (q.x - G.x) * f, y: G.y, z: G.z + (q.z - G.z) * f }; if (f > .08 && this.nav.see(G, n, this.open)) { G.x = n.x; G.z = n.z; G.yaw = Math.atan2(q.x - G.x, q.z - G.z); this.say('blink', { x: G.x, y: G.y, z: G.z }); } } }
    if (S.GH) { if (t > x.maniE) { this.set('GH', undefined); this.say('gone', { x: G.x, y: G.y, z: G.z }); } return; } if (S.ph === 'inv' && I.length && (x.mani -= dt * (1 + (100 - a) / 120)) < 0) { x.mani = rr(70, 130); this.appear(I); }
  }
  appear(I) {
    const p = pick(I), q = this.pos[p]; if (!q || this.P(p).hid) return; const f = this.nav.floor(q.x, q.z, q.y), rm = this.roomOf(q); let c = []; for (const id of [rm.id, 'c' + (f + 1)]) for (const [x, z] of this.nav.node[id] || []) { const d = Math.hypot(x - q.x, z - q.z); if (d > 3.2 && d < 11) c.push({ x, z, y: f * this.nav.FL }); } const G = this.G; let at = null; for (let i = 0; i < 24 && c.length; i++) { const k = pick(c); if (this.nav.see(q, k, this.open)) { at = k; break; } } if (!at) return;
    Object.assign(G, at); this.path = []; G.yaw = Math.atan2(q.x - G.x, q.z - G.z); { const l = rr(3, 5); this.x.maniE = this.now + l; this.x.maniP = p; this.x.bk = R() < .7 ? [this.now + l * .42, this.now + l * .74] : []; } this.set('GH', { m: 'stare' }); this.emf({ ...G, y: G.y + 1 }, 4); this.say('appear', { x: G.x, y: G.y, z: G.z }); for (const i of I) if (this.pos[i] && D3(this.pos[i], G) < 9 && this.nav.see(this.pos[i], G, this.open)) this.hurt(i, 10); this.log(`${this.nm(this.roomOf(G).id)}에 모습을 드러냈다`);
  }
  wet(dt) { const x = this.x; if ((x.wT = (x.wT || 0) + dt) < 5) return; x.wT = 0; const S = this.S, on = {}; for (const t of this.nav.m.tap) if (S['T:' + t.id]) on[t.r] = 1; x.wt ||= {}; for (const r in on) { x.wt[r] = Math.min(60, (x.wt[r] || 0) + 5); if (x.wt[r] >= 10) this.set('W:' + r, 1); } for (const r in x.wt) if (!on[r]) { x.wt[r] -= 2; if (x.wt[r] <= 0) { delete x.wt[r]; this.set('W:' + r, undefined); } } }
  /* ───── 추격 ───── */
  hunt(force) {
    const x = this.x, S = this.S, G = this.G; if (S.H || S.ph === 'rep' || S.ph === 'over' || S.ph === 'ready') return; const I = this.inside(); if (!I.length) return;
    if (!force) for (const k in S) if (k[0] === 'I' && k[1] === ':' && S[k].k === 'talis' && !S[k].v && !S[k].gone) { const q = S[k].h ? this.pos[S[k].h] : S[k]; if (q && q.x != null && D3(q, G) < 4) { this.set(k, { k: 'talis', h: 0, v: 1, u: 0, gone: 1 }); this.say('burn', { x: q.x, y: q.y, z: q.z }); this.log('부적이 타며 추격을 막았다'); x.cool = this.now + 25; return; } }
    this.set('GH', undefined); x.n.hunt++; let tg = 0; if (this.is('cheonyeo')) { tg = x.tgt && I.includes(x.tgt) ? x.tgt : pick(I); x.tgt = tg; } const d = DIF[this.dif], sh = GH[x.g].s.dur; x.H = { t0: this.now, on: this.now + d.warn, end: this.now + d.warn + d.dur * sh, see: 0, tgt: 0, only: tg, last: null, lt: 0, pt: 0, sc: 0, blind: 0, pause: 0 }; this.path = []; this.set('H', 1); this.say('warn'); this.log(`추격이 시작됐다 (${this.nm(this.roomOf(G).id)})`);
  }
  sense(p, h) {      // 0 모름, 1 소리, 2 봄
    const P = this.P(p), q = this.pos[p], G = this.G; if (!q || P.hid || P.st || !P.in) return 0; const d = D3(q, G), f = q.fl, run = q.v > 2.6; if (this.is('dalgyal')) return (run && d < 14) || (q.v > .5 && d < 7) ? 1 : 0; const see = d < 20 && this.nav.see(G, q, this.open); if (see && d < (f & 1 ? 20 : 11)) return 2; if ((run && d < 9) || (f & 1 && d < 5) || (f & 4 && d < 7)) return 1; return 0;
  }
  hunting(dt) {
    const x = this.x, h = x.H, S = this.S, G = this.G, t = this.now; if (!h) return this.set('H', 0); if (t < h.on) return; if (S.H === 1) { this.set('H', 2); this.set('GH', { m: 'scream' }); h.pause = t + 1.1; this.say('hunt', { x: G.x, y: G.y, z: G.z }); }
    if (t > h.end) { this.set('H', 0); this.set('GH', undefined); x.H = null; x.cool = t + DIF[this.dif].cd * GH[x.g].s.cd; x.chk = t + 10; Object.assign(G, this.nav.rand(x.fr)); this.path = []; this.say('safe'); return; }
    if (h.pull) { const { p, id } = h.pull, s = this.nav.m.hide.find(s => s.id === id); if (this.P(p)?.hid !== id) h.pull = null; else { h.last = { x: s.x, z: s.z, y: s.f * this.nav.FL }; h.lt = t; if (D3(G, h.last) < 1.7 && this.nav.touch(G, h.last, this.open, s.r)) { this.say('pull', { p }); this.catch(p); return; } } }
    if (t < h.pause || t < (x.stop || 0)) return this.gm(t < h.pause && !h.did ? 'scream' : 'stare'); h.did = 1; let best = 0, bd = 1e9, bs = 0; const I = this.inside(), pool = h.only && I.includes(h.only) ? [h.only] : I; if (t > h.blind) for (const p of pool) { const s = this.sense(p, h); if (!s) continue; const d = D3(this.pos[p], G) - (p === h.tgt ? 2 : 0) - (s === 2 ? 4 : 0); if (s === 2) x.seenT[p] = t; if (d < bd) { bd = d; best = p; bs = s; } }
    if (this.is('dokkaebi') && x.lure && t - x.lure.t < 5 && D3(x.lure, G) < 16) { best = 0; h.last = { ...x.lure }; h.lt = t; bs = 1; if (D2(x.lure, G) < .6) { h.pause = t + 2.5; x.lure = null; } }
    if (best) { const q = this.pos[best]; h.tgt = best; h.last = { x: q.x, y: q.y, z: q.z }; h.lt = t; if (bs === 2) h.see += dt; else h.see = Math.max(0, h.see - dt * .5); } else { if (t - h.lt > 1) h.tgt = 0; h.see = Math.max(0, h.see - dt * .4); }
    // 숨지 않은 사람은 눈에 안 보여도 기척을 따라 찾아간다. 어려울수록 자주, 정확하게
    if (!best && t > h.blind && (h.nose = (h.nose ?? 0) - dt) < 0 && !(h.lt && t - h.lt < ([5.5, 3.6, 2.2][this.dif] ?? 3.6))) { h.nose = [2.2, 1.4, .8][this.dif] ?? 1.4; const L = pool.filter(p => this.pos[p] && !this.P(p).hid && !(this.is('dalgyal') && this.pos[p].v < .3)).map(p => [D2(this.pos[p], G) + (Math.abs(this.pos[p].y - G.y) > 1.7 ? 12 : 0), p]).sort((a, b) => a[0] - b[0]); if (L.length) { const q = this.pos[L[0][1]], e = [2.2, 1.4, .7][this.dif] ?? 1.4, to = { x: q.x + rr(-e, e) * Math.min(1, L[0][0] / 7), y: q.y, z: q.z + rr(-e, e) * Math.min(1, L[0][0] / 7) }; h.look = 0; h.scent = 1; const w = this.nav.path(G, to); if (w.length) this.path = w; } else h.scent = 0; }
    // 눈앞에 붙어 있는데 알려 오지 않으면 여기서 붙잡힌 것으로 본다
    for (const p of pool) { const q = this.pos[p]; if (q && !this.P(p).hid && D3(q, G) < .62 && this.nav.see(G, q, this.open)) { if ((h.stuck = (h.stuck || 0) + dt) > 1.1) { h.stuck = 0; if (!this.is('dalgyal') || q.v > .3) this.catch(p); return; } } }
    const chase = !!h.last && t - h.lt < 6; const bv = [2.0, 2.15, 2.35][this.dif] ?? 2.15; let v = chase ? bv + Math.min(1, h.see / 13) * 1.15 : h.scent ? bv : 1.9; if (this.is('eoduk')) { const L = I.some(p => this.pos[p]?.fl & 2 && D3(this.pos[p], G) < 18); x.big = Math.max(0, Math.min(1, (x.big || 0) + (L ? dt * .35 : -dt * .5))); v *= L ? 1.10 + .30 * x.big : .68; } if (this.is('mul')) v = S['W:' + this.roomOf(G).id] ? 3.2 : 1.75; if (this.is('saetani')) v = Math.max(v, 2.6);
    if ((h.pt -= dt) < 0) { h.pt = .35; let to = null; if (chase) to = h.last; if (to) this.path = this.nav.path(G, to); }
    if (!this.path.length) { if (chase && D2(G, h.last) < .5) { h.last = null; h.sc = 0; } if ((!chase || !h.last) && !(h.scent && h.nose > 0 && h.nose < .4)) { const f = this.nav.floor(G.x, G.z, G.y), H = this.nav.m.hide.filter(s => s.f === f && Math.hypot(s.x - G.x, s.z - G.z) < 11); if (h.sc++ < 2 && H.length && R() < .6) { const s = x.found && R() < .5 ? x.found : pick(H); this.path = this.nav.path(G, { x: s.x, z: s.z, y: s.f * this.nav.FL }); h.look = s.id; } else { h.look = 0; const ids = Object.keys(this.nav.node).filter(i => this.nav.byId[i].f === f || R() < .15), N = this.near(G)[0], id = N && R() < .5 ? this.roomOf(this.pos[N[1]]).id : pick(ids); this.path = this.nav.path(G, this.nav.rand(this.nav.node[id]?.length ? id : pick(ids))); } } }
    const o = { x: G.x, z: G.z }; v *= GH[x.g].s.v; this.nav.walk(G, this.path, v * dt); this.trace(o); if (h.look && !this.path.length) { const s = this.nav.m.hide.find(s => s.id === h.look), P = this.pids(p => p.hid === h.look)[0]; h.pause = t + 1.4; if (P && R() < .22) { x.found = s; this.say('pull', { p: P }); this.catch(P); } h.look = 0; }
    for (const d of this.nav.doors) if (!S['D:' + d.id] && Math.hypot(d.x - G.x, d.z - G.z) < .7 && d.f === this.nav.floor(G.x, G.z, G.y)) { this.set('D:' + d.id, 1); this.say('slam', { id: d.id }); } this.gm(chase && h.tgt ? 'chase' : 'walk'); this.G.v = v;
  }
  gm(m) { if (this.S.GH?.m !== m || Math.abs((this.S.GH.b || 0) - (this.x.big || 0)) > .15) this.set('GH', { m, b: this.is('eoduk') ? r2(this.x.big || 0) : 0 }); }
  ghost() { return this.S.GH ? [r2(this.G.x), r2(this.G.y), r2(this.G.z), r2(this.G.yaw || 0)] : 0; }
  // 바뀐 칸만 꺼낸다
  flush() { if (!this.dirty.size) return null; const o = {}; for (const k of this.dirty) o[k] = this.S[k] ?? null; this.dirty.clear(); return o; }
}
