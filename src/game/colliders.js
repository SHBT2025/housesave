// Axis-aligned XZ colliders + wall generation from the shared floorplan.
const V = { hw: 18.6, hd: 11.6, cor: 2.1, roomZ: 2.4, t: 0.3 };

export class ColliderSet {
  constructor() { this.boxes = []; }

  add(x0, x1, z0, z1, tag = '', y0 = -Infinity, y1 = Infinity) {
    if (x1 - x0 < 0.02 || z1 - z0 < 0.02) return;
    this.boxes.push({ x0, x1, z0, z1, tag, y0, y1 });
  }

  addBox(cx, cz, w, d, ry = 0, tag = '') {
    const hw = w / 2, hd = d / 2;
    if (!ry) { this.add(cx - hw, cx + hw, cz - hd, cz + hd, tag); return; }
    const c = Math.cos(ry), s = Math.sin(ry);
    // local (lx, lz) -> world (lx*c + lz*s, -lx*s + lz*c) matching three.js rotation.y
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (const [lx, lz] of [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]]) {
      const wx = cx + lx * c + lz * s, wz = cz - lx * s + lz * c;
      x0 = Math.min(x0, wx); x1 = Math.max(x1, wx); z0 = Math.min(z0, wz); z1 = Math.max(z1, wz);
    }
    this.add(x0, x1, z0, z1, tag);
  }

  addProp(cx, cz, ry, bbox, scale = 1, shrink = 0.02) {
    const w = (bbox[3] - bbox[0]) * scale - shrink * 2;
    const d = (bbox[5] - bbox[2]) * scale - shrink * 2;
    const ox = ((bbox[0] + bbox[3]) / 2) * scale, oz = ((bbox[2] + bbox[5]) / 2) * scale;
    const c = Math.cos(ry), s = Math.sin(ry);
    this.addBox(cx + ox * c + oz * s, cz - ox * s + oz * c, w, d, ry);
  }

  /** push a circle (px,pz,r) out of all boxes at height y; returns collision normal of last hit + any hit flag */
  resolveCircle(p, r, y = 0) {
    let hit = false, nx = 0, nz = 0;
    for (let pass = 0; pass < 2; pass++) {
      for (const b of this.boxes) {
        if (y < b.y0 || y > b.y1) continue;
        const cx = Math.max(b.x0, Math.min(p.x, b.x1));
        const cz = Math.max(b.z0, Math.min(p.z, b.z1));
        let dx = p.x - cx, dz = p.z - cz;
        const d2 = dx * dx + dz * dz;
        if (d2 >= r * r) continue;
        hit = true;
        if (d2 > 1e-9) {
          const d = Math.sqrt(d2), push = r - d;
          dx /= d; dz /= d;
          p.x += dx * push; p.z += dz * push; nx += dx; nz += dz;
        } else {
          // centre inside the box: push out along the shallowest side
          const l = p.x - b.x0, rr = b.x1 - p.x, t = p.z - b.z0, bb = b.z1 - p.z;
          const m = Math.min(l, rr, t, bb);
          if (m === l) { p.x = b.x0 - r; nx -= 1; } else if (m === rr) { p.x = b.x1 + r; nx += 1; }
          else if (m === t) { p.z = b.z0 - r; nz -= 1; } else { p.z = b.z1 + r; nz += 1; }
        }
      }
    }
    if (hit) { const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l; }
    return { hit, nx, nz };
  }

  /** thick segment vs boxes: returns earliest t in [0,1] or 1 if clear */
  segmentHit(ax, az, bx, bz, r = 0.06, skipTag = null) {
    const dx = bx - ax, dz = bz - az;
    let best = 1;
    for (const b of this.boxes) {
      if (skipTag && b.tag === skipTag) continue;
      const x0 = b.x0 - r, x1 = b.x1 + r, z0 = b.z0 - r, z1 = b.z1 + r;
      let tmin = 0, tmax = 1;
      if (Math.abs(dx) < 1e-9) { if (ax < x0 || ax > x1) continue; }
      else { let t1 = (x0 - ax) / dx, t2 = (x1 - ax) / dx; if (t1 > t2) [t1, t2] = [t2, t1]; tmin = Math.max(tmin, t1); tmax = Math.min(tmax, t2); }
      if (Math.abs(dz) < 1e-9) { if (az < z0 || az > z1) continue; }
      else { let t1 = (z0 - az) / dz, t2 = (z1 - az) / dz; if (t1 > t2) [t1, t2] = [t2, t1]; tmin = Math.max(tmin, t1); tmax = Math.min(tmax, t2); }
      if (tmax >= tmin && tmin < best) best = Math.max(0, tmin);
    }
    return best;
  }
}

export function buildWalls(floor) {
  const cs = new ColliderSet();
  const { hw, hd, cor, roomZ, t } = V;
  // outer shell
  cs.add(-hw - 1.2, -hw, -hd - 1.2, hd + 1.2, 'wall');
  cs.add(hw, hw + 1.2, -hd - 1.2, hd + 1.2, 'wall');
  cs.add(-hw - 1.2, hw + 1.2, -hd - 1.2, -hd, 'wall');
  const yd = floor.yardDoor;
  if (floor.id === '1F' && yd) {
    const gx = yd.x ?? yd.doorX ?? 0, gw = yd.width ?? yd.doorWidth ?? 2.6;
    const g0 = gx - gw / 2 + 0.04, g1 = gx + gw / 2 - 0.04;
    cs.add(-hw - 1.2, g0, hd, hd + 1.2, 'wall');
    cs.add(g1, hw + 1.2, hd, hd + 1.2, 'wall');
  } else {
    cs.add(-hw - 1.2, hw + 1.2, hd, hd + 1.2, 'wall');
  }

  const north = floor.rooms.filter((r) => r.row === 'north').sort((a, b) => a.x0 - b.x0);
  const south = floor.rooms.filter((r) => r.row === 'south').sort((a, b) => a.x0 - b.x0);

  // corridor walls with door gaps
  const wallWithDoors = (rooms, zc, from, to) => {
    const gaps = rooms.map((r) => [r.door.x - r.door.width / 2 + 0.05, r.door.x + r.door.width / 2 - 0.05]).sort((a, b) => a[0] - b[0]);
    let cur = from;
    for (const [g0, g1] of gaps) {
      cs.add(cur, g0, zc - t / 2, zc + t / 2, 'wall');
      cur = g1;
    }
    cs.add(cur, to, zc - t / 2, zc + t / 2, 'wall');
  };
  wallWithDoors(north, -(cor + roomZ) / 2, -hw, hw);
  wallWithDoors(south, (cor + roomZ) / 2, -hw, hw);

  // partitions between rooms
  for (const row of [north, south]) {
    for (let i = 1; i < row.length; i++) {
      const b = row[i].x0;
      const z0 = row[i].row === 'north' ? -hd : roomZ;
      const z1 = row[i].row === 'north' ? -roomZ : hd;
      cs.add(b - t / 2, b + t / 2, z0, z1, 'wall');
    }
  }
  return cs;
}
