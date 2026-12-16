// 1F back garden: lawn, hedges, flower beds, squashable insects and the orange cat boss.
// Entry is through the glass doorway at the south wall of the pool terrace.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { Bucket } from './stairs.js';
import { signPanel } from './fx.js';
import { CAR } from './config.js';

const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const damp = (cur, target, lambda, dt) => cur + (target - cur) * (1 - Math.exp(-lambda * dt));
function angLerp(a, b, t) {
  let d = (b - a) % TAU;
  if (d > Math.PI) d -= TAU; else if (d < -Math.PI) d += TAU;
  return a + d * t;
}

export const YARD = { x0: -13.5, x1: 13.5, z0: 12.0, z1: 30.0 };
const TREES = [[-10.2, 26.2], [10.0, 25.8], [10.9, 16.9]];
const LANTERNS = [[-4.8, 15.0], [11.6, 14.1], [-11.8, 21.0], [4.6, 28.4]];
const BUSHES = [[-12.2, 13.2, 0.5], [12.15, 13.25, 0.48], [-12.2, 24.4, 0.46], [12.2, 24.5, 0.5], [-6.6, 24.9, 0.42], [6.8, 21.6, 0.4]];

export const YARD_HIDES = [
  { x: -11.3, z: 27.7, note: '院子西南角树荫下' },
  { x: 11.5, z: 28.0, note: '院子东南角灌木旁' },
  { x: -10.9, z: 16.2, note: '院子西侧草坪' },
  { x: 10.2, z: 14.3, note: '院子东侧灯笼附近' },
  { x: -3.2, z: 13.6, note: '后门外台阶旁' },
];

export function addYardColliders(cs) {
  cs.add(YARD.x0, YARD.x0 + 0.65, YARD.z0, YARD.z1, 'yard');
  cs.add(YARD.x1 - 0.65, YARD.x1, YARD.z0, YARD.z1, 'yard');
  cs.add(YARD.x0, YARD.x1, YARD.z1 - 0.65, YARD.z1, 'yard');
  cs.add(-7.3, -2.1, 12.05, 12.8, 'yard');
  cs.add(2.1, 7.3, 12.05, 12.8, 'yard');
  for (const [tx, tz] of TREES) cs.add(tx - 0.2, tx + 0.2, tz - 0.2, tz + 0.2, 'yard');
  for (const [lx, lz] of LANTERNS) cs.add(lx - 0.12, lx + 0.12, lz - 0.12, lz + 0.12, 'yard');
  cs.add(-0.44, 0.44, 20.06, 20.94, 'yard');
}

function raySphere(ox, oy, oz, dx, dy, dz, cx, cy, cz, r) {
  const ex = ox - cx, ey = oy - cy, ez = oz - cz;
  const b = ex * dx + ey * dy + ez * dz;
  const c = ex * ex + ey * ey + ez * ez - r * r;
  if (c > 0 && b > 0) return -1;
  const disc = b * b - c;
  if (disc < 0) return -1;
  const t = -b - Math.sqrt(disc);
  return t < 0 ? 0 : t;
}

function makeLawnTexture() {
  const cv = document.createElement('canvas');
  cv.width = 256; cv.height = 256;
  const g = cv.getContext('2d');
  g.fillStyle = '#5f9142';
  g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 16; i++) {
    g.fillStyle = i % 2 ? 'rgba(255,255,255,0.045)' : 'rgba(0,0,0,0.045)';
    g.fillRect(0, i * 16, 256, 16);
  }
  for (let i = 0; i < 2600; i++) {
    const x = Math.random() * 256, y = Math.random() * 256;
    const l = Math.random();
    g.strokeStyle = l > 0.55 ? 'rgba(150,200,100,0.5)' : l > 0.25 ? 'rgba(58,104,46,0.55)' : 'rgba(190,220,120,0.35)';
    g.lineWidth = 1;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + (Math.random() - 0.5) * 2.4, y - 2 - Math.random() * 3.5);
    g.stroke();
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(6, 4);
  tex.anisotropy = 4;
  return tex;
}

// ------------------------------------------------------------------ insects
const INSECT_DEFS = [
  { kind: 'mantis', label: '螳螂', x: -5.4, z: 22.6, r: 0.13, hitR: 0.11, size: 0.15, col: '#79c14f', col2: '#c7e27a' },
  { kind: 'mantis', label: '螳螂', x: 7.6, z: 24.4, r: 0.13, hitR: 0.11, size: 0.15, col: '#79c14f', col2: '#c7e27a' },
  { kind: 'beetle', label: '甲虫', x: -7.8, z: 18.8, r: 0.075, hitR: 0.075, size: 0.085, col: '#6b5a2e', col2: '#c9b25e', variant: 0 },
  { kind: 'beetle', label: '甲虫', x: 4.2, z: 15.4, r: 0.075, hitR: 0.075, size: 0.085, col: '#2f4f7a', col2: '#7fb2dd', variant: 1 },
  { kind: 'beetle', label: '甲虫', x: 3.4, z: 26.8, r: 0.075, hitR: 0.075, size: 0.085, col: '#3a6b34', col2: '#a8dc7c', variant: 2 },
  { kind: 'hopper', label: '蚱蜢', x: -4.2, z: 19.6, r: 0.07, hitR: 0.07, size: 0.08, col: '#8cc247', col2: '#d9ee8f' },
  { kind: 'hopper', label: '蚱蜢', x: 6.8, z: 19.8, r: 0.07, hitR: 0.07, size: 0.08, col: '#8cc247', col2: '#d9ee8f' },
  { kind: 'hopper', label: '蚱蜢', x: -8.6, z: 23.4, r: 0.07, hitR: 0.07, size: 0.08, col: '#8cc247', col2: '#d9ee8f' },
  { kind: 'caterpillar', label: '毛毛虫', x: -3.4, z: 19.0, r: 0.065, hitR: 0.06, size: 0.07, col: '#c9d148', col2: '#f0f29a' },
  { kind: 'caterpillar', label: '毛毛虫', x: 5.6, z: 23.2, r: 0.065, hitR: 0.06, size: 0.07, col: '#c9d148', col2: '#f0f29a' },
  { kind: 'caterpillar', label: '毛毛虫', x: 8.4, z: 15.6, r: 0.065, hitR: 0.06, size: 0.07, col: '#c9d148', col2: '#f0f29a' },
];

const _mats = {};
function mat(color, rough = 0.65, metal = 0.0) {
  const k = color + '|' + rough + '|' + metal;
  if (!_mats[k]) _mats[k] = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
  return _mats[k];
}
function addMesh(parent, geo, m, x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) {
  const mesh = new THREE.Mesh(geo, m);
  mesh.position.set(x, y, z);
  mesh.rotation.set(rx, ry, rz);
  mesh.scale.set(sx, sy, sz);
  parent.add(mesh);
  return mesh;
}

const G = {
  sphere: new THREE.SphereGeometry(1, 9, 7),
  sphereLo: new THREE.SphereGeometry(1, 7, 5),
  box: new THREE.BoxGeometry(1, 1, 1),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 7),
  cone: new THREE.ConeGeometry(1, 1, 5),
};
Object.values(G).forEach((g) => { g.userData.keep = true; });

