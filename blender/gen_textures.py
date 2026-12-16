"""Bake 10 tileable-style PBR texture sets procedurally with Cycles (albedo / roughness / normal).

Usage: blender -b --factory-startup --python blender/gen_textures.py [-- name1 name2 ...]
Outputs PNG masters public/assets/textures/<set>_{albedo,rough,normal}.png (1 UV unit == 1 metre, mirrored at runtime);
scripts/optimize_assets.py converts them to the .webp files the game actually loads.
"""
import bpy, bmesh, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
from palette import hex_lin

RES = {"marble_white": 1024, "marble_black": 1024, "terrazzo_cream": 1024, "concrete_floor": 512,
       "wood_walnut": 1024, "wood_oak": 1024, "wood_teak": 1024, "stone_slate": 512,
       "pool_tile": 1024, "wallpaper_tropical": 1024}
SAMPLES = 3


def rgba(hexv):
    r, g, b = hex_lin(hexv)
    return (r, g, b, 1.0)


def link(nt, a, b):
    nt.links.new(a, b)


def make_base(name):
    m = bpy.data.materials.new("Bake_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    emit = nt.nodes.new('ShaderNodeEmission')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    return m, nt, tc.outputs['UV'], out, emit, bsdf


def mapping(nt, vec, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    n = nt.nodes.new('ShaderNodeMapping')
    link(nt, vec, n.inputs['Vector'])
    n.inputs['Location'].default_value = loc
    n.inputs['Rotation'].default_value = rot
    n.inputs['Scale'].default_value = scale
    return n.outputs['Vector']


def noise(nt, vec, scale=5.0, detail=4.0, rough=0.5, distortion=0.0, w=None):
    n = nt.nodes.new('ShaderNodeTexNoise')
    link(nt, vec, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    n.inputs['Distortion'].default_value = distortion
    if w is not None:
        try:
            n.noise_dimensions = '4D'
            n.inputs['W'].default_value = w
        except Exception:
            pass
    return n


def voronoi(nt, vec, scale=5.0, feature='F1', randomness=1.0, w=None):
    n = nt.nodes.new('ShaderNodeTexVoronoi')
    n.feature = feature
    link(nt, vec, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Randomness'].default_value = randomness
    if w is not None:
        try:
            n.voronoi_dimensions = '4D'
            n.inputs['W'].default_value = w
        except Exception:
            pass
    return n


def wave(nt, vec, scale=3.0, distortion=4.0, detail=2.0, detail_scale=1.0, detail_rough=0.5,
         wave_type='BANDS', direction='X', profile='SIN'):
    n = nt.nodes.new('ShaderNodeTexWave')
    n.wave_type = wave_type
    n.wave_profile = profile
    if wave_type == 'BANDS':
        n.bands_direction = direction
    link(nt, vec, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Distortion'].default_value = distortion
    n.inputs['Detail'].default_value = detail
    n.inputs['Detail Scale'].default_value = detail_scale
    n.inputs['Detail Roughness'].default_value = detail_rough
    return n


def brick(nt, vec, c1, c2, mortar, scale=1.0, mortar_size=0.01, smooth=0.1, bias=0.0,
          bw=0.5, rh=0.25, offset=0.5):
    n = nt.nodes.new('ShaderNodeTexBrick')
    n.offset = offset
    link(nt, vec, n.inputs['Vector'])
    n.inputs['Color1'].default_value = rgba(c1) if isinstance(c1, str) else c1
    n.inputs['Color2'].default_value = rgba(c2) if isinstance(c2, str) else c2
    n.inputs['Mortar'].default_value = rgba(mortar) if isinstance(mortar, str) else mortar
    n.inputs['Scale'].default_value = scale
    n.inputs['Mortar Size'].default_value = mortar_size
    n.inputs['Mortar Smooth'].default_value = smooth
    n.inputs['Bias'].default_value = bias
    n.inputs['Brick Width'].default_value = bw
    n.inputs['Row Height'].default_value = rh
    return n


def _col(c):
    if isinstance(c, str):
        return rgba(c)
    if isinstance(c, (int, float)):
        return (float(c), float(c), float(c), 1.0)
    return c


def ramp(nt, fac, stops, interp='LINEAR'):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = interp
    els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], _col(stops[0][1])
    els[1].position, els[1].color = stops[1][0], _col(stops[1][1])
    for pos, col in stops[2:]:
        e = els.new(pos)
        e.color = _col(col)
    link(nt, fac, r.inputs['Factor'])
    return r.outputs['Color']


def mix_rgb(nt, fac, c1, c2, blend='MIX'):
    m = nt.nodes.new('ShaderNodeMixRGB')
    m.blend_type = blend
    for key, val in (('Factor', fac), ('Color1', c1), ('Color2', c2)):
        if isinstance(val, (bpy.types.NodeSocket,)):
            link(nt, val, m.inputs[key])
        elif key == 'Factor' and isinstance(val, (int, float)):
            m.inputs[key].default_value = float(val)
        else:
            m.inputs[key].default_value = rgba(val) if isinstance(val, str) else val
    return m.outputs['Color']


def math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, val in enumerate((a, b)):
        if val is None:
            continue
        if isinstance(val, bpy.types.NodeSocket):
            link(nt, val, n.inputs[i])
        else:
            n.inputs[i].default_value = float(val)
    return n.outputs['Value']


def rgb_mix_val(nt, col1, col2, fac):
    """Scalar mix of two floats via Map Range-ish: returns float socket (col1*(1-fac)+col2*fac)."""
    return math(nt, 'ADD', math(nt, 'MULTIPLY', col1, math(nt, 'SUBTRACT', 1.0, fac)), math(nt, 'MULTIPLY', col2, fac))


# ------------------------------------------------------------------ materials
def tex_marble(name, base, vein, vein2, r_base, r_var, dark_cloud, w_scale=2.6, w_dist=9.0, rot=0.55):
    m, nt, uv, out, emit, bsdf = make_base(name)
    v1 = mapping(nt, uv, rot=(0, 0, rot))
    w1 = wave(nt, v1, scale=w_scale, distortion=w_dist, detail=3.0, detail_scale=1.7, detail_rough=0.62, direction='DIAGONAL')
    cloud = noise(nt, mapping(nt, uv, scale=(1.4, 1.4, 1)), scale=2.4, detail=7.0, rough=0.6, distortion=0.6)
    # main veins: narrow bands near 0.5 & 0.0 wave values
    vein_mask = ramp(nt, w1.outputs['Fac'], [(0.0, '#000000'), (0.42, '#000000'), (0.49, '#ffffff'), (0.52, '#9a9a9a'), (0.58, '#000000'), (1.0, '#000000')])
    vein_fac = ramp(nt, w1.outputs['Fac'], [(0.0, '#ffffff'), (0.9, '#000000'), (1.0, '#000000')])
    # use second finer wave for thin veins (opposite diagonal)
    v2 = mapping(nt, uv, rot=(0, 0, -0.4))
    w2 = wave(nt, v2, scale=w_scale * 1.6, distortion=11.0, detail=2.0, detail_scale=2.4, detail_rough=0.55, direction='DIAGONAL')
    thin_mask = ramp(nt, w2.outputs['Fac'], [(0.0, '#000000'), (0.46, '#000000'), (0.495, '#d8d8d8'), (0.505, '#4a4a4a'), (0.55, '#000000'), (1.0, '#000000')])
    cloud_col = ramp(nt, cloud.outputs['Fac'], [(0.28, dark_cloud), (0.52, base), (0.78, base)])
    thick = ramp(nt, cloud.outputs['Fac'], [(0.30, '#303030'), (0.55, '#ffffff'), (0.78, '#c8c8c8')])
    c = mix_rgb(nt, math(nt, 'MULTIPLY', vein_mask, 0.72), cloud_col, vein)
    c = mix_rgb(nt, math(nt, 'MULTIPLY', thin_mask, 0.55), c, vein2)
    # slightly modulate vein strength with another noise
    rough = ramp(nt, noise(nt, mapping(nt, uv, scale=(3, 3, 1)), scale=3.0, detail=5.0).outputs['Fac'],
                 [(0.25, r_base), (0.6, r_base + 0.07), (0.85, r_var)])
    # height: veins slightly sunken + gentle cloud undulation
    h = math(nt, 'ADD', math(nt, 'MULTIPLY', cloud.outputs['Fac'], 0.45), math(nt, 'MULTIPLY', vein_mask, -0.4))
    h = math(nt, 'ADD', h, math(nt, 'MULTIPLY', thin_mask, -0.18))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=c, rough=rough, height=h, bump_strength=0.16, bump_dist=0.012)


def mat_marble_white():
    return tex_marble("marble_white", "#eeebe4", "#8f9198", "#c7a770", 0.10, 0.24, "#d3d1ce", 2.2, 8.5, 0.5)


def mat_marble_black():
    return tex_marble("marble_black", "#16161d", "#e2b25a", "#8b8f9e", 0.12, 0.28, "#0b0b10", 2.0, 10.0, -0.35)


def mat_terrazzo():
    m, nt, uv, out, emit, bsdf = make_base("terrazzo_cream")
    base_col = ramp(nt, noise(nt, mapping(nt, uv, scale=(1.2, 1.2, 1)), scale=4.0, detail=5.0, distortion=0.3).outputs['Fac'],
                    [(0.30, '#d9d0c0'), (0.55, '#e9e1d2'), (0.80, '#f0e9db')])

    def lay(prev, loc, w, scale, size, amount, tint_amt=0.55):
        vo = voronoi(nt, mapping(nt, uv, loc=loc), scale=scale, feature='F1', randomness=1.0, w=w)
        mask = ramp(nt, vo.outputs['Distance'], [(0.0, '#ffffff'), (size * 0.8, '#ffffff'), (size, '#000000'), (0.8, '#000000')])
        tint = mix_rgb(nt, tint_amt, '#f7f0e3', vo.outputs['Color'])
        return mix_rgb(nt, math(nt, 'MULTIPLY', mask, amount), prev, tint), mask

    c, m1 = lay(base_col, (0.0, 0.0, 0.0), 0.37, 10.5, 0.26, 0.86, 0.5)
    c, m2 = lay(c, (0.23, 0.41, 0.17), 0.71, 27.0, 0.27, 0.84, 0.45)
    c, m3 = lay(c, (0.61, 0.13, 0.33), 0.29, 46.0, 0.22, 0.7, 0.35)
    rough = ramp(nt, noise(nt, mapping(nt, uv, scale=(2, 2, 1)), scale=5.0, detail=4.0).outputs['Fac'],
                 [(0.25, 0.20), (0.55, 0.30), (0.82, 0.42)])
    h = math(nt, 'ADD', math(nt, 'MULTIPLY', m1, 0.5), math(nt, 'ADD', math(nt, 'MULTIPLY', m2, 0.35), math(nt, 'MULTIPLY', m3, 0.25)))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=c, rough=rough, height=h, bump_strength=0.16, bump_dist=0.004)


def mat_concrete():
    m, nt, uv, out, emit, bsdf = make_base("concrete_floor")
    n1 = noise(nt, mapping(nt, uv, scale=(1, 1, 1)), scale=2.3, detail=8.0, rough=0.62, distortion=0.5)
    n2 = noise(nt, mapping(nt, uv, scale=(1, 1, 1)), scale=38.0, detail=3.0, rough=0.7)
    trowel = wave(nt, mapping(nt, uv, rot=(0, 0, 0.35), scale=(1.0, 3.0, 1)), scale=2.2, distortion=6.0, detail=2.0, direction='X')
    col = ramp(nt, n1.outputs['Fac'], [(0.25, '#6c6862'), (0.48, '#8f8b84'), (0.72, '#aaa69e'), (0.9, '#bdb9b0')])
    speck = ramp(nt, n2.outputs['Fac'], [(0.34, '#000000'), (0.42, '#000000'), (0.50, '#8e8e8e'), (0.60, '#000000')])
    col = mix_rgb(nt, math(nt, 'MULTIPLY', speck, 0.55), col, '#d9d2c4')
    col = mix_rgb(nt, 0.12, col, ramp(nt, trowel.outputs['Fac'], [(0, '#3f3c38'), (1, '#d8d3c8')]))
    rough = ramp(nt, n2.outputs['Fac'], [(0.25, 0.62), (0.5, 0.76), (0.8, 0.88)])
    h = math(nt, 'ADD', math(nt, 'MULTIPLY', n1.outputs['Fac'], 0.5), math(nt, 'ADD', math(nt, 'MULTIPLY', n2.outputs['Fac'], 0.22), math(nt, 'MULTIPLY', trowel.outputs['Fac'], 0.28)))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=col, rough=rough, height=h, bump_strength=0.22, bump_dist=0.006)


def mat_wood(name, c_light, c_dark, c_mid, rows, brick_scale=1.0, grain_scale=0.55, r_lo=0.36, r_hi=0.58, stagger=0.5, stretch=16.0):
    m, nt, uv, out, emit, bsdf = make_base(name)
    # planks run along X: map (x,y) so brick rows stack in Y
    pv = mapping(nt, uv, scale=(1.0, 1.0, 1.0), rot=(0, 0, 0))
    br = brick(nt, pv, c_mid, c_dark, '#2a1c13', scale=brick_scale, mortar_size=0.0035, smooth=0.15, bw=2.0, rh=rows, offset=stagger)
    # grain: stretched noise along X + wave grain rings
    gvec = mapping(nt, uv, scale=(2.0, stretch, 1.0), loc=(0.13, 0.07, 0))
    gn = noise(nt, gvec, scale=1.6, detail=6.0, rough=0.62, distortion=0.8)
    gw = wave(nt, mapping(nt, uv, scale=(1.2, 2.2, 1), loc=(0, 0, 0)), scale=5.0, distortion=7.0, detail=3.5, detail_scale=1.4, detail_rough=0.6, direction='Y')
    grain = ramp(nt, gn.outputs['Fac'], [(0.28, '#3b2a1c'), (0.46, '#8f8f8f'), (0.62, '#ffffff'), (0.82, '#c0c0c0')])
    col = mix_rgb(nt, 0.42, br.outputs['Color'], grain, blend='MULTIPLY')
    col = mix_rgb(nt, 0.5, col, mix_rgb(nt, 1.0, col, ramp(nt, gw.outputs['Fac'], [(0.0, '#3a2a1e'), (0.45, '#b8b8b8'), (0.55, '#ffffff'), (1.0, '#6a5a4a')]), blend='MULTIPLY'))
    # board tone variation via noise
    tone = noise(nt, mapping(nt, uv, scale=(1.5, 7.0, 1)), scale=1.2, detail=3.0, rough=0.55)
    col = mix_rgb(nt, 0.18, col, ramp(nt, tone.outputs['Fac'], [(0.3, '#3a2a1e'), (0.5, '#b0a090'), (0.7, '#f0e2cf')]), blend='OVERLAY')
    # slightly darken mortar lines
    col = mix_rgb(nt, math(nt, 'MULTIPLY', br.outputs['Fac'], 0.55), col, '#1c130e')
    rough = ramp(nt, gn.outputs['Fac'], [(0.25, r_lo + 0.08), (0.5, r_lo), (0.8, r_hi)])
    h = math(nt, 'ADD', math(nt, 'MULTIPLY', gn.outputs['Fac'], 0.55), math(nt, 'ADD', math(nt, 'MULTIPLY', br.outputs['Fac'], -0.75), math(nt, 'MULTIPLY', gw.outputs['Fac'], 0.18)))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=col, rough=rough, height=h, bump_strength=0.24, bump_dist=0.005)


