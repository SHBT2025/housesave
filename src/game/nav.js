// Grid navigation + stair routing shared by guests, zombies and the cat.
// A floor is rasterised into 0.25 m cells from its own colliders / pools; the stairwell is served by explicit 3D routes.
import { STAIR } from './stairs.js';

const CELL = 0.25;
const X0 = -18.5, X1 = 18.5, Z0 = -11.5;
const SQ2 = 1.41421356;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

export class GridNav {
  constructor(fi, r = 0.2) {
    this.fi = fi;
    this.r = r;
    const zMax = fi.floor.id === '1F' ? 30.25 : 11.5;
    this.nx = Math.max(1, Math.floor((X1 - X0) / CELL));
    this.nz = Math.max(1, Math.floor((zMax - Z0) / CELL));
    const N = (this.N = this.nx * this.nz);
    const bl = (this.blocked = new Uint8Array(N));
    for (const b of fi.cs.boxes) {
      if (b.y1 < 0.25 || b.y0 > 1.7) continue; // low / overhead pieces never block a walking guest
      this._block(b.x0 - r, b.x1 + r, b.z0 - r, b.z1 + r);
    }
    for (const p of fi.floor.pools || []) this._block(p.x0 - r, p.x1 + r, p.z0 - r, p.z1 + r);
    // the switchback stairwell is excluded: agents use explicit stair legs instead of walking through it on the grid
    this._block(-18.6, -12.18, -2.2, 2.2);
    this.g = new Float32Array(N);
    this.came = new Int32Array(N);
    this.seen = new Int32Array(N);
    this.closed = new Int32Array(N);
    this.gen = 0;
    this.hN = [];
    this.hF = [];
  }

  _block(x0, x1, z0, z1) {
    const i0 = clamp(Math.ceil((x0 - X0) / CELL - 0.5), 0, this.nx - 1);
    const i1 = clamp(Math.floor((x1 - X0) / CELL - 0.5), -1, this.nx - 1);
    const j0 = clamp(Math.ceil((z0 - Z0) / CELL - 0.5), 0, this.nz - 1);
    const j1 = clamp(Math.floor((z1 - Z0) / CELL - 0.5), -1, this.nz - 1);
    for (let j = j0; j <= j1; j++) {
      const row = j * this.nx;
      for (let i = i0; i <= i1; i++) this.blocked[row + i] = 1;
    }
  }

  _cx(i) { return X0 + (i + 0.5) * CELL; }
  _cz(j) { return Z0 + (j + 0.5) * CELL; }
  _ci(x) { return clamp(Math.floor((x - X0) / CELL), 0, this.nx - 1); }
  _cj(z) { return clamp(Math.floor((z - Z0) / CELL), 0, this.nz - 1); }

  free(x, z) {
    if (x < X0 || x > X0 + this.nx * CELL || z < Z0 || z > Z0 + this.nz * CELL) return false;
    const i = this._ci(x), j = this._cj(z);
    return !this.blocked[j * this.nx + i];
  }

  nearestFree(x, z, maxR = 24) {
    const ci = this._ci(x), cj = this._cj(z);
    if (!this.blocked[cj * this.nx + ci]) return [x, z];
    for (let rad = 1; rad <= maxR; rad++) {
      let best = null, bd = 1e9;
      for (let j = cj - rad; j <= cj + rad; j++) {
        if (j < 0 || j >= this.nz) continue;
        for (let i = ci - rad; i <= ci + rad; i++) {
          if (i < 0 || i >= this.nx) continue;
          if (Math.abs(i - ci) !== rad && Math.abs(j - cj) !== rad) continue;
          if (this.blocked[j * this.nx + i]) continue;
          const px = this._cx(i), pz = this._cz(j);
          const d = (px - x) * (px - x) + (pz - z) * (pz - z);
          if (d < bd) { bd = d; best = [px, pz]; }
        }
      }
      if (best) return best;
    }
    return null;
  }

  hasLOS(ax, az, bx, bz) {
    const d = Math.hypot(bx - ax, bz - az);
    const n = Math.max(1, Math.ceil(d / 0.12));
    for (let k = 0; k <= n; k++) {
      const t = k / n;
      if (!this.free(ax + (bx - ax) * t, az + (bz - az) * t)) return false;
    }
    return true;
  }

