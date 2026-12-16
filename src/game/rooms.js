// Room builder registry (35 rooms across 5 floors) + shared corridor layout.
import { P, G, chat, hd, lg, PI, HALF } from './layout_dsl.js';
import { LAYOUTS_A as A } from './layouts_a.js';
import { LAYOUTS_B as B } from './layouts_b.js';
import { LAYOUTS_C as C } from './layouts_c.js';

// Id-specific builders first (rooms that share a template with others but have custom layouts).
const BY_ID = {
  pool_terrace: A.pool,
  spa: A.spa,
  bar: A.bar,
  glam_bar: B.bar,
  suite_a: B.suite_a,
  suite_b: B.suite_b,
  sky_pool: C.pool,
  spa_sky: C.spa,
};

const BY_TPL = {
  garage: A.garage, cinema: A.cinema, cellar: A.cellar, gym: A.gym, arcade: A.arcade, dessert: A.dessert,
  lobby: A.lobby, living: A.living, kitchen: A.kitchen, dining: A.dining, sunroom: A.sunroom,
  bedroom_master: B.master, bathroom: B.bathroom, study: B.study, closet: B.closet, salon: B.salon,
  club: B.club, ktv: B.ktv, vip_lounge: B.vip_lounge, billiard: B.billiard, photo_studio: B.photo_studio, afterparty: B.afterparty,
  sky_bar: C.sky_bar, garden: C.garden, glasshouse: C.glasshouse, tea_lounge: C.tea_lounge, deck: C.deck,
};

export function roomBuilder(room) {
  return BY_ID[room.id] || BY_TPL[room.template] || null;
}

export function layoutRoom(k) {
  const fn = roomBuilder(k.room);
  if (!fn) throw new Error('No layout builder for room ' + k.room.id + ' (' + k.room.template + ')');
  fn(k);
}

// Per-floor corridor decoration (colors + wall neon signs).
const CORR = {
  B1: { light: '#ffb46a', neon: [[-8.9, 'neon_b1', 'N'], [8.4, 'neon_live', 'S']] },
  '1F': { light: '#ffe2b4', neon: [[0.0, 'neon_live', 'N'], [-8.6, 'neon_vibes', 'S']] },
  '2F': { light: '#ffd9a6', neon: [[-9.2, 'neon_love', 'N'], [8.3, 'neon_glow', 'S']] },
  '3F': { light: '#ff8fc4', neon: [[-8.6, 'neon_party', 'N'], [8.5, 'neon_vibes', 'N']] },
  '4F': { light: '#ffc18a', neon: [[-9.0, 'neon_sunset', 'N'], [8.8, 'neon_glow', 'S']] },
};

export function corridorLayout(floor, room, L) {
  const zN = room.z0, zS = room.z1;
  const cfg = CORR[floor.id] || CORR['1F'];

  // greenery at the elevator end (the west end is taken by the staircase)
  P(L, 'monstera_pot', 15.55, zN + 0.43, 0, {});
  P(L, 'monstera_pot', 14.6, zS - 0.43, 0, {});

  // console tables + orchids along the walls (between the door gaps)
  for (const x of [-9.4, -3.2, 3.0, 8.9]) {
    P(L, 'side_table', x, zS - 0.36, PI);
    P(L, 'orchid_pot', x, zS - 0.36, 0, { y: 0.644, col: false, s: 0.85 });
  }
  for (const x of [-8.6, 0.0, 8.2]) {
    P(L, 'side_table', x, zN + 0.36, 0);
    P(L, 'orchid_pot', x, zN + 0.36, 0, { y: 0.644, col: false, s: 0.85 });
  }

  // wall-mounted neon signs facing into the corridor
  for (const [x, key, side] of cfg.neon) {
    if (side === 'N') P(L, key, x, zN + 0.1, 0, { y: 1.42, col: false });
    else P(L, key, x, zS - 0.1, PI, { y: 1.42, col: false });
  }

  // two roaming guests + one chatting pair
  G(L, 'walk', -11.9, 0.55, 0, { path: [[-11.9, 0.55], [1.6, 0.55]], speed: 0.74 });
  G(L, 'walk', 2.4, -0.55, 0, { path: [[2.4, -0.55], [15.2, -0.55]], speed: 0.82 });
  chat(L, -7.3, 1.12, -6.82, 1.5);

  hd(L, -18.2, -1.55, '走廊左端北侧');
  hd(L, -18.2, 1.5, '走廊左端南侧');
  hd(L, 15.9, 1.5, '电梯旁角落');
  hd(L, -2.1, 1.6, '南侧墙边');
  hd(L, 6.5, -1.62, '北侧墙边');

  lg(L, -8.5, 2.5, 0, cfg.light, 14, 10);
  lg(L, 8.5, 2.5, 0, cfg.light, 14, 10);
}
