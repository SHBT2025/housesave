// Room layouts for 4F (空中花园层, sunset theme).
import { P, G, chat, hd, lg, PI, HALF } from './layout_dsl.js';

function skyBar(k) {
  const { L } = k, cx = k.cx;
  k.back('bar_backshelf', cx - 2.1); k.back('bar_backshelf', cx + 2.1);
  k.back('fridge', cx - 3.95); k.back('fridge', cx + 3.95);
  P(L, 'neon_bar', cx, -11.44, 0, { y: 1.95, col: false });
  k.P('bar_counter', cx, -9.85, 0);
  P(L, 'champagne_tower', cx - 0.8, -9.85, 0, { y: 1.45, col: false, s: 0.62 });
  P(L, 'ice_bucket', cx, -9.8, 0, { y: 1.45, col: false });
  P(L, 'fruit_bowl', cx + 0.85, -9.9, 0, { y: 1.45, col: false, s: 0.8 });
  for (const x of [cx - 1.2, cx - 0.4, cx + 0.4, cx + 1.2]) k.P('bar_stool', x, -8.7, PI);
  k.left('sofa_navy', -5.0);
  k.P('coffee_table', -16.85, -5.0, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'ice_bucket', -16.85, -5.0, 0, { y: 0.42, col: false, s: 0.85 });
  k.P('armchair_mod', -16.85, -6.45, 0);
  k.right('sofa_coral', -5.0);
  k.P('coffee_table', -11.3, -5.0, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'fruit_bowl', -11.3, -5.0, 0, { y: 0.42, col: false, s: 0.78 });
  k.P('armchair_mod', -11.3, -6.45, 0);
  k.right('palm_pot', -8.6);
  k.G('sit', cx - 1.2, -8.72, PI, { seat: 0.8 }); k.G('sit', cx + 0.4, -8.72, PI, { seat: 0.8 });
  k.G('photo', cx + 0.62, -10.68, 0, { style: 1 });
  k.G('sit', -18.02, -5.1, HALF, { seat: 0.46 });
  k.G('sit', -16.85, -6.38, 0, { seat: 0.46 });
  k.G('sit', -10.08, -5.1, -HALF, { seat: 0.46 });
  k.chat(-14.5, -5.9, -13.85, -5.5);
  k.G('photo', -16.75, -3.25, 0.4, { style: 2 });
  k.G('walk', -15.9, -7.8, 0, { path: [[-15.9, -7.8], [-15.9, -3.6], [-12.2, -3.6], [-12.2, -7.8]], speed: 0.78 });
  hd(L, -18.25, -10.35, '左冰箱旁'); hd(L, cx - 0.6, -10.95, '吧台后面'); hd(L, -16.26, -2.95, '门左角落'); hd(L, -10.3, -3.0, '门右角落'); hd(L, -15.4, -4.1, '中央空地');
  lg(L, cx, 2.7, -7.2, '#ffb670', 24, 12);
  lg(L, cx, 2.2, -10.4, '#ff7a59', 12, 7);
}

function garden(k) {
  const { L } = k, cx = k.cx;
  k.back('greenhouse_bench', cx - 2.9); k.back('greenhouse_bench', cx); k.back('greenhouse_bench', cx + 2.9);
  for (const x of [cx - 2.9, cx, cx + 2.9]) P(L, 'orchid_pot', x, -11.2, 0, { y: 1.14, col: false, s: 1.0 });
  k.P('sculpture_gold', cx, -7.9, 0);
  k.P('flower_planter', cx - 2.6, -7.9, HALF); k.P('flower_planter', cx + 2.6, -7.9, HALF);
  k.left('palm_pot', -8.6); k.left('monstera_pot', -5.6);
  k.right('palm_pot', -8.6); k.right('monstera_pot', -5.6);
  k.P('dining_table', cx, -4.9, 0, { col: [[-1.38, -0.52, 0.14, 0.14], [1.38, -0.52, 0.14, 0.14], [-1.38, 0.52, 0.14, 0.14], [1.38, 0.52, 0.14, 0.14]] });
  k.P('dining_chair', cx - 0.9, -6.02, 0); k.P('dining_chair', cx + 0.9, -6.02, 0);
  k.P('dining_chair', cx - 0.9, -3.78, PI); k.P('dining_chair', cx + 0.9, -3.78, PI);
  P(L, 'fruit_bowl', cx - 0.35, -4.9, 0, { y: 1.15, col: false, s: 0.8 });
  P(L, 'ice_bucket', cx + 0.4, -4.85, 0, { y: 1.15, col: false, s: 0.8 });
  P(L, 'champagne_tower', cx + 0.05, -4.95, 0, { y: 1.15, col: false, s: 0.5 });
  k.P('flower_planter', -8.15, -3.15, HALF); k.P('flower_planter', -1.2, -3.15, HALF);
  k.G('sit', cx - 0.9, -5.98, 0, { seat: 0.48 }); k.G('sit', cx + 0.9, -5.98, 0, { seat: 0.48 });
  k.G('sit', cx - 0.9, -3.74, PI, { seat: 0.48 }); k.G('sit', cx + 0.9, -3.74, PI, { seat: 0.48 });
  k.G('photo', -7.0, -6.4, 0.35, { style: 0 }); k.G('photo', -2.4, -6.4, -0.4, { style: 1 });
  k.chat(-5.4, -7.0, -4.8, -7.3);
  k.G('walk', -7.2, -3.1, 0, { path: [[-7.2, -3.1], [-2.0, -3.1]], speed: 0.7 });
  hd(L, -8.95, -11.0, '花架左后角'); hd(L, -0.42, -11.0, '花架右后角'); hd(L, -5.9, -7.9, '雕像左侧'); hd(L, -3.0, -7.9, '雕像右侧'); hd(L, cx, -4.9, '长桌下面');
  lg(L, cx, 2.8, -7.4, '#ffc27a', 24, 13);
}

