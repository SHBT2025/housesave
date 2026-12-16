import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import MANIFEST from '../../shared/asset_manifest.json';
import FLOORPLAN from '../../shared/floorplan.json';

export const BASE = (import.meta.env.BASE_URL || '/').replace(/\/?$/, '/');
export const manifest = MANIFEST;
export const floorplan = FLOORPLAN;
export const thumbUrl = (id) => `${BASE}assets/thumbs/${id}.webp`;

const TEX_SETS = ['marble_white', 'marble_black', 'terrazzo_cream', 'concrete_floor', 'wood_walnut', 'wood_oak', 'wood_teak', 'stone_slate', 'pool_tile', 'wallpaper_tropical'];

const CLEAR_GLASS = new Set(['MAT_Glass', 'MAT_GlassClear', 'MAT_GlassBlue', 'MAT_Steam', 'MAT_CurtainSheer', 'MAT_CarGlass']);

export class Assets {
  constructor(renderer) {
    this.renderer = renderer;
    this.models = {};
    this.mats = new Map();
    this.textures = {};
    this.maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  }

  async load(onProgress) {
    const texLoader = new THREE.TextureLoader();
    const gltfLoader = new GLTFLoader();
    const keys = Object.keys(manifest).filter((k) => k !== 'manifest');
    const total = keys.length + TEX_SETS.length * 3;
    let done = 0;
    const tick = (label) => { done++; onProgress && onProgress(done / total, label); };

    // 1) PBR texture sets (mirrored repeat; 1 UV unit == 1 m by generator contract)
    const texJobs = [];
    for (const set of TEX_SETS) {
      for (const kind of ['albedo', 'rough', 'normal']) {
        const url = `${BASE}assets/textures/${set}_${kind}.webp`;
        texJobs.push(texLoader.loadAsync(url).then((t) => {
          t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping;
          t.anisotropy = this.maxAniso;
          if (kind === 'albedo') t.colorSpace = THREE.SRGBColorSpace;
          this.textures[`${set}_${kind}`] = t;
          tick(`材质 · ${set}`);
        }).catch(() => { tick(`材质缺失 · ${set}`); }));
      }
    }
    await Promise.all(texJobs);

    // 2) GLB models
    await Promise.all(keys.map((key) => gltfLoader.loadAsync(`${BASE}assets/models/${key}.glb`).then((gltf) => {
      const root = gltf.scene;
      root.name = key;
      this._bindMaterials(root);
      this.models[key] = root;
      tick(`模型 · ${key}`);
    })));
  }

  _matFor(src) {
    const name = src.name || 'MAT_Unknown';
    if (this.mats.has(name)) return this.mats.get(name);
    let m;
    if (name.startsWith('MAT_TEX_')) {
      const set = name.slice(8);
      m = new THREE.MeshStandardMaterial({ name, metalness: 0, roughness: 1, envMapIntensity: 0.55 });
      if (this.textures[`${set}_albedo`]) m.map = this.textures[`${set}_albedo`];
      if (this.textures[`${set}_rough`]) m.roughnessMap = this.textures[`${set}_rough`];
      if (this.textures[`${set}_normal`]) { m.normalMap = this.textures[`${set}_normal`]; m.normalScale = new THREE.Vector2(0.85, 0.85); }
      if (set.startsWith('wood')) { m.envMapIntensity = 0.75; }
    } else {
      m = src.clone();
      m.name = name;
      const isNeon = /Neon|LED|Underglow|Screen|DanceTile|Headlight|TailLight|LampShade|Candle|Glow/.test(name);
      const isMetal = m.metalness > 0.6;
      if (isMetal) m.envMapIntensity = Math.max(m.envMapIntensity ?? 1, 1.15);
      else m.envMapIntensity = Math.max(m.envMapIntensity ?? 1, 0.7);
      if (isNeon && m.emissive && m.emissiveIntensity > 0) {
        m.emissiveIntensity = Math.min(m.emissiveIntensity * 1.05, 7.5);
        if (name === 'MAT_LEDWarm' || name === 'MAT_LEDCool') m.emissiveIntensity = 2.6;
      }
      if (name === 'MAT_Mirror') { m.metalness = 1; m.roughness = 0.04; m.color.set('#e8f2fa'); m.envMapIntensity = 1.6; }
      if (name === 'MAT_Water') { m.transparent = true; m.opacity = 0.72; m.depthWrite = false; m.roughness = 0.06; m.color.set('#2ec2d8'); m.envMapIntensity = 1.2; }
      if (name === 'MAT_Ice') { m.transparent = true; m.depthWrite = false; }
      if (CLEAR_GLASS.has(name)) {
        m.transparent = true; m.depthWrite = false; m.side = THREE.DoubleSide;
        m.envMapIntensity = 1.35;
        if (name === 'MAT_CurtainSheer') { m.roughness = 0.95; m.opacity = 0.78; m.envMapIntensity = 0.4; }
        if (name.startsWith('MAT_Glass')) { m.opacity = Math.min(m.opacity ?? 0.3, 0.32); m.roughness = 0.04; if (m.metalness < 0.2) m.metalness = 0.25; }
        if (name === 'MAT_CarGlass') { m.opacity = 0.88; m.roughness = 0.04; m.color.set('#0b1520'); }
        if (name === 'MAT_Steam') { m.opacity = 0.14; }
      }
      if (name === 'MAT_GlassBottle' || name === 'MAT_GlassFrost') { m.transparent = true; m.envMapIntensity = 1.2; }
    }
    this.mats.set(name, m);
    return m;
  }

  _bindMaterials(root) {
    root.traverse((o) => {
      if (!o.isMesh) return;
      if (Array.isArray(o.material)) o.material = o.material.map((mm) => this._matFor(mm));
      else if (o.material) o.material = this._matFor(o.material);
      o.frustumCulled = true;
      if (o.isInstancedMesh) o.frustumCulled = false;
    });
  }

  clone(key) {
    const src = this.models[key];
    if (!src) throw new Error('missing model ' + key);
    return src.clone(true);
  }

  /** place a prop clone; ry = yaw so that prop front (+Z) points along (sin ry, cos ry) */
  prop(key, x, z, ry = 0, y = 0, s = 1) {
    const o = this.clone(key);
    o.position.set(x, y, z);
    o.rotation.y = ry;
    if (s !== 1) o.scale.setScalar(s);
    o.traverse((n) => { if (n.isMesh) { n.castShadow = true; n.receiveShadow = true; } });
    return o;
  }
}