def mat_wood_walnut():
    return mat_wood("wood_walnut", "#8a5a38", "#4a2d1d", "#6b432b", rows=0.125, brick_scale=1.0, grain_scale=0.55, r_lo=0.34, r_hi=0.5, stretch=18.0)


def mat_wood_oak():
    return mat_wood("wood_oak", "#cfa06a", "#94653a", "#b98a58", rows=0.1667, brick_scale=1.0, grain_scale=0.6, r_lo=0.44, r_hi=0.62, stagger=0.37, stretch=14.0)


def mat_wood_teak():
    return mat_wood("wood_teak", "#b9824c", "#77502c", "#9c6a3a", rows=0.1, brick_scale=1.0, grain_scale=0.65, r_lo=0.5, r_hi=0.68, stagger=0.25, stretch=22.0)


def mat_slate():
    m, nt, uv, out, emit, bsdf = make_base("stone_slate")
    br = brick(nt, uv, "#656c75", "#4f565f", "#23272d", scale=1.0, mortar_size=0.008, smooth=0.2, bw=0.66, rh=0.33, offset=0.5)
    n1 = noise(nt, mapping(nt, uv, scale=(1.6, 1.6, 1)), scale=3.2, detail=8.0, rough=0.68, distortion=0.8)
    n2 = noise(nt, mapping(nt, uv, scale=(1, 4.0, 1)), scale=9.0, detail=5.0, rough=0.7, distortion=1.2)
    cleft = wave(nt, mapping(nt, uv, rot=(0, 0, 0.6)), scale=5.0, distortion=9.0, detail=2.5, direction='DIAGONAL')
    tone = ramp(nt, n1.outputs['Fac'], [(0.25, '#343a42'), (0.48, '#c9c9c9'), (0.74, '#ffffff')])
    col = mix_rgb(nt, 1.0, br.outputs['Color'], tone, blend='MULTIPLY')
    col = mix_rgb(nt, 0.35, col, ramp(nt, n2.outputs['Fac'], [(0.3, '#2f343b'), (0.5, '#7d858f'), (0.72, '#c2c8ce')]), blend='OVERLAY')
    col = mix_rgb(nt, 0.25, col, ramp(nt, cleft.outputs['Fac'], [(0.2, '#3a3f46'), (0.5, '#8f959d'), (0.8, '#d5d9dd')]))
    rough = ramp(nt, n2.outputs['Fac'], [(0.25, 0.56), (0.5, 0.68), (0.82, 0.82)])
    h = math(nt, 'ADD', math(nt, 'MULTIPLY', n1.outputs['Fac'], 0.45), math(nt, 'ADD', math(nt, 'MULTIPLY', cleft.outputs['Fac'], 0.35), math(nt, 'MULTIPLY', br.outputs['Fac'], -0.5)))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=col, rough=rough, height=h, bump_strength=0.42, bump_dist=0.012)


