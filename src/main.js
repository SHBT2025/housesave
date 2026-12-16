// 微缩大冒险 · 泳池别墅寻宝 — main runtime: state machine, render loop, rules.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Assets, floorplan } from './game/assets.js';
import { AudioEngine } from './game/audio.js';
import { UI } from './game/ui.js';
import { FloorInstance, planFloor } from './game/floor.js';
import { CarController } from './game/car.js';
import { LaserSystem } from './game/laser.js';
import { sampleStair, STAIR } from './game/stairs.js';
import { insideCabin } from './game/elevator.js';
import { YARD } from './game/yard.js';
import { Outbreak } from './game/outbreak.js';
import { getNav } from './game/nav.js';
import { TARGETS, FLOORS, STOMP_RADIUS, MAX_HITS, CAR, RUNNER } from './game/config.js';

const $ = (id) => document.getElementById(id);
const AUDIO_THEME = { neonNight: 'basement', afternoon: 'poolside', goldenHour: 'goldenHour', nightCity: 'nightCity', sunset: 'sunset' };
const FOUND_KEY = 'tiny-party-found';
const SOUND_KEY = 'tiny-party-sound';
const YAW_WEST = -Math.PI / 2;
const YAW_EAST = Math.PI / 2;

const canvas = $('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.03, 160);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;

const hemi = new THREE.HemisphereLight('#d9eeff', '#d8c4a4', 1.0);
scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff1d6', 2.5);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -6.5; sun.shadow.camera.right = 6.5;
sun.shadow.camera.top = 6.5; sun.shadow.camera.bottom = -6.5;
sun.shadow.camera.near = 1.5; sun.shadow.camera.far = 46;
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun);
scene.add(sun.target);
const sunOff = new THREE.Vector3(-7, 11, 13);

const ui = new UI();
const audio = new AudioEngine();
const assets = new Assets(renderer);
let car = null;
let laser = null;
let outbreak = null;

try { audio.enabled = localStorage.getItem(SOUND_KEY) !== '0'; } catch { audio.enabled = true; }

const state = {
  phase: 'loading',
  floorId: '1F',
  floor: null,
  target: null,
  targetIdx: -1,
  menuTargetIdx: -1,
  hide: null,
  hits: 0,
  elapsed: 0,
  _tick4: -1,
  nearCd: 0,
  hudRoom: '',
  elevHot: false,
  travel: null,
  btnDir: 0,
  btnCd: 0,
  bumpCd: 0,
  yardHint: false,
  poolHint: false,
  _obTxt: null,
  found: loadFound(),
};
const floorCache = {};
const allHides = [];
let floorArr = [];
let globalTime = 0;
let last = performance.now();
let darkFloor = false;

function loadFound() {
  try {
    const a = JSON.parse(localStorage.getItem(FOUND_KEY) || '[]');
    return new Set(Array.isArray(a) ? a.filter((x) => TARGETS.some((t) => t.id === x)) : []);
  } catch { return new Set(); }
}
function saveFound() {
  try { localStorage.setItem(FOUND_KEY, JSON.stringify([...state.found])); } catch { /* ignore */ }
}
function fmtTime(s) {
  const m = Math.floor(s / 60), ss = Math.floor(s % 60);
  return String(m).padStart(2, '0') + ':' + String(ss).padStart(2, '0');
}

function applyTheme(theme) {
  scene.background = new THREE.Color(theme.bg);
  scene.fog = new THREE.Fog(theme.fog[0], theme.fog[1], theme.fog[2]);
  renderer.toneMappingExposure = theme.exposure;
  scene.environmentIntensity = theme.env;
  hemi.color.set(theme.hemi[0]); hemi.groundColor.set(theme.hemi[1]); hemi.intensity = theme.hemi[2];
  sun.color.set(theme.sun[0]); sun.intensity = theme.sun[1];
  sunOff.set(theme.sun[2], theme.sun[3], theme.sun[4]);
  if (sun.shadow && 'intensity' in sun.shadow) sun.shadow.intensity = theme.sunShadow ?? 1;
}

function setPhase(p) {
  state.phase = p;
  document.body.classList.toggle('playing', p === 'playing');
  if (p !== 'playing' && laser) { laser.hide(); laser.setFiring(false); audio.laser(0); }
  if (p !== 'playing' && p !== 'travel' && document.pointerLockElement) {
    try { document.exitPointerLock(); } catch { /* ignore */ }
  }
}

// ---------------------------------------------------------------- floors
// Every floor stays alive (hidden, never rendered) so guests / zombies can walk between
// floors through the real stairwell and the elevator while the player is elsewhere.
function ensureAllFloors() {
  for (const fd of floorplan.floors) {
    if (floorCache[fd.id]) continue;
    const fi = new FloorInstance(scene, assets, fd, {
      onStomp: onWalkerStomp,
      onElevator: onElevatorButton,
      audio,
      onSquash: onSquashInsect,
      elevatorClosed: false,
    });
    fi.group.visible = false;
    scene.remove(fi.group); // stay out of the scene graph while hidden: no matrix / render / shadow work
    floorCache[fd.id] = fi;
  }
  floorArr = floorplan.floors.map((f) => floorCache[f.id]).filter(Boolean);
}

