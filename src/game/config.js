export const TARGETS = [
  { id: 'golden_pineapple', name: '金菠萝', desc: '沉甸甸的24K金菠萝，派对女王的最爱摆件。' },
  { id: 'diamond_shades', name: '钻石墨镜', desc: '镶满碎钻的墨镜，戴上它谁也认不出你。' },
  { id: 'retro_mic', name: '复古麦克风', desc: 'KTV 镇店之宝，据说唱过的人都会走音。' },
  { id: 'gold_trophy', name: '冠军奖杯', desc: '别墅杯泳池派对冠军奖杯，含金量十足。' },
  { id: 'champagne', name: '香槟王', desc: '限量版年份香槟，瓶身比小汽车还高。' },
  { id: 'diamond_ring', name: '钻石戒指', desc: '不知是谁遗落的求婚戒指，闪着耀眼的光。' },
  { id: 'rubber_duck', name: '小黄鸭', desc: '泳池的常驻嘉宾，今天却不见踪影。' },
  { id: 'perfume', name: '奢华香水', desc: '千金难求的定制香水，方圆十米都是香的。' },
  { id: 'retro_camera', name: '拍立得相机', desc: '定格派对名场面的功臣，胶卷只剩一张。' },
  { id: 'mini_drone', name: '自拍无人机', desc: '网红们的自拍神器，此刻正安静地躲着。' },
  { id: 'pearl_necklace', name: '珍珠项链', desc: '圆润的天然珍珠，颗颗价值不菲。' },
  { id: 'gold_watch', name: '黄金手表', desc: '限量金表，表盘上的钻石闪闪发光。' },
  { id: 'golden_key', name: '鎏金钥匙', desc: '别墅里一扇神秘房门的钥匙。' },
  { id: 'gem_shell', name: '宝石海螺', desc: '嵌着宝石的海螺，仿佛能听见海浪声。' },
  { id: 'lucky_dice', name: '黄金骰子', desc: '赌运亨通的黄金骰子，永远掷出六点。' },
];

export const GUEST_KEYS = ['aria', 'luna', 'zara', 'sienna', 'mei', 'bella', 'amara', 'elsa'];

export const GUEST_ROSTER = {
  aria: { height: 1.72, skin: '瓷白', hair: '铂金长卷发', suit: '珊瑚色挂脖泳衣' },
  luna: { height: 1.68, skin: '浅小麦', hair: '黑色长直发', suit: '青绿金边吊带泳衣' },
  zara: { height: 1.74, skin: '金棕', hair: '红棕卷发', suit: '祖母绿抹胸泳衣' },
  sienna: { height: 1.7, skin: '小麦', hair: '棕发马尾', suit: '藏青白边连体泳衣' },
  mei: { height: 1.64, skin: '白皙', hair: '黑色波波头', suit: '玫瑰粉丝绒比基尼' },
  bella: { height: 1.76, skin: '深棕', hair: '黑色丸子头', suit: '明黄抹胸泳衣' },
  amara: { height: 1.73, skin: '乌木', hair: '黑色卷发', suit: '丁香紫吊带泳衣' },
  elsa: { height: 1.67, skin: '瓷白', hair: '铜色长发', suit: '白色抹胸配沙滩裙草帽' },
};

