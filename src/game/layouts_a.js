// Room layouts for B1 (地下狂欢基地) and 1F (泳池派对大厅).
import { P, G, chat, hd, lg, dims, legs4, PI, HALF, QTR } from './layout_dsl.js';

// ---------------- B1 ----------------
function garage(k) {
  const { L } = k;
  k.back('kitchen_counter', -15.7);
  k.back('tv_stand', -11.9);
  P(L, 'tv_wall', -11.9, k.z0 + 0.33, 0, { y: 0.62, col: false });
  k.left('wine_barrel', -9.6); k.left('wine_barrel', -8.45);
  k.left('dumbbell_rack', -6.1);
  k.left('neon_b1', -4.0, { gap: 0.14 });
  k.right('bar_backshelf', -9.2);
  k.right('speaker_stack', -5.6);
  k.right('palm_pot', -3.4);
  k.P('kitchen_island', -14.35, -7.3, 0);
  k.P('champagne_tower', -14.6, -7.3, 0, { y: 1.285, col: false, s: 0.7 });
  k.P('ice_bucket', -12.3, -5.6, 0, {});
  k.P('palm_pot', -17.9, -10.9, 0, {});
  k.G('walk', -16.6, -4.8, 0, { path: [[-16.6, -4.8], [-16.8, -9.9], [-11.6, -10.0], [-11.5, -4.8]], speed: 0.8 });
  k.chat(-12.7, -4.4, -12.0, -4.9);
  k.G('photo', -11.9, -9.2, PI, { style: 1 });
  hd(L, -17.3, -10.9, '车库角落'); hd(L, -10.4, -10.95, '货架旁边'); hd(L, -15.3, -3.3, '门边'); hd(L, -11.4, -6.9, '工具台对面');
  lg(L, -14.0, 2.6, -7.0, '#ff9a4a', 22, 12);
}

function cinema(k) {
  const { L } = k;
  k.back('cinema_screen', k.cx);
  for (const x of [k.cx - 0.86, k.cx, k.cx + 0.86]) {
    k.P('cinema_seat', x, -8.2, PI);
    k.P('cinema_seat', x, -6.4, PI);
  }
  k.back('speaker_stack', -8.5); k.back('speaker_stack', -0.95);
  k.P('popcorn_cart', -7.3, -9.4, 0.35);
  k.left('wine_barrel', -4.9);
  k.right('palm_pot', -4.2);
  P(L, 'neon_live', k.cx, -2.85, PI, { col: false, y: 0.02 });
  k.G('sit', k.cx - 0.86, -8.16, PI, { seat: 0.46 });
  k.G('sit', k.cx, -8.16, PI, { seat: 0.46 });
  k.G('sit', k.cx + 0.86, -6.36, PI, { seat: 0.46 });
  k.chat(-7.7, -6.1, -7.2, -6.6);
  k.G('walk', -2.0, -10.4, 0, { path: [[-2.0, -10.4], [-2.0, -3.5], [-7.5, -3.5], [-7.5, -10.4]], speed: 0.72 });
  hd(L, -8.6, -3.3, '影院角落'); hd(L, -0.7, -3.25, '门边'); hd(L, k.cx, -10.35, '银幕前'); hd(L, -8.5, -8.8, '音箱后面');
  lg(L, k.cx, 2.6, -7.0, '#8f7bff', 20, 12);
}