function glasshouse(k) {
  const { L } = k, cx = k.cx;
  k.back('greenhouse_bench', 2.3); k.back('greenhouse_bench', 7.1);
  P(L, 'orchid_pot', 2.3, -11.2, 0, { y: 1.14, col: false, s: 1.0 });
  P(L, 'orchid_pot', 7.1, -11.2, 0, { y: 1.14, col: false, s: 1.0 });
  k.P('dining_table', cx, -7.0, 0, { col: [[-1.38, -0.52, 0.14, 0.14], [1.38, -0.52, 0.14, 0.14], [-1.38, 0.52, 0.14, 0.14], [1.38, 0.52, 0.14, 0.14]] });
  k.P('dining_chair', cx - 0.8, -5.85, PI); k.P('dining_chair', cx + 0.8, -5.85, PI);
  k.P('dining_chair', cx - 0.8, -8.15, 0); k.P('dining_chair', cx + 0.8, -8.15, 0);
  P(L, 'cake_stand', cx - 0.5, -7.0, 0, { y: 1.15, col: false, s: 0.75 });
  P(L, 'fruit_bowl', cx + 0.3, -7.0, 0, { y: 1.15, col: false, s: 0.8 });
  P(L, 'ice_bucket', cx + 0.72, -6.9, 0, { y: 1.15, col: false, s: 0.75 });
  k.P('rug_round', cx, -7.0, 0, { col: false, s: 1.6 });
  k.left('flower_planter', -8.8); k.left('palm_pot', -5.6); k.left('monstera_pot', -4.0);
  k.right('flower_planter', -8.8); k.right('palm_pot', -5.6); k.right('monstera_pot', -4.0);
  k.P('palm_pot', 2.2, -10.15, 0, {}); k.P('palm_pot', 7.2, -10.15, 0, {});
  k.P('monstera_pot', 1.0, -3.15, 0, {}); k.P('monstera_pot', 8.4, -3.15, 0, {});
  k.P('side_table', 2.6, -3.1, 0, {}); k.P('side_table', 6.8, -3.1, 0, {});
  P(L, 'orchid_pot', 2.6, -3.1, 0, { y: 0.644, col: false, s: 0.85 });
  P(L, 'orchid_pot', 6.8, -3.1, 0, { y: 0.644, col: false, s: 0.85 });
  k.G('sit', cx + 0.8, -5.88, PI, { seat: 0.48 }); k.G('sit', cx - 0.8, -8.12, 0, { seat: 0.48 }); k.G('sit', cx + 0.8, -8.12, 0, { seat: 0.48 });
  k.G('photo', 2.7, -4.3, 0.5, { style: 0 });
  k.chat(6.9, -4.4, 7.35, -4.9);
  k.G('walk', 2.75, -5.2, 0, { path: [[2.75, -5.2], [6.7, -5.2], [6.7, -8.9], [2.75, -8.9]], speed: 0.72 });
  hd(L, 0.55, -10.9, '左后角落'); hd(L, 8.85, -10.9, '右后角落'); hd(L, cx, -7.0, '餐桌下面'); hd(L, 1.6, -6.6, '左侧花架旁'); hd(L, 7.9, -7.0, '右侧花架旁');
  lg(L, cx, 2.8, -7.2, '#ffe0b0', 24, 13);
}