function buildInsectMesh(kind, d) {
  const root = new THREE.Group();
  const g = new THREE.Group();
  root.add(g);
  const body = { root, g };
  if (kind === 'mantis') {
    const green = mat('#6fbf47', 0.55), dark = mat('#4e9a38', 0.6), cream = mat('#d7ec9a', 0.6), eye = mat('#1b2a12', 0.3);
    addMesh(g, G.sphere, green, 0, 0.052, -0.085, 0, 0, 0, 0.036, 0.032, 0.085);       // abdomen
    addMesh(g, G.sphere, cream, 0, 0.058, -0.075, 0, 0, 0, 0.03, 0.016, 0.082);       // wing case
    addMesh(g, G.cyl, green, 0, 0.064, 0.005, Math.PI / 2, 0, 0, 0.018, 0.115, 0.018); // thorax
    const head = new THREE.Group();
    head.position.set(0, 0.07, 0.085);
    g.add(head);
    addMesh(head, G.cone, green, 0, 0, 0, Math.PI / 2, Math.PI / 4, 0, 0.034, 0.05, 0.028);
    for (const sx of [-1, 1]) {
      addMesh(head, G.sphere, eye, sx * 0.024, 0.008, 0.005, 0, 0, 0, 0.013, 0.015, 0.013);
      addMesh(head, G.cyl, dark, sx * 0.012, 0.05, 0.03, 0.9, 0, sx * 0.35, 0.0035, 0.085, 0.0035);
      // raptorial forelegs
      const arm = new THREE.Group();
      arm.position.set(sx * 0.022, 0.048, 0.03);
      head.add(arm);
      addMesh(arm, G.box, green, sx * 0.012, -0.026, 0.024, 0.5, sx * -0.2, 0, 0.012, 0.062, 0.014);
      addMesh(arm, G.box, dark, sx * 0.016, -0.035, 0.06, 1.9, 0, 0, 0.011, 0.05, 0.012);
      addMesh(arm, G.box, cream, sx * 0.016, -0.036, 0.07, 2.6, 0, 0, 0.008, 0.03, 0.008);
      arm.userData.side = sx;
      (body.arms || (body.arms = [])).push(arm);
    }
    body.head = head;
    for (const sx of [-1, 1]) {
      addMesh(g, G.cyl, dark, sx * 0.045, 0.035, 0.02, Math.PI / 2, 0, sx * 0.6, 0.004, 0.07, 0.004);
      addMesh(g, G.cyl, dark, sx * 0.05, 0.032, -0.06, Math.PI / 2, 0, sx * 0.7, 0.004, 0.09, 0.004);
    }
  } else if (kind === 'beetle') {
    const shellCol = ['#3a5f9e', '#7a5a26', '#3f7a3a'][d.variant || 0];
    const shell = mat(shellCol, 0.25, 0.45), dark = mat('#16140f', 0.5);
    addMesh(g, G.sphere, shell, 0, 0.04, -0.008, 0, 0, 0, 0.042, 0.03, 0.058);
    addMesh(g, G.sphere, shell, 0, 0.044, 0.018, 0, 0, 0, 0.036, 0.026, 0.038);
    addMesh(g, G.cyl, shell, 0, 0.041, -0.004, Math.PI / 2, 0, 0, 0.0025, 0.11, 0.0025);
    addMesh(g, G.sphere, dark, 0, 0.032, 0.052, 0, 0, 0, 0.022, 0.018, 0.02);
    for (const sx of [-1, 1]) {
      addMesh(g, G.cyl, dark, sx * 0.02, 0.06, 0.07, 0.8, 0, sx * 0.4, 0.0025, 0.05, 0.0025);
      for (const zz of [-0.04, 0.0, 0.04]) addMesh(g, G.box, dark, sx * 0.04, 0.022, zz, 0, 0, sx * 0.5, 0.036, 0.005, 0.007);
    }
  } else if (kind === 'rat') {
    const fur = mat('#6f6660', 0.85), furD = mat('#4f4842', 0.85), pink = mat('#e79aa0', 0.6), dark = mat('#17130f', 0.4), tooth = mat('#f3ead2', 0.5);
    addMesh(g, G.sphere, fur, 0, 0.068, -0.035, 0, 0, 0, 0.068, 0.062, 0.115);
    addMesh(g, G.sphere, fur, 0, 0.074, 0.055, 0, 0, 0, 0.052, 0.05, 0.075);
    addMesh(g, G.sphere, furD, 0, 0.05, -0.02, 0, 0, 0, 0.05, 0.036, 0.09);
    const head = new THREE.Group();
    head.position.set(0, 0.078, 0.125);
    g.add(head);
    addMesh(head, G.sphere, fur, 0, 0, 0, 0, 0, 0, 0.044, 0.042, 0.052);
    addMesh(head, G.cone, furD, 0, -0.012, 0.062, Math.PI / 2, 0, 0, 0.024, 0.05, 0.022);
    addMesh(head, G.sphere, pink, 0, -0.008, 0.088, 0, 0, 0, 0.011, 0.009, 0.009);
    for (const sx of [-1, 1]) {
      addMesh(head, G.sphere, pink, sx * 0.036, 0.038, -0.012, 0, 0, 0, 0.022, 0.024, 0.008);
      addMesh(head, G.sphere, dark, sx * 0.024, 0.014, 0.036, 0, 0, 0, 0.0085, 0.009, 0.008);
      addMesh(head, G.box, tooth, sx * 0.007, -0.026, 0.082, 0, 0, 0, 0.006, 0.014, 0.005);
      addMesh(head, G.cyl, dark, sx * 0.03, 0.03, 0.078, 1.05, 0, sx * 0.25, 0.0018, 0.06, 0.0018);
      addMesh(g, G.box, furD, sx * 0.052, 0.02, 0.03, 0, 0, 0, 0.02, 0.03, 0.03);
      addMesh(g, G.sphere, pink, sx * 0.06, 0.02, -0.075, 0, 0, 0, 0.028, 0.03, 0.055);
      addMesh(g, G.box, pink, sx * 0.062, 0.012, -0.03, 0, 0, 0, 0.018, 0.022, 0.04);
    }
    addMesh(g, G.cyl, pink, 0, 0.036, -0.16, 1.25, 0, 0, 0.009, 0.15, 0.009);
    addMesh(g, G.cyl, pink, 0, 0.01, -0.255, 1.55, 0.5, 0, 0.006, 0.13, 0.006);
    body.head = head;
  } else if (kind === 'hopper') {
    const green = mat('#7fbb3e', 0.55), dark = mat('#568a2c', 0.6), wing = mat('#a98a4a', 0.7);
    addMesh(g, G.sphere, green, 0, 0.042, 0, 0, 0, 0, 0.02, 0.022, 0.06);
    addMesh(g, G.sphere, green, 0, 0.05, 0.052, 0, 0, 0, 0.022, 0.024, 0.024);
    addMesh(g, G.box, wing, 0, 0.052, -0.035, -0.15, 0, 0, 0.026, 0.01, 0.075);
    addMesh(g, G.sphere, mat('#1a1a12', 0.3), 0.017, 0.058, 0.062, 0, 0, 0, 0.007, 0.008, 0.007);
    addMesh(g, G.sphere, mat('#1a1a12', 0.3), -0.017, 0.058, 0.062, 0, 0, 0, 0.007, 0.008, 0.007);
    for (const sx of [-1, 1]) {
      addMesh(g, G.cyl, dark, sx * 0.01, 0.075, 0.075, 0.7, 0, sx * 0.5, 0.002, 0.06, 0.002);
      // big bent hind legs
      addMesh(g, G.box, green, sx * 0.03, 0.055, -0.025, -0.7, 0, sx * 0.3, 0.012, 0.075, 0.016);
      addMesh(g, G.box, dark, sx * 0.038, 0.02, -0.01, 1.35, 0, 0, 0.008, 0.07, 0.008);
    }
  } else { // caterpillar
    const cols = ['#c9d148', '#a8c23a', '#d9de5e', '#b3cc44', '#98b53a'];
    for (let i = 0; i < 5; i++) {
      const s = 0.026 - i * 0.002;
      addMesh(g, G.sphereLo, mat(cols[i], 0.6), 0, 0.026 - i * 0.001, 0.06 - i * 0.034, 0, 0, 0, s, s * 0.9, s * 1.05);
    }
    addMesh(g, G.sphereLo, mat('#8a6a2c', 0.5), 0, 0.03, 0.09, 0, 0, 0, 0.024, 0.022, 0.022);
    addMesh(g, G.sphereLo, mat('#1a1a12', 0.3), 0.014, 0.036, 0.104, 0, 0, 0, 0.006, 0.006, 0.006);
    addMesh(g, G.sphereLo, mat('#1a1a12', 0.3), -0.014, 0.036, 0.104, 0, 0, 0, 0.006, 0.006, 0.006);
  }
  return body;
}
export { buildInsectMesh };

