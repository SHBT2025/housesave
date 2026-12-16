import { manifest } from './assets.js';

export const PI = Math.PI, HALF = Math.PI / 2, QTR = Math.PI / 4;

export function dims(key) {
  const b = manifest[key].bbox;
  return { w: b[3] - b[0], h: b[4] - b[1], d: b[5] - b[2], hw: (b[3] - b[0]) / 2, hd: (b[5] - b[2]) / 2, bbox: b };
}

export function newLayout() { return { props: [], guests: [], hides: [], lights: [] }; }

// opts: { y, s, col: false | [[ox,oz,w,d],...], tag }
export function P(L, key, x, z, ry = 0, opts = {}) {
  const p = { key, x, z, ry, y: opts.y ?? 0, s: opts.s ?? 1, col: opts.col, tag: opts.tag ?? '', noShadow: !!opts.noShadow };
  L.props.push(p);
  return p;
}

// guest: mode in walk|chat|dance|cheer|sit|lounge|swim|shower|photo
export function G(L, mode, x, z, ry = 0, extra = {}) {
  const g = Object.assign({ mode, x, z, ry }, extra);
  L.guests.push(g);
  return g;
}

// two guests facing each other
export function chat(L, x1, z1, x2, z2, extra = {}) {
  const yaw1 = Math.atan2(x2 - x1, z2 - z1);
  G(L, 'chat', x1, z1, yaw1, Object.assign({ gesture: extra.gesture ?? 0 }, extra));
  G(L, 'chat', x2, z2, yaw1 + PI, Object.assign({ gesture: extra.gesture2 ?? 1 }, extra));
}

export function hd(L, x, z, note = '') { L.hides.push({ x, z, note }); }

export function lg(L, x, y, z, color, intensity = 16, distance = 10) { L.lights.push({ x, y, z, color, intensity, distance }); }

const NEON = { col: false, y: 0.02 };

export function roomKit(room, L) {
  const north = room.row === 'north';
  const zBack = north ? room.z0 : room.z1;
  const dir = north ? 1 : -1;
  const yawBack = north ? 0 : PI;
  return {
    room, L, north, dir, x0: room.x0, x1: room.x1, z0: room.z0, z1: room.z1, cx: room.cx, cz: room.cz,
    /** against back wall, facing into the room */
    back(key, x, opt = {}) {
      const d = dims(key), s = opt.s ?? 1;
      const z = opt.z ?? (zBack + dir * (d.hd * s + (opt.gap ?? 0.05)));
      return P(L, key, x, z, opt.ry ?? yawBack, opt);
    },
    left(key, z, opt = {}) {
      const d = dims(key), s = opt.s ?? 1;
      const x = opt.x ?? (room.x0 + d.hd * s + (opt.gap ?? 0.05));
      return P(L, key, x, z, opt.ry ?? HALF, opt);
    },
    right(key, z, opt = {}) {
      const d = dims(key), s = opt.s ?? 1;
      const x = opt.x ?? (room.x1 - d.hd * s - (opt.gap ?? 0.05));
      return P(L, key, x, z, opt.ry ?? -HALF, opt);
    },
    neon(key, x, z, ry, opt = {}) { return P(L, key, x, z, ry, Object.assign({ col: false, y: 0.03 }, opt)); },
    P(key, x, z, ry = 0, opt) { return P(L, key, x, z, ry, opt); },
    G(mode, x, z, ry = 0, extra) { return G(L, mode, x, z, ry, extra); },
    chat(x1, z1, x2, z2, extra) { return chat(L, x1, z1, x2, z2, extra); },
    hd(x, z, note) { return hd(L, x, z, note); },
    lg(x, y, z, color, intensity, distance) { return lg(L, x, y, z, color, intensity, distance); },
  };
}

// handy col presets
export const legs4 = (hw, hd, lw = 0.14) => [[-hw, -hd, lw, lw], [hw, -hd, lw, lw], [-hw, hd, lw, lw], [hw, hd, lw, lw]];
export const NOCOL = { col: false };
