// 소리 : 겹쳐 도는 음악, 바탕 소리, 자리에서 나는 소리
const MUS = { out: 'bgm_out', in: 'bgm_in', tension: 'bgm_tension', chase: 'bgm_chase' };
export class Sound {
  constructor(base = './sound/') { this.base = base; this.buf = new Map(); this.loops = {}; this.want = {}; this.on = true; this.last = {}; this.q = fetch(base + 'sounds.json').then(r => r.json()).then(j => this.meta = j).catch(() => this.meta = {}); }
  get ready() { return !!this.ctx && this.ctx.state === 'running'; }
  unlock() {            // 브라우저는 손을 댄 뒤에야 소리를 허락한다
    if (!this.ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.ctx = new C(); this.master = c.createGain(); const l = c.createDynamicsCompressor(); l.threshold.value = -9; l.ratio.value = 8; l.attack.value = .003; l.release.value = .22; this.master.gain.value = this.on ? 1 : 0; this.master.connect(l).connect(c.destination); this.fx = c.createGain(); this.mus = c.createGain(); this.mus.gain.value = .9; this.fx.connect(this.master); this.mus.connect(this.master); }
    if (this.ctx.state !== 'running') this.ctx.resume?.().catch(() => {});
  }
  setOn(v) { this.on = v; if (this.master) this.master.gain.setTargetAtTime(v ? 1 : 0, this.ctx.currentTime, .08); }
  async get(n) { if (!this.buf.has(n)) this.buf.set(n, fetch(this.base + n + '.mp3').then(r => { if (!r.ok) throw Error(n); return r.arrayBuffer(); }).then(b => new Promise((ok, no) => this.ctx.decodeAudioData(b, ok, no))).catch(e => { this.buf.delete(n); throw e; })); return this.buf.get(n); }
  async preload(ns) { await this.q; if (this.ctx) await Promise.allSettled(ns.flatMap(n => this.names(n)).map(n => this.get(n))); }
  names(k) { return this.meta[k] ? [k] : Object.keys(this.meta).filter(n => n.startsWith(k) && /^\d+$/.test(n.slice(k.length))); }
  // 이어 도는 소리 : 크기만 정하면 부드럽게 켜지고 꺼진다
  loop(n, vol, t = 1.2, rate = 1) {
    this.want[n] = vol; if (!this.ctx) return; const L = this.loops[n], now = this.ctx.currentTime;
    if (L) { if (L.g) { L.g.gain.setTargetAtTime(vol, now, t / 3); L.s.playbackRate.setTargetAtTime(rate, now, .3); } return; } if (vol <= 0) return;
    this.loops[n] = {}; this.q.then(() => this.get(n)).then(b => { const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; s.loop = true; s.loopStart = .15; s.loopEnd = .15 + this.meta[n].len; g.gain.value = 0; s.connect(g).connect(MUS_SET.has(n) ? this.mus : this.fx); s.start(0, .15); this.loops[n] = { s, g }; this.loop(n, this.want[n], t, rate); }).catch(() => { delete this.loops[n]; });
  }
  music(w, t = 2.4) { for (const k in MUS) this.loop(MUS[k], w[k] || 0, t); }
  sync() { for (const n in this.want) if (!this.loops[n]) this.loop(n, this.want[n]); }
  // 한 번 나는 소리. pos 를 주면 그 자리에서 들린다
  async play(k, { pos, vol = 1, rate = 1, ref = 1.6, roll = 1.1, delay = 0 } = {}) {
    if (!this.ready || !this.on) return; await this.q; const ns = this.names(k); if (!ns.length) return; let n = ns[Math.random() * ns.length | 0]; if (ns.length > 1 && n === this.last[k]) n = ns[(ns.indexOf(n) + 1) % ns.length]; this.last[k] = n; const t0 = performance.now(); let b; try { b = await this.get(n); } catch { return; } if (performance.now() - t0 > 700) return;
    const c = this.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = vol; s.connect(g);
    if (pos) { const p = c.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = roll; p.maxDistance = 60; if (p.positionX) { p.positionX.value = pos.x; p.positionY.value = pos.y; p.positionZ.value = pos.z; } else p.setPosition(pos.x, pos.y, pos.z); g.connect(p).connect(this.fx); s.onended = () => p.disconnect(); this.lastPan = p; } else g.connect(this.fx);
    s.start(c.currentTime + delay); return s;
  }
  // 자리에서 이어 나는 소리 (물, 라디오 잡음, 형광등)
  emit(id, n, pos, vol, ref = 1.2) {
    this.em ||= {}; let E = this.em[id]; if (!vol) { if (E?.g) { const { s, g, p } = E; g.gain.setTargetAtTime(0, this.ctx.currentTime, .08); setTimeout(() => { try { s.stop(); } catch { } p.disconnect(); }, 500); } delete this.em[id]; return; } if (!this.ready) return;
    if (!E) { E = this.em[id] = {}; this.q.then(() => this.get(n)).then(b => { if (this.em[id] !== E) return; const c = this.ctx, s = c.createBufferSource(), g = c.createGain(), p = c.createPanner(); s.buffer = b; s.loop = true; s.loopStart = .15; s.loopEnd = .15 + this.meta[n].len; g.gain.value = 0; p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = 1.4; s.connect(g).connect(p).connect(this.fx); s.start(0, .15 + Math.random() * this.meta[n].len * .5); Object.assign(E, { s, g, p }); this.emit(id, n, pos, vol, ref); }).catch(() => { if (this.em[id] === E) delete this.em[id]; }); return; }
    if (E.g) { const t = this.ctx.currentTime; E.g.gain.setTargetAtTime(vol, t, .12); const p = E.p; if (p.positionX) { p.positionX.value = pos.x; p.positionY.value = pos.y; p.positionZ.value = pos.z; } else p.setPosition(pos.x, pos.y, pos.z); }
  }
  listen(cam) { if (!this.ctx) return; const l = this.ctx.listener, e = cam.matrixWorld.elements, f = [-e[8], -e[9], -e[10]], u = [e[4], e[5], e[6]], p = [e[12], e[13], e[14]]; if (l.positionX) { const t = this.ctx.currentTime, s = (a, v) => a.setTargetAtTime(v, t, .02); s(l.positionX, p[0]); s(l.positionY, p[1]); s(l.positionZ, p[2]); s(l.forwardX, f[0]); s(l.forwardY, f[1]); s(l.forwardZ, f[2]); s(l.upX, u[0]); s(l.upY, u[1]); s(l.upZ, u[2]); } else { l.setPosition(...p); l.setOrientation(...f, ...u); } }
}
const MUS_SET = new Set(Object.values(MUS));
export function soundButton(snd, el, note) {          // 첫 손길에 켜고, 단추로 끄고 켠다
  const wake = () => { snd.unlock(); const ok = () => { if (snd.ctx?.state === 'running') { snd.sync(); note?.remove(); for (const e of ['pointerdown', 'pointerup', 'keydown', 'touchend']) removeEventListener(e, wake, true); } }; ok(); setTimeout(ok, 120); setTimeout(ok, 500); }; for (const e of ['pointerdown', 'pointerup', 'keydown', 'touchend']) addEventListener(e, wake, true);
  el.onclick = () => { snd.setOn(!snd.on); el.setAttribute('aria-pressed', snd.on); }; document.addEventListener('visibilitychange', () => { if (!snd.ctx) return; document.hidden ? snd.ctx.suspend() : snd.ctx.resume(); });
}
