// Roof-mounted laser turret on the RC car, aimed with the screen-centre crosshair.
// The view is rotated by the mouse (tank style), so the beam always fires through screen centre.
// Visuals only (turret, beam, impact glow); gameplay hit effects are driven by ctx.onBeam / ctx.resolve.
import * as THREE from 'three';

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const damp = (cur, target, lambda, dt) => cur + (target - cur) * (1 - Math.exp(-lambda * dt));
const UP = new THREE.Vector3(0, 1, 0);

export class LaserSystem {
  constructor(carGroup, scene, camera) {
    this.carGroup = carGroup;
    this.scene = scene;
    this.camera = camera;
    this.ndc = new THREE.Vector2(0, 0);
    this.firing = false;
    this.active = false;
    this.heat = 0;
    this.yaw = 0; this.pitch = -0.2;
    this.hit = null;
    this.mountY = 0.15;
    this.pivotOff = new THREE.Vector3(0, 0.034, -0.035);
    this._ray = new THREE.Raycaster();
    this._ray.near = 0; this._ray.far = 80;
    this._vA = new THREE.Vector3(); this._vB = new THREE.Vector3(); this._vC = new THREE.Vector3();
    this._vD = new THREE.Vector3(); this._q = new THREE.Quaternion();

    const gm = new THREE.MeshStandardMaterial({ color: 0x23272e, roughness: 0.34, metalness: 0.78 });
    const dk = new THREE.MeshStandardMaterial({ color: 0x111317, roughness: 0.5, metalness: 0.6 });
    const gd = new THREE.MeshStandardMaterial({ color: 0xc9a24b, roughness: 0.3, metalness: 0.9 });
    this.lensMat = new THREE.MeshBasicMaterial({ color: 0x5a3320 });
    this.stripMat = new THREE.MeshBasicMaterial({ color: 0xff7a36 });

    const mount = new THREE.Group();
    mount.position.set(0, this.mountY, -0.035);
    carGroup.add(mount);
    this.mount = mount;
    const cyl = (r1, r2, h, mat, x, y, z, rx = 0) => {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, 16), mat);
      m.position.set(x, y, z); m.rotation.x = rx;
      mount.add(m); return m;
    };
    cyl(0.031, 0.036, 0.014, dk, 0, 0.007, 0);
    cyl(0.012, 0.014, 0.022, gm, 0, 0.024, 0);
    const pivot = new THREE.Group();
    pivot.position.set(0, 0.034, 0);
    pivot.rotation.order = 'YXZ';
    mount.add(pivot);
    this.pivot = pivot;
    const housing = new THREE.Mesh(new THREE.BoxGeometry(0.038, 0.03, 0.054), gm);
    housing.position.set(0, 0.002, 0.006);
    pivot.add(housing);
    for (const sx of [-1, 1]) {
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.011, 0.032), this.stripMat);
      strip.position.set(sx * 0.02, 0.002, 0.004);
      pivot.add(strip);
      const fin = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.014, 0.024), dk);
      fin.position.set(sx * 0.014, 0.018, -0.008);
      fin.rotation.x = -0.35;
      pivot.add(fin);
    }
    cyl(0.0085, 0.011, 0.09, dk, 0, 0.002, 0.062, Math.PI / 2);
    cyl(0.0125, 0.0125, 0.008, gd, 0, 0.002, 0.086, Math.PI / 2);
    cyl(0.0115, 0.0115, 0.006, gd, 0, 0.002, 0.1, Math.PI / 2);
    const lens = new THREE.Mesh(new THREE.SphereGeometry(0.0125, 14, 10), this.lensMat);
    lens.position.set(0, 0.002, 0.106);
    pivot.add(lens);
    this.lens = lens;
    this.muzzle = new THREE.Object3D();
    this.muzzle.position.set(0, 0.002, 0.112);
    pivot.add(this.muzzle);

    // beam (world space, aligned each frame)
    const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true);
    beamGeo.translate(0, 0.5, 0);
    this.beamCore = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ color: 0xff7a3c, transparent: true, opacity: 0.92, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.beamGlow = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ color: 0xff4a1e, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.beamCore.frustumCulled = false; this.beamGlow.frustumCulled = false;
    this.beamCore.visible = false; this.beamGlow.visible = false;
    scene.add(this.beamCore, this.beamGlow);

    this.impact = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 10), new THREE.MeshBasicMaterial({ color: 0xffc27a, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.impact.visible = false;
    this.impactLight = new THREE.PointLight(0xff7a3a, 0, 2.6, 1.8);
    scene.add(this.impact, this.impactLight);
  }

  setFiring(v) { this.firing = !!v; }

  hide() {
    this.active = false;
    this.firing = false;
    this.heat = 0;
    this.beamCore.visible = this.beamGlow.visible = false;
    this.impact.visible = false;
    this.impactLight.intensity = 0;
  }

  _groundHit(ray, groundY) {
    const o = ray.ray.origin, d = ray.ray.direction;
    let t = 12;
    if (d.y < -1e-4) t = (groundY - o.y) / d.y;
    if (!(t > 0)) t = 12;
    t = clamp(t, 0.45, 12);
    const p = this._vD.set(o.x + d.x * t, o.y + d.y * t, o.z + d.z * t).clone();
    return { t, point: p, type: 'ground', ref: null };
  }

  update(dt, time, ctx) {
    if (!this.active) { this.hide(); return; }
    const cam = this.camera;
    const ray = this._ray;
    ray.setFromCamera(this.ndc, cam);
    let hit = null;
    try { hit = ctx.resolve(ray); } catch (e) { hit = null; }
    if (!hit) hit = this._groundHit(ray, ctx.groundY || 0);
    this.hit = hit;

    // orient turret toward the hit point
    this.carGroup.updateWorldMatrix(true, false);
    const local = this._vB.copy(hit.point);
    this.carGroup.worldToLocal(local);
    const rx = local.x - this.pivotOff.x, ry = local.y - (this.mountY + this.pivotOff.y), rz = local.z - this.pivotOff.z;
    const hd = Math.hypot(rx, rz);
    const yawD = clamp(Math.atan2(rx, rz), -2.5, 2.5);
    const pitchD = clamp(-Math.atan2(ry, Math.max(hd, 0.05)), -1.15, 0.55);
    this.yaw = damp(this.yaw, yawD, 18, dt);
    this.pitch = damp(this.pitch, pitchD, 18, dt);
    this.pivot.rotation.y = this.yaw;
    this.pivot.rotation.x = this.pitch;

    // heat / muzzle glow
    this.heat = damp(this.heat, this.firing ? 1 : 0, this.firing ? 16 : 5, dt);
    const fl = 0.82 + 0.18 * Math.sin(time * 43) * Math.sin(time * 17);
    const h = clamp(this.heat, 0, 1);
    this.lensMat.color.setRGB(0.35 + 0.65 * h * fl, 0.2 + 0.55 * h * fl, 0.12 + 0.35 * h * fl);
    this.stripMat.color.setRGB(0.55 + 0.45 * h, 0.3 + 0.3 * h * fl, 0.12);
    this.lens.scale.setScalar(1 + 0.35 * h * fl);

    const firing = this.firing && h > 0.08;
    if (firing) {
      this.mount.updateWorldMatrix(true, true);
      const mp = this.muzzle.getWorldPosition(this._vC);
      const dir = this._vA.copy(hit.point).sub(mp);
      const len = dir.length();
      if (len > 0.03) {
        dir.multiplyScalar(1 / len);
        this._q.setFromUnitVectors(UP, dir);
        const rad = (0.0065 + 0.0025 * fl) * (0.5 + 0.5 * h);
        this.beamCore.position.copy(mp); this.beamCore.quaternion.copy(this._q);
        this.beamCore.scale.set(rad, len, rad);
        this.beamGlow.position.copy(mp); this.beamGlow.quaternion.copy(this._q);
        this.beamGlow.scale.set(rad * 3.1, len, rad * 3.1);
        this.beamCore.material.opacity = 0.72 + 0.24 * fl;
        this.beamGlow.material.opacity = 0.22 + 0.12 * fl;
        this.beamCore.visible = this.beamGlow.visible = true;
      }
      const hot = hit.type === 'guest' || hit.type === 'cat' || hit.type === 'insect' || hit.type === 'zombie' || hit.type === 'swarm' || hit.type === 'bitten';
      this.impact.position.copy(hit.point);
      this.impact.scale.setScalar(0.75 + 0.6 * h * (0.75 + 0.25 * fl) + (hot ? 0.25 : 0));
      this.impact.material.opacity = 0.65 + 0.3 * fl;
      this.impact.material.color.setRGB(1, hot ? 0.68 : 0.45, hot ? 0.34 : 0.2);
      this.impact.visible = true;
      this.impactLight.position.copy(hit.point);
      this.impactLight.position.y += 0.04;
      this.impactLight.intensity = 3.0 * h * fl;
      this.impactLight.color.setRGB(1, hot ? 0.55 : 0.42, hot ? 0.25 : 0.16);
      if (ctx.onBeam) ctx.onBeam(dt, hit);
    } else {
      this.beamCore.visible = this.beamGlow.visible = false;
      this.impact.visible = false;
      this.impactLight.intensity = 0;
    }
  }

  dispose() {
    this.scene.remove(this.beamCore, this.beamGlow, this.impact, this.impactLight);
    this.beamCore.geometry.dispose();
    this.beamCore.material.dispose();
    this.beamGlow.material.dispose();
    this.impact.geometry.dispose();
    this.impact.material.dispose();
    if (this.mount.parent) this.mount.parent.remove(this.mount);
    this.mount.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); if (o.material !== this.lensMat && o.material !== this.stripMat) o.material.dispose(); } });
    this.lensMat.dispose(); this.stripMat.dispose();
  }
}