def mat_pool_tile():
    m, nt, uv, out, emit, bsdf = make_base("pool_tile")
    br = brick(nt, uv, "#3fc7da", "#2aa8c5", "#e6f3f2", scale=1.0, mortar_size=0.011, smooth=0.2, bias=0.0, bw=0.2, rh=0.2, offset=0.5)
    vr = voronoi(nt, mapping(nt, uv, loc=(0.07, 0.03, 0)), scale=5.0, feature='F1', randomness=1.0)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    link(nt, vr.outputs['Color'], sep.inputs['Vector'])
    tint = ramp(nt, sep.outputs['X'], [(0.1, '#176b8a'), (0.4, '#2397b8'), (0.7, '#56d4e2'), (0.95, '#b9f3f5')])
    col = mix_rgb(nt, 0.42, br.outputs['Color'], tint, blend='OVERLAY')
    glint = ramp(nt, sep.outputs['Y'], [(0.62, '#000000'), (0.72, '#3a3a30'), (0.85, '#000000')])
    col = mix_rgb(nt, glint, col, '#c8f8ff', blend='SCREEN')
    # Brick 'Fac' is 1 on mortar: blend pale grout there; tiles stay higher than grout (bump)
    grout = ramp(nt, br.outputs['Fac'], [(0.0, '#000000'), (0.35, '#000000'), (0.8, '#ffffff'), (1.0, '#ffffff')])
    tile_mask = ramp(nt, br.outputs['Fac'], [(0.0, '#ffffff'), (0.3, '#ffffff'), (0.8, '#000000'), (1.0, '#000000')])
    col = mix_rgb(nt, math(nt, 'MULTIPLY', grout, 0.92), col, '#e3f1f1')
    rough = ramp(nt, sep.outputs['Y'], [(0.1, 0.08), (0.5, 0.17), (0.9, 0.28)])
    h = math(nt, 'SUBTRACT', tile_mask, math(nt, 'MULTIPLY', grout, 0.15))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=col, rough=rough, height=h, bump_strength=0.35, bump_dist=0.008)