function teaLounge(k) {
  const { L } = k, cx = k.cx;
  k.back('sofa_mod', cx);
  k.back('side_table', cx - 1.85); k.back('side_table', cx + 1.85);
  P(L, 'orchid_pot', cx - 1.85, -11.29 + 0.0, 0, { y: 0.644, col: false, s: 0.9 });
  P(L, 'orchid_pot', cx + 1.85, -11.29 + 0.0, 0, { y: 0.644, col: false, s: 0.9 });
  k.P('coffee_table', cx, -9.5, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'champagne_tower', cx - 0.2, -9.5, 0, { y: 0.42, col: false, s: 0.5 });
  P(L, 'fruit_bowl', cx + 0.32, -9.45, 0, { y: 0.42, col: false, s: 0.75 });
  k.P('rug_rect', cx, -9.4, 0, { col: false, s: 1.35 });
  k.P('armchair_mod', cx - 2.9, -9.4, HALF); k.P('armchair_coral', cx + 2.9, -9.4, -HALF);
  k.P('dining_table', cx, -6.2, 0, { col: [[-1.38, -0.52, 0.14, 0.14], [1.38, -0.52, 0.14, 0.14], [-1.38, 0.52, 0.14, 0.14], [1.38, 0.52, 0.14, 0.14]] });
  k.P('dining_chair', cx - 0.9, -5.05, PI); k.P('dining_chair', cx + 0.9, -5.05, PI);
  k.P('dining_chair', cx - 0.9, -7.35, 0); k.P('dining_chair', cx + 0.9, -7.35, 0);
  P(L, 'cake_stand', cx - 0.45, -6.2, 0, { y: 1.15, col: false, s: 0.8 });
  P(L, 'fruit_bowl', cx + 0.4, -6.2, 0, { y: 1.15, col: false, s: 0.8 });
  k.left('bookcase', -7.6); k.left('palm_pot', -4.2); k.left('monstera_pot', -10.4);
  k.right('bookcase', -7.6); k.right('palm_pot', -4.2); k.right('monstera_pot', -10.4);
  k.P('side_table', cx - 2.1, -2.71, PI); k.P('side_table', cx + 2.1, -2.71, PI);
  P(L, 'orchid_pot', cx - 2.1, -2.71, 0, { y: 0.644, col: false, s: 0.85 });
  P(L, 'orchid_pot', cx + 2.1, -2.71, 0, { y: 0.644, col: false, s: 0.85 });
  k.G('sit', cx - 0.6, -11.05, 0, { seat: 0.46 }); k.G('sit', cx + 0.6, -11.05, 0, { seat: 0.46 });
  k.G('sit', cx - 2.86, -9.4, HALF, { seat: 0.46 });
  k.G('sit', cx - 0.9, -5.08, PI, { seat: 0.48 }); k.G('sit', cx + 0.9, -5.08, PI, { seat: 0.48 });
  k.G('sit', cx - 0.9, -7.32, 0, { seat: 0.48 });
  k.chat(16.2, -7.3, 16.65, -7.85);
  k.G('walk', 10.36, -4.3, 0, { path: [[10.36, -4.3], [17.21, -4.3], [17.21, -8.3], [10.36, -8.3]], speed: 0.72 });
  hd(L, 17.4, -10.9, '沙发右后角'); hd(L, 10.7, -10.9, '沙发左后角'); hd(L, cx, -6.2, '茶桌下面'); hd(L, cx, -10.15, '茶几与沙发之间'); hd(L, 17.45, -3.0, '门右角落');
  lg(L, cx, 2.6, -7.0, '#ffdca8', 20, 12);
}

