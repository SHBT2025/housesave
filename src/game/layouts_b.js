// Room layouts for 2F (名流套房层) and 3F (狂欢娱乐层).
import { P, G, chat, hd, lg, PI, HALF, QTR } from './layout_dsl.js';

// ---------------- 2F ----------------
function master(k) {
  const { L } = k, cx = k.cx;
  k.back('bed_king', cx);
  k.back('nightstand', cx - 1.45); k.back('nightstand', cx + 1.45);
  k.P('rug_round', cx, -8.0, 0, { col: false, s: 1.65 });
  k.left('wardrobe', -8.6); k.left('wardrobe', -5.9);
  k.right('vanity_mirror', -9.2);
  k.P('armchair_coral', -10.55, -9.2, HALF);
  k.P('sofa_teal', -11.9, -3.95, PI);
  k.P('coffee_table', -11.9, -5.35, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'champagne_tower', -11.8, -5.35, 0, { y: 0.42, col: false, s: 0.5 });
  P(L, 'ice_bucket', -12.25, -5.3, 0, { y: 0.42, col: false, s: 0.8 });
  k.P('armchair_mod', -14.1, -5.05, -0.6);
  k.P('palm_pot', -17.85, -3.15, 0, {}); k.P('monstera_pot', -10.15, -3.1, 0, {});
  k.right('palm_pot', -4.2);
  k.G('lounge', cx - 0.45, -10.2, 0, { seat: 0.6, recline: 0.28 });
  k.G('sit', cx + 0.55, -10.55, PI, { seat: 0.6 });
  k.G('sit', -12.6, -4.02, PI, { seat: 0.46 }); k.G('sit', -11.3, -4.02, PI, { seat: 0.46 });
  k.G('sit', -10.5, -9.12, HALF, { seat: 0.46 });
  k.chat(-16.6, -5.3, -16.2, -5.85);
  k.G('walk', -16.6, -6.3, 0, { path: [[-16.6, -6.3], [-16.6, -9.8], [-11.6, -9.8], [-11.6, -6.3]], speed: 0.72 });
  hd(L, -17.45, -10.95, '床头左侧'); hd(L, -10.3, -10.95, '床头右侧'); hd(L, -11.9, -5.35, '茶几下面'); hd(L, -12.6, -6.95, '床尾'); hd(L, -10.3, -6.5, '梳妆台旁');
  lg(L, cx, 2.6, -7.2, '#ffd9a6', 18, 11);
}

function closet(k) {
  const { L } = k, cx = k.cx;
  k.back('wardrobe', -7.9); k.back('wardrobe', -1.5);
  k.left('wardrobe', -8.8); k.left('wardrobe', -6.2);
  k.right('wardrobe', -8.8); k.right('wardrobe', -6.2);
  k.P('vanity_mirror', cx, -8.2, 0);
  k.P('armchair_coral', cx, -7.15, PI);
  k.P('rug_round', cx, -6.2, 0, { col: false, s: 1.5 });
  k.P('side_table', -7.0, -5.25, 0, {}); k.P('side_table', -2.4, -5.25, 0, {});
  P(L, 'orchid_pot', -7.0, -5.25, 0, { y: 0.644, col: false, s: 0.8 });
  P(L, 'orchid_pot', -2.4, -5.25, 0, { y: 0.644, col: false, s: 0.8 });
  k.P('palm_pot', -8.7, -3.05, 0, {}); k.P('palm_pot', -0.68, -3.05, 0, {});
  k.G('sit', cx, -7.12, PI, { seat: 0.46 });
  k.G('photo', -6.1, -6.3, 0.5, { style: 0 });
  k.chat(-3.4, -3.3, -2.8, -3.65);
  k.G('walk', -7.3, -4.35, 0, { path: [[-7.3, -4.35], [-2.1, -4.35], [-2.1, -9.7], [-7.3, -9.7]], speed: 0.68 });
  hd(L, -8.75, -10.45, '衣柜夹角'); hd(L, -0.62, -10.4, '右侧衣柜角'); hd(L, -5.95, -8.15, '梳妆台左侧'); hd(L, -5.8, -8.95, '地毯旁'); hd(L, -1.3, -3.1, '门边');
  lg(L, cx, 2.6, -7.0, '#ffd2a6', 18, 10);
}