function cellar(k) {
  const { L } = k;
  k.back('wine_rack', 2.3); k.back('wine_rack', 7.1);
  k.P('wine_barrel', 2.55, -7.4, 0, {}); k.P('wine_barrel', 3.6, -7.0, 0.4, {}); k.P('wine_barrel', 3.05, -6.15, -0.3, {});
  k.P('buffet_table', 6.6, -7.2, 0, {});
  P(L, 'ice_bucket', 6.1, -7.2, 0, { y: 1.225, col: false });
  P(L, 'champagne_tower', 7.15, -7.15, 0, { y: 1.225, col: false, s: 0.7 });
  P(L, 'orchid_pot', 7.75, -7.0, 0, { y: 1.225, col: false, s: 0.8 });
  k.left('wine_rack', -6.4); k.left('wine_rack', -3.7);
  k.right('wine_barrel', -9.9); k.right('wine_barrel', -8.8);
  k.right('wine_rack', -6.3);
  k.right('monstera_pot', -3.5);
  k.chat(5.3, -5.6, 6.0, -5.75);
  k.G('walk', 1.5, -3.8, 0, { path: [[1.4, -3.7], [1.4, -10.2], [4.7, -10.25], [8.15, -10.1], [8.15, -4.1], [4.7, -3.4]], speed: 0.7 });
  hd(L, 1.0, -11.0, '酒架角落'); hd(L, 4.7, -10.5, '两排酒架之间'); hd(L, 8.5, -3.2, '门边'); hd(L, 4.45, -8.9, '橡木桶旁');
  lg(L, 4.7, 2.5, -7.0, '#ffb04f', 20, 11);
}

function gym(k) {
  const { L } = k;
  k.back('tv_stand', 12.4);
  P(L, 'tv_wall', 12.4, k.z0 + 0.33, 0, { y: 0.62, col: false });
  k.back('neon_glow', 16.5, { gap: 0.12 });
  k.left('dumbbell_rack', -9.7); k.left('dumbbell_rack', -8.1);
  k.left('treadmill', -5.4);
  k.right('treadmill', -9.6); k.right('treadmill', -7.4);
  k.right('sculpture_gold', -3.7);
  P(L, 'yoga_mat', 13.2, -7.4, 0, { col: false });
  P(L, 'yoga_mat', 12.3, -7.6, PI, { col: false });
  P(L, 'towel_stack', 15.2, -9.9, 0, {});
  P(L, 'palm_pot', 10.1, -3.3, 0, {});
  k.chat(15.3, -6.2, 16.0, -5.7);
  k.G('photo', 13.2, -7.35, 0, { style: 2 });
  k.G('photo', 12.3, -7.55, -0.4, { style: 2 });
  k.G('walk', 16.2, -4.2, 0, { path: [[16.2, -4.2], [16.0, -10.3], [11.8, -10.3], [11.8, -6.7], [14.4, -5.3]], speed: 0.85 });
  hd(L, 17.9, -11.0, '角落'); hd(L, 10.3, -11.1, '瑜伽垫后方'); hd(L, 16.2, -3.3, '门边'); hd(L, 14.4, -8.6, '哑铃架旁');
  lg(L, 14.0, 2.6, -7.0, '#ffb04f', 22, 12);
}

function arcade(k) {
  const { L } = k;
  for (const x of [-17.15, -16.2, -15.25, -14.3]) k.back('arcade_machine', x);
  k.left('arcade_machine', 10.5); k.left('arcade_machine', 9.55);
  k.right('arcade_machine', 10.3); k.right('arcade_machine', 9.35);
  k.P('arcade_machine', -15.8, 6.1, HALF); k.P('arcade_machine', -15.8, 7.15, HALF);
  k.P('bar_counter', -9.6, 6.0, HALF);
  P(L, 'ice_bucket', -9.6, 5.2, 0, { y: 1.45, col: false });
  P(L, 'fruit_bowl', -9.6, 6.4, 0, { y: 1.45, col: false });
  P(L, 'neon_party', -12.6, 11.25, PI, { col: false, y: 0.02 });
  for (const [tx, tz] of [[-10.6, 7.5], [-9.6, 7.5], [-10.6, 8.5], [-9.6, 8.5]]) P(L, 'dance_tile', tx, tz, 0, { col: false });
  k.P('champagne_tower', -15.8, 8.2, 0, { s: 0.7 });
  k.G('photo', -14.95, 6.6, -HALF, { style: 1 });
  k.G('photo', -17.1, 9.55, HALF, { style: 0 });
  k.G('dance', -10.6, 7.5, 0.2, { style: 0 });
  k.G('dance', -9.6, 8.5, -0.4, { style: 1 });
  k.G('walk', -12.4, 3.6, 0, { path: [[-12.4, 3.55], [-16.9, 3.7], [-17.0, 7.8], [-13.6, 8.0], [-9.8, 8.4], [-8.2, 7.8], [-8.2, 4.1]], speed: 0.95 });
  k.chat(-14.3, 4.3, -13.6, 4.6);
  hd(L, -12.9, 11.0, '街机后排'); hd(L, -6.95, 3.1, '门边角落'); hd(L, -11.2, 5.0, '兑奖台前'); hd(L, -12.2, 9.6, '霓虹灯下'); hd(L, -7.3, 5.6, '兑奖台侧后方');
  lg(L, -12.5, 2.7, 7.0, '#ff4fb0', 26, 13);
  lg(L, -16.5, 2.3, 4.4, '#57d8ff', 14, 8);
}