function sunsetDeck(k) {
  const { L } = k, cx = k.cx;
  k.back('telescope', -15.2);
  k.back('palm_pot', -17.6); k.back('palm_pot', -7.35);
  k.back('greenhouse_bench', -11.0); k.back('greenhouse_bench', -8.6);
  k.P('neon_sunset', -13.3, 11.15, PI, { col: false, y: 0.02 });
  k.P('sun_lounger', -16.4, 8.3, HALF); k.P('sun_lounger', -14.3, 8.3, HALF);
  k.P('sun_lounger', -12.2, 8.3, HALF); k.P('sun_lounger', -10.1, 8.3, HALF);
  k.P('beach_umbrella', -15.35, 8.3, 0, { col: [[0, 0, 0.22, 0.22]] });
  k.P('beach_umbrella', -11.15, 8.3, 0, { col: [[0, 0, 0.22, 0.22]] });
  k.P('dining_table', -9.3, 5.2, 0, { col: [[-1.38, -0.52, 0.14, 0.14], [1.38, -0.52, 0.14, 0.14], [-1.38, 0.52, 0.14, 0.14], [1.38, 0.52, 0.14, 0.14]] });
  k.P('dining_chair', -10.2, 6.35, PI); k.P('dining_chair', -8.4, 6.35, PI);
  k.P('dining_chair', -10.2, 4.05, 0); k.P('dining_chair', -8.4, 4.05, 0);
  P(L, 'champagne_tower', -9.5, 5.2, 0, { y: 1.15, col: false, s: 0.55 });
  P(L, 'fruit_bowl', -9.0, 5.15, 0, { y: 1.15, col: false, s: 0.8 });
  k.P('cabana', -16.9, 4.9, HALF);
  k.P('flower_planter', -7.3, 3.1, HALF);
  k.P('monstera_pot', -7.25, 4.3, 0, {});
  k.P('palm_pot', -6.9, 6.2, 0, {});
  k.G('lounge', -16.4, 8.25, HALF, { seat: 0.42, recline: 0.35 });
  k.G('lounge', -14.3, 8.25, HALF, { seat: 0.42, recline: 0.35 });
  k.G('lounge', -12.2, 8.25, HALF, { seat: 0.42, recline: 0.3 });
  k.G('sit', -17.2, 5.0, HALF, { seat: 0.42 });
  k.G('lounge', -16.1, 4.3, HALF + 0.4, { seat: 0.42, recline: 0.3 });
  k.G('sit', -10.2, 6.38, PI, { seat: 0.48 }); k.G('sit', -8.4, 6.38, PI, { seat: 0.48 }); k.G('sit', -10.2, 4.08, 0, { seat: 0.48 });
  k.G('photo', -14.2, 10.25, PI + 0.3, { style: 0 }); k.G('photo', -11.8, 10.3, PI - 0.2, { style: 1 });
  k.chat(-13.7, 9.95, -13.15, 10.25);
  k.G('walk', -11.3, 3.35, 0, { path: [[-11.3, 3.35], [-11.3, 6.95], [-7.55, 6.95], [-7.55, 3.35]], speed: 0.78 });
  hd(L, -18.25, 10.9, '望远镜左后角'); hd(L, -6.72, 10.9, '右后角落'); hd(L, -13.3, 11.15, '落日灯牌前'); hd(L, -15.5, 9.95, '躺椅与花架之间'); hd(L, -9.3, 5.2, '长桌下面'); hd(L, -17.7, 7.6, '凉亭后');
  lg(L, cx, 2.8, 7.2, '#ff9a5a', 30, 15);
  lg(L, cx, 3.0, 10.6, '#ff6f6f', 16, 9);
}