  /** A* path on the walk grid: array of [x,z] waypoints (start excluded, target included) */
  findPath(ax, az, bx, bz) {
    const out0 = [[bx, bz]];
    if (!this.free(ax, az)) {
      const p = this.nearestFree(ax, az);
      if (!p) return out0;
      ax = p[0]; az = p[1];
    }
    if (!this.free(bx, bz)) {
      const p = this.nearestFree(bx, bz);
      if (!p) return [[ax, az]];
      bx = p[0]; bz = p[1];
    }
    if (this.hasLOS(ax, az, bx, bz)) return [[bx, bz]];

    const nx = this.nx, nz = this.nz, blocked = this.blocked;
    const si = this._ci(ax), sj = this._cj(az), ti = this._ci(bx), tj = this._cj(bz);
    const start = sj * nx + si, goal = tj * nx + ti;
    const gen = ++this.gen;
    const g = this.g, came = this.came, seen = this.seen, closed = this.closed;
    const hN = this.hN, hF = this.hF;
    hN.length = 0; hF.length = 0;
    const push = (node, f) => {
      let k = hN.length;
      hN.push(node); hF.push(f);
      while (k > 0) {
        const p = (k - 1) >> 1;
        if (hF[p] <= hF[k]) break;
        const tn = hN[p]; hN[p] = hN[k]; hN[k] = tn;
        const tf = hF[p]; hF[p] = hF[k]; hF[k] = tf;
        k = p;
      }
    };
    const pop = () => {
      const top = hN[0];
      const ln = hN.pop(), lf = hF.pop();
      if (hN.length) {
        hN[0] = ln; hF[0] = lf;
        let k = 0;
        for (;;) {
          const l = k * 2 + 1, r = l + 1;
          let m = k;
          if (l < hN.length && hF[l] < hF[m]) m = l;
          if (r < hN.length && hF[r] < hF[m]) m = r;
          if (m === k) break;
          const tn = hN[m]; hN[m] = hN[k]; hN[k] = tn;
          const tf = hF[m]; hF[m] = hF[k]; hF[k] = tf;
          k = m;
        }
      }
      return top;
    };
    const oct = (i, j) => {
      const dx = Math.abs(i - ti), dz = Math.abs(j - tj);
      return dx > dz ? dx + (SQ2 - 1) * dz : dz + (SQ2 - 1) * dx;
    };
    g[start] = 0; came[start] = -1; seen[start] = gen;
    push(start, oct(si, sj));
    let found = false;
    let guard = 0;
    while (hN.length && guard++ < 60000) {
      const cur = pop();
      if (closed[cur] === gen) continue;
      closed[cur] = gen;
      if (cur === goal) { found = true; break; }
      const ci = cur % nx, cj = (cur - ci) / nx;
      for (let dj = -1; dj <= 1; dj++) {
        for (let di = -1; di <= 1; di++) {
          if (!di && !dj) continue;
          const ni = ci + di, nj = cj + dj;
          if (ni < 0 || ni >= nx || nj < 0 || nj >= nz) continue;
          const nb = nj * nx + ni;
          if (blocked[nb]) continue;
          if (di && dj) { if (blocked[cj * nx + ni] || blocked[nj * nx + ci]) continue; }
          if (closed[nb] === gen) continue;
          const ng = g[cur] + (di && dj ? SQ2 : 1);
          if (seen[nb] === gen && ng >= g[nb]) continue;
          seen[nb] = gen; g[nb] = ng; came[nb] = cur;
          push(nb, ng + oct(ni, nj));
        }
      }
    }
    if (!found) return [[bx, bz]];
    const cells = [];
    for (let cur = goal; cur !== -1; cur = came[cur]) cells.push(cur);
    cells.reverse();
    const pts = [[ax, az]];
    for (let k = 1; k < cells.length; k++) {
      const c = cells[k];
      pts.push([this._cx(c % nx), this._cz((c - (c % nx)) / nx)]);
    }
    pts[pts.length - 1] = [bx, bz];
    // string-pull: greedy longest visible shortcut
    const out = [];
    let i = 0;
    while (i < pts.length - 1) {
      let k = Math.min(pts.length - 1, i + 64);
      while (k > i + 1 && !this.hasLOS(pts[i][0], pts[i][1], pts[k][0], pts[k][1])) k--;
      out.push(pts[k]);
      i = k;
    }
    return out.length ? out : [[bx, bz]];
  }

