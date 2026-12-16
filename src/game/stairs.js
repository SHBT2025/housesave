// Visible switchback staircase at the west end of every corridor, drivable by the RC car.
// Geometry is merged per material (a handful of draw calls), movement is 2D colliders + analytic height sampling.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { signPanel } from './fx.js';

export const STAIR = {
  x0: -18.6, x1: -13.2, topX: -12.25, xW: -17.05,
  zOut: 0.98, zDiv: 0.05, lane: 0.53, laneW: 0.86,
  rise: 2.5, half: 1.25, steps: 10,
  get run() { return this.x1 - this.xW; },
};

const _m4 = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _e = new THREE.Euler();
const _p = new THREE.Vector3();
const _s = new THREE.Vector3(1, 1, 1);

export class Bucket {
  constructor() { this.lists = new Map(); }
  _push(mat, geo, x, y, z, rx, ry, rz) {
    _e.set(rx, ry, rz);
    _m4.compose(_p.set(x, y, z), _q.setFromEuler(_e), _s);
    geo.applyMatrix4(_m4);
    if (!this.lists.has(mat)) this.lists.set(mat, []);
    this.lists.get(mat).push(geo);
  }
  box(mat, w, h, d, x, y, z, ry = 0, rz = 0, rx = 0) {
    this._push(mat, new THREE.BoxGeometry(w, h, d), x, y, z, rx, ry, rz);
  }
  cyl(mat, r, h, x, y, z, o = {}) {
    this._push(mat, new THREE.CylinderGeometry(r, o.r2 ?? r, h, o.seg || 8), x, y, z, o.rx || 0, o.ry || 0, o.rz || 0);
  }
  build(group) {
    for (const [mat, list] of this.lists) {
      const merged = list.length === 1 ? list[0] : mergeGeometries(list, false);
      if (list.length > 1) list.forEach((g) => g.dispose());
      const mesh = new THREE.Mesh(merged, mat);
      mesh.matrixAutoUpdate = false;
      group.add(mesh);
    }
    this.lists.clear();
  }
}

/** Surface height under (x,z). Returns {y, slope, surf} or null when the spot is plain floor / outside. */
export function sampleStair(x, z, curY, floorIndex) {
  const S = STAIR;
  if (x < S.x0 || x > S.topX + 0.02 || Math.abs(z) > S.zOut) return null;
  const hasUp = floorIndex < 4, hasDown = floorIndex >= 1;
  const cands = [];
  if (x < S.x1) {
    if (x >= S.xW) {
      const e = (S.x1 - x) / S.run; // 0 at east, 1 at west
      if (z >= 0) {
        if (hasUp) cands.push({ surf: 'A', y: S.half * e, slope: -S.half / S.run });
        if (hasDown) cands.push({ surf: 'D', y: -S.rise + S.half * e, slope: -S.half / S.run });
      } else {
        if (hasUp) cands.push({ surf: 'B', y: S.rise - S.half * e, slope: S.half / S.run });
        if (hasDown) cands.push({ surf: 'C', y: -S.half * e, slope: S.half / S.run });
      }
    } else {
      if (hasUp) cands.push({ surf: 'L', y: S.half, slope: 0 });
      if (hasDown) cands.push({ surf: 'LD', y: -S.half, slope: 0 });
    }
  } else if (z < 0) {
    if (hasUp) cands.push({ surf: 'T', y: S.rise, slope: 0 });
    cands.push({ surf: 'N', y: 0, slope: 0 });
  } else if (hasDown) {
    cands.push({ surf: 'E', y: -S.rise, slope: 0 });
  }
  let best = null, bd = 1e9;
  for (const c of cands) {
    const d = Math.abs(c.y - curY);
    if (d < bd) { bd = d; best = c; }
  }
  if (!best || bd > 0.85) return null;
  return { y: best.y, slope: best.slope, surf: best.surf };
}