// ---- merge-once templates for the 1000-bug swarm: one mesh per shared material, geometry + material reused by every bug
const _swarmParts = {};
export function swarmTemplate(kind, variant) {
  const key = kind + '|' + variant;
  if (_swarmParts[key]) return _swarmParts[key];
  const tpl = buildInsectMesh(kind, { variant });
  tpl.root.updateMatrixWorld(true);
  const byMat = new Map();
  tpl.root.traverse((o) => {
    if (!o.isMesh) return;
    const geo = o.geometry.clone().applyMatrix4(o.matrixWorld);
    if (!byMat.has(o.material)) byMat.set(o.material, []);
    byMat.get(o.material).push(geo);
  });
  const parts = [];
  for (const [m, list] of byMat) {
    const geo = list.length === 1 ? list[0] : mergeGeometries(list, false);
    if (list.length > 1) list.forEach((g) => g.dispose());
    parts.push({ geo, mat: m });
  }
  return (_swarmParts[key] = parts);
}
export function buildSwarmMesh(kind, variant = 0) {
  const parts = swarmTemplate(kind, variant);
  const root = new THREE.Group();
  const meshes = [];
  for (const p of parts) {
    const mesh = new THREE.Mesh(p.geo, p.mat);
    mesh.userData.baseMat = p.mat;
    root.add(mesh);
    meshes.push(mesh);
  }
  return { root, meshes };
}

class Insect {
  constructor(def, parent) {
    this.kind = def.kind; this.label = def.label;
    this.r = def.r; this.hitR = def.hitR; this.baseSize = def.size;
    this.x = def.x; this.z = def.z; this.homeX = def.x; this.homeZ = def.z;
    this.y = 0; this.alive = true; this.heat = 0;
    this.yaw = Math.random() * TAU; this.homeYaw = this.yaw;
    this.phase = Math.random() * TAU;
    this.waitT = Math.random() * 2.5;
    this.hop = null; this.hopCd = 0;
    this.tx = this.x; this.tz = this.z;
    this.splatColor = def.col; this.splatColor2 = def.col2;
    this.splatR = this.kind === 'mantis' ? 0.16 : 0.1;
    this.body = buildInsectMesh(this.kind, def);
    this.mesh = this.body.root;
    const sc = this.kind === 'mantis' ? 1.0 : 1.0;
    this.mesh.scale.setScalar(sc);
    this.mesh.position.set(this.x, 0, this.z);
    this.mesh.rotation.y = this.yaw;
    parent.add(this.mesh);
  }

  update(dt, time, car) {
    if (!this.alive) return;
    const g = this.body.g;
    const dxc = car ? car.x - this.x : 1e3, dzc = car ? car.z - this.z : 1e3;
    const dc = Math.hypot(dxc, dzc);
    this.hopCd = Math.max(0, this.hopCd - dt);
    this.phase += dt;
    if (this.hop) {
      const hp = this.hop;
      hp.t += dt;
      const k = Math.min(1, hp.t / hp.dur);
      this.x = hp.x0 + (hp.x1 - hp.x0) * k;
      this.z = hp.z0 + (hp.z1 - hp.z0) * k;
      this.y = Math.sin(k * Math.PI) * hp.h;
      this.mesh.position.set(this.x, this.y, this.z);
      this.mesh.rotation.x = -0.35 * Math.cos(k * Math.PI);
      if (k >= 1) { this.hop = null; this.y = 0; this.mesh.position.y = 0; this.mesh.rotation.x = 0; }
      return;
    }
    if (this.kind === 'mantis') {
      const want = dc < 1.3 ? Math.atan2(dxc, dzc) : this.homeYaw + Math.sin(this.phase * 0.4) * 0.9;
      this.yaw = angLerp(this.yaw, want, 1 - Math.exp(-dt * 5));
      this.mesh.rotation.y = this.yaw;
      g.rotation.z = Math.sin(this.phase * 1.7) * 0.05;
      g.position.y = Math.abs(Math.sin(this.phase * 2.4)) * 0.006;
      if (this.body.head) {
        const hy = dc < 1.3 ? 0 : Math.sin(this.phase * 0.7) * 0.4;
        this.body.head.rotation.y = damp(this.body.head.rotation.y, clamp(hy, -0.5, 0.5), 6, dt);
      }
      if (this.body.arms) {
        const raise = dc < 0.85 ? 1 : 0;
        for (const arm of this.body.arms) {
          arm.rotation.x = damp(arm.rotation.x, -0.45 * raise - Math.sin(this.phase * 2.1) * 0.06, 8, dt);
        }
      }
      return;
    }
    if (this.kind === 'hopper' && dc < 0.85 && this.hopCd <= 0 && car) {
      const a = Math.atan2(-dxc, -dzc) + (Math.random() - 0.5) * 1.3;
      const dist = 0.55 + Math.random() * 0.2;
      this.hop = {
        t: 0, dur: 0.3, x0: this.x, z0: this.z,
        x1: clamp(this.x + Math.sin(a) * dist, YARD.x0 + 1.0, YARD.x1 - 1.0),
        z1: clamp(this.z + Math.cos(a) * dist, YARD.z0 + 1.1, YARD.z1 - 1.2),
        h: 0.2 + Math.random() * 0.08,
      };
      this.hopCd = 0.85 + Math.random() * 0.55;
      this.yaw = a; this.mesh.rotation.y = a;
      return;
    }
    // wander
    let speed = this.kind === 'caterpillar' ? 0.07 : 0.16;
    if (this.kind !== 'caterpillar' && dc < 0.55 && car) {
      this.tx = clamp(this.x - dxc * 2.2, YARD.x0 + 1.0, YARD.x1 - 1.0);
      this.tz = clamp(this.z - dzc * 2.2, YARD.z0 + 1.15, YARD.z1 - 1.2);
      speed = this.kind === 'beetle' ? 0.42 : 0.3;
      this.waitT = 1.2;
    } else {
      this.waitT -= dt;
      if (this.waitT <= 0) {
        const a = Math.random() * TAU, rr = 0.5 + Math.random() * 1.9;
        this.tx = clamp(this.homeX + Math.cos(a) * rr, YARD.x0 + 1.0, YARD.x1 - 1.0);
        this.tz = clamp(this.homeZ + Math.sin(a) * rr, YARD.z0 + 1.2, YARD.z1 - 1.25);
        this.waitT = 1.2 + Math.random() * 2.4;
      }
    }
    const mx = this.tx - this.x, mz = this.tz - this.z;
    const md = Math.hypot(mx, mz);
    if (md > 0.04) {
      const want = Math.atan2(mx, mz);
      this.yaw = angLerp(this.yaw, want, 1 - Math.exp(-dt * 5));
      this.x += (mx / md) * Math.min(md, speed * dt);
      this.z += (mz / md) * Math.min(md, speed * dt);
    }
    this.mesh.position.set(this.x, 0, this.z);
    this.mesh.rotation.y = this.yaw;
    if (this.kind === 'caterpillar') {
      // inch-worm: segments stored as children; wiggle x/z of the group
      const n = g.children.length;
      const ph = this.phase * 4;
      for (let i = 0; i < n; i++) {
        const c = g.children[i];
        if (c.userData.z0 === undefined) c.userData.z0 = c.position.z;
        c.position.x = Math.sin(ph - i * 0.8) * 0.011;
        c.position.y = 0.024 + Math.max(0, Math.sin(ph - i * 0.9)) * 0.012;
      }
    } else {
      g.position.y = Math.abs(Math.sin(this.phase * (speed * 26 + 4))) * 0.004;
    }
  }
}