function skyPool(k) {
  const { L } = k, cx = k.cx, pool = k.room.pool;
  const wy = pool.waterY;
  k.P('cabana', 4.78, 7.7, -HALF);
  k.P('sun_lounger', -4.05, 6.6, HALF); k.P('sun_lounger', -4.05, 8.9, HALF);
  k.P('outdoor_shower', -5.5, 3.5, HALF);
  k.P('towel_stack', -5.75, 5.3, 0, {}); k.P('towel_stack', -5.75, 5.95, 0, {});
  k.P('beach_umbrella', 2.7, 3.2, 0, { col: [[0, 0, 0.22, 0.22]] });
  k.P('flower_planter', -2.0, 11.3, 0); k.P('flower_planter', 0.0, 11.3, 0); k.P('flower_planter', 2.0, 11.3, 0);
  k.P('palm_pot', -5.6, 10.9, 0, {}); k.P('palm_pot', 5.6, 10.9, 0, {});
  P(L, 'pool_float_ring', -0.8, 6.3, 0.4, { y: wy, col: false });
  P(L, 'pool_float_flamingo', 1.4, 8.2, -0.5, { y: wy, col: false });
  P(L, 'pool_float_ring', 2.2, 5.8, 1.1, { y: wy, col: false });
  P(L, 'pool_float_ring', -2.0, 8.6, 0.9, { y: wy, col: false });
  k.G('swim', -1.6, 7.2, 0.4, { f: 0.8 }); k.G('swim', 1.2, 6.5, -0.5, { f: 1.1 }); k.G('swim', 0.3, 8.7, 0.1, { f: 0.95 });
  k.G('lounge', -4.05, 6.55, HALF, { seat: 0.42, recline: 0.35 });
  k.G('lounge', -4.05, 8.85, HALF, { seat: 0.42, recline: 0.35 });
  k.G('lounge', 4.9, 7.95, PI, { seat: 0.42, recline: 0.3 });
  k.G('sit', 4.82, 6.55, -HALF, { seat: 0.42 });
  k.G('shower', -5.5, 3.52, HALF, {});
  k.G('photo', -1.7, 3.35, 0.25, { style: 0 });
  k.chat(1.6, 3.3, 2.05, 3.75);
  k.G('walk', -5.0, 4.25, 0, { path: [[-5.0, 4.25], [2.95, 4.25]], speed: 0.72 });
  k.G('walk', -5.15, 4.5, 0, { path: [[-5.15, 4.5], [-5.15, 10.25], [4.5, 10.25]], speed: 0.78 });
  hd(L, -4.6, 10.95, '左后花架旁'); hd(L, 4.5, 10.9, '右后花架旁'); hd(L, 0.0, 10.75, '中央花箱前'); hd(L, -3.15, 9.95, '泳池后角'); hd(L, 3.1, 3.2, '遮阳伞下'); hd(L, 4.4, 5.6, '凉亭前');
  lg(L, cx, 2.8, 7.2, '#ff9a6a', 30, 15);
  lg(L, cx, 2.4, 10.5, '#ff7a59', 14, 8);
}

function spaSky(k) {
  const { L } = k, cx = k.cx;
  k.back('jacuzzi', cx);
  k.back('spa_bed', 8.6); k.back('spa_bed', 16.4);
  k.left('shower_stall', 9.0); k.left('shower_stall', 6.4);
  k.right('shower_stall', 9.0); k.right('shower_stall', 6.4);
  k.left('neon_spa', 7.7, { y: 1.9, gap: 0.02 });
  k.P('towel_stack', 10.75, 10.4, 0, {}); k.P('towel_stack', 14.25, 10.4, 0, {});
  k.P('greenhouse_bench', cx, 4.4, 0);
  P(L, 'orchid_pot', cx - 0.5, 4.4, 0, { y: 1.14, col: false, s: 1.0 });
  P(L, 'orchid_pot', cx + 0.45, 4.4, 0, { y: 1.14, col: false, s: 0.9 });
  k.P('rug_rect', cx, 6.9, 0, { col: false, s: 1.5 });
  k.P('palm_pot', 7.2, 3.1, 0, {}); k.P('palm_pot', 17.8, 3.1, 0, {});
  k.left('monstera_pot', 4.6); k.right('monstera_pot', 4.6);
  k.G('swim', cx - 0.45, 10.3, 0.4, { waterY: 0.78, still: 1 });
  k.G('swim', cx + 0.45, 10.45, 2.4, { waterY: 0.78, still: 1 });
  k.G('lounge', 8.6, 11.1, PI, { seat: 0.55, recline: 0.08 });
  k.G('lounge', 16.4, 11.1, PI, { seat: 0.55, recline: 0.08 });
  k.G('shower', 7.12, 9.0, HALF, {}); k.G('shower', 17.88, 9.0, -HALF, {});
  k.G('photo', cx, 6.9, 0.2, { style: 0 });
  k.chat(15.85, 6.35, 16.3, 6.85);
  k.G('walk', 10.0, 5.55, 0, { path: [[10.0, 5.55], [15.0, 5.55], [15.0, 8.75], [10.0, 8.75]], speed: 0.72 });
  hd(L, 7.1, 10.9, '左后角落'); hd(L, 17.95, 10.95, '右后角落'); hd(L, 10.95, 10.95, '按摩浴缸左后'); hd(L, 10.3, 3.15, '门左角落'); hd(L, 14.2, 7.3, '地毯中央'); hd(L, 16.8, 10.15, '右后过道');
  lg(L, cx, 2.7, 7.4, '#ffc78a', 24, 13);
  lg(L, cx, 2.4, 10.3, '#ff8a9a', 12, 7);
}

export const LAYOUTS_C = {
  sky_bar: skyBar, garden, glasshouse, tea_lounge: teaLounge,
  deck: sunsetDeck, pool: skyPool, spa: spaSky,
};
