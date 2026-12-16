// Walk-in glass elevator at the east end of every corridor.
// The RC car drives into the cabin; the laser turret shoots the ▲ / ▼ buttons on the cabin's inner wall.
// Doors close before travelling and slide open again on arrival, just like a real lift.
import * as THREE from 'three';
import { signPanel } from './fx.js';

export const ELEV = {
  frontX: 17.24, doorX: 17.43, clearHalf: 0.72, doorTop: 2.26,
  cabinX0: 17.43, cabinX1: 18.44,
  intX: 17.90, intZ: -0.70, intUpY: 0.665, intDnY: 0.50, intR: 0.044, intHitR: 0.075,
};

/** true when the car centre is inside the elevator cabin (drivable area x 17.43..18.44, z -0.70..0.70) */
export function insideCabin(x, z) {
  return x > ELEV.doorX + 0.06 && x < ELEV.cabinX1 - 0.02 && Math.abs(z) < 0.66;
}

export function addElevatorColliders(cs) {
  cs.add(17.22, 18.9, -1.54, -0.70, 'elev');
  cs.add(17.22, 18.9, 0.70, 1.54, 'elev');
  cs.add(18.44, 18.9, -0.72, 0.72, 'elev');
}

const smooth = (t) => t * t * (3 - 2 * t);

export class ElevatorUnit {
  constructor(parent, opts = {}) {
    this.parent = parent;
    this.floorIndex = opts.floorIndex | 0;
    this.onRequest = opts.onRequest || null;
    this.padX = opts.padX ?? 16.6;
    this.padZ = opts.padZ ?? 0;
    this.lampColor = opts.theme?.lamp || '#4fe3d7';
    this.open = opts.closed ? 0 : 1;
    this.openT = this.open;
    this.travelDir = 0;
    this.blinkT = 0;
    this.hot = false;
    this.padFlash = 0;
    this.group = new THREE.Group();
    this.group.name = 'elevator';
    parent.add(this.group);

    const M = (m) => { m.userData.own = true; return m; };
    this.mats = {
      bronze: M(new THREE.MeshStandardMaterial({ color: 0x2a2019, roughness: 0.42, metalness: 0.62 })),
      gold: M(new THREE.MeshStandardMaterial({ color: 0xc9a24b, roughness: 0.28, metalness: 0.9 })),
      door: M(new THREE.MeshStandardMaterial({ color: 0x9a8262, roughness: 0.32, metalness: 0.82 })),
      cabin: M(new THREE.MeshStandardMaterial({ color: 0x4d3c2b, roughness: 0.55, metalness: 0.3 })),
      cfloor: M(new THREE.MeshStandardMaterial({ color: 0xd6c3a0, roughness: 0.35, metalness: 0.12 })),
      mirror: M(new THREE.MeshStandardMaterial({ color: 0xa9c8d4, roughness: 0.06, metalness: 1.0 })),
      lamp: M(new THREE.MeshBasicMaterial({ color: 0xffe4b4 })),
      dark: M(new THREE.MeshBasicMaterial({ color: 0x120d09 })),
    };
    const g = this.group;
    const box = (mat, w, h, d, x, y, z) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
      m.position.set(x, y, z);
      g.add(m);
      return m;
    };

    // --- portico surround ---
    box(this.mats.bronze, 0.98, 2.54, 0.78, 17.73, 1.27, -1.13);
    box(this.mats.bronze, 0.98, 2.54, 0.78, 17.73, 1.27, 1.13);
    box(this.mats.bronze, 0.98, 0.38, 3.04, 17.73, 2.71, 0);
    box(this.mats.bronze, 0.22, 0.24, 1.48, 17.36, 2.38, 0);          // lintel above door
    // gold trims
    for (const z of [-1.5, -0.76, 0.76, 1.5]) box(this.mats.gold, 0.04, 2.54, 0.045, 17.228, 1.27, z);
    box(this.mats.gold, 0.04, 0.05, 2.92, 17.228, 2.54, 0);
    box(this.mats.gold, 0.045, 0.05, 3.0, 17.228, 2.9, 0);
    for (const z of [-0.735, 0.735]) box(this.mats.gold, 0.06, ELEV.doorTop, 0.045, 17.34, ELEV.doorTop / 2, z);
    box(this.mats.gold, 0.1, 0.03, 1.52, 17.33, 0.015, 0);            // threshold strip