// ------------------------------------------------------------------ cat
class Cat {
  constructor(parent) {
    this.parent = parent;
    this.group = new THREE.Group();
    this.group.name = 'cat';
    parent.add(this.group);
    this.x = 5.5; this.z = 21.5; this.yaw = Math.PI;
    this.state = 'patrol'; this.stT = 0;
    this.speed = 0; this.crouch = 0; this.trot = 0;
    this.tx = -5; this.tz = 22; this.waitT = 0;
    this.pt = { x: 0, z: 0 };
    this.pdir = { x: 0, z: 1 };
    this.stunCd = 0; this.meowCd = 1.5; this.caught = 0;
    this.heat = 0;
    this.guardian = false; this.swipeT = -9;
    this._gp = null; this._gpi = 0; this._gpx = 0; this._gpz = 0; this._gpt = 0;
    this.guardTarget = null;
    this._grid = null; this._nav = null; this._car = null; this._fleeTo = null;

    const fur = mat('#e0913f', 0.85), furD = mat('#b3671f', 0.85), cream = mat('#ffe9cf', 0.8), pink = mat('#ff9aa6', 0.6), dark = mat('#17130f', 0.5);
    const eyeM = new THREE.MeshStandardMaterial({ color: '#5a6b1a', emissive: '#c9e64a', emissiveIntensity: 0.55, roughness: 0.3 });
    this.eyeM = eyeM;

    const body = new THREE.Group();
    body.position.y = 0.27;
    this.group.add(body);
    this.body = body;
    addMesh(body, G.sphere, fur, 0, 0, 0, 0, 0, 0, 0.088, 0.085, 0.215);
    addMesh(body, G.sphere, fur, 0, 0.004, 0.155, 0, 0, 0, 0.083, 0.083, 0.095);
    addMesh(body, G.sphere, fur, 0, 0.008, -0.155, 0, 0, 0, 0.09, 0.088, 0.1);
    addMesh(body, G.sphere, cream, 0, -0.052, 0.01, 0, 0, 0, 0.07, 0.052, 0.185);
    for (const [zz, w] of [[-0.11, 0.126], [-0.03, 0.146], [0.05, 0.142], [0.12, 0.12]]) {
      addMesh(body, G.box, furD, 0, 0.079 - Math.abs(zz) * 0.06, zz, 0, 0, 0, w, 0.012, 0.03);
    }
    addMesh(body, G.cyl, fur, 0, 0.065, 0.235, 0.65, 0, 0, 0.056, 0.09, 0.056);
    const head = new THREE.Group();
    head.position.set(0, 0.155, 0.3);
    body.add(head);
    this.head = head;
    addMesh(head, G.sphere, fur, 0, 0, 0, 0, 0, 0, 0.092, 0.08, 0.086);
    addMesh(head, G.sphere, cream, 0, -0.028, 0.062, 0, 0, 0, 0.05, 0.034, 0.04);
    addMesh(head, G.sphere, pink, 0, -0.01, 0.098, 0, 0, 0, 0.014, 0.011, 0.012);
    for (const sx of [-1, 1]) {
      addMesh(head, G.cone, fur, sx * 0.056, 0.085, -0.015, 0.12, 0.78, sx * -0.28, 0.036, 0.08, 0.03);
      addMesh(head, G.cone, pink, sx * 0.054, 0.078, -0.006, 0.12, 0.78, sx * -0.28, 0.02, 0.05, 0.016);
      addMesh(head, G.sphere, eyeM, sx * 0.04, 0.016, 0.064, 0, 0, 0, 0.02, 0.019, 0.015);
      addMesh(head, G.box, dark, sx * 0.041, 0.016, 0.076, 0, 0, 0, 0.007, 0.026, 0.006);
      for (let i = 0; i < 2; i++) {
        addMesh(head, G.box, cream, sx * 0.07, -0.03 - i * 0.012, 0.06, 0, sx * -0.25, sx * 0.12, 0.09, 0.004, 0.004);
      }
    }
    // legs
    this.legs = [];
    for (const [sx, sz, front] of [[-1, 1, true], [1, 1, true], [-1, -1, false], [1, -1, false]]) {
      const leg = new THREE.Group();
      leg.position.set(sx * 0.068, 0, sz * (front ? 0.15 : 0.145));
      body.add(leg);
      addMesh(leg, G.cyl, fur, 0, -0.095, 0, 0, 0, 0, 0.024, 0.19, 0.024);
      addMesh(leg, G.sphere, cream, 0, -0.21, 0.02, 0, 0, 0, 0.032, 0.025, 0.042);
      this.legs.push({ g: leg, front, sx });
    }
    // tail: chained segments
    this.tail = [];
    let tp = new THREE.Group();
    tp.position.set(0, 0.05, -0.24);
    body.add(tp);
    this.tailBase = tp;
    for (let i = 0; i < 3; i++) {
      const seg = new THREE.Group();
      seg.position.set(0, 0, i === 0 ? 0 : -0.105);
      addMesh(seg, G.cyl, i === 2 ? furD : fur, 0, 0.0, -0.055, Math.PI / 2, 0, 0, 0.019 - i * 0.002, 0.115, 0.019 - i * 0.002);
      tp.add(seg);
      this.tail.push(seg);
      tp = seg;
    }
    const tip = new THREE.Group();
    tip.position.set(0, 0, -0.1);
    addMesh(tip, G.sphere, furD, 0, 0, 0, 0, 0, 0, 0.02, 0.02, 0.026);
    this.tail[2].add(tip);

    // pounce telegraph ring
    this.ringMat = new THREE.MeshBasicMaterial({ color: 0xff8a3c, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.2, 0.27, 30), this.ringMat);
    this.ring.rotation.x = -Math.PI / 2;
    this.ring.position.y = 0.03;
    this.ring.visible = false;
    this.ring.renderOrder = 3;
    parent.add(this.ring);
  }

  /** laser sting: the cat yelps and sprints away to a safe spot (guardian mode ignores it) */
  stun() {
    if (this.guardian) return false;
    if (this.stunCd > 0) return false;
    if (this.state === 'groom' || this.state === 'flee') return false;
    this.state = 'flee';
    this.stT = 0;
    this.stunCd = 3.6;
    this.heat = 0;
    this.ring.visible = false;
    this._gp = null;
    this._fleeTo = this._pickFleeTarget();
    return true;
  }

  _pickFleeTarget() {
    const grid = this._grid;
    const car = this._car;
    let best = null, bs = -Infinity;
    if (grid) {
      for (let i = 0; i < 14; i++) {
        const p = grid.randomFree();
        if (!p) continue;
        const dSelf = Math.hypot(p[0] - this.x, p[1] - this.z);
        if (dSelf < 1.2) continue;
        const dCar = car ? Math.hypot(p[0] - car.x, p[1] - car.z) : 0;
        const sc = Math.min(dCar, 14) + dSelf * 0.35;
        if (sc > bs) { bs = sc; best = p; }
      }
    }
    if (!best) {
      const fx = this.x < 0 ? YARD.x1 - 1.6 : YARD.x0 + 1.6;
      const fz = this.z < 21 ? YARD.z1 - 1.6 : YARD.z0 + 1.8;
      best = [fx, fz];
    }
    return best;
  }

  /** back to the garden, calm and unguarded (new round) */
  resetHome() {
    this.guardian = false;
    this.state = 'patrol';
    this.stT = 0; this.stunCd = 0; this.heat = 0; this.speed = 0; this.crouch = 0; this.caught = 0;
    this.x = 5.5; this.z = 21.5; this.yaw = Math.PI;
    this.ring.visible = false;
    this._gp = null; this._gpi = 0; this._gpt = 0; this.guardTarget = null; this._fleeTo = null;
    this.tx = -5; this.tz = 22; this.waitT = 0;
    this.group.position.set(this.x, 0, this.z);
    this.group.rotation.y = this.yaw;
  }

