"""Party / entertainment / neon props for the villa party game (Blender 5.2, headless).
Run: "D:/blender/blender.exe" -b --factory-startup --python blender/gen_props_party.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from palette import M, register_material

R = random.Random(7)
EXPORTED = []
PI = math.pi


def reg_mats():
    register_material("MAT_PartyCoral", "#ff6b5e", 0.0, 0.45, coat=0.2)
    register_material("MAT_PartyTeal", "#1fc8c8", 0.0, 0.4, coat=0.2)
    register_material("MAT_PartyYellow", "#ffd23f", 0.0, 0.42, coat=0.2)
    register_material("MAT_PartyCream", "#f6e7d3", 0.0, 0.7)
    register_material("MAT_PartyNavy", "#161d36", 0.1, 0.4, coat=0.2)
    register_material("MAT_PartyPink", "#ff7fb0", 0.0, 0.42, coat=0.2)
    register_material("MAT_PartyScreen", "#101a2e", 0.0, 0.2, emission_hex="#3fd8ff", emission_strength=0.6, coat=0.4)
    register_material("MAT_PartyMarbleDark", "#23222b", 0.05, 0.14, coat=0.6)
    register_material("MAT_PartySunsetPurple", "#8a45ff", 0.0, 0.2, emission_hex="#7a35ff", emission_strength=1.8)
    register_material("MAT_PartySunsetPink", "#ff5a95", 0.0, 0.2, emission_hex="#ff4585", emission_strength=2.0)
    register_material("MAT_PartySunsetGold", "#ffc24a", 0.0, 0.2, emission_hex="#ffb02e", emission_strength=2.2)
    register_material("MAT_PartyWave", "#1a6fe0", 0.0, 0.2, emission_hex="#1464dc", emission_strength=1.5)
    register_material("MAT_PartyWaveDark", "#0c3690", 0.0, 0.2, emission_hex="#0a2f80", emission_strength=1.1)
    register_material("MAT_PartyStageFloor", "#1a1d2a", 0.0, 0.3, coat=0.3)


def bx(p, name, size, loc, mat, bevel=0.008, seg=1, rot=(0, 0, 0)):
    p.append(C.box(name, size, loc, mat, bevel=bevel, seg=seg, rot=rot))


def cy(p, name, r, h, loc, mat, verts=18, rot=(0, 0, 0), r2=None, bevel=0.0, seg=1):
    p.append(C.cyl(name, r, h, loc, mat, verts=verts, rot=rot, r2=r2, bevel=bevel, seg=seg))


def sp(p, name, r, loc, mat, scale=(1, 1, 1), seg=14, rings=8, rot=(0, 0, 0)):
    p.append(C.sphere(name, r, loc, mat, scale=scale, rot=rot, seg=seg, rings=rings))


def tor(p, name, Rr, r, loc, mat, rot=(0, 0, 0), sm=24, sn=8):
    p.append(C.torus(name, Rr, r, loc, mat, rot=rot, seg_major=sm, seg_minor=sn))


def rod(p, name, p1, p2, r, mat, verts=10, r2=None):
    p.append(C.tube(name, p1, p2, r, mat, verts=verts, r2=r2))


def finish(parts, key):
    mesh = C.join(parts, key)
    C.export_glb(key + ".glb", [mesh])
    bpy.context.view_layer.update()
    mn, mx = C.bounds_of([mesh])
    tris = sum(max(1, len(pl.vertices) - 2) for pl in mesh.data.polygons)
    print("BBOX %s x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f] tris=%d" % (key, mn.x, mx.x, mn.y, mx.y, mn.z, mx.z, tris))
    EXPORTED.append(key)
    return mesh


# ---------------------------------------------------------------- neon signs
def neon_sign(key, body, size, mat):
    """Upright extruded neon sign, bottom centred on ground, facing -Y."""
    p = []
    z0 = 0.078
    ext = 0.014
    t = C.text_mesh(key + "_txt", body, size=size, extrude=ext, loc=(0, 0, z0),
                    rot=(PI / 2, 0, 0), mat=mat, align_x='CENTER', align_y='BOTTOM')
    bpy.context.view_layer.update()
    mn, mx = C.bounds_of([t])
    t.location.z += (z0 - mn.z)
    bpy.context.view_layer.update()
    mn, mx = C.bounds_of([t])
    p.append(t)
    w = mx.x - mn.x
    h = mx.z - mn.z
    # dark acrylic backboard + gold frame
    bw = w + 0.18
    bh = h + 0.12
    bz = z0 - 0.045 + bh / 2
    bx(p, "back", (bw, 0.022, bh), (0, 0.060, bz), "MAT_PartyNavy", bevel=0.006, seg=2)
    bx(p, "frame_t", (bw + 0.016, 0.014, 0.014), (0, 0.052, bz + bh / 2), "MAT_Gold", bevel=0.003)
    bx(p, "frame_b", (bw + 0.016, 0.014, 0.014), (0, 0.052, bz - bh / 2), "MAT_Gold", bevel=0.003)
    for sx in (-1, 1):
        bx(p, "frame_s", (0.014, 0.014, bh + 0.016), (sx * (bw / 2 + 0.004), 0.052, bz), "MAT_Gold", bevel=0.003)
    # standoffs between backboard and letters
    for sx in (-1, 1):
        for zz in (z0 + h * 0.25, z0 + h * 0.75):
            xx = sx * min(w * 0.33, bw / 2 - 0.10)
            cy(p, "peg", 0.009, 0.036, (xx, 0.036, zz), "MAT_Gold", verts=10, rot=(PI / 2, 0, 0))
    # base plinth + gold trim + glow bar
    pw = max(w + 0.26, 0.62)
    bx(p, "plinth", (pw, 0.15, 0.052), (0, 0.022, 0.026), "MAT_BlackGloss", bevel=0.012, seg=2)
    bx(p, "plinth_gold", (pw + 0.008, 0.156, 0.012), (0, 0.022, 0.052), "MAT_Gold", bevel=0.003)
    bx(p, "glow", (pw - 0.08, 0.012, 0.014), (0, -0.050, 0.034), mat, bevel=0.003)
    for sx in (-1, 1):
        cy(p, "foot", 0.022, 0.016, (sx * (pw / 2 - 0.09), 0.022, 0.008), "MAT_BlackMetal", verts=12)
    finish(p, key)


NEON_SIGNS = [
    ("neon_party", "PARTY", 0.42, "MAT_NeonPink"),
    ("neon_vibes", "GOOD VIBES", 0.36, "MAT_NeonCyan"),
    ("neon_bar", "BAR", 0.5, "MAT_NeonGold"),
    ("neon_live", "LIVE", 0.42, "MAT_NeonPink"),
    ("neon_spa", "SPA", 0.46, "MAT_NeonMint"),
    ("neon_love", "LOVE", 0.42, "MAT_NeonPink"),
    ("neon_sunset", "SUNSET", 0.4, "MAT_NeonGold"),
    ("neon_b1", "LEVEL B1", 0.36, "MAT_NeonPurple"),
    ("neon_vip", "VIP", 0.5, "MAT_NeonGold"),
    ("neon_glow", "GLOW", 0.46, "MAT_NeonPink"),
]


def build_neons():
    for key, body, size, mat in NEON_SIGNS:
        C.reset_scene()
        neon_sign(key, body, size, mat)


# ---------------------------------------------------------------- dance tile
def build_dance_tile():
    p = []
    bx(p, "core", (0.99, 0.99, 0.036), (0, 0, 0.018), "MAT_BlackMetal", bevel=0.01, seg=2)
    bx(p, "inner", (0.85, 0.85, 0.008), (0, 0, 0.036), "MAT_Carbon", bevel=0.002)
    # rounded-look frame rails + gold corner caps
    for s in (-1, 1):
        bx(p, "rail_x", (0.99, 0.075, 0.05), (0, s * 0.4575, 0.025), "MAT_BlackMetal", bevel=0.012, seg=2)
        bx(p, "rail_y", (0.075, 0.84, 0.05), (s * 0.4575, 0, 0.025), "MAT_BlackMetal", bevel=0.012, seg=2)
        bx(p, "gold_x", (0.70, 0.016, 0.012), (0, s * 0.448, 0.047), "MAT_Gold", bevel=0.003)
        bx(p, "gold_y", (0.016, 0.70, 0.012), (s * 0.448, 0, 0.047), "MAT_Gold", bevel=0.003)
        for sy in (-1, 1):
            bx(p, "cap", (0.082, 0.082, 0.05), (s * 0.455, sy * 0.455, 0.025), "MAT_GoldBrushed", bevel=0.014, seg=2)
    # emissive pattern (MAT_DanceTile): outer ring, inner ring, diamond, side strips
    tor(p, "ring_o", 0.325, 0.010, (0, 0, 0.0425), "MAT_DanceTile", sm=36, sn=6)
    tor(p, "ring_i", 0.175, 0.008, (0, 0, 0.0425), "MAT_DanceTile", sm=28, sn=6)
    bx(p, "diamond", (0.21, 0.21, 0.007), (0, 0, 0.043), "MAT_DanceTile", bevel=0.0, rot=(0, 0, PI / 4))
    bx(p, "diamond_c", (0.105, 0.105, 0.008), (0, 0, 0.044), "MAT_NeonCyan", bevel=0.0, rot=(0, 0, PI / 4))
    for s in (-1, 1):
        bx(p, "strip_x", (0.50, 0.016, 0.007), (0, s * 0.275, 0.043), "MAT_NeonPink", bevel=0.0)
        bx(p, "strip_y", (0.016, 0.50, 0.007), (s * 0.275, 0, 0.043), "MAT_NeonPink", bevel=0.0)
        for sy in (-1, 1):
            bx(p, "corner_tri", (0.085, 0.085, 0.007), (s * 0.34, sy * 0.34, 0.043), "MAT_LEDCool", bevel=0.0, rot=(0, 0, PI / 4))
    finish(p, "dance_tile")


# ---------------------------------------------------------------- disco ball
def build_disco_ball():
    p = []
    cz = 0.30
    rad = 0.266
    sp(p, "ball", 0.262, (0, 0, cz), "MAT_Mirror", seg=28, rings=16)
    bands = [0.42, 0.82, 1.20, 1.571, 1.94, 2.32, 2.72]
    for bi, phi in enumerate(bands):
        n = max(5, int(round(11 * math.sin(phi))))
        for i in range(n):
            th = 2 * PI * (i + (0.5 if bi % 2 else 0.0)) / n
            nrm = (math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi))
            loc = (rad * nrm[0], rad * nrm[1], cz + rad * nrm[2])
            mat = "MAT_Gold" if (i + bi) % 3 == 0 else ("MAT_GoldBrushed" if (i + bi) % 3 == 1 else "MAT_Silver")
            bx(p, "facet", (0.068, 0.068, 0.012), loc, mat, bevel=0.003, rot=(0, phi, th))
    cy(p, "crown", 0.058, 0.05, (0, 0, 0.575), "MAT_Gold", verts=20, bevel=0.008)
    tor(p, "crown_ring", 0.05, 0.012, (0, 0, 0.606), "MAT_GoldBrushed", sm=20, sn=8)
    cy(p, "pole", 0.014, 0.23, (0, 0, 0.715), "MAT_BlackMetal", verts=12)
    cy(p, "collar", 0.032, 0.03, (0, 0, 0.83), "MAT_GoldBrushed", verts=16, bevel=0.006)
    tor(p, "eye", 0.026, 0.009, (0, 0, 0.846), "MAT_Silver", rot=(PI / 2, 0, 0), sm=16, sn=6)
    finish(p, "disco_ball")


# ---------------------------------------------------------------- speaker stack
def build_speaker_stack():
    p = []
    # casters
    for sx in (-1, 1):
        for sy in (-1, 1):
            cy(p, "tyre", 0.048, 0.046, (sx * 0.27, sy * 0.25, 0.048), "MAT_Rubber", verts=16, rot=(0, PI / 2, 0))
            cy(p, "hub", 0.022, 0.05, (sx * 0.27, sy * 0.25, 0.048), "MAT_Silver", verts=10, rot=(0, PI / 2, 0))
            bx(p, "fork", (0.07, 0.06, 0.055), (sx * 0.27, sy * 0.25, 0.108), "MAT_BlackMetal", bevel=0.01)
    bx(p, "skid", (0.62, 0.56, 0.035), (0, 0, 0.135), "MAT_BlackMetal", bevel=0.01)
    # lower cabinet (sub)
    bx(p, "sub_box", (0.72, 0.68, 0.84), (0, 0, 0.57), "MAT_Carbon", bevel=0.03, seg=2)
    bx(p, "sub_face", (0.66, 0.025, 0.76), (0, -0.34, 0.57), "MAT_BlackGloss", bevel=0.01, seg=2)
    fy = -0.352
    cy(p, "sub_cone", 0.205, 0.11, (0, fy - 0.045, 0.54), "MAT_SpeakerCone", verts=32, r2=0.078, rot=(PI / 2, 0, 0))
    tor(p, "sub_surround", 0.205, 0.026, (0, fy - 0.005, 0.54), "MAT_Rubber", rot=(PI / 2, 0, 0), sm=32, sn=8)
    tor(p, "sub_ring", 0.238, 0.014, (0, fy - 0.012, 0.54), "MAT_SpeakerRing", rot=(PI / 2, 0, 0), sm=32, sn=6)
    cy(p, "sub_cap", 0.082, 0.035, (0, fy - 0.105, 0.54), "MAT_BlackGloss", verts=24, bevel=0.01, rot=(PI / 2, 0, 0))
    sp(p, "sub_dome", 0.07, (0, fy - 0.115, 0.54), "MAT_BlackGloss", scale=(1, 1, 0.45), rot=(PI / 2, 0, 0), seg=18, rings=8)
    tor(p, "sub_neon", 0.30, 0.012, (0, fy - 0.008, 0.57), "MAT_NeonCyan", rot=(PI / 2, 0, 0), sm=36, sn=6)
    # bass reflex ports + handle
    for sx in (-1, 1):
        cy(p, "port", 0.032, 0.05, (sx * 0.25, fy - 0.005, 0.185), "MAT_BlackMetal", verts=14, rot=(PI / 2, 0, 0))
        bx(p, "handle", (0.045, 0.20, 0.06), (sx * 0.365, 0, 0.80), "MAT_BlackMetal", bevel=0.012)
    # gold piping on lower cabinet
    bx(p, "sub_trim_t", (0.72, 0.69, 0.018), (0, 0, 0.986), "MAT_Gold", bevel=0.005)
    # upper cabinet (full range)
    bx(p, "top_box", (0.72, 0.66, 1.01), (0, 0.01, 1.475), "MAT_Carbon", bevel=0.03, seg=2)
    bx(p, "top_face", (0.66, 0.025, 0.93), (0, -0.32, 1.475), "MAT_BlackGloss", bevel=0.01, seg=2)
    ty = -0.333
    for zz in (1.24, 1.56):
        cy(p, "wf_cone", 0.142, 0.075, (0, ty - 0.03, zz), "MAT_SpeakerCone", verts=28, r2=0.055, rot=(PI / 2, 0, 0))
        tor(p, "wf_sur", 0.142, 0.02, (0, ty - 0.004, zz), "MAT_Rubber", rot=(PI / 2, 0, 0), sm=28, sn=6)
        tor(p, "wf_ring", 0.168, 0.011, (0, ty - 0.010, zz), "MAT_SpeakerRing", rot=(PI / 2, 0, 0), sm=28, sn=6)
        cy(p, "wf_cap", 0.056, 0.028, (0, ty - 0.073, zz), "MAT_BlackGloss", verts=20, bevel=0.008, rot=(PI / 2, 0, 0))
    # horn tweeter
    cy(p, "horn", 0.032, 0.13, (0, ty - 0.05, 1.86), "MAT_BlackMetal", verts=20, r2=0.105, rot=(PI / 2, 0, 0))
    cy(p, "horn_rim", 0.108, 0.022, (0, ty - 0.118, 1.86), "MAT_Silver", verts=20, rot=(PI / 2, 0, 0))
    bx(p, "led_bar", (0.46, 0.014, 0.028), (0, ty - 0.012, 1.035), "MAT_NeonCyan", bevel=0.004)
    # metal corner protectors (front + top)
    for cx in (-0.325, 0.325):
        for cz in (0.195, 1.03, 1.92):
            for sy in (-1, 1):
                yy = -0.325 if sy < 0 else 0.345
                bx(p, "corner", (0.10, 0.085, 0.11), (cx, yy, cz), "MAT_Silver", bevel=0.018, seg=2)
    bx(p, "top_plate", (0.74, 0.68, 0.045), (0, 0.01, 2.0025), "MAT_BlackGloss", bevel=0.014, seg=2)
    bx(p, "top_gold", (0.70, 0.64, 0.012), (0, 0.01, 2.028), "MAT_Gold", bevel=0.004)
    for sx in (-1, 1):
        bx(p, "top_post", (0.045, 0.045, 0.035), (sx * 0.22, 0.01, 2.045), "MAT_BlackMetal", bevel=0.008)
    rod(p, "top_handle", (-0.22, 0.01, 2.05), (0.22, 0.01, 2.05), 0.014, "MAT_GoldBrushed", verts=10)
    finish(p, "speaker_stack")


# ---------------------------------------------------------------- dj booth
def build_dj_booth():
    p = []
    # feet + body + top
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(p, "foot", (0.18, 0.12, 0.05), (sx * 1.24, sy * 0.34, 0.025), "MAT_BlackMetal", bevel=0.012)
    bx(p, "body", (2.82, 0.90, 0.93), (0, 0.02, 0.505), "MAT_Carbon", bevel=0.025, seg=2)
    bx(p, "top", (2.86, 1.0, 0.065), (0, 0, 1.0175), "MAT_BlackGloss", bevel=0.02, seg=2)
    bx(p, "top_gold_f", (2.90, 0.022, 0.028), (0, -0.497, 1.026), "MAT_Gold", bevel=0.006)
    bx(p, "top_gold_b", (2.90, 0.022, 0.028), (0, 0.497, 1.026), "MAT_Gold", bevel=0.006)
    for sx in (-1, 1):
        bx(p, "top_gold_s", (0.022, 1.0, 0.028), (sx * 1.448, 0, 1.026), "MAT_Gold", bevel=0.006)
        cy(p, "side_handle", 0.018, 0.34, (sx * 1.418, 0.05, 0.80), "MAT_GoldBrushed", verts=12)
        for sy in (-1, 1):
            bx(p, "handle_mount", (0.03, 0.04, 0.06), (sx * 1.41, 0.05 + sy * 0.15, 0.80), "MAT_GoldBrushed", bevel=0.006)
    # front recessed panel + gold frame
    bx(p, "panel", (2.56, 0.03, 0.72), (0, -0.437, 0.55), "MAT_BlackGloss", bevel=0.012, seg=2)
    bx(p, "frame_t", (2.62, 0.024, 0.024), (0, -0.454, 0.922), "MAT_Gold", bevel=0.005)
    bx(p, "frame_b", (2.62, 0.024, 0.024), (0, -0.454, 0.178), "MAT_Gold", bevel=0.005)
    bx(p, "frame_l", (0.024, 0.024, 0.77), (-1.298, -0.454, 0.55), "MAT_Gold", bevel=0.005)
    bx(p, "frame_r", (0.024, 0.024, 0.77), (1.298, -0.454, 0.55), "MAT_Gold", bevel=0.005)
    bx(p, "screen_band", (2.46, 0.016, 0.60), (0, -0.456, 0.55), "MAT_PartyScreen", bevel=0.004)
    # equaliser bars (left/right, mirrored above & below baseline)
    hs = [0.14, 0.27, 0.20, 0.34, 0.17, 0.30, 0.23, 0.11, 0.29, 0.36, 0.15, 0.22, 0.33, 0.19]
    cols = ["MAT_NeonCyan", "MAT_NeonPink", "MAT_NeonCyan", "MAT_NeonGold"]
    base_z = 0.56
    for gi, side in enumerate((-1, 1)):
        gx = side * 0.735
        bx(p, "eq_back", (1.14, 0.012, 0.50), (gx, -0.466, base_z), "MAT_Carbon", bevel=0.0)
        for i in range(14):
            h = hs[i if side < 0 else 13 - i]
            x = gx - 0.494 + i * 0.076
            mat = cols[(i + gi) % 4]
            bx(p, "eq_u", (0.046, 0.02, h), (x, -0.474, base_z + h / 2 + 0.008), mat, bevel=0.004)
            bx(p, "eq_l", (0.046, 0.02, h * 0.45), (x, -0.474, base_z - h * 0.225 - 0.008), mat, bevel=0.004)
    # centre emblem
    tor(p, "em_o", 0.155, 0.016, (0, -0.472, base_z), "MAT_NeonPink", rot=(PI / 2, 0, 0), sm=32, sn=6)
    tor(p, "em_i", 0.098, 0.011, (0, -0.472, base_z), "MAT_NeonCyan", rot=(PI / 2, 0, 0), sm=24, sn=6)
    bx(p, "em_d", (0.115, 0.022, 0.115), (0, -0.474, base_z), "MAT_NeonGold", bevel=0.004, rot=(0, PI / 4, 0))
    for sx in (-1, 1):
        bx(p, "em_dot", (0.03, 0.022, 0.03), (sx * 0.255, -0.472, base_z), "MAT_NeonGold", bevel=0.004, rot=(0, PI / 4, 0))
    # bottom under-glow
    bx(p, "glow_l", (1.10, 0.03, 0.024), (-0.62, -0.45, 0.085), "MAT_NeonCyan", bevel=0.006)
    bx(p, "glow_r", (1.10, 0.03, 0.024), (0.62, -0.45, 0.085), "MAT_NeonPink", bevel=0.006)
    bx(p, "glow_c", (0.10, 0.03, 0.05), (0, -0.45, 0.09), "MAT_Gold", bevel=0.008, rot=(0, PI / 4, 0))
    # ---- decks (CDJs)
    for s, lab in ((-1, "MAT_NeonPink"), (1, "MAT_NeonCyan")):
        cx = s * 0.76
        yb = -0.10
        bx(p, "cdj", (0.44, 0.46, 0.055), (cx, yb, 1.0775), "MAT_BlackGloss", bevel=0.014, seg=2)
        bx(p, "cdj_plate", (0.40, 0.42, 0.012), (cx, yb, 1.109), "MAT_Carbon", bevel=0.004)
        cy(p, "platter", 0.132, 0.028, (cx, yb - 0.03, 1.128), "MAT_BlackMetal", verts=32, bevel=0.006)
        tor(p, "platter_ring", 0.124, 0.008, (cx, yb - 0.03, 1.141), "MAT_Silver", sm=32, sn=6)
        tor(p, "groove", 0.085, 0.004, (cx, yb - 0.03, 1.1435), "MAT_BlackGloss", sm=28, sn=4)
        cy(p, "label", 0.046, 0.01, (cx, yb - 0.03, 1.146), lab, verts=24)
        tor(p, "label_ring", 0.03, 0.004, (cx, yb - 0.03, 1.151), "MAT_WhiteGloss", sm=20, sn=4)
        cy(p, "spindle", 0.006, 0.03, (cx, yb - 0.03, 1.158), "MAT_Chrome", verts=10)
        # tonearm
        ax, ay = cx - s * 0.165, yb + 0.155
        cy(p, "arm_base", 0.034, 0.028, (ax, ay, 1.13), "MAT_Silver", verts=18, bevel=0.006)
        cy(p, "arm_post", 0.014, 0.07, (ax, ay, 1.16), "MAT_GoldBrushed", verts=12)
        rod(p, "arm", (ax, ay, 1.192), (ax + s * 0.115, ay - 0.205, 1.162), 0.009, "MAT_GoldBrushed", verts=10)
        bx(p, "headshell", (0.032, 0.07, 0.016), (ax + s * 0.127, ay - 0.225, 1.160), "MAT_BlackGloss", bevel=0.005, rot=(0.12, 0, s * 0.48))
        cy(p, "weight", 0.021, 0.04, (ax - s * 0.012, ay + 0.035, 1.192), "MAT_BlackMetal", verts=14, rot=(PI / 2, 0, 0))
        # display + buttons
        bx(p, "disp", (0.15, 0.052, 0.006), (cx, yb + 0.185, 1.119), "MAT_ScreenOn", bevel=0.0)
        for bi, (bmat, dy) in enumerate(((("MAT_PlasticRed"), -0.045), ("MAT_PlasticYellow", 0.0), (lab, 0.045))):
            bx(p, "btn", (0.075, 0.034, 0.014), (cx + 0.13 * (bi - 1) + 0.0, yb - 0.215, 1.121), bmat, bevel=0.005)
        # small cue button row along right edge
        for k in range(3):
            bx(p, "cue", (0.022, 0.022, 0.012), (cx + s * 0.18, yb + 0.05 - k * 0.045, 1.118), "MAT_PlasticWhite", bevel=0.004)
        # cable to mixer
        rod(p, "cab1", (cx - s * 0.20, yb + 0.10, 1.058), (cx - s * 0.26, yb + 0.26, 1.056), 0.008, "MAT_Rubber", verts=8)
        rod(p, "cab2", (cx - s * 0.26, yb + 0.26, 1.056), (s * 0.24, -0.02, 1.056), 0.008, "MAT_Rubber", verts=8)
    # ---- mixer
    bx(p, "mixer", (0.52, 0.42, 0.07), (0, -0.17, 1.085), "MAT_BlackGloss", bevel=0.014, seg=2)
    bx(p, "mixer_plate", (0.48, 0.38, 0.01), (0, -0.17, 1.124), "MAT_Carbon", bevel=0.003)
    for c in range(5):
        for r in range(3):
            kx = -0.16 + c * 0.08
            ky = -0.30 + r * 0.055
            kk = c + r
            cy(p, "knob", 0.019, 0.026, (kx, ky, 1.141), "MAT_Silver" if kk % 2 else "MAT_PlasticWhite", verts=14, bevel=0.004)
            bx(p, "k_ind", (0.006, 0.016, 0.005), (kx, ky + 0.007, 1.1555), "MAT_NeonPink" if kk % 3 == 0 else "MAT_BlackGloss", bevel=0.0, rot=(0, 0, 0.6 * ((c * 3 + r) % 5 - 2)))
    for c in range(5):
        fx = -0.16 + c * 0.08
        bx(p, "fader_slot", (0.012, 0.105, 0.006), (fx, -0.075, 1.131), "MAT_BlackMetal", bevel=0.0)
        fy = -0.075 + ((c * 2) % 5 - 2) * 0.018
        bx(p, "fader_cap", (0.034, 0.022, 0.024), (fx, fy, 1.145), "MAT_PlasticWhite" if c % 2 else "MAT_PlasticRed", bevel=0.006)
    bx(p, "vu_l", (0.11, 0.04, 0.006), (-0.11, -0.005, 1.131), "MAT_ScreenSunset", bevel=0.0)
    bx(p, "vu_r", (0.11, 0.04, 0.006), (0.11, -0.005, 1.131), "MAT_ScreenMagenta", bevel=0.0)
    cy(p, "crossfader", 0.014, 0.02, (0, 0.005, 1.14), "MAT_Gold", verts=12, rot=(0, PI / 2, 0))
    # ---- laptop
    bx(p, "lap_base", (0.36, 0.24, 0.016), (0, 0.295, 1.060), "MAT_Silver", bevel=0.006, seg=2)
    bx(p, "lap_keys", (0.30, 0.115, 0.004), (0, 0.325, 1.070), "MAT_BlackGloss", bevel=0.0)
    bx(p, "lap_pad", (0.09, 0.05, 0.003), (0, 0.215, 1.069), "MAT_Silver", bevel=0.0)
    a = 0.30
    hy, hz = 0.412, 1.068
    cy(p, "hinge", 0.012, 0.30, (0, hy, hz), "MAT_BlackMetal", verts=12, rot=(0, PI / 2, 0))
    sc_y = hy + 0.118 * math.sin(a)
    sc_z = hz + 0.118 * math.cos(a)
    bx(p, "lap_lid", (0.36, 0.016, 0.245), (0, sc_y + 0.008, sc_z), "MAT_Silver", bevel=0.006, seg=2, rot=(-a, 0, 0))
    bx(p, "lap_screen", (0.334, 0.006, 0.214), (0, sc_y - 0.004, sc_z), "MAT_ScreenOn", bevel=0.0, rot=(-a, 0, 0))
    bx(p, "lap_ui", (0.26, 0.004, 0.05), (0, sc_y - 0.010, sc_z - 0.055), "MAT_ScreenMagenta", bevel=0.0, rot=(-a, 0, 0))
    # ---- monitor speakers at both ends
    for s in (-1, 1):
        mx = s * 1.255
        bx(p, "mon_base", (0.20, 0.22, 0.02), (mx, 0.16, 1.06), "MAT_BlackMetal", bevel=0.008)
        cy(p, "mon_pole", 0.026, 0.09, (mx, 0.16, 1.105), "MAT_BlackMetal", verts=14)
        tor(p, "mon_ring", 0.092, 0.008, (mx, 0.036, 1.215), "MAT_NeonPink" if s < 0 else "MAT_NeonCyan", rot=(PI / 2, 0, 0), sm=24, sn=6)
        bx(p, "mon_box", (0.27, 0.27, 0.255), (mx, 0.16, 1.215), "MAT_BlackGloss", bevel=0.028, seg=2, rot=(0, s * 0.10, 0))
        cy(p, "mon_cone", 0.078, 0.035, (mx, 0.028, 1.185), "MAT_SpeakerCone", verts=24, r2=0.03, rot=(PI / 2, 0, 0))
        tor(p, "mon_sur", 0.08, 0.013, (mx, 0.034, 1.185), "MAT_Rubber", rot=(PI / 2, 0, 0), sm=24, sn=6)
        cy(p, "mon_cap", 0.03, 0.02, (mx, 0.015, 1.185), "MAT_BlackGloss", verts=16, rot=(PI / 2, 0, 0))
        cy(p, "mon_tw", 0.03, 0.03, (mx, 0.022, 1.285), "MAT_SpeakerCone", verts=16, rot=(PI / 2, 0, 0))
        tor(p, "mon_tw_r", 0.031, 0.006, (mx, 0.028, 1.285), "MAT_Silver", rot=(PI / 2, 0, 0), sm=16, sn=4)
    # power strip + cable on table back
    bx(p, "strip", (0.34, 0.06, 0.03), (0.95, 0.40, 1.066), "MAT_PlasticWhite", bevel=0.006)
    for k in range(3):
        bx(p, "socket", (0.05, 0.03, 0.008), (0.83 + k * 0.06 + 0.0, 0.40, 1.083), "MAT_BlackGloss", bevel=0.0)
    finish(p, "dj_booth")


# ---------------------------------------------------------------- arcade machine
def build_arcade_machine():
    p = []
    tilt = -0.22                      # screen housing rotation about X
    cx_, cy_, cz_ = 0.0, 0.13, 1.28   # screen housing centre
    nx, ny, nz = 0.0, -math.cos(tilt), math.sin(tilt)   # housing front normal (-Y local)
    uy, uz = math.sin(tilt) * -1.0, math.cos(tilt)      # housing up vector (-Z local is +Y world?) computed below
    # Rx(tilt) applied to local (0,-1,0): (0, -cos t, -sin t) ... use explicit formulas
    ny = -math.cos(tilt)
    nz = -math.sin(tilt)              # tilt=-0.22 -> nz=+0.218
    uy = -math.sin(tilt)
    uz = math.cos(tilt)               # up (0,0,1) -> (0, -sin t, cos t) = (0,0.218,0.976)
    # base / kick / feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(p, "foot", (0.10, 0.10, 0.05), (sx * 0.33, 0.03 + sy * 0.32, 0.025), "MAT_BlackMetal", bevel=0.012)
    bx(p, "kick", (0.82, 0.82, 0.07), (0, 0.03, 0.065), "MAT_BlackMetal", bevel=0.012)
    bx(p, "body", (0.80, 0.78, 0.86), (0, 0.03, 0.50), "MAT_PartyNavy", bevel=0.022, seg=2)
    # side art (cut colour blocks on both sides)
    for s in (-1, 1):
        X = s * 0.404
        bx(p, "art_coral", (0.024, 0.30, 0.30), (X, 0.24, 0.75), "MAT_PartyCoral", bevel=0.004)
        bx(p, "art_teal", (0.024, 0.28, 0.27), (X, -0.17, 0.77), "MAT_PartyTeal", bevel=0.004)
        bx(p, "art_yel", (0.024, 0.30, 0.22), (X, 0.16, 0.25), "MAT_PartyYellow", bevel=0.004)
        bx(p, "art_teal2", (0.024, 0.26, 0.19), (X, -0.20, 0.23), "MAT_PartyTeal", bevel=0.004)
        bx(p, "art_dia", (0.024, 0.15, 0.15), (X, 0.0, 0.50), "MAT_PartyYellow", bevel=0.004, rot=(PI / 4, 0, 0))
        bx(p, "art_pink", (0.024, 0.10, 0.10), (X, 0.28, 0.52), "MAT_PartyPink", bevel=0.004)
        bx(p, "art_cream", (0.024, 0.52, 0.035), (X, 0.01, 0.665), "MAT_PartyCream", bevel=0.0)
        bx(p, "art_cream2", (0.024, 0.035, 0.55), (X, -0.32, 0.42), "MAT_PartyCream", bevel=0.0)
        bx(p, "art_dot", (0.024, 0.09, 0.09), (X, 0.34, 0.40), "MAT_PartyCoral", bevel=0.004, rot=(PI / 4, 0, 0))
        bx(p, "side_gold", (0.026, 0.026, 0.90), (s * 0.408, -0.368, 0.50), "MAT_Gold", bevel=0.006)
    # coin door
    bx(p, "coin_panel", (0.36, 0.035, 0.34), (0, -0.362, 0.34), "MAT_BlackMetal", bevel=0.01, seg=2)
    bx(p, "coin_plate", (0.30, 0.012, 0.24), (0, -0.384, 0.35), "MAT_BlackGloss", bevel=0.006)
    for sx in (-1, 1):
        bx(p, "coin_slot", (0.075, 0.018, 0.10), (sx * 0.085, -0.392, 0.39), "MAT_Silver", bevel=0.006)
        bx(p, "coin_slit", (0.016, 0.01, 0.05), (sx * 0.085, -0.402, 0.395), "MAT_BlackGloss", bevel=0.0)
        bx(p, "reject", (0.045, 0.02, 0.04), (sx * 0.085, -0.392, 0.285), "MAT_NeonRed", bevel=0.006)
    cy(p, "lock", 0.02, 0.022, (0.125, -0.39, 0.475), "MAT_Gold", verts=14, rot=(PI / 2, 0, 0))
    bx(p, "coin_txt", (0.22, 0.012, 0.022), (0, -0.392, 0.475), "MAT_Gold", bevel=0.004)
    # front neon accents
    bx(p, "front_neon_l", (0.024, 0.024, 0.34), (-0.315, -0.37, 0.73), "MAT_NeonCyan", bevel=0.006)
    bx(p, "front_neon_r", (0.024, 0.024, 0.34), (0.315, -0.37, 0.73), "MAT_NeonCyan", bevel=0.006)
    bx(p, "front_neon_t", (0.70, 0.026, 0.026), (0, -0.372, 0.885), "MAT_NeonPink", bevel=0.006)
    # screen housing (tilted)
    bx(p, "housing", (0.80, 0.40, 0.62), (cx_, cy_, cz_), "MAT_PartyNavy", bevel=0.022, seg=2, rot=(tilt, 0, 0))
    bx(p, "bezel", (0.73, 0.04, 0.53), (cx_, cy_ + ny * 0.20, cz_ + nz * 0.20), "MAT_BlackGloss", bevel=0.012, seg=2, rot=(tilt, 0, 0))
    scx, scy, scz = cx_, cy_ + ny * 0.222, cz_ + nz * 0.222
    bx(p, "screen", (0.66, 0.018, 0.46), (scx, scy, scz), "MAT_PartyScreen", bevel=0.0, rot=(tilt, 0, 0))

    def scr(dx, dz, w, h, mat, k=0.014):
        bx(p, "pix", (w, 0.008, h), (scx + dx + nx * k, scy + dy_k(dz, k), scz + dz * uz + nz * k), mat, bevel=0.0, rot=(tilt, 0, 0))

    def dy_k(dz, k):
        return dz * uy + ny * k

    # pixel-art invaders / blocks on the screen
    scr(-0.20, 0.11, 0.13, 0.045, "MAT_NeonPink")
    scr(-0.20, 0.05, 0.085, 0.035, "MAT_NeonPink")
    scr(-0.20, 0.0, 0.035, 0.03, "MAT_NeonGold")
    scr(0.02, 0.13, 0.045, 0.075, "MAT_NeonCyan")
    scr(0.02, 0.07, 0.12, 0.035, "MAT_NeonCyan")
    scr(0.20, 0.09, 0.09, 0.09, "MAT_NeonMint")
    scr(0.09, -0.03, 0.045, 0.045, "MAT_NeonGold")
    scr(-0.13, -0.04, 0.045, 0.045, "MAT_NeonCyan")
    scr(0.27, -0.03, 0.045, 0.045, "MAT_NeonGold")
    for i in range(5):
        scr(-0.22 + i * 0.06, -0.12, 0.04, 0.05, "MAT_NeonMint")
    scr(0.0, -0.09, 0.42, 0.008, "MAT_NeonPink")
    scr(0.13, -0.16, 0.06, 0.02, "MAT_NeonGold")
    # marquee
    mar_a = 0.10
    bx(p, "marquee", (0.82, 0.24, 0.24), (0, 0.045, 1.69), "MAT_PartyNavy", bevel=0.018, seg=2, rot=(mar_a, 0, 0))
    mfy = 0.045 - 0.24 * math.cos(mar_a) / 2 + 0.24 * math.sin(mar_a) / 2 * 0 + 0.0
    mfy = 0.045 - 0.12 * math.cos(mar_a) + 0.0
    mfz = 1.69 + 0.12 * math.sin(mar_a)
    bx(p, "marquee_face", (0.72, 0.016, 0.17), (0, mfy - 0.006, mfz), "MAT_BlackGloss", bevel=0.004, rot=(mar_a, 0, 0))
    bx(p, "marquee_g1", (0.76, 0.022, 0.022), (0, mfy - 0.010, mfz + 0.088), "MAT_NeonGold", bevel=0.005, rot=(mar_a, 0, 0))
    bx(p, "marquee_g2", (0.76, 0.022, 0.022), (0, mfy - 0.010, mfz - 0.088), "MAT_NeonGold", bevel=0.005, rot=(mar_a, 0, 0))
    txt = C.text_mesh("arcade_txt", "ARCADE", size=0.105, extrude=0.010, loc=(0, mfy - 0.022, mfz), rot=(PI / 2, 0, 0), mat="MAT_NeonPink", align_x='CENTER', align_y='CENTER')
    p.append(txt)
    for sx in (-1, 1):
        bx(p, "marquee_star", (0.045, 0.022, 0.045), (sx * 0.315, mfy - 0.012, mfz), "MAT_NeonCyan", bevel=0.004, rot=(mar_a, PI / 4, 0))
    # top canopy + gold trim
    bx(p, "canopy", (0.86, 0.46, 0.055), (0, 0.15, 1.825), "MAT_PartyNavy", bevel=0.02, seg=2)
    bx(p, "canopy_gold", (0.87, 0.47, 0.016), (0, 0.15, 1.800), "MAT_Gold", bevel=0.005)
    bx(p, "canopy_neon", (0.60, 0.02, 0.02), (0, -0.078, 1.842), "MAT_NeonGold", bevel=0.004)
    bx(p, "rear_vent", (0.50, 0.02, 0.10), (0, 0.425, 0.80), "MAT_BlackMetal", bevel=0.006)
    # control deck
    da = 0.40
    dc = (0.0, -0.255, 0.955)
    dn = (0.0, -math.sin(da), math.cos(da))
    du = (0.0, math.cos(da), math.sin(da))
    bx(p, "deck", (0.82, 0.32, 0.075), dc, "MAT_PartyNavy", bevel=0.02, seg=2, rot=(da, 0, 0))
    top = (dc[0], dc[1] + dn[1] * 0.0375, dc[2] + dn[2] * 0.0375)
    bx(p, "deck_art", (0.74, 0.24, 0.008), (top[0], top[1] + dn[1] * 0.004, top[2] + dn[2] * 0.004), "MAT_PartyCream", bevel=0.004, rot=(da, 0, 0))
    bx(p, "deck_art2", (0.30, 0.035, 0.008), (top[0] - 0.06, top[1] + dn[1] * 0.0085, top[2] + dn[2] * 0.0085), "MAT_PartyCoral", bevel=0.0, rot=(da, 0, 0))
    bx(p, "deck_art3", (0.22, 0.035, 0.008), (top[0] + 0.20, top[1] + dn[1] * 0.0085, top[2] + dn[2] * 0.0085), "MAT_PartyTeal", bevel=0.0, rot=(da, 0, 0))

    def dp(dx, dv, lift):
        return (top[0] + dx, top[1] + du[1] * dv + dn[1] * lift, top[2] + du[2] * dv + dn[2] * lift)

    bx(p, "deck_edge", (0.84, 0.04, 0.04), (dc[0], dc[1] + du[1] * -0.158, dc[2] + du[2] * -0.158), "MAT_Gold", bevel=0.01, seg=2, rot=(da, 0, 0))
    # joystick + buttons
    jb = dp(-0.21, 0.0, 0.01)
    cy(p, "joy_base", 0.056, 0.022, jb, "MAT_BlackMetal", verts=20, rot=(da, 0, 0), bevel=0.005)
    js = dp(-0.21, 0.0, 0.075)
    cy(p, "joy_shaft", 0.015, 0.14, js, "MAT_Silver", verts=12, rot=(da, 0, 0))
    jt = dp(-0.21, 0.0, 0.155)
    sp(p, "joy_ball", 0.042, jt, "MAT_PlasticRed", seg=18, rings=10)
    for i, (bm, bx_, bv_) in enumerate((("MAT_PlasticYellow", 0.07, 0.055), ("MAT_PlasticBlue", 0.07, -0.055),
                                        ("MAT_PlasticPink", 0.17, 0.055), ("MAT_PlasticMint", 0.17, -0.055),
                                        ("MAT_PlasticRed", 0.27, 0.055), ("MAT_PlasticWhite", 0.27, -0.055))):
        b0 = dp(bx_, bv_, 0.008)
        cy(p, "btn_ring", 0.043, 0.012, b0, "MAT_BlackMetal", verts=18, rot=(da, 0, 0))
        b1 = dp(bx_, bv_, 0.03)
        cy(p, "btn", 0.035, 0.03, b1, bm, verts=18, rot=(da, 0, 0), bevel=0.008)
    finish(p, "arcade_machine")


# ---------------------------------------------------------------- billiard table
def build_billiard_table():
    p = []
    # legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx, ly = sx * 0.95, sy * 0.455
            bx(p, "leg_foot", (0.27, 0.25, 0.05), (lx, ly, 0.025), "MAT_WoodDark", bevel=0.014, seg=2)
            bx(p, "leg_toe", (0.222, 0.202, 0.03), (lx, ly, 0.062), "MAT_Gold", bevel=0.008)
            bx(p, "leg", (0.20, 0.18, 0.54), (lx, ly, 0.33), "MAT_WoodWalnut", bevel=0.03, seg=2)
            bx(p, "leg_band", (0.216, 0.196, 0.03), (lx, ly, 0.555), "MAT_Gold", bevel=0.007)
            bx(p, "leg_plinth", (0.235, 0.215, 0.035), (lx, ly, 0.60), "MAT_WoodDark", bevel=0.01)
    # apron / body
    bx(p, "apron", (2.36, 1.26, 0.20), (0, 0, 0.655), "MAT_WoodWalnut", bevel=0.03, seg=2)
    for sy in (-1, 1):
        for px in (-0.72, 0.0, 0.72):
            bx(p, "apron_panel", (0.56, 0.024, 0.105), (px, sy * 0.634, 0.655), "MAT_WoodDark", bevel=0.014, seg=2)
            for ox in (-0.235, 0.235):
                bx(p, "apron_stud", (0.03, 0.02, 0.03), (px + ox, sy * 0.647, 0.655), "MAT_Gold", bevel=0.008, rot=(0, PI / 4, 0))
        bx(p, "apron_gold", (2.34, 0.022, 0.024), (0, sy * 0.643, 0.582), "MAT_Gold", bevel=0.006)
        for px in (-0.36, 0.36):
            bx(p, "apron_dia", (0.07, 0.02, 0.07), (px * 2.0, sy * 0.648, 0.655), "MAT_Gold", bevel=0.006, rot=(0, PI / 4, 0))
    for sx in (-1, 1):
        bx(p, "apron_gold_s", (0.022, 1.24, 0.024), (sx * 1.183, 0, 0.582), "MAT_Gold", bevel=0.006)
        bx(p, "apron_panel_s", (0.024, 0.52, 0.105), (sx * 1.184, 0, 0.655), "MAT_WoodDark", bevel=0.014, seg=2)
    # felt bed + cushions
    bx(p, "felt", (2.22, 1.12, 0.02), (0, 0, 0.742), "MAT_BilliardFelt", bevel=0.0)
    for sy in (-1, 1):
        bx(p, "cushion_l", (1.94, 0.048, 0.05), (0, sy * 0.497, 0.770), "MAT_BilliardFelt", bevel=0.014, seg=2)
    for sx in (-1, 1):
        bx(p, "cushion_s", (0.048, 0.90, 0.05), (sx * 0.985, 0, 0.770), "MAT_BilliardFelt", bevel=0.014, seg=2)
    # rails
    for sy in (-1, 1):
        bx(p, "rail_l", (2.45, 0.155, 0.075), (0, sy * 0.5975, 0.7825), "MAT_WoodWalnut", bevel=0.022, seg=2)
        for gx in (-0.94, -0.62, -0.32, 0.32, 0.62, 0.94):
            bx(p, "sight", (0.03, 0.03, 0.008), (gx, sy * 0.63, 0.822), "MAT_Gold", bevel=0.004, rot=(0, 0, PI / 4))
    for sx in (-1, 1):
        bx(p, "rail_s", (0.155, 1.04, 0.075), (sx * 1.1475, 0, 0.7825), "MAT_WoodWalnut", bevel=0.022, seg=2)
        for gy in (-0.28, 0.0, 0.28):
            bx(p, "sight_s", (0.03, 0.03, 0.008), (sx * 1.19, gy, 0.822), "MAT_Gold", bevel=0.004, rot=(0, 0, PI / 4))
    # pockets: 4 corners + 2 sides
    pockets = [(-1.128, -0.588), (1.128, -0.588), (-1.128, 0.588), (1.128, 0.588), (0, -0.588), (0, 0.588)]
    for i, (px, py) in enumerate(pockets):
        cy(p, "hole", 0.064, 0.016, (px, py, 0.822), "MAT_Rubber", verts=20)
        tor(p, "pocket_ring", 0.070, 0.019, (px, py, 0.822), "MAT_BlackGloss", sm=22, sn=6)
        tor(p, "pocket_trim", 0.090, 0.008, (px, py, 0.814), "MAT_Gold", sm=22, sn=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(p, "corner_cap", (0.105, 0.105, 0.072), (sx * 1.186, sy * 0.632, 0.752), "MAT_GoldBrushed", bevel=0.022, seg=2)
    for sy in (-1, 1):
        bx(p, "side_plate", (0.17, 0.024, 0.068), (0, sy * 0.668, 0.768), "MAT_Gold", bevel=0.008)
    # balls
    cols = ["MAT_FoodYellow", "MAT_PlasticBlue", "MAT_PlasticRed", "MAT_NeonPurple", "MAT_FoodOrange",
            "MAT_FoodGreen", "MAT_FoodBerry", "MAT_PartyCream", "MAT_PlasticYellow", "MAT_PlasticBlue"]
    rad = 0.0285
    bz = 0.752 + rad
    ci = 0
    for k in range(5):
        for j in range(k + 1):
            bxx = 0.28 + k * 0.0502
            byy = (j - k / 2.0) * 0.0578
            if k == 2 and j == 1:
                mat = "MAT_BlackGloss"
            else:
                mat = cols[ci % len(cols)]
                ci += 1
            sp(p, "ball", rad, (bxx, byy, bz), mat, seg=16, rings=10)
    sp(p, "cue_ball", rad, (-0.58, 0.16, bz), "MAT_WhiteGloss", seg=16, rings=10)
    # triangle rack
    ax, ay = 0.237, 0.0
    bx_, by_ = 0.524, 0.159
    rz = 0.752 + 0.011
    rod(p, "rack_a", (ax, ay, rz), (bx_, by_, rz), 0.010, "MAT_WoodOak", verts=10)
    rod(p, "rack_b", (ax, ay, rz), (bx_, -by_, rz), 0.010, "MAT_WoodOak", verts=10)
    rod(p, "rack_c", (bx_, by_, rz), (bx_, -by_, rz), 0.010, "MAT_WoodOak", verts=10)
    # two cues lying on the felt
    def cue(p1, p2):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        ux, uy_ = dx / L, dy / L
        g = (p1[0] + ux * 0.32, p1[1] + uy_ * 0.32, p1[2])
        rod(p, "cue_grip", p1, g, 0.015, "MAT_BlackGloss", verts=12)
        tor(p, "cue_ring", 0.015, 0.005, g, "MAT_Gold", rot=(PI / 2, 0, math.atan2(uy_, ux)), sm=12, sn=5)
        s0 = (p1[0] + ux * 0.34, p1[1] + uy_ * 0.34, p1[2])
        s1 = (p1[0] + ux * (L - 0.03), p1[1] + uy_ * (L - 0.03), p1[2])
        rod(p, "cue_shaft", s0, s1, 0.011, "MAT_WoodBirch", verts=12, r2=0.006)
        f1 = (p1[0] + ux * (L - 0.008), p1[1] + uy_ * (L - 0.008), p1[2])
        rod(p, "cue_ferrule", s1, f1, 0.0062, "MAT_WhiteGloss", verts=10)
        sp(p, "cue_tip", 0.0065, (p1[0] + ux * L, p1[1] + uy_ * L, p1[2]), "MAT_PlasticBlue", seg=8, rings=6)
    cue((-0.94, -0.32, rz), (-0.12, -0.14, rz))
    cue((-0.90, 0.36, rz), (-0.10, 0.22, rz))
    # chalk cubes
    for (qx, qy) in ((0.06, -0.33), (-0.30, 0.35)):
        bx(p, "chalk", (0.046, 0.046, 0.038), (qx, qy, 0.752 + 0.019), "MAT_WoodDark", bevel=0.006, rot=(0, 0, 0.3))
        bx(p, "chalk_top", (0.036, 0.036, 0.008), (qx, qy, 0.752 + 0.04), "MAT_PlasticBlue", bevel=0.0, rot=(0, 0, 0.3))
    # gold nameplate
    bx(p, "plate", (0.42, 0.022, 0.055), (0, -0.648, 0.655), "MAT_Gold", bevel=0.008)
    finish(p, "billiard_table")


# ---------------------------------------------------------------- tv wall
def build_tv_wall():
    p = []
    # slim bezel / back shell (back toward +Y)
    bx(p, "tv_back", (2.56, 0.05, 1.30), (0, 0.048, 0.83), "MAT_BlackGloss", bevel=0.012, seg=2)
    bx(p, "bez_t", (2.60, 0.09, 0.05), (0, 0.035, 1.475), "MAT_BlackMetal", bevel=0.012, seg=2)
    bx(p, "bez_b", (2.60, 0.09, 0.05), (0, 0.035, 0.185), "MAT_BlackMetal", bevel=0.012, seg=2)
    for sx in (-1, 1):
        bx(p, "bez_s", (0.05, 0.09, 1.32), (sx * 1.275, 0.035, 0.83), "MAT_BlackMetal", bevel=0.012, seg=2)
    bx(p, "gold_t", (2.48, 0.014, 0.012), (0, -0.014, 1.446), "MAT_Gold", bevel=0.003)
    bx(p, "gold_b", (2.48, 0.014, 0.012), (0, -0.014, 0.214), "MAT_Gold", bevel=0.003)
    bx(p, "brand", (0.16, 0.012, 0.012), (0, -0.012, 0.183), "MAT_Gold", bevel=0.003)
    # screen bands (sunset sky)
    bands = [(1.44, 1.22, "MAT_PartySunsetPurple"), (1.22, 1.04, "MAT_PartySunsetPink"),
             (1.04, 0.88, "MAT_ScreenMagenta"), (0.88, 0.78, "MAT_ScreenSunset"),
             (0.78, 0.66, "MAT_PartyWave"), (0.66, 0.50, "MAT_PartyWaveDark"),
             (0.50, 0.36, "MAT_PartyWave"), (0.36, 0.21, "MAT_PartyWaveDark")]
    for zt, zb, mat in bands:
        bx(p, "band", (2.50, 0.02, zt - zb), (0, -0.008, (zt + zb) / 2), mat, bevel=0.0)
    # sun + glow + wave crests
    cy(p, "sun", 0.24, 0.018, (0.42, -0.019, 0.98), "MAT_NeonGold", verts=32, rot=(PI / 2, 0, 0))
    cy(p, "sun_core", 0.17, 0.014, (0.42, -0.029, 0.98), "MAT_PartySunsetGold", verts=28, rot=(PI / 2, 0, 0))
    for k, zz in enumerate((0.83, 0.79, 0.75)):
        bx(p, "sun_cut", (0.62 - k * 0.10, 0.014, 0.022), (0.42, -0.038, zz), "MAT_PartySunsetPink" if k == 0 else "MAT_ScreenSunset", bevel=0.0)
    bx(p, "cloud1", (0.62, 0.014, 0.03), (-0.55, -0.020, 1.30), "MAT_NeonPurple", bevel=0.006)
    bx(p, "cloud2", (0.44, 0.014, 0.028), (-0.40, -0.020, 1.245), "MAT_NeonPink", bevel=0.006)
    bx(p, "cloud3", (0.50, 0.014, 0.028), (0.72, -0.020, 1.36), "MAT_ScreenMagenta", bevel=0.006)
    crests = [(-0.66, 0.72, 0.80, "MAT_NeonCyan"), (0.58, 0.70, 0.62, "MAT_PartySunsetGold"), (-0.15, 0.60, 0.56, "MAT_NeonCyan"),
              (-0.72, 0.46, 0.70, "MAT_PartyWave"), (0.55, 0.44, 0.74, "MAT_NeonBlue"), (-0.20, 0.30, 0.66, "MAT_NeonCyan"),
              (0.70, 0.27, 0.50, "MAT_PartyWave")]
    for cx, cz, cw, cm in crests:
        bx(p, "crest", (cw, 0.014, 0.028), (cx, -0.020, cz), cm, bevel=0.007)
    # wall bracket
    bx(p, "bracket", (0.60, 0.045, 0.46), (0, 0.062, 0.86), "MAT_BlackMetal", bevel=0.01)
    # soundbar
    bx(p, "bar", (1.92, 0.14, 0.105), (0, -0.010, 0.065), "MAT_BlackGloss", bevel=0.022, seg=2)
    bx(p, "grille", (1.82, 0.02, 0.062), (0, -0.082, 0.065), "MAT_Carbon", bevel=0.006)
    bx(p, "bar_gold_t", (1.92, 0.012, 0.012), (0, -0.082, 0.110), "MAT_Gold", bevel=0.003)
    bx(p, "bar_gold_b", (1.92, 0.012, 0.012), (0, -0.082, 0.020), "MAT_Gold", bevel=0.003)
    bx(p, "bar_led", (0.05, 0.012, 0.012), (0, -0.091, 0.065), "MAT_NeonCyan", bevel=0.003)
    for sx in (-1, 1):
        bx(p, "bar_foot", (0.12, 0.10, 0.014), (sx * 0.75, -0.005, 0.007), "MAT_Rubber", bevel=0.004)
        cy(p, "spk", 0.022, 0.01, (sx * 0.90, -0.093, 0.065), "MAT_Gold", verts=12, rot=(PI / 2, 0, 0))
    finish(p, "tv_wall")


# ---------------------------------------------------------------- tv stand
def build_tv_stand():
    p = []
    bx(p, "top", (2.60, 0.50, 0.06), (0, 0, 0.50), "MAT_PartyMarbleDark", bevel=0.016, seg=2)
    bx(p, "gold_edge", (2.58, 0.48, 0.018), (0, 0, 0.462), "MAT_Gold", bevel=0.006)
    bx(p, "cabinet", (2.46, 0.44, 0.32), (0, 0.005, 0.285), "MAT_WoodDark", bevel=0.02, seg=2)
    bx(p, "cab_base", (2.50, 0.46, 0.035), (0, 0.005, 0.137), "MAT_BlackGloss", bevel=0.01)
    for i, dx in enumerate((-0.80, 0.0, 0.80)):
        bx(p, "drawer", (0.765, 0.028, 0.255), (dx, -0.222, 0.30), "MAT_WoodWalnut", bevel=0.012, seg=2)
        bx(p, "pull", (0.30, 0.02, 0.02), (dx, -0.252, 0.355), "MAT_Gold", bevel=0.007)
        for sx in (-1, 1):
            cy(p, "pull_post", 0.010, 0.03, (dx + sx * 0.125, -0.242, 0.355), "MAT_Gold", verts=10, rot=(PI / 2, 0, 0))
        bx(p, "pull_lip", (0.34, 0.03, 0.012), (dx, -0.242, 0.385), "MAT_GoldBrushed", bevel=0.004)
    # legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx, ly = sx * 1.17, sy * 0.16
            cy(p, "leg", 0.017, 0.13, (lx, ly, 0.068), "MAT_Gold", verts=14, r2=0.030, bevel=0.004)
            cy(p, "leg_cap", 0.021, 0.014, (lx, ly, 0.007), "MAT_GoldBrushed", verts=14)
    # glowing under-strip
    bx(p, "led_f", (2.36, 0.02, 0.016), (0, -0.224, 0.112), "MAT_NeonPurple", bevel=0.006)
    for sx in (-1, 1):
        bx(p, "led_s", (0.02, 0.36, 0.016), (sx * 1.238, 0, 0.112), "MAT_NeonPurple", bevel=0.006)
    # game console + controllers + remote + game cases
    bx(p, "console", (0.38, 0.27, 0.052), (-0.58, 0.03, 0.556), "MAT_WhiteGloss", bevel=0.016, seg=2)
    bx(p, "console_core", (0.38, 0.04, 0.03), (-0.58, -0.035, 0.545), "MAT_BlackGloss", bevel=0.006)
    bx(p, "console_neon", (0.34, 0.014, 0.014), (-0.58, -0.062, 0.558), "MAT_NeonCyan", bevel=0.004)
    bx(p, "console_stand", (0.30, 0.20, 0.012), (-0.58, 0.03, 0.536), "MAT_BlackMetal", bevel=0.006)
    for sx in (-1, 1):
        bx(p, "pad", (0.15, 0.07, 0.032), (0.42 + sx * 0.13, -0.115, 0.548), "MAT_BlackGloss" if sx < 0 else "MAT_PlasticPink", bevel=0.014, seg=2, rot=(0, 0, -sx * 0.22))
        for k in range(2):
            cy(p, "pad_btn", 0.011, 0.01, (0.42 + sx * 0.13 - 0.03 + k * 0.06, -0.135, 0.567), "MAT_Gold" if k else "MAT_NeonPink", verts=10)
    bx(p, "remote", (0.045, 0.17, 0.016), (0.16, -0.12, 0.538), "MAT_BlackGloss", bevel=0.007, rot=(0, 0, 0.30))
    bx(p, "remote_btn", (0.03, 0.03, 0.006), (0.165, -0.155, 0.549), "MAT_NeonRed", bevel=0.002, rot=(0, 0, 0.30))
    bx(p, "case1", (0.18, 0.13, 0.02), (0.16, 0.14, 0.54), "MAT_PartyCoral", bevel=0.006, rot=(0, 0, -0.12))
    bx(p, "case2", (0.18, 0.13, 0.02), (0.17, 0.13, 0.561), "MAT_PartyTeal", bevel=0.006, rot=(0, 0, 0.10))
    bx(p, "case3", (0.18, 0.13, 0.02), (0.16, 0.135, 0.582), "MAT_PartyYellow", bevel=0.006, rot=(0, 0, -0.05))
    # low gold decor bowl + orb
    cy(p, "bowl", 0.075, 0.042, (-1.02, 0.05, 0.551), "MAT_CeramicGold", verts=22, r2=0.098, bevel=0.008)
    sp(p, "bowl_orb", 0.032, (-1.02, 0.05, 0.588), "MAT_Gold", seg=16, rings=8)
    finish(p, "tv_stand")


# ---------------------------------------------------------------- cinema screen
def build_cinema_screen():
    p = []
    bx(p, "top_bar", (3.40, 0.13, 0.13), (0, 0.02, 1.885), "MAT_BlackGloss", bevel=0.02, seg=2)
    bx(p, "top_gold", (3.40, 0.016, 0.026), (0, -0.047, 1.862), "MAT_Gold", bevel=0.005)
    bx(p, "stage", (3.40, 0.14, 0.26), (0, 0.02, 0.13), "MAT_BlackGloss", bevel=0.02, seg=2)
    bx(p, "stage_gold", (3.36, 0.018, 0.03), (0, -0.053, 0.232), "MAT_Gold", bevel=0.006)
    bx(p, "stage_led", (2.86, 0.02, 0.016), (0, -0.052, 0.062), "MAT_NeonWarm", bevel=0.006)
    for sx in (-1, 1):
        bx(p, "pillar", (0.09, 0.13, 1.50), (sx * 1.655, 0.02, 1.08), "MAT_BlackGloss", bevel=0.016, seg=2)
        bx(p, "pillar_gold", (0.018, 0.018, 1.46), (sx * 1.600, -0.048, 1.08), "MAT_Gold", bevel=0.005)
        # velvet side curtain with pleats
        bx(p, "curtain", (0.16, 0.075, 1.46), (sx * 1.525, -0.032, 1.08), "MAT_FabricVelvetNavy", bevel=0.03, seg=2)
        for k in range(3):
            cy(p, "pleat", 0.026, 1.42, (sx * (1.475 + k * 0.05), -0.066, 1.08), "MAT_FabricVelvetNavy", verts=14)
        bx(p, "tieback", (0.17, 0.09, 0.045), (sx * 1.52, -0.035, 0.52), "MAT_Gold", bevel=0.012)
        bx(p, "bracket", (0.12, 0.05, 0.50), (sx * 1.0, 0.068, 1.25), "MAT_BlackMetal", bevel=0.008)
    # projection picture: sunset gradient bands (x +-1.43, z 0.26..1.82)
    bx(p, "scr_back", (2.90, 0.025, 1.56), (0, 0.012, 1.04), "MAT_BlackGloss", bevel=0.0)
    bands = [(1.82, 1.66, "MAT_PartySunsetPurple"), (1.66, 1.52, "MAT_PartySunsetPink"),
             (1.52, 1.40, "MAT_ScreenMagenta"), (1.40, 1.28, "MAT_PartySunsetPink"),
             (1.28, 1.14, "MAT_ScreenSunset"), (1.14, 1.00, "MAT_PartySunsetGold"),
             (1.00, 0.86, "MAT_ScreenSunset"), (0.86, 0.74, "MAT_PartySunsetGold"),
             (0.74, 0.56, "MAT_PartyWave"), (0.56, 0.40, "MAT_PartyWaveDark"), (0.40, 0.26, "MAT_PartyWave")]
    for zt, zb, mat in bands:
        bx(p, "band", (2.90, 0.02, zt - zb), (0, -0.004, (zt + zb) / 2), mat, bevel=0.0)
    tor(p, "sun", 0.29, 0.035, (0, -0.012, 0.92), "MAT_NeonGold", rot=(PI / 2, 0, 0), sm=36, sn=6)
    cy(p, "sun_disk", 0.28, 0.018, (0, -0.014, 0.92), "MAT_PartySunsetGold", verts=36, rot=(PI / 2, 0, 0))
    for k, zz in enumerate((0.86, 0.80, 0.74, 0.68)):
        bx(p, "sun_cut", (0.66 + k * 0.07, 0.014, 0.028), (0, -0.026, zz), "MAT_PartyWave" if k % 2 else "MAT_PartyWaveDark", bevel=0.0)
    crests = [(-0.95, 0.70, 1.10, "MAT_NeonCyan"), (0.85, 0.62, 1.00, "MAT_PartySunsetGold"), (-0.62, 0.52, 0.90, "MAT_PartyWave"),
              (0.78, 0.47, 0.95, "MAT_NeonCyan"), (-0.88, 0.36, 1.00, "MAT_PartyWaveDark"), (0.35, 0.32, 0.85, "MAT_NeonBlue"),
              (-0.78, 0.30, 0.55, "MAT_PartySunsetPink"), (0.96, 0.30, 0.50, "MAT_PartyWave")]
    for cx, cz, cw, cm in crests:
        bx(p, "crest", (cw, 0.014, 0.026), (cx, -0.024, cz), cm, bevel=0.007)
    bx(p, "cloud_a", (0.80, 0.014, 0.032), (-0.72, -0.022, 1.60), "MAT_NeonPurple", bevel=0.008)
    bx(p, "cloud_b", (0.55, 0.014, 0.028), (-0.52, -0.022, 1.545), "MAT_NeonPink", bevel=0.008)
    bx(p, "cloud_c", (0.72, 0.014, 0.03), (0.76, -0.022, 1.36), "MAT_ScreenMagenta", bevel=0.008)
    finish(p, "cinema_screen")


# ---------------------------------------------------------------- cinema seat
def build_cinema_seat():
    p = []
    vel = "MAT_FabricVelvetRose"
    nvy = "MAT_FabricVelvetNavy"
    cy(p, "base_plate", 0.255, 0.03, (0, 0.02, 0.015), "MAT_GoldBrushed", verts=28, bevel=0.008)
    tor(p, "base_ring", 0.235, 0.012, (0, 0.02, 0.034), "MAT_Gold", sm=28, sn=6)
    cy(p, "column", 0.055, 0.13, (0, 0.02, 0.09), "MAT_Gold", verts=20, bevel=0.008)
    bx(p, "frame", (0.60, 0.56, 0.07), (0, 0.0, 0.17), "MAT_BlackMetal", bevel=0.018, seg=2)
    # seat cushions
    bx(p, "seat", (0.60, 0.58, 0.17), (0, -0.02, 0.285), vel, bevel=0.06, seg=3)
    bx(p, "seat_front", (0.58, 0.16, 0.15), (0, -0.315, 0.275), vel, bevel=0.05, seg=3)
    bx(p, "seat_pipe", (0.56, 0.012, 0.014), (0, -0.22, 0.372), "MAT_Gold", bevel=0.004)
    # reclined backrest + headrest
    ba = -0.14
    by_, bz_ = 0.26, 0.675
    bx(p, "backrest", (0.60, 0.19, 0.62), (0, by_, bz_), vel, bevel=0.06, seg=3, rot=(ba, 0, 0))
    bx(p, "back_shell", (0.63, 0.075, 0.60), (0, by_ + 0.105, bz_ - 0.01), "MAT_BlackGloss", bevel=0.025, seg=2, rot=(ba, 0, 0))
    bx(p, "headrest", (0.50, 0.155, 0.21), (0, by_ + 0.015, 0.955), vel, bevel=0.055, seg=3, rot=(-0.10, 0, 0))
    # tufting buttons on backrest front
    uy_, uz_ = -math.sin(ba), math.cos(ba)   # up along backrest
    fy_, fz_ = -math.cos(ba), -math.sin(ba)  # front normal
    for dx in (-0.18, 0.0, 0.18):
        for du in (-0.11, 0.09):
            sp(p, "tuft", 0.02, (dx, by_ + du * uy_ + 0.098 * fy_, bz_ + du * uz_ + 0.098 * fz_), nvy, seg=10, rings=6)
    # armrests with cup holders
    for sx in (-1, 1):
        bx(p, "arm", (0.115, 0.60, 0.30), (sx * 0.332, 0.0, 0.48), vel, bevel=0.045, seg=3)
        bx(p, "arm_pad", (0.125, 0.58, 0.055), (sx * 0.332, 0.0, 0.645), nvy, bevel=0.025, seg=2)
        cy(p, "cup_ring", 0.046, 0.016, (sx * 0.332, -0.17, 0.672), "MAT_Gold", verts=20, bevel=0.004)
    cy(p, "cup_hole", 0.030, 0.012, (0.332, -0.17, 0.676), "MAT_BlackGloss", verts=18)
    # drink cup on the left armrest
    cy(p, "cup", 0.031, 0.12, (-0.332, -0.17, 0.736), "MAT_PlasticRed", verts=18, r2=0.043, bevel=0.004)
    cy(p, "cup_lid", 0.046, 0.014, (-0.332, -0.17, 0.802), "MAT_PlasticWhite", verts=18, bevel=0.004)
    rod(p, "straw", (-0.324, -0.17, 0.80), (-0.300, -0.16, 0.90), 0.007, "MAT_NeonPink", verts=8)
    finish(p, "cinema_seat")


# ---------------------------------------------------------------- popcorn cart
def build_popcorn_cart():
    p = []
    coral, cream = "MAT_PartyCoral", "MAT_PartyCream"
    # cart body
    bx(p, "cart", (0.86, 0.56, 0.29), (0, 0, 0.425), coral, bevel=0.03, seg=2)
    for i in range(-2, 3):
        bx(p, "stripe_f", (0.07, 0.014, 0.29), (i * 0.145, -0.282, 0.425), cream, bevel=0.004)
        bx(p, "stripe_b", (0.07, 0.014, 0.29), (i * 0.145, 0.282, 0.425), cream, bevel=0.004)
    for sy in (-1, 1):
        bx(p, "stripe_s", (0.014, 0.07, 0.29), (sy * 0.432, 0.0, 0.425), cream, bevel=0.004)
    bx(p, "trim_t", (0.88, 0.58, 0.028), (0, 0, 0.568), "MAT_Gold", bevel=0.007)
    bx(p, "trim_b", (0.88, 0.58, 0.028), (0, 0, 0.288), "MAT_Gold", bevel=0.007)
    bx(p, "trim_m", (0.87, 0.57, 0.016), (0, 0, 0.50), "MAT_GoldBrushed", bevel=0.004)
    # big wheels + axle
    rod(p, "axle", (-0.50, 0.06, 0.20), (0.50, 0.06, 0.20), 0.016, "MAT_GoldBrushed", verts=12)
    for sx in (-1, 1):
        wx = sx * 0.49
        tor(p, "tyre", 0.165, 0.026, (wx, 0.06, 0.20), "MAT_Rubber", rot=(0, PI / 2, 0), sm=28, sn=8)
        tor(p, "rim", 0.140, 0.012, (wx, 0.06, 0.20), "MAT_PartyCream", rot=(0, PI / 2, 0), sm=26, sn=6)
        cy(p, "hub", 0.038, 0.056, (wx, 0.06, 0.20), "MAT_Gold", verts=16, rot=(0, PI / 2, 0), bevel=0.006)
        for k in range(8):
            a = k * PI / 4
            rod(p, "spoke", (wx, 0.06 + 0.03 * math.cos(a), 0.20 + 0.03 * math.sin(a)),
                (wx, 0.06 + 0.145 * math.cos(a), 0.20 + 0.145 * math.sin(a)), 0.007, "MAT_Gold", verts=6)
    # front casters
    for sx in (-1, 1):
        wx = sx * 0.25
        cy(p, "caster", 0.052, 0.04, (wx, -0.315, 0.052), "MAT_Rubber", verts=16, rot=(0, PI / 2, 0))
        cy(p, "caster_hub", 0.02, 0.046, (wx, -0.315, 0.052), "MAT_Gold", verts=10, rot=(0, PI / 2, 0))
        for ox in (-0.028, 0.028):
            bx(p, "fork", (0.012, 0.05, 0.11), (wx + ox, -0.315, 0.10), "MAT_GoldBrushed", bevel=0.004)
        bx(p, "fork_top", (0.07, 0.06, 0.022), (wx, -0.315, 0.155), "MAT_Gold", bevel=0.006)
        rod(p, "fork_arm", (wx, -0.315, 0.16), (wx, -0.25, 0.295), 0.014, "MAT_GoldBrushed", verts=10)
    # glass box + posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(p, "post", (0.032, 0.032, 0.45), (sx * 0.405, sy * 0.255, 0.80), "MAT_Gold", bevel=0.007)
    bx(p, "glass_f", (0.78, 0.012, 0.42), (0, -0.255, 0.79), "MAT_GlassClear", bevel=0.0)
    bx(p, "glass_b", (0.78, 0.012, 0.42), (0, 0.255, 0.79), "MAT_GlassClear", bevel=0.0)
    for sx in (-1, 1):
        bx(p, "glass_s", (0.012, 0.48, 0.42), (sx * 0.405, 0, 0.79), "MAT_GlassClear", bevel=0.0)
    bx(p, "fill", (0.755, 0.46, 0.16), (0, 0, 0.665), "MAT_FoodCream", bevel=0.01)
    # popcorn heap
    for i in range(38):
        px = R.uniform(-0.34, 0.34)
        py = R.uniform(-0.20, 0.20)
        dome = 1.0 - (abs(px) / 0.40) ** 2 * 0.6 - (abs(py) / 0.25) ** 2 * 0.5
        pz = 0.735 + R.uniform(0.0, 0.13) * max(0.35, dome)
        rr = R.uniform(0.035, 0.050)
        sp(p, "pop", rr, (px, py, pz), "MAT_FoodCream" if i % 3 else "MAT_FoodYellow",
           scale=(R.uniform(0.9, 1.25), R.uniform(0.85, 1.15), R.uniform(0.75, 1.0)), seg=8, rings=5)
    # push handle
    for sx in (-1, 1):
        rod(p, "handle_post", (sx * 0.36, 0.275, 0.50), (sx * 0.36, 0.335, 0.985), 0.017, "MAT_Gold", verts=12)
        sp(p, "handle_ball", 0.026, (sx * 0.36, 0.335, 0.985), "MAT_Gold", seg=12, rings=8)
    rod(p, "handle_bar", (-0.36, 0.335, 0.985), (0.36, 0.335, 0.985), 0.019, "MAT_Gold", verts=14)
    rod(p, "handle_grip", (-0.18, 0.335, 0.985), (0.18, 0.335, 0.985), 0.025, "MAT_PartyCream", verts=14)
    # canopy posts + striped awning
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(p, "cpost", (sx * 0.42, sy * 0.255, 1.0), (sx * 0.42, sy * 0.255, 1.115), 0.015, "MAT_Gold", verts=10)
    ang = 0.32
    for side in (-1, 1):
        for i in range(8):
            x = -0.385 + i * 0.11
            mat = coral if i % 2 == 0 else cream
            bx(p, "awn", (0.112, 0.365, 0.05), (x, side * 0.152, 1.13), mat, bevel=0.012, rot=(-side * ang, 0, 0))
            sp(p, "scallop", 0.046, (x, side * 0.318, 1.078), mat, scale=(1.0, 0.42, 0.75), seg=10, rings=6)
    bx(p, "ridge", (0.94, 0.06, 0.058), (0, 0, 1.197), "MAT_Gold", bevel=0.014, seg=2)
    for sx in (-1, 1):
        sp(p, "finial", 0.038, (sx * 0.468, 0, 1.20), "MAT_Gold", seg=14, rings=8)
    for k in range(3):
        bx(p, "star", (0.075, 0.06, 0.075), (0, 0, 1.20), "MAT_NeonGold", bevel=0.008, rot=(0, k * PI / 3, 0))
    # side tray with big popcorn box
    bx(p, "tray", (0.36, 0.17, 0.026), (0.235, -0.36, 0.325), "MAT_Gold", bevel=0.008)
    for sx in (-1, 1):
        rod(p, "tray_brace", (0.235 + sx * 0.15, -0.28, 0.31), (0.235 + sx * 0.15, -0.30, 0.41), 0.010, "MAT_GoldBrushed", verts=8)
    bx(p, "pbox", (0.24, 0.15, 0.25), (0.235, -0.365, 0.463), cream, bevel=0.008)
    for sx in (-1, 1):
        bx(p, "pbox_stripe", (0.055, 0.156, 0.25), (0.235 + sx * 0.065, -0.365, 0.463), coral, bevel=0.004)
    bx(p, "pbox_rim", (0.262, 0.172, 0.022), (0.235, -0.365, 0.592), coral, bevel=0.006)
    for k in range(8):
        px = 0.235 + (k % 4 - 1.5) * 0.055 + R.uniform(-0.012, 0.012)
        py = -0.365 + ((k // 4) - 0.5) * 0.06 + R.uniform(-0.012, 0.012)
        sp(p, "pbox_pop", R.uniform(0.032, 0.042), (px, py, 0.622 + R.uniform(0.0, 0.022)), "MAT_FoodCream" if k % 2 else "MAT_FoodYellow", seg=8, rings=5)
    finish(p, "popcorn_cart")


# ---------------------------------------------------------------- photo backdrop
def ribbon(name, profile, half_w, mat):
    verts, faces = [], []
    for (y, z) in profile:
        verts.append((-half_w, y, z))
        verts.append((half_w, y, z))
    for i in range(len(profile) - 1):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(M(mat))
    for f in me.polygons:
        f.use_smooth = True
    return ob


def build_photo_backdrop():
    p = []
    gold = "MAT_Gold"
    # frame poles + T feet
    for sx in (-1, 1):
        px = sx * 1.27
        bx(p, "pole", (0.05, 0.05, 2.20), (px, 0.03, 1.13), gold, bevel=0.014, seg=2)
        bx(p, "foot", (0.075, 0.56, 0.04), (px, -0.01, 0.02), "MAT_GoldBrushed", bevel=0.012, seg=2)
        for sy in (-1, 1):
            cy(p, "foot_cap", 0.045, 0.02, (px, -0.01 + sy * 0.26, 0.012), gold, verts=16, bevel=0.004)
        cy(p, "pole_base", 0.042, 0.05, (px, 0.03, 0.065), gold, verts=18, bevel=0.008)
        sp(p, "pole_ball", 0.04, (px, 0.03, 2.25), gold, seg=16, rings=10)
        cy(p, "clamp", 0.034, 0.07, (px, 0.03, 2.08), "MAT_BlackMetal", verts=14)
    bx(p, "top_bar", (2.56, 0.045, 0.045), (0, 0.125, 2.17), gold, bevel=0.012, seg=2)
    for sx in (-1, 1):
        rod(p, "bar_arm", (sx * 1.27, 0.03, 2.17), (sx * 1.02, 0.125, 2.17), 0.016, gold, verts=10)
    # seamless paper profile (floor -> quarter-circle -> vertical at y=0.22)
    Rr = 0.26
    cyc, czc = 0.22 - Rr, Rr
    prof = [(-0.265, 0.006), (-0.15, 0.006), (-0.04, 0.006)]
    arc = []
    for deg in (-75, -60, -45, -30, -15, 0):
        a = math.radians(deg)
        arc.append((cyc + Rr * math.cos(a), czc + Rr * math.sin(a)))
    segs = [
        ("MAT_PartyCream", prof + arc[0:3]),
        ("MAT_FabricBlush", arc[2:6] + [(0.22, 0.50), (0.22, 0.80)]),
        ("MAT_PartyCoral", [(0.22, 0.80), (0.22, 1.25)]),
        ("MAT_FabricCoral", [(0.22, 1.25), (0.22, 1.72)]),
        ("MAT_PartyPink", [(0.22, 1.72), (0.22, 2.21)]),
    ]
    for i, (mat, pfl) in enumerate(segs):
        p.append(ribbon("paper%d" % i, pfl, 1.20, mat))
    # top paper roll + bottom roll
    cy(p, "roll_top", 0.042, 2.42, (0, 0.225, 2.20), "MAT_Paper", verts=18, rot=(0, PI / 2, 0))
    for sx in (-1, 1):
        cy(p, "roll_cap", 0.048, 0.03, (sx * 1.215, 0.225, 2.20), gold, verts=18, rot=(0, PI / 2, 0), bevel=0.006)
    bx(p, "base_bar", (2.50, 0.05, 0.028), (0, 0.24, 0.014), gold, bevel=0.008)
    # 3D decor on the paper: rings, stars, dots
    tor(p, "ring_gold", 0.17, 0.020, (-0.70, 0.200, 1.74), gold, rot=(PI / 2, 0, 0), sm=32, sn=8)
    tor(p, "ring_pink", 0.105, 0.016, (0.76, 0.202, 1.56), "MAT_NeonPink", rot=(PI / 2, 0, 0), sm=24, sn=6)
    tor(p, "ring_small", 0.07, 0.014, (-0.88, 0.204, 1.30), "MAT_GoldBrushed", rot=(PI / 2, 0, 0), sm=20, sn=6)
    for (sxx, szz, sc, mat) in ((0.06, 1.88, 1.0, "MAT_NeonGold"), (-0.82, 1.42, 0.72, gold), (0.92, 1.90, 0.62, "MAT_PartyCream")):
        for k in range(3):
            bx(p, "star", (0.21 * sc, 0.026, 0.06 * sc), (sxx, 0.204, szz), mat, bevel=0.008, rot=(0, k * PI / 3, 0))
    for (dx, dz, rr, mat) in ((0.46, 1.36, 0.032, "MAT_Gold"), (-0.52, 1.98, 0.028, "MAT_NeonPink"), (0.30, 2.02, 0.024, "MAT_GoldBrushed"),
                              (-0.40, 1.12, 0.026, "MAT_PartyCream"), (0.86, 1.22, 0.03, "MAT_Gold")):
        cy(p, "dot", rr, 0.024, (dx, 0.209, dz), mat, verts=14, rot=(PI / 2, 0, 0))
    finish(p, "photo_backdrop")


# ---------------------------------------------------------------- ring light
def build_ring_light():
    p = []
    bm_ = "MAT_BlackMetal"
    # tripod legs
    hub = (0.0, 0.02, 0.56)
    feet = [(-0.255, -0.145, 0.03), (0.255, -0.145, 0.03), (0.0, 0.295, 0.03)]
    for i, ft in enumerate(feet):
        rod(p, "leg", hub, ft, 0.015, bm_, verts=12)
        mid = (ft[0] * 0.55, 0.02 + (ft[1] - 0.02) * 0.55, 0.37)
        rod(p, "brace", (0, 0.02, 0.63), mid, 0.009, bm_, verts=8)
        cy(p, "foot", 0.023, 0.04, (ft[0], ft[1], 0.02), "MAT_Rubber", verts=14)
    cy(p, "hub", 0.04, 0.09, hub, "MAT_PlasticBlack", verts=18, bevel=0.01)
    # telescoping column
    cy(p, "col_low", 0.021, 0.52, (0, 0.02, 0.84), bm_, verts=16)
    cy(p, "col_mid", 0.016, 0.52, (0, 0.02, 1.34), "MAT_Silver", verts=16)
    cy(p, "lock1", 0.032, 0.05, (0, 0.02, 1.09), "MAT_PlasticBlack", verts=18, bevel=0.008)
    tor(p, "lock1_gold", 0.031, 0.007, (0, 0.02, 1.06), "MAT_Gold", sm=18, sn=5)
    cy(p, "lock2", 0.028, 0.04, (0, 0.02, 1.56), "MAT_PlasticBlack", verts=18, bevel=0.008)
    # ring body + emitters
    rc = (0.0, -0.025, 1.50)
    tor(p, "ring_body", 0.288, 0.030, rc, "MAT_PlasticBlack", rot=(PI / 2, 0, 0), sm=40, sn=10)
    tor(p, "ring_led", 0.288, 0.021, (0.0, -0.055, 1.50), "MAT_LEDWhite", rot=(PI / 2, 0, 0), sm=40, sn=8)
    tor(p, "ring_glow", 0.288, 0.010, (0.0, -0.074, 1.50), "MAT_NeonWarm", rot=(PI / 2, 0, 0), sm=40, sn=6)
    tor(p, "ring_back", 0.235, 0.012, (0.0, -0.045, 1.50), "MAT_BlackGloss", rot=(PI / 2, 0, 0), sm=32, sn=6)
    bx(p, "ring_bracket", (0.10, 0.10, 0.12), (0, 0.02, 1.50), bm_, bevel=0.016, seg=2)
    cy(p, "bracket_knob", 0.028, 0.05, (0.085, 0.02, 1.50), "MAT_Gold", verts=16, rot=(0, PI / 2, 0), bevel=0.006)
    cy(p, "tilt_pin", 0.020, 0.09, (0, 0.0, 1.50), "MAT_GoldBrushed", verts=12, rot=(PI / 2, 0, 0))
    # phone clamp + phone in the middle
    bx(p, "phone", (0.09, 0.014, 0.18), (0, -0.070, 1.50), "MAT_BlackGloss", bevel=0.007, seg=2)
    bx(p, "phone_scr", (0.078, 0.005, 0.162), (0, -0.079, 1.50), "MAT_ScreenOn", bevel=0.0)
    bx(p, "phone_ui", (0.06, 0.004, 0.03), (0, -0.083, 1.55), "MAT_ScreenMagenta", bevel=0.0)
    for sz in (-1, 1):
        bx(p, "jaw", (0.12, 0.035, 0.026), (0, -0.072, 1.50 + sz * 0.102), bm_, bevel=0.008)
    bx(p, "clamp_back", (0.05, 0.03, 0.26), (0, -0.048, 1.50), bm_, bevel=0.008)
    rod(p, "clamp_arm", (0, -0.045, 1.50), (0.262, -0.030, 1.50), 0.009, bm_, verts=10)
    cy(p, "clamp_lock", 0.02, 0.03, (-0.035, -0.05, 1.50), "MAT_Gold", verts=12, rot=(0, PI / 2, 0))
    # power cable
    pts = [(0.03, 0.0, 1.225), (0.04, 0.035, 1.12), (0.035, 0.045, 0.72), (0.06, 0.06, 0.50),
           (0.13, 0.10, 0.16), (0.20, 0.15, 0.016), (0.275, 0.10, 0.012), (0.29, 0.02, 0.012)]
    for i in range(len(pts) - 1):
        rod(p, "cable", pts[i], pts[i + 1], 0.009, "MAT_Rubber", verts=8)
    finish(p, "ring_light")


BUILDERS = [
    ("dj_booth", build_dj_booth),
    ("speaker_stack", build_speaker_stack),
    ("dance_tile", build_dance_tile),
    ("tv_wall", build_tv_wall),
    ("tv_stand", build_tv_stand),
    ("arcade_machine", build_arcade_machine),
    ("billiard_table", build_billiard_table),
    ("cinema_screen", build_cinema_screen),
    ("cinema_seat", build_cinema_seat),
    ("popcorn_cart", build_popcorn_cart),
    ("photo_backdrop", build_photo_backdrop),
    ("ring_light", build_ring_light),
    ("disco_ball", build_disco_ball),
]
BUILD_MAP = dict(BUILDERS)


def preview(key, out, cam, target, lens=45, ke=420, fe=160, re_=260):
    C.reset_scene()
    reg_mats()
    if key in BUILD_MAP:
        BUILD_MAP[key]()
    else:
        sign = [s for s in NEON_SIGNS if s[0] == key][0]
        neon_sign(sign[0], sign[1], sign[2], sign[3])
    C.box("stage_floor", (16, 16, 0.02), (0, 0, -0.01), "MAT_PartyStageFloor", bevel=0.0)
    C.setup_cycles(samples=20, res=(480, 360), transparent=False, bg_hex="#11141f", bg_strength=0.5)
    C.add_camera("cam", cam, target, lens=lens)
    C.add_area_light("key", (2.8, -3.4, 3.6), target, energy=ke, size=3.2, color=(1.0, 0.95, 0.9))
    C.add_area_light("fill", (-3.3, -2.4, 2.0), target, energy=fe, size=4.0, color=(0.72, 0.82, 1.0))
    C.add_area_light("rim", (-1.4, 3.0, 3.0), target, energy=re_, size=2.5, color=(0.85, 0.78, 1.0))
    C.render_to(os.path.join(C.RENDERS, out))


def main():
    reg_mats()
    for key, fn in BUILDERS:
        C.reset_scene()
        fn()
    build_neons()
    print("TOTAL_EXPORTED %d: %s" % (len(EXPORTED), ", ".join(EXPORTED)))
    preview("dj_booth", "prev_party_1.png", (2.75, -3.55, 1.95), (0, 0, 0.66), lens=42, ke=420, fe=180, re_=300)
    preview("arcade_machine", "prev_party_2.png", (1.78, -2.78, 1.55), (0, 0.02, 0.95), lens=46, ke=300, fe=140, re_=240)
    preview("neon_party", "prev_party_3.png", (0.85, -2.15, 0.66), (0, 0, 0.38), lens=50, ke=90, fe=50, re_=90)


if __name__ == "__main__":
    main()