function spa(k) {
  const { L, room } = k;
  const pool = room.pool;
  // entry hall seating
  k.left('spa_bed', 6.4); k.left('spa_bed', 4.35);
  k.right('spa_bed', 6.4); k.right('spa_bed', 4.35);
  P(L, 'towel_stack', 5.75, 4.35, 0, { y: 0.5, col: false });
  k.P('towel_stack', 2.75, 5.5, 0, {}); k.P('towel_stack', -2.75, 5.5, 0, {});
  k.P('orchid_pot', 5.55, 3.05, 0, {}); k.P('monstera_pot', -3.4, 3.2, 0, {});
  k.right('flower_planter', 9.9);
  k.back('flower_planter', -4.2); k.back('flower_planter', 4.2);
  P(L, 'neon_spa', 0.0, 11.25, PI, { col: false, y: 0.02 });
  P(L, 'sculpture_gold', -1.9, 10.95, PI, {});
  P(L, 'palm_pot', 2.45, 10.85, 0, {});
  // two outdoor showers flanking the pool
  k.P('outdoor_shower', 4.55, 8.9, -HALF);
  k.P('outdoor_shower', -4.55, 8.9, HALF);
  // pool floats & swimmers
  P(L, 'pool_float_ring', 0.9, 9.4, 0.3, { y: pool.waterY, col: false });
  k.G('swim', 0.2, 8.75, 0.6, { f: 1 }); k.G('swim', -1.0, 9.2, -0.7, { f: 2 });
  k.G('shower', 4.4, 8.9, -HALF, {});
  k.G('shower', -4.4, 8.9, HALF, {});
  // spa beds guests
  k.G('lounge', -5.66, 6.4, 0, { seat: 0.5, recline: 0.5 });
  k.G('lounge', -5.66, 4.35, 0, { seat: 0.5, recline: 0.5 });
  k.G('lounge', 5.66, 6.4, 0, { seat: 0.5, recline: 0.5 });
  k.chat(-1.9, 4.5, -1.3, 5.0);
  k.G('walk', -4.2, 3.5, 0, { path: [[-4.0, 3.4], [-4.1, 6.9], [-1.2, 6.9], [0.1, 4.5], [3.9, 6.8], [3.9, 3.5], [0.0, 3.3]], speed: 0.78 });
  hd(L, -5.45, 10.9, '汤池后角落'); hd(L, 5.45, 10.9, '石雕后方'); hd(L, -3.5, 10.5, '汤池左侧'); hd(L, 3.5, 10.3, '汤池右侧'); hd(L, 0.35, 6.35, '汤池前'); hd(L, 3.1, 3.5, '门边');
  lg(L, 0, 2.7, 7.4, '#58e6ff', 24, 12);
}