  /** toggles the invincible guardian mode (after the zombie outbreak is cleared) */
  setGuardian(on) {
    on = !!on;
    if (this.guardian === on) return;
    this.guardian = on;
    this.state = on ? 'guard' : 'patrol';
    this.stT = 0; this.stunCd = 0; this.heat = 0; this.speed = 0;
    this.ring.visible = false;
    this._gp = null; this.guardTarget = null; this._fleeTo = null;
    if (!on) { this.x = 5.5; this.z = 21.5; this.yaw = Math.PI; this._pickPatrol(); }
  }

  _guardPath(nav, tx, tz) {
    if (!nav) return [[tx, tz]];
    const stale = !this._gp || this._gpt <= 0
      || Math.hypot((this._gpx || 1e9) - tx, (this._gpz || 1e9) - tz) > 0.55;
    if (stale) {
      this._gp = nav(this.x, this.z, tx, tz);
      this._gpi = 0; this._gpx = tx; this._gpz = tz; this._gpt = 0.6;
    }
    let wp = this._gp[this._gpi];
    while (wp && this._gpi < this._gp.length - 1 && Math.hypot(wp[0] - this.x, wp[1] - this.z) < 0.18) {
      this._gpi++; wp = this._gp[this._gpi];
    }
    if (!wp) return null;
    const dx = wp[0] - this.x, dz = wp[1] - this.z, d = Math.hypot(dx, dz);
    return { dx, dz, d };
  }

  _guard(dt, time, ctx) {
    // invincible guardian: hunts rats, follows the car indoors, ignores claws & lasers
    const prey = ctx.prey || null;
    const car = ctx.car || null;
    const nav = ctx.nav || this._nav || null;
    const grid = ctx.grid || this._grid || null;
    this._nav = nav; this._grid = grid;
    this._gpt -= dt;
    let speed = 0, faceYaw = this.yaw;
    this.ring.visible = false;
    const walk = (tx, tz, sp) => {
      const wp = this._guardPath(nav, tx, tz);
      if (!wp) return 'blocked';
      if (wp.d <= 0.02) return 'done';
      faceYaw = Math.atan2(wp.dx, wp.dz);
      const step = Math.min(wp.d, sp * dt);
      const nx = this.x + (wp.dx / wp.d) * step, nz = this.z + (wp.dz / wp.d) * step;
      if (!grid || grid.free(nx, nz)) { this.x = nx; this.z = nz; speed = sp; return 'move'; }
      if (grid.free(nx, this.z)) { this.x = nx; speed = sp; return 'move'; }
      if (grid.free(this.x, nz)) { this.z = nz; speed = sp; return 'move'; }
      this._gp = null;
      return 'blocked';
    };
    if (prey && prey.alive) {
      const ddx = prey.x - this.x, ddz = prey.z - this.z, dd = Math.hypot(ddx, ddz);
      if (dd < 0.46) {
        if (this.stT - this.swipeT > 0.32) {
          this.swipeT = this.stT;
          if (ctx.onKillRat) ctx.onKillRat(prey);
        }
        this.state = 'swipe';
        faceYaw = Math.atan2(ddx, ddz);
      } else {
        this.state = 'guard';
        const r = walk(prey.x, prey.z, 2.45);
        if (r !== 'move' && dd > 0.02 && dd < 2) {
          // prey sits inside a cell the cat's wider grid rejects: step straight in
          const step = Math.min(dd, 2.45 * dt);
          this.x += (ddx / dd) * step; this.z += (ddz / dd) * step;
          faceYaw = Math.atan2(ddx, ddz); speed = 2.45;
        }
      }
    } else if (car) {
      const cd = Math.hypot(car.x - this.x, car.z - this.z);
      if (cd > 1.9) {
        this.state = 'guard';
        const tx = car.x - Math.sin(car.yaw || 0) * 1.15, tz = car.z - Math.cos(car.yaw || 0) * 1.15;
        const r = walk(tx, tz, 1.75);
        if (r === 'done' && cd > 2.6) {
          const dx = car.x - this.x, dz = car.z - this.z, d = Math.hypot(dx, dz) || 1;
          faceYaw = Math.atan2(dx, dz);
          const step = Math.min(d, 1.75 * dt);
          const nx = this.x + (dx / d) * step, nz = this.z + (dz / d) * step;
          if (!grid || (grid.free(nx, nz) && grid.hasLOS(this.x, this.z, car.x, car.z))) { this.x = nx; this.z = nz; speed = 1.75; }
        }
      } else {
        this.state = 'rest';
        faceYaw = Math.atan2(car.x - this.x, car.z - this.z);
      }
    } else {
      if (!this.guardTarget || Math.hypot(this.guardTarget[0] - this.x, this.guardTarget[1] - this.z) < 0.5) {
        if (grid) {
          const p = grid.randomInRect(YARD.x0 + 1.6, YARD.x1 - 1.6, 13.6, YARD.z1 - 1.4);
          this.guardTarget = p || [0, 21];
        } else {
          this.guardTarget = [YARD.x0 + 1.6 + Math.random() * (YARD.x1 - YARD.x0 - 3.2), 13.6 + Math.random() * 14.6];
        }
      }
      this.state = 'guard';
      walk(this.guardTarget[0], this.guardTarget[1], 1.3);
    }
    this.yaw = angLerp(this.yaw, faceYaw, 1 - Math.exp(-dt * 9));
    this.speed = damp(this.speed, speed, 9, dt);
    this.group.position.set(this.x, 0, this.z);
    this.group.rotation.y = this.yaw;
    this._pose(dt, time);
  }

  _pickPatrol() {
    for (let i = 0; i < 8; i++) {
      const x = YARD.x0 + 1.6 + Math.random() * (YARD.x1 - YARD.x0 - 3.2);
      const z = 13.6 + Math.random() * 14.6;
      if (Math.hypot(x - this.x, z - this.z) > 3.5) { this.tx = x; this.tz = z; return; }
    }
    this.tx = 0; this.tz = 21;
  }

