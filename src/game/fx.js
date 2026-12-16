// Lightweight 3D feedback helpers: canvas text signs, speech bubbles, particle bursts, splat decals.
import * as THREE from 'three';

const _texCache = new Map();

export function textTexture(text, opts = {}) {
  const key = text + '|' + JSON.stringify(opts);
  if (_texCache.has(key)) return _texCache.get(key);
  const w = opts.tw || opts.w || 256, h = opts.th || opts.h || 96;
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  const bg = opts.bg || 'rgba(20,14,10,0.88)';
  const fg = opts.fg || '#fff4e0';
  const r = opts.radius != null ? opts.radius : 22;
  g.clearRect(0, 0, w, h);
  if (opts.border) {
    g.fillStyle = opts.border;
    roundRect(g, 2, 2, w - 4, h - 4, r);
    g.fill();
    g.fillStyle = bg;
    roundRect(g, 2 + (opts.bw || 4), 2 + (opts.bw || 4), w - 4 - 2 * (opts.bw || 4), h - 4 - 2 * (opts.bw || 4), Math.max(2, r - 4));
    g.fill();
  } else {
    g.fillStyle = bg;
    roundRect(g, 2, 2, w - 4, h - 4, r);
    g.fill();
  }
  if (opts.tail) {
    g.beginPath();
    g.moveTo(w * 0.42, h - 5);
    g.lineTo(w * 0.5, h + 8);
    g.lineTo(w * 0.58, h - 5);
    g.closePath();
    g.fillStyle = opts.tailColor || (opts.border || bg);
    g.fill();
  }
  g.fillStyle = fg;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  const size = opts.size || Math.floor(h * 0.52);
  g.font = `${opts.weight || 700} ${size}px "Microsoft YaHei","PingFang SC","Noto Sans SC",sans-serif`;
  g.fillText(text, w / 2, h / 2 + (opts.dy || 0));
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 2;
  _texCache.set(key, tex);
  return tex;
}

function roundRect(g, x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2);
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

/** flat textured sign panel (axis 'x' faces +z, 'z' faces +x) */
export function signPanel(text, opts = {}) {
  const tex = textTexture(text, opts);
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, side: opts.doubleSide ? THREE.DoubleSide : THREE.FrontSide });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(opts.pw || (opts.tw ? 0.9 : (opts.w || 0.8)) , opts.ph || (opts.th ? 0.3 : (opts.h || 0.3))), mat);
  mesh.renderOrder = 4;
  return mesh;
}

/** Speech bubbles: pooled sprites with cached text textures. Attach to a parent group. */
export class Speech {
  constructor(parent) {
    this.parent = parent;
    this.active = [];
    this.scene = null;
  }

  say(text, x, y, z, opts = {}) {
    const sc = opts.scale || 1;
    const mat = new THREE.SpriteMaterial({
      map: textTexture(text, { tail: true, bg: opts.bg || 'rgba(255,250,240,0.96)', fg: opts.fg || '#3a2416',
        border: opts.border || '#ffb347', bw: 5, radius: 26, tailColor: opts.border || '#ffb347', size: opts.size || 46, w: 256, h: 108 }),
      transparent: true, depthTest: false, depthWrite: false, opacity: 1,
    });
    const sp = new THREE.Sprite(mat);
    sp.position.set(x, y, z);
    sp.scale.set(0.36 * sc, 0.15 * sc, 1);
    sp.renderOrder = 20;
    sp.userData.baseY = y;
    this.parent.add(sp);
    this.active.push({ sp, t: 0, dur: opts.dur || 1.35 });
    if (this.active.length > 16) this._kill(0);
  }

  _kill(i) {
    const it = this.active[i];
    if (!it) return;
    this.parent.remove(it.sp);
    it.sp.material.dispose();
    this.active.splice(i, 1);
  }

  update(dt) {
    for (let i = this.active.length - 1; i >= 0; i--) {
      const it = this.active[i];
      it.t += dt;
      const k = it.t / it.dur;
      if (k >= 1) { this._kill(i); continue; }
      it.sp.position.y = it.sp.userData.baseY + 0.1 * Math.min(1, k * 3) + 0.04 * k;
      const pop = k < 0.14 ? 0.6 + 0.4 * (k / 0.14) : 1;
      it.sp.scale.set(0.36 * pop, 0.15 * pop, 1);
      it.sp.material.opacity = k > 0.72 ? Math.max(0, 1 - (k - 0.72) / 0.28) : 1;
    }
  }

  clear() {
    while (this.active.length) this._kill(0);
  }
}