function enterFloor(floorId, opts = {}) {
  const fd = floorplan.floors.find((f) => f.id === floorId);
  let fi = floorCache[floorId];
  if (!fi) {
    fi = new FloorInstance(scene, assets, fd, {
      onStomp: onWalkerStomp,
      onElevator: onElevatorButton,
      audio,
      onSquash: onSquashInsect,
      elevatorClosed: !!opts.fromElevator,
    });
    floorCache[floorId] = fi;
  }
  state.floor = fi;
  state.floorId = floorId;
  for (const f of Object.values(floorCache)) {
    if (f === fi) {
      if (f.group.parent !== scene) scene.add(f.group);
      f.group.visible = true;
    } else {
      if (f.group.parent === scene) scene.remove(f.group);
      f.group.visible = false;
    }
  }
  applyTheme(fi.theme);
  darkFloor = fi.floor.sky === 'neonNight' || fi.floor.sky === 'nightCity';
  if (opts.menu) {
    fi.clearTarget();
    car.group.visible = false;
    return;
  }
  if (opts.fromElevator) car.place(17.96, 0, YAW_WEST);
  else if (opts.stair) car.place(-11.85, -0.53, YAW_EAST);
  else car.place(fi.elevator.x - 1.7, fi.elevator.z, YAW_WEST);
  car.group.visible = true;
  car.setTheme(fi.theme, darkFloor);
  if (state.hide && state.hide.floorId === floorId) fi.setTarget(state.hide);
  else fi.clearTarget();
  state.elevHot = !!opts.fromElevator || insideCabin(car.x, car.z);
  ui.setElevatorHot(state.elevHot);
  ui.setHudFloor(fi.floor.short, fi.floor.name);
  const r0 = fi.roomAt(car.x, car.z);
  state.hudRoom = r0.id;
  ui.setHudRoom(r0.name);
  if (opts.music) audio.startMusic(AUDIO_THEME[fi.floor.sky] || 'poolside');
  if (opts.arrive) {
    audio.ding();
    ui.toast(`已到达 ${fi.floor.short} · ${fi.floor.name}`, false, 2000);
  }
}

// ---------------------------------------------------------------- rounds
function startRound(targetIdx) {
  if (!allHides.length) return;
  let idx = (targetIdx >= 0 && targetIdx < TARGETS.length) ? targetIdx : Math.floor(Math.random() * TARGETS.length);
  if (targetIdx < 0 && idx === state.targetIdx && TARGETS.length > 1) idx = (idx + 1) % TARGETS.length;
  state.targetIdx = idx;
  state.target = TARGETS[idx];
  let hide = allHides[Math.floor(Math.random() * allHides.length)];
  if (allHides.length > 1 && state.hide && hide === state.hide) hide = allHides[(allHides.indexOf(hide) + 1) % allHides.length];
  state.hide = hide;
  state.hits = 0; state.elapsed = 0; state._tick4 = -1;
  state.nearCd = 0; state.btnDir = 0; state.btnCd = 0; state.travel = null;
  state.yardHint = false; state.poolHint = false; state.bumpCd = 0;
  audio.setTempo(1);
  ui.closeModals();
  ui.setHudTarget(state.target);
  ui.setHits(0, false);
  ui.setTimer('00:00');
  ui._lastRadar = '';
  audio.ensure();
  car.resetRound(0, 0, YAW_WEST);
  enterFloor('1F', { music: true });
  outbreak.reset(floorCache);
  state._obTxt = null;
  ui.setOutbreak(null);
  setPhase('playing');
  ui.showScreen('hud');
  ui.toast(`本局目标：${state.target.name}`, false, 2800);
  audio.ding();
}

function goMenu() {
  ui.closeModals();
  audio.engine(0, 0, false, false);
  audio.setTempo(1);
  state.travel = null;
  enterFloor('1F', { menu: true });
  outbreak.reset(floorCache);
  state._obTxt = null;
  ui.setOutbreak(null);
  setPhase('menu');
  ui.showScreen('menu');
  state.menuTargetIdx = -1;
  state.hide = null; state.target = null;
  refreshMenu();
  if (audio.ctx) audio.startMusic('poolside');
}

function refreshMenu() {
  ui.setFoundCount(state.found.size, TARGETS.length);
  ui.selectTarget(-1);
  ui.setPickNote('随机模式：每个目标出现的机会完全相同。');
  ui.setSoundLabel(audio.enabled);
}

function onPickCard(idx) {
  state.menuTargetIdx = state.menuTargetIdx === idx ? -1 : idx;
  ui.selectTarget(state.menuTargetIdx);
  audio.ensure(); audio.ui();
  if (state.menuTargetIdx >= 0) {
    const t = TARGETS[state.menuTargetIdx];
    ui.setPickNote(`已选择：${t.name} — ${t.desc}`);
  } else {
    ui.setPickNote('随机模式：每个目标出现的机会完全相同。');
  }
}

function startSelected() {
  startRound(state.menuTargetIdx >= 0 ? state.menuTargetIdx : -1);
}

function winRound() {
  if (state.phase !== 'playing') return;
  setPhase('win');
  audio.collect(); audio.win();
  audio.setTempo(0.82);
  audio.engine(0.3, 0, false, false);
  state.found.add(state.target.id);
  saveFound();
  ui.markFound(state.target.id);
  ui.setFoundCount(state.found.size, TARGETS.length);
  ui.showWin({
    id: state.target.id,
    sub: state.target.desc,
    time: fmtTime(state.elapsed),
    hits: state.hits,
    place: `${state.hide.floorShort} · ${state.hide.roomName}`,
  });
  ui.confetti();
}

function failRound() {
  if (state.phase !== 'playing') return;
  setPhase('fail');
  audio.fail();
  audio.setTempo(0.72);
  audio.engine(0, 0, false, false);
  const hf = FLOORS.find((f) => f.id === state.hide.floorId);
  ui.showFail({
    sub: `派对上的宾客、那只橘猫，还有 2 分钟后爆发的丧尸危机都可能要了小车的老命…… 下次记得绕开脚下的宾客和橘猫；丧尸有 10 格血，激光只烧脑袋有效：每秒 5 格、照满 2 秒爆头，只点一下也会掉 1 格。目标「${state.target.name}」藏在 ${state.hide.roomName}。`,
    time: fmtTime(state.elapsed),
    target: state.target.name,
    floor: hf ? hf.name : state.hide.floorName,
  });
}

