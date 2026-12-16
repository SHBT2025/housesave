// 1:24 RC off-road truck: arcade physics, drift, collisions, stomp squash, chase camera.
import * as THREE from 'three';
import { CAR, INVULN_TIME } from './config.js';
import { findNode } from './guest.js';

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const damp = (cur, target, lambda, dt) => cur + (target - cur) * (1 - Math.exp(-lambda * dt));
const _e = new THREE.Euler();
const _q = new THREE.Quaternion();

export class CarController {
  constructor(scene, assets) {
    this.model = assets.clone('car');
    this.model.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = false; } });
    this.group = new THREE.Group();
    this.group.name = 'car';
    this.group.add(this.model);
    scene.add(this.group);

    this.root = findNode(this.model, 'CarRoot') || this.model;
    this.body = findNode(this.model, 'Body');
    this.bodyRest = this.body ? this.body.quaternion.clone() : null;
    this.wheels = [];
    for (const [front, n] of [[true, 'Wheel_FL'], [true, 'Wheel_FR'], [false, 'Wheel_RL'], [false, 'Wheel_RR']]) {
      const w = findNode(this.model, n);
      if (w) this.wheels.push({ node: w, rest: w.quaternion.clone(), front });
    }

    // headlights + underglow
    this.headlight = new THREE.SpotLight(0xfff1cc, 0, 6.0, 0.62, 0.6, 1.3);
    this.headlight.position.set(0, 0.1, 0.11);
    this.headTarget = new THREE.Object3D();
    this.headTarget.position.set(0, 0.0, 2.8);
    this.group.add(this.headlight, this.headTarget);
    this.headlight.target = this.headTarget;
    this.underglow = new THREE.PointLight(0xff7a59, 0.8, 1.2, 1.6);
    this.underglow.position.set(0, 0.035, 0);
    this.group.add(this.underglow);

    this.x = 0; this.z = 0; this.yaw = 0;
    this.y = 0; this.pitch = 0; this.roll = 0; this.surf = null;
    this.group.rotation.order = 'YXZ';
    this.vx = 0; this.vz = 0; this.vF = 0; this.prevVF = 0; this.steer = 0;
    this.zoom = 1.0; this.zoomT = 1.0;
    this.camYaw = 0; this.camPitch = -0.34; this.camInit = false;
    this.camCur = new THREE.Vector3();
    this.bodyPitch = 0; this.bodyRoll = 0; this.accelSm = 0;
    this.invuln = 0; this.squashT = -1; this.squashDur = 0.62;
    this.shake = 0; this.wheelSpin = 0;
    this.safe = { x: 0, z: 0, yaw: 0 };
    this.place(0, 0, 0);
  }

  place(x, z, yaw, y = 0) {
    this.x = x; this.z = z; this.yaw = yaw;
    this.y = y; this.pitch = 0; this.roll = 0; this.surf = null;
    this.vx = 0; this.vz = 0; this.vF = 0; this.prevVF = 0; this.steer = 0;
    this.camYaw = yaw; this.camPitch = -0.34; this.camInit = false;
    this.camCur.set(0, 0, 0);
    this.safe = { x, z, yaw };
    this._sync();
  }

  /** tank-style free look: mouse moves the view, independent of the car's heading */
  look(dx, dy, sens = 0.0026) {
    this.camYaw -= dx * sens;
    this.camPitch -= dy * sens;
    if (this.camYaw > Math.PI) this.camYaw -= Math.PI * 2;
    else if (this.camYaw < -Math.PI) this.camYaw += Math.PI * 2;
    this.camPitch = clamp(this.camPitch, -0.95, 1.05);
  }

  /** point the view (and therefore the crosshair + laser) at a world position; pass the collider set so camera pull-in matches updateCamera */
  aimAt(x, y, z, snap = true, cs = null) {
    const dist = 0.95 * this.zoom;
    const baseH = this.y + 0.14 + 0.44 * Math.sqrt(this.zoom) + 0.05;
    const place = (cy) => {
      const px = this.x - Math.sin(cy) * dist, pz = this.z - Math.cos(cy) * dist;
      const hitT = cs ? cs.segmentHit(this.x, this.z, px, pz, 0.1, 'stair') : 1;
      if (hitT >= 1) return { cx: px, cz: pz, boost: 0 };
      const tt = Math.max(0.22, hitT * 0.9);
      return { cx: this.x - Math.sin(cy) * dist * tt, cz: this.z - Math.cos(cy) * dist * tt, boost: (1 - hitT) * 0.22 };
    };
    let cy = Math.atan2(x - this.x, z - this.z);
    let c = place(cy);
    for (let i = 0; i < 4; i++) {
      cy = Math.atan2(x - c.cx, z - c.cz);
      c = place(cy);
    }
    const camH = baseH + c.boost;
    const dx = x - c.cx, dy = y - camH, dz = z - c.cz;
    const len = Math.hypot(dx, dy, dz) || 1;
    this.camYaw = cy;
    this.camPitch = clamp(Math.asin(clamp(dy / len, -1, 1)), -0.95, 1.05);
    if (snap) this.camCur.set(c.cx, camH, c.cz);
  }

  resetRound(x, z, yaw) {
    this.place(x, z, yaw);
    this.invuln = 0; this.squashT = -1; this.shake = 0;
    this.model.scale.set(1, 1, 1);
    this.model.visible = true;
    if (this.body) { this.bodyPitch = 0; this.bodyRoll = 0; this.accelSm = 0; }
  }

  markSafe() { if (this.surf && this.surf !== 'runner') return; this.safe.x = this.x; this.safe.z = this.z; this.safe.yaw = this.yaw; }

  /** soft collision (guest foot): reflect the inward velocity, returns the impact speed along the normal */
  bounceSoft(nx, nz, factor = 1.45) {
    const vn = this.vx * nx + this.vz * nz;
    if (vn >= 0) return 0;
    this.vx -= factor * vn * nx;
    this.vz -= factor * vn * nz;
    const fx = Math.sin(this.yaw), fz = Math.cos(this.yaw);
    const vF = clamp(this.vx * fx + this.vz * fz, -CAR.maxReverse, CAR.maxSpeed);
    this.vx += (vF - (this.vx * fx + this.vz * fz)) * fx;
    this.vz += (vF - (this.vx * fx + this.vz * fz)) * fz;
    this.vF = vF;
    return -vn;
  }

  inPool(pools) {
    for (const p of pools || []) {
      if (this.x > p.x0 + 0.08 && this.x < p.x1 - 0.08 && this.z > p.z0 + 0.08 && this.z < p.z1 - 0.08) return p;
    }
    return null;
  }

  applyHit(nx, nz) {
    this.invuln = INVULN_TIME;
    this.squashT = 0;
    this.vx = nx * 2.5; this.vz = nz * 2.5; this.vF = 0; this.steer = 0;
    this.shake = 1;
  }

  setTheme(theme, dark) {
    this.headlight.intensity = dark ? 11 : 0;
    this.headlight.visible = dark;
    this.underglow.intensity = dark ? 2.4 : 0.8;
    if (theme && theme.lamp) this.underglow.color.set(theme.lamp);
  }

  setZoom(deltaY) {
    this.zoomT = clamp(this.zoomT + (deltaY > 0 ? 1 : -1) * 0.1, 0.55, 1.45);
  }

  update(dt, time, input, ctx = {}) {
    const cs = ctx.cs;
    this.invuln = Math.max(0, this.invuln - dt);
    const fwd = input.fwd || 0, back = input.back || 0, steerIn = input.steer || 0, drift = !!input.drift;

    const maxSteer = CAR.maxSteerLow + (CAR.maxSteerHigh - CAR.maxSteerLow) * clamp(Math.abs(this.vF) / CAR.maxSpeed, 0, 1);
    this.steer = damp(this.steer, steerIn * maxSteer, 10, dt);

    let yawRate = clamp(this.steer * 2.6 * this.vF, -CAR.yawClamp, CAR.yawClamp);
    if (drift) yawRate *= 1.22;
    this.yaw += yawRate * dt;
    const fx = Math.sin(this.yaw), fz = Math.cos(this.yaw);
    const lx = Math.cos(this.yaw), lz = -Math.sin(this.yaw);

    let vF = this.vx * fx + this.vz * fz;
    let vL = this.vx * lx + this.vz * lz;

    if (fwd > 0) {
      const k = 1 - clamp(vF / CAR.maxSpeed, 0, 1) * 0.45;
      vF += CAR.accel * fwd * k * dt;
    } else if (back > 0) {
      if (vF > 0.08) vF -= CAR.brake * back * dt;
      else vF -= CAR.accel * 0.78 * back * dt;
    }
    if (drift && fwd < 0.1) vF -= vF * 1.3 * dt;
    if (!drift && fwd < 0.05 && back < 0.05) {
      const c = CAR.coast * dt;
      vF = Math.abs(vF) <= c ? 0 : vF - Math.sign(vF) * c;
    }
    vF -= vF * CAR.drag * dt * (fwd > 0 ? 0.35 : 1);
    if (Math.abs(vF) < 0.02 && fwd < 0.05 && back < 0.05) vF = 0;
    vF = clamp(vF, -CAR.maxReverse, CAR.maxSpeed);

    const grip = drift ? CAR.gripDrift : CAR.grip;
    vL *= Math.exp(-grip * dt);

    this.vx = fx * vF + lx * vL;
    this.vz = fz * vF + lz * vL;
    this.vF = vF;

    let px = this.x + this.vx * dt, pz = this.z + this.vz * dt;
    let bump = 0;
    if (cs) {
      const p = { x: px, z: pz };
      const res = cs.resolveCircle(p, CAR.radius + 0.01, this.y);
      if (res.hit) {
        const vn = this.vx * res.nx + this.vz * res.nz;
        if (vn < 0) {
          bump = Math.min(1, Math.abs(vn) / 1.6);
          this.vx -= 1.35 * vn * res.nx;
          this.vz -= 1.35 * vn * res.nz;
          this.vF = this.vx * fx + this.vz * fz;
        }
        px = p.x; pz = p.z;
      }
    }
    this.x = px; this.z = pz;

    // wheel spin + steer
    this.wheelSpin += (vF / CAR.wheelR) * dt;
    for (const w of this.wheels) {
      _e.set(this.wheelSpin, w.front ? this.steer : 0, 0, 'YXZ');
      _q.setFromEuler(_e);
      w.node.quaternion.copy(w.rest).multiply(_q);
    }
    // body pitch / roll
    if (this.body) {
      const acc = clamp((vF - this.prevVF) / Math.max(dt, 1e-4), -6, 6);
      this.accelSm = damp(this.accelSm, acc, 8, dt);
      this.bodyPitch = damp(this.bodyPitch, clamp(-this.accelSm * 0.016, -0.075, 0.075), 10, dt);
      this.bodyRoll = damp(this.bodyRoll, clamp(yawRate * vF * 0.03, -0.085, 0.085), 10, dt);
      _e.set(this.bodyPitch, 0, this.bodyRoll, 'YXZ');
      _q.setFromEuler(_e);
      this.body.quaternion.copy(this.bodyRest).multiply(_q);
    }
    this.prevVF = vF;

    // squash animation after being stepped on
    if (this.squashT >= 0) {
      this.squashT += dt;
      const k = this.squashT / this.squashDur;
      if (k >= 1) {
        this.squashT = -1;
        this.model.scale.set(1, 1, 1);
      } else {
        let sy;
        if (k < 0.16) sy = 1 - 0.78 * (k / 0.16);
        else if (k < 0.42) sy = 0.22;
        else {
          const u = (k - 0.42) / 0.58;
          sy = 0.22 + 0.78 * Math.sin(u * Math.PI * 0.5) + Math.sin(u * Math.PI) * 0.12 * (1 - u);
        }
        const w = 1 + (1 - sy) * 0.55;
        this.model.scale.set(w, Math.max(0.2, sy), w);
      }
    }
    const blink = this.invuln > 0 && this.squashT < 0 && Math.sin(time * 26) < -0.35;
    this.model.visible = !blink;
    this.shake = Math.max(0, this.shake - dt * 2.2);

    // terrain height / stairs
    if (ctx.surface) {
      const r = ctx.surface(this.x, this.z, this.y);
      if (r) {
        this.surf = r.surf || 'stair';
        const dy = r.y - this.y;
        this.y = Math.abs(dy) > 0.6 ? r.y : damp(this.y, r.y, 16, dt);
        const sl = r.slope || 0;
        this.pitch = damp(this.pitch, -Math.atan(sl * Math.sin(this.yaw)), 12, dt);
        this.roll = damp(this.roll, Math.atan(sl * Math.cos(this.yaw)) * 0.7, 12, dt);
      } else {
        this.surf = null;
        this.y = damp(this.y, 0, 14, dt);
        if (Math.abs(this.y) < 0.002) this.y = 0;
        this.pitch = damp(this.pitch, 0, 12, dt);
        this.roll = damp(this.roll, 0, 12, dt);
      }
    }

    if (ctx.audio) {
      ctx.audio.engine(clamp(Math.abs(vF) / CAR.maxSpeed, 0, 1), Math.min(1, fwd + back), drift && Math.abs(vF) > 0.5, true);
    } else if (ctx.engine) {
      ctx.engine(clamp(Math.abs(vF) / CAR.maxSpeed, 0, 1), Math.min(1, fwd + back), drift && Math.abs(vF) > 0.5);
    }
    this._sync();
    return bump;
  }

  _sync() {
    this.group.position.set(this.x, this.y, this.z);
    this.group.rotation.set(this.pitch, this.yaw, this.roll);
  }

  updateCamera(camera, dt, time, cs) {
    this.zoom = damp(this.zoom, this.zoomT, 8, dt);
    const dist = 0.95 * this.zoom;
    const height = 0.44 * Math.sqrt(this.zoom) + 0.05;
    const cy = this.camYaw, cp = this.camPitch;
    const cc = Math.cos(cp);
    const vx = Math.sin(cy) * cc, vy = Math.sin(cp), vz = Math.cos(cy) * cc;
    // camera orbits behind the car along camYaw only; pitch tilts the view in place (tank style)
    const px = this.x - Math.sin(cy) * dist, pz = this.z - Math.cos(cy) * dist;
    let hitT = 1;
    if (cs) hitT = cs.segmentHit(this.x, this.z, px, pz, 0.1, 'stair');
    let tx = px, tz = pz, boost = 0;
    if (hitT < 1) {
      const tt = Math.max(0.22, hitT * 0.9);
      tx = this.x - Math.sin(cy) * dist * tt; tz = this.z - Math.cos(cy) * dist * tt;
      boost = (1 - hitT) * 0.22;
    }
    const ty = this.y + 0.14 + height + boost;
    if (this.camCur.lengthSq() === 0) this.camCur.set(tx, ty, tz);
    this.camCur.x = damp(this.camCur.x, tx, 13, dt);
    this.camCur.y = damp(this.camCur.y, ty, 9, dt);
    this.camCur.z = damp(this.camCur.z, tz, 13, dt);
    const sh = this.shake;
    camera.position.set(
      this.camCur.x + (Math.random() - 0.5) * 0.07 * sh,
      this.camCur.y + (Math.random() - 0.5) * 0.05 * sh,
      this.camCur.z + (Math.random() - 0.5) * 0.07 * sh,
    );
    camera.lookAt(camera.position.x + vx, camera.position.y + vy, camera.position.z + vz);
    if (sh > 0.01) camera.rotation.z += (Math.random() - 0.5) * 0.06 * sh;
  }
}