def mat_wallpaper():
    m, nt, uv, out, emit, bsdf = make_base("wallpaper_tropical")
    # two layers of soft tropical foliage blobs on ivory, with veins
    def leaves(w, scale, seed_off, c_dark, c_mid, c_light, split=0.44):
        v = mapping(nt, uv, loc=(seed_off[0], seed_off[1], 0), rot=(0.0, 0.0, 0.45))
        vo = voronoi(nt, v, scale=scale, feature='F1', randomness=0.85, w=w)
        # stretch space to elongate blobs vertically for leaf-like shapes
        v_el = mapping(nt, uv, loc=(seed_off[0], seed_off[1], 0), scale=(1.9, 0.72, 1.0), rot=(0, 0, 0.25))
        vo = voronoi(nt, v_el, scale=scale, feature='F1', randomness=0.8, w=w)
        shape = ramp(nt, vo.outputs['Distance'], [(0.0, '#ffffff'), (split * 0.78, '#ffffff'), (split, '#000000'), (0.85, '#000000')])
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        link(nt, vo.outputs['Color'], sep.inputs['Vector'])
        tone = ramp(nt, sep.outputs['X'], [(0.05, c_dark), (0.4, c_mid), (0.78, c_light), (0.98, c_dark)])
        leaf = mix_rgb(nt, 1.0, tone, shape, blend='MULTIPLY')
        # central vein line using wave through local UV
        rib = wave(nt, mapping(nt, uv, loc=(seed_off[0], seed_off[1], 0), rot=(0, 0, 0.9), scale=(1.6, 0.55, 1.0)), scale=1.0, distortion=2.0, detail=1.0, direction='Y')
        ribm = ramp(nt, rib.outputs['Fac'], [(0.0, '#000000'), (0.04, '#d8d8d8'), (0.09, '#000000'), (1.0, '#000000')])
        leaf = mix_rgb(nt, math(nt, 'MULTIPLY', ribm, 0.28), leaf, '#f2e7c8', blend='SCREEN')
        return mix_rgb(nt, shape, '#000000', leaf), shape
    # background paper with subtle weave
    bg = ramp(nt, noise(nt, mapping(nt, uv, scale=(1.2, 1.2, 1)), scale=3.0, detail=5.0).outputs['Fac'],
              [(0.25, '#e3dbc6'), (0.5, '#efe7d3'), (0.78, '#f5eede')])
    # leaf layer A: large deep green, then B: smaller sage, then C: light teal accents
    def leaf_layer(layer_bg, w, scale, off, cd, cm, cl, split, amount):
        v_el = mapping(nt, uv, loc=(off[0], off[1], 0), scale=(2.1, 0.78, 1.0), rot=(0, 0, 0.35))
        vo = voronoi(nt, v_el, scale=scale, feature='F1', randomness=0.82, w=w)
        shape = ramp(nt, vo.outputs['Distance'], [(0.0, '#ffffff'), (split * 0.72, '#ffffff'), (split, '#000000'), (0.85, '#000000')])
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        link(nt, vo.outputs['Color'], sep.inputs['Vector'])
        tone = ramp(nt, sep.outputs['X'], [(0.05, cd), (0.45, cm), (0.8, cl), (0.98, cd)])
        # vein stripes across leaf using wave distorted
        rib = wave(nt, mapping(nt, uv, loc=(off[0], off[1], 0), rot=(0, 0, 0.35), scale=(1.0, 0.4, 1.0)), scale=7.0, distortion=4.0, detail=1.0, direction='Y')
        ribm = ramp(nt, rib.outputs['Fac'], [(0.0, '#000000'), (0.05, '#d0d0d0'), (0.11, '#000000'), (1.0, '#000000')])
        tone = mix_rgb(nt, math(nt, 'MULTIPLY', ribm, 0.35), tone, '#f2e7c8', blend='SCREEN')
        return mix_rgb(nt, math(nt, 'MULTIPLY', shape, amount), layer_bg, tone), shape
    c, s1 = leaf_layer(bg, 0.23, 2.6, (0.05, 0.12), '#1f5a4a', '#2c7660', '#499a7c', 0.44, 0.82)
    c, s2 = leaf_layer(c, 0.61, 3.9, (0.31, 0.47), '#6f8f62', '#94b07b', '#bccf95', 0.40, 0.62)
    c, s3 = leaf_layer(c, 0.42, 6.0, (0.7, 0.21), '#d6b25a', '#e3c57a', '#f2dfa6', 0.34, 0.5)
    # fine linen weave
    weave = wave(nt, mapping(nt, uv, scale=(1, 1, 1)), scale=90.0, distortion=0.2, detail=0.0, direction='X')
    weave2 = wave(nt, mapping(nt, uv, scale=(1, 1, 1)), scale=90.0, distortion=0.2, detail=0.0, direction='Y')
    wv = math(nt, 'ADD', weave.outputs['Fac'], weave2.outputs['Fac'])
    c = mix_rgb(nt, 0.06, c, ramp(nt, wv, [(0.3, '#5a5346'), (0.9, '#fff6e0'), (1.4, '#fff6e0')]), blend='OVERLAY')
    rough = ramp(nt, noise(nt, mapping(nt, uv, scale=(2, 2, 1)), scale=4.0, detail=3.0).outputs['Fac'], [(0.3, 0.78), (0.7, 0.9)])
    h = math(nt, 'ADD', math(nt, 'MULTIPLY', s1, 0.3), math(nt, 'ADD', math(nt, 'MULTIPLY', s2, 0.22), math(nt, 'MULTIPLY', wv, 0.12)))
    return dict(m=m, nt=nt, out=out, emit=emit, bsdf=bsdf, col=c, rough=rough, height=h, bump_strength=0.25, bump_dist=0.006)