function registerHit(nx, nz, cause = 'stomp') {
  state.hits++;
  car.applyHit(nx, nz);
  ui.setHits(state.hits);
  ui.hitFlash();
  audio.squash();
  if (state.hits >= MAX_HITS) failRound();
  else if (cause === 'cat') ui.toast(`被橘猫一巴掌拍飞了！还能再被拍 ${MAX_HITS - state.hits} 次`, true, 2600);
  else if (cause === 'zombie') ui.toast(`被丧尸扑咬了！还能再被咬 ${MAX_HITS - state.hits} 次`, true, 2600);
  else ui.toast(`被踩扁了！还能再被踩 ${MAX_HITS - state.hits} 次`, true, 2400);
}

// survival ending: all 1000 insects cleared while at least one living guest is still on their feet
function swarmWinRound(live) {
  if (state.phase !== 'playing') return;
  setPhase('win');
  audio.collect(); audio.win();
  audio.setTempo(0.82);
  audio.engine(0.3, 0, false, false);
  ui.showSurvive({
    sub: `1000 只丧尸虫全部清除，还有 ${live} 位宾客活着！虫子太小伤不到小车，只会啃尸体、爬楼梯找活人咬；清光虫群并且至少保住一位活人，就是生存胜利。`,
    time: fmtTime(state.elapsed),
    hits: state.hits,
    live,
  });
  ui.confetti('confetti-s');
}

function swarmFailRound() {
  if (state.phase !== 'playing') return;
  setPhase('fail');
  audio.fail();
  audio.setTempo(0.72);
  audio.engine(0, 0, false, false);
  const hf = FLOORS.find((f) => f.id === state.hide.floorId);
  ui.showFail({
    sub: `最后一位活人也被虫子咬倒了…… 虫群会啃食尸体、顺着楼梯一层层搜活人，用激光和车轮清掉它们，别让 1000 只虫子把所有人都咬光。目标「${state.target.name}」藏在 ${state.hide.roomName}。`,
    time: fmtTime(state.elapsed),
    target: state.target.name,
    floor: hf ? hf.name : state.hide.floorName,
  });
}

function onWalkerStomp(fx, fz, gu) {
  if (gu && gu.floorId !== state.floorId) return; // footsteps on hidden floors are silent for the player
  const dx = car.x - fx, dz = car.z - fz;
  const d = Math.hypot(dx, dz);
  if (audio.ctx && d < 1.3) audio.step(Math.min(1, 1.5 - d * 1.1) * 0.85);
  if (state.phase !== 'playing') return;
  if (d < STOMP_RADIUS && car.invuln <= 0 && car.squashT < 0) {
    let nx = dx / (d || 1), nz = dz / (d || 1);
    if (d < 1e-3) { const a = Math.random() * Math.PI * 2; nx = Math.cos(a); nz = Math.sin(a); }
    registerHit(nx, nz, 'stomp');
  }
}

function onPoolHazard() {
  car.place(car.safe.x, car.safe.z, car.safe.yaw);
  car.shake = Math.max(car.shake, 0.6);
  audio.bump(0.7);
  ui.toast('扑通！小车掉进泳池，已被捞回岸边', false, 2200);
}

function onCatCatch(nx, nz) {
  if (state.phase !== 'playing') return;
  if (car.invuln > 0 || car.squashT >= 0) { car.shake = Math.max(car.shake, 0.35); return; }
  registerHit(nx, nz, 'cat');
}

function onSquashInsect(ins, method, count) {
  if (state.phase !== 'playing') return;
  const how = method === 'laser' ? '激光烤焦' : '碾爆';
  ui.toast(`${how}了一只${ins.label}！（${count}/11）`, false, 1600);
}

// ---------------------------------------------------------------- elevator / stairs travel
function onElevatorButton(dir) {
  const fi = state.floor;
  if (!fi || state.phase !== 'playing') return 'away';
  audio.ensure();
  const idx = fi.floor.index | 0;
  const ni = idx + dir;
  if (ni < 0) { ui.toast('已经是最底层 B1 了', false, 1800); return 'bottom'; }
  if (ni > 4) { ui.toast('已经是最高层 4F 了', false, 1800); return 'top'; }
  if (!insideCabin(car.x, car.z)) {
    ui.toast('先把小车开进电梯轿厢，再对准轿厢内壁的 ▲ / ▼ 按钮发射激光', false, 2600);
    return 'away';
  }
  startTravel('elevator', ni);
  return 'ok';
}

function startTravel(kind, targetIndex) {
  const fi = state.floor;
  state.travel = { kind, toId: FLOORS[targetIndex].id, t: 0, step: 0 };
  state.btnDir = 0;
  setPhase('travel');
  audio.engine(0, 0, false, false);
  for (const k in keys) keys[k] = false;
  touch.active = false; touch.tx = 0; touch.ty = 0; touch.drift = false;
  if (kind === 'elevator') { audio.elevDoor(); fi.elevObj.beginClose(); }
}

function checkStairTrigger(fi) {
  const idx = fi.floor.index | 0;
  if (idx < 4 && car.surf === 'T' && car.x > STAIR.x1 + 0.42 && car.z < -0.08) return idx + 1;
  if (idx >= 1 && car.surf === 'E' && car.x > -12.95 && car.z > 0.08) return idx - 1;
  return -1;
}