    // --- cabin interior (behind the doors) ---
    box(this.mats.cabin, 0.06, 2.42, 1.5, 18.57, 1.21, 0);            // back wall
    box(this.mats.cabin, 1.14, 2.42, 0.05, 17.98, 1.21, -0.735);      // inner side walls
    box(this.mats.cabin, 1.14, 2.42, 0.05, 17.98, 1.21, 0.735);
    box(this.mats.cabin, 1.14, 0.05, 1.5, 17.98, 2.32, 0);            // ceiling
    box(this.mats.dark, 1.16, 0.04, 1.46, 17.98, 0.06, 0);            // sub-floor gap hider
    const cf = box(this.mats.cfloor, 1.2, 0.022, 1.46, 17.96, 0.014, 0);
    cf.receiveShadow = false;
    box(this.mats.lamp, 0.62, 0.025, 0.82, 17.98, 2.292, 0);           // ceiling light panel
    const mir = new THREE.Mesh(new THREE.PlaneGeometry(1.04, 1.42), this.mats.mirror);
    mir.position.set(18.535, 1.32, 0);
    mir.rotation.y = -Math.PI / 2;
    g.add(mir);
    box(this.mats.gold, 0.03, 1.52, 1.14, 18.545, 1.32, 0);            // mirror gold frame (behind glass edge)
    this.cabinLight = new THREE.PointLight(0xffd9a8, 4.2, 3.2, 1.8);
    this.cabinLight.position.set(17.96, 1.8, 0);
    g.add(this.cabinLight);