function bathroom(k) {
  const { L } = k, cx = k.cx;
  k.back('bathtub', 2.5);
  k.back('shower_stall', 7.9);
  k.right('vanity_sink', -8.3); k.right('vanity_sink', -5.9);
  k.left('greenhouse_bench', -9.0); k.left('flower_planter', -4.2);
  k.P('jacuzzi', 3.4, -6.7, 0);
  k.P('towel_stack', 3.4, -5.05, 0, {});
  k.P('towel_stack', 6.6, -4.35, 0, {});
  k.P('towel_stack', 7.35, -4.6, 0, {});
  P(L, 'neon_spa', 5.4, -11.3, 0, { col: false, y: 0.02 });
  k.G('swim', 2.5, -10.82, 0, { waterY: 0.62, still: 1 });
  k.G('swim', 3.4, -6.7, 0.45, { waterY: 0.78, still: 1 });
  k.G('shower', 7.9, -10.78, PI, {});
  k.G('photo', 7.85, -8.3, HALF, { style: 1 });
  k.G('photo', 7.85, -5.9, HALF, { style: 0 });
  k.G('walk', 5.9, -4.75, 0, { path: [[5.9, -4.75], [5.9, -9.4], [1.6, -9.4], [1.6, -4.75]], speed: 0.7 });
  hd(L, 8.5, -3.0, '门右角落'); hd(L, 0.6, -3.0, '门左角落'); hd(L, 4.3, -10.95, '浴缸与霓虹牌之间'); hd(L, 4.95, -5.0, '按摩浴缸前'); hd(L, 8.85, -10.9, '淋浴房后角落');
  lg(L, cx, 2.6, -7.2, '#ffd9b0', 18, 11);
}

function study(k) {
  const { L } = k, cx = k.cx;
  k.back('bookcase', 11.3); k.back('bookcase', 16.8);
  k.back('desk', cx);
  k.P('office_chair', cx, -10.08, PI);
  k.P('orchid_pot', cx - 0.55, -11.1, 0, { y: 1.218, col: false, s: 0.7 });
  k.P('dining_table', cx, -7.0, 0, { col: [[-1.38, -0.52, 0.14, 0.14], [1.38, -0.52, 0.14, 0.14], [-1.38, 0.52, 0.14, 0.14], [1.38, 0.52, 0.14, 0.14]] });
  for (const x of [cx - 0.96, cx, cx + 0.96]) { k.P('dining_chair', x, -5.85, PI); k.P('dining_chair', x, -8.2, 0); }
  P(L, 'fruit_bowl', cx - 0.4, -7.0, 0, { y: 1.15, col: false, s: 0.8 });
  P(L, 'ice_bucket', cx + 0.45, -6.9, 0, { y: 1.15, col: false, s: 0.75 });
  k.P('rug_rect', cx, -7.0, 0, { col: false, s: 1.3 });
  k.left('bookcase', -8.0); k.left('bookcase', -4.4);
  k.right('telescope', -9.4);
  k.right('monstera_pot', -6.0); k.right('palm_pot', -4.2);
  k.P('armchair_coral', 16.2, -10.1, HALF + 0.3);
  k.P('palm_pot', 10.1, -3.3, 0, {});
  k.G('sit', cx, -10.05, PI, { seat: 0.5 });
  k.G('sit', cx - 0.96, -5.88, PI, { seat: 0.48 }); k.G('sit', cx + 0.96, -5.88, PI, { seat: 0.48 });
  k.G('sit', cx, -8.17, 0, { seat: 0.48 });
  k.G('sit', 16.2, -10.0, HALF + 0.3, { seat: 0.46 });
  k.chat(10.65, -5.45, 11.15, -6.0);
  k.G('walk', 11.7, -4.3, 0, { path: [[11.7, -4.3], [11.7, -9.0], [16.3, -9.0], [16.3, -4.4]], speed: 0.72 });
  hd(L, 18.2, -10.9, '书柜右后角'); hd(L, 9.95, -10.8, '书柜左后角'); hd(L, cx, -7.0, '长桌下面'); hd(L, cx, -9.45, '书桌与长桌之间'); hd(L, 17.95, -5.15, '绿植之间'); hd(L, 10.2, -3.1, '门左角落');
  lg(L, cx, 2.6, -7.0, '#ffd9a6', 18, 11);
}

