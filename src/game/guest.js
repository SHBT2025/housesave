// Guest rig: procedural animation for all guest modes + walker foot-plant telegraph.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { GUEST_KEYS } from './config.js';

const TAU = Math.PI * 2;
const STRIDE = 0.42;      // meters per step (half gait cycle)
const TELEGRAPH = 0.62;   // seconds of stomp warning ring before a foot lands
const RING_GEO = new THREE.RingGeometry(0.13, 0.205, 28);
const STANDING = new Set(['walk', 'chat', 'dance', 'cheer', 'photo', 'shower', 'zombie', 'scared']);
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

// ---------------------------------------------------------------- blood stains (surface blobs baked onto each body part, cached per guest model)
const SICK_BLOOD_MAT = new THREE.MeshStandardMaterial({ color: 0x8e1118, roughness: 0.4, metalness: 0.02 });
const bloodCache = new Map();

function seededRng(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return () => { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 100003) / 100003; };
}

function buildBloodGeos(rig) {
  if (bloodCache.has(rig.key)) return bloodCache.get(rig.key);
  const b = rig.b;
  const names = { head: b.head, body: b.body, armL: b.armL, foreL: b.foreL, armR: b.armR, foreR: b.foreR, thighL: b.thighL, calfL: b.calfL, thighR: b.thighR, calfR: b.calfR };
  const boneOf = new Map();
  for (const k in names) if (names[k]) boneOf.set(names[k], k);
  rig.inner.updateMatrixWorld(true);
  const parts = {};
  rig.inner.traverse((o) => {
    if (!o.isMesh) return;
    let par = o.parent, bk = null;
    while (par && par !== rig.inner) { if (boneOf.has(par)) { bk = boneOf.get(par); break; } par = par.parent; }
    if (!bk || !o.geometry || !o.geometry.attributes.position) return;
    const bone = names[bk];
    const m = new THREE.Matrix4().copy(bone.matrixWorld).invert().multiply(o.matrixWorld);
    const nm = new THREE.Matrix3().getNormalMatrix(m);
    const pos = o.geometry.attributes.position, na = o.geometry.attributes.normal;
    const arr = (parts[bk] = parts[bk] || []);
    const v = new THREE.Vector3(), n = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(m);
      if (na) n.fromBufferAttribute(na, i).applyMatrix3(nm).normalize(); else n.set(0, 0, 1);
      arr.push({ x: v.x, y: v.y, z: v.z, nx: n.x, ny: n.y, nz: n.z });
    }
  });
  const rnd = seededRng(rig.key + '_b');
  const out = {};
  const zAxis = new THREE.Vector3(0, 0, 1);
  const tmpV = new THREE.Vector3(), tmpN = new THREE.Vector3(), q = new THREE.Quaternion(), qs = new THREE.Quaternion();
  const mat4 = new THREE.Matrix4(), sc = new THREE.Vector3();
  const spec = {
    head: { n: 13, bias: 0.7, sz: [0.15, 0.32], flat: 0.05 },
    body: { n: 12, bias: 0.25, sz: [0.11, 0.24], flat: 0.04 },
    armL: { n: 2, bias: 0, sz: [0.2, 0.34], flat: 0.07 }, armR: { n: 2, bias: 0, sz: [0.2, 0.34], flat: 0.07 },
    foreL: { n: 3, bias: 0, sz: [0.2, 0.36], flat: 0.07 }, foreR: { n: 3, bias: 0, sz: [0.2, 0.36], flat: 0.07 },
    thighL: { n: 2, bias: 0, sz: [0.16, 0.28], flat: 0.05 }, thighR: { n: 2, bias: 0, sz: [0.16, 0.28], flat: 0.05 },
    calfL: { n: 3, bias: 0, sz: [0.18, 0.32], flat: 0.06 }, calfR: { n: 3, bias: 0, sz: [0.18, 0.32], flat: 0.06 },
  };
  for (const bk in spec) {
    const arr = parts[bk];
    if (!arr || !arr.length) continue;
    const sp = spec[bk];
    let cx = 0, cy = 0, cz = 0, mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9, mnz = 1e9, mxz = -1e9;
    for (const v of arr) {
      cx += v.x; cy += v.y; cz += v.z;
      if (v.x < mnx) mnx = v.x; if (v.x > mxx) mxx = v.x;
      if (v.y < mny) mny = v.y; if (v.y > mxy) mxy = v.y;
      if (v.z < mnz) mnz = v.z; if (v.z > mxz) mxz = v.z;
    }
    const cnt = arr.length;
    const cen = { x: (mnx + mxx) / 2, y: (mny + mxy) / 2, z: (mnz + mxz) / 2 };
    let R = 0;
    for (const v of arr) R = Math.max(R, Math.hypot(v.x - cen.x, v.y - cen.y, v.z - cen.z));
    const blobs = [];
    for (let k = 0; k < sp.n; k++) {
      let dx = rnd() * 2 - 1, dy = rnd() * 2 - 1, dz = rnd() * 2 - 1;
      if (sp.bias && dz < 0 && rnd() < sp.bias) dz = -dz; // favour the face / chest
      const dl = Math.hypot(dx, dy, dz) || 1; dx /= dl; dy /= dl; dz /= dl;
      let best = null, bd = -2;
      for (let i = 0; i < cnt; i++) {
        const v = arr[i];
        const vx = v.x - cen.x, vy = v.y - cen.y, vz = v.z - cen.z;
        const vl = Math.hypot(vx, vy, vz) || 1;
        const d = (vx * dx + vy * dy + vz * dz) / vl;
        if (d > bd) { bd = d; best = v; }
      }
      if (!best) continue;
      tmpN.set(best.nx, best.ny, best.nz);
      if (tmpN.lengthSq() < 0.2) tmpN.set(dx, dy, dz);
      tmpN.normalize();
      if (tmpN.x * (best.x - cen.x) + tmpN.y * (best.y - cen.y) + tmpN.z * (best.z - cen.z) < 0) tmpN.multiplyScalar(-1);
      const size = R * (sp.sz[0] + rnd() * (sp.sz[1] - sp.sz[0]));
      const g = new THREE.SphereGeometry(1, 7, 5);
      q.setFromUnitVectors(zAxis, tmpN);
      qs.setFromAxisAngle(tmpN, rnd() * TAU);
      q.premultiply(qs);
      tmpV.set(best.x, best.y, best.z).addScaledVector(tmpN, size * sp.flat * 0.35);
      mat4.compose(tmpV, q, sc.set(size * (0.75 + rnd() * 0.5), size * (0.55 + rnd() * 0.4), size * sp.flat));
      g.applyMatrix4(mat4);
      blobs.push(g);
    }
    if (!blobs.length) continue;
    const merged = mergeGeometries(blobs, false);
    blobs.forEach((g) => g.dispose());
    if (merged) out[bk] = merged;
  }
  bloodCache.set(rig.key, out);
  return out;
}