function stepTravel(dt) {
  const tr = state.travel;
  if (!tr) { setPhase('playing'); last = performance.now(); return; }
  const fi = state.floor;
  tr.t += dt;
  if (fi) {
    fi.elevObj.update(dt, globalTime);
    fi.stairs.update(dt, globalTime);
    fi.fx.speech.update(dt);
    fi.fx.particles.update(dt);
  }
  if (tr.kind === 'elevator') {
    if (tr.step === 0 && tr.t >= 0.62) { tr.step = 1; audio.ding(); ui.fade(true); }
    if (tr.step === 1 && tr.t >= 1.08) {
      tr.step = 2;
      enterFloor(tr.toId, { music: true, fromElevator: true });
      const nf = state.floor;
      nf.elevObj.setTravel(0);
      nf.elevObj.openDoors();
      audio.elevDoor();
    }
    if (tr.step === 2 && tr.t >= 1.26) {
      ui.fade(false);
      const nf = state.floor;
      ui.toast(`已到达 ${nf.floor.short} · ${nf.floor.name}`, false, 2000);
      state.travel = null;
      state.elevHot = true;
      ui.setElevatorHot(true);
      setPhase('playing');
      last = performance.now();
    }
  } else {
    if (tr.step === 0 && tr.t >= 0.04) { tr.step = 1; ui.fade(true); }
    if (tr.step === 1 && tr.t >= 0.2) {
      tr.step = 2;
      enterFloor(tr.toId, { music: true, stair: true });
      audio.floorChange();
    }
    if (tr.step === 2 && tr.t >= 0.36) {
      ui.fade(false);
      ui.toast(`已到达 ${state.floor.floor.short} · ${state.floor.floor.name}`, false, 1800);
      state.travel = null;
      setPhase('playing');
      last = performance.now();
    }
  }
}

// ---------------------------------------------------------------- interactions
function collideFeet(fi) {
  const R = CAR.radius + 0.006;
  let moved = false;
  for (const gu of fi.guests) {
    const feet = gu.feetWorld();
    if (!feet) continue;
    const lifted = gu.react && gu.react.type === 'ouch' ? gu.react.side : 0;
    for (const f of feet) {
      if (lifted && f.side === lifted) continue;
      let dx = car.x - f.x, dz = car.z - f.z;
      const rr = R + f.r;
      const d2 = dx * dx + dz * dz;
      if (d2 >= rr * rr) continue;
      let d = Math.sqrt(d2);
      if (d < 1e-4) { dx = Math.sin(car.yaw); dz = Math.cos(car.yaw); d = 1; }
      const nx = dx / d, nz = dz / d;
      car.x += nx * (rr - d); car.z += nz * (rr - d);
      moved = true;
      const impact = car.bounceSoft(nx, nz, 1.35);
      if (impact > 0.25) car.shake = Math.max(car.shake, Math.min(0.65, 0.22 + impact * 0.22));
      if (impact > 0.05) {
        const said = gu.ouch(f.side, nx, nz);
        if (said || state.bumpCd <= 0) {
          state.bumpCd = 0.3;
          audio.bump(Math.min(0.8, 0.3 + impact * 0.25));
        }
        if (said) {
          audio.ouch();
          const hp = gu.headPos();
          const lines = ['哎哟！', '哎呀！', '好痛！', '哎哟喂！', '什么东西？', '谁撞我！'];
          fi.fx.speech.say(lines[(Math.random() * lines.length) | 0], hp.x, hp.y + 0.08, hp.z, { scale: 1.08, border: '#ff9a3c', dur: 1.35 });
        }
      }
    }
  }
  if (moved) car._sync();
}

function doPress(fi, dir) {
  audio.btn();
  const p = fi.elevObj.buttons.find((b) => b.dir === dir);
  if (p) fi.fx.particles.burst(p.pos.x, p.pos.y, p.pos.z, { count: 5, color: '#ffe27a', color2: '#8bfff0', size: 0.012, spread: 0.6, up: 0.8, life: 0.3 });
  fi.elevObj.press(dir);
}

function onBeamHit(dt, hit, fi) {
  if (state.phase !== 'playing') return;
  if (hit.type === 'zombie' || hit.type === 'swarm') {
    if (outbreak) outbreak.onBeamHit(dt, hit);
    return;
  }
  if (hit.type === 'button') {
    const b = hit.ref;
    if (state.btnDir === b.dir) {
      state.btnCd -= dt;
      if (state.btnCd > 0) return;
    }
    state.btnDir = b.dir;
    state.btnCd = 0.55;
    doPress(fi, b.dir);
    return;
  }
  if (hit.type === 'guest') {
    const gu = hit.ref;
    gu.heat += dt;
    if (gu.heat > 0.14) {
      gu.heat = 0;
      if (gu.burn()) {
        const hp = gu.headPos();
        const lines = ['好烫！', '哎哟烫！', '烫烫烫！', '谁拿激光照我！', '嘶——好烫！'];
        fi.fx.speech.say(lines[(Math.random() * lines.length) | 0], hp.x, hp.y + 0.08, hp.z, { scale: 1.08, border: '#ff5a3c', dur: 1.25 });
        fi.fx.particles.burst(hit.point.x, hit.point.y, hit.point.z, { count: 8, color: '#ffb347', color2: '#ffe27a', size: 0.018, spread: 0.8, up: 1.1, life: 0.4 });
        audio.sizzle();
      }
      gu.heat = 0;
    }
    return;
  }
  if (hit.type === 'insect') {
    const ins = hit.ref;
    ins.heat += dt;
    if (ins.heat > 0.1 && fi.yard) fi.yard.squash(ins, 'laser');
    return;
  }
  if (hit.type === 'cat') {
    const cat = hit.ref;
    cat.heat += dt;
    if (cat.heat > 0.16) {
      cat.heat = 0;
      if (cat.stun()) {
        const hx = cat.x + Math.sin(cat.yaw) * 0.34, hz = cat.z + Math.cos(cat.yaw) * 0.34;
        fi.fx.speech.say('喵嗷！！', hx, 0.72, hz, { scale: 1.25, border: '#ff7a3c', dur: 1.15 });
        fi.fx.particles.burst(hit.point.x, hit.point.y, hit.point.z, { count: 12, color: '#ffb347', color2: '#ff7a3c', size: 0.022, spread: 1.0, up: 1.3, life: 0.5 });
        audio.hiss();
      }
    }
    return;
  }
}