function dessert(k) {
  const { L } = k;
  k.back('kitchen_counter', 9.3); k.back('kitchen_counter', 15.7);
  k.back('fridge', 12.5);
  k.P('kitchen_island', 12.5, 7.3, 0);
  P(L, 'cake_stand', 11.55, 7.3, 0, { y: 1.285, col: false, s: 0.9 });
  P(L, 'fruit_bowl', 12.55, 7.2, 0, { y: 1.285, col: false });
  P(L, 'champagne_tower', 13.5, 7.35, 0, { y: 1.285, col: false, s: 0.7 });
  k.P('buffet_table', 12.5, 9.95, 0);
  P(L, 'cake_stand', 11.5, 9.95, 0, { y: 1.225, col: false, s: 0.8 });
  P(L, 'fruit_bowl', 12.45, 9.85, 0, { y: 1.225, col: false });
  P(L, 'ice_bucket', 13.4, 9.95, 0, { y: 1.225, col: false });
  // cafe corner (right)
  k.P('dining_table', 16.5, 5.0, 0, { col: legs4(1.38, 0.52) });
  k.P('dining_chair', 15.95, 4.05, 0); k.P('dining_chair', 17.15, 5.92, PI);
  P(L, 'cake_stand', 16.5, 5.0, 0, { y: 1.15, col: false, s: 0.7 });
  k.left('flower_planter', 7.2); k.left('palm_pot', 3.5);
  k.right('palm_pot', 3.4); k.right('monstera_pot', 9.2);
  k.P('cake_stand', 8.9, 4.4, 0, {}); k.P('ice_bucket', 9.6, 3.4, 0, {});
  k.G('sit', 15.95, 4.02, 0, { seat: 0.48 });
  k.G('sit', 17.15, 5.9, PI, { seat: 0.48 });
  k.chat(15.75, 7.0, 15.35, 7.6);
  k.G('walk', 10.2, 5.6, 0, { path: [[10.2, 5.6], [10.2, 9.0], [14.8, 9.0], [14.8, 5.6]], speed: 0.75 });
  hd(L, 7.2, 10.9, '后厨角落'); hd(L, 18.0, 10.9, '后厨右角'); hd(L, 7.9, 3.0, '门边'); hd(L, 17.9, 7.5, '绿植旁'); hd(L, 12.5, 5.15, '甜品台前');
  lg(L, 12.5, 2.7, 7.2, '#ffc27a', 20, 11);
}

// ---------------- 1F ----------------
function lobby(k) {
  const { L } = k;
  k.back('flower_planter', k.cx);
  k.P('sculpture_gold', k.cx, -9.5, 0, {});
  k.P('neon_love', -10.5, -11.3, 0, { col: false, y: 0.02 });
  k.P('sofa_mod', -17.1, -7.6, HALF);
  k.P('sofa_teal', -11.3, -7.6, -HALF);
  k.P('coffee_table', k.cx, -7.4, 0, { col: legs4(0.66, 0.34) });
  P(L, 'champagne_tower', k.cx - 0.15, -7.4, 0, { y: 0.42, col: false, s: 0.55 });
  P(L, 'fruit_bowl', k.cx + 0.3, -7.55, 0, { y: 0.42, col: false, s: 0.75 });
  k.P('rug_rect', k.cx, -7.5, 0, { col: false, s: 1.45 });
  k.P('armchair_coral', -13.2, -5.2, PI);
  k.P('side_table', -16.95, -4.3, 0, {}); k.P('side_table', -11.25, -4.3, 0, {});
  P(L, 'orchid_pot', -16.95, -4.3, 0, { y: 0.644, col: false, s: 0.85 });
  P(L, 'orchid_pot', -11.25, -4.3, 0, { y: 0.644, col: false, s: 0.85 });
  k.P('palm_pot', -17.9, -10.8, 0, {}); k.P('palm_pot', -10.2, -10.8, 0, {});
  k.P('monstera_pot', -17.95, -3.1, 0, {}); k.P('monstera_pot', -10.25, -3.15, 0, {});
  k.chat(-15.4, -9.0, -16.0, -9.5); k.chat(-10.0, -8.6, -10.5, -8.0);
  k.G('walk', -14.0, -4.3, 0, { path: [[-14.0, -4.3], [-16.8, -4.7], [-17.2, -10.2], [-14.0, -10.55], [-10.9, -10.2], [-10.7, -4.7]], speed: 0.8 });
  hd(L, -15.5, -10.8, '雕像花坛后'); hd(L, -12.6, -10.9, '花坛右侧'); hd(L, -12.55, -3.0, '门边角落'); hd(L, -15.7, -5.15, '沙发旁'); hd(L, -12.9, -9.9, '沙发后方'); hd(L, -14.06, -7.4, '茶几下面');
  lg(L, k.cx, 2.8, -7.0, '#ffe6c2', 20, 11);
}