// GLTFLoader dedupes node names across loads (Hips -> Hips002), so match with digits stripped.
export function findNode(root, name) {
  let exact = null, loose = null;
  root.traverse((n) => {
    if (exact) return;
    if (n.name === name) exact = n;
    else if (!loose && n.name.replace(/\d+$/, '') === name) loose = n;
  });
  return exact || loose;
}

function angleLerp(a, b, t) {
  let d = (b - a) % TAU;
  if (d > Math.PI) d -= TAU; else if (d < -Math.PI) d += TAU;
  return a + d * t;
}

export class GuestRig {
  constructor(assets, def, index, opts = {}) {
    this.def = def;
    this.mode = def.mode;
    const seed = ((index * 37 + 11) % 97) / 97 * TAU;
    this.seed = seed;
    const key = GUEST_KEYS[(index * 3 + (opts.offset ?? 0)) % GUEST_KEYS.length];
    this.key = key;
    const model = assets.clone('guest_' + key);
    this.inner = model;
    this.group = new THREE.Group();
    this.group.name = 'guest_' + def.mode;
    this.group.add(model);
    this.group.position.set(def.x, 0, def.z);
    this.baseRy = def.ry ?? 0;
    this.group.rotation.y = this.baseRy;
    const b = (this.b = {});
    const pairs = [['hips', 'Hips'], ['body', 'Body'], ['head', 'Head'], ['armL', 'ArmL'], ['foreL', 'ForearmL'], ['armR', 'ArmR'], ['foreR', 'ForearmR'], ['thighL', 'ThighL'], ['calfL', 'CalfL'], ['thighR', 'ThighR'], ['calfR', 'CalfR']];
    for (const [k, n] of pairs) b[k] = findNode(model, n);
    const rootNode = findNode(model, 'Root');
    this.s = rootNode ? rootNode.scale.y : 1;
    this.hipsRestY = b.hips ? b.hips.position.y : 0.95;
    this.react = null;
    this.ouchCd = 0;
    this.burnCd = 0;
    this.heat = 0;
    this.ring = null;
    this.stompCb = opts.onStomp || null;
    this.inf = null;          // null | 'zombie' | 'bitten' | 'dead'
    this.zMove = false;       // zombie shambling?
    this.zLunge = 0;          // 0..1 bite lunge
    this.zPhase = 0;
    this.fallT = 0;           // bitten: seconds since the bite (slow collapse)
    this.riseT = 0;           // zombie: seconds left of the get-up animation
    this.scRun = false;       // scared guests: running (true) vs cowering (false)
    this.scPhase = 0;
    this.panic = null;        // set by the outbreak controller
    this.route = null;
    this._blood = null;
    if (this.mode === 'walk') {
      this.path = def.path;
      this.speed = def.speed ?? 0.75;
      this.segLen = [];
      this.total = 0;
      for (let i = 0; i < this.path.length - 1; i++) {
        const l = Math.hypot(this.path[i + 1][0] - this.path[i][0], this.path[i + 1][1] - this.path[i][1]);
        this.segLen.push(l); this.total += l;
      }
      this.dist = 0; this.dir = 1; this.waitT = 0; this.phase = 0; this.lastN = 0;
      const s0 = this._sample(0.01);
      this.yaw = Math.atan2(s0.dx, s0.dz);
      this.group.rotation.y = this.yaw;
      if (opts.ringParent) {
        const mat = new THREE.MeshBasicMaterial({ color: 0xff4b3e, transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
        this.ring = new THREE.Mesh(RING_GEO, mat);
        this.ring.rotation.x = -Math.PI / 2;
        this.ring.visible = false;
        this.ring.renderOrder = 3;
        opts.ringParent.add(this.ring);
      }
    }
  }

  _sample(d) {
    let rem = Math.max(0, Math.min(this.total, d));
    for (let i = 0; i < this.segLen.length; i++) {
      const L = this.segLen[i] || 1e-6;
      if (rem <= L || i === this.segLen.length - 1) {
        const a = this.path[i], c = this.path[i + 1];
        const f = Math.max(0, Math.min(1, rem / L));
        return { x: a[0] + (c[0] - a[0]) * f, z: a[1] + (c[1] - a[1]) * f, dx: (c[0] - a[0]) / L, dz: (c[1] - a[1]) / L };
      }
      rem -= L;
    }
    const a = this.path[this.path.length - 2], c = this.path[this.path.length - 1];
    return { x: c[0], z: c[1], dx: c[0] - a[0], dz: c[1] - a[1] };
  }

  update(dt, time, ctx = {}) {
    const t = time + this.seed;
    this.ouchCd = Math.max(0, this.ouchCd - dt);
    this.burnCd = Math.max(0, this.burnCd - dt);
    if (this.react) {
      this.react.t += dt;
      if (this.react.t >= this.react.dur) {
        this.react = null;
      } else {
        if (this.ring) this.ring.visible = false;
        this._basePose();
        this._reaction(this.react, t);
        return;
      }
    }
    switch (this.mode) {
      case 'walk': this._walk(dt, t); break;
      case 'chat': this._idleBase(t); this._chat(t); break;
      case 'dance': this._idleBase(t); this._dance(t); break;
      case 'cheer': this._idleBase(t); this._cheer(t); break;
      case 'photo': this._idleBase(t); this._photo(t); break;
      case 'shower': this._idleBase(t); this._shower(t); break;
      case 'sit': this._sit(t); break;
      case 'lounge': this._lounge(t); break;
      case 'swim': this._swim(t); break;
      case 'zombie': if (this.riseT > 0) this._rising(dt, t); else this._zombie(dt, t); break;
      case 'bitten': if (this.fallT < 1.1) this._collapse(dt, t); else this._lying(t, false); break;
      case 'dead': this._lying(t, true); break;
      case 'scared': this._scared(dt, t); break;
      default: this._idleBase(t); break;
    }
  }

  // ------------------------------------------------------------ infection states
  _ensureBlood() {
    if (this._blood) return this._blood;
    this._blood = [];
    const geos = buildBloodGeos(this);
    for (const bk in geos) {
      const bone = this.b[bk];
      if (!bone) continue;
      const mesh = new THREE.Mesh(geos[bk], SICK_BLOOD_MAT);
      mesh.visible = false;
      mesh.castShadow = false;
      mesh.receiveShadow = false;
      mesh.frustumCulled = false;
      bone.add(mesh);
      this._blood.push(mesh);
    }
    return this._blood;
  }

  _setBlood(on) {
    if (!this._blood && !on) return;
    for (const m of this._ensureBlood()) m.visible = on;
  }

  /** switch this guest into an infected visual state ('zombie' | 'bitten' | 'dead'); original colours stay, blood stains appear */
  infect(state) {
    this.mode = state;
    this.inf = state;
    this.react = null;
    this.heat = 0;
    this.zMove = false; this.zLunge = 0;
    this.scRun = false;
    this.fallT = 0;
    this.riseT = 0;
    if (this.ring) this.ring.visible = false;
    this.inner.rotation.x = 0;
    this.inner.position.set(0, 0, 0);
    this._setBlood(true);
    if (this.b.head) this.b.head.visible = state !== 'dead';
    this.group.visible = true;
    if (state === 'zombie') { this._basePose(); this._setBlood(true); }
  }

  /** bitten guests get back up as zombies from the lying pose */
  startRise() { this.riseT = 1.15; this.fallT = 2; }

  /** normal guest -> panicked (scared) state for the outbreak */
  setScared() {
    if (this.inf) return false;
    this.react = null;
    this.mode = 'scared';
    this.heat = 0;
    this.scRun = false;
    this.scPhase = Math.random() * 6;
    if (this.ring) this.ring.visible = false;
    this.inner.rotation.set(0, 0, 0);
    this.inner.position.set(0, 0, 0);
    this.group.position.y = 0;
    if (this.b.head) this.b.head.visible = true;
    return true;
  }

  /** back to the original party guest (new round / reset) */
  restoreNormal() {
    this.mode = this.def.mode;
    this.inf = null;
    this.react = null;
    this.heat = 0;
    this.burnCd = 0; this.ouchCd = 0;
    this.zMove = false; this.zLunge = 0; this.zPhase = 0;
    this.fallT = 0; this.riseT = 0;
    this.scRun = false;
    this.panic = null;
    this.route = null;
    this._setBlood(false);
    this.group.visible = true;
    this.group.position.set(this.def.x, 0, this.def.z);
    this.group.rotation.y = this.baseRy;
    this.inner.rotation.set(0, 0, 0);
    this.inner.position.set(0, 0, 0);
    if (this.b.head) this.b.head.visible = true;
    if (this.ring) this.ring.visible = false;
    if (this.def.mode === 'walk') {
      this.dist = 0; this.dir = 1; this.waitT = 0; this.phase = 0; this.lastN = 0;
      const s0 = this._sample(0.01);
      this.yaw = Math.atan2(s0.dx, s0.dz);
      this.group.position.x = this.def.x; this.group.position.z = this.def.z;
      this.group.rotation.y = this.yaw;
    } else {
      this.yaw = this.baseRy;
    }
    this._basePose();
  }

  /** shambling zombie walk with arms stretched forward + bite lunge */
  _zombie(dt, t) {
    const b = this.b;
    if (this.zMove) this.zPhase += dt * 4.4; else this.zPhase += dt * 0.7;
    const p = this.zPhase, sw = Math.sin(p), cw = Math.cos(p);
    const lg = this.zLunge;
    const mv = this.zMove ? 1 : 0;
    this.inner.rotation.x = 0;
    this.inner.position.y = 0.024 * Math.abs(cw) * mv;
    this.inner.position.x = mv ? -sw * 0.028 : Math.sin(t * 1.3) * 0.03;
    if (b.hips) {
      b.hips.position.y = this.hipsRestY - (0.025 + (mv ? 0.012 * Math.abs(cw) : 0)) / this.s;
      b.hips.rotation.set(0.13 + lg * 0.2, sw * 0.06, -sw * 0.08 + Math.sin(t * 1.1) * 0.035);
    }
    if (b.body) b.body.rotation.set(0.20 + lg * 0.3 + Math.sin(t * 2.1) * 0.03, sw * 0.11, sw * 0.06 + Math.sin(t * 1.1) * 0.03);
    // arms reaching forward, swaying
    b.armL.rotation.set(-1.34 + Math.sin(t * 2.2 + 0.4) * 0.1 - lg * 0.3, 0.12, 0.18 + Math.sin(t * 1.7) * 0.06);
    b.armR.rotation.set(-1.24 + Math.sin(t * 2.2) * 0.1 - lg * 0.3, -0.12, -0.18 - Math.sin(t * 1.7 + 0.8) * 0.06);
    b.foreL.rotation.set(-0.38 + Math.sin(t * 2.4) * 0.16 - lg * 0.2, 0, 0);
    b.foreR.rotation.set(-0.48 + Math.sin(t * 2.4 + 1) * 0.16 - lg * 0.2, 0, 0);
    // stiff dragging legs
    b.thighL.rotation.set(-0.34 * sw * mv - 0.07 - lg * 0.35, 0, 0.07);
    b.thighR.rotation.set(0.34 * sw * mv - 0.07 - lg * 0.1, 0, -0.07);
    b.calfL.rotation.set(0.2 + 0.3 * Math.max(0, Math.sin(p + 1.2)) * mv + lg * 0.2, 0, 0);
    b.calfR.rotation.set(0.2 + 0.3 * Math.max(0, Math.sin(p + 1.2 + Math.PI)) * mv, 0, 0);
    b.head.rotation.set(-0.08 + Math.sin(t * 1.9) * 0.08 - lg * 0.3, Math.sin(t * 0.8) * 0.3, Math.sin(t * 1.3) * 0.16 + sw * 0.06);
  }

  /** bitten guest slowly collapsing to the floor (stagger -> knees buckle -> flat on the back) */
  _collapse(dt, t) {
    const b = this.b, s = this.s;
    this.fallT += dt;
    const k = clamp(this.fallT / 1.1, 0, 1);
    const e = k * k * (3 - 2 * k);
    const L = (a, c) => a + (c - a) * e;
    this.inner.rotation.x = -Math.PI / 2 * e;
    this.inner.position.set(0, (0.11 * s + 0.01) * e, 0.85 * s * e);
    const stagger = Math.sin(Math.min(1, k * 1.6) * Math.PI);
    const tw = Math.sin(t * 6.5) * Math.max(0, Math.sin(t * 0.9)) * e;
    if (b.hips) {
      b.hips.position.y = this.hipsRestY - (0.12 * stagger) / s;
      b.hips.rotation.set(L(-0.16, 0.02), 0, L(0.05, 0));
    }
    if (b.body) b.body.rotation.set(L(-0.3, 0.02), 0, L(Math.sin(t * 8) * 0.09 * (1 - e), tw * 0.035));
    if (b.head) b.head.rotation.set(L(-0.42, 0.1), Math.sin(t * 2.2) * 0.25 * e, tw * 0.12);
    const wob = Math.sin(t * 10) * 0.18 * (1 - e);
    b.armL.rotation.set(L(-1.15 + wob, -0.15), 0, L(0.35, 0.55 + 0.06 * tw));
    b.armR.rotation.set(L(-1.05 - wob, -0.2), 0, L(-0.35, -0.5 - 0.08 * tw));
    b.foreL.rotation.set(L(-0.8, -0.35), 0, L(0.1, 0.2));
    b.foreR.rotation.set(L(-0.7, -0.5), 0, L(-0.1, -0.2));
    b.thighL.rotation.set(L(-0.25, -0.08), 0, L(0.1, 0.16 + 0.03 * Math.sin(t * 3.1) * e));
    b.thighR.rotation.set(L(0.12, -0.05), 0, L(-0.1, -0.12));
    b.calfL.rotation.set(L(0.55 * stagger, 0.12), 0, 0);
    b.calfR.rotation.set(L(0.35 * stagger, 0.3 + 0.04 * Math.sin(t * 2.7) * e), 0, 0);
    if (b.head) b.head.visible = true;
  }

  /** fresh zombie pushing itself up from the floor */
  _rising(dt, t) {
    this.riseT -= dt;
    this._zombie(0, t);
    const k = clamp(1 - this.riseT / 1.15, 0, 1);
    const e = k * k * (3 - 2 * k);
    const s = this.s, b = this.b;
    this.inner.rotation.x = -Math.PI / 2 * (1 - e);
    this.inner.position.set(0, (0.11 * s + 0.01) * (1 - e), 0.85 * s * (1 - e));
    const c = Math.sin(e * Math.PI);
    if (b.hips) b.hips.position.y = this.hipsRestY - (0.3 * c) / s;
    if (b.body) b.body.rotation.x += 0.55 * c;
    b.armL.rotation.x += 0.55 * Math.max(0, c - 0.25);
    b.armR.rotation.x += 0.55 * Math.max(0, c - 0.25);
    if (b.head) b.head.visible = true;
  }

  /** panicked guest: cowering (hands over head, trembling) or sprinting with flailing arms */
  _scared(dt, t) {
    const b = this.b;
    this.inner.rotation.x = 0;
    if (this.scRun) {
      this.scPhase += dt * 13.2;
      const p = this.scPhase, sw = Math.sin(p), cw = Math.cos(p);
      b.hips.position.y = this.hipsRestY - (0.045 + 0.02 * Math.abs(cw)) / this.s;
      b.hips.rotation.set(0.15, -sw * 0.13, -sw * 0.06);
      if (b.body) b.body.rotation.set(0.24, sw * 0.22, sw * 0.06);
      b.thighL.rotation.set(-0.95 * sw - 0.18, 0, 0.05); b.thighR.rotation.set(0.95 * sw - 0.18, 0, -0.05);
      b.calfL.rotation.set(0.3 + 1.05 * Math.max(0, Math.sin(p + 1.8)), 0, 0);
      b.calfR.rotation.set(0.3 + 1.05 * Math.max(0, Math.sin(p + 1.8 + Math.PI)), 0, 0);
      b.armL.rotation.set(-2.25 + Math.sin(p * 0.5) * 0.45, 0, 0.5 + Math.sin(p) * 0.28);
      b.armR.rotation.set(-2.25 - Math.sin(p * 0.5) * 0.45, 0, -0.5 + Math.sin(p + 1) * 0.28);
      b.foreL.rotation.set(-0.75 + Math.sin(p + 0.6) * 0.35, 0, 0);
      b.foreR.rotation.set(-0.75 - Math.sin(p + 0.6) * 0.35, 0, 0);
      b.head.rotation.set(-0.08, Math.sin(t * 3.1) * 0.32, Math.sin(t * 2.3) * 0.06);
      this.inner.position.y = 0.04 * Math.abs(cw);
      this.inner.position.x = -sw * 0.02;
    } else {
      const tr = Math.sin(t * 34) * 0.012, tr2 = Math.sin(t * 29 + 1);
      this.inner.position.set(0, 0, 0);
      b.hips.position.y = this.hipsRestY - (0.24 + tr) / this.s;
      b.hips.rotation.set(-0.12 + tr2 * 0.03, 0, 0);
      if (b.body) b.body.rotation.set(-0.18, tr2 * 0.06, tr * 2);
      b.thighL.rotation.set(-1.05, 0, 0.17); b.thighR.rotation.set(-1.05, 0, -0.17);
      b.calfL.rotation.set(1.85, 0, 0); b.calfR.rotation.set(1.85, 0, 0);
      b.armL.rotation.set(-2.45 + tr, 0, 0.55); b.armR.rotation.set(-2.45 - tr, 0, -0.55);
      b.foreL.rotation.set(-1.45, 0, 0.55); b.foreR.rotation.set(-1.45, 0, -0.55);
      b.head.rotation.set(0.3 + tr, Math.sin(t * 1.7) * 0.25, tr2 * 0.06);
    }
  }

  /** lying on the back: bitten guests twitch while turning, dead ones stay still (no head) */
  _lying(t, dead) {
    const b = this.b, s = this.s;
    this.inner.rotation.x = -Math.PI / 2;
    this.inner.position.set(0, 0.11 * s + 0.01, 0.85 * s);
    if (b.hips) { b.hips.position.y = this.hipsRestY; b.hips.rotation.set(0.02, 0, 0); }
    if (b.body) b.body.rotation.set(0.02, 0, dead ? 0.02 : Math.sin(t * 2.1) * 0.035);
    if (b.head) b.head.visible = !dead;
    if (dead) {
      b.armL.rotation.set(-0.16, 0, 1.25); b.foreL.rotation.set(-0.3, 0, 0.35);
      b.armR.rotation.set(-0.22, 0, -1.15); b.foreR.rotation.set(-0.45, 0, -0.2);
      b.thighL.rotation.set(-0.12, 0, 0.35); b.thighR.rotation.set(0.06, 0, -0.22);
      b.calfL.rotation.set(0.22, 0, 0); b.calfR.rotation.set(0.1, 0, 0);
    } else {
      const tw = Math.sin(t * 6.5) * Math.max(0, Math.sin(t * 0.9));
      if (b.head) b.head.rotation.set(0.1, Math.sin(t * 2.2) * 0.25, tw * 0.12);
      b.armL.rotation.set(-0.15, 0, 0.55 + 0.06 * tw); b.foreL.rotation.set(-0.35, 0, 0.2);
      b.armR.rotation.set(-0.2, 0, -0.5 - 0.08 * tw); b.foreR.rotation.set(-0.5, 0, -0.2);
      b.thighL.rotation.set(-0.08, 0, 0.16 + 0.03 * Math.sin(t * 3.1)); b.thighR.rotation.set(-0.05, 0, -0.12);
      b.calfL.rotation.set(0.12, 0, 0); b.calfR.rotation.set(0.3 + 0.04 * Math.sin(t * 2.7), 0, 0);
    }
  }

  /** both feet as ground circles {x,z,r,side} (side +1 = guest's left in world-local +lx), or null when seated/swimming */
  feetWorld() {
    if (!STANDING.has(this.mode)) return null;
    const s = this.s, yaw = this.group.rotation.y;
    const c = Math.cos(yaw), sn = Math.sin(yaw);
    const gx = this.group.position.x, gz = this.group.position.z;
    const stride = this.mode === 'walk' && !this.react ? Math.sin(this.phase) * 0.085 * s : 0;
    const lifted = this.react && this.react.type === 'ouch' ? this.react.side : 0;
    const out = [];
    for (const side of [-1, 1]) {
      if (side === lifted) continue;
      const lx = side * 0.085 * s;
      const lz = 0.055 * s + stride * side;
      out.push({ x: gx + lx * c + lz * sn, z: gz - lx * sn + lz * c, r: 0.07 * s, side });
    }
    return out;
  }

  /** top of the head in world space, for speech bubbles */
  headPos() {
    return { x: this.group.position.x, y: (this.group.position.y || 0) + 1.62 * this.s, z: this.group.position.z };
  }

  /** car bumped into this guest's foot: says ouch, lifts the foot and looks down at the car. (dx,dz) = guest -> car world direction */
  ouch(side, dx, dz) {
    if (this.inf || !STANDING.has(this.mode) || this.react || this.ouchCd > 0) return false;
    let rel = Math.atan2(dx, dz) - this.group.rotation.y;
    rel = Math.atan2(Math.sin(rel), Math.cos(rel));
    this.react = { type: 'ouch', t: 0, dur: 1.65, side: side >= 0 ? 1 : -1, lookYaw: clamp(rel, -1.15, 1.15) };
    this.ouchCd = 2.0;
    return true;
  }

  /** burned by the laser: brief flinch + hands up; returns true when the flinch starts */
  burn() {
    if (this.inf || this.burnCd > 0) return false;
    this.burnCd = 1.7;
    if (!this.react && STANDING.has(this.mode)) this.react = { type: 'burn', t: 0, dur: 0.85 };
    return true;
  }

  _basePose() {
    const b = this.b;
    this.inner.position.y = 0;
    this.inner.position.x = 0;
    this.inner.rotation.x = 0;
    if (b.hips) { b.hips.position.y = this.hipsRestY; b.hips.rotation.set(0.03, 0, 0); }
    if (b.body) b.body.rotation.set(0, 0, 0);
    b.head.rotation.set(0.04, 0, 0);
    b.thighL.rotation.set(0, 0, 0.03); b.thighR.rotation.set(0, 0, -0.03);
    b.calfL.rotation.set(0, 0, 0); b.calfR.rotation.set(0, 0, 0);
    b.armL.rotation.set(0, 0, 0.09); b.armR.rotation.set(0, 0, -0.09);
    b.foreL.rotation.set(-0.15, 0, 0); b.foreR.rotation.set(-0.15, 0, 0);
  }

  /** gentle idle life: slow weight shift onto alternating hips + chest breathing + relaxed arms */
  _alive(t, k = 1) {
    const b = this.b;
    const sway = Math.sin(t * 0.55 + this.seed * 0.7);
    const br = Math.sin(t * 1.45 + this.seed);
    if (b.hips) b.hips.position.y = this.hipsRestY + (br * 0.0022) / this.s;
    if (b.body) b.body.rotation.set(0.015 + br * 0.014 * k, 0, -sway * 0.028 * k);
    this.inner.position.x = sway * 0.011 * k;
    return { sway, br };
  }

  _reaction(r, t) {
    const b = this.b, s = this.s;
    const k = clamp(r.t / r.dur, 0, 1);
    const L = Math.min(1, k / 0.12) * Math.min(1, (1 - k) / 0.2);
    if (r.type === 'ouch') {
      const side = r.side;
      const wob = Math.sin(t * 17) * 0.07 * L;
      const liftT = side > 0 ? b.thighR : b.thighL;
      const liftC = side > 0 ? b.calfR : b.calfL;
      const standT = side > 0 ? b.thighL : b.thighR;
      const standC = side > 0 ? b.calfL : b.calfR;
      liftT.rotation.set((-1.18 + wob * 0.6) * L, 0, side * 0.12 * L);
      liftC.rotation.set((1.5 + wob) * L, 0, 0);
      standT.rotation.set(0.14 * L, 0, -side * 0.03 * L);
      standC.rotation.set(0.12 * L, 0, 0);
      b.hips.position.y = this.hipsRestY - (0.045 * L) / s;
      b.hips.rotation.set(-0.09 * L, 0, side * 0.1 * L + Math.sin(t * 22) * 0.025 * L);
      if (b.body) b.body.rotation.set(-0.08 * L, side * 0.06 * L, side * 0.06 * L);
      b.head.rotation.set((0.62 + wob * 0.8) * L, r.lookYaw * 0.75 * L, -side * 0.08 * L);
      b.armL.rotation.set(-0.25 * L, 0, 0.09 + 0.6 * L);
      b.armR.rotation.set(-0.25 * L, 0, -0.09 - 0.6 * L);
      b.foreL.rotation.set(-0.15 - 0.35 * L, 0, 0);
      b.foreR.rotation.set(-0.15 - 0.35 * L, 0, 0);
    } else {
      const L2 = Math.min(1, k / 0.1) * Math.min(1, (1 - k) / 0.28);
      const jit = Math.sin(t * 46) * 0.05 * L2;
      b.hips.position.y = this.hipsRestY - (0.03 * L2) / s;
      b.hips.rotation.set((-0.1 + jit) * L2, 0, Math.sin(t * 39) * 0.05 * L2);
      if (b.body) b.body.rotation.set((-0.12 + jit) * L2, 0, Math.sin(t * 39) * 0.06 * L2);
      b.head.rotation.set(-0.28 * L2 + jit, Math.sin(t * 41) * 0.12 * L2, 0);
      b.armL.rotation.set((-1.3 + jit) * L2, 0, 0.09 + 0.42 * L2);
      b.armR.rotation.set((-1.25 - jit) * L2, 0, -0.09 - 0.42 * L2);
      b.foreL.rotation.set(-0.15 - 1.3 * L2, 0, 0.25 * L2);
      b.foreR.rotation.set(-0.15 - 1.2 * L2, 0, -0.25 * L2);
      b.thighL.rotation.set(-0.2 * L2, 0, 0.08); b.thighR.rotation.set(-0.2 * L2, 0, -0.08);
      b.calfL.rotation.set(0.3 * L2, 0, 0); b.calfR.rotation.set(0.3 * L2, 0, 0);
      this.inner.position.y = Math.abs(Math.sin(t * 46)) * 0.02 * L2;
    }
  }

  _idleBase(t) {
    const b = this.b;
    this.group.position.y = 0;
    this.inner.position.y = 0;
    this._tw = this._alive(t, 0.8);
  }

  _walk(dt, t) {
    const b = this.b;
    let dirx, dirz, moving = false;
    if (this.waitT > 0) {
      this.waitT -= dt;
      const s1 = this._sample(this.dist + this.dir * 0.25);
      dirx = s1.dx * this.dir; dirz = s1.dz * this.dir;
    } else {
      const s0 = this._sample(this.dist);
      dirx = s0.dx * this.dir; dirz = s0.dz * this.dir;
      moving = true;
      this.dist += this.dir * this.speed * dt;
      if (this.dist >= this.total) { this.dist = this.total; this.dir = -1; this.waitT = 0.45; }
      else if (this.dist <= 0) { this.dist = 0; this.dir = 1; this.waitT = 0.45; }
      const p = this._sample(this.dist);
      this.group.position.x = p.x; this.group.position.z = p.z;
      this.phase += (this.speed / STRIDE) * Math.PI * dt;
      const n = Math.floor(this.phase / Math.PI);
      if (n > this.lastN) {
        this.lastN = n;
        const side = (n % 2) ? 1 : -1;
        const yaw = this.yaw;
        const fx = this.group.position.x + Math.sin(yaw) * 0.15 + Math.cos(yaw) * 0.085 * side;
        const fz = this.group.position.z + Math.cos(yaw) * 0.15 - Math.sin(yaw) * 0.085 * side;
        if (this.stompCb) this.stompCb(fx, fz, this);
      }
      if (this.ring) {
        const omega = (this.speed / STRIDE) * Math.PI;
        const tNext = ((this.lastN + 1) * Math.PI - this.phase) / omega;
        if (tNext > 0.03 && tNext < TELEGRAPH) {
          const side = ((this.lastN + 1) % 2) ? 1 : -1;
          const px = this.group.position.x + dirx * this.speed * tNext + Math.sin(this.yaw) * 0.3 + Math.cos(this.yaw) * 0.085 * side;
          const pz = this.group.position.z + dirz * this.speed * tNext + Math.cos(this.yaw) * 0.3 - Math.sin(this.yaw) * 0.085 * side;
          const k = 1 - tNext / TELEGRAPH;
          this.ring.visible = true;
          this.ring.position.set(px, 0.045, pz);
          const sc = 0.7 + 0.55 * k;
          this.ring.scale.set(sc, sc, sc);
          this.ring.material.opacity = 0.2 + 0.7 * k;
        } else {
          this.ring.visible = false;
        }
      }
    }
    if (!moving) {
      const s1 = this._sample(this.dist + this.dir * 0.25);
      dirx = s1.dx * this.dir; dirz = s1.dz * this.dir;
      if (this.ring) this.ring.visible = false;
    }
    const targetYaw = Math.atan2(dirx, dirz);
    this.yaw = angleLerp(this.yaw, targetYaw, 1 - Math.exp(-dt * 7));
    this.group.rotation.y = this.yaw;
    if (moving) {
      const p = this.phase, sw = Math.sin(p), cw = Math.cos(p);
      const sw2 = Math.sin(2 * p);
      const ab = (3.2 - Math.min(3.2, this.speed * 1.15)) / 3.2 * 0.55 + 0.45; // faster walkers swing arms less daintily
      b.hips.position.y = this.hipsRestY - (0.014 + 0.01 * Math.abs(cw)) / this.s;
      b.hips.rotation.set(0.065, -sw * 0.085, -sw * 0.05);
      if (b.body) b.body.rotation.set(0.035 + 0.02 * sw2 * 0.5, sw * 0.125, sw * 0.03 + Math.sin(t * 0.9) * 0.015);
      // legs: heel strike -> stance -> knee lift -> toe-off
      b.thighL.rotation.set(-0.50 * sw - 0.03, 0, 0.03); b.thighR.rotation.set(0.50 * sw - 0.03, 0, -0.03);
      b.calfL.rotation.set(0.09 + 0.66 * Math.max(0, Math.sin(p + 1.85)), 0, 0);
      b.calfR.rotation.set(0.09 + 0.66 * Math.max(0, Math.sin(p + 1.85 + Math.PI)), 0, 0);
      // arms: swing from the shoulder with soft elbow follow-through, slight cross-body
      b.armL.rotation.set(0.38 * sw * ab - 0.02, -0.05 * sw, 0.115 + 0.025 * sw);
      b.armR.rotation.set(-0.38 * sw * ab - 0.02, 0.05 * sw, -0.115 + 0.025 * sw);
      b.foreL.rotation.set(-0.2 - 0.34 * Math.max(0, -sw) * ab, 0, 0);
      b.foreR.rotation.set(-0.2 - 0.34 * Math.max(0, sw) * ab, 0, 0);
      // head: stays level, tiny nod + counter-rotation against the shoulder twist
      b.head.rotation.set(0.035 - 0.02 * sw2, -sw * 0.045, -sw * 0.02);
      this.inner.position.y = 0.02 * Math.abs(cw);
      this.inner.position.x = -sw * 0.02;
    } else {
      const a = this._alive(t, 1);
      b.hips.rotation.set(0.02, 0, -a.sway * 0.035);
      b.thighL.rotation.set(0.02, 0, 0.04); b.thighR.rotation.set(-0.02, 0, -0.04);
      b.calfL.rotation.set(0.03, 0, 0); b.calfR.rotation.set(0.03, 0, 0);
      b.armL.rotation.set(0.03, 0, 0.1 + a.br * 0.01); b.armR.rotation.set(0.03, 0, -0.1 - a.br * 0.01);
      b.foreL.rotation.set(-0.18 - a.br * 0.02, 0, 0); b.foreR.rotation.set(-0.18 - a.br * 0.02, 0, 0);
      b.head.rotation.set(0.03 + Math.sin(t * 0.5) * 0.03, Math.sin(t * 0.37 + 1) * 0.16, a.sway * 0.03);
    }
  }

  _chat(t) {
    const b = this.b, tw = this._tw || (this._tw = { sway: 0, br: 0 });
    const s = Math.sin(t * 1.1), s2 = Math.sin(t * 2.3 + 1.3);
    const hy = Math.sin(t * 0.33 + 0.7) * 0.05;
    b.hips.rotation.set(0.02, hy, tw.sway * 0.07);
    if (b.body) b.body.rotation.y = Math.sin(t * 0.4 + 0.5) * 0.08 + s2 * 0.03;
    b.head.rotation.set(Math.sin(t * 1.7) * 0.06 + 0.03 + tw.br * 0.015, Math.sin(t * 0.6 + 1) * 0.22 - hy * 0.5, s2 * 0.04 + tw.sway * 0.045);
    b.thighL.rotation.set(0.015, 0, 0.05 + tw.sway * 0.04); b.thighR.rotation.set(-0.015, 0, -0.05 + tw.sway * 0.04);
    b.calfL.rotation.set(0.02, 0, 0); b.calfR.rotation.set(0.05, 0, 0);
    if ((this.def.gesture | 0) === 0) {
      b.armL.rotation.set(-0.42 + Math.sin(t * 2.1) * 0.22, 0, 0.3 + s2 * 0.1);
      b.foreL.rotation.set(-1.1 + Math.sin(t * 2.1 + 0.8) * 0.35, 0, 0);
      b.armR.rotation.set(-0.04 + tw.br * 0.02, -0.04, -0.14 - tw.sway * 0.03); b.foreR.rotation.set(-0.36 - tw.br * 0.04, 0, 0);
    } else {
      b.armR.rotation.set(-0.42 + Math.sin(t * 2.1) * 0.22, 0, -0.3 - s2 * 0.1);
      b.foreR.rotation.set(-1.1 + Math.sin(t * 2.1 + 0.8) * 0.35, 0, 0);
      b.armL.rotation.set(-0.04 + tw.br * 0.02, 0.04, 0.14 - tw.sway * 0.03); b.foreL.rotation.set(-0.36 - tw.br * 0.04, 0, 0);
    }
  }

  _dance(t) {
    const b = this.b, st = (this.def.style | 0) % 3;
    const w = t * 5.4, h = w * 0.5;
    if (st === 0) {
      const bounce = Math.abs(Math.sin(w));
      this.inner.position.y = bounce * 0.06;
      b.hips.rotation.set(0.03, Math.sin(h) * 0.12, Math.sin(h) * 0.1);
      if (b.body) b.body.rotation.set(0.02, -Math.sin(h) * 0.18, -Math.sin(h) * 0.06);
      b.armL.rotation.set(-0.2 + 0.3 * Math.sin(w), 0, 1.2 + 0.9 * Math.sin(h));
      b.armR.rotation.set(-0.2 - 0.3 * Math.sin(w), 0, -(1.2 + 0.9 * Math.sin(h + Math.PI)));
      b.foreL.rotation.set(-0.5, 0, 0); b.foreR.rotation.set(-0.5, 0, 0);
      b.thighL.rotation.set(-0.1 - bounce * 0.3, 0, 0.06); b.thighR.rotation.set(-0.1 - bounce * 0.3, 0, -0.06);
      b.calfL.rotation.set(bounce * 0.5, 0, 0); b.calfR.rotation.set(bounce * 0.5, 0, 0);
      b.head.rotation.set(-0.1 + 0.12 * Math.sin(w), Math.sin(h) * 0.06, 0);
    } else if (st === 1) {
      this.inner.position.y = Math.abs(Math.sin(w)) * 0.03;
      b.hips.rotation.set(0.02, Math.sin(h) * 0.16, Math.sin(h) * 0.16);
      if (b.body) b.body.rotation.set(0.01, -Math.sin(h) * 0.18, -Math.sin(h) * 0.07);
      b.armL.rotation.set(-0.35 + 0.5 * Math.sin(h), 0, 0.5 + 0.35 * Math.sin(w));
      b.armR.rotation.set(-0.35 - 0.5 * Math.sin(h), 0, -(0.5 + 0.35 * Math.sin(w)));
      b.foreL.rotation.set(-0.9, 0, 0); b.foreR.rotation.set(-0.9, 0, 0);
      b.thighL.rotation.set(-0.15 - 0.2 * Math.max(0, Math.sin(w)), 0, 0.07);
      b.thighR.rotation.set(-0.15 - 0.2 * Math.max(0, -Math.sin(w)), 0, -0.07);
      b.calfL.rotation.set(0.2 + 0.3 * Math.max(0, Math.sin(w)), 0, 0);
      b.calfR.rotation.set(0.2 + 0.3 * Math.max(0, -Math.sin(w)), 0, 0);
      b.head.rotation.set(0.02, Math.sin(h) * 0.2, Math.sin(h) * 0.03);
    } else {
      this.inner.position.y = Math.abs(Math.sin(w)) * 0.028;
      b.hips.rotation.set(0, Math.sin(h) * 0.15, Math.sin(h) * 0.05);
      if (b.body) b.body.rotation.set(0.01, -Math.sin(h) * 0.14, -Math.sin(h) * 0.04);
      b.armL.rotation.set(-0.3, 0, 0.4 + 1.7 * Math.max(0, Math.sin(h)));
      b.armR.rotation.set(-0.3, 0, -(0.4 + 1.7 * Math.max(0, -Math.sin(h))));
      b.foreL.rotation.set(-0.35, 0, 0); b.foreR.rotation.set(-0.35, 0, 0);
      b.thighL.rotation.set(-0.1, 0, 0.06); b.thighR.rotation.set(-0.1, 0, -0.06);
      b.calfL.rotation.set(0.22 + 0.2 * Math.max(0, Math.sin(w)), 0, 0);
      b.calfR.rotation.set(0.22 + 0.2 * Math.max(0, -Math.sin(w)), 0, 0);
      b.head.rotation.set(-0.03, Math.sin(h) * 0.22, 0);
    }
  }

  _cheer(t) {
    const b = this.b, w = t * 6.2;
    this.inner.position.y = Math.abs(Math.sin(w)) * 0.07;
    b.hips.rotation.set(0, 0, Math.sin(w * 0.5) * 0.06);
    if (b.body) b.body.rotation.set(0.01, Math.sin(w * 0.5) * 0.06, -Math.sin(w * 0.5) * 0.05);
    b.armL.rotation.set(-0.1, 0, 2.3 + 0.25 * Math.sin(w));
    b.armR.rotation.set(-0.1, 0, -(2.3 + 0.25 * Math.sin(w + 0.7)));
    b.foreL.rotation.set(-0.25, 0, 0); b.foreR.rotation.set(-0.25, 0, 0);
    b.thighL.rotation.set(-0.1, 0, 0.07); b.thighR.rotation.set(-0.1, 0, -0.07);
    b.calfL.rotation.set(0.18 + Math.abs(Math.sin(w)) * 0.3, 0, 0);
    b.calfR.rotation.set(0.18 + Math.abs(Math.sin(w)) * 0.3, 0, 0);
    b.head.rotation.set(-0.14, Math.sin(t * 0.8) * 0.1, 0);
  }

  _photo(t) {
    const b = this.b, st = (this.def.style | 0) % 3;
    if (st === 0) {
      const w = Math.sin(t * 1.4);
      b.hips.rotation.set(0, 0, 0.04 + 0.045 * w);
      if (b.body) b.body.rotation.set(0.02, -0.06 + 0.08 * w, 0.02);
      b.head.rotation.set(-0.05, 0.18 + 0.1 * w, 0.1);
      b.armL.rotation.set(0.15, 0, 0.62); b.foreL.rotation.set(-1.25, 0, 0.4);
      b.armR.rotation.set(-0.55, 0, -2.0 - 0.12 * w); b.foreR.rotation.set(-1.85, 0, 0);
      b.thighL.rotation.set(0, 0, 0.05); b.calfL.rotation.set(0, 0, 0);
      b.thighR.rotation.set(-0.12, 0, -0.13); b.calfR.rotation.set(0.22, 0, 0);
    } else if (st === 1) {
      const w = Math.sin(t * 3.1);
      this.inner.position.y = Math.abs(w) * 0.02;
      b.hips.rotation.set(0, 0, w * 0.05);
      if (b.body) b.body.rotation.set(0.01, -w * 0.07, 0.01);
      b.head.rotation.set(-0.12, 0, 0);
      b.armL.rotation.set(-0.15, 0, 2.3 + 0.2 * w);
      b.armR.rotation.set(-0.15, 0, -(2.3 + 0.2 * Math.sin(t * 3.1 + 1)));
      b.foreL.rotation.set(-0.3, 0, 0); b.foreR.rotation.set(-0.3, 0, 0);
      b.thighL.rotation.set(0, 0, 0.06); b.thighR.rotation.set(0, 0, -0.06);
      b.calfL.rotation.set(0.05, 0, 0); b.calfR.rotation.set(0.05, 0, 0);
    } else {
      const w = Math.sin(t * 0.9);
      b.hips.rotation.set(0.05 + 0.04 * w, 0, 0.03 * Math.sin(t * 0.6));
      if (b.body) b.body.rotation.set(0.05 + 0.025 * w, 0.02 * Math.sin(t * 0.6), 0.02 * Math.sin(t * 0.6));
      b.head.rotation.set(0.12, 0.1 * w, 0);
      b.armL.rotation.set(-1.35 + 0.12 * w, 0, 0.32); b.foreL.rotation.set(-0.75, 0, 0);
      b.armR.rotation.set(-1.55 + 0.12 * w, 0, -0.2); b.foreR.rotation.set(-0.7, 0, 0);
      b.thighL.rotation.set(-0.06, 0, 0.08); b.thighR.rotation.set(-0.06, 0, -0.08);
      b.calfL.rotation.set(0.05, 0, 0); b.calfR.rotation.set(0.05, 0, 0);
    }
  }

  _shower(t) {
    const b = this.b, a = t * 2.2, tw = this._tw || (this._tw = { sway: 0, br: 0 });
    b.hips.rotation.set(0.03, Math.sin(a * 0.5) * 0.05, Math.sin(a * 0.5) * 0.06);
    if (b.body) b.body.rotation.set(0.02, Math.sin(a * 0.5) * 0.12, tw.sway * 0.03);
    b.head.rotation.set(-0.15 + Math.sin(a * 0.5) * 0.1, Math.sin(a * 0.31) * 0.35, Math.sin(a * 0.5) * 0.04);
    b.armL.rotation.set(-0.25, 0, 2.25 + Math.sin(a) * 0.28);
    b.armR.rotation.set(-0.25, 0, -(2.2 + Math.sin(a + 1.6) * 0.28));
    b.foreL.rotation.set(-1.25, 0, 0); b.foreR.rotation.set(-1.25, 0, 0);
    b.thighL.rotation.set(0, 0, 0.1); b.thighR.rotation.set(0, 0, -0.1);
    b.calfL.rotation.set(0.08, 0, 0); b.calfR.rotation.set(0.08, 0, 0);
  }

  _sit(t) {
    const b = this.b, seat = this.def.seat ?? 0.46;
    b.hips.position.y = this.hipsRestY + (seat + 0.05 - 0.95 * this.s) / this.s;
    b.hips.rotation.set(0.05, 0, Math.sin(t * 0.8) * 0.025);
    if (b.body) b.body.rotation.set(0.02 + Math.sin(t * 1.4) * 0.012, Math.sin(t * 0.4) * 0.05, 0);
    b.thighL.rotation.set(-1.42, 0, 0.08); b.thighR.rotation.set(-1.42, 0, -0.08);
    b.calfL.rotation.set(1.42, 0, 0); b.calfR.rotation.set(1.42, 0, 0);
    b.armL.rotation.set(-0.42, 0, 0.12); b.armR.rotation.set(-0.42, 0, -0.12);
    b.foreL.rotation.set(-0.95, 0, 0); b.foreR.rotation.set(-0.95, 0, 0);
    b.head.rotation.set(0.03 + Math.sin(t * 0.9) * 0.03, Math.sin(t * 0.45) * 0.3, Math.sin(t * 0.7) * 0.03);
    this.inner.position.x = 0;
    this.inner.position.y = 0;
  }

  _lounge(t) {
    const b = this.b, seat = this.def.seat ?? 0.45, rc = this.def.recline ?? 0.45;
    b.hips.position.y = this.hipsRestY + (seat + 0.05 - 0.95 * this.s) / this.s;
    b.hips.rotation.set(-rc, 0, 0);
    if (b.body) b.body.rotation.set(0.02 + Math.sin(t * 1.3) * 0.01, Math.sin(t * 0.35) * 0.04, 0);
    b.thighL.rotation.set(-(1.15 - rc * 0.45), 0, 0.06); b.thighR.rotation.set(-(1.15 - rc * 0.45), 0, -0.06);
    b.calfL.rotation.set(0.5 + rc * 0.5, 0, 0); b.calfR.rotation.set(0.5 + rc * 0.5, 0, 0);
    b.armL.rotation.set(-0.45, 0, 0.42); b.armR.rotation.set(-0.45, 0, -0.42);
    b.foreL.rotation.set(-0.55, 0, 0); b.foreR.rotation.set(-0.55, 0, 0);
    b.head.rotation.set(rc * 0.75, Math.sin(t * 0.4) * 0.25, 0);
    this.inner.position.x = 0;
    this.inner.position.y = 0;
  }

  _swim(t) {
    const b = this.b, still = !!this.def.still;
    const wy = this.def.waterY ?? -0.15;
    const bob = Math.sin(t * 1.6) * (still ? 0.018 : 0.035);
    this.group.position.y = wy - 1.2 + bob;
    this.group.rotation.y = this.baseRy + Math.sin(t * 0.5) * 0.12;
    if (b.hips) b.hips.position.y = this.hipsRestY;
    this.inner.position.x = 0;
    this.inner.position.y = 0;
    b.hips.rotation.set(0.08, 0, Math.sin(t * 0.9) * 0.04);
    if (b.body) b.body.rotation.set(0.04, 0, Math.sin(t * 0.9) * 0.05);
    b.head.rotation.set(-0.05, Math.sin(t * 0.4) * 0.3, Math.sin(t * 0.9) * -0.03);
    if (still) {
      b.armL.rotation.set(-0.35 + Math.sin(t * 1.1) * 0.12, 0, 0.7 + Math.sin(t * 1.3) * 0.1);
      b.armR.rotation.set(-0.35 + Math.sin(t * 1.1 + 1.5) * 0.12, 0, -0.7 - Math.sin(t * 1.3 + 1.5) * 0.1);
      b.foreL.rotation.set(-0.5, 0, 0); b.foreR.rotation.set(-0.5, 0, 0);
    } else {
      const a = t * 2.0;
      b.armL.rotation.set(-0.5 + Math.sin(a) * 0.45, 0, 0.95 + Math.sin(a + 1.57) * 0.35);
      b.armR.rotation.set(-0.5 + Math.sin(a + Math.PI) * 0.45, 0, -0.95 - Math.sin(a + 1.57 + Math.PI) * 0.35);
      b.foreL.rotation.set(-0.7 + Math.sin(a) * 0.25, 0, 0);
      b.foreR.rotation.set(-0.7 - Math.sin(a) * 0.25, 0, 0);
    }
    b.thighL.rotation.set(-0.3 + Math.sin(t * 1.6) * 0.12, 0, 0.1);
    b.thighR.rotation.set(-0.3 - Math.sin(t * 1.6) * 0.12, 0, -0.1);
    b.calfL.rotation.set(0.55, 0, 0); b.calfR.rotation.set(0.55, 0, 0);
  }

  dispose() {
    if (this._blood) {
      for (const m of this._blood) if (m.parent) m.parent.remove(m);
      this._blood = null;
    }
    if (this.ring) {
      if (this.ring.parent) this.ring.parent.remove(this.ring);
      this.ring.material.dispose();
      this.ring = null;
    }
  }
}