/** Small pooled particle bursts (sparks, goo droplets, smoke puffs). */
export class Particles {
  constructor(parent) {
    this.parent = parent;
    this.active = [];
    this.geo = new THREE.SphereGeometry(1, 8, 6);
    this.mats = new Map();
  }

  _mat(color, opacity = 1) {
    const key = color + '|' + opacity;
    if (!this.mats.has(key)) {
      this.mats.set(key, new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 }));
    }
    return this.mats.get(key);
  }

  burst(x, y, z, opts = {}) {
    const n = opts.count || 8;
    const color = opts.color || '#8fd14f';
    const spread = opts.spread ?? 1.2;
    const up = opts.up ?? 1.4;
    const size = opts.size || 0.022;
    const life = opts.life || 0.6;
    const col2 = opts.color2 || null;
    for (let i = 0; i < n; i++) {
      const m = new THREE.Mesh(this.geo, this._mat(col2 && i % 2 ? col2 : color, 1));
      const s = size * (0.55 + Math.random() * 0.9);
      m.scale.setScalar(s);
      m.position.set(x + (Math.random() - 0.5) * 0.05, y + Math.random() * 0.03, z + (Math.random() - 0.5) * 0.05);
      const a = Math.random() * Math.PI * 2;
      const sp = spread * (0.35 + Math.random() * 0.85);
      this.parent.add(m);
      this.active.push({
        m, t: 0, life: life * (0.6 + Math.random() * 0.7),
        vx: Math.cos(a) * sp, vy: up * (0.45 + Math.random() * 0.9), vz: Math.sin(a) * sp,
        s0: s, grav: opts.grav ?? 6.5, drag: opts.drag ?? 0.6,
      });
    }
    if (this.active.length > 90) {
      for (let i = 0; i < this.active.length - 90; i++) { this.parent.remove(this.active[i].m); }
      this.active.splice(0, this.active.length - 90);
    }
  }

  update(dt) {
    for (let i = this.active.length - 1; i >= 0; i--) {
      const p = this.active[i];
      p.t += dt;
      const k = p.t / p.life;
      if (k >= 1) { this.parent.remove(p.m); this.active.splice(i, 1); continue; }
      p.vy -= p.grav * dt;
      const d = Math.exp(-p.drag * dt);
      p.vx *= d; p.vz *= d;
      p.m.position.x += p.vx * dt; p.m.position.y += p.vy * dt; p.m.position.z += p.vz * dt;
      if (p.m.position.y < 0.012) { p.m.position.y = 0.012; p.vy = -p.vy * 0.25; }
      p.m.scale.setScalar(p.s0 * (1 - k * 0.55));
    }
  }

  clear() {
    for (const p of this.active) this.parent.remove(p.m);
    this.active.length = 0;
  }
}

/** Persistent squashed-insect splats (flat blobs on the ground). */
export class Splats {
  constructor(parent, max = 24) {
    this.parent = parent;
    this.max = max;
    this.list = [];
    this.geo = new THREE.CircleGeometry(1, 14);
  }

  add(x, z, opts = {}) {
    const color = opts.color || '#7cc242';
    const col2 = opts.color2 || '#d6e86a';
    const R = opts.size || 0.085;
    const g = new THREE.Group();
    const m1 = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.92, depthWrite: false });
    const m2 = new THREE.MeshBasicMaterial({ color: col2, transparent: true, opacity: 0.9, depthWrite: false });
    const blobs = [[0, 0, 1.0], [0.55, 0.3, 0.5], [-0.5, 0.35, 0.42], [0.15, -0.55, 0.46], [-0.3, -0.4, 0.34]];
    blobs.forEach(([ox, oz, s], i) => {
      const m = new THREE.Mesh(this.geo, i === 0 ? m1 : m2);
      m.rotation.x = -Math.PI / 2;
      m.rotation.z = Math.random() * 6;
      m.scale.set(R * s * (1 + (i ? Math.random() * 0.4 : 0.2)), R * s * (0.75 + Math.random() * 0.35), 1);
      m.position.set(ox * R, 0.008 + i * 0.0006, oz * R);
      m.renderOrder = 1;
      g.add(m);
    });
    g.position.set(x, 0, z);
    g.rotation.y = Math.random() * 6.28;
    this.parent.add(g);
    this.list.push({ g, mats: [m1, m2] });
    if (this.list.length > this.max) {
      const old = this.list.shift();
      this.parent.remove(old.g);
      old.mats.forEach((m) => m.dispose());
    }
  }

  clear() {
    for (const it of this.list) { this.parent.remove(it.g); it.mats.forEach((m) => m.dispose()); }
    this.list.length = 0;
  }
}