  /** a random free spot inside a room rect (keeps a small margin from its walls) */
  spotInRoom(room) {
    const x0 = room.x0 + 0.45, x1 = room.x1 - 0.45, z0 = room.z0 + 0.45, z1 = room.z1 - 0.45;
    for (let k = 0; k < 36; k++) {
      const x = x0 + Math.random() * (x1 - x0), z = z0 + Math.random() * (z1 - z0);
      if (this.free(x, z)) return [x, z];
    }
    const cand = [];
    const i0 = this._ci(x0), i1 = this._ci(x1), j0 = this._cj(z0), j1 = this._cj(z1);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      if (i >= 0 && i < this.nx && j >= 0 && j < this.nz && !this.blocked[j * this.nx + i]) cand.push([this._cx(i), this._cz(j)]);
    }
    if (cand.length) return cand[(Math.random() * cand.length) | 0];
    return this.nearestFree((room.x0 + room.x1) / 2, (room.z0 + room.z1) / 2) || [(room.x0 + room.x1) / 2, (room.z0 + room.z1) / 2];
  }

  randomFree() {
    for (let k = 0; k < 80; k++) {
      const i = (Math.random() * this.nx) | 0, j = (Math.random() * this.nz) | 0;
      if (!this.blocked[j * this.nx + i]) return [this._cx(i), this._cz(j)];
    }
    return this.nearestFree((X0 + X1) / 2, 0);
  }

  randomInRect(x0, x1, z0, z1) {
    for (let k = 0; k < 48; k++) {
      const x = x0 + Math.random() * (x1 - x0), z = z0 + Math.random() * (z1 - z0);
      if (this.free(x, z)) return [x, z];
    }
    return this.nearestFree((x0 + x1) / 2, (z0 + z1) / 2) || [(x0 + x1) / 2, (z0 + z1) / 2];
  }
}

export function getNav(fi, r = 0.2) {
  if (!fi) return null;
  if (!fi._navs) fi._navs = {};
  const k = r.toFixed(2);
  return fi._navs[k] || (fi._navs[k] = new GridNav(fi, r));
}

// ---------------------------------------------------------------- stair routes (corridor level of floor f -> corridor level of f±1)
const S = STAIR;
// up: south lane z=+0.53, flight A -> west landing (y 1.25) -> flight B north lane -> top landing (y 2.5) -> portal
const UP_PTS = [
  [-12.55, S.lane, 0], [S.x1, S.lane, 0],
  [-15.1, S.lane, 0.62], [S.xW, S.lane, S.half],
  [-17.62, S.lane, S.half], [-17.62, -S.lane, S.half], [S.xW, -S.lane, S.half],
  [-15.1, -S.lane, 1.88], [S.x1, -S.lane, S.rise], [-12.55, -S.lane, S.rise],
];
const DN_PTS = [
  [-12.55, -S.lane, 0], [S.x1, -S.lane, 0],
  [-15.1, -S.lane, -0.62], [S.xW, -S.lane, -S.half],
  [-17.62, -S.lane, -S.half], [-17.62, S.lane, -S.half], [S.xW, S.lane, -S.half],
  [-15.1, S.lane, -1.88], [S.x1, S.lane, -S.rise], [-12.55, S.lane, -S.rise],
];
const UP_ENTRY = [-11.55, S.lane];
const DN_ENTRY = [-11.55, -S.lane];
const UP_HAND = [-12.55, -S.lane];
const DN_HAND = [-12.55, S.lane];
export const STAIR_LANE = S.lane;

