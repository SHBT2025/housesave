// Procedural WebAudio: per-theme generative music loop + synthesized SFX + RC motor hum.
const midi = (n) => 440 * Math.pow(2, (n - 69) / 12);

const PATTERNS = {
  basement: {
    bpm: 112, chords: [[36, 48, 51, 55, 58], [32, 44, 48, 51, 55], [34, 46, 49, 53, 56], [36, 48, 51, 55, 58]],
    bass: [0, -1, 0, 12, -1, 0, 10, -1, 0, -1, 0, 12, -1, 7, 5, -1], arp: [12, 15, 19, 22, 19, 15, 22, 19],
    kick: [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0], hat: [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0], clap: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0], lead: 1,
  },
  poolside: {
    bpm: 106, chords: [[48, 60, 64, 67, 71], [45, 57, 60, 64, 67], [41, 53, 57, 60, 64], [43, 55, 59, 62, 64]],
    bass: [0, -1, -1, 0, -1, 7, -1, 0, 0, -1, -1, 0, -1, 7, 12, -1], arp: [12, 16, 19, 23, 19, 16, 14, 19],
    kick: [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0], hat: [0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1], clap: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0], lead: 1,
  },
  goldenHour: {
    bpm: 92, chords: [[48, 59, 64, 67, 74], [47, 59, 62, 67, 71], [45, 57, 60, 64, 67], [43, 55, 59, 62, 65]],
    bass: [0, -1, -1, -1, 0, -1, 7, -1, 0, -1, -1, -1, 5, -1, 7, -1], arp: [12, -1, 16, 19, -1, 23, 19, -1, 12, -1, 16, 19, -1, 21, 19, 16],
    kick: [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0], hat: [0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0], clap: [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0], lead: 0,
  },
  nightCity: {
    bpm: 126, chords: [[45, 57, 61, 64, 68], [41, 53, 57, 60, 64], [48, 60, 64, 67, 71], [43, 55, 59, 62, 66]],
    bass: [0, 0, 12, 0, 0, 12, 0, 0, 0, 0, 12, 0, 0, 12, 7, 12], arp: [12, 16, 19, 24, 19, 16, 19, 24],
    kick: [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1], hat: [0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 1], clap: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0], lead: 1,
  },
  sunset: {
    bpm: 100, chords: [[41, 53, 57, 60, 64], [48, 60, 64, 67, 71], [45, 57, 60, 64, 69], [43, 55, 59, 62, 67]],
    bass: [0, -1, -1, 0, -1, -1, 7, -1, 0, -1, -1, 0, -1, 5, 7, -1], arp: [12, 16, 19, 24, 23, 19, 16, 12],
    kick: [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0], hat: [0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0], clap: [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0], lead: 1,
  },
};

export class AudioEngine {
  constructor() {
    this.ctx = null; this.enabled = true; this.theme = 'poolside';
    this.seq = 0; this.nextT = 0; this.timer = null; this.tempo = 1;
    this.musicGain = null; this.sfxGain = null; this.engineGain = null; this.engineOsc = null; this.engineOsc2 = null; this.engineFilter = null;
  }