BUILDERS = {
    "marble_white": mat_marble_white, "marble_black": mat_marble_black, "terrazzo_cream": mat_terrazzo,
    "concrete_floor": mat_concrete, "wood_walnut": mat_wood_walnut, "wood_oak": mat_wood_oak,
    "wood_teak": mat_wood_teak, "stone_slate": mat_slate, "pool_tile": mat_pool_tile,
    "wallpaper_tropical": mat_wallpaper,
}


def bake_set(name, root):
    t0 = time.time()
    C.reset_scene()
    sc = bpy.context.scene
    res = RES[name]
    data = BUILDERS[name]()
    nt, out, emit, bsdf = data["nt"], data["out"], data["emit"], data["bsdf"]
    # wire material
    link(nt, data["col"], emit.inputs['Color'])
    emit.inputs['Strength'].default_value = 1.0
    link(nt, data["col"], bsdf.inputs['Base Color'])
    link(nt, data["rough"], bsdf.inputs['Roughness'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = data.get("bump_strength", 0.2)
    bump.inputs['Distance'].default_value = data.get("bump_dist", 0.01)
    link(nt, data["height"], bump.inputs['Height'])
    link(nt, bump.outputs['Normal'], bsdf.inputs['Normal'])
    m = data["m"]
    # bake plane 1x1 with UV 0..1
    me = bpy.data.meshes.new("BakePlane")
    me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, (u, v) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = (u, v)
    me.update()
    obj = bpy.data.objects.new("BakePlane", me)
    sc.collection.objects.link(obj)
    me.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = False
    sc.render.bake.margin = 2
    sc.render.bake.use_clear = True
    # target image texture node
    img_node = nt.nodes.new('ShaderNodeTexImage')
    nt.nodes.active = img_node
    img_node.select = True

    def do_bake(kind, img_name, color_space):
        img = bpy.data.images.new(img_name, res, res, alpha=False)
        img.colorspace_settings.name = color_space
        img_node.image = img
        nt.nodes.active = img_node
        for n in nt.nodes:
            n.select = False
        img_node.select = True
        if kind == 'NORMAL':
            nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
            sc.render.bake.normal_space = 'TANGENT'
            bpy.ops.object.bake(type='NORMAL', margin=2, use_clear=True)
        elif kind == 'ROUGH':
            nt.links.new(data["rough"], emit.inputs['Color'])
            nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
            bpy.ops.object.bake(type='EMIT', margin=2, use_clear=True)
        else:
            nt.links.new(data["col"], emit.inputs['Color'])
            nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
            bpy.ops.object.bake(type='EMIT', margin=2, use_clear=True)
        path = os.path.join(root, f"{name}_{img_name}.png")
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        return path

    do_bake('EMIT', 'albedo', 'sRGB')
    do_bake('ROUGH', 'rough', 'Non-Color')
    do_bake('NORMAL', 'normal', 'Non-Color')
    print(f"TEX_SET {name} {res}px in {time.time()-t0:.1f}s")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = args or list(BUILDERS.keys())
    for name in names:
        bake_set(name, C.TEX_DIR)
    print("TEXTURES_DONE", len(names))


if __name__ == "__main__":
    main()