  update(dt, time, ctx) {
    const car = ctx.car || null;
    const cb = ctx.callbacks || {};
    const nav = ctx.nav || this._nav || null;
    const grid = ctx.grid || this._grid || null;
    this._nav = nav; this._grid = grid; this._car = car;
    this.stT += dt;
    this._gpt -= dt;
    this.stunCd = Math.max(0, this.stunCd - dt);
    this.meowCd -= dt;
    if (ctx.guardian) { this._guard(dt, time, ctx); return; }
    const dx = car ? car.x - this.x : 0, dz = car ? car.z - this.z : 0;
    const dc = car ? Math.hypot(dx, dz) : 1e3;
    const inHouse = this.z < YARD.z0 - 0.1;
    let moveX = 0, moveZ = 0, speed = 0, faceYaw = this.yaw;
    let usePath = false;

    switch (this.state) {
      case 'patrol': {
        if (grid && inHouse) {
          // wandered into the house: head back out to the garden through the yard gate
          const wp = this._guardPath(nav, 0, 14.2);
          if (wp && wp.d > 0.05) { moveX = wp.dx / wp.d; moveZ = wp.dz / wp.d; speed = 1.3; faceYaw = Math.atan2(moveX, moveZ); usePath = true; break; }
        }
        if (car && dc < 8.2) { this.state = 'stalk'; this.stT = 0; break; }
        if (Math.hypot(this.tx - this.x, this.tz - this.z) < 0.5) {
          this.waitT -= dt;
          speed = 0;
          if (this.waitT <= 0) { this._pickPatrol(); this.waitT = 0.3 + Math.random() * 1.2; }
        } else {
          const mx = this.tx - this.x, mz = this.tz - this.z, md = Math.hypot(mx, mz);
          moveX = mx / md; moveZ = mz / md; speed = 1.15;
        }
        break;
      }
      case 'stalk': {
        const limit = (grid && (inHouse || (car && car.z < YARD.z0 - 0.05))) ? 38 : 11.5;
        if (!car || dc > limit) { this.state = 'patrol'; this.stT = 0; this._pickPatrol(); break; }
        faceYaw = Math.atan2(dx, dz);
        if (dc > 1.5) {
          const chaseIndoor = grid && (inHouse || car.z < YARD.z0 + 0.15);
          if (chaseIndoor) {
            // follow the car through doorways with real pathfinding
            const wp = this._guardPath(nav, car.x, car.z);
            if (wp && wp.d > 0.02) { moveX = wp.dx / wp.d; moveZ = wp.dz / wp.d; speed = dc > 6 ? 1.95 : 1.7; faceYaw = Math.atan2(moveX, moveZ); usePath = true; }
          } else { moveX = dx / dc; moveZ = dz / dc; speed = 1.7; }
        }
        if (this.meowCd <= 0) {
          this.meowCd = 3.2 + Math.random() * 2.6;
          if (ctx.say) ctx.say(this.x + Math.sin(this.yaw) * 0.34, 0.55, this.z + Math.cos(this.yaw) * 0.34, Math.random() < 0.5 ? '喵～' : '喵呜…', { scale: 1.0, border: '#ff9a3c', dur: 1.0 });
        }
        if (dc < 2.7 && this.stT > 0.35) {
          // predicted leap landing: clamp to the lawn outdoors, keep it walkable indoors
          const rawX = car.x + car.vx * 0.42, rawZ = car.z + car.vz * 0.42;
          const yardPt = rawZ > YARD.z0 - 0.3;
          let px = rawX, pz = rawZ, okL = true;
          if (yardPt) { px = clamp(px, YARD.x0 + 0.8, YARD.x1 - 0.8); pz = clamp(pz, YARD.z0 + 0.6, YARD.z1 - 0.8); }
          if (grid) {
            okL = false;
            for (let k = 0.78; k >= -0.001; k -= 0.13) {
              let qx = car.x + car.vx * 0.42 * k, qz = car.z + car.vz * 0.42 * k;
              if (qz > YARD.z0 - 0.3) { qx = clamp(qx, YARD.x0 + 0.8, YARD.x1 - 0.8); qz = clamp(qz, YARD.z0 + 0.6, YARD.z1 - 0.8); }
              if (grid.free(qx, qz) && grid.hasLOS(this.x, this.z, qx, qz)) { px = qx; pz = qz; okL = true; break; }
            }
          }
          if (okL) {
            this.state = 'windup'; this.stT = 0;
            this.pt.x = px; this.pt.z = pz;
            if (ctx.callbacks && ctx.callbacks.onTelegraph) ctx.callbacks.onTelegraph();
          }
        }
        break;
      }
      case 'windup': {
        if (!car) { this.state = 'patrol'; this.ring.visible = false; break; }
        faceYaw = Math.atan2(this.pt.x - this.x, this.pt.z - this.z);
        const k = Math.min(1, this.stT / 0.52);
        this.ring.visible = true;
        this.ring.position.set(this.pt.x, 0.035, this.pt.z);
        const sc = 1.5 - 0.55 * k;
        this.ring.scale.set(sc, sc, 1);
        this.ring.material.opacity = 0.35 + 0.55 * k;
        if (this.stT >= 0.52) {
          const px = this.pt.x - this.x, pz = this.pt.z - this.z;
          const pd = Math.hypot(px, pz) || 1;
          this.pdir.x = px / pd; this.pdir.z = pz / pd;
          this.state = 'pounce'; this.stT = 0;
          this.ring.visible = false;
          this.yaw = Math.atan2(this.pdir.x, this.pdir.z);
          if (ctx.callbacks && ctx.callbacks.onPounce) ctx.callbacks.onPounce();
        }
        break;
      }
      case 'pounce': {
        moveX = this.pdir.x; moveZ = this.pdir.z; speed = 5.4;
        faceYaw = Math.atan2(moveX, moveZ);
        if (car && dc < 0.34 && this.stT > 0.05) {
          const nx = dx / (dc || 1), nz = dz / (dc || 1);
          this.state = 'groom'; this.stT = 0; this.caught++;
          if (ctx.callbacks && ctx.callbacks.onCatch) ctx.callbacks.onCatch(nx, nz);
          break;
        }
        if (this.stT > 0.6) { this.state = 'rest'; this.stT = 0; }
        break;
      }
      case 'flee': {
        // laser sting: bolt to a safe spot far from the car
        if (!this._fleeTo) this._fleeTo = this._pickFleeTarget();
        if (this._fleeTo) {
          const fx = this._fleeTo[0] - this.x, fz = this._fleeTo[1] - this.z, fd = Math.hypot(fx, fz);
          if (grid || nav) {
            const wp = this._guardPath(nav, this._fleeTo[0], this._fleeTo[1]);
            if (wp && wp.d > 0.05) { moveX = wp.dx / wp.d; moveZ = wp.dz / wp.d; speed = 3.5; faceYaw = Math.atan2(moveX, moveZ); usePath = true; }
            else if (fd > 0.05 && (!wp || wp.d > 0.05)) { moveX = fx / fd; moveZ = fz / fd; speed = 3.5; faceYaw = Math.atan2(moveX, moveZ); }
          } else if (fd > 0.05) { moveX = fx / fd; moveZ = fz / fd; speed = 3.5; faceYaw = Math.atan2(moveX, moveZ); }
          if (fd < 0.45) this._fleeTo = null;
        }
        if (this.stT >= 2.6) { this.state = 'rest'; this.stT = 0; this._gp = null; this._fleeTo = null; }
        break;
      }
      case 'groom': {
        if (this.stT >= 3.0) { this.state = car ? 'stalk' : 'patrol'; this.stT = 0; }
        break;
      }
      case 'rest': {
        if (this.stT >= 1.1) { this.state = car ? 'stalk' : 'patrol'; this.stT = 0; this._gp = null; }
        break;
      }
      default: this.state = 'patrol';
    }

    if (speed > 0) {
      const nx = this.x + moveX * speed * dt, nz = this.z + moveZ * speed * dt;
      if (grid && nav) {
        if (grid.free(nx, nz)) { this.x = nx; this.z = nz; }
        else if (grid.free(nx, this.z)) this.x = nx;
        else if (grid.free(this.x, nz)) this.z = nz;
        else if (this.state === 'pounce') { this.state = 'rest'; this.stT = 0; this.ring.visible = false; }
      } else {
        this.x = clamp(nx, YARD.x0 + 0.85, YARD.x1 - 0.85);
        this.z = clamp(nz, YARD.z0 + 0.55, YARD.z1 - 0.85);
        if (this.state === 'pounce') {
          if (this.x <= YARD.x0 + 0.86 || this.x >= YARD.x1 - 0.86 || this.z <= YARD.z0 + 0.56 || this.z >= YARD.z1 - 0.86) { this.state = 'rest'; this.stT = 0; }
        }
      }
    }
    if (this.state === 'stalk' && !usePath) faceYaw = Math.atan2(dx, dz);
    if (this.state === 'windup') faceYaw = Math.atan2(this.pt.x - this.x, this.pt.z - this.z);
    this.yaw = angLerp(this.yaw, faceYaw, 1 - Math.exp(-dt * 8));
    this.speed = damp(this.speed, speed, 9, dt);
    if (car && this.state !== 'pounce' && dc < 0.3) {
      // nudge aside so the car doesn't sit inside the cat
      const nx = dx / (dc || 1), nz = dz / (dc || 1);
      let x = car.x - nx * 0.3, z = car.z - nz * 0.3;
      if (!grid) { x = clamp(x, YARD.x0 + 0.85, YARD.x1 - 0.85); z = clamp(z, YARD.z0 + 0.55, YARD.z1 - 0.85); }
      if (!grid || grid.free(x, z)) { this.x = x; this.z = z; }
    }

    this.group.position.set(this.x, 0, this.z);
    this.group.rotation.y = this.yaw;
    this._pose(dt, time);
  }