function updateLaser(dt, fi) {
  laser.active = true;
  laser.update(dt, globalTime, {
    carX: car.x, carZ: car.z, carYaw: car.yaw, groundY: car.y,
    resolve: (ray) => fi.resolveLaser(ray, 14),
    onBeam: (d, hit) => onBeamHit(d, hit, fi),
  });
  const on = laser.firing && laser.heat > 0.05;
  audio.laser(on ? Math.min(1, 0.35 + laser.heat * 0.65) : 0);
  if (!on || !laser.hit || laser.hit.type !== 'button') state.btnDir = 0;
  for (const gu of fi.guests) if (gu.heat > 0) gu.heat = Math.max(0, gu.heat - dt * 0.6);
  if (fi.yard) {
    const y = fi.yard;
    for (const ins of y.insects) if (ins.alive && ins.heat > 0) ins.heat = Math.max(0, ins.heat - dt * 0.6);
    if (y.cat.heat > 0 && !(laser.firing && laser.hit && laser.hit.type === 'cat')) y.cat.heat = Math.max(0, y.cat.heat - dt * 0.5);
  }
}

// ---------------------------------------------------------------- modals
function pauseGame() {
  if (state.phase !== 'playing') return;
  setPhase('paused');
  ui.openModal('pause');
  audio.engine(0, 0, false, false);
  audio.ui();
}
function resumeGame() {
  if (state.phase !== 'paused') return;
  ui.closeModals();
  setPhase('playing');
  lockPointer();
  last = performance.now();
}

function toggleSound() {
  audio.enabled = !audio.enabled;
  if (audio.ctx) audio.setEnabled(audio.enabled);
  try { localStorage.setItem(SOUND_KEY, audio.enabled ? '1' : '0'); } catch { /* ignore */ }
  ui.setSoundLabel(audio.enabled);
  if (audio.enabled) audio.ui();
}

// ---------------------------------------------------------------- per-frame
function updateRadar(fi, targetDist, sameFloor) {
  const cy = car.camYaw;
  const fx = Math.sin(cy), fz = Math.cos(cy);
  const rx = -Math.cos(cy), rz = Math.sin(cy);
  let tx, tz;
  if (sameFloor) { tx = state.hide.x; tz = state.hide.z; }
  else { tx = fi.elevator.x; tz = fi.elevator.z; }
  const dx = tx - car.x, dz = tz - car.z;
  const deg = Math.atan2(dx * rx + dz * rz, dx * fx + dz * fz) * 180 / Math.PI;
  if (sameFloor) {
    const near = targetDist < 3.6;
    let hint;
    if (near) hint = '就在附近，仔细找！';
    else if (targetDist < 10) hint = `在 ${state.hide.roomName} 附近`;
    else hint = '同一层 · 跟着箭头走';
    ui.setRadar(deg, targetDist.toFixed(1) + ' m', hint, near ? 'near' : '');
  } else {
    const hf = FLOORS.find((f) => f.id === state.hide.floorId);
    const fl = hf ? hf.name.split(' · ')[0] : '其他楼层';
    ui.setRadar(deg, (hf ? hf.short : '?') + ' 层', `目标在${fl} · 坐电梯或走楼梯`, 'other');
  }
}

// stair ramps first; otherwise the car rides on top of the teal corridor runner instead of sinking into it
function sampleSurface(x, z, y, floorIndex) {
  const s = sampleStair(x, z, y, floorIndex);
  if (s) return s;
  if (x >= RUNNER.x0 && x <= RUNNER.x1 && Math.abs(z) <= RUNNER.z && Math.abs(y - RUNNER.top) < 0.07) {
    return { y: RUNNER.top, slope: 0, surf: 'runner' };
  }
  return null;
}

