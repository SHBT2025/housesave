// Zombie outbreak + corpse-eating swarm simulation across ALL floors (keeps running while the player is elsewhere).
// Timeline: 2:00 into a round the pool swimmer turns; panicked guests scream and flee to zombie-free rooms / floors
// (upstairs or down to the basement via the real stairs); a bite makes the victim collapse slowly with blood stains
// (original colours stay) and get up as a zombie 30 s later; zombies have 10 HP — only the HEAD loses HP (5/s while
// the beam holds, a single tap costs 1) and 2 s of beam = headshot; body hits deal no damage but anger it at close
// range. Once no zombies / bitten remain the garden swarm crawls out — 1000 insects of every kind. They are far too
// small to hurt the car: one laser touch bursts most bugs (a rat needs two hits); they eat the corpses (zombifying),
// then climb the real stairs floor by floor hunting the remaining living guests and biting them into new zombies.
// Dead bugs and human corpses stay on the ground for the rest of the round. Clearing all 1000 bugs while at least
// one living guest survives is the survival victory; if every living guest gets bitten the round fails. The orange
// cat turns into an invincible guardian that hunts rats on 1F and ignores both the car and the laser.
import * as THREE from 'three';
import { buildSwarmMesh, YARD, swarmTemplate } from './yard.js';
import { CAR } from './config.js';
import { buildRoute, advanceRoute, getNav, STAIR_LANE } from './nav.js';

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

export const OB = {
  startAt: 120, bittenTime: 30, hpMax: 10, headDps: 5, swarmHitGap: 0.16,
  swarmTotal: 1000, swarmMax: 72, spawnEvery: 0.42, spawnBurst: 3,
  zombieSpeed: 1.0, aggroRange: 2.5, aggroNear: 2.7, fleeSpeed: 2.35,
};

// hp = laser hits needed (1 = bursts on the first touch, rat survives one hit)
const SWARM_KINDS = [
  { kind: 'hopper', label: '蚱蜢', w: 25, hp: 1, r: 0.085, hitR: 0.095, speed: 1.25, scale: 1.1, col: '#7fbb3e', col2: '#d9ee8f' },
  { kind: 'beetle', label: '甲虫', w: 22, hp: 1, r: 0.085, hitR: 0.095, speed: 0.9, scale: 1.1, col: '#3a5f9e', col2: '#7fb2dd' },
  { kind: 'mantis', label: '螳螂', w: 18, hp: 1, r: 0.11, hitR: 0.115, speed: 1.0, scale: 1.05, col: '#6fbf47', col2: '#c7e27a' },
  { kind: 'caterpillar', label: '毛毛虫', w: 19, hp: 1, r: 0.075, hitR: 0.08, speed: 0.62, scale: 1.05, col: '#c9d148', col2: '#f0f29a' },
  { kind: 'rat', label: '老鼠', w: 16, hp: 2, r: 0.11, hitR: 0.13, speed: 1.1, scale: 1.1, col: '#6f6660', col2: '#e79aa0' },
];
const SWARM_KIND_SUM = SWARM_KINDS.reduce((a, k) => a + k.w, 0);
const SICK_EM = new THREE.Color(0x0a1a06);
const _sickMats = new Map();
function sickMat(mat) {
  let m = _sickMats.get(mat);
  if (!m) {
    m = mat.clone();
    if (m.color) m.color.lerp(SICK, 0.58);
    if (m.emissive) { m.emissive.copy(SICK_EM); m.emissiveIntensity = 1; }
    if ('roughness' in m) m.roughness = Math.min(1, (m.roughness ?? 0.65) + 0.12);
    _sickMats.set(mat, m);
  }
  return m;
}

// per-instance tints for instanced bug corpses: normal, zombified (greenish), laser-charred (dark husk)
const CORPSE_TINTS = [new THREE.Color(1, 1, 1), new THREE.Color(0.5, 0.64, 0.36), new THREE.Color(0.1, 0.085, 0.075)];
const CORPSE_CHAR = 2, CORPSE_SICK = 1;

const SCREAMS = ['啊——！', '救命啊！', '有丧尸啊！', '快跑啊！', '妈呀——！', '别过来！'];
const WHIMPERS = ['呜呜…', '好可怕…', '不要过来…', '怎么办…', '嘘……'];

function raySphereT(ox, oy, oz, dx, dy, dz, cx, cy, cz, r) {
  const ex = ox - cx, ey = oy - cy, ez = oz - cz;
  const b = ex * dx + ey * dy + ez * dz;
  const c = ex * ex + ey * ey + ez * ez - r * r;
  if (c > 0 && b > 0) return -1;
  const disc = b * b - c;
  if (disc < 0) return -1;
  const t = -b - Math.sqrt(disc);
  return t < 0 ? 0 : t;
}

const SICK = new THREE.Color(0x4e6b34);

export class Outbreak {
  constructor() {
    this.phase = 'idle';   // idle | zombies | swarm
    this.swarmOn = false;
    this.guardian = false;
    this.t = 0;
    this.fi = null;        // 1F instance
    this.floorsArr = [];   // indexed by floor.index
    this.ctx = null;
    this._lastTime = 0;
    this._frame = 0;
    this.swarm = [];
    this.corpses = [];
    this.corpseMeshes = [];    // InstancedMeshes holding every dead bug (they stay on the floor)
    this._corpseInst = new Map(); // floor|kind|variant|part → InstancedMesh
    this.bars = [];
    this.zeros = [];
    this.stats = { kills: 0, bites: 0, bugsKilled: 0, ratsByCat: 0, spawned: 0 };
    this.corpsesEaten = 0;
    this._coolT = {};
    this._rayFn = (ox, oy, oz, dx, dy, dz, maxT) => this.raycastSwarm(ox, oy, oz, dx, dy, dz, maxT);
    this.swarmT = 0;
    this._ended = false;
    this._rayFloor = 1;
    this._carFloorIdx = 1;
    this._budget = 0;
    this._barGeo = null; this._barFillGeo = null; this._barBgMat = null; this._barFillMat = null;
    this._qOrder = {};     // stair queue order per `floor:u|d`
  }

  // ------------------------------------------------------------------ lifecycle
  reset(floors) {
    const list = [];
    const push = (f) => { if (f && f.guests && !list.includes(f)) list.push(f); };
    if (floors) {
      if (Array.isArray(floors)) floors.forEach(push);
      else if (floors.guests) push(floors);
      else Object.values(floors).forEach(push);
    }
    this.floorsArr.forEach(push);
    if (this.fi) push(this.fi);
    const byId = {};
    for (const f of list) byId[f.floor.id] = f;
    // send rigs that fled to other floors back home first
    for (const f of list) {
      for (const rig of f.guests.slice()) {
        const home = byId[rig.homeFloorId || f.floor.id] || f;
        if (home === f) continue;
        if (rig.group.parent) rig.group.parent.remove(rig.group);
        const k = f.guests.indexOf(rig);
        if (k >= 0) f.guests.splice(k, 1);
        home.group.add(rig.group);
        home.guests.push(rig);
        rig.floorId = home.floor.id;
        if (rig.ring) { if (rig.ring.parent) rig.ring.parent.remove(rig.ring); home.group.add(rig.ring); }
      }
    }
    for (const f of list) {
      for (const rig of f.guests) {
        if (rig.ob || rig.inf || rig.panic || rig.mode === 'scared') rig.restoreNormal();
        rig.ob = null; rig.panic = null; rig.route = null; rig._qHold = false;
      }
      if (f.yard && f.yard.cat) {
        if (f.yard.cat.resetHome) f.yard.cat.resetHome();
        else f.yard.cat.setGuardian(false);
      }
      if (f.extraRay === this._rayFn) f.extraRay = null;
    }
    for (const b of this.bars) { if (b.parent) b.parent.remove(b); this._disposeBar(b); }
    this.bars.length = 0;
    for (const s of this.swarm) this._removeSwarm(s);
    this.swarm.length = 0;
    for (const m of this.corpseMeshes) { if (m.parent) m.parent.remove(m); m.dispose(); }
    this.corpseMeshes.length = 0;
    this._corpseInst.clear();
    this.corpses.length = 0;
    this.zeros.length = 0;
    this.phase = 'idle';
    this.swarmOn = false;
    this.guardian = false;
    this.t = 0;
    this.swarmT = 0;
    this._ended = false;
    this._rayFloor = 1;
    this._carFloorIdx = 1;
    this.corpsesEaten = 0;
    this.stats = { kills: 0, bites: 0, bugsKilled: 0, ratsByCat: 0, spawned: 0 };
    this._coolT = {};
    this._qOrder = {};
    if (floors && floors.guests) this.fi = floors;
  }

  _disposeBar() { /* bar meshes share geometries/materials owned by the outbreak */ }

  _cool(k, s) {
    if ((this._coolT[k] || -1) > this.t) return false;
    this._coolT[k] = this.t + s;
    return true;
  }

