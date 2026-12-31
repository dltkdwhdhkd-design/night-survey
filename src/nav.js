// 건물 안의 자리 계산 : 벽과 가구, 계단 높이, 시야, 길 찾기. 방장과 참가자가 같은 것을 쓴다
export const CELL = .25;
export class Nav {
  constructor(map) {
    this.m = map; const [x0, x1, xa, xb] = map.X; Object.assign(this, { x0, x1, xa, xb, sx0: map.SX[0], sx1: map.SX[1], FL: map.FL, zl: map.L / 2 });
    this.st = map.stairs; this.cols = map.cols.map(L => L.map(c => ({ x0: c[0], z0: c[1], x1: c[2], z1: c[3], h: c[4], win: c[6] === 1 })));
    for (const s of this.st) for (const f of [0, 1]) this.cols[f].push({ x0: xb, z0: s.z0 - .2, x1: xb + .4, z1: s.z1 + .2, h: 9 });
    this.nx = Math.ceil((xb - x0) / CELL); this.nz = Math.ceil(map.L / CELL); this.doors = map.doors; this.rooms = map.rooms; this.byId = {}; for (const r of map.rooms) this.byId[r.id] ??= r;
    this.solid = [0, 1].map(f => { const a = new Uint8Array(this.nx * this.nz); for (let j = 0; j < this.nz; j++) for (let i = 0; i < this.nx; i++) { const x = this.cx(i), z = this.cz(j); a[j * this.nx + i] = this.hit(f, x, z, .20) ? 1 : 0; } return a; });
    this.node = {}; for (const r of map.rooms) if (!r.st) { const L = []; for (let j = 0; j < this.nz; j++) for (let i = 0; i < this.nx; i++) { const x = this.cx(i), z = this.cz(j); if (x > r.x0 + .25 && x < r.x1 - .25 && z > r.z0 + .3 && z < r.z1 - .3 && !this.solid[r.f][j * this.nx + i]) L.push([x, z]); } this.node[r.id] = L; }
    // 문에서 갈 수 있는 칸만 남긴다 (가구에 갇힌 자리 빼기)
    const reach = this.reach = this.flood(0, 0, 0); for (const id in this.node) this.node[id] = this.node[id].filter(([x, z]) => reach.has(this.key(this.byId[id].f, x, z)));
  }
  cx(i) { return this.x0 + (i + .5) * CELL; } cz(j) { return -this.zl + (j + .5) * CELL; }
  shaft(x, z) { if (x < this.sx0) return null; for (const s of this.st) if (z > s.z0 - .06 && z < s.z1 + .06) return s; return null; }
  // 계단 앞마당까지 포함한 층. y 는 지금 높이
  floor(x, z, y) { const s = this.shaft(x, z); return s ? (z < s.mid ? 0 : 1) : y > this.FL / 2 ? 1 : 0; }
  y(x, z, f) { const s = this.shaft(x, z); if (!s) return f * this.FL; const t = Math.min(1, Math.max(0, (x - this.sx0) / (this.sx1 - this.sx0))) * this.FL / 2; return (x < this.sx1 ? !f : z < s.mid) ? t : this.FL - t; }
  hit(f, x, z, r, lo = .3) { for (const c of this.cols[f]) if (c.h > lo && x > c.x0 - r && x < c.x1 + r && z > c.z0 - r && z < c.z1 + r) return c; return null; }
  room(x, z, y) { const f = y > this.FL / 2 ? 1 : 0; for (const r of this.rooms) if ((r.f === f || r.st) && x > r.x0 - .001 && x <= r.x1 + .3 && z >= r.z0 && z < r.z1 && (!r.st || r.f === f)) { if (/^c\d$/.test(r.id) && x > this.x1 + .08) continue; return r; } return this.byId['c' + (f + 1)]; }
  // 닫힌 문 자리
  doorBox(d) { return { x0: d.x - .05, x1: d.x + .05, z0: d.z - .5, z1: d.z + .5, h: 2.1 }; }
  // 사람 움직임 : p{x,y,z} 를 벽에서 밀어낸다
  slide(p, r, open) {
    for (let n = 0; n < 3; n++) {
      const s = this.shaft(p.x, p.z), f = this.floor(p.x, p.z, p.y); const L = this.cols[f];
      const push = (c, rr = r) => { const qx = Math.min(c.x1, Math.max(c.x0, p.x)), qz = Math.min(c.z1, Math.max(c.z0, p.z)), dx = p.x - qx, dz = p.z - qz, d = Math.hypot(dx, dz); if (d >= rr) return; if (d > 1e-5) { p.x = qx + dx / d * rr; p.z = qz + dz / d * rr; } else { const a = [p.x - c.x0, c.x1 - p.x, p.z - c.z0, c.z1 - p.z], k = a.indexOf(Math.min(...a)); if (k === 0) p.x = c.x0 - rr; else if (k === 1) p.x = c.x1 + rr; else if (k === 2) p.z = c.z0 - rr; else p.z = c.z1 + rr; } };
      for (const c of L) if (c.h > .3 && p.x > c.x0 - 1 && p.x < c.x1 + 1 && p.z > c.z0 - 1 && p.z < c.z1 + 1) push(c);
      for (const d of this.doors) if (d.f === f && !open(d.id) && Math.abs(p.z - d.z) < 1.2 && Math.abs(p.x - d.x) < .8) push(this.doorBox(d));
      for (const q of this.st) if (p.z > q.z0 - .5 && p.z < q.z1 + .5 && p.x > this.sx0 - 1) { push({ x0: this.sx0, x1: this.sx1 + .04, z0: q.mid - .05, z1: q.mid + .05 }, r * .8); if (!s) push(f ? { x0: this.sx0, x1: this.sx1, z0: q.z0, z1: q.mid } : { x0: this.sx0, x1: this.sx1, z0: q.mid, z1: q.z1 }); }
    }
    p.y = this.y(p.x, p.z, this.floor(p.x, p.z, p.y)); return p;
  }
  // 손이 닿나 : 같은 방이거나 사이가 트여야 한다. 벽 너머 것은 만질 수 없다
  touch(p, q, open, r) { const a = this.room(p.x, p.z, p.y).id; return a === (r || this.room(q.x, q.z, q.y).id) || this.see(p, q, open, 1); }
  // 두 점 사이가 트였나. 창은 볼 수 있고 문은 열려야 보인다
  see(a, b, open, hand) {
    const fa = this.floor(a.x, a.z, a.y), fb = this.floor(b.x, b.z, b.y), sa = this.shaft(a.x, a.z), sb = this.shaft(b.x, b.z); if (Math.abs(a.y - b.y) > 2.2 || (fa !== fb && !(sa && sa === sb))) return false;
    const cut = c => { let t0 = 0, t1 = 1; for (const [p, d, l, h] of [[a.x, b.x - a.x, c.x0, c.x1], [a.z, b.z - a.z, c.z0, c.z1]]) { if (Math.abs(d) < 1e-9) { if (p < l || p > h) return false; } else { let u = (l - p) / d, v = (h - p) / d; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) return false; } } return true; };
    for (const c of this.cols[fa]) if (c.h > 1.45 && (hand || !c.win) && cut(c)) return false; for (const d of this.doors) if (d.f === fa && !open(d.id) && cut(this.doorBox(d))) return false;
    if (sa && sa === sb && fa !== fb && cut({ x0: this.sx0, x1: this.sx1, z0: sa.mid - .04, z1: sa.mid + .04 })) return false; return true;
  }
  /* ---------- 길 찾기 ---------- */
  ij(x, z) { return [Math.min(this.nx - 1, Math.max(0, Math.floor((x - this.x0) / CELL))), Math.min(this.nz - 1, Math.max(0, Math.floor((z + this.zl) / CELL)))]; }
  key(f, x, z) { const [i, j] = this.ij(x, z), s = this.shaft(this.cx(i), this.cz(j)); if (s) f = this.cz(j) < s.mid ? 0 : 1; return (f * this.nz + j) * this.nx + i; }
  un(k) { const i = k % this.nx, r = (k - i) / this.nx, f = r >= this.nz ? 1 : 0; return [f, i, r - f * this.nz]; }
  *near(k) {
    const [f, i, j] = this.un(k), x = this.cx(i), z = this.cz(j), s = this.shaft(x, z);
    for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) {
      if (!a && !b) continue; const I = i + a, J = j + b; if (I < 0 || J < 0 || I >= this.nx || J >= this.nz) continue; const X = this.cx(I), Z = this.cz(J), q = this.shaft(X, Z); let F = f;
      if (q) { const lane = Z < q.mid ? 0 : 1; if (s) { if (lane !== f && (x < this.sx1 + .1 || X < this.sx1 + .1)) continue; } else if (lane !== f) continue; F = lane; if (Math.abs(Z - q.mid) < .16 && X < this.sx1 + .1) continue; }
      if (this.solid[F][J * this.nx + I]) continue; if (a && b && (this.solid[F][j * this.nx + I] || this.solid[F][J * this.nx + i])) continue; yield [(F * this.nz + J) * this.nx + I, a && b ? 1.4142 : 1];
    }
  }
  flood(f, x, z) { const s = this.key(f, x, z), S = new Set([s]), q = [s]; while (q.length) for (const [n] of this.near(q.pop())) if (!S.has(n)) { S.add(n); q.push(n); } return S; }
  snap(f, x, z) { const k = this.key(f, x, z), [F, i, j] = this.un(k); if (this.reach.has(k)) return k; let b = -1, m = 1e9; const y = F * this.FL, rm = this.room(x, z, y).id; for (let a = -5; a < 6; a++) for (let c = -5; c < 6; c++) { const I = i + a, J = j + c; if (I < 0 || J < 0 || I >= this.nx || J >= this.nz || !this.reach.has((F * this.nz + J) * this.nx + I)) continue; const d = a * a + c * c + (this.room(this.cx(I), this.cz(J), y).id === rm ? 0 : 99); if (d < m) { m = d; b = (F * this.nz + J) * this.nx + I; } } return b < 0 ? k : b; }
  path(a, b) {      // a, b {x,y,z} → 지나갈 점 [[x,z,f]…]
    const s = this.snap(this.floor(a.x, a.z, a.y), a.x, a.z), g = this.snap(this.floor(b.x, b.z, b.y), b.x, b.z), N = this.nx * this.nz * 2; const G = this._g ||= new Float32Array(N), P = this._p ||= new Int32Array(N), T = this._t ||= new Uint32Array(N); const tick = this._n = (this._n || 0) + 1;
    const [gf, gi, gj] = this.un(g), h = k => { const [f, i, j] = this.un(k); if (f === gf) return Math.hypot(i - gi, j - gj); let m = 1e9; for (const st of this.st) { const [si, sj] = this.ij(this.sx1, st.mid); m = Math.min(m, Math.hypot(i - si, j - sj) + Math.hypot(gi - si, gj - sj)); } return m; };
    const H = [[h(s), s]]; G[s] = 0; P[s] = -1; T[s] = tick; const up = e => { let i = H.push(e) - 1; while (i) { const p = (i - 1) >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p; } }, pop = () => { const r = H[0], l = H.pop(); if (H.length) { H[0] = l; let i = 0; for (; ;) { let c = 2 * i + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[i][0] <= H[c][0]) break; [H[c], H[i]] = [H[i], H[c]]; i = c; } } return r; };
    const done = this._d ||= new Uint32Array(N); let ok = false; while (H.length) { const [, k] = pop(); if (done[k] === tick) continue; done[k] = tick; if (k === g) { ok = true; break; } for (const [n, w] of this.near(k)) { const c = G[k] + w; if (T[n] !== tick || c < G[n]) { T[n] = tick; G[n] = c; P[n] = k; up([c + h(n), n]); } } }
    if (!ok) return []; const L = []; for (let k = g; k !== -1; k = P[k]) { const [f, i, j] = this.un(k); L.push([this.cx(i), this.cz(j), f]); } L.reverse(); return L.length > 1 ? L.slice(1) : L;
  }
  // 길을 따라 d 만큼 나아간다. 여럿이 곧게 보이면 모서리를 줄인다
  walk(p, L, d) { let i = 0; while (d > 0 && L.length) { while (L.length > 2 && i++ < 3 && this.clear(p, L[1])) L.shift(); const [x, z, f] = L[0], dx = x - p.x, dz = z - p.z, l = Math.hypot(dx, dz); if (l <= d) { p.x = x; p.z = z; d -= l; L.shift(); } else { p.x += dx / l * d; p.z += dz / l * d; p.yaw = Math.atan2(dx, dz); d = 0; } p.y = this.y(p.x, p.z, f); } return p; }
  clear(p, [x, z, f]) { const g = this.floor(p.x, p.z, p.y); if (g !== f || this.shaft(p.x, p.z) || this.shaft(x, z)) return false; const n = Math.ceil(Math.hypot(x - p.x, z - p.z) / .12); for (let i = 1; i <= n; i++) if (this.hit(f, p.x + (x - p.x) * i / n, p.z + (z - p.z) * i / n, .20)) return false; return true; }
  rand(id, rnd = Math.random) { const L = this.node[id], r = this.byId[id]; const [x, z] = L[Math.floor(rnd() * L.length)]; return { x, z, y: r.f * this.FL }; }
}