function stepPlaying(gdt, dtRaw) {
  const fi = state.floor;
  const cs = fi.cs;
  state.bumpCd = Math.max(0, state.bumpCd - gdt);
  const input = readInput();
  const bump = car.update(gdt, globalTime, input, {
    cs, audio,
    surface: (x, z, y) => sampleSurface(x, z, y, fi.floor.index | 0),
  });
  if (bump > 0.14) audio.bump(bump);

  if (car.inPool(fi.floor.pools)) onPoolHazard();
  else car.markSafe();

  // guest feet are solid: bump, say ouch, lift the foot (never drive through them)
  collideFeet(fi);

  // stair portals
  const stairTo = checkStairTrigger(fi);
  if (stairTo >= 0) { startTravel('stair', stairTo); return; }

  const atElev = insideCabin(car.x, car.z);
  if (atElev !== state.elevHot) { state.elevHot = atElev; ui.setElevatorHot(atElev); fi.elevObj.setHot(atElev); }

  let targetDist = 99;
  const sameFloor = !!(state.hide && state.hide.floorId === fi.floor.id);
  if (sameFloor) {
    targetDist = Math.hypot(car.x - state.hide.x, car.z - state.hide.z);
    if (targetDist < 0.27) { winRound(); return; }
    state.nearCd -= gdt;
    if (targetDist < 3.6 && state.nearCd <= 0) { audio.near(); state.nearCd = 1.9; }
  }

  car.updateCamera(camera, dtRaw, globalTime, cs);
  sun.position.set(car.x + sunOff.x, sunOff.y, car.z + sunOff.z);
  sun.target.position.set(car.x, 0, car.z);
  sun.target.updateMatrixWorld();

  let yardCtx = null;
  if (fi.yard) {
    const inYard = car.z > YARD.z0 - 0.06;
    if (inYard && !state.yardHint) {
      state.yardHint = true;
      if (outbreak && outbreak.guardian) ui.toast('后院花园：橘猫现在是你的无敌战友，专心对付虫子和丧尸吧！', false, 3200);
      else ui.toast('后院花园：小心那只橘猫！它比派对上的宾客难缠多了', true, 3200);
    }
    yardCtx = {
      car: { x: car.x, z: car.z, vx: car.vx, vz: car.vz, y: car.y },
      say: (x, y, z, text, o) => { fi.fx.speech.say(text, x, y, z, o); },
      callbacks: {
        onCatch: onCatCatch,
        onPounce: () => { if (audio.ctx) audio.whoosh(); },
      },
    };
  }

  // outbreak simulation spans all floors and keeps running even while the player is on another floor
  const fi1 = floorCache['1F'];
  if (outbreak && fi1) {
    outbreak.update(gdt, globalTime, {
      fi: fi1,
      floors: floorCache,
      floorList: floorArr,
      elapsed: state.elapsed,
      carFloorId: state.floorId,
      onFloor: state.floorId === '1F',
      car: { x: car.x, z: car.z, y: car.y, invuln: car.invuln, squashT: car.squashT, yaw: car.yaw, vx: car.vx, vz: car.vz },
      camera,
      toast: (m, d, ms) => ui.toast(m, d, ms),
      hitCar: (nx, nz, cause) => { if (state.phase === 'playing') registerHit(nx, nz, cause); },
      onSwarmEnd: (res) => {
        if (state.phase !== 'playing') return;
        if (res.win) swarmWinRound(res.live); else swarmFailRound();
      },
      audio,
    });
    if (state.phase !== 'playing') return;
    // merge after the outbreak tick so a same-frame guardian switch reaches this frame's cat update
    if (yardCtx) Object.assign(yardCtx, outbreak.catCtx());
  }

  updateLaser(gdt, fi);

  // hidden floors tick their cosmetic animation at ~20 Hz (they are not rendered; movement / AI runs at full
  // rate inside outbreak.update above); the cat on a hidden 1F keeps guarding / hunting rats
  state._hidAcc = (state._hidAcc || 0) + gdt;
  let hidDt = 0;
  if (state._hidAcc >= 0.05) { hidDt = state._hidAcc; state._hidAcc = 0; }
  const cc = outbreak ? outbreak.catCtx() : { guardian: false, prey: null, grid: null, nav: null, onKillRat: null };
  const hiddenYard = { car: null, callbacks: {}, guardian: cc.guardian, prey: cc.prey, grid: cc.grid, nav: cc.nav, onKillRat: cc.onKillRat };
  for (const f of floorArr) {
    if (f === fi) f.update(gdt, globalTime, { targetDist, yard: yardCtx });
    else if (hidDt > 0) {
      if (f.yard) f.update(hidDt, globalTime, { targetDist: 99, yard: hiddenYard });
      else f.update(hidDt, globalTime, { targetDist: 99 });
    }
  }
  if (state.phase !== 'playing') return;

  const obTxt = outbreak ? outbreak.summary() : null;
  if (obTxt !== state._obTxt) { state._obTxt = obTxt; ui.setOutbreak(obTxt); }

  updateRadar(fi, targetDist, sameFloor);

  const room = fi.roomAt(car.x, car.z);
  if (room.id !== state.hudRoom) {
    state.hudRoom = room.id;
    ui.setHudRoom(room.name);
    if (room.id === 'pool_terrace' && !state.poolHint) {
      state.poolHint = true;
      ui.toast('泳池后面的玻璃门通向院子 →', false, 2600);
    }
  }

  state.elapsed += gdt;
  const t4 = Math.floor(state.elapsed * 4);
  if (t4 !== state._tick4) { state._tick4 = t4; ui.setTimer(fmtTime(state.elapsed)); }
}

function stepAfter(gdt) {
  const fi = state.floor;
  if (!fi) return;
  fi.update(gdt, globalTime, { targetDist: 99 });
  car.updateCamera(camera, gdt, globalTime, fi.cs);
  sun.position.set(car.x + sunOff.x, sunOff.y, car.z + sunOff.z);
  sun.target.position.set(car.x, 0, car.z);
  sun.target.updateMatrixWorld();
}

function frame(now) {
  requestAnimationFrame(frame);
  const dtRaw = Math.min(0.05, Math.max(0.0001, (now - last) / 1000));
  last = now;
  globalTime += dtRaw;
  const ph = state.phase;
  if (ph === 'loading') return;

  if (ph === 'menu') {
    const fi = state.floor;
    if (fi) {
      fi.update(dtRaw, globalTime, { targetDist: 99 });
      camera.position.set(15.2 + Math.sin(globalTime * 0.15) * 0.9, 1.32 + Math.sin(globalTime * 0.21) * 0.14, 0.15 + Math.sin(globalTime * 0.11) * 0.55);
      camera.lookAt(-6, 0.82, -0.2);
      sun.position.set(sunOff.x, sunOff.y, sunOff.z);
      sun.target.position.set(0, 0, 0);
      sun.target.updateMatrixWorld();
    }
    renderer.render(scene, camera);
    return;
  }
  if (ph === 'paused' || ph === 'elevator' || ph === 'switching') {
    renderer.render(scene, camera);
    return;
  }
  if (ph === 'travel') {
    stepTravel(dtRaw);
    renderer.render(scene, camera);
    return;
  }
  if (ph === 'playing') {
    stepPlaying(dtRaw, dtRaw);
  } else {
    stepAfter(dtRaw * 0.3);
  }
  renderer.render(scene, camera);
}

