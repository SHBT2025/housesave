// FloorInstance: builds one floor's scene graph (arch, props, water, guests, colliders, hides, stairs, elevator, yard).
import * as THREE from 'three';
import { manifest } from './assets.js';
import { buildWalls } from './colliders.js';
import { roomKit, newLayout } from './layout_dsl.js';
import { corridorLayout, layoutRoom } from './rooms.js';
import { GuestRig } from './guest.js';
import { THEMES, FLOORS } from './config.js';
import { Speech, Particles, Splats } from './fx.js';
import { buildStairs, addStairColliders } from './stairs.js';
import { ElevatorUnit, addElevatorColliders, ELEV } from './elevator.js';
import { buildYard, addYardColliders, YARD_HIDES, YARD } from './yard.js';

const WATER_VS = `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;
const WATER_FS = `
uniform float uTime; uniform vec3 uA; uniform vec3 uB; uniform float uGlint;
varying vec2 vUv;
void main() {
  vec2 p = vUv * vec2(13.0, 13.0);
  float w = sin(p.x * 1.7 + uTime * 1.3) * 0.5 + sin(p.y * 2.3 - uTime * 1.1) * 0.5;
  float w2 = sin((p.x + p.y) * 3.1 + uTime * 1.9) * 0.5 + 0.5;
  float c = clamp(0.5 + 0.3 * w + 0.2 * w2, 0.0, 1.0);
  vec3 col = mix(uA, uB, c);
  float spark = smoothstep(0.88, 1.0, w2) * uGlint;
  col += vec3(1.0, 0.98, 0.9) * spark;
  gl_FragColor = vec4(col, 0.82);
}`;

const WATER_COLORS = {
  onsen: ['#2fd0c0', '#c4fff2', 0.45],
  main: ['#1aa9dd', '#a6f2ff', 0.55],
  sky: ['#2b93e0', '#ffcfae', 0.6],
};

function makeWater(kind) {
  const [a, b, glint] = WATER_COLORS[kind] || WATER_COLORS.main;
  return new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uA: { value: new THREE.Color(a) }, uB: { value: new THREE.Color(b) }, uGlint: { value: glint } },
    vertexShader: WATER_VS, fragmentShader: WATER_FS,
    transparent: true, depthWrite: false,
  });
}

function projectOut(cs, x, z, m) {
  for (let pass = 0; pass < 4; pass++) {
    let moved = false;
    for (const b of cs.boxes) {
      if (x > b.x0 - m && x < b.x1 + m && z > b.z0 - m && z < b.z1 + m) {
        const dl = x - (b.x0 - m), dr = (b.x1 + m) - x, dn = z - (b.z0 - m), ds = (b.z1 + m) - z;
        const mn = Math.min(dl, dr, dn, ds);
        if (mn === dl) x = b.x0 - m; else if (mn === dr) x = b.x1 + m; else if (mn === dn) z = b.z0 - m; else z = b.z1 + m;
        moved = true;
      }
    }
    if (!moved) break;
  }
  return { x, z };
}

/** Pure data plan for a floor: layout lists, colliders, reachable hide spots. No meshes. */
export function planFloor(floor) {
  const L = newLayout();
  corridorLayout(floor, floor.corridor, L);
  for (const r of floor.rooms) {
    r.pool = floor.pools.find((p) => p.room === r.id) || null;
    layoutRoom(roomKit(r, L));
  }
  const cs = buildWalls(floor);
  addStairColliders(cs, floor.index | 0);
  addElevatorColliders(cs);
  if (floor.id === '1F') addYardColliders(cs);
  for (const p of L.props) {
    const key = p.key;
    if (p.col === false) continue;
    if (Array.isArray(p.col)) {
      const c = Math.cos(p.ry), s = Math.sin(p.ry);
      for (const [ox, oz, w, d] of p.col) {
        const wx = p.x + (ox * c + oz * s) * p.s;
        const wz = p.z + (-ox * s + oz * c) * p.s;
        cs.addBox(wx, wz, w * p.s, d * p.s, p.ry, key);
      }
    } else {
      cs.addProp(p.x, p.z, p.ry, manifest[key].bbox, p.s);
    }
  }
  const hideList = L.hides.slice();
  if (floor.id === '1F') for (const h of YARD_HIDES) hideList.push({ x: h.x, z: h.z, note: h.note, yard: true });
  const hides = [];
  for (const h of hideList) {
    const p = projectOut(cs, h.x, h.z, 0.13);
    let room = floor.corridor;
    if (h.yard) {
      room = { id: 'yard', name: '后院花园' };
    } else {
      for (const r of floor.rooms) {
        if (p.x >= r.x0 && p.x <= r.x1 && p.z >= r.z0 && p.z <= r.z1) { room = r; break; }
      }
    }
    hides.push({
      x: p.x, z: p.z, note: h.note || '',
      floorId: floor.id, floorShort: floor.short, floorName: floor.name,
      roomId: room.id, roomName: room.name,
    });
  }
  return { L, cs, hides };
}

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

export class FloorInstance {
  constructor(scene, assets, floor, opts = {}) {
    this.scene = scene;
    this.assets = assets;
    this.floor = floor;
    this.theme = THEMES[floor.sky] || THEMES.afternoon;
    this.group = new THREE.Group();
    this.group.name = 'floor_' + floor.id;
    scene.add(this.group);

    // 1) architecture shell
    const arch = assets.clone('arch_' + floor.id);
    arch.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
    this.group.add(arch);

    // 2-3) layout + colliders + reachable hide spots
    const plan = planFloor(floor);
    const L = (this.layout = plan.L);
    const cs = (this.cs = plan.cs);
    this.hides = plan.hides;

    // 4) props
    this.props = [];
    for (const p of L.props) {
      const key = p.key;
      const bb = manifest[key] ? manifest[key].bbox : [0, 0, 0, 0, 0, 0];
      let y = p.y;
      if (bb[1] < -0.003) y += -bb[1] * p.s;
      const o = assets.prop(key, p.x, p.z, p.ry, y, p.s);
      if (p.noShadow) o.traverse((n) => { if (n.isMesh) n.castShadow = false; });
      this.group.add(o);
      this.props.push(o);
    }

    // 5) lights: room accent lights + theme fill lights
    this.lights = [];
    const addLight = (x, y, z, color, intensity, dist) => {
      const l = new THREE.PointLight(color, intensity, dist, 1.8);
      l.position.set(x, y, z);
      this.group.add(l);
      this.lights.push(l);
    };
    for (const l of L.lights) addLight(l.x, l.y, l.z, l.color, l.intensity, l.distance);
    for (const [x, y, z, c, i, d] of this.theme.points) addLight(x, y, z, c, i, d);

    // 6) pool water surfaces
    this.waters = [];
    for (const p of floor.pools) {
      const w = p.x1 - p.x0, d = p.z1 - p.z0;
      const mat = makeWater(p.kind);
      const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat);
      mesh.rotation.x = -Math.PI / 2;
      mesh.position.set((p.x0 + p.x1) / 2, p.waterY, (p.z0 + p.z1) / 2);
      mesh.renderOrder = 1;
      this.group.add(mesh);
      this.waters.push({ mesh, mat, pool: p });
    }

    // 7) feedback fx (speech bubbles, particles, splats)
    this.fx = {
      speech: new Speech(this.group),
      particles: new Particles(this.group),
      splats: new Splats(this.group, 30),
    };

    // 8) guests
    this.guests = [];
    const onStomp = opts.onStomp || (() => {});
    L.guests.forEach((g, i) => {
      let def = g;
      if (g.mode === 'swim' && g.waterY == null) {
        const room = floor.rooms.find((r) => g.x >= r.x0 - 0.5 && g.x <= r.x1 + 0.5 && g.z >= r.z0 - 0.5 && g.z <= r.z1 + 0.5);
        const pool = room && floor.pools.find((p) => p.room === room.id);
        const wy = pool ? pool.waterY : (floor.pools[0] ? floor.pools[0].waterY : -0.15);
        def = Object.assign({}, g, { waterY: wy });
      }
      const rig = new GuestRig(assets, def, i, { ringParent: this.group, onStomp, offset: (floor.index | 0) * 2 });
      rig.floorId = floor.id;
      rig.homeFloorId = floor.id;
      this.guests.push(rig);
      this.group.add(rig.group);
    });

    // 9) staircase (west end of corridor) + physical elevator (east end)
    this.stairs = buildStairs(this.group, {
      floorIndex: floor.index | 0,
      nextLabel: FLOORS[floor.index + 1]?.short,
      prevLabel: FLOORS[floor.index - 1]?.short,
    });
    const elev = floor.corridor.elevator;
    this.elevator = { x: elev.x, z: elev.z };
    this.elevObj = new ElevatorUnit(this.group, {
      floorIndex: floor.index | 0,
      theme: this.theme,
      onRequest: opts.onElevator || null,
      padX: elev.x, padZ: elev.z,
      closed: !!opts.elevatorClosed,
    });

    // 10) back garden (1F only)
    this.yard = null;
    if (floor.id === '1F') {
      this.yard = buildYard(this.group, {
        fx: this.fx,
        audio: opts.audio || null,
        onSquash: opts.onSquash || null,
      });
    }

    this.targetMarker = null;
  }

  /** glowing beacon at the hidden target; visibility driven by targetDist in update() */
  setTarget(hide) {
    this.clearTarget();
    const g = new THREE.Group();
    g.position.set(hide.x, 0.02, hide.z);
    const ringMat = new THREE.MeshBasicMaterial({ color: 0xffc24a, transparent: true, opacity: 0.9, depthWrite: false, side: THREE.DoubleSide });
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.2, 0.265, 36), ringMat);
    ring.rotation.x = -Math.PI / 2;
    const beamMat = new THREE.MeshBasicMaterial({ color: 0xffcf5e, transparent: true, opacity: 0.3, depthWrite: false, side: THREE.DoubleSide });
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.14, 1.2, 16, 1, true), beamMat);
    beam.position.y = 0.6;
    const light = new THREE.PointLight(0xffc95a, 0.8, 1.5, 1.8);
    light.position.set(0, 0.3, 0);
    g.add(ring, beam, light);
    g.visible = false;
    this.group.add(g);
    this.targetMarker = { group: g, ringMat, beamMat, light };
  }

  clearTarget() {
    const tm = this.targetMarker;
    if (!tm) return;
    this.group.remove(tm.group);
    tm.group.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
    this.targetMarker = null;
  }

  roomAt(x, z) {
    if (this.floor.id === '1F' && z > YARD.z0 - 0.12) return { id: 'yard', name: '后院花园' };
    for (const r of this.floor.rooms) {
      if (x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1) return r;
    }
    return this.floor.corridor;
  }

  /** earliest fraction [0,1] along the XZ segment where a solid wall blocks (walls only, not props). */
  _wallT(ax, az, bx, bz) {
    const dx = bx - ax, dz = bz - az;
    let best = 1;
    for (const b of this.cs.boxes) {
      if (b.tag !== 'wall') continue;
      let tmin = 0, tmax = 1;
      if (Math.abs(dx) < 1e-9) { if (ax < b.x0 || ax > b.x1) continue; }
      else { let t1 = (b.x0 - ax) / dx, t2 = (b.x1 - ax) / dx; if (t1 > t2) [t1, t2] = [t2, t1]; tmin = Math.max(tmin, t1); tmax = Math.min(tmax, t2); }
      if (Math.abs(dz) < 1e-9) { if (az < b.z0 || az > b.z1) continue; }
      else { let t1 = (b.z0 - az) / dz, t2 = (b.z1 - az) / dz; if (t1 > t2) [t1, t2] = [t2, t1]; tmin = Math.max(tmin, t1); tmax = Math.min(tmax, t2); }
      if (tmax >= tmin && tmin < best) best = Math.max(0, tmin);
    }
    return best;
  }

  /** raycast for the laser: buttons, guests, yard insects/cat, elevator face and walls. Returns {t, point, type, ref} or null. */
  resolveLaser(ray, maxT = 14) {
    const o = ray.ray.origin, d = ray.ray.direction;
    let best = null;
    const take = (t, type, ref) => {
      if (t >= 0 && t < maxT && (!best || t < best.t)) best = { t, type, ref };
    };
    for (const b of this.elevObj.buttons) {
      take(raySphereT(o.x, o.y, o.z, d.x, d.y, d.z, b.pos.x, b.pos.y, b.pos.z, b.r), 'button', b);
    }
    for (const gu of this.guests) {
      const s = gu.s, gy = gu.group.position.y || 0;
      const gx = gu.group.position.x, gz = gu.group.position.z;
      if (gu.mode === 'zombie') {
        // body spheres + a dedicated head sphere (hit.head === true drives the 2 s headshot)
        for (const [hy, hr] of [[0.12, 0.16], [0.58, 0.17], [1.02, 0.18]]) {
          const t = raySphereT(o.x, o.y, o.z, d.x, d.y, d.z, gx, gy + hy * s, gz, hr * s);
          if (t >= 0 && t < maxT && (!best || t < best.t)) best = { t, type: 'zombie', ref: gu, head: false };
        }
        const th = raySphereT(o.x, o.y, o.z, d.x, d.y, d.z, gx, gy + 1.5 * s, gz, 0.16 * s);
        if (th >= 0 && th < maxT && (!best || th < best.t)) best = { t: th, type: 'zombie', ref: gu, head: true };
        continue;
      }
      if (gu.mode === 'bitten' || gu.mode === 'dead') continue;
      for (const [hy, hr] of [[0.12, 0.16], [0.58, 0.17], [1.02, 0.18], [1.46, 0.17]]) {
        const t = raySphereT(o.x, o.y, o.z, d.x, d.y, d.z, gx, gy + hy * s, gz, hr * s);
        if (t >= 0 && t < maxT && (!best || t < best.t)) best = { t, type: 'guest', ref: gu };
      }
    }
    if (this.yard) {
      const y = this.yard.raycast(o.x, o.y, o.z, d.x, d.y, d.z, best ? Math.min(maxT, best.t) : maxT);
      if (y && (!best || y.t < best.t)) best = y;
    }
    if (this.extraRay) {
      const y = this.extraRay(o.x, o.y, o.z, d.x, d.y, d.z, best ? Math.min(maxT, best.t) : maxT);
      if (y && (!best || y.t < best.t)) best = y;
    }
    if (Math.abs(d.x) > 1e-6) {
      const t = (ELEV.frontX - o.x) / d.x;
      if (t > 0 && t < maxT && (!best || t < best.t)) {
        const py = o.y + d.y * t, pz = o.z + d.z * t;
        if (pz > -1.52 && pz < 1.52 && py > 0 && py < 2.92) best = { t, type: 'wall', ref: null };
      }
    }
    if (!best) return null;
    const px = o.x + d.x * best.t, pz = o.z + d.z * best.t;
    if (best.type !== 'wall') {
      const wt = this._wallT(o.x, o.z, px, pz);
      if (wt < 0.985) {
        const tt = best.t * wt;
        return { t: tt, type: 'wall', ref: null, point: new THREE.Vector3(o.x + d.x * tt, o.y + d.y * tt, o.z + d.z * tt) };
      }
    }
    best.point = new THREE.Vector3(px, o.y + d.y * best.t, pz);
    return best;
  }

  update(dt, time, ctx = {}) {
    this.fx.speech.update(dt);
    this.fx.particles.update(dt);
    this.stairs.update(dt, time);
    this.elevObj.update(dt, time);
    for (const gu of this.guests) gu.update(dt, time, ctx);
    for (const w of this.waters) w.mat.uniforms.uTime.value = time;
    if (this.yard) this.yard.update(dt, time, ctx.yard || {});

    const tm = this.targetMarker;
    if (tm) {
      const d = ctx.targetDist != null ? ctx.targetDist : 99;
      const show = d < 6.5;
      tm.group.visible = show;
      if (show) {
        const near = 1 - Math.min(1, d / 6.5);
        const kk = 0.5 + 0.5 * Math.sin(time * 4.2);
        tm.ringMat.opacity = 0.65 + 0.3 * kk;
        tm.beamMat.opacity = 0.14 + 0.22 * near;
        tm.light.intensity = 0.2 + 0.7 * near;
        const s = 0.85 + 0.25 * kk;
        tm.group.scale.set(s, 1, s);
      }
    }
  }

  dispose() {
    this.clearTarget();
    for (const gu of this.guests) gu.dispose();
    for (const w of this.waters) { w.mesh.geometry.dispose(); w.mat.dispose(); }
    this.stairs.dispose();
    this.elevObj.dispose();
    if (this.yard) this.yard.dispose();
    this.fx.speech.clear();
    this.fx.particles.clear();
    this.fx.particles.geo.dispose();
    for (const m of this.fx.particles.mats.values()) m.dispose();
    this.fx.splats.clear();
    this.fx.splats.geo.dispose();
    this.scene.remove(this.group);
  }
}