    // --- sliding doors ---
    this.doors = [];
    for (const s of [-1, 1]) {
      const d = new THREE.Group();
      const panel = new THREE.Mesh(new THREE.BoxGeometry(0.045, ELEV.doorTop, 0.69), this.mats.door);
      d.add(panel);
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.052, ELEV.doorTop - 0.1, 0.028), this.mats.gold);
      strip.position.set(0, 0, -s * 0.2);
      d.add(strip);
      d.position.set(ELEV.doorX, ELEV.doorTop / 2 + 0.015, s * 0.3475);
      d.userData.side = s;
      g.add(d);
      this.doors.push(d);
    }

    // --- floor indicator board (outside, above the door) ---
    this.indCv = document.createElement('canvas');
    this.indCv.width = 288; this.indCv.height = 96;
    this.indTex = new THREE.CanvasTexture(this.indCv);
    this.indTex.colorSpace = THREE.SRGBColorSpace;
    this.indMat = new THREE.MeshBasicMaterial({ map: this.indTex, transparent: true });
    const ind = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.287), this.indMat);
    ind.position.set(17.226, 2.71, 0);
    ind.rotation.y = -Math.PI / 2;
    g.add(ind);
    this._drawIndicator();

    // name plate above the lintel
    const plate = signPanel('别 墅 电 梯', { pw: 1.16, ph: 0.19, tw: 512, th: 84, size: 50, bg: 'rgba(18,12,8,0.95)', fg: '#ffe2a8', border: '#c9a24b', bw: 4, radius: 14 });
    plate.position.set(17.222, 2.395, 0);
    plate.rotation.y = -Math.PI / 2;
    g.add(plate);

    // --- interior control panel (on the north inner wall, right beside the door) ---
    // backplate + gold frame
    box(this.mats.dark, 0.30, 0.50, 0.02, ELEV.intX, 0.585, -0.699);
    box(this.mats.gold, 0.34, 0.024, 0.03, ELEV.intX, 0.849, -0.694);
    box(this.mats.gold, 0.34, 0.024, 0.03, ELEV.intX, 0.321, -0.694);
    box(this.mats.gold, 0.024, 0.552, 0.03, ELEV.intX - 0.158, 0.585, -0.694);
    box(this.mats.gold, 0.024, 0.552, 0.03, ELEV.intX + 0.158, 0.585, -0.694);
    // interior floor indicator (shares the outside display texture)
    box(this.mats.gold, 0.46, 0.176, 0.014, ELEV.intX, 1.17, -0.704);
    const indIn = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.14), this.indMat);
    indIn.position.set(ELEV.intX, 1.17, -0.696);
    g.add(indIn);

    this.buttons = [];
    const arrowGeo = new THREE.CylinderGeometry(0.022, 0.022, 0.008, 3);
    arrowGeo.rotateX(Math.PI / 2);
    const mkBtn = (dir, y, baseColor, emissive) => {
      const mat = M(new THREE.MeshStandardMaterial({ color: baseColor, emissive, emissiveIntensity: 1.15, roughness: 0.3, metalness: 0.1 }));
      const capGeo = new THREE.CylinderGeometry(ELEV.intR, ELEV.intR + 0.005, 0.022, 20);
      capGeo.rotateX(Math.PI / 2);
      const cap = new THREE.Mesh(capGeo, mat);
      cap.position.set(ELEV.intX, y, ELEV.intZ + 0.012);
      g.add(cap);
      const arrowMat = M(new THREE.MeshBasicMaterial({ color: 0xfff6e2 }));
      const arrow = new THREE.Mesh(arrowGeo, arrowMat);
      arrow.position.set(ELEV.intX, y, ELEV.intZ + 0.0245);
      arrow.rotation.z = dir > 0 ? Math.PI : 0;
      g.add(arrow);
      this.buttons.push({ dir, pos: new THREE.Vector3(ELEV.intX, y, ELEV.intZ + 0.05), r: ELEV.intHitR, mat, cap, arrow, baseEm: 1.15, pulse: 0, color: emissive });
    };
    mkBtn(1, ELEV.intUpY, 0x123038, 0x35e0d0);
    mkBtn(-1, ELEV.intDnY, 0x38230f, 0xffa040);

    // --- glowing pad on the floor in front of the doors (where to find the lift) ---
    const pc = new THREE.Color(this.lampColor);
    this.padMat = M(new THREE.MeshBasicMaterial({ color: pc, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false }));
    this.padMat2 = M(new THREE.MeshBasicMaterial({ color: pc, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }));
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.62, 0.69, 48), this.padMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(this.padX, 0.014, this.padZ);
    ring.renderOrder = 2;
    g.add(ring);
    this.padRing = ring;
    const ring2 = new THREE.Mesh(new THREE.RingGeometry(0.44, 0.47, 40), this.padMat2);
    ring2.rotation.x = -Math.PI / 2;
    ring2.position.set(this.padX, 0.013, this.padZ);
    ring2.renderOrder = 2;
    g.add(ring2);
    this.padRing2 = ring2;
    // chevrons pointing into the elevator (+X)
    const chMat = M(new THREE.MeshBasicMaterial({ color: pc, transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false }));
    this.padMat3 = chMat;
    for (let i = 0; i < 3; i++) {
      const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.007, 3), chMat);
      ch.scale.set(1.1, 1, 0.6);
      ch.position.set(this.padX + 0.1 + i * 0.16, 0.015, this.padZ);
      ch.renderOrder = 2;
      g.add(ch);
    }
    this.padDisc = new THREE.Mesh(new THREE.CircleGeometry(0.11, 20), this.padMat2);
    this.padDisc.rotation.x = -Math.PI / 2;
    this.padDisc.position.set(this.padX, 0.012, this.padZ);
    g.add(this.padDisc);
  }

  _drawIndicator(blinkOn = true) {
    const g = this.indCv.getContext('2d');
    const W = 288, H = 96;
    g.clearRect(0, 0, W, H);
    g.fillStyle = '#120c08';
    g.beginPath();
    g.roundRect(2, 2, W - 4, H - 4, 16);
    g.fill();
    g.lineWidth = 4;
    g.strokeStyle = '#c9a24b';
    g.stroke();
    const short = ['B1', '1F', '2F', '3F', '4F'][this.floorIndex] || '';
    g.fillStyle = '#ffe4b0';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.font = '800 58px "Microsoft YaHei","PingFang SC",sans-serif';
    g.fillText(short, 108, H / 2 + 3);
    const canUp = this.floorIndex < 4, canDn = this.floorIndex > 0;
    g.font = '700 32px "Microsoft YaHei",sans-serif';
    const upActive = this.travelDir === 1, dnActive = this.travelDir === -1;
    const col = (ok, act) => (!ok ? '#4a3d2a' : act ? (blinkOn ? '#8bfff0' : '#2a6f68') : '#ffcf6a');
    g.fillStyle = col(canUp, upActive);
    g.fillText('▲', 232, 30 + (upActive && blinkOn ? -2 : 0));
    g.fillStyle = col(canDn, dnActive);
    g.fillText('▼', 232, 68 + (dnActive && blinkOn ? 2 : 0));
    this.indTex.needsUpdate = true;
  }

  setHot(v) {
    if (this.hot !== v) { this.hot = v; }
  }

  openDoors() { this.openT = 1; }
  beginClose() { this.openT = 0; }
  setClosedInstant() { this.open = 0; this.openT = 0; }
  setTravel(dir) { this.travelDir = dir; this._drawIndicator(); }

  press(dir) {
    const status = this.onRequest ? this.onRequest(dir) : 'away';
    this.ping(dir, status);
    for (const b of this.buttons) b.pulse = 0.45;
    return status;
  }

  ping(dir, status) {
    const b = this.buttons.find((x) => x.dir === dir);
    if (!b) return;
    b.pulse = 0.6;
    if (status === 'ok') {
      this.openT = 0;
      this.travelDir = dir;
      this._drawIndicator();
    } else if (status === 'away') {
      this.padFlash = 1.0;
    }
  }

  update(dt, time) {
    // doors slide
    if (Math.abs(this.openT - this.open) > 1e-4) {
      this.open += (this.openT - this.open) * Math.min(1, dt * 6.5);
      if (Math.abs(this.openT - this.open) < 0.002) this.open = this.openT;
    }
    const s = smooth(Math.min(1, Math.max(0, this.open)));
    for (const d of this.doors) d.position.z = d.userData.side * (0.3475 + s * 0.72);

    // pad pulse
    const pul = 0.5 + 0.5 * Math.sin(time * 2.6);
    this.padMat.opacity = 0.55 + 0.35 * pul + this.padFlash * 0.5;
    this.padMat2.opacity = 0.32 + 0.3 * pul;
    this.padMat3.opacity = 0.45 + 0.4 * pul;
    const sc = 1 + 0.03 * pul;
    this.padRing.scale.set(sc, sc, 1);
    if (this.padFlash > 0) this.padFlash = Math.max(0, this.padFlash - dt * 0.9);

    // buttons
    for (const b of this.buttons) {
      if (b.pulse > 0) {
        b.pulse = Math.max(0, b.pulse - dt);
        const k = b.pulse / 0.6;
        b.mat.emissiveIntensity = b.baseEm + 2.6 * k;
        b.cap.position.z = ELEV.intZ + 0.012 - 0.008 * k;
      } else {
        b.mat.emissiveIntensity = b.baseEm + 0.15 * pul;
        b.cap.position.z = ELEV.intZ + 0.012;
      }
    }

    // indicator blink while travelling
    if (this.travelDir) {
      this.blinkT += dt;
      if (this.blinkT > 0.28) {
        this.blinkT = 0;
        this._blink = !this._blink;
        this._drawIndicator(this._blink);
      }
    }
  }

  dispose() {
    this.parent.remove(this.group);
    this.group.traverse((o) => {
      if (o.isMesh) {
        o.geometry.dispose();
        if (o.material.userData && o.material.userData.own) o.material.dispose();
      }
    });
    this.indTex.dispose();
    this.indMat.dispose();
  }
}