// ---------------------------------------------------------------- input
const keys = {};
const touch = { active: false, tx: 0, ty: 0, drift: false };
const canvasRect = { left: 0, top: 0, width: 1, height: 1 };
function refreshRect() {
  const r = canvas.getBoundingClientRect();
  canvasRect.left = r.left; canvasRect.top = r.top; canvasRect.width = r.width; canvasRect.height = r.height;
}
refreshRect();

// tank-style camera: the mouse turns the view (pointer lock while playing), WASD only drives the car
function lockPointer() {
  if (state.phase !== 'playing') return;
  if (document.pointerLockElement === canvas) return;
  if (!canvas.requestPointerLock) return;
  try {
    const p = canvas.requestPointerLock();
    if (p && p.catch) p.catch(() => {});
  } catch { /* ignore */ }
}
const mouseLook = { active: false };
const touchLook = { pid: null, x: 0, y: 0, moved: 0 };

function readInput() {
  let fwd = (keys.KeyW || keys.ArrowUp) ? 1 : 0;
  let back = (keys.KeyS || keys.ArrowDown) ? 1 : 0;
  let steer = ((keys.KeyA || keys.ArrowLeft) ? 1 : 0) - ((keys.KeyD || keys.ArrowRight) ? 1 : 0);
  let drift = !!(keys.Space || keys.ShiftLeft || keys.ShiftRight);
  if (touch.active) {
    fwd = Math.max(fwd, Math.max(0, -touch.ty));
    back = Math.max(back, Math.max(0, touch.ty));
    if (Math.abs(touch.tx) > 0.1) steer = -touch.tx;
  }
  if (touch.drift) drift = true;
  return { fwd, back, steer, drift };
}

function unlockAudio() {
  audio.ensure();
  if (state.phase === 'menu' && audio.ctx && !audio.timer && audio.enabled) audio.startMusic('poolside');
}

window.addEventListener('keydown', (e) => {
  keys[e.code] = true;
  if (e.repeat) return;
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code) && state.phase === 'playing') e.preventDefault();
  unlockAudio();
  if (e.code === 'Escape' || e.code === 'KeyP') {
    if (state.phase === 'playing') pauseGame();
    else if (state.phase === 'paused') resumeGame();
    else if (ui.isOpen('help')) ui.closeModals();
  } else if (e.code === 'KeyM') {
    toggleSound();
  } else if (e.code === 'KeyR' && state.phase === 'playing') {
    car.place(car.safe.x, car.safe.z, car.safe.yaw);
    ui.toast('已回到安全位置', false, 1300);
  } else if (e.code === 'Enter') {
    if (state.phase === 'menu' && !ui.isOpen('help')) startSelected();
    else if (state.phase === 'win') startRound(-1);
    else if (state.phase === 'fail') startRound(state.targetIdx);
  }
});
window.addEventListener('keyup', (e) => { keys[e.code] = false; });
window.addEventListener('blur', () => { for (const k in keys) keys[k] = false; if (laser) laser.setFiring(false); });
window.addEventListener('pointerdown', unlockAudio);

// mouse turns the camera like a tank turret; the crosshair stays in the centre of the screen
window.addEventListener('pointermove', (e) => {
  if (e.pointerType === 'touch') {
    if (touchLook.pid === e.pointerId && state.phase === 'playing' && car) {
      const dx = e.clientX - touchLook.x, dy = e.clientY - touchLook.y;
      touchLook.x = e.clientX; touchLook.y = e.clientY;
      touchLook.moved += Math.abs(dx) + Math.abs(dy);
      car.look(dx * 2.1, dy * 2.1);
    }
    return;
  }
  if (state.phase !== 'playing' || !car) return;
  const locked = document.pointerLockElement === canvas;
  if (!locked && e.target !== canvas && e.target !== document.body && e.target !== document.documentElement) return;
  const dx = e.movementX || 0, dy = e.movementY || 0;
  if (dx || dy) car.look(dx, dy);
});
window.addEventListener('pointerdown', (e) => {
  if (e.pointerType === 'touch') {
    if (e.target !== canvas || state.phase !== 'playing' || !laser) return;
    touchLook.pid = e.pointerId; touchLook.x = e.clientX; touchLook.y = e.clientY; touchLook.moved = 0;
    laser.setFiring(true);
    return;
  }
  if (e.button !== 0 || e.target !== canvas) return;
  if (state.phase !== 'playing' || !laser) return;
  lockPointer();
  laser.setFiring(true);
});
window.addEventListener('pointerup', (e) => {
  if (e.pointerType === 'touch') { if (touchLook.pid === e.pointerId) { touchLook.pid = null; if (laser) laser.setFiring(false); } return; }
  if (e.button === 0 && laser) laser.setFiring(false);
});
window.addEventListener('pointercancel', (e) => {
  if (e.pointerType === 'touch') { touchLook.pid = null; }
  if (laser) laser.setFiring(false);
});
canvas.addEventListener('contextmenu', (e) => e.preventDefault());
document.addEventListener('pointerlockchange', () => {
  if (document.pointerLockElement !== canvas && state.phase === 'playing') pauseGame();
});
document.addEventListener('pointerlockerror', () => { /* ignore: fallback drag-look still works */ });

window.addEventListener('wheel', (e) => {
  if (state.phase === 'playing') { car.setZoom(e.deltaY); e.preventDefault(); }
}, { passive: false });

