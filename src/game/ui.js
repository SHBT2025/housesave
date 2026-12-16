// DOM UI helper: screens, HUD widgets, modals, target picker, confetti.
import { thumbUrl } from './assets.js';

const $ = (id) => document.getElementById(id);
const MODALS = ['pause', 'win', 'fail', 'survive', 'help'];

export class UI {
  constructor() {
    this.el = {
      loading: $('loading'), loadFill: $('load-fill'), loadLabel: $('load-label'), loadPct: $('load-pct'),
      menu: $('menu'), foundChip: $('found-chip'), grid: $('target-grid'), pickNote: $('pick-note'), btnSound: $('btn-sound'),
      hud: $('hud'), hudImg: $('hud-target-img'), hudName: $('hud-target-name'),
      radar: document.querySelector('.hud-radar'), radarArrow: $('radar-arrow'), radarDist: $('radar-dist'), radarHint: $('radar-hint'),
      hudFloor: $('hud-floor'), hudFloorName: $('hud-floor-name'), hudRoom: $('hud-room'),
      hudHits: $('hud-hits'), hitCars: Array.from(document.querySelectorAll('.hit-car')),
      hudTimer: $('hud-timer'), hudToast: $('hud-toast'), hudElev: $('hud-elevator'), hudOutbreak: $('hud-outbreak'), hitFlash: $('hit-flash'),
      flash: $('flash'), confetti: $('confetti'),
      winImg: $('win-img'), winSub: $('win-sub'), winTime: $('win-time'), winHits: $('win-hits'), winPlace: $('win-place'),
      failSub: $('fail-sub'), failTime: $('fail-time'), failTarget: $('fail-target'), failFloor: $('fail-floor'),
      surviveSub: $('survive-sub'), surviveTime: $('survive-time'), surviveHits: $('survive-hits'), surviveLive: $('survive-live'),
      confettiS: $('confetti-s'),
    };
    this._toastT = 0;
    this._lastRadar = '';
    this._cards = [];
  }

  showScreen(name) {
    for (const id of ['loading', 'menu', 'hud']) {
      const n = $(id);
      if (n) n.classList.toggle('show', id === name);
    }
  }

  setLoading(frac, label) {
    const pct = Math.round(Math.max(0, Math.min(1, frac)) * 100);
    this.el.loadFill.style.width = pct + '%';
    this.el.loadPct.textContent = pct + '%';
    if (label) this.el.loadLabel.textContent = label;
  }

  buildTargets(targets, foundSet, onPick) {
    this.el.grid.innerHTML = '';
    this._cards = targets.map((t, i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'tcard' + (foundSet.has(t.id) ? ' found' : '');
      b.dataset.id = t.id;
      b.innerHTML = `<img src="${thumbUrl(t.id)}" alt="${t.name}" loading="lazy" draggable="false"><span class="tcard-name">${t.name}</span><span class="tcard-badge">已找到</span>`;
      b.addEventListener('click', () => onPick(i));
      this.el.grid.appendChild(b);
      return b;
    });
  }

  markFound(id) {
    for (const c of this._cards) if (c.dataset.id === id) c.classList.add('found');
  }

  selectTarget(idx) {
    this._cards.forEach((c, i) => c.classList.toggle('sel', i === idx));
  }

  setFoundCount(n, total) {
    this.el.foundChip.textContent = `已找到 ${n} / ${total}`;
  }

  setPickNote(text) {
    this.el.pickNote.textContent = text;
  }

  setSoundLabel(on) {
    this.el.btnSound.textContent = on ? '声音：开' : '声音：关';
  }

  setHudTarget(t) {
    this.el.hudImg.src = thumbUrl(t.id);
    this.el.hudName.textContent = t.name;
  }

  setHudFloor(short, name) {
    this.el.hudFloor.textContent = short;
    this.el.hudFloorName.textContent = name;
  }

  setHudRoom(name) {
    if (this._room !== name) { this._room = name; this.el.hudRoom.textContent = name; }
  }

  setTimer(str) {
    if (this._timer !== str) { this._timer = str; this.el.hudTimer.textContent = str; }
  }

  setHits(hits, animate = true) {
    this.el.hitCars.forEach((c, i) => c.classList.toggle('lost', i < hits));
    if (animate && hits > 0) {
      const h = this.el.hudHits;
      h.classList.remove('shake');
      void h.offsetWidth;
      h.classList.add('shake');
    }
  }