  ensure() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const ctx = (this.ctx = new AC());
    this.master = ctx.createGain(); this.master.gain.value = this.enabled ? 0.9 : 0; this.master.connect(ctx.destination);
    this.musicBus = ctx.createGain(); this.musicBus.gain.value = 0.42; this.musicBus.connect(this.master);
    this.sfxBus = ctx.createGain(); this.sfxBus.gain.value = 0.85; this.sfxBus.connect(this.master);
    // white noise buffer
    const len = ctx.sampleRate * 1.0;
    this.noise = ctx.createBuffer(1, len, ctx.sampleRate);
    const d = this.noise.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    // engine hum
    this.engineOsc = ctx.createOscillator(); this.engineOsc.type = 'sawtooth'; this.engineOsc.frequency.value = 90;
    this.engineOsc2 = ctx.createOscillator(); this.engineOsc2.type = 'square'; this.engineOsc2.frequency.value = 180;
    this.engineFilter = ctx.createBiquadFilter(); this.engineFilter.type = 'lowpass'; this.engineFilter.frequency.value = 420; this.engineFilter.Q.value = 3;
    this.engineGain = ctx.createGain(); this.engineGain.gain.value = 0;
    const g2 = ctx.createGain(); g2.gain.value = 0.35;
    this.engineOsc.connect(this.engineFilter); this.engineOsc2.connect(g2); g2.connect(this.engineFilter);
    this.engineFilter.connect(this.engineGain); this.engineGain.connect(this.master);
    this.engineOsc.start(); this.engineOsc2.start();
  }

  setEnabled(on) { this.enabled = on; if (this.master) this.master.gain.setTargetAtTime(on ? 0.9 : 0, this.ctx.currentTime, 0.05); }

  startMusic(theme) {
    this.ensure(); if (!this.ctx) return;
    if (theme) this.theme = theme;
    this.nextT = this.ctx.currentTime + 0.08; this.seq = 0;
    if (this.timer) clearInterval(this.timer);
    this.timer = setInterval(() => this._tick(), 40);
  }
  stopMusic() { if (this.timer) { clearInterval(this.timer); this.timer = null; } }
  setTheme(theme) { if (theme && PATTERNS[theme]) this.theme = theme; }
  setTempo(k) { this.tempo = k; }

  _tick() {
    const ctx = this.ctx; if (!ctx) return;
    const pat = PATTERNS[this.theme] || PATTERNS.poolside;
    const stepDur = 60 / pat.bpm / 4 / this.tempo;
    while (this.nextT < ctx.currentTime + 0.14) {
      const t = Math.max(this.nextT, ctx.currentTime + 0.01);
      this._playStep(pat, this.seq % 16, t, stepDur);
      this.nextT += stepDur; this.seq++;
    }
  }

  _playStep(pat, s, t, sd) {
    const chord = pat.chords[Math.floor(this.seq / 16) % pat.chords.length];
    const root = chord[0];
    // pad chord every 8 steps
    if (s % 8 === 0) this._pad(t, [chord[1], chord[2], chord[4]], sd * 8.5, this.theme === 'nightCity' || this.theme === 'basement' ? 0.55 : 0.8);
    // bass
    const b = pat.bass[s];
    if (b >= 0) this._bass(t, midi(root + b), sd * 0.92);
    // arp / lead
    const a = pat.arp[(this.seq + Math.floor(this.seq / 16)) % pat.arp.length];
    if (a >= 0 && s % 2 === 0) this._pluck(t, midi(root + 24 + a), sd * 1.6, pat.lead ? 0.2 : 0.13);
    if (pat.lead && s % 4 === 3) this._pluck(t, midi(root + 36 + pat.arp[(s + 3) % pat.arp.length]), sd * 1.2, 0.07);
    // drums
    if (pat.kick[s]) this._kick(t, 0.8);
    if (pat.hat[s]) this._hat(t, 0.13);
    if (pat.clap[s]) this._clap(t, 0.3);
  }

  _env(g, t, a, peak, d, sustain = 0.0001) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(peak, t + a);
    g.gain.exponentialRampToValueAtTime(Math.max(sustain, 0.0001), t + a + d);
  }

  _bass(t, f, dur) {
    const ctx = this.ctx, o = ctx.createOscillator(), g = ctx.createGain(), fl = ctx.createBiquadFilter();
    o.type = 'sawtooth'; o.frequency.value = f;
    fl.type = 'lowpass'; fl.frequency.setValueAtTime(520, t); fl.frequency.exponentialRampToValueAtTime(160, t + dur); fl.Q.value = 2;
    this._env(g, t, 0.012, 0.3, dur);
    o.connect(fl); fl.connect(g); g.connect(this.musicBus); o.start(t); o.stop(t + dur + 0.05);
  }

  _pluck(t, f, dur, peak) {
    const ctx = this.ctx, o = ctx.createOscillator(), o2 = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'triangle'; o.frequency.value = f; o2.type = 'sine'; o2.frequency.value = f * 2.005;
    const g2 = ctx.createGain(); g2.gain.value = 0.35;
    this._env(g, t, 0.008, peak, dur);
    o.connect(g); o2.connect(g2); g2.connect(g); g.connect(this.musicBus);
    o.start(t); o2.start(t); o.stop(t + dur + 0.05); o2.stop(t + dur + 0.05);
  }

  _pad(t, freqs, dur, peak) {
    const ctx = this.ctx;
    for (const f of freqs) {
      for (const det of [-4, 4]) {
        const o = ctx.createOscillator(), g = ctx.createGain(), fl = ctx.createBiquadFilter();
        o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = det;
        fl.type = 'lowpass'; fl.frequency.value = 780;
        g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak * 0.055, t + Math.min(0.5, dur * 0.3));
        g.gain.setValueAtTime(peak * 0.055, t + dur * 0.6); g.gain.linearRampToValueAtTime(0.0001, t + dur);
        o.connect(fl); fl.connect(g); g.connect(this.musicBus); o.start(t); o.stop(t + dur + 0.05);
      }
    }
  }

  _kick(t, peak) {
    const ctx = this.ctx, o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'sine'; o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(44, t + 0.13);
    this._env(g, t, 0.004, peak, 0.16);
    o.connect(g); g.connect(this.musicBus); o.start(t); o.stop(t + 0.22);
  }

  _hat(t, peak) {
    const ctx = this.ctx, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = this.noise; s.loop = true; f.type = 'highpass'; f.frequency.value = 7500;
    this._env(g, t, 0.003, peak, 0.045);
    s.connect(f); f.connect(g); g.connect(this.musicBus); s.start(t, Math.random() * 0.5); s.stop(t + 0.09);
  }

  _clap(t, peak) {
    const ctx = this.ctx, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = this.noise; s.loop = true; f.type = 'bandpass'; f.frequency.value = 1500; f.Q.value = 0.9;
    this._env(g, t, 0.004, peak, 0.11);
    s.connect(f); f.connect(g); g.connect(this.musicBus); s.start(t, Math.random() * 0.5); s.stop(t + 0.16);
  }

  // ---------- engine ----------
  engine(speed01, throttle, drifting, active) {
    if (!this.ctx || !this.engineGain) return;
    const t = this.ctx.currentTime;
    const f = 78 + speed01 * 105 + Math.abs(throttle) * 18;
    this.engineOsc.frequency.setTargetAtTime(f, t, 0.06);
    this.engineOsc2.frequency.setTargetAtTime(f * 2.01, t, 0.06);
    this.engineFilter.frequency.setTargetAtTime(380 + speed01 * 900 + Math.abs(throttle) * 250, t, 0.08);
    const vol = active ? 0.022 + speed01 * 0.05 + Math.abs(throttle) * 0.024 + (drifting ? 0.02 : 0) : 0;
    this.engineGain.gain.setTargetAtTime(vol, t, 0.08);
  }

  // ---------- sfx ----------
  _tone(freq, dur, type = 'sine', peak = 0.25, when = 0, slideTo = 0, dest = null) {
    if (!this.ctx) return;
    const ctx = this.ctx, t = ctx.currentTime + when, o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t);
    if (slideTo) o.frequency.exponentialRampToValueAtTime(slideTo, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(dest || this.sfxBus); o.start(t); o.stop(t + dur + 0.03);
  }
  _noise(dur, freq, peak, type = 'lowpass', when = 0, q = 1) {
    if (!this.ctx) return;
    const ctx = this.ctx, t = ctx.currentTime + when, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = this.noise; s.loop = true; f.type = type; f.frequency.value = freq; f.Q.value = q;
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(f); f.connect(g); g.connect(this.sfxBus); s.start(t, Math.random() * 0.4); s.stop(t + dur + 0.03);
  }

  ui() { this._tone(760, 0.07, 'sine', 0.14); this._tone(1140, 0.09, 'sine', 0.1, 0.05); }
  bump(strength) { const k = Math.min(1, strength); this._tone(95, 0.14, 'sine', 0.3 * k, 0, 45); this._noise(0.1, 420, 0.22 * k); }
  step(vol) { if (vol < 0.03) return; this._tone(86, 0.16, 'sine', 0.55 * vol, 0, 38); this._noise(0.09, 260, 0.3 * vol); }
  squash() { this._tone(340, 0.3, 'square', 0.24, 0, 55); this._noise(0.22, 900, 0.3, 'bandpass'); this._tone(120, 0.22, 'sine', 0.5, 0.02, 40); }
  collect() { [523, 659, 784, 1047, 1319].forEach((f, i) => { this._tone(f, 0.34, 'sine', 0.22, i * 0.075); this._tone(f * 2, 0.2, 'triangle', 0.07, i * 0.075); }); }
  win() { [523, 659, 784, 1047, 784, 1047, 1319, 1568].forEach((f, i) => this._tone(f, 0.5, 'triangle', 0.2, i * 0.11)); }
  fail() { [392, 349, 311, 262, 196].forEach((f, i) => this._tone(f, 0.5, 'sawtooth', 0.15, i * 0.16, f * 0.94)); }
  ding() { this._tone(880, 0.5, 'sine', 0.2); this._tone(1320, 0.6, 'sine', 0.14, 0.12); }
  sparkle() { this._tone(1568 + Math.random() * 400, 0.18, 'sine', 0.05); }
  near() { this._tone(880, 0.25, 'sine', 0.1); this._tone(1175, 0.3, 'sine', 0.08, 0.09); }
  floorChange() { this._tone(392, 0.25, 'triangle', 0.14); this._tone(523, 0.3, 'triangle', 0.12, 0.12); }
  btn() { this._tone(1040, 0.06, 'square', 0.09); this._tone(1560, 0.08, 'square', 0.06, 0.05); }
  elevDoor() { this._noise(0.36, 340, 0.16, 'lowpass', 0, 0.8); this._tone(110, 0.3, 'sine', 0.12, 0, 80); this._tone(240, 0.12, 'square', 0.03, 0.02, 200); }
  sizzle() { this._noise(0.22, 3200, 0.14, 'bandpass', 0, 2.2); this._tone(1250, 0.12, 'sawtooth', 0.05, 0, 520); }
  zap(k = 1) {
    const s = Math.min(1, k);
    this._noise(0.16, 2600, 0.18 * s, 'highpass');
    this._tone(1800, 0.14, 'square', 0.1 * s, 0, 240);
  }
  squish(k = 1) {
    const s = Math.min(1, k);
    this._noise(0.16, 520, 0.26 * s, 'lowpass', 0, 1.4);
    this._tone(140, 0.16, 'sine', 0.3 * s, 0, 52);
    this._tone(90, 0.2, 'triangle', 0.18 * s, 0.03, 40);
  }
  ouch() {
    // "ai-you": falling nasal glide
    this._tone(560, 0.13, 'triangle', 0.2, 0, 400);
    this._tone(430, 0.2, 'triangle', 0.18, 0.13, 250);
    this._tone(800, 0.1, 'sine', 0.06, 0.02, 620);
  }
  meow() {
    this._tone(620, 0.14, 'sawtooth', 0.08, 0, 880);
    this._tone(880, 0.22, 'sawtooth', 0.08, 0.12, 480);
  }
  hiss() {
    this._noise(0.42, 4200, 0.2, 'highpass', 0, 0.8);
    this._tone(520, 0.2, 'sawtooth', 0.1, 0, 240);
    this._tone(860, 0.24, 'sawtooth', 0.08, 0.05, 300);
  }
  /** shrill panicked shriek: quick rising glide then a wavering fall plus a breathy noise layer */
  scream(k = 1) {
    if (!this.ctx) return;
    const v = Math.min(1.15, Math.max(0.1, k));
    const f0 = 680 + Math.random() * 260;
    this._tone(f0, 0.16, 'sawtooth', 0.075 * v, 0, f0 * 1.8);
    this._tone(f0 * 1.8, 0.42, 'sawtooth', 0.075 * v, 0.14, f0 * 0.85);
    this._tone(f0 * 2.03, 0.36, 'triangle', 0.04 * v, 0.14, f0 * 1.02);
    this._noise(0.5, 2500, 0.045 * v, 'bandpass', 0.05, 2.4);
  }
  whoosh() {
    this._noise(0.24, 900, 0.16, 'bandpass', 0, 0.7);
    this._tone(220, 0.22, 'sine', 0.1, 0, 460);
  }
  /** continuous laser hum; level 0 = silent */
  laser(level) {
    if (!this.ctx) return;
    if (!this.laserGain) {
      const ctx = this.ctx, o = ctx.createOscillator(), o2 = ctx.createOscillator(), fl = ctx.createBiquadFilter(), g = ctx.createGain();
      o.type = 'sawtooth'; o.frequency.value = 210; o2.type = 'square'; o2.frequency.value = 315;
      fl.type = 'bandpass'; fl.frequency.value = 760; fl.Q.value = 1.6;
      g.gain.value = 0.0001;
      o.connect(fl); o2.connect(fl); fl.connect(g); g.connect(this.sfxBus);
      o.start(); o2.start();
      this.laserGain = g; this.laserOsc = o; this.laserOsc2 = o2; this.laserFl = fl;
    }
    const t = this.ctx.currentTime, v = level || 0;
    this.laserGain.gain.setTargetAtTime(Math.max(0.0001, v * 0.085), t, 0.04);
    const f = 200 + v * 70;
    this.laserOsc.frequency.setTargetAtTime(f, t, 0.04);
    this.laserOsc2.frequency.setTargetAtTime(f * 1.5, t, 0.04);
    this.laserFl.frequency.setTargetAtTime(600 + v * 700, t, 0.05);
  }
}