function living(k) {
  const { L } = k;
  k.back('tv_stand', k.cx);
  P(L, 'tv_wall', k.cx, k.z0 + 0.33, 0, { y: 0.62, col: false });
  k.back('speaker_stack', -8.45); k.back('speaker_stack', -0.95);
  k.P('rug_rect', k.cx, -6.6, 0, { col: false, s: 1.5 });
  k.P('sofa_mod', k.cx, -4.55, PI);
  k.P('sofa_coral', -7.75, -6.6, HALF);
  k.P('sofa_navy', -1.65, -6.6, -HALF);
  k.P('coffee_table', k.cx, -6.3, 0, { col: legs4(0.66, 0.34) });
  P(L, 'champagne_tower', k.cx - 0.25, -6.3, 0, { y: 0.42, col: false, s: 0.5 });
  P(L, 'fruit_bowl', k.cx + 0.3, -6.42, 0, { y: 0.42, col: false, s: 0.8 });
  k.P('armchair_mod', -7.4, -8.95, 0.85);
  k.P('armchair_coral', -2.0, -8.95, -0.85);
  k.P('palm_pot', -6.9, -10.9, 0, {}); k.P('palm_pot', -0.65, -3.05, 0, {});
  k.P('monstera_pot', -8.75, -3.0, 0, {});
  k.G('sit', -5.35, -4.62, PI, { seat: 0.46 }); k.G('sit', -4.05, -4.62, PI + 0.12, { seat: 0.46 });
  k.G('sit', -7.72, -6.5, HALF, { seat: 0.46 }); k.G('sit', -1.68, -6.7, -HALF, { seat: 0.46 });
  k.chat(-1.5, -4.3, -1.0, -4.75);
  k.G('walk', -8.6, -3.3, 0, { path: [[-8.6, -3.3], [-0.9, -3.3], [-0.85, -9.85], [-8.6, -9.85]], speed: 0.8 });
  hd(L, -7.75, -10.9, '音箱与绿植之间'); hd(L, -2.2, -10.9, '电视墙旁'); hd(L, -4.69, -6.3, '茶几下面'); hd(L, -3.0, -4.65, '沙发旁'); hd(L, -1.05, -8.2, '单人沙发后');
  lg(L, k.cx, 2.8, -6.5, '#ffe4bc', 20, 11);
}

function kitchen(k) {
  const { L } = k;
  k.back('kitchen_counter', 2.6); k.back('kitchen_counter', 6.8); k.back('fridge', 4.7);
  k.P('kitchen_island', 4.7, -6.9, 0);
  P(L, 'fruit_bowl', 3.95, -6.9, 0, { y: 1.285, col: false });
  P(L, 'cake_stand', 5.45, -6.9, 0, { y: 1.285, col: false, s: 0.8 });
  P(L, 'ice_bucket', 4.7, -6.8, 0, { y: 1.285, col: false, s: 0.8 });
  P(L, 'champagne_tower', 4.7, -7.05, 0, { y: 1.285, col: false, s: 0.65 });
  k.left('bar_backshelf', -9.2); k.left('palm_pot', -3.5);
  k.right('monstera_pot', -9.5); k.right('wine_barrel', -4.6); k.right('orchid_pot', -3.25);
  k.P('bar_stool', 2.5, -7.85, HALF); k.P('bar_stool', 2.5, -5.95, HALF);
  k.P('buffet_table', 7.6, -6.6, -HALF);
  P(L, 'cake_stand', 7.6, -6.0, 0, { y: 1.225, col: false, s: 0.75 });
  P(L, 'fruit_bowl', 7.58, -7.15, 0, { y: 1.225, col: false });
  P(L, 'ice_bucket', 7.6, -7.75, 0, { y: 1.225, col: false });
  k.G('sit', 2.46, -7.85, HALF, { seat: 0.8 }); k.G('sit', 2.46, -5.95, HALF, { seat: 0.8 });
  k.chat(7.6, -3.85, 8.15, -4.35);
  k.G('walk', 1.65, -4.0, 0, { path: [[1.65, -4.0], [1.65, -9.0], [6.75, -9.0], [6.75, -4.1]], speed: 0.82 });
  hd(L, 1.0, -10.9, '后厨角落'); hd(L, 8.55, -10.85, '冰箱旁角落'); hd(L, 4.7, -8.5, '中岛台后面'); hd(L, 0.95, -3.15, '门边'); hd(L, 5.9, -3.4, '中岛台前');
  lg(L, 4.7, 2.8, -7.0, '#ffe6c2', 20, 11);
}