  setRadar(deg, distText, hint, cls = '') {
    const key = deg.toFixed(0) + '|' + distText + '|' + hint + '|' + cls;
    if (key === this._lastRadar) return;
    this._lastRadar = key;
    this.el.radarArrow.style.transform = `rotate(${deg.toFixed(1)}deg)`;
    this.el.radarDist.textContent = distText;
    this.el.radarHint.textContent = hint;
    this.el.radar.classList.toggle('near', cls === 'near');
    this.el.radar.classList.toggle('other', cls === 'other');
  }

  toast(text, danger = false, ms = 2000) {
    const t = this.el.hudToast;
    t.textContent = text;
    t.classList.toggle('danger', danger);
    t.classList.add('show');
    clearTimeout(this._toastT);
    this._toastT = setTimeout(() => t.classList.remove('show'), ms);
  }

  hitFlash() {
    const f = this.el.hitFlash;
    f.classList.remove('on');
    void f.offsetWidth;
    f.classList.add('on');
    setTimeout(() => f.classList.remove('on'), 150);
  }

  fade(on) { this.el.flash.classList.toggle('on', on); }

  setElevatorHot(on) {
    this.el.hudElev.classList.toggle('hot', on);
    this.el.hudElev.textContent = on
      ? '已进入电梯轿厢 · 激光照射轿厢内壁的 ▲ / ▼ 按钮换楼层'
      : '电梯在东端：把小车开进轿厢，射击内壁的 ▲ / ▼ 按钮换楼层';
  }

  setOutbreak(text) {
    const n = this.el.hudOutbreak;
    if (!n) return;
    if (this._ob === text) return;
    this._ob = text;
    n.textContent = text || '';
    n.classList.toggle('show', !!text);
    n.classList.toggle('swarm', !!text && text.indexOf('虫群') === 0);
  }

  openModal(id) {
    for (const m of MODALS) { const n = $(m); if (n) n.classList.toggle('open', m === id); }
  }

  closeModals() {
    for (const m of MODALS) { const n = $(m); if (n) n.classList.remove('open'); }
  }

  isOpen(id) {
    const n = $(id);
    return !!(n && n.classList.contains('open'));
  }

  showWin(d) {
    this.el.winImg.src = thumbUrl(d.id);
    this.el.winSub.textContent = d.sub;
    this.el.winTime.textContent = d.time;
    this.el.winHits.textContent = d.hits + ' 次';
    this.el.winPlace.textContent = d.place;
    this.openModal('win');
  }

  showFail(d) {
    this.el.failSub.textContent = d.sub;
    this.el.failTime.textContent = d.time;
    this.el.failTarget.textContent = d.target;
    this.el.failFloor.textContent = d.floor;
    this.openModal('fail');
  }

  showSurvive(d) {
    this.el.surviveSub.textContent = d.sub;
    this.el.surviveTime.textContent = d.time;
    this.el.surviveHits.textContent = d.hits + ' 次';
    this.el.surviveLive.textContent = d.live + ' 人';
    this.openModal('survive');
  }

  confetti(target = 'confetti') {
    const c = target === 'confetti-s' ? this.el.confettiS : this.el.confetti;
    if (!c) return;
    c.innerHTML = '';
    const colors = ['#ffd166', '#ff7a59', '#ff5fa2', '#4fe3d7', '#8be9fd', '#fff3d6'];
    for (let i = 0; i < 46; i++) {
      const s = document.createElement('i');
      s.style.left = (Math.random() * 100).toFixed(1) + '%';
      s.style.background = colors[i % colors.length];
      s.style.setProperty('--dx', ((Math.random() - 0.5) * 190).toFixed(0) + 'px');
      s.style.setProperty('--rot', (Math.random() * 720 - 360).toFixed(0) + 'deg');
      s.style.animationDuration = (1.7 + Math.random() * 1.6).toFixed(2) + 's';
      s.style.animationDelay = (Math.random() * 0.35).toFixed(2) + 's';
      s.style.width = (6 + Math.random() * 6).toFixed(0) + 'px';
      s.style.height = (10 + Math.random() * 8).toFixed(0) + 'px';
      c.appendChild(s);
    }
    clearTimeout(this._confT);
    this._confT = setTimeout(() => { c.innerHTML = ''; }, 4200);
  }
}