  _pose(dt, time) {
    const st = this.state;
    const lunging = st === 'pounce' || st === 'swipe';
    const wantCrouch = st === 'windup' ? 1 : st === 'stalk' ? 0.45 : st === 'flee' ? 0.3 : 0;
    this.crouch = damp(this.crouch, wantCrouch, 9, dt);
    const c = this.crouch;
    const sp = Math.min(1, this.speed / 1.3);
    this.trot += this.speed * dt * 7.5;
    const body = this.body;
    body.position.y = 0.27 - 0.075 * c - (lunging ? 0.02 : 0) - (st === 'groom' ? 0.1 : 0);
    body.rotation.x = 0; body.rotation.z = 0; body.rotation.y = Math.sin(this.trot) * 0.03 * sp;
    let basePitch = 0.02 + 0.13 * c;
    if (lunging) basePitch = -0.1;
    if (st === 'groom') basePitch = -0.55;
    body.rotation.x = basePitch;
    if (st === 'flee') body.rotation.z = Math.sin(time * 34) * 0.05;
    if (st === 'windup') {
      // butt wiggle before the leap
      body.rotation.y = Math.sin(time * 26) * 0.09 * c;
      body.position.z = Math.sin(time * 26) * 0.012 * c;
    } else {
      body.position.z = 0;
    }

    // head
    let hp = 0, hy = 0;
    if (st === 'stalk' || st === 'windup') { hp = -0.32 * c; hy = Math.sin(time * 1.3) * 0.05; }
    if (st === 'groom') { hp = 0.35 + Math.sin(time * 5.5) * 0.1; hy = 0.45; }
    if (st === 'flee') { hp = 0.22; hy = Math.sin(time * 9) * 0.22; }
    if (st === 'rest') { hp = 0.18; }
    if (st === 'swipe') { hp = -0.24; }
    this.head.rotation.x = damp(this.head.rotation.x, hp, 10, dt);
    this.head.rotation.y = damp(this.head.rotation.y, hy, 10, dt);

    // legs
    for (const L of this.legs) {
      let rx = 0;
      if (lunging) rx = L.front ? -0.95 : 0.85;
      else if (st === 'groom') {
        if (L.front && L.sx < 0) rx = -1.55 + Math.sin(time * 5.5) * 0.12;
        else rx = L.front ? 0.1 : -1.05;
      } else if (st === 'flee') {
        const ph = this.trot + (L.front ? (L.sx > 0 ? 0 : Math.PI) : (L.sx > 0 ? Math.PI : 0));
        rx = Math.sin(ph) * 0.7 * sp;
      } else {
        const ph = this.trot + (L.front ? (L.sx > 0 ? 0 : Math.PI) : (L.sx > 0 ? Math.PI : 0));
        rx = Math.sin(ph) * 0.62 * sp;
        if (c > 0.05) rx += L.front ? -0.25 * c : 0.2 * c;
      }
      L.g.rotation.x = damp(L.g.rotation.x, rx, lunging ? 22 : 13, dt);
    }

    // tail
    const sway = st === 'groom' ? 0.25 : 0.5 + 0.4 * c;
    const spd = st === 'groom' ? 1.6 : st === 'flee' ? 11 : 2.6 + c * 3;
    const baseUp = st === 'groom' ? 0.9 : st === 'guard' ? 0.62 : lunging ? -0.15 : st === 'flee' ? -0.1 : 0.35 + 0.5 * c;
    this.tailBase.rotation.x = damp(this.tailBase.rotation.x, baseUp, 8, dt);
    for (let i = 0; i < this.tail.length; i++) {
      const s = this.tail[i];
      s.rotation.y = Math.sin(time * spd - i * 0.9) * sway * (0.5 + i * 0.35);
      s.rotation.x = i === 0 ? 0 : (i === 1 ? 0.42 : 0.55) * (1 - 0.4 * c);
    }
  }

  hitTest(ox, oy, oz, dx, dy, dz, maxT) {
    let best = null;
    const fx = Math.sin(this.yaw), fz = Math.cos(this.yaw);
    const spheres = [
      [this.x, 0.24, this.z, 0.21],
      [this.x + fx * 0.31, 0.34, this.z + fz * 0.31, 0.14],
      [this.x - fx * 0.28, 0.2, this.z - fz * 0.28, 0.13],
    ];
    for (const [cx, cy, cz, r] of spheres) {
      const t = raySphere(ox, oy, oz, dx, dy, dz, cx, cy, cz, r);
      if (t >= 0 && t < maxT && (!best || t < best)) best = t;
    }
    return best;
  }

  dispose() {
    this.parent.remove(this.group);
    this.parent.remove(this.ring);
    this.ring.geometry.dispose();
    this.ringMat.dispose();
  }
}