window.addEventListener('resize', () => {
  renderer.setSize(window.innerWidth, window.innerHeight);
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  refreshRect();
});

function setupTouch() {
  if (('ontouchstart' in window) || navigator.maxTouchPoints > 0) document.body.classList.add('touch');
  const stick = $('stick'), knob = $('stick-knob'), db = $('touch-drift');
  let pid = null, cx = 0, cy = 0;
  const move = (e) => {
    if (pid === null) return;
    let dx = e.clientX - cx, dy = e.clientY - cy;
    const max = 44, len = Math.hypot(dx, dy);
    if (len > max) { dx *= max / len; dy *= max / len; }
    knob.style.transform = `translate(${dx}px, ${dy}px)`;
    touch.tx = dx / max; touch.ty = dy / max;
  };
  const end = () => {
    if (pid === null) return;
    pid = null; touch.active = false; touch.tx = 0; touch.ty = 0;
    knob.style.transform = 'translate(0px, 0px)';
  };
  if (stick) {
    stick.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      const r = stick.getBoundingClientRect();
      cx = r.left + r.width / 2; cy = r.top + r.height / 2;
      pid = e.pointerId; touch.active = true;
      try { stick.setPointerCapture(pid); } catch { /* ignore */ }
      move(e);
    });
    stick.addEventListener('pointermove', move);
    stick.addEventListener('pointerup', end);
    stick.addEventListener('pointercancel', end);
  }
  if (db) {
    db.addEventListener('pointerdown', (e) => { e.preventDefault(); touch.drift = true; try { db.setPointerCapture(e.pointerId); } catch { /* ignore */ } });
    const dEnd = () => { touch.drift = false; };
    db.addEventListener('pointerup', dEnd);
    db.addEventListener('pointercancel', dEnd);
  }
}

// ---------------------------------------------------------------- buttons
function bindButtons() {
  $('btn-random').addEventListener('click', () => { audio.ensure(); audio.ui(); startRound(-1); });
  $('btn-start').addEventListener('click', () => { audio.ensure(); audio.ui(); startSelected(); });
  $('btn-help').addEventListener('click', () => { audio.ensure(); audio.ui(); ui.openModal('help'); });
  $('btn-help-close').addEventListener('click', () => { audio.ui(); ui.closeModals(); });
  $('btn-sound').addEventListener('click', toggleSound);
  $('btn-pause').addEventListener('click', () => { audio.ensure(); pauseGame(); });
  $('btn-resume').addEventListener('click', () => { audio.ui(); resumeGame(); });
  $('btn-restart').addEventListener('click', () => { audio.ui(); startRound(state.targetIdx >= 0 ? state.targetIdx : -1); });
  $('btn-pause-change').addEventListener('click', () => { audio.ui(); goMenu(); });
  $('btn-pause-menu').addEventListener('click', () => { audio.ui(); goMenu(); });
  $('btn-win-again').addEventListener('click', () => { audio.ui(); startRound(-1); });
  $('btn-win-change').addEventListener('click', () => { audio.ui(); goMenu(); });
  $('btn-win-menu').addEventListener('click', () => { audio.ui(); goMenu(); });
  $('btn-fail-retry').addEventListener('click', () => { audio.ui(); startRound(state.targetIdx); });
  $('btn-fail-change').addEventListener('click', () => { audio.ui(); goMenu(); });
  $('btn-fail-menu').addEventListener('click', () => { audio.ui(); goMenu(); });
  $('btn-survive-again').addEventListener('click', () => { audio.ui(); startRound(-1); });
  $('btn-survive-menu').addEventListener('click', () => { audio.ui(); goMenu(); });
}

// ---------------------------------------------------------------- boot
async function init() {
  setupTouch();
  bindButtons();
  ui.showScreen('loading');
  ui.setLoading(0.01, '正在装配别墅…');
  await assets.load((frac, label) => ui.setLoading(0.02 + frac * 0.96, label));

  // plan every floor once (cheap, no meshes) to collect all hide spots
  for (const f of floorplan.floors) {
    const plan = planFloor(f);
    for (const h of plan.hides) allHides.push(h);
  }

  car = new CarController(scene, assets);
  car.group.visible = false;
  laser = new LaserSystem(car.group, scene, camera);
  outbreak = new Outbreak();
  ensureAllFloors();
  ui.buildTargets(TARGETS, state.found, onPickCard);

  // menu background: 1F corridor
  enterFloor('1F', { menu: true });
  setPhase('menu');
  refreshMenu();
  ui.setLoading(1, '准备就绪');
  ui.showScreen('menu');

  window.__game = {
    state, car, laser, scene, camera, renderer, assets, allHides, floors: floorCache, floorplan, TARGETS, outbreak,
    startRound, goMenu, winRound, failRound, swarmWinRound, swarmFailRound, registerHit, pressButton: (dir) => state.floor && state.floor.elevObj.press(dir),
    insideCabin: (x, z) => insideCabin(x != null ? x : car.x, z != null ? z : car.z),
    switchTo(floorId) {
      ui.closeModals();
      state.travel = null;
      enterFloor(floorId, { music: true });
      setPhase('playing');
      ui.showScreen('hud');
      last = performance.now();
    },
    teleport(x, z, yaw, y = 0) { car.place(x, z, yaw != null ? yaw : car.yaw, y); },
    navOf: (floorId, r) => (floorCache[floorId] ? getNav(floorCache[floorId], r == null ? 0.2 : r) : null),
  };

  last = performance.now();
  requestAnimationFrame(frame);
}

init().catch((err) => {
  console.error(err);
  const l = $('load-label');
  if (l) l.textContent = '加载失败：' + (err && err.message ? err.message : err);
});