function makeSuite(sofa) {
  return (k) => {
    const { L } = k, cx = k.cx, x0 = k.x0, x1 = k.x1;
    k.back('bed_king', cx);
    k.back('nightstand', cx - 1.45); k.back('nightstand', cx + 1.45);
    k.back('palm_pot', x1 - 0.55);
    k.left('wardrobe', 8.6); k.left('wardrobe', 6.0);
    k.right('tv_stand', 6.6);
    P(L, 'tv_wall', x1 - 0.16, 6.6, -HALF, { y: 0.62, col: false });
    k.P(sofa, x0 + 2.2, 5.4, HALF);
    k.P('coffee_table', x0 + 4.0, 5.4, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
    P(L, 'champagne_tower', x0 + 3.95, 5.4, 0, { y: 0.42, col: false, s: 0.5 });
    P(L, 'fruit_bowl', x0 + 4.25, 5.55, 0, { y: 0.42, col: false, s: 0.72 });
    k.P('rug_rect', x0 + 3.25, 5.4, 0, { col: false, s: 1.2 });
    k.P('vanity_mirror', cx - 3.2, 2.4 + 0.326, 0);
    k.P('armchair_coral', cx - 3.2, 3.55, PI);
    k.P('side_table', cx + 2.9, 2.4 + 0.31, 0);
    P(L, 'orchid_pot', cx + 2.9, 2.4 + 0.31, 0, { y: 0.644, col: false, s: 0.85 });
    k.P('monstera_pot', cx + 3.9, 3.2, 0, {});
    k.G('lounge', cx - 0.5, 9.98, 0, { seat: 0.6, recline: 0.28 });
    k.G('sit', cx + 0.55, 10.38, PI, { seat: 0.6 });
    k.G('sit', x0 + 2.2, 5.25, HALF, { seat: 0.46 });
    k.G('sit', cx - 3.2, 3.52, PI, { seat: 0.46 });
    k.chat(cx + 3.2, 8.6, cx + 3.7, 9.1);
    k.G('photo', cx + 4.4, 4.75, -0.5, { style: 0 });
    k.G('walk', cx - 2.6, 8.5, 0, { path: [[cx - 2.6, 8.5], [cx - 2.6, 10.35], [cx + 2.6, 10.35], [cx + 2.6, 8.5]], speed: 0.74 });
    hd(L, x0 + 0.35, 10.9, '衣柜后角落'); hd(L, x1 - 0.4, 10.1, '床头右侧'); hd(L, cx, 6.9, '地毯中央'); hd(L, x0 + 4.0, 5.4, '茶几下面'); hd(L, x0 + 0.45, 3.1, '门左角落'); hd(L, x1 - 1.35, 10.6, '绿植旁');
    lg(L, cx, 2.6, 6.6, '#ffd9a6', 18, 11);
  };
}

function salon(k) {
  const { L } = k, cx = k.cx;
  k.back('vanity_sink', 8.3); k.back('vanity_sink', cx); k.back('vanity_sink', 16.7);
  k.P('armchair_coral', 8.3, 10.3, 0); k.P('armchair_mod', cx, 10.3, 0); k.P('armchair_coral', 16.7, 10.3, 0);
  k.P('buffet_table', cx, 7.45, 0);
  P(L, 'champagne_tower', cx - 0.9, 7.45, 0, { y: 1.225, col: false, s: 0.6 });
  P(L, 'cake_stand', cx + 0.8, 7.45, 0, { y: 1.225, col: false, s: 0.8 });
  P(L, 'fruit_bowl', cx, 7.4, 0, { y: 1.225, col: false });
  P(L, 'neon_love', cx, 7.85, PI, { y: 1.6, col: false });
  k.P('rug_round', cx, 7.3, 0, { col: false, s: 1.55 });
  k.left('wardrobe', 8.8); k.left('wardrobe', 6.2); k.left('palm_pot', 3.4);
  k.right('wardrobe', 8.8); k.right('wardrobe', 6.2); k.right('palm_pot', 3.4);
  k.G('sit', 8.3, 10.22, 0, { seat: 0.46 }); k.G('sit', cx, 10.22, 0, { seat: 0.46 }); k.G('sit', 16.7, 10.22, 0, { seat: 0.46 });
  k.chat(15.9, 8.45, 16.5, 8.85);
  k.G('photo', cx, 5.15, 0.1, { style: 0 });
  k.G('walk', 10.2, 5.7, 0, { path: [[10.2, 5.7], [10.2, 9.15], [14.8, 9.15], [14.8, 5.7]], speed: 0.72 });
  hd(L, cx, 6.25, '美妆台前'); hd(L, 10.4, 11.05, '化妆镜之间'); hd(L, 14.6, 11.05, '化妆镜右侧'); hd(L, 17.9, 4.6, '右前角落'); hd(L, 7.65, 3.0, '门左角落');
  lg(L, cx, 2.7, 7.2, '#ffd9a6', 22, 12);
}

// ---------------- 3F ----------------
function club(k) {
  const { L } = k, cx = k.cx;
  k.back('dj_booth', cx);
  k.back('speaker_stack', -17.6); k.back('speaker_stack', -10.55);
  P(L, 'neon_live', -11.9, -11.3, 0, { col: false, y: 0.02 });
  k.left('neon_vibes', -4.0, { gap: 0.12 });
  for (const dx of [-1.5, -0.5, 0.5, 1.5]) for (const z of [-8.5, -7.5, -6.5]) P(L, 'dance_tile', cx + dx, z, 0, { col: false });
  P(L, 'disco_ball', cx, -7.2, 0, { y: 2.62, col: false, noShadow: true });
  k.left('sofa_mod', -7.4); k.left('sofa_coral', -4.2);
  k.right('sofa_teal', -7.4); k.right('sofa_coral', -4.2);
  k.G('dance', cx - 1.5, -8.5, 0.3, { style: 0 }); k.G('dance', cx - 0.5, -7.5, -0.2, { style: 1 });
  k.G('dance', cx + 0.5, -8.5, 0.6, { style: 2 }); k.G('dance', cx + 1.5, -7.5, -0.5, { style: 0 });
  k.G('dance', cx - 0.5, -6.5, 0.1, { style: 1 }); k.G('dance', cx + 0.5, -6.5, -0.8, { style: 2 });
  k.G('cheer', cx - 1.6, -9.85, PI + 0.25, {}); k.G('cheer', cx + 1.55, -9.8, PI - 0.3, {});
  k.G('sit', -18.02, -7.3, HALF, { seat: 0.46 }); k.G('sit', -18.02, -4.3, HALF, { seat: 0.46 });
  k.G('sit', -10.08, -7.3, -HALF, { seat: 0.46 }); k.G('sit', -10.08, -4.3, -HALF, { seat: 0.46 });
  k.chat(-10.9, -3.8, -10.3, -4.15);
  k.G('walk', cx - 2.7, -5.1, 0, { path: [[cx - 2.7, -5.1], [cx + 2.7, -5.1], [cx + 2.7, -9.05], [cx - 2.7, -9.05]], speed: 0.92 });
  hd(L, -18.32, -10.9, '音箱后角落'); hd(L, -9.85, -10.9, '右音箱后'); hd(L, cx, -10.2, 'DJ台前'); hd(L, -12.3, -3.15, '门右角落'); hd(L, cx - 2.2, -5.6, '舞池左前'); hd(L, -9.95, -5.8, '右侧沙发之间');
  lg(L, cx, 2.8, -7.2, '#ff3fa0', 30, 14);
  lg(L, cx, 2.4, -9.5, '#8f5bff', 16, 8);
}

function ktv(k) {
  const { L } = k, cx = k.cx;
  k.back('cinema_screen', cx);
  k.back('speaker_stack', cx - 2.35); k.back('speaker_stack', cx + 2.35);
  P(L, 'neon_live', cx, -11.44, 0, { y: 2.2, col: false });
  k.left('sofa_coral', -8.4); k.left('sofa_coral', -5.4);
  k.right('sofa_teal', -8.4); k.right('sofa_teal', -5.4);
  for (const dx of [-1.3, 1.3]) {
    k.P('coffee_table', cx + dx, -7.4, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  }
  P(L, 'champagne_tower', cx - 1.6, -7.4, 0, { y: 0.42, col: false, s: 0.58 });
  P(L, 'ice_bucket', cx - 0.9, -7.3, 0, { y: 0.42, col: false });
  P(L, 'ice_bucket', cx + 1.0, -7.3, 0, { y: 0.42, col: false });
  P(L, 'fruit_bowl', cx + 1.65, -7.42, 0, { y: 0.42, col: false, s: 0.8 });
  k.P('rug_rect', cx, -7.6, 0, { col: false, s: 1.55 });
  k.G('sit', -8.66, -8.5, HALF, { seat: 0.46 }); k.G('sit', -8.66, -5.5, HALF, { seat: 0.46 });
  k.G('sit', -0.71, -8.6, -HALF, { seat: 0.46 }); k.G('sit', -0.71, -5.2, -HALF, { seat: 0.46 });
  k.G('photo', cx, -5.3, PI, { style: 1 });
  k.chat(-1.6, -3.3, -1.0, -3.65);
  k.G('walk', cx - 2.4, -4.2, 0, { path: [[cx - 2.4, -4.2], [cx + 2.4, -4.2], [cx + 2.4, -9.95], [cx - 2.4, -9.95]], speed: 0.76 });
  hd(L, -8.5, -10.9, '左后角落'); hd(L, -0.75, -10.9, '右后角落'); hd(L, cx, -7.4, '茶几之间'); hd(L, -8.7, -3.1, '门左角落'); hd(L, -3.3, -3.3, '门右角落');
  lg(L, cx, 2.6, -7.2, '#ffb04a', 22, 12);
  lg(L, cx, 2.4, -10.2, '#ff3fa0', 14, 8);
}

function glamBar(k) {
  const { L } = k, cx = k.cx;
  k.back('bar_backshelf', 2.6); k.back('bar_backshelf', 6.9);
  k.back('fridge', 0.72); k.back('fridge', 8.7);
  P(L, 'neon_bar', cx, -11.44, 0, { y: 1.95, col: false });
  k.left('neon_vip', -5.4, { y: 1.9, gap: 0.02 });
  k.P('bar_counter', cx, -9.85, 0);
  P(L, 'champagne_tower', cx - 0.8, -9.85, 0, { y: 1.45, col: false, s: 0.62 });
  P(L, 'ice_bucket', cx, -9.8, 0, { y: 1.45, col: false });
  P(L, 'fruit_bowl', cx + 0.9, -9.9, 0, { y: 1.45, col: false, s: 0.8 });
  for (const x of [cx - 1.2, cx - 0.4, cx + 0.4, cx + 1.2]) k.P('bar_stool', x, -8.7, PI);
  k.left('sofa_navy', -4.6);
  k.P('coffee_table', 2.4, -4.6, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'ice_bucket', 2.4, -4.6, 0, { y: 0.42, col: false, s: 0.8 });
  k.P('armchair_mod', 2.4, -6.05, 0);
  k.right('sofa_teal', -4.6);
  k.P('coffee_table', 7.0, -4.6, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'fruit_bowl', 7.05, -4.6, 0, { y: 0.42, col: false, s: 0.75 });
  k.P('armchair_coral', 7.0, -6.05, 0);
  k.right('palm_pot', -8.6);
  k.G('sit', cx - 1.2, -8.72, PI, { seat: 0.8 }); k.G('sit', cx + 0.4, -8.72, PI, { seat: 0.8 });
  k.G('photo', cx + 0.65, -10.68, 0, { style: 1 });
  k.G('sit', 0.7, -4.65, HALF, { seat: 0.46 }); k.G('sit', 8.65, -4.65, -HALF, { seat: 0.46 });
  k.G('sit', 7.0, -5.98, 0, { seat: 0.46 });
  k.chat(4.4, -6.5, 4.9, -5.9);
  k.G('walk', 3.3, -7.5, 0, { path: [[3.3, -7.5], [6.1, -7.5], [6.1, -3.6], [3.3, -3.6]], speed: 0.8 });
  hd(L, 0.55, -10.3, '冰箱前角落'); hd(L, 8.8, -10.3, '右冰箱前'); hd(L, cx - 0.6, -10.95, '吧台后面'); hd(L, cx, -2.95, '门边'); hd(L, 0.6, -2.95, '门左角落'); hd(L, 8.7, -7.2, '沙发与绿植之间');
  lg(L, cx, 2.7, -7.0, '#ffb04a', 24, 12);
}

function vip(k) {
  const { L } = k, cx = k.cx;
  k.back('wine_rack', 11.3); k.back('wine_rack', 16.8);
  k.back('side_table', cx);
  P(L, 'orchid_pot', cx, -11.25, 0, { y: 0.644, col: false, s: 1.0 });
  P(L, 'neon_vip', cx, -11.45, 0, { y: 1.85, col: false });
  k.P('sofa_mod', cx, -9.0, 0);
  k.P('coffee_table', cx, -7.55, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'champagne_tower', cx - 0.25, -7.55, 0, { y: 0.42, col: false, s: 0.52 });
  P(L, 'ice_bucket', cx + 0.35, -7.45, 0, { y: 0.42, col: false, s: 0.9 });
  k.P('rug_rect', cx, -7.6, 0, { col: false, s: 1.5 });
  k.P('armchair_mod', cx - 1.4, -6.15, PI); k.P('armchair_coral', cx + 1.4, -6.15, PI);
  k.left('bookcase', -8.6); k.left('bookcase', -5.6); k.left('palm_pot', -3.3);
  k.right('bookcase', -8.6); k.right('bookcase', -5.6); k.right('palm_pot', -3.3);
  k.P('wine_barrel', 10.4, -10.7, 0, {}); k.P('wine_barrel', 17.7, -10.7, 0, {});
  k.G('sit', cx - 0.55, -8.95, 0, { seat: 0.46 }); k.G('sit', cx + 0.6, -8.95, 0, { seat: 0.46 });
  k.G('sit', cx - 1.4, -6.08, PI, { seat: 0.46 }); k.G('sit', cx + 1.45, -6.08, PI, { seat: 0.46 });
  k.chat(12.2, -3.5, 12.75, -4.05);
  k.G('walk', 11.4, -4.6, 0, { path: [[11.4, -4.6], [11.4, -10.0], [16.7, -10.0], [16.7, -4.6]], speed: 0.72 });
  hd(L, 11.6, -10.85, '酒架前左侧'); hd(L, 16.4, -10.85, '酒架前右侧'); hd(L, cx, -7.55, '茶几下面'); hd(L, 10.85, -3.1, '门左角落'); hd(L, 17.2, -3.0, '门右角落'); hd(L, 13.9, -5.15, '单人沙发前');
  lg(L, cx, 2.6, -7.4, '#ffc27a', 20, 11);
}

function billiard(k) {
  const { L } = k, cx = k.cx;
  k.back('bar_backshelf', -17.35); k.back('bar_backshelf', -7.65);
  k.P('bar_counter', cx, 11.19, PI);
  P(L, 'neon_bar', cx, 11.45, PI, { y: 1.95, col: false });
  P(L, 'champagne_tower', cx - 0.7, 11.19, 0, { y: 1.45, col: false, s: 0.6 });
  P(L, 'ice_bucket', cx, 11.15, 0, { y: 1.45, col: false });
  P(L, 'fruit_bowl', cx + 0.75, 11.2, 0, { y: 1.45, col: false, s: 0.8 });
  k.P('billiard_table', -15.4, 6.4, HALF); k.P('billiard_table', -10.2, 6.4, HALF);
  k.left('armchair_mod', 4.2); k.left('armchair_coral', 7.4); k.left('side_table', 5.8);
  P(L, 'orchid_pot', -18.35, 5.8, 0, { y: 0.644, col: false, s: 0.85 });
  k.right('armchair_mod', 4.2); k.right('armchair_coral', 7.4); k.right('side_table', 5.8);
  P(L, 'orchid_pot', -6.65, 5.8, 0, { y: 0.644, col: false, s: 0.85 });
  k.right('palm_pot', 9.95);
  k.P('towel_stack', -18.3, 9.0, 0, {});
  k.G('photo', -14.1, 6.4, -HALF, { style: 1 }); k.G('photo', -10.9, 6.4, HALF, { style: 2 });
  k.G('sit', -18.05, 4.25, HALF, { seat: 0.46 }); k.G('sit', -6.9, 4.25, -HALF, { seat: 0.46 }); k.G('sit', -6.9, 7.45, -HALF, { seat: 0.46 });
  k.chat(-9.0, 3.3, -8.5, 3.0);
  k.G('walk', -17.15, 4.3, 0, { path: [[-17.15, 4.3], [-7.9, 4.3], [-7.9, 8.7], [-17.15, 8.7]], speed: 0.8 });
  hd(L, -13.6, 10.2, '吧台前左侧'); hd(L, -11.4, 10.3, '吧台前右侧'); hd(L, -17.7, 9.8, '左后角落'); hd(L, -7.6, 10.3, '右后角落'); hd(L, cx, 6.4, '两桌之间'); hd(L, -15.8, 3.4, '左前角落');
  lg(L, cx, 2.7, 7.2, '#ffc27a', 22, 12);
}

function photoStudio(k) {
  const { L } = k, cx = k.cx;
  k.back('photo_backdrop', cx);
  k.P('ring_light', -2.4, 9.7, 0.85, { col: [[0, 0, 0.5, 0.5]] });
  k.P('ring_light', 2.4, 9.7, -0.85, { col: [[0, 0, 0.5, 0.5]] });
  P(L, 'neon_love', cx, 11.45, PI, { y: 2.62, col: false });
  k.left('vanity_mirror', 9.4);
  k.P('armchair_coral', 1.45, 9.4, -HALF);
  k.left('wardrobe', 5.4); k.left('palm_pot', 3.2);
  k.right('wardrobe', 8.4);
  k.P('monstera_pot', 4.7, 6.3, 0, {});
  k.P('palm_pot', 5.35, 3.05, 0, {});
  k.P('side_table', 4.35, 3.05, 0, {});
  P(L, 'orchid_pot', 4.35, 3.05, 0, { y: 0.644, col: false, s: 0.85 });
  k.P('rug_rect', cx, 6.0, 0, { col: false, s: 1.45 });
  k.G('photo', 0.4, 9.35, PI, { style: 0 }); k.G('photo', -1.05, 9.45, PI - 0.35, { style: 1 });
  k.G('photo', 0.2, 6.7, 0, { style: 2 });
  k.G('sit', 1.42, 9.4, -HALF, { seat: 0.46 });
  k.chat(-0.9, 5.2, -0.3, 5.55);
  k.G('walk', -3.9, 4.6, 0, { path: [[-3.9, 4.6], [3.0, 4.6], [3.0, 7.4], [-3.9, 7.4]], speed: 0.74 });
  hd(L, -5.5, 10.9, '左后角落'); hd(L, 5.5, 10.9, '右后角落'); hd(L, 0.0, 10.55, '背景布前'); hd(L, -4.4, 10.45, '化妆镜旁'); hd(L, 4.4, 9.2, '衣架旁'); hd(L, 5.3, 4.75, '门右角落');
  lg(L, cx, 2.8, 7.4, '#ffd9b8', 22, 12);
  lg(L, cx, 2.2, 10.2, '#ff8ac0', 12, 7);
}

function afterparty(k) {
  const { L } = k, cx = k.cx;
  k.back('dj_booth', 10.2);
  k.back('speaker_stack', 7.45); k.back('speaker_stack', 13.2);
  P(L, 'neon_party', 10.2, 11.45, PI, { y: 2.05, col: false });
  for (const x of [10.2, 11.2, 12.2]) for (const z of [8.6, 7.6]) P(L, 'dance_tile', x, z, 0, { col: false });
  k.back('sofa_coral', 16.2, { gap: 0.3 });
  k.P('coffee_table', 16.2, 8.6, 0, { col: [[-0.66, -0.34, 0.14, 0.14], [0.66, -0.34, 0.14, 0.14], [-0.66, 0.34, 0.14, 0.14], [0.66, 0.34, 0.14, 0.14]] });
  P(L, 'champagne_tower', 16.2, 8.6, 0, { y: 0.42, col: false, s: 0.55 });
  P(L, 'ice_bucket', 16.6, 8.5, 0, { y: 0.42, col: false, s: 0.9 });
  k.P('armchair_mod', 16.2, 7.3, 0);
  k.P('bar_counter', 8.0, 6.2, HALF);
  P(L, 'ice_bucket', 8.0, 6.2, 0, { y: 1.45, col: false });
  P(L, 'champagne_tower', 8.0, 5.5, 0, { y: 1.45, col: false, s: 0.58 });
  P(L, 'fruit_bowl', 8.0, 7.0, 0, { y: 1.45, col: false, s: 0.8 });
  k.left('neon_bar', 5.6, { y: 1.9, gap: 0.02 });
  k.P('bar_stool', 8.6, 5.0, -HALF); k.P('bar_stool', 8.6, 6.0, -HALF);
  k.P('dining_table', 14.8, 4.7, 0, { col: [[-1.38, -0.52, 0.14, 0.14], [1.38, -0.52, 0.14, 0.14], [-1.38, 0.52, 0.14, 0.14], [1.38, 0.52, 0.14, 0.14]] });
  P(L, 'cake_stand', 14.8, 4.7, 0, { y: 1.15, col: false, s: 0.8 });
  k.P('dining_chair', 14.1, 3.65, 0); k.P('dining_chair', 15.6, 5.72, PI);
  k.P('palm_pot', 7.05, 3.2, 0, {}); k.P('palm_pot', 18.0, 9.9, 0, {}); k.P('monstera_pot', 18.1, 3.2, 0, {});
  k.left('monstera_pot', 9.5);
  k.G('dance', 10.2, 8.6, 0.2, { style: 1 }); k.G('dance', 11.2, 7.6, -0.4, { style: 0 }); k.G('dance', 12.2, 8.6, 0.8, { style: 2 });
  k.G('cheer', 10.1, 9.5, PI + 0.2, {}); k.G('cheer', 11.35, 9.48, PI - 0.3, {});
  k.G('sit', 15.55, 10.0, PI, { seat: 0.46 }); k.G('sit', 16.9, 10.0, PI, { seat: 0.46 });
  k.G('sit', 16.2, 7.24, 0, { seat: 0.46 }); k.G('sit', 8.56, 5.0, -HALF, { seat: 0.8 });
  k.G('sit', 14.1, 3.62, 0, { seat: 0.48 });
  k.chat(17.3, 6.2, 17.75, 6.75);
  k.G('walk', 9.2, 6.7, 0, { path: [[9.2, 6.7], [13.4, 6.7], [13.4, 10.05], [9.2, 10.05]], speed: 0.86 });
  hd(L, 7.0, 10.9, '左后角落'); hd(L, 14.2, 10.9, '音箱与沙发之间'); hd(L, 16.2, 8.6, '茶几下面'); hd(L, 12.4, 6.2, '舞池前'); hd(L, 7.0, 8.5, '吧台后过道'); hd(L, 16.3, 9.55, '沙发前');
  lg(L, 11.2, 2.8, 8.4, '#c060ff', 26, 13);
}

export const LAYOUTS_B = {
  master, closet, bathroom: bathroom, study,
  suite_a: makeSuite('sofa_coral'), suite_b: makeSuite('sofa_navy'),
  salon, club, ktv, bar: glamBar, vip_lounge: vip, billiard, photo_studio: photoStudio, afterparty,
};