// ------------------------------------------------------------------ yard
export function buildYard(parent, opts = {}) {
  const group = new THREE.Group();
  group.name = 'yard';
  parent.add(group);
  const fx = opts.fx;
  const audio = opts.audio || null;

  // ---- static scenery (merged per material) ----
  const B = new Bucket();
  const M = {
    hedge: new THREE.MeshStandardMaterial({ color: 0x35703a, roughness: 0.92 }),
    leaf1: new THREE.MeshStandardMaterial({ color: 0x4c8f45, roughness: 0.9 }),
    leaf2: new THREE.MeshStandardMaterial({ color: 0x3c7a3c, roughness: 0.9 }),
    trunk: new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.85 }),
    stone: new THREE.MeshStandardMaterial({ color: 0xc9bea4, roughness: 0.8 }),
    stoneD: new THREE.MeshStandardMaterial({ color: 0xb3a88e, roughness: 0.85 }),
    soil: new THREE.MeshStandardMaterial({ color: 0x4b3624, roughness: 1.0 }),
    metal: new THREE.MeshStandardMaterial({ color: 0x2a2c30, roughness: 0.4, metalness: 0.7 }),
    glow: new THREE.MeshBasicMaterial({ color: 0xffe2a8 }),
    water: new THREE.MeshStandardMaterial({ color: 0x4fb7d8, roughness: 0.08, metalness: 0.3 }),
  };
  Object.values(M).forEach((m) => { m.userData.own = true; });
  const FLOWER_COLS = ['#ff7fb0', '#ffd75a', '#fff6e8', '#b58cff', '#ff9a5a'];

  // lawn
  const lawnTex = makeLawnTexture();
  const lawnMat = new THREE.MeshStandardMaterial({ map: lawnTex, roughness: 1.0 });
  lawnMat.userData.own = true;
  const lawn = new THREE.Mesh(new THREE.PlaneGeometry(YARD.x1 - YARD.x0, YARD.z1 - YARD.z0), lawnMat);
  lawn.rotation.x = -Math.PI / 2;
  lawn.position.set(0, 0.004, 21.0);
  lawn.receiveShadow = true;
  group.add(lawn);

  // patio + stepping stones
  const patio = new THREE.Mesh(new THREE.CircleGeometry(2.05, 28), M.stone);
  patio.rotation.x = -Math.PI / 2;
  patio.position.set(0, 0.009, 17.3);
  patio.receiveShadow = true;
  group.add(patio);
  B.box(M.stoneD, 1.05, 0.02, 0.72, 0.12, 0.012, 12.45);
  for (let i = 0; i < 5; i++) {
    const z = 13.1 + i * 0.62;
    B.box(M.stone, 0.95 - i * 0.05, 0.016, 0.46, (i % 2 ? 0.2 : -0.2) * (1 - i * 0.15), 0.011, z);
  }
  // hedges: walls + slightly narrower rounded top
  const hedgeRun = (x0, x1, z0, z1, h = 0.92) => {
    B.box(M.hedge, x1 - x0, h, z1 - z0, (x0 + x1) / 2, h / 2, (z0 + z1) / 2);
    B.box(M.leaf2, (x1 - x0) * 0.8, 0.14, (z1 - z0) * 0.8, (x0 + x1) / 2, h + 0.06, (z0 + z1) / 2);
  };
  hedgeRun(YARD.x0, YARD.x0 + 0.65, 12.0, 30.0);
  hedgeRun(YARD.x1 - 0.65, YARD.x1, 12.0, 30.0);
  hedgeRun(YARD.x0, YARD.x1, YARD.z1 - 0.65, YARD.z1);
  // flower beds along the house
  for (const [bx0, bx1] of [[-7.3, -2.1], [2.1, 7.3]]) {
    const cx = (bx0 + bx1) / 2, w = bx1 - bx0;
    B.box(M.stone, w + 0.12, 0.16, 0.12, cx, 0.08, 12.1);
    B.box(M.stone, w + 0.12, 0.16, 0.12, cx, 0.08, 12.75);
    B.box(M.stone, 0.12, 0.16, 0.62, bx0 - 0.05, 0.08, 12.425);
    B.box(M.stone, 0.12, 0.16, 0.62, bx1 + 0.05, 0.08, 12.425);
    B.box(M.soil, w, 0.12, 0.56, cx, 0.09, 12.425);
    const n = Math.round(w / 0.42);
    for (let i = 0; i < n; i++) {
      const fxp = bx0 + 0.25 + i * (w - 0.5) / Math.max(1, n - 1);
      const fz = 12.25 + (i % 2) * 0.32 + Math.random() * 0.06;
      const col = FLOWER_COLS[(i + (bx0 < 0 ? 1 : 3)) % FLOWER_COLS.length];
      B.cyl(M.leaf1, 0.014, 0.17, fxp, 0.23, fz, { seg: 5 });
      B.box(mat(col, 0.6), 0.075, 0.05, 0.075, fxp, 0.33, fz);
      B.box(mat(FLOWER_COLS[(i + 2) % FLOWER_COLS.length], 0.6), 0.05, 0.04, 0.05, fxp + 0.1, 0.28, fz - 0.06);
      B.box(M.leaf1, 0.16, 0.03, 0.1, fxp - 0.06, 0.2, fz + 0.04);
    }
  }
  // trees
  for (const [tx, tz] of TREES) {
    B.cyl(M.trunk, 0.16, 1.5, tx, 0.75, tz, { seg: 8 });
    B.cyl(M.trunk, 0.09, 0.8, tx + 0.22, 1.55, tz - 0.05, { seg: 6, rz: -0.6 });
    B.box(M.leaf2, 1.55, 1.05, 1.45, tx, 2.15, tz);
    B.box(M.leaf1, 1.2, 0.8, 1.15, tx + 0.16, 2.62, tz + 0.1);
    B.box(M.leaf1, 1.0, 0.7, 1.0, tx - 0.55, 1.95, tz + 0.35);
    B.box(M.leaf2, 0.95, 0.65, 0.95, tx + 0.55, 1.85, tz - 0.42);
  }
  // lanterns
  for (const [lx, lz] of LANTERNS) {
    B.box(M.metal, 0.12, 0.05, 0.12, lx, 0.025, lz);
    B.cyl(M.metal, 0.022, 0.72, lx, 0.4, lz, { seg: 6 });
    B.box(M.glow, 0.14, 0.16, 0.14, lx, 0.84, lz);
    B.box(M.metal, 0.18, 0.03, 0.18, lx, 0.935, lz);
    B.box(M.metal, 0.1, 0.025, 0.1, lx, 0.755, lz);
  }
  // bushes
  for (const [bx, bz, br] of BUSHES) {
    B.box(M.leaf2, br * 1.5, br * 0.95, br * 1.5, bx, br * 0.45, bz);
    B.box(M.leaf1, br * 1.1, br * 0.7, br * 1.1, bx + br * 0.12, br * 0.92, bz + br * 0.08);
  }
  // birdbath
  B.cyl(M.stoneD, 0.3, 0.06, 0, 0.03, 20.5, { seg: 12 });
  B.cyl(M.stone, 0.1, 0.5, 0, 0.28, 20.5, { seg: 10 });
  B.cyl(M.stone, 0.42, 0.09, 0, 0.56, 20.5, { seg: 14 });
  B.cyl(M.stoneD, 0.36, 0.02, 0, 0.62, 20.5, { seg: 14 });
  B.build(group);
  // birdbath water disc
  const bowl = new THREE.Mesh(new THREE.CircleGeometry(0.33, 16), M.water);
  bowl.rotation.x = -Math.PI / 2;
  bowl.position.set(0, 0.635, 20.5);
  group.add(bowl);

  // lights for lanterns near the door
  for (const idx of [0, 1]) {
    const [lx, lz] = LANTERNS[idx];
    const l = new THREE.PointLight(0xffd9a0, 4.5, 6.5, 1.8);
    l.position.set(lx, 0.95, lz);
    group.add(l);
  }
  // sign on the outside of the house wall beside the door
  const sign = signPanel('后花园 · 当心橘猫', { pw: 1.55, ph: 0.34, tw: 512, th: 114, size: 50, bg: 'rgba(26,38,22,0.92)', fg: '#fff1cf', border: '#ff9a3c', bw: 4, radius: 16 });
  sign.position.set(2.05, 1.15, 12.015);
  group.add(sign);

  // ---- insects + cat ----
  const insects = INSECT_DEFS.map((d) => new Insect(d, group));
  const cat = new Cat(group);

  const yard = {
    group, insects, cat,
    squashed: 0,
    entered: false,
    update(dt, time, ctx = {}) {
      const car = ctx.car || null;
      for (const ins of insects) ins.update(dt, time, car);
      if (car) {
        for (const ins of insects) {
          if (!ins.alive) continue;
          const d = Math.hypot(car.x - ins.x, car.z - ins.z);
          if (d < CAR.radius + ins.r) yard.squash(ins, 'run');
        }
      }
      cat.update(dt, time, ctx);
    },
    squash(ins, method = 'run') {
      if (!ins.alive) return;
      ins.alive = false;
      // the dead bug stays where it fell: flattened when run over, tipped on its side when zapped
      const m = ins.mesh;
      if (method === 'run') { m.scale.y = 0.3; m.rotation.x = 0; m.rotation.z = 0.15; m.position.y = 0.004; }
      else { m.rotation.x = 0; m.rotation.z = 1.35; m.position.y = 0.03; }
      this.squashed++;
      if (fx) {
        if (fx.splats) fx.splats.add(ins.x, ins.z, { color: ins.splatColor, color2: ins.splatColor2, size: ins.splatR });
        if (fx.particles) fx.particles.burst(ins.x, 0.05, ins.z, { count: 12, color: ins.splatColor, color2: ins.splatColor2, size: 0.024, spread: 0.95, up: 1.3 });
      }
      if (audio) { if (method === 'laser') audio.zap(0.8); else audio.squish(0.9); }
      if (opts.onSquash) opts.onSquash(ins, method, this.squashed);
    },
    raycast(ox, oy, oz, dx, dy, dz, maxT) {
      let best = null;
      for (const ins of insects) {
        if (!ins.alive) continue;
        const t = raySphere(ox, oy, oz, dx, dy, dz, ins.x, 0.06 + ins.y, ins.z, ins.hitR);
        if (t >= 0 && t < maxT && (!best || t < best.t)) best = { t, point: new THREE.Vector3(ox + dx * t, oy + dy * t, oz + dz * t), type: 'insect', ref: ins };
      }
      const ct = cat.hitTest(ox, oy, oz, dx, dy, dz, maxT);
      if (ct != null && ct >= 0 && (!best || ct < best.t)) best = { t: ct, point: new THREE.Vector3(ox + dx * ct, oy + dy * ct, oz + dz * ct), type: 'cat', ref: cat };
      return best;
    },
    dispose() {
      cat.dispose();
      parent.remove(group);
      group.traverse((o) => {
        if (o.isMesh) {
          if (!o.geometry.userData || !o.geometry.userData.keep) o.geometry.dispose();
          if (o.material && o.material.userData && o.material.userData.own) o.material.dispose();
        }
      });
      lawnTex.dispose();
    },
  };
  return yard;
}