function dining(k) {
  const { L } = k;
  k.back('buffet_table', k.cx);
  P(L, 'cake_stand', k.cx - 1.15, -11.05, 0, { y: 1.225, col: false, s: 0.9 });
  P(L, 'champagne_tower', k.cx, -11.05, 0, { y: 1.225, col: false, s: 0.72 });
  P(L, 'fruit_bowl', k.cx + 1.1, -11.05, 0, { y: 1.225, col: false });
  P(L, 'ice_bucket', k.cx + 1.8, -11.05, 0, { y: 1.225, col: false });
  k.P('dining_table', k.cx, -7.2, 0, { col: legs4(1.38, 0.52) });
  P(L, 'champagne_tower', k.cx, -7.2, 0, { y: 1.15, col: false, s: 0.45 });
  for (const x of [k.cx - 0.96, k.cx, k.cx + 0.96]) { k.P('dining_chair', x, -5.95, PI); k.P('dining_chair', x, -8.45, 0); }
  k.left('bar_backshelf', -9.4); k.left('palm_pot', -3.5); k.left('side_table', -5.4);
  P(L, 'orchid_pot', 9.84, -5.4, 0, { y: 0.644, col: false, s: 0.9 });
  k.right('bar_backshelf', -9.4); k.right('palm_pot', -3.5);
  P(L, 'neon_love', 11.2, -11.3, 0, { col: false, y: 0.02 });
  k.G('sit', k.cx - 0.96, -5.93, PI, { seat: 0.48 }); k.G('sit', k.cx + 0.96, -5.93, PI, { seat: 0.48 });
  k.G('sit', k.cx, -8.43, 0, { seat: 0.48 });
  k.chat(16.9, -7.5, 17.4, -7.1);
  k.G('walk', 10.8, -4.2, 0, { path: [[10.8, -4.2], [10.8, -9.5], [16.2, -9.5], [16.2, -4.2]], speed: 0.8 });
  hd(L, 11.2, -10.9, '餐边柜角落'); hd(L, 17.7, -10.9, '右后角落'); hd(L, 14.06, -7.2, '餐桌下面'); hd(L, 17.9, -5.2, '绿植旁'); hd(L, 12.2, -3.3, '门边');
  lg(L, k.cx, 2.8, -7.0, '#ffe2b8', 20, 11);
}