  // ------------------------------------------------------------------ queries
  _fiById(id) {
    for (const fi of this.floorsArr) if (fi && fi.floor.id === id) return fi;
    return null;
  }
  _idxOf(rig) {
    const fi = this._fiById(rig.floorId);
    return fi ? fi.floor.index : 0;
  }
  _vis(fi) { return !!(this.ctx && fi && this.ctx.carFloorId === fi.floor.id); }

  countZombies(guests) {
    let n = 0;
    if (guests) { for (const r of guests) if (r.ob && r.ob.st === 'zombie') n++; return n; }
    for (const fi of this.floorsArr) { if (!fi) continue; for (const r of fi.guests) if (r.ob && r.ob.st === 'zombie') n++; }
    return n;
  }
  countBitten(guests) {
    let n = 0;
    if (guests) { for (const r of guests) if (r.ob && r.ob.st === 'bitten') n++; return n; }
    for (const fi of this.floorsArr) { if (!fi) continue; for (const r of fi.guests) if (r.ob && r.ob.st === 'bitten') n++; }
    return n;
  }
  _zCounts() {
    const len = this.floorsArr.length || 5;
    const z = new Array(len).fill(0), b = new Array(len).fill(0);
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const i = fi.floor.index;
      for (const r of fi.guests) {
        if (!r.ob) continue;
        if (r.ob.st === 'zombie') z[i]++;
        else if (r.ob.st === 'bitten') b[i]++;
      }
    }
    return { z, b };
  }
  aliveSwarm() { let n = 0; for (const s of this.swarm) if (s.alive) n++; return n; }

  summary() {
    if (this.phase === 'idle' || !this.fi) return null;
    const z = this.countZombies(), b = this.countBitten();
    if (this.phase === 'zombies') return `丧尸危机  丧尸 ${z} · 潜伏 ${b} · 已爆头 ${this.stats.kills}`;
    const alive = this.aliveSwarm();
    const left = Math.max(0, OB.swarmTotal - this.stats.bugsKilled);
    const live = this.liveCount();
    return `虫群来袭  剩余 ${left} / ${OB.swarmTotal} · 活人 ${live} · 丧尸 ${z} · 潜伏 ${b} · 橘猫无敌守护中`;
  }

  /** living (uninfected) guests across all floors — the people the car has to protect */
  liveCount() {
    let n = 0;
    for (const fi of this.floorsArr) { if (!fi) continue; for (const r of fi.guests) if (!r.inf) n++; }
    return n;
  }

  pickPrey() {
    const f = this.fi;
    if (!f || !f.yard || !this.guardian) return null;
    const cat = f.yard.cat;
    let best = null, bd = Infinity;
    for (const s of this.swarm) {
      if (!s.alive || s.kind !== 'rat' || s.state === 'emerge' || s.fl !== 1) continue;
      const d = Math.hypot(s.x - cat.x, s.z - cat.z);
      if (d < bd) { bd = d; best = s; }
    }
    return best;
  }

  /** context pieces merged into the yard update: cat guardian info + indoor/outdoor nav grid */
  catCtx() {
    const f1 = this.fi;
    const grid = f1 ? getNav(f1, 0.32) : null;
    return {
      guardian: this.guardian,
      prey: this.pickPrey(),
      grid,
      nav: (ax, az, bx, bz) => (grid ? grid.findPath(ax, az, bx, bz) : [[bx, bz]]),
      onKillRat: (rat) => this.killSwarm(rat, 'cat'),
    };
  }

  raycastSwarm(ox, oy, oz, dx, dy, dz, maxT) {
    let best = null;
    const fl = this._rayFloor;
    for (const s of this.swarm) {
      if (!s.alive || s.fl !== fl) continue;
      const t = raySphereT(ox, oy, oz, dx, dy, dz, s.x, 0.06 + Math.max(0, s.y), s.z, s.hitR);
      if (t >= 0 && t < maxT && (!best || t < best.t)) {
        best = { t, point: new THREE.Vector3(ox + dx * t, oy + dy * t, oz + dz * t), type: 'swarm', ref: s };
      }
    }
    return best;
  }

  // ------------------------------------------------------------------ main tick
  update(dt, time, ctx) {
    const f = ctx.fi;
    if (!f) return;
    this.fi = f;
    this.ctx = ctx;
    this._lastTime = time;
    this._frame++;
    const list = ctx.floorList && ctx.floorList.length ? ctx.floorList : (ctx.floors ? Object.values(ctx.floors) : [f]);
    if (list && list.length) {
      let maxI = 0;
      for (const fi of list) if (fi && fi.floor) maxI = Math.max(maxI, fi.floor.index | 0);
      const arr = new Array(maxI + 1);
      for (const fi of list) if (fi && fi.floor) arr[fi.floor.index | 0] = fi;
      this.floorsArr = arr;
    } else if (!this.floorsArr.length) this.floorsArr = [f];

    if (this.phase === 'idle') {
      if (ctx.elapsed >= OB.startAt) this._startOutbreak(f, ctx);
      return;
    }
    // the laser can hit bugs on whichever floor the car currently is
    for (const fi of this.floorsArr) if (fi && fi.extraRay !== this._rayFn) fi.extraRay = this._rayFn;
    let cf = 1;
    for (const fi of this.floorsArr) if (fi && fi.floor.id === ctx.carFloorId) cf = fi.floor.index | 0;
    this._carFloorIdx = cf;
    this._rayFloor = cf;
    this.t += dt;

    // bitten timers (any floor)
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      for (const rig of fi.guests.slice()) {
        const ob = rig.ob;
        if (!ob || ob.st !== 'bitten') continue;
        ob.t += dt;
        if (ob.t >= OB.bittenTime) this._turnZombie(rig, ctx);
      }
    }
    this._updateQueues(dt);
    this._updatePanic(dt, ctx);
    this._updateZombies(dt, time, ctx);
    this._separateAll();
    if (!this.swarmOn && this.countZombies() === 0 && this.countBitten() === 0) this._startSwarm(f, ctx);
    if (this.swarmOn) this._updateSwarm(dt, time, ctx);
  }

  // ------------------------------------------------------------------ routing helpers
  _handoff(rig, toIdx) {
    const nf = this.floorsArr[toIdx];
    if (!nf) return;
    const of = this._fiById(rig.floorId);
    if (of === nf && rig.group.parent === nf.group) return;
    if (of) {
      const k = of.guests.indexOf(rig);
      if (k >= 0) of.guests.splice(k, 1);
    }
    if (rig.group.parent) rig.group.parent.remove(rig.group);
    nf.group.add(rig.group);
    if (!nf.guests.includes(rig)) nf.guests.push(rig);
    if (rig.ring) { if (rig.ring.parent) rig.ring.parent.remove(rig.ring); nf.group.add(rig.ring); }
    if (rig.ob && rig.ob.bar) { if (rig.ob.bar.parent) rig.ob.bar.parent.remove(rig.ob.bar); nf.group.add(rig.ob.bar); }
    rig.floorId = nf.floor.id;
    if (rig.ob && rig.ob.st === 'zombie' && this.phase !== 'idle') this._fleeFloor(nf.floor.index);
  }

  _moveAgent(rig, st, speed, dt, targetFloorIdx, tx, tz) {
    const g = rig.group;
    const curFi = this._fiById(rig.floorId) || this.fi;
    const curIdx = curFi ? curFi.floor.index : targetFloorIdx;
    st.rtT -= dt;
    const moved = st.route ? Math.hypot(st.gx - tx, st.gz - tz) : 1e9;
    const multi = st.route && st.route.legs.length > 1;
    const onStairs = Math.abs(g.position.y || 0) > 0.03; // keep the current route while on a flight; it is re-planned at the landing
    const stale = !st.route || (!onStairs && (st.tf !== targetFloorIdx || (multi ? moved > 2.2 : (st.rtT <= 0 && moved > 0.45))));
    if (stale) {
      let sx = g.position.x, sz = g.position.z;
      if (sx < -12.1 && Math.abs(sz) < 1.2) { sx = -11.6; sz = sz >= 0 ? 0.53 : -0.53; } // stepping out of the stairwell
      st.route = buildRoute(this.floorsArr, curIdx, targetFloorIdx, sx, sz, tx, tz, (f) => getNav(f, 0.2));
      st.gx = tx; st.gz = tz; st.tf = targetFloorIdx; st.rtT = 0.55 + Math.random() * 0.2;
    }
    return advanceRoute(rig, st.route, speed, dt, (r, to) => this._handoff(r, to));
  }

  // ------------------------------------------------------------------ panic crowd
  _panicAll() {
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const extra = fi.floor.index === 0 ? 0 : 0.45;
      for (const rig of fi.guests) {
        if (rig.inf || rig.panic) continue;
        rig.setScared();
        rig.panic = {
          st: 'frozen', wait: 0.15 + Math.random() * 1.4 + extra, t: 0, said: false,
          route: null, df: -1, room: '', reT: 0, hideT: 0, rtT: 0, gx: 0, gz: 0, tf: -1,
        };
      }
    }
  }

  _scream(rig, fi, ctx, strong, k = 1) {
    if (!fi) return;
    const gp = rig.group.position;
    if (this._vis(fi)) {
      const s = rig.s || 1;
      const y = (rig.scRun ? 1.72 : 1.2) * s + (gp.y || 0);
      const lines = strong ? SCREAMS : WHIMPERS;
      fi.fx.speech.say(lines[(Math.random() * lines.length) | 0], gp.x, y, gp.z, { scale: strong ? 1.06 : 0.95, border: '#ffcf5a', dur: strong ? 1.25 : 1.15 });
    }
    if (ctx && ctx.audio && this._cool('screamA', strong ? 0.5 : 1.0)) {
      const same = ctx.carFloorId === fi.floor.id;
      ctx.audio.scream((same ? 0.9 : 0.42) * (strong ? 1 : 0.6) * k);
    }
  }

  _fleeStart(rig, ctx, avoid = -1) {
    const fi = this._fiById(rig.floorId) || this.fi;
    if (!fi || !rig.panic) return;
    const pn = rig.panic;
    const own = fi.floor.index;
    const cnt = this._zCounts();
    const nF = this.floorsArr.length;
    const clean = [];
    for (let i = 0; i < nF; i++) {
      if (!this.floorsArr[i]) continue;
      if (cnt.z[i] === 0 && cnt.b[i] === 0) clean.push(i);
    }
    const ownDirty = (cnt.z[own] + cnt.b[own]) > 0;
    let dest;
    if (!clean.length) {
      const other = [];
      for (let i = 0; i < nF; i++) if (this.floorsArr[i] && i !== own && i !== avoid) other.push(i);
      dest = other.length ? other[(Math.random() * other.length) | 0] : own;
    } else if (!ownDirty && Math.random() < 0.42 && avoid !== own) {
      dest = own; // scatter to another room on this clean floor
    } else {
      let c2 = clean.filter((i) => i !== own && i !== avoid);
      if (!c2.length) c2 = clean.filter((i) => i !== avoid);
      if (!c2.length) c2 = clean.slice();
      // prefer the upper floors and the basement
      const w = c2.map((i) => (i === 0 ? 1.7 : i === 2 ? 1.9 : i === 3 ? 1.3 : i === 1 ? 0.75 : 0.8));
      let sum = 0;
      for (const x of w) sum += x;
      let r = Math.random() * sum, pick = c2[0];
      for (let j = 0; j < c2.length; j++) { r -= w[j]; if (r <= 0) { pick = c2[j]; break; } }
      dest = pick;
    }
    const dfi = this.floorsArr[dest] || fi;
    const nav = getNav(dfi, 0.2);
    const rooms = dfi.floor.rooms || [];
    let room = rooms.length ? rooms[(Math.random() * rooms.length) | 0] : dfi.floor.corridor;
    if (dest === own && rooms.length) {
      const cur = fi.roomAt(rig.group.position.x, rig.group.position.z);
      const others = rooms.filter((r) => !cur || r.id !== cur.id);
      if (others.length) room = others[(Math.random() * others.length) | 0];
    }
    const spot = nav ? (room ? nav.spotInRoom(room) : nav.randomFree()) : [rig.group.position.x, rig.group.position.z];
    const gp = rig.group.position;
    pn.route = buildRoute(this.floorsArr, own, dest, gp.x, gp.z, spot[0], spot[1], (f) => getNav(f, 0.2));
    pn.df = dest; pn.room = room ? room.name : ''; pn.st = 'run'; pn.reT = 2.5;
    pn.hideT = 2.5 + Math.random() * 4; pn.rtT = 0; pn.gx = spot[0]; pn.gz = spot[1]; pn.tf = dest; pn.t = 0;
    this._scream(rig, fi, ctx, true);
  }

  _fleeFloor(idx) {
    const fi = this.floorsArr[idx];
    if (!fi || !this.ctx) return;
    for (const rig of fi.guests) {
      const pn = rig.panic;
      if (!pn || rig.inf || pn.reT > 0) continue;
      if (pn.st === 'run' && pn.df !== idx) continue;
      this._fleeStart(rig, this.ctx, pn.df === idx ? idx : -1);
    }
  }

  _updatePanic(dt, ctx) {
    if (!ctx || this.phase === 'idle') return;
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const snap = fi.guests.slice();
      for (const rig of snap) {
        const pn = rig.panic;
        if (!pn || rig.inf) continue;
        if (rig._pF === this._frame) continue;
        rig._pF = this._frame;
        if (rig.mode !== 'scared') rig.setScared();
        pn.t += dt;
        pn.reT = Math.max(0, pn.reT - dt);
        const g = rig.group;
        if (pn.st === 'frozen') {
          rig.scRun = false;
          if (pn.wait > 0) {
            pn.wait -= dt;
            if (!pn.said && pn.wait < 1.0) { pn.said = true; this._scream(rig, this._fiById(rig.floorId) || fi, ctx, false, 0.8); }
            continue;
          }
          this._fleeStart(rig, ctx);
          continue;
        }
        if (pn.st === 'run') {
          if (rig._qHold) continue; // waiting in a stair queue: moved to its slot by _updateQueues
          const bx = g.position.x, bz = g.position.z;
          const done = advanceRoute(rig, pn.route, OB.fleeSpeed, dt, (r, to) => this._handoff(r, to));
          rig.scRun = !done && (Math.abs(g.position.x - bx) + Math.abs(g.position.z - bz)) > 1e-5;
          if (this._fiById(rig.floorId) !== fi) continue; // handed off to another floor this frame
          if (done) {
            pn.route = null; pn.st = 'hide'; rig.scRun = false; pn.hideT = 2.5 + Math.random() * 4;
            this._scream(rig, fi, ctx, false, 0.55);
          }
          continue;
        }
        rig.scRun = false;
        if (pn.reT <= 0) {
          let threat = false;
          for (const z of fi.guests) {
            if (!z.ob || z.ob.st !== 'zombie' || z.ob.rising > 0) continue;
            const zp = z.group.position;
            if (Math.abs((zp.y || 0) - (g.position.y || 0)) > 1.2) continue;
            if (Math.hypot(zp.x - g.position.x, zp.z - g.position.z) < 3.4) { threat = true; break; }
          }
          if (threat) { this._fleeStart(rig, ctx, pn.df); continue; }
        }
        pn.hideT -= dt;
        if (pn.hideT <= 0) {
          pn.hideT = 4 + Math.random() * 5;
          this._scream(rig, fi, ctx, false, 0.5);
        }
      }
    }
  }

  // ------------------------------------------------------------------ zombie phase
  _newOb() {
    return {
      st: 'zombie', hp: OB.hpMax, burst: 0, beamAt: -9, sizzle: 0, sizzleS: 0, rising: 0,
      aggro: 0, lungeT: 0, lungeHit: true, biteCd: 0,
      victim: null, pickT: 0, roam: null, bar: null, fill: null,
      route: null, rtT: 0, gx: 0, gz: 0, tf: -1,
    };
  }

  _canBeVictim(rig) {
    if (!rig || rig.inf || !rig.def || rig.group.visible === false) return false;
    const p = rig.group.position;
    if (p.x < -18.5 || p.x > 18.5) return false;
    return true;
  }

  _startOutbreak(f, ctx) {
    this.phase = 'zombies';
    this.t = 0;
    const guests = f.guests;
    let idx = guests.findIndex((g) => !g.inf && g.def && g.def.mode === 'swim');
    if (idx < 0) idx = guests.findIndex((g) => !g.inf && g.def && g.def.mode !== 'walk');
    if (idx < 0) idx = 0;
    const rig = guests[idx];
    if (!rig) return;
    rig.panic = null; rig.route = null;
    rig.infect('zombie');
    rig.group.position.set(0.55, 0, 4.05);
    rig.group.rotation.y = Math.PI;
    rig.yaw = Math.PI;
    rig.zMove = false;
    rig.ob = this._newOb();
    this.zeros.push(rig);
    this._panicAll();
    ctx.toast('泳池那边出事了！一名女宾客突然丧尸化，宾客们尖叫着四处逃散！瞄准丧尸脑袋持续照射：每秒烧掉 5 格血，照满 2 秒（10 格）就会爆头', true, 5600);
    if (this._vis(f)) {
      f.fx.speech.say('呃啊……', 0.55, 1.7, 4.05, { scale: 1.2, border: '#c8e06a', dur: 1.8 });
      f.fx.particles.burst(0.55, 0.95, 4.05, { count: 20, color: '#b3202e', color2: '#5a2a1a', size: 0.05, spread: 1.15, up: 1.3, life: 0.6 });
      if (ctx.audio) ctx.audio.zap(0.5);
    }
  }

  _turnZombie(rig, ctx) {
    const fi = this._fiById(rig.floorId) || this.fi;
    const gp = rig.group.position;
    const x = gp.x, y = gp.y || 0, z = gp.z;
    rig.panic = null;
    rig.route = null;
    rig.zMove = false; rig.zLunge = 0;
    rig.infect('zombie');
    rig.startRise();
    rig.ob = this._newOb();
    rig.ob.rising = 1.15;
    rig.yaw = rig.group.rotation.y;
    if (fi) {
      if (this._vis(fi)) {
        fi.fx.speech.say('呃啊——！', x, y + 1.65 * (rig.s || 1), z, { scale: 1.2, border: '#c8e06a', dur: 1.5 });
        fi.fx.particles.burst(x, y + 0.8, z, { count: 14, color: '#b3202e', color2: '#5a2a1a', size: 0.045, spread: 1.0, up: 1.2, life: 0.5 });
        if (ctx && ctx.audio) ctx.audio.zap(0.45);
      }
      this._fleeFloor(fi.floor.index);
    }
  }

  _pickVictim(rig) {
    const g = rig.group.position;
    const zf = this._idxOf(rig);
    let best = null, bs = Infinity;
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const df = Math.abs(fi.floor.index - zf);
      for (const r of fi.guests) {
        if (r === rig || !this._canBeVictim(r)) continue;
        const p = r.group.position;
        const s = Math.hypot(p.x - g.x, p.z - g.z) + df * 45 + (df ? 8 : 0);
        if (s < bs) { bs = s; best = r; }
      }
    }
    return best;
  }

  _pickRoam(rig, ob, fIdx) {
    const n = this.floorsArr.length;
    let idx = fIdx;
    if (n > 1 && Math.random() < 0.38) {
      for (let k = 0; k < 4; k++) {
        const j = (Math.random() * n) | 0;
        if (this.floorsArr[j]) { idx = j; break; }
      }
    }
    const fi = this.floorsArr[idx] || this.floorsArr[fIdx];
    if (!fi) { ob.roam = null; return; }
    const rooms = fi.floor.rooms || [];
    const room = rooms.length ? rooms[(Math.random() * rooms.length) | 0] : fi.floor.corridor;
    const p = getNav(fi, 0.2).spotInRoom(room);
    ob.roam = { idx: fi.floor.index, x: p[0], z: p[1] };
    ob.route = null;
  }

  _startLunge(ob) { ob.lungeT = 0.55; ob.lungeHit = false; }

  _infectVictim(victim, ctx, byBug = false) {
    const f = this._fiById(victim.floorId) || this.fi;
    const vg = victim.group;
    const vx = vg.position.x, vy = vg.position.y || 0, vz = vg.position.z;
    victim.panic = null;
    victim.route = null;
    victim.scRun = false;
    victim.infect('bitten');
    victim.ob = { st: 'bitten', t: 0 };
    this.stats.bites++;
    if (f && this._vis(f)) {
      f.fx.speech.say('啊——！！', vx, vy + 1.62, vz, { scale: 1.1, border: '#ff6a4a', dur: 1.3 });
      f.fx.particles.burst(vx, vy + 0.95, vz, { count: 12, color: '#b3202e', color2: '#7a1420', size: 0.04, spread: 0.85, up: 1.0, life: 0.45 });
      f.fx.splats.add(vx, vz + 0.1, { color: '#7a1420', color2: '#5e0f16', size: 0.4 });
    }
    if (f && ctx && ctx.audio && this._vis(f)) { ctx.audio.ouch(); ctx.audio.scream(0.85); }
    if (this._cool('bite', 7)) ctx.toast(byBug ? '有人被丧尸虫咬了！伤者浑身是血慢慢倒下，30 秒后也会爬起来变成丧尸' : '有人被丧尸咬了！伤者浑身是血慢慢倒下，30 秒后也会爬起来变成丧尸', true, 3200);
  }

  _updateZombies(dt, time, ctx) {
    const car = ctx.car;
    const carFloor = ctx.carFloorId;
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const snap = fi.guests.slice();
      for (const rig of snap) {
        const ob = rig.ob;
        if (!ob || ob.st !== 'zombie') continue;
        if (rig._zF === this._frame) continue;
        rig._zF = this._frame;
        const g = rig.group;
        ob.biteCd = Math.max(0, ob.biteCd - dt);
        ob.aggro = Math.max(0, ob.aggro - dt);
        // a short burst of head-beam damage rounds up to a full HP point (single tap = 1 格)
        if (ob.burst > 0 && time - ob.beamAt > 0.1) {
          if (ob.burst < 1) ob.hp -= (1 - ob.burst);
          ob.burst = 0;
          if (ob.hp <= 0) { this._killZombie(rig, 'head'); continue; }
        }
        if (ob.rising > 0) {
          ob.rising -= dt; rig.zMove = false; rig.zLunge = 0;
          this._updateBar(rig, ob, ctx);
          continue;
        }
        const gy = g.position.y || 0;
        const fIdx = this._idxOf(rig);
        if (ob.lungeT > 0) {
          ob.lungeT -= dt;
          const k = clamp(1 - ob.lungeT / 0.55, 0, 1);
          rig.zLunge = Math.sin(k * Math.PI);
          rig.zMove = false;
          if (!ob.lungeHit && k >= 0.45) {
            ob.lungeHit = true;
            const v = ob.victim;
            if (v && this._canBeVictim(v)) {
              const vp = v.group.position;
              if (Math.hypot(vp.x - g.position.x, vp.z - g.position.z) < 0.62 && Math.abs((vp.y || 0) - (g.position.y || 0)) < 0.8) this._infectVictim(v, ctx);
            }
          }
          if (ob.lungeT <= 0) { rig.zLunge = 0; ob.biteCd = 0.85; ob.victim = null; ob.route = null; }
          this._updateBar(rig, ob, ctx);
          continue;
        }
        rig.zLunge = 0;
        let speed = 0, tx = 0, tz = 0, tf = fIdx, mode = 'none';
        if (ob.aggro > 0 && car && rig.floorId === carFloor) {
          const dx = car.x - g.position.x, dz = car.z - g.position.z, d = Math.hypot(dx, dz);
          const dyOk = Math.abs((car.y || 0) - gy) < 0.8;
          if (d < 0.32 && dyOk && car.invuln <= 0 && car.squashT < 0) {
            const nx = dx / (d || 1), nz = dz / (d || 1);
            rig.yaw = Math.atan2(nx, nz); g.rotation.y = rig.yaw;
            this._startLunge(ob); ob.aggro = 0; ob.victim = null;
            ctx.hitCar(nx, nz, 'zombie');
          } else if (d < 0.3 && dyOk) {
            rig.yaw = Math.atan2(dx, dz); g.rotation.y = rig.yaw;
          } else { tx = car.x; tz = car.z; speed = 1.45; tf = fIdx; mode = 'car'; }
        }
        if (mode === 'none') {
          ob.pickT -= dt;
          let v = ob.victim;
          if (!v || !this._canBeVictim(v) || ob.pickT <= 0) {
            ob.pickT = 0.55 + Math.random() * 0.3;
            const nv = this._pickVictim(rig);
            if (nv !== v) { v = nv; ob.victim = nv; ob.route = null; ob.roam = null; }
          }
          if (v) {
            const vp = v.group.position;
            const vf = this._idxOf(v);
            const dx = vp.x - g.position.x, dz = vp.z - g.position.z, d = Math.hypot(dx, dz);
            const dyOk = Math.abs((vp.y || 0) - gy) < 0.7;
            if (vf === fIdx && dyOk && d < 0.42 && ob.biteCd <= 0) { // a hair beyond the 0.38 separation gap so crowd spacing never blocks the lunge
              rig.yaw = Math.atan2(dx, dz); g.rotation.y = rig.yaw;
              this._startLunge(ob);
            } else if (vf !== fIdx || d >= 0.2) {
              tx = vp.x; tz = vp.z; speed = OB.zombieSpeed; tf = vf; mode = 'victim';
            }
          } else {
            if (ob.roam && ob.roam.idx === fIdx && Math.hypot(ob.roam.x - g.position.x, ob.roam.z - g.position.z) < 0.45) ob.roam = null;
            if (!ob.roam) this._pickRoam(rig, ob, fIdx);
            if (ob.roam) { tx = ob.roam.x; tz = ob.roam.z; tf = ob.roam.idx; speed = 0.45; mode = 'roam'; }
          }
        }
        let done = true;
        if (rig._qHold) done = false; // waiting in a stair queue: moved to its slot by _updateQueues
        else {
          if (speed > 0) done = this._moveAgent(rig, ob, speed, dt, tf, tx, tz);
          rig.zMove = speed > 0 && !done;
        }
        if (done && mode === 'roam') ob.roam = null;
        this._updateBar(rig, ob, ctx);
      }
    }
  }

  _updateBar(rig, ob, ctx) {
    const k = clamp(ob.hp / OB.hpMax, 0, 1);
    const show = k < 0.999 || (this._lastTime - ob.beamAt) < 0.7;
    if (!show) { if (ob.bar) ob.bar.visible = false; return; }
    if (!ob.bar) {
      if (!this._barGeo) {
        this._barGeo = new THREE.PlaneGeometry(0.24, 0.034);
        this._barFillGeo = new THREE.PlaneGeometry(0.21, 0.02);
        this._barFillGeo.translate(0.105, 0, 0);
        this._barBgMat = new THREE.MeshBasicMaterial({ color: 0x1a0f0a, transparent: true, opacity: 0.78, depthTest: false, depthWrite: false });
        this._barFillMat = new THREE.MeshBasicMaterial({ color: 0xff4b3e, depthTest: false, depthWrite: false });
      }
      const g = new THREE.Group();
      const bg = new THREE.Mesh(this._barGeo, this._barBgMat);
      const fill = new THREE.Mesh(this._barFillGeo, this._barFillMat);
      bg.renderOrder = 80; fill.renderOrder = 81;
      g.add(bg, fill);
      g.visible = false;
      const pf = this._fiById(rig.floorId) || this.fi;
      (pf ? pf.group : this.fi.group).add(g);
      ob.bar = g; ob.fill = fill;
      this.bars.push(g);
    }
    const rfi = this._fiById(rig.floorId);
    if (rfi && ob.bar.parent !== rfi.group) {
      if (ob.bar.parent) ob.bar.parent.remove(ob.bar);
      rfi.group.add(ob.bar);
    }
    const s = rig.s || 1;
    ob.bar.visible = true;
    ob.bar.position.set(rig.group.position.x, (rig.group.position.y || 0) + 1.92 * s, rig.group.position.z);
    if (ctx.camera) ob.bar.quaternion.copy(ctx.camera.quaternion);
    ob.fill.scale.x = Math.max(0.001, k);
  }

  // ------------------------------------------------------------------ laser hits (called from main onBeamHit)
  onBeamHit(dt, hit) {
    const ctx = this.ctx;
    if (!ctx) return;
    const f = this.fi;
    if (hit.type === 'zombie') {
      const rig = hit.ref, ob = rig.ob;
      if (!ob || ob.st !== 'zombie') return;
      const g = rig.group, s = rig.s || 1;
      const gi = g.position, gy = gi.y || 0;
      const rfi = this._fiById(rig.floorId) || f;
      const vis = this._vis(rfi);
      ob.beamAt = this._lastTime;
      if (hit.head) {
        ob.hp -= dt * OB.headDps;
        ob.burst += dt * OB.headDps;
        ob.sizzle -= dt;
        if (ob.sizzle <= 0) {
          ob.sizzle = 0.16;
          if (vis) rfi.fx.particles.burst(gi.x, gy + 1.52 * s, gi.z, { count: 3, color: '#ffb347', color2: '#ffe08a', size: 0.028, spread: 0.5, up: 1.2, life: 0.3 });
          ob.sizzleS--;
          if (ob.sizzleS <= 0 && vis && ctx.audio) { ob.sizzleS = 3; ctx.audio.sizzle(); }
        }
        if (this._cool('headHint', 25)) ctx.toast('激光照住丧尸脑袋：每秒烧掉 5 格血，照满 2 秒（10 格）就会爆头；只照一下也会掉 1 格', false, 2800);
        if (ob.hp <= 0) { this._killZombie(rig, 'head'); return; }
      } else {
        ob.sizzle -= dt;
        if (ob.sizzle <= 0) {
          ob.sizzle = 0.2;
          if (vis) rfi.fx.particles.burst(hit.point.x, hit.point.y, hit.point.z, { count: 3, color: '#ffb347', color2: '#ffe08a', size: 0.024, spread: 0.5, up: 1.0, life: 0.3 });
        }
      }
      // close-range burn with no victim nearby → it comes for the car (body shots never reduce HP)
      if (rig.floorId === ctx.carFloorId && ctx.car && ob.aggro <= 0 && ob.lungeT <= 0 && ob.rising <= 0 && ctx.car.invuln <= 0 && ctx.car.squashT < 0) {
        const gx = gi.x, gz = gi.z;
        const dc = Math.hypot(ctx.car.x - gx, ctx.car.z - gz);
        if (dc < OB.aggroRange && Math.abs((ctx.car.y || 0) - gy) < 0.9) {
          let near = false;
          for (const r of rfi.guests) {
            if (!this._canBeVictim(r)) continue;
            const vp = r.group.position;
            if (Math.hypot(vp.x - gx, vp.z - gz) < OB.aggroNear && Math.abs((vp.y || 0) - gy) < 0.9) { near = true; break; }
          }
          if (!near) {
            ob.aggro = 6.5; ob.route = null; ob.victim = null; ob.roam = null; ob.pickT = 1.2;
            if (vis) {
              rfi.fx.speech.say('嗷——！', gx, gy + 1.7 * s, gz, { scale: 1.15, border: '#c8e06a', dur: 1.1 });
              if (ctx.audio) ctx.audio.hiss();
            }
            if (this._cool('aggro', 7)) ctx.toast('丧尸被激光激怒，朝小车扑过来了！快躲开！', true, 2800);
          }
        }
      }
    } else if (hit.type === 'swarm') {
      const s = hit.ref;
      if (s && s.alive) {
        s.beamAt = this._lastTime;
        s.sizzle -= dt;
        if (s.sizzle <= 0) {
          s.sizzle = 0.14;
          const sf = this.floorsArr[s.fl];
          if (sf && this._vis(sf)) sf.fx.particles.burst(hit.point.x, hit.point.y, hit.point.z, { count: 3, color: '#ffb347', color2: '#ffe08a', size: 0.022, spread: 0.45, up: 1.0, life: 0.3 });
        }
        // low HP: the first touch bursts almost every bug; a rat shrugs off one hit and needs a second
        if (this._lastTime - s.hitAt > OB.swarmHitGap) {
          s.hitAt = this._lastTime;
          s.hp -= 1;
          if (s.hp <= 0) { this.killSwarm(s, 'laser'); return; }
          const sf2 = this.floorsArr[s.fl];
          if (sf2 && this._vis(sf2)) sf2.fx.particles.burst(hit.point.x, hit.point.y + 0.04, hit.point.z, { count: 6, color: '#ffb347', color2: '#ff6a3a', size: 0.03, spread: 0.6, up: 1.2, life: 0.35 });
          if (this._cool('ratHit', 4)) ctx.toast('老鼠皮实一点：激光要照两下才会倒下', false, 2200);
        }
      }
      return;
    }
  }

  _killZombie(rig, cause) {
    const ctx = this.ctx;
    const ob = rig.ob;
    if (!ob || ob.st !== 'zombie') return;
    const f = this._fiById(rig.floorId) || this.fi;
    const g = rig.group, s = rig.s || 1;
    const x = g.position.x, y = g.position.y || 0, z = g.position.z;
    ob.st = 'dead'; ob.hp = 0; ob.burst = 0; ob.aggro = 0; ob.lungeT = 0; ob.rising = 0;
    if (ob.bar) ob.bar.visible = false;
    rig.zLunge = 0; rig.zMove = false;
    rig.route = null;
    rig.infect('dead');
    if (!this.corpses.includes(rig)) this.corpses.push(rig);
    this.stats.kills++;
    if (f) {
      if (this._vis(f)) f.fx.speech.say('噗！', x, y + 1.62 * s, z, { scale: 1.25, border: '#ff6a4a', dur: 1.0 });
      f.fx.particles.burst(x, y + 1.5 * s, z, { count: 34, color: '#b3202e', color2: '#5a2a1a', size: 0.055, spread: 1.55, up: 1.8, life: 0.7 });
      f.fx.splats.add(x, z, { color: '#7a1420', color2: '#4a1218', size: 0.55 });
      if (ctx && ctx.audio && this._vis(f)) { ctx.audio.squish(1); ctx.audio.zap(0.7); }
    }
    if (ctx) {
      const left = this.countZombies();
      ctx.toast(`爆头！消灭一只丧尸（全场还剩 ${left} 只）`, false, 2200);
    }
  }

  // ------------------------------------------------------------------ crowd separation (no stacking in doorways / corridors)
  _isMoving(rig) {
    return (rig.mode === 'zombie' && rig.zMove) || (rig.mode === 'scared' && rig.scRun);
  }

  _goalOf(rig) {
    const rt = rig.mode === 'zombie' && rig.ob ? rig.ob.route : rig.mode === 'scared' && rig.panic ? rig.panic.route : null;
    if (!rt) return null;
    const lg = rt.legs[rt.li];
    return lg && rt.pi < lg.pts.length ? lg.pts[rt.pi] : null;
  }

  _nudge(rig, dx, dz, nav, p) {
    if (p.x < -12.0) return;                 // stairwell lanes are narrow: no sideways nudges on the stairs
    if (Math.abs(p.y || 0) > 0.02) return;
    const nx = p.x + dx, nz = p.z + dz;
    if (!nav || nav.free(nx, nz)) { p.x = nx; p.z = nz; return; }
    if (nav.free(nx, p.z)) p.x = nx;
    else if (nav.free(p.x, nz)) p.z = nz;
  }

  // ------------------------------------------------------------------ stair queues
  // Everybody heading for a flight on this floor lines up single-file in its lane (+z up, -z down, 0.42 m apart);
  // only the head of the line walks on and climbs, so a panicking crowd funnels through the stair mouth in order.
  _queueInfo(rig) {
    const p = rig.group.position;
    if (Math.abs(p.y || 0) > 0.03) return null;
    if (p.x < -11.1 || p.x > 17.8 || Math.abs(p.z) > 1.9) return null; // corridor in front of the stairwell (anywhere along it)
    let rt = null;
    if (rig.mode === 'scared') {
      if (!rig.panic || rig.panic.st !== 'run' || !rig.panic.route) return null;
      rt = rig.panic.route;
    } else if (rig.mode === 'zombie') {
      const ob = rig.ob;
      if (!ob || ob.st !== 'zombie' || ob.rising > 0 || ob.lungeT > 0 || !ob.route) return null;
      rt = ob.route;
    } else return null;
    const leg = rt.legs[rt.li];
    if (!leg || leg.to == null) return null;
    const fi = this._fiById(rig.floorId);
    if (!fi) return null;
    const idx = fi.floor.index;
    const up = leg.to > idx;
    return { key: `${idx}:${up ? 'u' : 'd'}`, up };
  }

  _updateQueues(dt) {
    const groups = {};
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      for (const rig of fi.guests) {
        rig._qHold = false;
        const qi = this._queueInfo(rig);
        if (!qi) continue;
        (groups[qi.key] || (groups[qi.key] = [])).push(rig);
      }
    }
    for (const key of Object.keys(this._qOrder)) if (!groups[key]) this._qOrder[key].length = 0;
    for (const key of Object.keys(groups)) {
      const arr = groups[key];
      const set = new Set(arr);
      let list = this._qOrder[key] || (this._qOrder[key] = []);
      list = this._qOrder[key] = list.filter((r) => set.has(r));
      for (const r of arr) if (!list.includes(r)) list.push(r);
      list.sort((a, b) => a.group.position.x - b.group.position.x);
      const up = key.endsWith('u');
      const laneZ = up ? STAIR_LANE : -STAIR_LANE;
      const baseX = Math.max(list[0].group.position.x, -11.25);
      for (let k = 1; k < list.length; k++) {
        const r = list[k], p = r.group.position;
        r._qHold = true;
        const rt = r.mode === 'zombie' ? r.ob.route : r.panic.route;
        const lg = rt && rt.legs[rt.li];
        if (lg) for (let i = rt.pi; i < lg.pts.length; i++) if (lg.pts[i][3] === 1) { rt.pi = i; break; } // next stop = stair entry
        const sx = Math.min(baseX + 0.42 * k, 17.6), sz = laneZ;
        const dx = sx - p.x, dz = sz - p.z, d = Math.hypot(dx, dz);
        const sp = r.mode === 'zombie' ? OB.zombieSpeed : OB.fleeSpeed;
        if (d > 0.05) {
          const step = Math.min(d, sp * dt);
          p.x += (dx / d) * step; p.z += (dz / d) * step;
          r.yaw = Math.atan2(dx, dz); r.group.rotation.y = r.yaw;
          if (r.mode === 'zombie') r.zMove = true; else r.scRun = true;
        } else if (r.mode === 'zombie') r.zMove = false;
        else r.scRun = false;
      }
    }
  }

  _lying(rig) {
    return rig.mode === 'bitten' || rig.mode === 'dead';
  }

  _separateAll() {
    const R = 0.38;
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const gs = fi.guests;
      if (gs.length < 2) continue;
      const nav = getNav(fi, 0.2);
      for (let i = 0; i < gs.length; i++) {
        const a = gs[i], pa = a.group.position;
        if (this._lying(a)) continue; // bodies on the floor never block anyone (walkers pass straight over them)
        const am = this._isMoving(a);
        for (let j = i + 1; j < gs.length; j++) {
          const b = gs[j], pb = b.group.position;
          if (this._lying(b)) continue;
          const bm = this._isMoving(b);
          if (!am && !bm) continue;
          if (Math.abs((pa.y || 0) - (pb.y || 0)) > 0.9) continue;
          let dx = pb.x - pa.x, dz = pb.z - pa.z;
          const d2 = dx * dx + dz * dz;
          if (d2 >= R * R) continue;
          let d = Math.sqrt(d2), nx, nz;
          if (d < 1e-4) { const ang = ((i * 37 + j * 53) % 360) * 0.01745; nx = Math.cos(ang); nz = Math.sin(ang); d = 1; }
          else { nx = dx / d; nz = dz / d; }
          const push = R - d;
          if (am && bm) {
            // a trailing mover yields to the one in front (queueing at stair mouths / doorways instead of shoving back and jamming)
            let aAhead = 0, bAhead = 0;
            const wa = this._goalOf(a), wb = this._goalOf(b);
            if (wa) {
              const hx = wa[0] - pa.x, hz = wa[1] - pa.z, hl = Math.hypot(hx, hz) || 1;
              aAhead = ((pb.x - pa.x) * hx + (pb.z - pa.z) * hz) / hl;
            }
            if (wb) {
              const hx = wb[0] - pb.x, hz = wb[1] - pb.z, hl = Math.hypot(hx, hz) || 1;
              bAhead = ((pa.x - pb.x) * hx + (pa.z - pb.z) * hz) / hl;
            }
            if (aAhead > 0.02 && aAhead >= bAhead) this._nudge(a, -nx * push, -nz * push, nav, pa);
            else if (bAhead > 0.02) this._nudge(b, nx * push, nz * push, nav, pb);
            else {
              this._nudge(a, -nx * push * 0.5, -nz * push * 0.5, nav, pa);
              this._nudge(b, nx * push * 0.5, nz * push * 0.5, nav, pb);
            }
          } else if (am) {
            // a standing person (queued, cowering or mid-lunge) always gives way to a mover — never jams the line
            this._nudge(b, nx * push, nz * push, nav, pb);
          } else {
            this._nudge(a, -nx * push, -nz * push, nav, pa);
          }
        }
      }
    }
  }

  // ------------------------------------------------------------------ swarm phase
  _startSwarm(f, ctx) {
    this.swarmOn = true;
    this.phase = 'swarm';
    this.guardian = true;
    this._ended = false;
    this.swarmT = 0.4;
    if (f.yard && f.yard.cat) f.yard.cat.setGuardian(true);
    ctx.toast(`丧尸全部清除了！可后院的螳螂、甲虫、蚱蜢、毛毛虫和老鼠——整整 ${OB.swarmTotal} 只——正从地里钻出来！它们太小伤不到小车，只会啃食尸体、顺着楼梯一层层找活人咬。清光全部 ${OB.swarmTotal} 只虫，只要还有活人剩下，你就赢了！`, false, 7000);
  }

  _spawnSwarm(f) {
    let r = Math.random() * SWARM_KIND_SUM, def = SWARM_KINDS[0];
    for (const k of SWARM_KINDS) { r -= k.w; if (r <= 0) { def = k; break; } }
    const variant = def.kind === 'beetle' ? (Math.random() * 3) | 0 : 0;
    const body = buildSwarmMesh(def.kind, variant);
    const nav = getNav(f, 0.2);
    const p = nav ? nav.randomInRect(YARD.x0 + 1.8, YARD.x1 - 1.8, YARD.z0 + 1.4, YARD.z1 - 1.4) : [0, 21];
    const x = p[0], z = p[1];
    body.root.scale.setScalar(def.scale);
    body.root.position.set(x, -0.14, z);
    const yaw = Math.random() * Math.PI * 2;
    body.root.rotation.y = yaw;
    f.group.add(body.root);
    const s = {
      kind: def.kind, variant, label: def.label,
      mesh: body.root, meshes: body.meshes, x, z, y: -0.14, fl: f.floor.index | 0, yaw,
      r: def.r, hitR: def.hitR, speed: def.speed * (0.9 + Math.random() * 0.25), scale: def.scale, hp: def.hp || 1,
      state: 'emerge', t: 0, t2: 0, hitAt: -9, sizzle: 0, alive: true, infected: false,
      goal: null, thinkT: Math.random() * 0.4, biteCd: 0, biteT: 0, biteHit: false, victim: null, nib: 0,
      route: null, ad: { group: body.root, yaw }, rtt: 0, rgx: 1e9, rgz: 1e9, rtf: -1,
      splatColor: def.col, splatColor2: def.col2,
    };
    this.swarm.push(s);
    this.stats.spawned++;
    if (f.fx && this._vis(f)) {
      f.fx.particles.burst(x, 0.02, z, { count: 8, color: '#4b3624', color2: '#7a5c3a', size: 0.04, spread: 0.7, up: 1.1, life: 0.4 });
    }
    if (this._cool('emergeHint', 16) && this.ctx) {
      this.ctx.toast(`虫群从后院地里钻出来了！它们会先啃食尸体、再顺着楼梯一层层爬去咬活人——共 ${OB.swarmTotal} 只，碾过去或用激光烤焦它们，别让所有活人都被咬！`, true, 3800);
    }
    return s;
  }

  _zombifySwarm(s) {
    if (s.infected) return;
    s.infected = true;
    for (const m of s.meshes) m.material = sickMat(m.userData.baseMat || m.material);
  }

  _removeSwarm(s) {
    if (s.mesh.parent) s.mesh.parent.remove(s.mesh);
    s.mesh.visible = false;
  }

  // dead bugs stay on the ground: drawn as InstancedMeshes (one draw call per floor + template part for any
  // number of corpses; geometry/materials are the shared swarm templates, only the 4x4 instance matrix differs)
  _layCorpse(s, method) {
    const bf = this.floorsArr[s.fl] || this.fi;
    const m = s.mesh;
    const sc = s.scale || 1;
    if (method === 'run') { // flattened under the wheels
      m.scale.set(sc, sc * 0.3, sc);
      m.rotation.set(0, s.yaw + 0.6, 0.2);
      m.position.y = Math.max(s.y || 0, 0) + 0.004;
    } else if (method === 'cat') { // crunched by the cat
      m.scale.setScalar(sc);
      m.rotation.set(0.1, s.yaw + 1.1, 1.5);
      m.position.y = Math.max(s.y || 0, 0) + 0.03;
    } else { // zapped: tipped over on its side
      const h1 = (((s.x * 7.3 + s.z * 3.1) % 2) + 2) % 2;
      const tilt = (h1 < 1 ? -1 : 1) * (1.25 + ((((s.x * 13.7) % 1) + 1) % 1) * 0.3);
      m.scale.setScalar(sc);
      m.rotation.set(0.08, s.yaw, tilt);
      m.position.y = Math.max(s.y || 0, 0) + 0.03;
    }
    m.updateMatrix();
    if (bf) {
      const variant = s.variant | 0;
      const tint = method === 'laser' ? CORPSE_TINTS[CORPSE_CHAR] : (s.infected ? CORPSE_TINTS[CORPSE_SICK] : CORPSE_TINTS[0]);
      const parts = swarmTemplate(s.kind, variant);
      for (let i = 0; i < parts.length; i++) {
        const key = s.fl + '|' + s.kind + '|' + variant + '|' + i;
        let im = this._corpseInst.get(key);
        if (!im) {
          im = new THREE.InstancedMesh(parts[i].geo, parts[i].mat, OB.swarmTotal);
          im.count = 0;
          im.frustumCulled = false;
          im.castShadow = false; im.receiveShadow = false;
          im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
          bf.group.add(im);
          this.corpseMeshes.push(im);
          this._corpseInst.set(key, im);
        }
        const idx = im.count;
        if (idx >= OB.swarmTotal) continue;
        im.setMatrixAt(idx, m.matrix);
        im.setColorAt(idx, tint);
        im.count = idx + 1;
        im.instanceMatrix.needsUpdate = true;
        if (im.instanceColor) im.instanceColor.needsUpdate = true;
      }
    }
    if (m.parent) m.parent.remove(m);
    m.visible = false;
  }

  killSwarm(s, method) {
    if (!s || !s.alive) return;
    s.alive = false;
    s.state = 'dead';
    s.route = null;
    this._layCorpse(s, method);
    if (s.goal && s.goal.k === 'corpse') {
      const ob = s.goal.rig && s.goal.rig.ob;
      if (ob && ob.eater === s) ob.eater = null;
    }
    this.stats.bugsKilled++;
    const ctx = this.ctx;
    const bf = this.floorsArr[s.fl] || this.fi;
    if (method === 'cat') this.stats.ratsByCat++;
    if (bf && bf.fx) {
      const vis = this._vis(bf);
      const c1 = s.infected ? '#5f7a3a' : s.splatColor, c2 = s.infected ? '#a9c46a' : s.splatColor2;
      if (Math.abs(s.y || 0) < 0.2) bf.fx.splats.add(s.x, s.z, { color: c1, color2: c2, size: s.kind === 'rat' ? 0.2 : 0.15 });
      if (vis) bf.fx.particles.burst(s.x, 0.07, s.z, { count: 10, color: c1, color2: c2, size: 0.026, spread: 0.95, up: 1.3, life: 0.45 });
    }
    if (method === 'cat') {
      const f1 = this.fi;
      if (f1 && f1.fx && this._vis(f1)) f1.fx.speech.say('喵嗷！', s.x, 0.5, s.z, { scale: 1.15, border: '#ff9a3c', dur: 0.9 });
      if (ctx && ctx.audio && bf && this._vis(bf)) ctx.audio.hiss();
      if (this._cool('catkill', 2.2) && ctx) ctx.toast(`橘猫一口咬碎一只丧尸老鼠！（已咬死 ${this.stats.ratsByCat} 只老鼠）`, false, 2000);
    } else if (ctx && ctx.audio && bf && this._vis(bf)) {
      if (method === 'laser') ctx.audio.zap(0.8); else ctx.audio.squish(0.85);
    }
  }

  _bugHandoff(s, toIdx) {
    const nf = this.floorsArr[toIdx];
    if (!nf) return;
    if (s.mesh.parent) s.mesh.parent.remove(s.mesh);
    nf.group.add(s.mesh);
    s.fl = toIdx;
  }

  /** walk a bug toward (tf, tx, tz) along the real stairs; returns true once the route is used up */
  _bugMove(s, dt, tf, tx, tz, speed) {
    const m = s.mesh, gy = m.position.y || 0;
    const onStairs = Math.abs(gy) > 0.03;
    const moved = Math.hypot((s.rgx - tx) || 0, (s.rgz - tz) || 0) + (s.rtf !== tf ? 50 : 0);
    s.rtt -= dt;
    const stale = !s.route || (!onStairs && (s.rtf !== tf || s.rtt <= 0 || moved > 0.7));
    if (stale) {
      if (this._budget <= 0) return false;
      this._budget--;
      let sx = m.position.x, sz = m.position.z;
      if (sx < -12.1 && Math.abs(sz) < 1.2) { sx = -11.6; sz = sz >= 0 ? STAIR_LANE : -STAIR_LANE; }
      s.route = buildRoute(this.floorsArr, s.fl, tf, sx, sz, tx, tz, (f) => getNav(f, 0.12));
      s.rtf = tf; s.rgx = tx; s.rgz = tz; s.rtt = 0.8 + Math.random() * 0.5;
      s.ad.yaw = s.yaw;
    }
    const done = advanceRoute(s.ad, s.route, speed, dt, (rig, to) => this._bugHandoff(s, to));
    s.x = m.position.x; s.z = m.position.z; s.y = m.position.y || 0; s.yaw = s.ad.yaw ?? s.yaw;
    return done;
  }

  _corpseOpen(rig, s) {
    const ob = rig && rig.ob;
    return !!ob && ob.st === 'dead' && !ob.consumed && !(ob.eater && ob.eater !== s && ob.eater.alive);
  }

  _swarmDecide(s, ctx) {
    const cur = s.goal;
    // 1) bugs that have not eaten yet always go for corpses first — on any floor, up and down the stairs
    if (!s.infected) {
      if (cur && cur.k === 'corpse' && this._corpseOpen(cur.rig, s)) return;
      let best = null, bd = Infinity;
      for (const rig of this.corpses) {
        if (!this._corpseOpen(rig, s)) continue;
        const cf = this._idxOf(rig);
        const df = Math.abs(cf - s.fl);
        const d = Math.hypot(rig.group.position.x - s.x, rig.group.position.z - s.z) + df * 9 + (df ? 4 : 0) + (rig.group.position.y > 0.1 ? 5 : 0);
        if (d < bd) { bd = d; best = rig; }
      }
      if (best) {
        if (!(cur && cur.k === 'corpse' && cur.rig === best)) { s.goal = { k: 'corpse', rig: best }; s.route = null; }
        return;
      }
    }
    // 2) hunt the living — across the whole villa, via the stairs
    if (cur && cur.k === 'victim' && this._canBeVictim(cur.rig)) return;
    let bv = null, bvs = Infinity;
    for (const fi of this.floorsArr) {
      if (!fi) continue;
      const df = Math.abs(fi.floor.index - s.fl);
      for (const r of fi.guests) {
        if (!this._canBeVictim(r)) continue;
        const p = r.group.position;
        const sc = Math.hypot(p.x - s.x, p.z - s.z) + df * 10 + (df ? 5 : 0) + ((p.y || 0) > 0.05 ? 4 : 0);
        if (sc < bvs) { bvs = sc; bv = r; }
      }
    }
    if (bv) {
      if (!(cur && cur.k === 'victim' && cur.rig === bv)) { s.goal = { k: 'victim', rig: bv }; s.route = null; }
      return;
    }
    // 3) nobody left to hunt: wander this floor
    if (cur && cur.k === 'roam') return;
    const fi = this.floorsArr[s.fl] || this.fi;
    const rooms = fi.floor.rooms || [];
    const room = rooms.length && Math.random() < 0.75 ? rooms[(Math.random() * rooms.length) | 0] : fi.floor.corridor;
    const nav = getNav(fi, 0.2);
    const p = room ? nav.spotInRoom(room) : nav.randomFree();
    s.goal = { k: 'roam', fl: fi.floor.index, x: p[0], z: p[1] }; s.route = null;
  }

  _swarmBiteNow(s, ctx) {
    const rig = s.victim;
    if (!rig || !this._canBeVictim(rig)) return;
    const vp = rig.group.position;
    if (this._idxOf(rig) !== s.fl || Math.abs((vp.y || 0) - (s.y || 0)) > 0.8) return;
    if (Math.hypot(vp.x - s.x, vp.z - s.z) > 0.8) return;
    this._infectVictim(rig, ctx, true);
  }

  _updateSwarm(dt, time, ctx) {
    const f1 = this.fi, car = ctx.car;
    const carIdx = this._carFloorIdx;
    // survival win / lose: all 1000 bugs cleared with someone still alive → win; nobody alive left → lose
    if (!this._ended) {
      const live = this.liveCount();
      if (live <= 0) {
        this._ended = true;
        if (ctx.onSwarmEnd) ctx.onSwarmEnd({ win: false, live: 0 });
      } else if (this.stats.spawned >= OB.swarmTotal && this.aliveSwarm() === 0) {
        this._ended = true;
        if (ctx.onSwarmEnd) ctx.onSwarmEnd({ win: true, live });
      }
    }
    this._budget = 8;
    // steady stream out of the garden, capped so the frame rate stays smooth
    this.swarmT -= dt;
    if (this.swarmT <= 0) {
      const left = OB.swarmTotal - this.stats.spawned;
      if (left > 0) {
        const room = OB.swarmMax - this.aliveSwarm();
        const n = Math.min(room, OB.spawnBurst, left);
        for (let k = 0; k < n; k++) this._spawnSwarm(f1);
      }
      this.swarmT = OB.spawnEvery * (0.75 + Math.random() * 0.5);
    }
    for (const s of this.swarm) {
      if (!s.alive) continue;
      s.t += dt;
      if (s.state === 'emerge') {
        const k = Math.min(1, s.t / 0.95);
        const e = 1 - (1 - k) * (1 - k);
        s.y = -0.14 * (1 - e);
        s.mesh.position.set(s.x, s.y, s.z);
        s.mesh.rotation.y = s.yaw + Math.sin(time * 20 + s.x) * 0.25 * (1 - k);
        s.mesh.rotation.z = Math.sin(time * 24 + s.x) * 0.14 * (1 - k * 0.6);
        if (k >= 1) { s.state = 'run'; s.y = 0; s.mesh.position.y = 0; s.mesh.rotation.z = 0; s.thinkT = 0; }
        continue;
      }
      // far too small to hurt the car — getting driven over just squashes the bug
      if (car && s.fl === carIdx && Math.abs((s.y || 0) - (car.y || 0)) < 0.4) {
        const d = Math.hypot(car.x - s.x, car.z - s.z);
        if (d < CAR.radius + s.r) { this.killSwarm(s, 'run'); continue; }
      }
      s.biteCd = Math.max(0, s.biteCd - dt);
      // biting lunge (paused)
      if (s.biteT > 0) {
        s.biteT -= dt;
        const k = clamp(1 - s.biteT / 0.42, 0, 1);
        s.mesh.rotation.x = -Math.sin(k * Math.PI) * 0.32;
        if (!s.biteHit && s.biteT <= 0.2) { s.biteHit = true; this._swarmBiteNow(s, ctx); }
        if (s.biteT <= 0) { s.mesh.rotation.x = 0; s.biteCd = 0.75; s.goal = null; s.thinkT = 0; s.victim = null; s.route = null; }
        continue;
      }
      s.thinkT -= dt;
      let g = s.goal;
      if (g) {
        if (g.k === 'corpse') { if (!this._corpseOpen(g.rig, s)) g = s.goal = null; }
        else if (g.k === 'victim') { if (!this._canBeVictim(g.rig)) g = s.goal = null; }
        else if (g.k === 'roam') { if (Math.hypot(g.x - s.x, g.z - s.z) < 0.45) g = s.goal = null; }
      }
      if (!g || s.thinkT <= 0) {
        s.thinkT = 0.8 + Math.random() * 0.5;
        this._swarmDecide(s, ctx);
        g = s.goal;
      }
      let speed = 0, tx = 0, tz = 0, tf = s.fl, moving = false;
      if (!g) {
        s.mesh.rotation.x = 0;
      } else if (g.k === 'corpse') {
        const rig = g.rig, ob = rig.ob;
        const vp = rig.group.position;
        const cf = this._idxOf(rig);
        const d = Math.hypot(vp.x - s.x, vp.z - s.z);
        if (cf === s.fl && Math.abs(s.y || 0) < 0.3 && d < 0.45) {
          ob.eater = s;
          s.t2 += dt;
          s.mesh.rotation.x = 0.1 + Math.sin(time * 26) * 0.16;
          s.nib -= dt;
          if (s.nib <= 0) {
            s.nib = 0.32;
            const bf = this.floorsArr[s.fl];
            if (bf && this._vis(bf)) bf.fx.particles.burst(vp.x + (Math.random() - 0.5) * 0.2, 0.12, vp.z + 0.22, { count: 4, color: '#8a1a24', color2: '#4a6a3c', size: 0.034, spread: 0.55, up: 0.9, life: 0.35 });
          }
          if (s.t2 >= 1.8) {
            s.t2 = 0; s.mesh.rotation.x = 0;
            ob.consumed = true; ob.eater = null; // the body stays on the floor; no other bug chews on it
            this.corpsesEaten++;
            this._zombifySwarm(s);
            s.goal = null; s.thinkT = 0; s.route = null;
            if (this._cool('eaten', 6)) ctx.toast('一只虫子啃了尸体，它丧尸化了！它会继续循着活人的气味找过去咬', true, 2800);
          }
        } else { tx = vp.x; tz = vp.z; tf = cf; speed = s.speed * 1.15; s.t2 = 0; }
      } else if (g.k === 'victim') {
        const rig = g.rig;
        const vp = rig.group.position;
        const vf = this._idxOf(rig);
        const d = Math.hypot(vp.x - s.x, vp.z - s.z);
        if (vf === s.fl && Math.abs((vp.y || 0) - (s.y || 0)) < 0.7 && d < 0.34 && s.biteCd <= 0) {
          s.yaw = Math.atan2(vp.x - s.x, vp.z - s.z);
          s.mesh.rotation.y = s.yaw; s.ad.yaw = s.yaw;
          s.biteT = 0.42; s.biteHit = false; s.victim = rig;
          this._zombifySwarm(s);
          s.goal = null; s.thinkT = 0; s.route = null;
          continue;
        }
        if (!(vf === s.fl && d < 0.34)) { tx = vp.x; tz = vp.z; tf = vf; speed = s.speed; }
      } else if (g.k === 'roam') {
        tx = g.x; tz = g.z; tf = g.fl; speed = s.speed * 0.62;
      }
      if (speed > 0 && (Math.abs(tx - s.x) > 0.02 || Math.abs(tz - s.z) > 0.02 || tf !== s.fl)) {
        const done = this._bugMove(s, dt, tf, tx, tz, speed);
        moving = !done;
        s.mesh.rotation.x = 0;
        if (done && g && g.k === 'roam') { s.goal = null; s.thinkT = 0; s.route = null; }
      } else if (speed > 0) {
        s.mesh.rotation.x = 0;
      }
      // wriggle
      const amp = s.kind === 'caterpillar' ? 0.12 : s.kind === 'hopper' ? 0.07 : 0.055;
      s.mesh.rotation.z = Math.sin(time * (moving ? 15 : 2.6) + s.x * 3) * amp * (moving ? 1 : 0.45);
    }
  }
}