// visual / lighting themes keyed by floor sky type
export const THEMES = {
  neonNight: {
    bg: '#100b1e', fog: ['#120c22', 24, 62], exposure: 1.1, env: 0.32, emissive: 1.0,
    hemi: ['#8f7bd8', '#2a1c3a', 0.62], sun: ['#c7a8ff', 0.45, -5, 9, 6], sunShadow: 0.5,
    points: [
      [-13.5, 2.6, -7.0, '#ff4fb0', 26, 13], [2.2, 2.8, 7.8, '#58e6ff', 24, 12],
      [3.4, 2.6, -7.0, '#ffb04f', 22, 12], [-7.0, 2.5, 7.2, '#ffb04f', 20, 11],
    ],
    lamp: '#ff7ad1',
  },
  afternoon: {
    bg: '#9fd4f6', fog: ['#bfe2f7', 30, 85], exposure: 0.84, env: 0.42, emissive: 1.0,
    hemi: ['#d9eeff', '#d8c4a4', 0.88], sun: ['#fff1d6', 2.05, -7, 11, 13], sunShadow: 1.0,
    points: [
      [-14.0, 2.8, -7.0, '#ffe6c2', 20, 11], [1.0, 2.9, 4.4, '#ffe9cc', 18, 12], [-8.2, 2.7, 6.8, '#ffcf9a', 18, 11],
    ],
    lamp: '#ffe2b8',
  },
  goldenHour: {
    bg: '#f6b37c', fog: ['#f3c092', 30, 85], exposure: 1.06, env: 0.5, emissive: 1.05,
    hemi: ['#ffe0c0', '#a98468', 1.0], sun: ['#ffb469', 3.1, -10, 7, 14], sunShadow: 1.0,
    points: [
      [-13.6, 2.6, -7.2, '#ffd9a6', 18, 11], [0.0, 2.6, -7.2, '#ffd9a6', 16, 10], [9.6, 2.5, 6.6, '#ffd0a0', 16, 10],
    ],
    lamp: '#ffd9a6',
  },
  nightCity: {
    bg: '#0a1026', fog: ['#0d1430', 26, 70], exposure: 1.25, env: 0.36, emissive: 1.05,
    hemi: ['#5a6cc0', '#1c1a2c', 0.8], sun: ['#93aaff', 0.6, -6, 9, 8], sunShadow: 0.6,
    points: [
      [-13.6, 2.8, -7.0, '#ff3fa0', 30, 14], [-3.2, 2.8, -7.0, '#ffb04a', 24, 12],
      [5.6, 2.8, -7.0, '#57d8ff', 24, 12], [6.4, 2.6, 7.0, '#c060ff', 26, 13],
    ],
    lamp: '#ff5fb8',
  },
  sunset: {
    bg: '#ff9d7c', fog: ['#f8ad8c', 32, 88], exposure: 0.88, env: 0.42, emissive: 1.08,
    hemi: ['#ffc9ab', '#8c6b74', 0.78], sun: ['#ff8f5e', 2.4, 11, 6, 12], sunShadow: 1.0,
    points: [
      [-13.2, 2.6, -7.4, '#ffd2a0', 20, 11], [0.4, 2.7, 6.4, '#ffc690', 18, 12], [9.8, 2.5, -6.8, '#ffd6b0', 18, 11],
    ],
    lamp: '#ffd2a0',
  },
};

// car / gameplay tuning (metres, seconds)
export const CAR = {
  radius: 0.088, maxSpeed: 2.85, maxReverse: 1.35, accel: 4.6, brake: 8.5, drag: 0.55, coast: 1.5,
  maxSteerLow: 0.9, maxSteerHigh: 0.66, wheelBase: 0.3, wheelR: 0.0258, grip: 9.5, gripDrift: 2.2,
  yawClamp: 4.4,
};

// teal corridor runner carpet (every floor, see blender/gen_arch.py): the car wheels ride on top of it
export const RUNNER = { x0: -12.63, x1: 14.53, z: 0.89, top: 0.024 };

export const STOMP_RADIUS = 0.17;       // foot plant radius vs car centre
export const MAX_HITS = 3;
export const INVULN_TIME = 2.8;
export const ELEVATOR_RADIUS = 1.15;

export const FLOORS = [
  { id: 'B1', short: 'B1', name: '地下一层 · 地下狂欢基地', sub: '改装车库 · 私人影院 · 藏酒窖 · 霓虹健身房 · 街机电玩城 · 地下汤泉 · 甜品工坊', floor: '地下' },
  { id: '1F', short: '1F', name: '一层 · 泳池派对大厅', sub: '水晶玄关 · 环幕客厅 · 开放厨房 · 香槟餐厅 · 池畔酒吧 · 无边泳池露台 · 阳光花房', floor: '一层' },
  { id: '2F', short: '2F', name: '二层 · 名流套房层', sub: '总统主卧 · 高定衣帽间 · 主卫水疗 · 书香书房 · 玫瑰套房 · 海景套房 · 名媛美妆沙龙', floor: '二层' },
  { id: '3F', short: '3F', name: '三层 · 狂欢娱乐层', sub: '主舞池 · KTV 包厢 · 霓虹酒吧 · 雪茄休息室 · 桌球俱乐部 · 网红摄影棚 · 余兴派对厅', floor: '三层' },
  { id: '4F', short: '4F', name: '四层 · 天际水疗花园', sub: '天际酒吧 · 空中花园 · 玻璃花房 · 下午茶廊 · 日落观景台 · 天际无边泳池 · 云端水疗馆', floor: '四层' },
];