function bar(k) {
  const { L } = k;
  k.back('bar_backshelf', -15.0); k.back('bar_backshelf', -10.4);
  k.back('fridge', -17.65); k.back('fridge', -7.35);
  P(L, 'neon_bar', -12.7, 11.25, PI, { col: false, y: 0.02 });
  k.P('bar_counter', -12.7, 9.3, PI);
  P(L, 'champagne_tower', -13.4, 9.3, 0, { y: 1.45, col: false, s: 0.62 });
  P(L, 'ice_bucket', -12.25, 9.25, 0, { y: 1.45, col: false });
  P(L, 'fruit_bowl', -11.6, 9.4, 0, { y: 1.45, col: false, s: 0.8 });
  for (const x of [-13.9, -13.0, -12.1, -11.2]) k.P('bar_stool', x, 8.3, 0);
  k.P('sofa_coral', -17.1, 5.8, HALF);
  k.P('coffee_table', -15.85, 5.8, 0, { col: legs4(0.66, 0.34) });
  P(L, 'ice_bucket', -15.9, 5.8, 0, { y: 0.42, col: false, s: 0.8 });
  P(L, 'fruit_bowl', -15.6, 6.0, 0, { y: 0.42, col: false, s: 0.75 });
  k.P('armchair_mod', -15.65, 7.3, PI);
  k.P('dining_table', -8.7, 6.0, 0, { col: legs4(1.38, 0.52) });
  P(L, 'cake_stand', -8.9, 6.0, 0, { y: 1.15, col: false, s: 0.7 });
  P(L, 'champagne_tower', -8.4, 6.0, 0, { y: 1.15, col: false, s: 0.45 });
  k.P('dining_chair', -9.1, 5.02, 0); k.P('dining_chair', -7.9, 6.95, PI);
  k.right('monstera_pot', 3.4); k.right('palm_pot', 9.7);
  P(L, 'neon_party', -18.22, 3.5, HALF, { col: false, y: 0.02 });
  k.P('palm_pot', -17.9, 3.35, 0, {});
  k.G('sit', -13.9, 8.26, 0, { seat: 0.8 }); k.G('sit', -12.1, 8.26, 0, { seat: 0.8 });
  k.G('photo', -12.7, 10.35, 0, { style: 1 });
  k.G('sit', -17.02, 5.75, HALF, { seat: 0.46 });
  k.G('sit', -15.65, 7.15, PI, { seat: 0.46 });
  k.G('sit', -9.1, 5.08, 0, { seat: 0.48 }); k.G('sit', -7.9, 6.9, PI, { seat: 0.48 });
  k.chat(-13.7, 6.1, -13.1, 6.6);
  k.G('walk', -14.4, 4.3, 0, { path: [[-14.4, 4.3], [-10.6, 4.3], [-10.6, 7.8], [-14.4, 7.8]], speed: 0.8 });
  hd(L, -18.35, 10.9, '后吧台左角'); hd(L, -8.3, 10.9, '后吧台右角'); hd(L, -14.3, 10.5, '吧台后面'); hd(L, -16.9, 3.2, '门左角落'); hd(L, -8.4, 3.4, '门右角落'); hd(L, -15.85, 6.25, '茶几下面');
  lg(L, -12.7, 2.7, 7.4, '#ffb45c', 22, 12);
}

function pool(k) {
  const { L, room } = k;
  const pool = room.pool;
  const wy = pool.waterY;
  // cabana front-left
  k.P('cabana', -4.05, 3.78, 0, { col: [[0, 0, 2.0, 1.4], [-1.62, -1.22, 0.16, 0.16], [1.62, -1.22, 0.16, 0.16], [-1.62, 1.22, 0.16, 0.16], [1.62, 1.22, 0.16, 0.16]] });
  k.G('lounge', -4.45, 3.74, 0, { seat: 0.5, recline: 0.55 });
  k.G('sit', -3.55, 3.9, 0.18, { seat: 0.5 });
  // umbrella + loungers on right deck
  k.P('beach_umbrella', 5.0, 3.6, 0.3, { col: [[0, 0, 0.22, 0.22]] });
  k.P('sun_lounger', 4.85, 6.4, -HALF); k.P('sun_lounger', 4.85, 8.5, -HALF);
  k.G('lounge', 4.85, 6.35, 0, { seat: 0.36, recline: 0.55 });
  k.G('sit', 4.85, 8.55, PI, { seat: 0.36 });
  // left deck loungers
  k.P('sun_lounger', -4.85, 6.9, HALF); k.P('sun_lounger', -4.85, 8.95, HALF);
  k.G('sit', -4.85, 6.95, 0, { seat: 0.36 });
  P(L, 'towel_stack', -4.85, 8.95, 0, { y: 0.36, col: false });
  // back strip
  k.back('flower_planter', -3.6); k.back('palm_pot', -5.55); k.back('palm_pot', 4.35);
  k.P('outdoor_shower', 5.62, 10.45, -HALF);
  P(L, 'towel_stack', 2.5, 11.15, 0, {});
  k.G('shower', 5.32, 10.45, -HALF, {});
  // pool floats & swimmers
  P(L, 'pool_float_flamingo', -1.9, 6.7, 0.6, { y: wy, col: false });
  P(L, 'pool_float_ring', 2.0, 8.3, 0, { y: wy, col: false });
  P(L, 'pool_float_ring', 0.4, 6.0, 0.2, { y: wy, col: false });
  k.G('swim', -2.4, 8.5, 0.4, { f: 1 }); k.G('swim', 0.4, 7.9, -0.3, { f: 2 }); k.G('swim', 2.5, 6.4, 0.9, { f: 3 });
  k.chat(-2.0, 3.25, -1.3, 3.65);
  k.G('walk', 5.75, 4.4, 0, { path: [[5.75, 4.5], [5.75, 9.45], [4.0, 10.55], [-3.0, 10.55], [-5.85, 10.35], [-5.85, 5.65]], speed: 0.85 });
  hd(L, 0.65, 4.15, '门边露台'); hd(L, -2.6, 11.0, '花槽旁'); hd(L, 2.6, 10.45, '毛巾堆旁'); hd(L, 5.85, 9.72, '淋浴旁'); hd(L, -5.85, 9.6, '躺椅后侧'); hd(L, 0.0, 4.45, '泳池前');
  lg(L, 0, 3.0, 7.2, '#ffe4bc', 24, 13);
}