export function addStairColliders(cs, floorIndex) {
  const S = STAIR;
  cs.add(S.x0, S.x1, S.zOut, S.zOut + 0.08, 'stair');
  cs.add(S.x0, S.x1, -S.zOut - 0.08, -S.zOut, 'stair');
  cs.add(S.xW, S.x1, -S.zDiv, S.zDiv, 'stair');
  cs.add(S.x1, S.topX, -0.075, 0.075, 'stair');
  cs.add(S.x1, S.topX, -S.zOut - 0.08, -S.zOut, 'stair');
  // height-gated: these close floor-level nooks under/over the landing, so they must not block the landing/tunnel above or below
  if (floorIndex === 0) cs.add(-13.27, -13.16, -S.zOut, -0.02, 'stair', -Infinity, 1.4);
  if (floorIndex >= 4) cs.add(-13.27, -13.16, 0.02, S.zOut, 'stair', -1.9, Infinity);
}

export function buildStairs(parent, opts = {}) {
  const fi = opts.floorIndex | 0;
  const hasUp = fi < 4, hasDown = fi >= 1;
  const S = STAIR;
  const group = new THREE.Group();
  group.name = 'stairs';
  parent.add(group);

  const mats = {
    wood: new THREE.MeshStandardMaterial({ color: 0xb5804d, roughness: 0.62, metalness: 0.04 }),
    riser: new THREE.MeshStandardMaterial({ color: 0xf1ead9, roughness: 0.78 }),
    brass: new THREE.MeshStandardMaterial({ color: 0xc9a24b, roughness: 0.32, metalness: 0.85 }),
    frame: new THREE.MeshStandardMaterial({ color: 0x3b2a20, roughness: 0.55, metalness: 0.25 }),
    panel: new THREE.MeshStandardMaterial({ color: 0xefe4cf, roughness: 0.82 }),
    dark: new THREE.MeshBasicMaterial({ color: 0x0b0908 }),
    glow: new THREE.MeshBasicMaterial({ color: 0xffd27a }),
  };
  Object.values(mats).forEach((m) => { m.userData.own = true; });
  const B = new Bucket();

  const flight = (xLow, yLow, xHigh, yHigh, side) => {
    const zc = side * S.lane, w = S.laneW;
    const n = S.steps, dxT = (xHigh - xLow) / n, dy = (yHigh - yLow) / n;
    const sx = Math.sign(dxT), runS = Math.abs(dxT);
    for (let i = 0; i < n; i++) {
      const xe = xLow + sx * i * runS;
      const xc = xe + sx * runS * 0.5;
      const top = yLow + (i + 1) * dy;
      B.box(mats.wood, runS + 0.03, 0.055, w, xc, top - 0.0275, zc);
      B.box(mats.riser, 0.04, Math.abs(dy) + 0.03, w, xe + sx * 0.012, top - dy * 0.5 - 0.012, zc);
    }
    const ang = Math.atan2(yHigh - yLow, xHigh - xLow);
    const L = Math.hypot(xHigh - xLow, yHigh - yLow);
    const midY = (yLow + yHigh) / 2 + 0.43;
    for (const rz of [zc - side * (w / 2 - 0.03), zc + side * (w / 2 - 0.03)]) {
      for (let i = 0; i < n; i++) {
        const xc = xLow + sx * (i + 0.5) * runS;
        const top = yLow + (i + 1) * dy;
        B.box(mats.brass, 0.035, 0.34, 0.035, xc, top + 0.17, rz);
      }
      B.box(mats.brass, L + 0.1, 0.055, 0.06, (xLow + xHigh) / 2, midY, rz, 0, ang);
    }
  };

  const landingBox = (x0, x1, z0, z1, topY) => {
    const t = 0.09;
    B.box(mats.wood, x1 - x0, t, z1 - z0, (x0 + x1) / 2, topY - t / 2, (z0 + z1) / 2);
    B.box(mats.frame, Math.max(0.05, x1 - x0 - 0.03), 0.045, Math.max(0.05, z1 - z0 - 0.03), (x0 + x1) / 2, topY - t - 0.0225, (z0 + z1) / 2);
  };
  const railAlongX = (z, x0, x1, y, h = 0.36) => {
    const n = Math.max(2, Math.round((x1 - x0) / 0.45) + 1);
    for (let i = 0; i < n; i++) {
      const x = x0 + (x1 - x0) * i / (n - 1);
      B.box(mats.brass, 0.035, h, 0.035, x, y + h / 2, z);
    }
    B.box(mats.brass, x1 - x0 + 0.05, 0.05, 0.06, (x0 + x1) / 2, y + h, z);
  };
  const railAlongZ = (x, z0, z1, y, h = 0.36) => {
    const n = Math.max(2, Math.round(Math.abs(z1 - z0) / 0.45) + 1);
    for (let i = 0; i < n; i++) {
      const z = z0 + (z1 - z0) * i / (n - 1);
      B.box(mats.brass, 0.035, h, 0.035, x, y + h / 2, z);
    }
    B.box(mats.brass, 0.06, 0.05, Math.abs(z1 - z0) + 0.05, x, y + h, (z0 + z1) / 2);
  };
  const portal = (px, zc, y0, h, label, face = 1, signH = 0.19) => {
    B.box(mats.frame, 0.1, h + 0.14, 0.08, px, y0 + (h + 0.14) / 2, zc - 0.47);
    B.box(mats.frame, 0.1, h + 0.14, 0.08, px, y0 + (h + 0.14) / 2, zc + 0.47);
    B.box(mats.frame, 0.13, 0.14, 1.06, px, y0 + h + 0.07, zc);
    B.box(mats.glow, 0.04, 0.025, 0.86, px + face * 0.055, y0 + h + 0.004, zc);
    if (label) {
      const th = Math.max(96, Math.round(512 * signH / 0.94));
      const sp = signPanel(label, { pw: 0.94, ph: signH, tw: 512, th, size: Math.round(th * 0.6), bg: 'rgba(24,16,10,0.94)', fg: '#ffe2a8', border: '#c9a24b', bw: 4, radius: 14 });
      sp.position.set(px + face * 0.07, y0 + h + 0.07, zc);
      sp.rotation.y = face * Math.PI / 2;
      group.add(sp);
    }
  };

  if (hasUp) {
    flight(S.x1, 0, S.xW, S.half, 1);
    flight(S.xW, S.half, S.x1, S.rise, -1);
    // west upper landing
    landingBox(S.x0, S.xW, -S.zOut + 0.01, S.zOut - 0.01, S.half);
    railAlongX(S.zOut - 0.04, S.x0 + 0.04, S.xW - 0.02, S.half);
    railAlongX(-S.zOut + 0.04, S.x0 + 0.04, S.xW - 0.02, S.half);
    railAlongZ(S.x0 + 0.05, -S.zOut + 0.05, S.zOut - 0.05, S.half);
    // top landing + exit portal
    landingBox(S.x1, S.topX, -S.zOut + 0.01, -0.08, S.rise);
    railAlongX(-S.zOut + 0.04, S.x1 + 0.02, S.topX - 0.03, S.rise);
    portal(S.topX, -S.lane, S.rise, 0.78, opts.nextLabel ? `↑ 上楼 · ${opts.nextLabel}` : '↑ 上楼', 1, 0.17);
    // core wall between up-entry and down-entry (also supports the top landing)
    B.box(mats.panel, S.topX - S.x1 + 0.06, 2.9, 0.14, (S.x1 + S.topX) / 2, 1.45, 0);
    B.box(mats.wood, S.topX - S.x1 + 0.1, 0.06, 0.19, (S.x1 + S.topX) / 2, 2.9, 0);
  } else {
    // top floor: no up flight; low balustrade + guard across the south-lane well
    B.box(mats.panel, S.topX - S.x1 + 0.06, 0.96, 0.14, (S.x1 + S.topX) / 2, 0.48, 0);
    B.box(mats.wood, S.topX - S.x1 + 0.1, 0.06, 0.19, (S.x1 + S.topX) / 2, 0.99, 0);
    railAlongZ(S.x1 - 0.04, 0.1, S.zOut - 0.04, 0.0, 0.52);
  }

  if (hasDown) {
    flight(S.x1, 0, S.xW, -S.half, -1);
    flight(S.xW, -S.half, S.x1, -S.rise, 1);
    // west lower landing
    landingBox(S.x0, S.xW, -S.zOut + 0.01, S.zOut - 0.01, -S.half);
    railAlongX(S.zOut - 0.04, S.x0 + 0.04, S.xW - 0.02, -S.half);
    railAlongX(-S.zOut + 0.04, S.x0 + 0.04, S.xW - 0.02, -S.half);
    railAlongZ(S.x0 + 0.05, -S.zOut + 0.05, S.zOut - 0.05, -S.half);
    // lower tunnel to the next floor down
    landingBox(S.x1, S.topX, 0.085, S.zOut - 0.01, -S.rise);
    B.box(mats.panel, 1.04, 2.7, 0.04, -12.76, -1.3, 0.088);              // tunnel north wall
    B.box(mats.panel, 1.04, 2.36, 0.04, -12.76, -1.44, 0.985);            // tunnel south wall
    B.box(mats.frame, 1.04, 0.05, 0.94, -12.76, -0.205, 0.535);           // tunnel ceiling
    const back = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.42), mats.dark);
    back.position.set(S.topX - 0.07, -1.82, 0.53);
    back.rotation.y = -Math.PI / 2;
    group.add(back);
    portal(S.x1 - 0.05, S.lane, -S.rise, 1.02, opts.prevLabel ? `↓ 下楼 · ${opts.prevLabel}` : '↓ 下楼', -1, 0.2);
    // floor-level down-entry portal (north lane)
    portal(S.topX, -S.lane, 0, 1.5, opts.prevLabel ? `↓ 下楼 · ${opts.prevLabel}` : '↓ 下楼', 1, 0.19);
  } else {
    // basement: close the nook under the top landing
    B.box(mats.panel, 0.05, 2.42, 0.9, -13.225, 1.21, -0.53);
    B.box(mats.wood, 0.08, 0.07, 0.94, -13.225, 2.42, -0.53);
    B.box(mats.wood, 0.08, 0.12, 0.94, -13.225, 0.06, -0.53);
  }

  // vertical light bar on the west wall + ceiling glow
  B.box(mats.glow, 0.03, 2.3, 0.07, S.x0 + 0.055, 1.55, 0);

  B.build(group);

  // hanging direction sign before the staircase
  const label = fi === 0 ? '← 楼梯 · 上楼' : fi >= 4 ? '← 楼梯 · 下楼' : '← 楼梯 · 上 / 下楼';
  const hang = signPanel(label, { pw: 1.9, ph: 0.36, tw: 640, th: 120, size: 56, bg: 'rgba(24,16,10,0.92)', fg: '#ffe9c4', border: '#c9a24b', bw: 4, radius: 16, doubleSide: true });
  hang.position.set(-11.7, 2.32, 0);
  hang.rotation.y = Math.PI / 2;
  group.add(hang);
  for (const dz of [-0.68, 0.68]) {
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.12, 6), mats.frame);
    rod.position.set(-11.7, 2.94, dz);
    group.add(rod);
  }

  const light = new THREE.PointLight(0xffd9a0, 7.5, 6.5, 1.8);
  light.position.set(-15.8, 1.9, 0);
  group.add(light);
  const light2 = new THREE.PointLight(0xffe6bd, 3.2, 4.2, 1.8);
  light2.position.set(-12.6, 1.2, 0);
  group.add(light2);

  return {
    group,
    light, light2,
    update() {},
    dispose() {
      parent.remove(group);
      group.traverse((o) => {
        if (o.isMesh) {
          o.geometry.dispose();
          if (o.material.userData && o.material.userData.own) o.material.dispose();
        }
      });
    },
  };
}