/** Build a route from floor index `fromIdx` to `toIdx` (any distance). navOf(fi) -> GridNav. */
export function buildRoute(floors, fromIdx, toIdx, sx, sz, ex, ez, navOf) {
  const legs = [];
  const dir = Math.sign(toIdx - fromIdx);
  let cur = fromIdx, lx = sx, lz = sz;
  if (dir === 0) {
    const nav = navOf(floors[cur]);
    const pts = nav.findPath(sx, sz, ex, ez).map((p) => [p[0], p[1], 0]);
    legs.push({ floor: cur, pts, to: null });
    return { legs, li: 0, pi: 0 };
  }
  while (cur !== toIdx) {
    const up = dir > 0;
    const nav = navOf(floors[cur]);
    const entry = up ? UP_ENTRY : DN_ENTRY;
    const pts = [];
    if (cur === fromIdx) {
      let ax = lx, az = lz;
      if (ax < -12.1 && Math.abs(az) < 1.2) { ax = -11.6; az = az >= 0 ? S.lane : -S.lane; }
      for (const p of nav.findPath(ax, az, entry[0], entry[1])) pts.push([p[0], p[1], 0]);
    } else {
      const ex = exitPoint(nav, lz);
      pts.push([ex[0], ex[1], 0]);
      for (const p of nav.findPath(ex[0], ex[1], entry[0], entry[1])) pts.push([p[0], p[1], 0]);
    }
    if (pts.length) pts[pts.length - 1][3] = 1; // stair entry marker
    for (const p of (up ? UP_PTS : DN_PTS)) pts.push([p[0], p[1], p[2]]);
    const nxt = cur + dir;
    const hand = up ? UP_HAND : DN_HAND;
    legs.push({ floor: cur, pts, to: nxt, handoff: hand });
    cur = nxt; lx = hand[0]; lz = hand[1];
  }
  const nav = navOf(floors[cur]);
  let pts;
  if (cur !== fromIdx) {
    const o = exitPoint(nav, lz);
    pts = [[o[0], o[1], 0]];
    for (const p of nav.findPath(o[0], o[1], ex, ez)) pts.push([p[0], p[1], 0]);
  } else pts = nav.findPath(sx, sz, ex, ez).map((p) => [p[0], p[1], 0]);
  legs.push({ floor: cur, pts, to: null });
  return { legs, li: 0, pi: 0 };
}

// Agents stepping off a flight land on the same lane the opposite flight's queue uses;
// clear out to the corridor's outer side first so arrivals and queued runners never meet head-on.
const EXIT_X = -11.8, EXIT_Z = 1.25;
function exitPoint(nav, handZ) {
  const z = (handZ >= 0 ? 1 : -1) * EXIT_Z;
  if (nav.free(EXIT_X, z)) return [EXIT_X, z];
  return nav.nearestFree(EXIT_X, z) || [EXIT_X, z];
}

function angLerp(a, b, t) {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2; else if (d < -Math.PI) d += Math.PI * 2;
  return a + d * t;
}

/** Advance a rig along a route: sets group position (incl. stair height) and yaw. Returns true when finished. */
export function advanceRoute(rig, rt, speed, dt, onHandoff) {
  const g = rig.group;
  if (!rt || !rt.legs || !rt.legs.length) return true;
  if (rig.yaw == null) rig.yaw = g.rotation.y;
  for (let guard = 0; guard < 4; guard++) {
    const leg = rt.legs[rt.li];
    if (!leg) return true;
    const pts = leg.pts;
    if (rt.pi >= pts.length) {
      if (leg.to != null) {
        rt.li++; rt.pi = 0;
        if (onHandoff) onHandoff(rig, leg.to);
        g.position.set(leg.handoff[0], 0, leg.handoff[1]);
        if (!rt.legs[rt.li]) return true;
        continue;
      }
      return true;
    }
    const wp = pts[rt.pi];
    const gy = g.position.y || 0;
    const dx = wp[0] - g.position.x, dz = wp[1] - g.position.z, d = Math.hypot(dx, dz);
    const ty = wp[2] || 0;
    if (d < 0.2 && Math.abs(gy - ty) < 0.45) {
      rt.pi++;
      if (rt.pi >= pts.length && leg.to == null) return true;
      continue;
    }
    if (d < 0.03) {
      const dy = ty - gy;
      g.position.y = gy + Math.sign(dy) * Math.min(Math.abs(dy), speed * dt * 1.5);
      return false;
    }
    const step = Math.min(d, speed * dt);
    g.position.x += (dx / d) * step;
    g.position.z += (dz / d) * step;
    const dyT = ty - gy;
    g.position.y = gy + Math.sign(dyT) * Math.min(Math.abs(dyT), speed * dt * 1.5);
    const yaw = Math.atan2(dx, dz);
    rig.yaw = angLerp(rig.yaw, yaw, 1 - Math.exp(-dt * 9));
    g.rotation.y = rig.yaw;
    return false;
  }
  return false;
}