function sunroom(k) {
  const { L } = k;
  k.back('greenhouse_bench', 9.2); k.back('greenhouse_bench', 15.8);
  P(L, 'orchid_pot', 9.2, 11.15, 0, { y: 1.137, col: false, s: 0.9 });
  P(L, 'orchid_pot', 15.8, 11.15, 0, { y: 1.137, col: false, s: 0.9 });
  k.P('dining_table', 12.5, 7.4, 0, { col: legs4(1.38, 0.52) });
  P(L, 'cake_stand', 12.1, 7.4, 0, { y: 1.15, col: false, s: 0.8 });
  P(L, 'fruit_bowl', 12.95, 7.35, 0, { y: 1.15, col: false });
  k.P('dining_chair', 11.5, 6.3, 0); k.P('dining_chair', 13.5, 6.3, 0);
  k.P('dining_chair', 11.5, 8.5, PI); k.P('dining_chair', 13.5, 8.5, PI);
  k.back('palm_pot', 7.45); k.back('palm_pot', 17.55);
  k.left('palm_pot', 3.4); k.right('palm_pot', 3.4);
  k.left('monstera_pot', 9.6); k.right('monstera_pot', 6.3);
  k.left('flower_planter', 5.2); k.right('flower_planter', 9.8);
  k.P('towel_stack', 14.2, 10.1, 0, {});
  k.G('sit', 11.5, 6.36, 0, { seat: 0.48 }); k.G('sit', 13.5, 8.42, PI, { seat: 0.48 });
  k.chat(9.0, 9.7, 9.5, 9.15); k.chat(15.4, 8.5, 16.0, 8.9);
  k.G('photo', 12.5, 4.55, 0.15, { style: 0 });
  k.G('walk', 10.2, 5.55, 0, { path: [[10.2, 5.55], [10.2, 9.15], [14.8, 9.15], [14.8, 5.55]], speed: 0.75 });
  hd(L, 9.0, 10.15, '花架前'); hd(L, 16.6, 10.45, '花架右角'); hd(L, 8.2, 3.3, '门边'); hd(L, 16.9, 5.0, '右侧花坛旁'); hd(L, 15.3, 10.5, '毛巾旁'); hd(L, 12.5, 7.4, '茶桌下面');
  lg(L, 12.5, 2.8, 7.2, '#ffe9c4', 20, 11);
}

export const LAYOUTS_A = { garage, cinema, cellar, gym, arcade, spa, dessert, lobby, living, kitchen, dining, bar, pool, sunroom };
