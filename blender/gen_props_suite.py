# -*- coding: utf-8 -*-
# gen_props_suite.py  -- 卧室/卫浴/书房/健身/康养/观景 道具 GLB 生成 (Blender 5.2, bpy)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import common as C
from palette import M, register_material

R = math.radians
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.path.join(ROOT, "docs", "renders")
G = "MAT_Gold"; GB = "MAT_GoldBrushed"; GR = "MAT_GoldRose"; CH = "MAT_Chrome"
BM = "MAT_BlackMetal"; BG = "MAT_BlackGloss"; WAL = "MAT_WoodWalnut"; WDK = "MAT_WoodDark"
TEAK = "MAT_WoodTeak"; OAK = "MAT_WoodOak"; MARB = "MAT_TEX_marble_white"
WG = "MAT_WhiteGloss"; CER = "MAT_Ceramic"; LED = "MAT_LEDWarm"; LAMP = "MAT_LampShade"
MIR = "MAT_Mirror"; WATER = "MAT_Water"; FROST = "MAT_GlassFrost"; GCL = "MAT_GlassClear"
GBOT = "MAT_GlassBottle"; TOW = "MAT_TowelWhite"; RUB = "MAT_Rubber"; SILV = "MAT_Silver"
VCR = "MAT_FabricVelvetCream"; BLUSH = "MAT_FabricBlush"; CORAL = "MAT_FabricVelvetCoral"


def reg_mats():
    register_material("MAT_SuiteCoral", "#f0685a", 0.0, 0.62, coat=0.15)
    register_material("MAT_SuiteTeal", "#1f9e9a", 0.0, 0.6, coat=0.2)
    register_material("MAT_SuiteMint", "#8fd9c8", 0.0, 0.6, coat=0.2)
    register_material("MAT_SuiteCoralMat", "#ef7a6a", 0.0, 0.85)
    register_material("MAT_SuiteTealMat", "#2aa7a0", 0.0, 0.85)
    register_material("MAT_SuiteWine", "#4a0d1c", 0.0, 0.12, coat=0.7)
    register_material("MAT_SuiteLabel", "#f3e7c8", 0.0, 0.85)
    register_material("MAT_SuiteLabelRed", "#8f1f2b", 0.0, 0.8)
    register_material("MAT_SuiteLabelNavy", "#243456", 0.0, 0.8)
    register_material("MAT_SuiteFoam", "#ffffff", 0.0, 0.85, coat=0.3)
    register_material("MAT_SuitePerfume", "#f2b3c6", 0.0, 0.06, coat=0.6)
    register_material("MAT_SuiteSoap", "#e6a23c", 0.0, 0.08, coat=0.5)
    register_material("MAT_SuiteTerracotta", "#b9623c", 0.0, 0.78)
    register_material("MAT_SuiteGrape", "#5b2a6e", 0.0, 0.25, coat=0.3)
    register_material("MAT_SuiteGlobe", "#2d6ca8", 0.0, 0.25, coat=0.3)
    register_material("MAT_SuiteStudio", "#232c47", 0.0, 0.72)
    register_material("MAT_SuiteCanvas", "#d8cbb4", 0.0, 0.92)


def B(p, n, s, l, m, b=0.01, sg=2, r=(0, 0, 0)):
    p.append(C.box(n, s, l, m, bevel=b, seg=sg, rot=r))


def CY(p, n, r, h, l, m, v=20, rot=(0, 0, 0), r2=None, b=0.0, sg=2):
    p.append(C.cyl(n, r, h, l, m, verts=v, rot=rot, r2=r2, bevel=b, seg=sg))


def SP(p, n, r, l, m, s=(1, 1, 1), rot=(0, 0, 0), sg=14, rg=8):
    p.append(C.sphere(n, r, l, m, scale=s, rot=rot, seg=sg, rings=rg))


def TO(p, n, R_, r, l, m, rot=(0, 0, 0), sm=24, sn=8):
    p.append(C.torus(n, R_, r, l, m, rot=rot, seg_major=sm, seg_minor=sn))


def TB(p, n, a, b_, r, m, v=10, r2=None, bev=0.0):
    p.append(C.tube(n, a, b_, r, m, verts=v, r2=r2, bevel=bev))


def LF(p, n, rings, m, seg=20, l=(0, 0, 0), rot=(0, 0, 0), cap=True):
    p.append(C.loft(n, rings, m, segments=seg, loc=l, rot=rot, cap=cap))


def finish(key, parts, dims, rz=0.0):
    m = C.join(parts, key)
    bpy.context.view_layer.update()
    # join() keeps the first part's transform as the object transform -> bake it into the mesh
    m.data.transform(m.matrix_world)
    m.matrix_world = Matrix.Identity(4)
    if rz:
        m.data.transform(Matrix.Rotation(rz, 4, 'Z'))
    bpy.context.view_layer.update()
    tris = sum(len(pl.vertices) - 2 for pl in m.data.polygons)
    mn, mx = C.bounds_of([m])
    cx, cy = (mn.x + mx.x) * 0.5, (mn.y + mx.y) * 0.5
    m.data.transform(Matrix.Translation((-cx, -cy, -mn.z)))
    m.name = key; m.data.name = key
    print("PROP %-16s tris=%5d  size=(%.2f, %.2f, %.2f)  target=%s" %
          (key, tris, mx.x - mn.x, mx.y - mn.y, mx.z - mn.z, dims))
    C.export_glb(key + ".glb", [m])
    return m


# ---------------------------------------------------------------- 1. bed_king
def build_bed_king():
    p = []
    B(p, "hb", (2.14, 0.10, 1.22), (0, 1.115, 0.72), BLUSH, b=0.035, sg=3)
    for i in range(7):
        B(p, "ch", (0.272, 0.15, 1.14), (-0.87 + i * 0.29, 1.045, 0.74), BLUSH, b=0.06, sg=3)
    B(p, "hbtop", (2.25, 0.11, 0.05), (0, 1.12, 1.325), G, b=0.015)
    for sx in (-1, 1):
        B(p, "hbpost", (0.05, 0.115, 1.3), (sx * 1.10, 1.12, 0.675), G, b=0.012)
        B(p, "hbfoot", (0.07, 0.16, 0.05), (sx * 1.10, 1.09, 0.025), G, b=0.012)
    B(p, "base", (2.14, 2.06, 0.25), (0, -0.095, 0.255), BLUSH, b=0.05, sg=3)
    B(p, "trim", (2.175, 2.095, 0.022), (0, -0.095, 0.137), G, b=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            CY(p, "leg", 0.038, 0.13, (sx * 0.98, sy * 0.9 - 0.08, 0.065), G, v=16, r2=0.024)
    B(p, "mat", (2.02, 1.97, 0.19), (0, -0.10, 0.475), TOW, b=0.055, sg=3)
    # layered duvet
    B(p, "duv", (2.06, 1.52, 0.10), (0, -0.40, 0.612), VCR, b=0.04, sg=3)
    B(p, "duvf", (2.075, 0.16, 0.11), (0, 0.30, 0.622), BLUSH, b=0.05, sg=3)
    for sx in (-1, 1):
        B(p, "duvs", (0.055, 1.5, 0.24), (sx * 1.035, -0.40, 0.51), VCR, b=0.024, sg=2)
    B(p, "duvft", (2.07, 0.055, 0.24), (0, -1.135, 0.51), VCR, b=0.024, sg=2)
    # pillows
    T = -0.28
    for sx in (-1, 1):
        B(p, "pil", (0.74, 0.21, 0.44), (sx * 0.45, 0.80, 0.805), TOW, b=0.085, sg=3, r=(T, 0, 0))
        B(p, "pil2", (0.56, 0.17, 0.34), (sx * 0.40, 0.645, 0.735), BLUSH, b=0.07, sg=3, r=(T - 0.05, 0, sx * 0.06))
    B(p, "pilc", (0.40, 0.13, 0.26), (0, 0.555, 0.69), G, b=0.055, sg=3, r=(T - 0.1, 0, 0.18))
    # throw blanket at foot
    B(p, "thr", (2.08, 0.52, 0.045), (0, -0.86, 0.675), CORAL, b=0.02, sg=2)
    B(p, "thr2", (2.092, 0.07, 0.05), (0, -0.65, 0.678), G, b=0.015)
    B(p, "thrf", (2.08, 0.045, 0.30), (0, -1.135, 0.54), CORAL, b=0.02, sg=2)
    B(p, "thrf2", (2.085, 0.018, 0.03), (0, -1.165, 0.50), G, b=0.008)
    finish("bed_king", p, (2.25, 2.35, 1.35))


# ---------------------------------------------------------------- 2. nightstand
def build_nightstand():
    p = []
    B(p, "body", (0.56, 0.44, 0.42), (0, 0.02, 0.37), WAL, b=0.015, sg=2)
    B(p, "plinth", (0.58, 0.46, 0.028), (0, 0.02, 0.155), G, b=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            CY(p, "leg", 0.022, 0.14, (sx * 0.245, 0.02 + sy * 0.185, 0.07), G, v=14, r2=0.014)
    B(p, "drw", (0.50, 0.022, 0.155), (0, -0.205, 0.48), WAL, b=0.01)
    B(p, "drwg", (0.52, 0.012, 0.014), (0, -0.214, 0.562), G, b=0.004)
    B(p, "drwg2", (0.52, 0.012, 0.014), (0, -0.214, 0.398), G, b=0.004)
    CY(p, "knob", 0.022, 0.028, (0, -0.232, 0.48), G, v=16, rot=(R(90), 0, 0), b=0.004)
    SP(p, "knob2", 0.026, (0, -0.248, 0.48), G, sg=14, rg=8)
    B(p, "shelf", (0.52, 0.40, 0.02), (0, 0.03, 0.30), WAL, b=0.006)
    # books on open shelf
    B(p, "bk1", (0.21, 0.15, 0.032), (-0.10, 0.0, 0.326), "MAT_FabricTeal", b=0.006)
    B(p, "bk1p", (0.19, 0.14, 0.022), (-0.10, 0.0, 0.328), "MAT_SuiteLabel", b=0.0)
    B(p, "bk2", (0.18, 0.14, 0.028), (-0.09, 0.01, 0.356), CORAL, b=0.006, r=(0, 0, 0.12))
    B(p, "bk3", (0.16, 0.12, 0.026), (-0.10, 0.0, 0.383), G, b=0.006)
    # marble top + gold edge
    B(p, "topg", (0.60, 0.48, 0.014), (0, 0.0, 0.587), G, b=0.005)
    B(p, "top", (0.62, 0.50, 0.028), (0, 0.0, 0.606), MARB, b=0.008, sg=2)
    # lamp
    CY(p, "lb", 0.062, 0.022, (0.07, 0.07, 0.631), G, v=24, b=0.006)
    CY(p, "ls", 0.012, 0.17, (0.07, 0.07, 0.725), G, v=14)
    SP(p, "lsp", 0.024, (0.07, 0.07, 0.70), G, sg=14, rg=8)
    CY(p, "lsh", 0.088, 0.15, (0.07, 0.07, 0.885), LAMP, v=24, r2=0.068, b=0.004)
    CY(p, "lsh2", 0.069, 0.012, (0.07, 0.07, 0.965), G, v=24)
    # small book + cup
    B(p, "tbk", (0.15, 0.20, 0.024), (-0.16, -0.06, 0.632), "MAT_FabricNavy", b=0.006, r=(0, 0, -0.18))
    B(p, "tbkp", (0.14, 0.19, 0.016), (-0.155, -0.058, 0.634), "MAT_SuiteLabel", b=0.0, r=(0, 0, -0.18))
    B(p, "tbkg", (0.03, 0.19, 0.026), (-0.215, -0.075, 0.633), G, b=0.004, r=(0, 0, -0.18))
    finish("nightstand", p, (0.62, 0.5, 0.62))


# ---------------------------------------------------------------- shared wardrobe/books helpers
def hanger(p, x, y, zrod, w=0.38):
    TO(p, "hk", 0.026, 0.006, (x, y, zrod + 0.012), G, rot=(R(90), 0, 0), sm=12, sn=6)
    TB(p, "hs1", (x, y, zrod - 0.012), (x - w * 0.5, y, zrod - 0.105), 0.008, G, v=6)
    TB(p, "hs2", (x, y, zrod - 0.012), (x + w * 0.5, y, zrod - 0.105), 0.008, G, v=6)
    TB(p, "hb", (x - w * 0.5, y, zrod - 0.105), (x + w * 0.5, y, zrod - 0.105), 0.007, G, v=6)


def garment(p, x, y, zt, w, drop, mat, long=False):
    if long:
        B(p, "g1", (w * 0.78, 0.075, drop * 0.34), (x, y, zt - 0.03 - drop * 0.17), mat, b=0.035, sg=2)
        B(p, "g2", (w * 0.96, 0.10, drop * 0.70), (x, y, zt - 0.03 - drop * 0.65), mat, b=0.04, sg=2)
        sl, sdrop = 0.42, 0.21
    else:
        B(p, "g1", (w * 0.84, 0.085, drop), (x, y, zt - 0.03 - drop * 0.5), mat, b=0.04, sg=2)
        sl, sdrop = 0.60, 0.30
    for sx in (-1, 1):
        B(p, "sl", (w * 0.2, 0.07, drop * sl), (x + sx * w * 0.43, y, zt - 0.04 - drop * sdrop), mat, b=0.03, sg=2, r=(0, sx * 0.1, 0))


def folded_stack(p, x, y, z, n, cols, w=0.38, d=0.3, dz=0.048):
    for i in range(n):
        B(p, "fold", (w - 0.014 * (i % 2), d - 0.014 * (i % 3), dz), (x + 0.01 * ((i % 3) - 1), y, z + dz * 0.5 + i * (dz + 0.003)), cols[i % len(cols)], b=0.022, sg=2)


def handbag(p, x, y, z, mat="MAT_LeatherCognac", w=0.3, h=0.23, d=0.13, hd=G):
    B(p, "bag", (w, d, h), (x, y, z + h * 0.5), mat, b=0.045, sg=3)
    B(p, "bagf", (w * 0.6, 0.03, h * 0.42), (x, y - d * 0.5 - 0.004, z + h * 0.45), mat, b=0.016, sg=2)
    SP(p, "clasp", 0.02, (x, y - d * 0.5 - 0.022, z + h * 0.52), hd, sg=12, rg=6)
    R_ = w * 0.26
    TO(p, "hnd", R_, 0.014, (x, y, z + h + R_ - 0.02), hd, rot=(R(90), 0, 0), sm=18, sn=6)


def shoebox(p, x, y, z, mat="MAT_FabricSand", w=0.3, d=0.2, h=0.115):
    B(p, "sb", (w, d, h), (x, y, z + h * 0.5), mat, b=0.008, sg=1)
    B(p, "sbl", (w + 0.012, d + 0.012, 0.035), (x, y, z + h + 0.012), mat, b=0.008, sg=1)
    B(p, "sblw", (w * 0.3, 0.03, h * 0.45), (x, y - d * 0.5 - 0.006, z + h * 0.5), "MAT_TowelWhite", b=0.0, sg=1)
    B(p, "sblg", (w * 0.12, 0.014, h * 0.5), (x, y - d * 0.5 - 0.01, z + h * 0.5), G, b=0.004, sg=1)


def heels(p, x, y, z, mat="MAT_FabricRed", flip=1):
    for sx in (-1, 1):
        xx = x + sx * 0.07
        B(p, "sh", (0.06, 0.2, 0.045), (xx, y, z + 0.04), mat, b=0.02, sg=2, r=(0.2 * flip, 0, 0))
        CY(p, "heel", 0.009, 0.075, (xx, y + 0.06 * flip, z + 0.04), mat, v=8, r2=0.006)


# ---------------------------------------------------------------- 3. wardrobe
def build_wardrobe():
    p = []
    cols = ["MAT_FabricVelvetCoral", "MAT_FabricVelvetCream", "MAT_FabricVelvetEmerald", "MAT_FabricVelvetNavy",
            "MAT_FabricBlush", "MAT_FabricLilac", "MAT_FabricSage", "MAT_FabricVelvetRose"]
    B(p, "back", (2.4, 0.03, 2.3), (0, 0.325, 1.15), WAL, b=0.01, sg=1)
    for sx in (-1, 1):
        B(p, "side", (0.05, 0.66, 2.3), (sx * 1.175, 0.01, 1.15), WDK, b=0.012, sg=1)
        B(p, "corner", (0.04, 0.035, 2.26), (sx * 1.18, -0.335, 1.15), G, b=0.008, sg=1)
        B(p, "corner2", (0.035, 0.04, 2.26), (sx * 1.185, 0.335, 1.15), G, b=0.008, sg=1)
    B(p, "plinth", (2.3, 0.64, 0.12), (0, 0.01, 0.06), WDK, b=0.01, sg=1)
    B(p, "top", (2.4, 0.68, 0.07), (0, 0.0, 2.265), WDK, b=0.015, sg=1)
    B(p, "railT", (2.4, 0.045, 0.045), (0, -0.315, 2.21), G, b=0.01, sg=1)
    B(p, "railB", (2.4, 0.045, 0.045), (0, -0.315, 0.155), G, b=0.01, sg=1)
    for x in (-0.42, 0.42):
        B(p, "div", (0.045, 0.07, 2.05), (x, -0.285, 1.16), G, b=0.008, sg=1)
    # top shelf + storage boxes
    B(p, "tshelf", (2.3, 0.56, 0.035), (0, 0.03, 1.97), WAL, b=0.008, sg=1)
    B(p, "tled", (2.26, 0.02, 0.012), (0, -0.245, 1.945), LED, b=0.003, sg=1)
    for i, (bx, bm_) in enumerate([(-0.72, "MAT_SuiteCanvas"), (0.0, "MAT_FabricSand"), (0.72, "MAT_FabricBeige")]):
        B(p, "tbox", (0.62, 0.46, 0.2), (bx, 0.04, 2.088), bm_, b=0.018, sg=1)
        B(p, "tlid", (0.64, 0.48, 0.032), (bx, 0.04, 2.2), bm_, b=0.01, sg=1)
        B(p, "thdl", (0.16, 0.02, 0.035), (bx, -0.196, 2.1), "MAT_LeatherTan", b=0.008, sg=1)
        B(p, "tclp", (0.05, 0.02, 0.045), (bx, -0.2, 2.06), G, b=0.006, sg=1)
    # rods
    for x0, x1 in ((-1.145, -0.445), (0.445, 1.145)):
        TB(p, "rod", (x0, 0.02, 1.88), (x1, 0.02, 1.88), 0.014, G, v=10)
        for xx in (x0 + 0.01, x1 - 0.01):
            CY(p, "rfl", 0.03, 0.022, (xx, 0.02, 1.88), G, v=14, rot=(0, R(90), 0))
    # left bay: long garments
    drops = [1.26, 1.12, 1.22, 1.02, 1.16, 1.3]
    for i in range(6):
        x = -0.99 + i * 0.093
        hanger(p, x, 0.02, 1.88, 0.36)
        garment(p, x, 0.02, 1.775, 0.32, drops[i], cols[i % len(cols)], long=True)
    # right bay: short garments + shelf
    B(p, "rshelf", (0.74, 0.52, 0.035), (0.795, 0.03, 0.62), WAL, b=0.008, sg=1)
    B(p, "rled", (0.72, 0.016, 0.012), (0.795, -0.225, 0.594), LED, b=0.003, sg=1)
    drops2 = [0.68, 0.62, 0.72, 0.64, 0.7, 0.66]
    for i in range(6):
        x = 0.525 + i * 0.093
        hanger(p, x, 0.02, 1.88, 0.38)
        garment(p, x, 0.02, 1.775, 0.33, drops2[i], cols[(i * 3 + 1) % len(cols)], long=False)
    shoebox(p, 0.62, 0.06, 0.6375, "MAT_SuiteCanvas", 0.3, 0.22)
    shoebox(p, 0.62, 0.06, 0.7925, "MAT_FabricSand", 0.3, 0.22)
    handbag(p, 0.95, 0.03, 0.6375, "MAT_LeatherCognac", 0.24, 0.17, 0.12)
    heels(p, 0.60, 0.07, 0.12, "MAT_FabricRed")
    shoebox(p, 0.95, 0.06, 0.12, "MAT_FabricBeige", 0.26, 0.2)
    # middle bay shelves + contents
    for z in (0.44, 0.80, 1.16, 1.52):
        B(p, "mshelf", (0.80, 0.52, 0.035), (0, 0.03, z), WAL, b=0.008, sg=1)
        B(p, "mled", (0.78, 0.016, 0.012), (0, -0.225, z - 0.026), LED, b=0.003, sg=1)
    handbag(p, -0.17, 0.03, 0.4575, "MAT_LeatherCognac", 0.3, 0.23, 0.13)
    folded_stack(p, 0.17, 0.0, 0.4575, 3, ["MAT_FabricSage", "MAT_TowelWhite", "MAT_FabricVelvetCoral"], 0.34, 0.32)
    shoebox(p, -0.19, 0.07, 0.8175, "MAT_FabricBeige", 0.32, 0.24)
    shoebox(p, 0.15, 0.08, 0.8175, "MAT_FabricSand", 0.3, 0.22)
    shoebox(p, 0.15, 0.08, 0.9725, "MAT_SuiteCanvas", 0.3, 0.22)
    folded_stack(p, -0.16, 0.0, 1.1775, 4, ["MAT_FabricNavy", "MAT_TowelWhite", "MAT_FabricBlush", "MAT_FabricVelvetEmerald"], 0.36, 0.32)
    handbag(p, 0.19, 0.04, 1.1775, "MAT_LeatherTan", 0.26, 0.19, 0.12)
    handbag(p, -0.17, 0.03, 1.5375, "MAT_LeatherWhite", 0.27, 0.2, 0.12)
    folded_stack(p, 0.17, 0.02, 1.5375, 3, ["MAT_FabricVelvetCream", "MAT_FabricLilac", "MAT_FabricVelvetRose"], 0.32, 0.28)
    finish("wardrobe", p, (2.4, 0.68, 2.3))


# ---------------------------------------------------------------- 4. vanity_mirror
def build_vanity_mirror():
    p = []
    B(p, "topg", (1.27, 0.53, 0.02), (0, 0, 0.735), G, b=0.006)
    B(p, "top", (1.3, 0.55, 0.035), (0, 0, 0.76), MARB, b=0.01, sg=2)
    TZ = 0.7775
    for sx in (-1, 1):
        for sy in (-1, 1):
            CY(p, "leg", 0.024, 0.73, (sx * 0.575, sy * 0.20, 0.365), G, v=14, r2=0.013)
            SP(p, "lf", 0.026, (sx * 0.575, sy * 0.20, 0.02), G, sg=12, rg=6)
        TB(p, "st", (sx * 0.575, -0.20, 0.18), (sx * 0.575, 0.20, 0.18), 0.012, G, v=8)
    TB(p, "str", (-0.575, 0.20, 0.18), (0.575, 0.20, 0.18), 0.012, G, v=8)
    B(p, "drw", (0.56, 0.46, 0.095), (0, 0.03, 0.683), WAL, b=0.012)
    B(p, "drwf", (0.52, 0.022, 0.075), (0, -0.203, 0.683), WAL, b=0.008)
    B(p, "drwg", (0.53, 0.012, 0.012), (0, -0.214, 0.718), G, b=0.003)
    B(p, "drwg2", (0.53, 0.012, 0.012), (0, -0.214, 0.648), G, b=0.003)
    CY(p, "kn", 0.018, 0.03, (0, -0.225, 0.683), G, v=14, rot=(R(90), 0, 0), b=0.004)
    SP(p, "kn2", 0.024, (0, -0.238, 0.683), G, sg=12, rg=6)
    # hollywood mirror
    MY = 0.232
    B(p, "mfr", (0.84, 0.04, 1.10), (0, MY, 1.38), G, b=0.015, sg=2)
    B(p, "mfr2", (0.87, 0.025, 0.03), (0, MY - 0.005, 1.93), G, b=0.008)
    B(p, "mir", (0.77, 0.012, 1.03), (0, MY - 0.024, 1.38), MIR, b=0.004, sg=1)
    for sx in (-1, 1):
        for z in (1.12, 1.38, 1.64):
            CY(p, "soc", 0.02, 0.036, (sx * 0.40, MY - 0.02, z), G, v=12, rot=(R(90), 0, 0))
            SP(p, "bulb", 0.034, (sx * 0.40, MY - 0.05, z), LED, sg=14, rg=8)
        B(p, "mfoot", (0.09, 0.09, 0.02), (sx * 0.30, MY, 0.7875), G, b=0.006)
        B(p, "mpost", (0.03, 0.03, 0.07), (sx * 0.30, MY, 0.825), G, b=0.006)
    for x in (-0.24, -0.08, 0.08, 0.24):
        CY(p, "soc", 0.02, 0.036, (x, MY - 0.02, 1.90), G, v=12, rot=(R(90), 0, 0))
        SP(p, "bulb", 0.034, (x, MY - 0.05, 1.90), LED, sg=14, rg=8)
    # stool (tucked in)
    SY = -0.02
    CY(p, "seat", 0.20, 0.09, (0, SY, 0.43), BLUSH, v=28, r2=0.19, b=0.035, sg=2)
    CY(p, "seatl", 0.192, 0.022, (0, SY, 0.375), G, v=28)
    for k in range(4):
        a = R(45 + 90 * k)
        TB(p, "sleg", (0.125 * math.cos(a), SY + 0.125 * math.sin(a), 0.37), (0.185 * math.cos(a), SY + 0.185 * math.sin(a), 0.0), 0.014, G, v=10)
    # tabletop: tray + perfume + jewelry box + brushes
    B(p, "tray", (0.46, 0.22, 0.014), (-0.36, 0.04, TZ + 0.007), G, b=0.004)
    B(p, "trayl", (0.46, 0.014, 0.03), (-0.36, -0.07, TZ + 0.015), G, b=0.004)
    B(p, "trayl2", (0.46, 0.014, 0.03), (-0.36, 0.15, TZ + 0.015), G, b=0.004)
    TY = TZ + 0.014
    CY(p, "pb1", 0.036, 0.09, (-0.50, 0.05, TY + 0.045), "MAT_SuitePerfume", v=20, b=0.012)
    CY(p, "pb1n", 0.014, 0.03, (-0.50, 0.05, TY + 0.10), G, v=12)
    SP(p, "pb1c", 0.024, (-0.50, 0.05, TY + 0.128), G, sg=12, rg=6)
    CY(p, "pb2", 0.028, 0.11, (-0.40, 0.0, TY + 0.055), GCL, v=18, b=0.01)
    CY(p, "pb2l", 0.024, 0.075, (-0.40, 0.0, TY + 0.04), "MAT_SuitePerfume", v=16)
    CY(p, "pb2n", 0.011, 0.035, (-0.40, 0.0, TY + 0.125), G, v=10)
    SP(p, "pb2c", 0.02, (-0.40, 0.0, TY + 0.15), G, sg=12, rg=6)
    CY(p, "pb3", 0.03, 0.07, (-0.31, 0.07, TY + 0.035), "MAT_GlassBlue", v=18, b=0.01)
    SP(p, "pb3c", 0.02, (-0.31, 0.07, TY + 0.08), G, sg=12, rg=6)
    CY(p, "lp1", 0.012, 0.05, (-0.25, -0.02, TY + 0.025), G, v=12)
    CY(p, "lp2", 0.008, 0.03, (-0.25, -0.02, TY + 0.06), CORAL, v=12)
    # jewelry box
    B(p, "jb", (0.2, 0.14, 0.08), (0.36, 0.07, TZ + 0.04), "MAT_FabricVelvetRose", b=0.014, sg=2)
    B(p, "jbl", (0.212, 0.152, 0.03), (0.36, 0.07, TZ + 0.092), "MAT_FabricVelvetRose", b=0.012, sg=2)
    B(p, "jbg", (0.214, 0.02, 0.012), (0.36, 0.002, TZ + 0.066), G, b=0.004)
    SP(p, "jbc", 0.016, (0.36, -0.012, TZ + 0.082), G, sg=12, rg=6)
    # brush cup
    CY(p, "cup", 0.036, 0.09, (0.13, 0.10, TZ + 0.045), G, v=18, b=0.006)
    for i, (dx, dy, tz) in enumerate([(-0.015, 0.01, 0.15), (0.012, 0.016, 0.17), (0.018, -0.012, 0.155), (-0.005, -0.018, 0.165)]):
        TB(p, "brs", (0.13 + dx * 0.4, 0.10 + dy * 0.4, TZ + 0.07), (0.13 + dx, 0.10 + dy, TZ + tz), 0.007, i % 2 and G or GR, v=8)
        SP(p, "brt", 0.016, (0.13 + dx * 1.08, 0.10 + dy * 1.08, TZ + tz + 0.014), "MAT_SuiteCanvas", s=(1, 1, 1.3), sg=10, rg=6)
    # compact + small vase
    CY(p, "cmp", 0.045, 0.02, (-0.10, -0.14, TZ + 0.01), G, v=20, b=0.005)
    CY(p, "cmp2", 0.036, 0.012, (-0.10, -0.14, TZ + 0.024), "MAT_SuitePerfume", v=20)
    CY(p, "vs", 0.028, 0.11, (0.55, 0.11, TZ + 0.055), G, v=16, r2=0.04, b=0.008)
    for dx, dy, dz, m_ in [(-0.02, 0.0, 0.16, "MAT_PetalPink"), (0.025, 0.01, 0.175, "MAT_PetalWhite"), (0.0, -0.02, 0.19, "MAT_PetalPink")]:
        TB(p, "fst", (0.55, 0.11, TZ + 0.105), (0.55 + dx, 0.11 + dy, TZ + dz), 0.005, "MAT_LeafGreen", v=6)
        SP(p, "fl", 0.024, (0.55 + dx, 0.11 + dy, TZ + dz + 0.012), m_, sg=10, rg=6)
    finish("vanity_mirror", p, (1.3, 0.55, 1.95))


# ---------------------------------------------------------------- 5. bathtub
def build_bathtub():
    p = []
    rings = [(0.13, 0.52, 0.22), (0.135, 0.64, 0.29), (0.17, 0.77, 0.36), (0.27, 0.865, 0.42),
             (0.45, 0.912, 0.447), (0.62, 0.925, 0.452), (0.70, 0.922, 0.45), (0.722, 0.905, 0.438),
             (0.728, 0.875, 0.415), (0.712, 0.852, 0.395), (0.66, 0.842, 0.385), (0.58, 0.838, 0.38)]
    LF(p, "shell", rings, WG, seg=36)
    LF(p, "rimg", [(0.702, 0.922, 0.450), (0.708, 0.938, 0.464), (0.732, 0.936, 0.462),
                   (0.744, 0.905, 0.436), (0.742, 0.872, 0.41), (0.724, 0.852, 0.396)], G, seg=36, cap=False)
    LF(p, "band", [(0.135, 0.70, 0.325), (0.145, 0.748, 0.352), (0.175, 0.80, 0.38), (0.185, 0.792, 0.374)], G, seg=36, cap=False)
    LF(p, "water", [(0.60, 0.862, 0.406), (0.64, 0.862, 0.406)], WATER, seg=36)
    for sx in (-1, 1):
        for sy in (-1, 1):
            SP(p, "foot", 0.05, (sx * 0.52, sy * 0.24, 0.05), G, sg=16, rg=10)
            CY(p, "ftc", 0.03, 0.12, (sx * 0.52, sy * 0.24, 0.11), G, v=16, r2=0.052)
            TO(p, "ftr", 0.046, 0.012, (sx * 0.52, sy * 0.24, 0.105), G, sm=18, sn=6)
    # floor-standing gold faucet
    FX, FY = 0.855, 0.335
    CY(p, "fb", 0.055, 0.022, (FX, FY, 0.011), G, v=20, b=0.006)
    CY(p, "fb2", 0.036, 0.07, (FX, FY, 0.055), G, v=18, r2=0.026)
    TB(p, "fris", (FX, FY, 0.06), (FX, FY, 0.90), 0.022, G, v=14)
    SP(p, "fbend", 0.03, (FX, FY, 0.915), G, sg=14, rg=8)
    TB(p, "fa1", (FX, FY, 0.915), (0.80, 0.28, 0.975), 0.021, G, v=12)
    TB(p, "fa2", (0.80, 0.28, 0.975), (0.72, 0.21, 0.96), 0.02, G, v=12)
    TB(p, "fa3", (0.72, 0.21, 0.96), (0.70, 0.195, 0.90), 0.019, G, v=12)
    CY(p, "ftip", 0.024, 0.035, (0.70, 0.195, 0.885), G, v=16, b=0.006)
    TB(p, "fhdl", (FX, FY, 0.56), (0.79, 0.275, 0.56), 0.013, G, v=10)
    SP(p, "fhkn", 0.026, (0.785, 0.27, 0.56), G, sg=14, rg=8)
    TB(p, "fhd2", (FX, FY, 0.70), (0.80, 0.305, 0.72), 0.012, G, v=10)
    CY(p, "fhh", 0.021, 0.17, (0.80, 0.30, 0.80), G, v=14, r2=0.032, rot=(R(15), R(12), 0))
    # teak tray across tub
    B(p, "tray", (0.24, 0.92, 0.026), (-0.36, 0.0, 0.762), TEAK, b=0.01, sg=2)
    for sy in (-1, 1):
        B(p, "trayg", (0.05, 0.035, 0.02), (-0.36, sy * 0.40, 0.782), G, b=0.006, sg=1)
    TY = 0.775
    CY(p, "cdish", 0.046, 0.012, (-0.40, -0.30, TY + 0.006), G, v=20)
    CY(p, "cnd", 0.036, 0.09, (-0.40, -0.30, TY + 0.055), "MAT_Candle", v=20, b=0.008)
    CY(p, "b1", 0.037, 0.15, (-0.40, -0.09, TY + 0.075), "MAT_SuiteSoap", v=20, b=0.012)
    CY(p, "b1s", 0.037, 0.03, (-0.40, -0.09, TY + 0.162), G, v=20, r2=0.016)
    CY(p, "b1n", 0.011, 0.04, (-0.40, -0.09, TY + 0.195), G, v=10)
    B(p, "b1p", (0.05, 0.016, 0.016), (-0.42, -0.09, TY + 0.215), G, b=0.005, sg=1)
    CY(p, "b2", 0.031, 0.13, (-0.33, 0.10, TY + 0.065), GBOT, v=18, b=0.012)
    CY(p, "b2l", 0.0315, 0.05, (-0.33, 0.10, TY + 0.065), "MAT_SuiteLabel", v=18)
    CY(p, "b2c", 0.018, 0.03, (-0.33, 0.10, TY + 0.142), G, v=12)
    CY(p, "rl", 0.05, 0.21, (-0.36, 0.31, TY + 0.05), TOW, v=20, rot=(0, R(90), 0), b=0.012)
    TO(p, "rlb", 0.051, 0.009, (-0.36, 0.31, TY + 0.05), CORAL, rot=(0, R(90), 0), sm=20, sn=6)
    # foam bubbles on water
    for fx, fy, fr in [(-0.05, 0.22, 0.07), (0.08, 0.27, 0.055), (0.16, 0.16, 0.06), (-0.12, 0.30, 0.05),
                       (0.24, 0.27, 0.045), (0.0, 0.12, 0.05), (0.32, 0.12, 0.04), (-0.2, 0.18, 0.045)]:
        SP(p, "foam", fr, (fx, fy, 0.64), "MAT_SuiteFoam", s=(1, 1, 0.72), sg=12, rg=8)
    finish("bathtub", p, (1.85, 0.9, 0.72))


# ---------------------------------------------------------------- 6. shower_stall
def build_shower_stall():
    p = []
    B(p, "tray", (1.3, 1.3, 0.07), (0, 0, 0.035), WG, b=0.02, sg=2)
    for i in range(9):
        B(p, "slat", (1.18, 0.085, 0.022), (0, -0.44 + i * 0.11, 0.077), TEAK, b=0.008, sg=1)
    CY(p, "drain", 0.05, 0.014, (0, 0.30, 0.086), G, v=20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(p, "post", (0.04, 0.04, 2.25), (sx * 0.63, sy * 0.63, 1.125), GB, b=0.008, sg=1)
    for s in (-1, 1):
        B(p, "trx", (1.3, 0.04, 0.04), (0, s * 0.63, 2.25), GB, b=0.008, sg=1)
        B(p, "try", (0.04, 1.3, 0.04), (s * 0.63, 0, 2.25), GB, b=0.008, sg=1)
    B(p, "gback", (1.22, 0.018, 2.17), (0, 0.63, 1.155), FROST, b=0.0, sg=1)
    B(p, "gside_r", (0.018, 1.22, 2.17), (0.63, 0, 1.155), FROST, b=0.0, sg=1)
    B(p, "gside_l", (0.014, 1.22, 2.17), (-0.63, 0, 1.155), GCL, b=0.0, sg=1)
    B(p, "gfront", (1.2, 0.014, 2.17), (0, -0.63, 1.155), GCL, b=0.0, sg=1)
    for sx in (-1, 1):
        B(p, "fdv", (0.03, 0.03, 2.17), (sx * 0.60, -0.63, 1.155), G, b=0.006, sg=1)
    B(p, "fdt", (1.23, 0.03, 0.03), (0, -0.63, 2.24), G, b=0.006, sg=1)
    B(p, "fdb", (1.23, 0.03, 0.03), (0, -0.63, 0.085), G, b=0.006, sg=1)
    TB(p, "hdl", (0.50, -0.67, 0.92), (0.50, -0.67, 1.28), 0.016, G, v=12)
    for z in (0.95, 1.25):
        B(p, "hst", (0.03, 0.045, 0.03), (0.50, -0.648, z), G, b=0.006, sg=1)
    for z in (0.35, 1.95):
        B(p, "hng", (0.035, 0.05, 0.11), (-0.60, -0.652, z), G, b=0.008, sg=1)
    # rain shower
    TB(p, "arm", (0, 0.62, 2.20), (0, 0.0, 2.20), 0.022, G, v=12)
    TB(p, "armd", (0, 0.0, 2.20), (0, 0.0, 2.13), 0.02, G, v=12)
    CY(p, "rain", 0.25, 0.032, (0, 0.0, 2.108), G, v=32, b=0.008)
    CY(p, "rainf", 0.225, 0.014, (0, 0.0, 2.088), BM, v=32)
    for k in range(10):
        a = 2 * math.pi * k / 10
        for rr in (0.08, 0.15):
            CY(p, "noz", 0.012, 0.012, (rr * math.cos(a), rr * math.sin(a), 2.076), G, v=8)
    # hand shower + slide bar + hose
    TB(p, "bar", (0.36, 0.615, 1.22), (0.36, 0.615, 1.88), 0.014, G, v=10)
    for z in (1.26, 1.85):
        B(p, "bbr", (0.035, 0.038, 0.022), (0.36, 0.625, z), G, b=0.006, sg=1)
    B(p, "hhold", (0.05, 0.075, 0.04), (0.36, 0.60, 1.585), G, b=0.01, sg=1)
    CY(p, "hsh", 0.02, 0.2, (0.36, 0.572, 1.60), G, v=16, r2=0.03, rot=(R(22), 0, 0))
    CY(p, "hshh", 0.048, 0.022, (0.36, 0.522, 1.716), G, v=22, rot=(R(22), 0, 0), b=0.006)
    CY(p, "hshf", 0.038, 0.012, (0.36, 0.516, 1.727), BM, v=18, rot=(R(22), 0, 0))
    for a_, b_ in [((0.36, 0.605, 1.50), (0.39, 0.585, 1.36)), ((0.39, 0.585, 1.36), (0.36, 0.60, 1.20)), ((0.36, 0.60, 1.20), (0.33, 0.59, 1.07))]:
        TB(p, "hose", a_, b_, 0.011, SILV, v=8)
    # mixer valve
    B(p, "mix", (0.26, 0.05, 0.09), (0.30, 0.602, 1.02), G, b=0.014, sg=2)
    for dx in (-0.085, 0.085):
        CY(p, "mkn", 0.036, 0.045, (0.30 + dx, 0.562, 1.02), G, v=20, rot=(R(90), 0, 0), b=0.008)
        B(p, "mlv", (0.018, 0.02, 0.075), (0.30 + dx, 0.538, 1.05), G, b=0.006, sg=1, r=(0, 0, 0.4 * (1 if dx > 0 else -1)))
    TB(p, "msp", (0.30, 0.58, 1.02), (0.30, 0.525, 0.995), 0.017, G, v=12)
    # wall niche with bottles
    B(p, "nfr", (0.52, 0.06, 0.40), (-0.30, 0.60, 1.42), G, b=0.012, sg=1)
    B(p, "nin", (0.46, 0.05, 0.34), (-0.30, 0.585, 1.42), TEAK, b=0.008, sg=1)
    B(p, "nlip", (0.5, 0.085, 0.022), (-0.30, 0.578, 1.225), G, b=0.006, sg=1)
    NZ = 1.236
    CY(p, "nb1", 0.033, 0.15, (-0.43, 0.575, NZ + 0.075), "MAT_SuiteSoap", v=16, b=0.01)
    CY(p, "nb1c", 0.016, 0.03, (-0.43, 0.575, NZ + 0.162), G, v=12)
    B(p, "nb1p", (0.045, 0.014, 0.014), (-0.44, 0.575, NZ + 0.185), G, b=0.004, sg=1)
    CY(p, "nb2", 0.03, 0.185, (-0.30, 0.578, NZ + 0.0925), "MAT_SuitePerfume", v=16, b=0.012)
    SP(p, "nb2c", 0.02, (-0.30, 0.578, NZ + 0.20), G, sg=12, rg=6)
    CY(p, "nb3", 0.028, 0.125, (-0.18, 0.575, NZ + 0.0625), "MAT_GlassBlue", v=16, b=0.01)
    CY(p, "nb3c", 0.015, 0.028, (-0.18, 0.575, NZ + 0.138), G, v=12)
    finish("shower_stall", p, (1.3, 1.3, 2.3))


# ---------------------------------------------------------------- 7. vanity_sink
def build_vanity_sink():
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            CY(p, "leg", 0.022, 0.16, (sx * 0.70, sy * 0.20, 0.08), G, v=14, r2=0.015)
    B(p, "cab", (1.52, 0.50, 0.62), (0, 0.02, 0.46), WAL, b=0.012, sg=1)
    B(p, "cabg", (1.54, 0.52, 0.022), (0, 0.02, 0.16), G, b=0.006, sg=1)
    for i, dx in enumerate((-0.50, 0.0, 0.50)):
        B(p, "door", (0.485, 0.022, 0.57), (dx, -0.235, 0.46), WAL, b=0.009, sg=1)
        B(p, "dgt", (0.46, 0.012, 0.014), (dx, -0.248, 0.73), G, b=0.004, sg=1)
        B(p, "dgb", (0.46, 0.012, 0.014), (dx, -0.248, 0.19), G, b=0.004, sg=1)
        TB(p, "ph", (dx + 0.17, -0.27, 0.36), (dx + 0.17, -0.27, 0.56), 0.01, G, v=10)
        for z in (0.39, 0.53):
            B(p, "phs", (0.016, 0.032, 0.016), (dx + 0.17, -0.256, z), G, b=0.004, sg=1)
    B(p, "rim", (1.58, 0.56, 0.024), (0, 0.0, 0.781), G, b=0.007, sg=1)
    B(p, "top", (1.6, 0.58, 0.04), (0, 0.0, 0.81), MARB, b=0.012, sg=2)
    TZ = 0.83
    BY = -0.02
    LF(p, "basin", [(0.83, 0.165, 0.165), (0.838, 0.215, 0.215), (0.87, 0.238, 0.238), (0.92, 0.245, 0.245),
                    (0.955, 0.24, 0.24), (0.962, 0.225, 0.225), (0.93, 0.205, 0.205), (0.885, 0.185, 0.185),
                    (0.868, 0.16, 0.16)], WG, seg=32, l=(0, BY, 0))
    CY(p, "drain", 0.026, 0.012, (0, BY, 0.872), G, v=18)
    LF(p, "bwater", [(0.892, 0.206, 0.206), (0.904, 0.206, 0.206)], WATER, seg=28, l=(0, BY, 0))
    # gold faucet
    CY(p, "fbase", 0.036, 0.028, (0, 0.215, TZ + 0.012), G, v=18, b=0.006)
    TB(p, "fris", (0, 0.215, TZ), (0, 0.215, 1.07), 0.02, G, v=14)
    TB(p, "fa1", (0, 0.215, 1.07), (0, 0.20, 1.115), 0.019, G, v=12)
    TB(p, "fa2", (0, 0.20, 1.115), (0, 0.06, 1.125), 0.019, G, v=12)
    TB(p, "fa3", (0, 0.06, 1.125), (0, -0.005, 1.07), 0.018, G, v=12)
    CY(p, "ftip", 0.022, 0.032, (0, -0.005, 1.058), G, v=16, b=0.006)
    TB(p, "fhdl", (0, 0.215, 0.885), (0.085, 0.215, 0.885), 0.011, G, v=10)
    SP(p, "fhkn", 0.02, (0.09, 0.215, 0.885), G, sg=12, rg=6)
    B(p, "flv", (0.07, 0.02, 0.02), (0.118, 0.215, 0.897), G, b=0.005, sg=1, r=(0, -0.25, 0))
    # round mirror + backlight
    MZ, MY_ = 1.62, 0.262
    TO(p, "mfr", 0.365, 0.028, (0, MY_, MZ), G, rot=(R(90), 0, 0), sm=44, sn=10)
    CY(p, "mir", 0.355, 0.02, (0, MY_ - 0.006, MZ), MIR, v=44, rot=(R(90), 0, 0))
    TO(p, "mhalo", 0.405, 0.016, (0, MY_ + 0.02, MZ), LED, rot=(R(90), 0, 0), sm=44, sn=8)
    # soap bottle, towels, candle
    CY(p, "sb", 0.042, 0.13, (0.56, -0.06, TZ + 0.065), "MAT_SuiteSoap", v=20, b=0.012)
    CY(p, "sbn", 0.016, 0.035, (0.56, -0.06, TZ + 0.145), G, v=12)
    TB(p, "sbp", (0.56, -0.06, TZ + 0.155), (0.56, -0.06, TZ + 0.185), 0.008, G, v=8)
    B(p, "sbsp", (0.045, 0.014, 0.014), (0.538, -0.06, TZ + 0.185), G, b=0.004, sg=1)
    folded_stack(p, -0.56, 0.0, TZ, 2, [TOW, "MAT_FabricTeal"], 0.3, 0.22, 0.045)
    CY(p, "roll", 0.04, 0.25, (-0.56, 0.0, TZ + 0.133), TOW, v=18, rot=(0, R(90), 0), b=0.01)
    TO(p, "rollb", 0.041, 0.008, (-0.56, 0.0, TZ + 0.133), G, rot=(0, R(90), 0), sm=18, sn=6)
    CY(p, "cdish", 0.04, 0.01, (0.35, 0.15, TZ + 0.005), G, v=18)
    CY(p, "cnd", 0.03, 0.07, (0.35, 0.15, TZ + 0.045), "MAT_Candle", v=18, b=0.008)
    finish("vanity_sink", p, (1.6, 0.58, 0.95))


# ---------------------------------------------------------------- book/decor helpers
BOOK_COLS = ["MAT_FabricVelvetCoral", "MAT_FabricVelvetEmerald", "MAT_FabricNavy", "MAT_FabricBeige",
             "MAT_FabricVelvetCream", "MAT_FabricRed", "MAT_FabricLilac", "MAT_FabricTeal",
             "MAT_FabricYellow", "MAT_LeatherTan", "MAT_FabricBlush", "MAT_FabricSage",
             "MAT_FabricVelvetRose", "MAT_FabricEmerald", "MAT_SuiteLabelRed", "MAT_SuiteLabelNavy"]


def _fr(v):
    return (math.sin(v * 12.9898 + 4.1414) * 43758.5453) % 1.0


def book_row(p, x0, x1, y, z, hmin, hmax, seed=0, d=0.26, lean=True):
    x = x0; i = seed
    while True:
        w = 0.028 + 0.026 * _fr(i * 1.7)
        if x + w > x1 - (0.09 if lean else 0.0):
            break
        h = hmin + (hmax - hmin) * _fr(i * 2.3 + 0.5)
        dd = d + 0.05 * _fr(i * 3.1)
        c = BOOK_COLS[i % len(BOOK_COLS)]
        B(p, "bk", (w, dd, h), (x + w * 0.5, y, z + h * 0.5), c, b=0.004, sg=1)
        B(p, "bkp", (w * 0.8, dd * 1.04, h * 0.88), (x + w * 0.5, y + 0.008, z + h * 0.5), "MAT_SuiteLabel", b=0.0, sg=1)
        B(p, "bkg", (w + 0.002, 0.006, h * 0.13), (x + w * 0.5, y - dd * 0.5, z + h * 0.8), G, b=0.0, sg=1)
        B(p, "bkg2", (w + 0.002, 0.006, h * 0.06), (x + w * 0.5, y - dd * 0.5, z + h * 0.22), G, b=0.0, sg=1)
        x += w + 0.005; i += 1
    if lean:
        h = hmin + (hmax - hmin) * 0.7
        B(p, "bkl", (0.034, d + 0.02, h), (x1 - 0.115, y, z + h * 0.47), BOOK_COLS[(seed + 3) % len(BOOK_COLS)], b=0.004, sg=1, r=(0, -0.3, 0))
    return x


def book_stack(p, x, y, z, n, seed=0, w=0.3, d=0.23, dz=0.04, rot=0.0):
    zz = z
    for i in range(n):
        hh = dz * (0.8 + 0.4 * _fr(seed + i * 1.3))
        B(p, "bs", (w - 0.025 * _fr(seed + i), d - 0.03 * _fr(seed + i * 2.1), hh),
          (x + 0.018 * (_fr(seed + i * 3.1) - 0.5), y, zz + hh * 0.5), BOOK_COLS[(seed + i * 2) % len(BOOK_COLS)],
          b=0.005, sg=1, r=(0, 0, rot + 0.2 * (_fr(seed + i * 5.7) - 0.5)))
        B(p, "bsp", (w * 0.86, d * 0.9, hh * 0.72), (x + 0.012, y - 0.008, zz + hh * 0.5), "MAT_SuiteLabel", b=0.0, sg=1,
          r=(0, 0, rot + 0.2 * (_fr(seed + i * 5.7) - 0.5)))
        zz += hh + 0.002
    return zz


def globe(p, x, y, z, r=0.105):
    cz = z + 0.07 + r
    CY(p, "gb", 0.072, 0.022, (x, y, z + 0.011), WAL, v=24, b=0.006)
    CY(p, "gs", 0.016, 0.06, (x, y, z + 0.045), G, v=12, r2=0.011)
    SP(p, "gl", r, (x, y, cz), "MAT_SuiteGlobe", sg=24, rg=14)
    TO(p, "gm", r + 0.014, 0.008, (x, y, cz), G, rot=(R(90), 0, R(23)), sm=40, sn=6)
    TO(p, "ge", r + 0.002, 0.006, (x, y, cz), G, rot=(R(23), R(15), 0), sm=32, sn=5)
    TO(p, "ge2", r + 0.002, 0.006, (x, y, cz), G, rot=(R(70), R(-30), 0), sm=32, sn=5)


def vase(p, x, y, z, h=0.26, r=0.07, mat="MAT_CeramicGold", br=True):
    LF(p, "vase", [(0.0, r * 0.55, r * 0.55), (0.08 * h, r * 0.95, r * 0.95), (0.3 * h, r * 1.15, r * 1.15),
                   (0.55 * h, r * 0.95, r * 0.95), (0.78 * h, r * 0.5, r * 0.5), (0.9 * h, r * 0.42, r * 0.42),
                   (h, r * 0.58, r * 0.58)], mat, seg=20, l=(x, y, z))
    if br:
        for dx, dz, m_ in [(-0.06, h + 0.14, "MAT_PetalPink"), (0.05, h + 0.17, "MAT_PetalWhite"), (0.0, h + 0.2, "MAT_PetalPink")]:
            TB(p, "vst", (x, y, z + h - 0.01), (x + dx, y + 0.01, z + dz), 0.005, "MAT_LeafDark", v=6)
            SP(p, "vfl", 0.026, (x + dx, y + 0.01, z + dz + 0.012), m_, sg=10, rg=6)


def potted(p, x, y, z, potr=0.06, poth=0.1, potm="MAT_SuiteTerracotta", leaf="MAT_LeafGreen", n=7, spread=0.1, lh=0.15, seed=1.0):
    CY(p, "pot", potr, poth, (x, y, z + poth * 0.5), potm, v=18, r2=potr * 0.74, b=0.012)
    CY(p, "soil", potr * 0.86, 0.018, (x, y, z + poth - 0.01), "MAT_Soil", v=16)
    for i in range(n):
        a = 2 * math.pi * i / n + seed
        rr = spread * (0.4 + 0.6 * _fr(seed + i))
        zz = z + poth + lh * 0.42 * (0.7 + 0.6 * _fr(seed + i * 2.0))
        SP(p, "lf", 0.05, (x + rr * math.cos(a), y + rr * math.sin(a), zz), leaf,
           s=(1.0, 0.4, lh / 0.1 * 0.82), rot=(0.55 + 0.35 * _fr(seed + i * 4.0), 0, a + math.pi * 0.5), sg=10, rg=6)
    if lh > 0.12:
        TB(p, "stem", (x, y, z + poth - 0.01), (x + 0.02, y - 0.01, z + poth + lh * 1.05), 0.007, "MAT_LeafDark", v=6)
        SP(p, "lft", 0.045, (x + 0.025, y - 0.012, z + poth + lh * 1.08), leaf, s=(1.0, 0.45, 1.35), rot=(0.4, 0, 0.6), sg=10, rg=6)


def photo_frame(p, x, y, z, w=0.22, h=0.28, rz=0.0, mat=G, pic="MAT_FabricTeal"):
    tx = -0.16
    B(p, "pfr", (w, 0.022, h), (x, y, z + h * 0.5), mat, b=0.008, sg=1, r=(tx, 0, rz))
    B(p, "ppic", (w * 0.78, 0.012, h * 0.8), (x, y - 0.008, z + h * 0.5), pic, b=0.0, sg=1, r=(tx, 0, rz))
    B(p, "pst", (0.03, 0.09, 0.03), (x, y + 0.045, z + 0.02), mat, b=0.006, sg=1, r=(tx, 0, rz))


# ---------------------------------------------------------------- 8. bookcase
def build_bookcase():
    p = []
    B(p, "back", (1.9, 0.03, 2.35), (0, 0.195, 1.175), WAL, b=0.01, sg=1)
    for sx in (-1, 1):
        B(p, "side", (0.045, 0.42, 2.35), (sx * 0.9275, 0, 1.175), WAL, b=0.01, sg=1)
    B(p, "top", (1.9, 0.42, 0.045), (0, 0, 2.3275), WAL, b=0.012, sg=1)
    B(p, "plinth", (1.9, 0.42, 0.10), (0, 0, 0.05), WDK, b=0.01, sg=1)
    B(p, "div", (0.04, 0.39, 2.2), (0, 0.015, 1.2), WAL, b=0.008, sg=1)
    SZ = [0.1175, 0.5575, 0.9975, 1.4375, 1.8775]
    for zt in SZ:
        B(p, "shelf", (1.82, 0.375, 0.035), (0, 0.005, zt - 0.0175), WAL, b=0.008, sg=1)
        B(p, "sledge", (1.78, 0.014, 0.014), (0, -0.19, zt - 0.0175), LED, b=0.003, sg=1)
    BY = 0.035
    # shelf 0
    book_row(p, -0.88, -0.28, BY, SZ[0], 0.24, 0.33, 1)
    book_stack(p, -0.16, BY, SZ[0], 3, 2, 0.25, 0.22)
    B(p, "basket", (0.26, 0.3, 0.22), (0.155, 0.03, SZ[0] + 0.11), "MAT_Rattan", b=0.035, sg=2)
    B(p, "basketh", (0.12, 0.02, 0.03), (0.155, -0.125, SZ[0] + 0.15), "MAT_LeatherTan", b=0.008, sg=1)
    book_row(p, 0.34, 0.88, BY, SZ[0], 0.23, 0.32, 5)
    # shelf 1
    book_row(p, -0.88, -0.36, BY, SZ[1], 0.25, 0.34, 9)
    vase(p, -0.17, BY, SZ[1], 0.24, 0.068)
    book_row(p, 0.30, 0.88, BY, SZ[1], 0.24, 0.33, 14)
    book_stack(p, 0.13, BY, SZ[1], 3, 7, 0.22, 0.2, 0.04)
    # shelf 2
    globe(p, -0.68, BY, SZ[2])
    book_row(p, -0.48, -0.07, BY, SZ[2], 0.22, 0.3, 18)
    book_row(p, 0.07, 0.50, BY, SZ[2], 0.23, 0.31, 22)
    photo_frame(p, 0.70, BY + 0.02, SZ[2], 0.21, 0.27, 0.12, G, "MAT_FabricVelvetCoral")
    # shelf 3
    book_row(p, -0.88, -0.36, BY, SZ[3], 0.25, 0.35, 26)
    book_stack(p, -0.17, BY, SZ[3], 3, 11, 0.24, 0.21)
    vase(p, 0.17, BY, SZ[3], 0.28, 0.07, "MAT_Ceramic")
    book_row(p, 0.42, 0.88, BY, SZ[3], 0.22, 0.31, 30)
    # shelf 4 (top)
    book_row(p, -0.88, -0.42, BY, SZ[4], 0.22, 0.3, 34)
    potted(p, -0.22, BY, SZ[4], 0.07, 0.11, "MAT_Ceramic", "MAT_LeafGreen", 7, 0.11, 0.16, 2.0)
    book_stack(p, 0.17, BY, SZ[4], 3, 15, 0.26, 0.22)
    book_row(p, 0.42, 0.84, BY, SZ[4], 0.22, 0.3, 38)
    finish("bookcase", p, (1.9, 0.42, 2.35))


# ---------------------------------------------------------------- 9. desk
def build_desk():
    p = []
    TZ = 0.78
    B(p, "top", (1.75, 0.75, 0.042), (0, 0, 0.759), WAL, b=0.014, sg=2)
    B(p, "topg", (1.70, 0.70, 0.018), (0, 0, 0.731), G, b=0.006, sg=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(p, "leg", (0.042, 0.042, 0.70), (sx * 0.83, sy * 0.33, 0.37), G, b=0.008, sg=1)
            SP(p, "lfoot", 0.032, (sx * 0.83, sy * 0.33, 0.024), G, sg=12, rg=6)
            B(p, "lcap", (0.058, 0.058, 0.026), (sx * 0.83, sy * 0.33, 0.705), G, b=0.006, sg=1)
        B(p, "apr", (0.04, 0.70, 0.036), (sx * 0.83, 0, 0.70), G, b=0.008, sg=1)
        TB(p, "st", (sx * 0.83, -0.33, 0.13), (sx * 0.83, 0.33, 0.13), 0.014, G, v=10)
    for sy in (-1, 1):
        B(p, "apy", (1.70, 0.036, 0.036), (0, sy * 0.33, 0.70), G, b=0.008, sg=1)
    TB(p, "str", (-0.83, 0.33, 0.13), (0.83, 0.33, 0.13), 0.014, G, v=10)
    B(p, "drw", (0.56, 0.50, 0.075), (0.40, -0.075, 0.672), WAL, b=0.01, sg=1)
    B(p, "drwf", (0.54, 0.022, 0.072), (0.40, -0.345, 0.672), WAL, b=0.009, sg=1)
    B(p, "drwg", (0.50, 0.012, 0.012), (0.40, -0.357, 0.700), G, b=0.003, sg=1)
    CY(p, "dkn", 0.014, 0.02, (0.40, -0.366, 0.672), G, v=14, rot=(R(90), 0, 0))
    SP(p, "dkn2", 0.021, (0.40, -0.378, 0.672), G, sg=12, rg=6)
    # laptop
    a = 0.34
    LX, LY = 0.02, 0.10
    B(p, "lpb", (0.36, 0.25, 0.016), (LX, LY, TZ + 0.008), SILV, b=0.006, sg=2)
    B(p, "lpk", (0.30, 0.10, 0.004), (LX, LY + 0.045, TZ + 0.017), BG, b=0.0, sg=1)
    B(p, "lpt", (0.09, 0.055, 0.003), (LX, LY - 0.065, TZ + 0.017), CH, b=0.0, sg=1)
    hy, hz = LY + 0.128, TZ + 0.012
    sy_, sz_ = hy + 0.115 * math.sin(a), hz + 0.115 * math.cos(a)
    B(p, "lps", (0.36, 0.014, 0.23), (LX, sy_, sz_), SILV, b=0.005, sg=1, r=(-a, 0, 0))
    B(p, "lpg", (0.325, 0.005, 0.192), (LX, sy_ - 0.009, sz_ + 0.003), "MAT_ScreenOn", b=0.0, sg=1, r=(-a, 0, 0))
    CY(p, "lph", 0.008, 0.3, (LX, hy, hz), G, v=8, rot=(0, R(90), 0))
    # gold desk lamp
    CY(p, "dlb", 0.078, 0.022, (-0.62, 0.16, TZ + 0.011), G, v=24, b=0.008)
    TB(p, "dls1", (-0.62, 0.16, TZ + 0.02), (-0.62, 0.20, 1.12), 0.012, G, v=10)
    SP(p, "dlj", 0.024, (-0.62, 0.20, 1.13), G, sg=12, rg=6)
    TB(p, "dls2", (-0.62, 0.20, 1.13), (-0.47, 0.06, 1.185), 0.011, G, v=10)
    rot = (R(14), R(-22), 0)
    CY(p, "dlsh", 0.108, 0.125, (-0.445, 0.045, 1.115), LAMP, v=24, r2=0.042, rot=rot, b=0.004)
    CY(p, "dlst", 0.048, 0.03, (-0.466, 0.056, 1.178), G, v=18, rot=rot, b=0.006)
    CY(p, "dlsi", 0.098, 0.014, (-0.423, 0.030, 1.056), LED, v=24, rot=rot)
    # notebook + pen
    B(p, "nb", (0.17, 0.24, 0.02), (-0.26, -0.14, TZ + 0.01), CORAL, b=0.006, sg=1, r=(0, 0, 0.22))
    B(p, "nbp", (0.164, 0.232, 0.015), (-0.255, -0.138, TZ + 0.011), "MAT_SuiteLabel", b=0.0, sg=1, r=(0, 0, 0.22))
    B(p, "nbk", (0.022, 0.242, 0.023), (-0.205, -0.298, TZ + 0.011), G, b=0.004, sg=1, r=(0, 0, 0.22))
    TB(p, "pen", (-0.42, -0.20, TZ + 0.012), (-0.29, -0.25, TZ + 0.012), 0.007, G, v=8)
    # coffee cup + saucer
    CX, CY_ = 0.42, -0.16
    CY(p, "sauc", 0.075, 0.01, (CX, CY_, TZ + 0.005), CER, v=24)
    CY(p, "cup", 0.04, 0.085, (CX, CY_, TZ + 0.0525), CER, v=24, r2=0.045, b=0.008)
    CY(p, "cof", 0.041, 0.006, (CX, CY_, TZ + 0.092), "MAT_FoodChoc", v=20)
    TO(p, "cuph", 0.028, 0.008, (CX + 0.052, CY_, TZ + 0.055), CER, rot=(R(90), 0, 0), sm=16, sn=6)
    # small plant + books
    potted(p, 0.64, 0.14, TZ, 0.06, 0.095, "MAT_Ceramic", "MAT_LeafGreen", 8, 0.11, 0.17, 3.0)
    book_stack(p, -0.62, -0.20, TZ, 2, 21, 0.24, 0.3, 0.032, 0.1)
    finish("desk", p, (1.75, 0.75, 0.78))


# ---------------------------------------------------------------- 10. office_chair
def build_office_chair():
    p = []
    SG = "MAT_FabricSage"; CR = "MAT_FabricVelvetCream"
    CY(p, "hub", 0.048, 0.085, (0, 0, 0.085), G, v=20, b=0.012)
    for k in range(5):
        a = R(90 + 72 * k)
        ca, sa = math.cos(a), math.sin(a)
        TB(p, "arm", (0.03 * ca, 0.03 * sa, 0.075), (0.285 * ca, 0.285 * sa, 0.062), 0.022, G, v=10, r2=0.018)
        wx, wy = 0.28 * ca, 0.28 * sa
        CY(p, "wheel", 0.032, 0.042, (wx, wy, 0.032), BM, v=16, rot=(R(90), 0, a + math.pi), b=0.006)
        SP(p, "whood", 0.03, (wx, wy, 0.062), G, s=(1, 1, 0.8), sg=12, rg=6)
    CY(p, "lift1", 0.024, 0.2, (0, 0, 0.215), G, v=16, r2=0.03)
    CY(p, "lift2", 0.038, 0.07, (0, 0, 0.335), BM, v=18)
    TO(p, "liftg", 0.04, 0.01, (0, 0, 0.30), G, sm=20, sn=6)
    B(p, "plate", (0.46, 0.44, 0.036), (0, 0, 0.378), BM, b=0.012, sg=1)
    B(p, "seat", (0.51, 0.49, 0.115), (0, -0.01, 0.455), SG, b=0.05, sg=3)
    B(p, "seamp", (0.52, 0.02, 0.022), (0, -0.01, 0.40), G, b=0.008, sg=1)
    # backrest
    B(p, "spine", (0.05, 0.075, 0.12), (0, 0.225, 0.38), G, b=0.012, sg=1)
    TB(p, "spine2", (0, 0.235, 0.38), (0, 0.30, 0.68), 0.026, G, v=12)
    B(p, "back", (0.36, 0.10, 0.52), (0, 0.288, 0.79), SG, b=0.05, sg=3, r=(-0.1, 0, 0))
    for sx in (-1, 1):
        B(p, "wing", (0.175, 0.10, 0.47), (sx * 0.215, 0.238, 0.782), SG, b=0.05, sg=3, r=(-0.1, 0, -sx * 0.55))
    B(p, "lumb", (0.36, 0.085, 0.2), (0, 0.205, 0.605), CR, b=0.038, sg=3, r=(-0.08, 0, 0))
    B(p, "pipe", (0.3, 0.022, 0.02), (0, 0.332, 1.04), G, b=0.008, sg=1, r=(-0.1, 0, 0))
    for i, (dx, dz) in enumerate([(-0.09, 0.055), (0.09, 0.055), (-0.09, -0.05), (0.09, -0.05)]):
        SP(p, "btn", 0.017, (dx, 0.343 + dz * 0.1, 0.79 + dz), CR, s=(1, 0.6, 1), sg=10, rg=6)
    # armrests
    for sx in (-1, 1):
        TB(p, "arp", (sx * 0.25, 0.03, 0.40), (sx * 0.275, 0.03, 0.675), 0.019, G, v=12)
        SP(p, "arj", 0.025, (sx * 0.275, 0.03, 0.68), G, sg=12, rg=6)
        B(p, "arpad", (0.068, 0.31, 0.038), (sx * 0.278, 0.01, 0.708), CR, b=0.017, sg=2)
        B(p, "arplt", (0.05, 0.22, 0.014), (sx * 0.278, 0.01, 0.684), G, b=0.005, sg=1)
    finish("office_chair", p, (0.65, 0.65, 1.05))


# ---------------------------------------------------------------- 11. dumbbell_rack
def dumbbell(p, x, y, z, r=0.08, length=0.30, cap="MAT_PlasticRed", hl=0.085, hexa=True):
    v = 6 if hexa else 18
    CY(p, "dgh", 0.019, length - 2 * hl + 0.03, (x, y, z), SILV, v=12, rot=(0, R(90), 0))
    for sx in (-1, 1):
        CY(p, "dhi", r * 0.93, hl, (x + sx * (length * 0.5 - hl * 0.5), y, z), BM, v=v, rot=(0, R(90), 0), b=0.006, sg=1)
        CY(p, "dho", r * 0.72, 0.03, (x + sx * (length * 0.5 + 0.01), y, z), cap, v=v, rot=(0, R(90), 0), b=0.006, sg=1)
        CY(p, "dhc", r * 0.34, 0.018, (x + sx * (length * 0.5 + 0.03), y, z), SILV, v=v, rot=(0, R(90), 0), b=0.004, sg=1)


def build_dumbbell_rack():
    p = []
    rails = [(-0.11, 0.36, -0.07), (0.01, 0.40, -0.07), (0.10, 0.78, 0.22), (0.22, 0.82, 0.22)]
    for y, z, _ in rails:
        TB(p, "rail", (-0.70, y, z), (0.70, y, z), 0.02, BM, v=12)
    for sx in (-1, 1):
        x = sx * 0.715
        TB(p, "postf", (x, -0.07, 0.028), (x, -0.07, 0.86), 0.024, BM, v=12)
        TB(p, "postr", (x, 0.22, 0.028), (x, 0.22, 1.0), 0.024, BM, v=12)
        TB(p, "base", (x, -0.15, 0.035), (x, 0.28, 0.035), 0.026, BM, v=12)
        for yy in (-0.125, 0.255):
            CY(p, "pad", 0.036, 0.022, (x, yy, 0.011), RUB, v=16)
        for y, z, y0 in rails:
            if abs(y - y0) > 0.005:
                TB(p, "brk", (x, y0, z), (x, y, z), 0.016, BM, v=8)
        CY(p, "capg", 0.032, 0.035, (x, 0.22, 1.008), GB, v=16, b=0.008)
    TB(p, "topbar", (-0.715, 0.22, 0.975), (0.715, 0.22, 0.975), 0.022, BM, v=12)
    B(p, "plaque", (0.32, 0.02, 0.05), (0, -0.148, 0.038), GB, b=0.006, sg=1)
    caps1 = ["MAT_PlasticRed", "MAT_PlasticYellow", "MAT_PlasticBlue", "MAT_PlasticMint"]
    caps2 = ["MAT_PlasticPink", "MAT_PlasticRed", "MAT_PlasticYellow", "MAT_PlasticBlue"]
    for i, xx in enumerate((-0.51, -0.17, 0.17, 0.51)):
        dumbbell(p, xx, -0.05, 0.467, 0.085 - 0.004 * i, 0.30, caps1[i], 0.085, True)
        dumbbell(p, xx, 0.16, 0.862, 0.072 - 0.003 * i, 0.28, caps2[i], 0.08, i % 2 == 0)
    KX, KY = -0.34, -0.18
    SP(p, "kb", 0.095, (KX, KY, 0.105), BM, s=(1, 1, 0.95), sg=20, rg=12)
    CY(p, "kbb", 0.078, 0.032, (KX, KY, 0.016), RUB, v=20, b=0.008)
    TO(p, "kbh", 0.062, 0.019, (KX, KY, 0.205), BM, rot=(R(90), 0, R(25)), sm=22, sn=8)
    CY(p, "kbc", 0.03, 0.012, (KX, KY, 0.198), "MAT_PlasticRed", v=16)
    finish("dumbbell_rack", p, (1.5, 0.55, 1.05))


# ---------------------------------------------------------------- 12. treadmill
def build_treadmill():
    p = []
    CO_ = "MAT_SuiteCoral"
    B(p, "deck", (0.84, 1.96, 0.13), (0, 0.0, 0.165), BM, b=0.03, sg=2)
    B(p, "belt", (0.54, 1.76, 0.022), (0, 0.06, 0.238), RUB, b=0.008, sg=1)
    for sx in (-1, 1):
        B(p, "rail", (0.105, 1.78, 0.04), (sx * 0.335, 0.06, 0.247), BG, b=0.012, sg=2)
        B(p, "strip", (0.018, 1.72, 0.012), (sx * 0.392, 0.06, 0.266), CO_, b=0.004, sg=1)
        B(p, "mstrip", (0.026, 1.5, 0.01), (sx * 0.415, 0.20, 0.19), G, b=0.003, sg=1)
        B(p, "step", (0.085, 1.1, 0.026), (sx * 0.46, 0.36, 0.225), SILV, b=0.008, sg=1)
    B(p, "rear", (0.875, 0.09, 0.16), (0, 0.955, 0.16), BG, b=0.035, sg=2)
    B(p, "rearg", (0.5, 0.02, 0.022), (0, 1.0, 0.19), G, b=0.006, sg=1)
    B(p, "hood", (0.86, 0.34, 0.22), (0, -0.83, 0.27), BG, b=0.07, sg=3)
    B(p, "hoodg", (0.6, 0.03, 0.022), (0, -0.995, 0.205), G, b=0.006, sg=1)
    B(p, "hoodl", (0.5, 0.02, 0.016), (0, -0.995, 0.305), CO_, b=0.004, sg=1)
    for sx in (-1, 1):
        TB(p, "up", (sx * 0.35, -0.82, 0.33), (sx * 0.39, -0.64, 1.22), 0.05, BM, v=16, r2=0.04)
        CY(p, "upb", 0.06, 0.05, (sx * 0.352, -0.81, 0.355), BG, v=18, b=0.01)
        TO(p, "upg", 0.048, 0.012, (sx * 0.384, -0.667, 1.087), G, rot=(R(-11.4), R(2.5), 0), sm=22, sn=6)
        TB(p, "hb", (sx * 0.39, -0.655, 1.155), (sx * 0.43, -0.36, 1.05), 0.024, BM, v=12)
        SP(p, "hbj", 0.038, (sx * 0.39, -0.65, 1.17), BG, sg=14, rg=8)
        TB(p, "grip", (sx * 0.432, -0.38, 1.05), (sx * 0.445, -0.06, 1.025), 0.031, RUB, v=14)
        CY(p, "gcap", 0.034, 0.026, (sx * 0.446, -0.05, 1.024), G, v=14, rot=(R(84), 0, R(5)))
    TB(p, "xbar", (-0.39, -0.645, 1.215), (0.39, -0.645, 1.215), 0.022, G, v=12)
    # tilted glowing console
    a = 0.72
    CA = (0, -0.635, 1.30)
    ny, nz = math.sin(a), math.cos(a)
    B(p, "con", (0.86, 0.24, 0.065), CA, BG, b=0.03, sg=2, r=(-a, 0, 0))
    B(p, "conb", (0.50, 0.17, 0.02), (0, CA[1] + ny * 0.03, CA[2] + nz * 0.03), BM, b=0.008, sg=1, r=(-a, 0, 0))
    B(p, "scr", (0.45, 0.125, 0.008), (0, CA[1] + ny * 0.042, CA[2] + nz * 0.042), "MAT_ScreenOn", b=0.003, sg=1, r=(-a, 0, 0))
    for sx in (-1, 1):
        for dy in (-0.05, 0.04):
            CY(p, "btn", 0.02, 0.02, (sx * 0.36, CA[1] + dy * 0.752 + ny * 0.036, CA[2] - dy * 0.659 + nz * 0.036), G, v=12, rot=(-a, 0, 0), b=0.004)
        CY(p, "btnc", 0.016, 0.018, (sx * 0.36, CA[1] + 0.105 * 0.752 + ny * 0.036, CA[2] - 0.105 * 0.659 + nz * 0.036), CO_, v=12, rot=(-a, 0, 0), b=0.004)
    B(p, "cont", (0.62, 0.02, 0.02), (0, CA[1] - 0.125 * 0.752 - 0.02, CA[2] + 0.125 * 0.659 + 0.005), G, b=0.006, sg=1, r=(-a, 0, 0))
    # bottle holder + towel rail
    CY(p, "bhold", 0.045, 0.1, (0.30, -0.70, 0.42), BM, v=18, b=0.012)
    CY(p, "bottle", 0.035, 0.2, (0.30, -0.70, 0.47), "MAT_SuiteCoral", v=16, b=0.01)
    CY(p, "btlcap", 0.022, 0.03, (0.30, -0.70, 0.585), G, v=12)
    TB(p, "trail", (-0.4, 0.55, 0.30), (-0.4, 0.55, 0.36), 0.012, G, v=8)
    B(p, "towel", (0.07, 0.26, 0.2), (-0.42, 0.55, 0.245), TOW, b=0.028, sg=2)
    finish("treadmill", p, (2.0, 0.95, 1.45), rz=R(90))


# ---------------------------------------------------------------- 13. yoga_mat
def build_yoga_mat():
    p = []
    CM = "MAT_SuiteCoralMat"; TM = "MAT_SuiteTealMat"
    B(p, "mat_t", (1.84, 0.66, 0.014), (-0.03, 0, 0.007), TM, b=0.005, sg=1)
    B(p, "mat_c", (1.02, 0.64, 0.014), (-0.42, 0.0, 0.021), CM, b=0.005, sg=1)
    CY(p, "roll", 0.052, 0.64, (0.83, 0, 0.066), CM, v=28, rot=(R(90), 0, 0))
    for sy in (-1, 1):
        CY(p, "rsp", 0.034, 0.01, (0.83, sy * 0.318, 0.066), TM, v=20, rot=(R(90), 0, 0))
        CY(p, "rsp2", 0.014, 0.012, (0.83, sy * 0.320, 0.066), CM, v=14, rot=(R(90), 0, 0))
    TO(p, "strap", 0.054, 0.009, (0.83, 0.19, 0.066), "MAT_SuiteTeal", rot=(R(90), 0, 0), sm=24, sn=6)
    dumbbell(p, 0.12, 0.11, 0.062, 0.05, 0.22, "MAT_PlasticMint", 0.055, True)
    # water bottle
    BX, BY2 = -0.28, 0.20
    CY(p, "wb", 0.037, 0.2, (BX, BY2, 0.114), "MAT_GlassBlue", v=20, b=0.016)
    CY(p, "wbb", 0.038, 0.05, (BX, BY2, 0.13), CM, v=20)
    CY(p, "wbc", 0.026, 0.036, (BX, BY2, 0.232), G, v=16, b=0.006)
    TO(p, "wbl", 0.02, 0.006, (BX + 0.022, BY2, 0.262), G, rot=(R(90), 0, 0), sm=14, sn=5)
    # rolled towel
    CY(p, "tw", 0.044, 0.3, (-0.56, -0.17, 0.058), TOW, v=20, rot=(0, R(90), 0), b=0.01)
    TO(p, "twb", 0.045, 0.008, (-0.56, -0.17, 0.058), "MAT_SuiteTeal", rot=(0, R(90), 0), sm=20, sn=6)
    finish("yoga_mat", p, (1.9, 0.7, 0.07))


# ---------------------------------------------------------------- wine helpers
def bottle_lying(p, x, y, z, glass=GBOT, cap=G, lab="MAT_SuiteLabel", lab2="MAT_SuiteLabelRed", ang=0.0, s=1.0):
    rx = R(90)
    CY(p, "lb", 0.04 * s, 0.19 * s, (x, y + 0.055 * s, z), glass, v=16, rot=(rx, 0, ang))
    CY(p, "ls", 0.04 * s, 0.055 * s, (x, y - 0.0675 * s, z), glass, v=16, r2=0.016 * s, rot=(rx, 0, ang))
    CY(p, "ln", 0.016 * s, 0.065 * s, (x, y - 0.1275 * s, z), glass, v=12, rot=(rx, 0, ang))
    CY(p, "lc", 0.0185 * s, 0.042 * s, (x, y - 0.156 * s, z), cap, v=12, rot=(rx, 0, ang), b=0.003, sg=1)
    CY(p, "ll", 0.0412 * s, 0.08 * s, (x, y + 0.075 * s, z), lab, v=16, rot=(rx, 0, ang))
    CY(p, "ll2", 0.0418 * s, 0.028 * s, (x, y + 0.105 * s, z), lab2, v=16, rot=(rx, 0, ang))


def bottle_stand(p, x, y, z, s=1.0, glass=GBOT, cap=G, lab="MAT_SuiteLabel", lab2="MAT_SuiteLabelRed"):
    CY(p, "wb", 0.04 * s, 0.19 * s, (x, y, z + 0.095 * s), glass, v=18, b=0.008 * s)
    CY(p, "wsh", 0.04 * s, 0.055 * s, (x, y, z + 0.2175 * s), glass, v=18, r2=0.016 * s)
    CY(p, "wnk", 0.016 * s, 0.07 * s, (x, y, z + 0.275 * s), glass, v=14)
    CY(p, "wcap", 0.019 * s, 0.045 * s, (x, y, z + 0.305 * s), cap, v=14, b=0.003, sg=1)
    CY(p, "wlb", 0.0412 * s, 0.08 * s, (x, y, z + 0.09 * s), lab, v=18)
    CY(p, "wlb2", 0.0418 * s, 0.028 * s, (x, y, z + 0.135 * s), lab2, v=18)


def wine_glass(p, x, y, z, s=1.0, fill=True):
    CY(p, "gb", 0.036 * s, 0.007, (x, y, z + 0.0035), GCL, v=18)
    CY(p, "gst", 0.006 * s, 0.075 * s, (x, y, z + 0.045 * s), GCL, v=10)
    LF(p, "gbl", [(0, 0.016 * s, 0.016 * s), (0.015 * s, 0.036 * s, 0.036 * s), (0.05 * s, 0.047 * s, 0.047 * s),
                  (0.085 * s, 0.043 * s, 0.043 * s), (0.105 * s, 0.038 * s, 0.038 * s)], GCL, seg=18, l=(x, y, z + 0.08 * s), cap=False)
    if fill:
        CY(p, "gwn", 0.039 * s, 0.032 * s, (x, y, z + 0.132 * s), "MAT_SuiteWine", v=16)


# ---------------------------------------------------------------- 14. wine_rack
def build_wine_rack():
    p = []
    B(p, "back", (1.95, 0.03, 2.3), (0, 0.195, 1.15), WDK, b=0.008, sg=1)
    for sx in (-1, 1):
        B(p, "side", (0.05, 0.42, 2.3), (sx * 0.95, 0, 1.15), WDK, b=0.01, sg=1)
        B(p, "sidet", (0.02, 0.02, 2.24), (sx * 0.972, -0.208, 1.15), G, b=0.005, sg=1)
    B(p, "top", (1.95, 0.42, 0.055), (0, 0, 2.2725), WDK, b=0.012, sg=1)
    B(p, "topg", (1.96, 0.03, 0.022), (0, -0.20, 2.26), G, b=0.006, sg=1)
    B(p, "base", (1.9, 0.42, 0.075), (0, 0, 0.0375), WDK, b=0.01, sg=1)
    B(p, "cab", (1.88, 0.40, 0.42), (0, 0.0, 0.285), WDK, b=0.012, sg=1)
    for dx in (-0.62, 0.0, 0.62):
        B(p, "drw", (0.575, 0.024, 0.3), (dx, -0.20, 0.285), WAL, b=0.01, sg=1)
        for zz in (0.405, 0.165):
            B(p, "drwg", (0.5, 0.012, 0.014), (dx, -0.214, zz), G, b=0.003, sg=1)
        TB(p, "dk", (dx - 0.12, -0.23, 0.285), (dx + 0.12, -0.23, 0.285), 0.011, G, v=10)
        for hx in (dx - 0.1, dx + 0.1):
            B(p, "dks", (0.016, 0.03, 0.016), (hx, -0.216, 0.285), G, b=0.004, sg=1)
    ZT = [0.495, 0.86, 1.225, 1.59, 1.955]
    for zt in ZT:
        B(p, "sh", (1.88, 0.37, 0.032), (0, 0.005, zt - 0.016), WDK, b=0.006, sg=1)
        B(p, "shg", (1.9, 0.024, 0.024), (0, -0.188, zt - 0.016), G, b=0.006, sg=1)
        B(p, "shl", (1.76, 0.014, 0.012), (0, -0.16, zt - 0.04), LED, b=0.003, sg=1)
    for dx in (-0.31, 0.31):
        B(p, "div", (0.036, 0.36, 1.47), (dx, 0.005, 1.225), WDK, b=0.006, sg=1)
        B(p, "divg", (0.022, 0.02, 1.47), (dx, -0.182, 1.225), G, b=0.005, sg=1)
    B(p, "tl", (1.86, 0.02, 0.014), (0, -0.15, 2.232), LED, b=0.003, sg=1)
    labs = ["MAT_SuiteLabel", "MAT_SuiteLabelRed", "MAT_SuiteLabelNavy", "MAT_SuiteLabel"]
    caps = [G, GR, "MAT_FabricRed", G, GR]
    k = 0
    for cx in (-0.62, 0.0, 0.62):
        for r_i, zt in enumerate(ZT[:4]):
            for bi, bx in enumerate((-0.052, 0.052)):
                bottle_lying(p, cx + bx, 0.0, zt + 0.042, GBOT, caps[k % len(caps)], labs[k % 4], labs[(k + 1) % 4])
                k += 1
            if (r_i + int(round(cx * 2))) % 2 == 0:
                bottle_lying(p, cx, 0.0, zt + 0.112, "MAT_SuiteWine", caps[(k + 2) % len(caps)], labs[(k + 2) % 4], labs[k % 4])
                k += 1
    # top decor: grape wreath, glasses, bottle
    WX, WY, WZ = -0.62, 0.04, 2.08
    TO(p, "wr", 0.112, 0.01, (WX, WY, WZ), GB, rot=(R(90), 0, R(8)), sm=32, sn=6)
    for i, (dx, dz) in enumerate([(-0.03, 0.0), (0.03, 0.0), (0.0, 0.03), (0.0, -0.03), (-0.02, 0.065), (0.02, 0.065), (0.0, 0.095), (-0.025, -0.06), (0.025, -0.06)]):
        SP(p, "gr", 0.031, (WX - 0.02 + dx, WY, WZ + dz), "MAT_SuiteGrape", sg=12, rg=8)
    for i in range(5):
        a = R(40 + 72 * i)
        SP(p, "glf", 0.045, (WX + 0.118 * math.cos(a), WY, WZ + 0.118 * math.sin(a)), "MAT_LeafGreen", s=(1.25, 0.35, 0.95), rot=(0, R(90) - a, 0.3), sg=10, rg=6)
    wine_glass(p, 0.28, 0.03, 1.955, 0.95)
    wine_glass(p, 0.47, -0.02, 1.955, 0.95)
    bottle_stand(p, 0.78, 0.03, 1.955, 0.82, "MAT_SuiteWine", G, "MAT_SuiteLabel", "MAT_SuiteLabelNavy")
    finish("wine_rack", p, (1.95, 0.42, 2.3))


# ---------------------------------------------------------------- 15. wine_barrel
def build_wine_barrel():
    p = []
    BZ = 0.46
    prof = [(-0.335, 0.25), (-0.33, 0.27), (-0.31, 0.295), (-0.22, 0.322), (-0.11, 0.343), (0.0, 0.35),
            (0.11, 0.343), (0.22, 0.322), (0.31, 0.295), (0.33, 0.27), (0.335, 0.25)]
    LF(p, "barrel", [(z, r, r) for z, r in prof], OAK, seg=28, l=(0, 0, BZ), rot=(0, R(90), 0))
    for sx in (-1, 1):
        TO(p, "hoop1", 0.352, 0.015, (sx * 0.09, 0, BZ), GB, rot=(0, R(90), 0), sm=36, sn=8)
        TO(p, "hoop2", 0.323, 0.014, (sx * 0.25, 0, BZ), GB, rot=(0, R(90), 0), sm=36, sn=8)
        TO(p, "endr", 0.264, 0.012, (sx * 0.332, 0, BZ), G, rot=(0, R(90), 0), sm=32, sn=6)
        CY(p, "bung", 0.026, 0.012, (sx * 0.338, 0, BZ), WDK, v=14)
        B(p, "stave", (0.012, 0.02, 0.6), (sx * 0.334, 0.0, BZ + 0.10), "MAT_WoodWalnut", b=0.0, sg=1)
    # stand: two runners + two cradle beams + gold feet
    for sx in (-1, 1):
        B(p, "runner", (0.085, 0.66, 0.07), (sx * 0.37, 0, 0.035), WDK, b=0.016, sg=1)
        for sy in (-1, 1):
            B(p, "rcap", (0.095, 0.035, 0.076), (sx * 0.37, sy * 0.325, 0.036), G, b=0.008, sg=1)
    for sy in (-1, 1):
        B(p, "cradle", (0.90, 0.085, 0.076), (0, sy * 0.16, 0.111), WDK, b=0.016, sg=1)
        B(p, "cradleg", (0.05, 0.02, 0.078), (0, sy * 0.16 - sy * 0.043, 0.111), G, b=0.004, sg=1)
    B(p, "cross", (0.07, 0.26, 0.055), (0, 0, 0.045), WDK, b=0.012, sg=1)
    # top pedestal + tray + bottle + glasses + grapes
    CY(p, "ped", 0.165, 0.07, (0, -0.01, 0.795), TEAK, v=28, b=0.012)
    CY(p, "tray", 0.20, 0.02, (0, -0.01, 0.84), TEAK, v=32, b=0.008)
    TO(p, "trayg", 0.197, 0.008, (0, -0.01, 0.85), G, sm=32, sn=6)
    TY = 0.852
    bottle_stand(p, 0.055, -0.01, TY, 0.6, "MAT_SuiteWine", G, "MAT_SuiteLabel", "MAT_SuiteLabelRed")
    wine_glass(p, -0.085, 0.07, TY, 0.88)
    wine_glass(p, -0.085, -0.09, TY, 0.88)
    for dx, dy, dz in [(0.135, 0.085, 0.018), (0.16, 0.07, 0.018), (0.148, 0.10, 0.018), (0.147, 0.05, 0.018), (0.148, 0.078, 0.046)]:
        SP(p, "grp", 0.02, (dx, dy, TY + dz), "MAT_SuiteGrape", sg=10, rg=6)
    SP(p, "grpl", 0.04, (0.152, 0.12, TY + 0.022), "MAT_LeafGreen", s=(1.2, 0.4, 0.9), rot=(0.3, 0, 0.5), sg=10, rg=6)
    finish("wine_barrel", p, (0.85, 0.85, 1.05))


# ---------------------------------------------------------------- 16. jacuzzi
def build_jacuzzi():
    p = []
    TILE = "MAT_TEX_pool_tile"
    LF(p, "outer", [(0.005, 0.84, 0.84), (0.012, 0.90, 0.90), (0.06, 0.955, 0.955), (0.28, 0.99, 0.99),
                    (0.60, 1.025, 1.025), (0.82, 1.06, 1.06), (0.90, 1.07, 1.07), (0.935, 1.045, 1.045)], WG, seg=48, cap=False)
    LF(p, "inner", [(0.935, 1.045, 1.045), (0.925, 1.015, 1.015), (0.87, 0.985, 0.985), (0.76, 0.965, 0.965),
                    (0.62, 0.95, 0.95), (0.56, 0.945, 0.945)], TILE, seg=48, cap=False)
    LF(p, "ifloor", [(0.56, 0.945, 0.945), (0.58, 0.945, 0.945)], TILE, seg=48)
    LF(p, "water", [(0.735, 0.972, 0.972), (0.758, 0.972, 0.972)], WATER, seg=48)
    LF(p, "rim", [(0.895, 1.035, 1.035), (0.898, 1.085, 1.085), (0.915, 1.104, 1.104), (0.945, 1.108, 1.108),
                  (0.966, 1.098, 1.098), (0.972, 1.068, 1.068), (0.958, 1.032, 1.032), (0.936, 1.014, 1.014),
                  (0.924, 1.004, 1.004)], TEAK, seg=48, cap=False)
    LF(p, "goldring", [(0.852, 1.060, 1.060), (0.86, 1.078, 1.078), (0.888, 1.078, 1.078), (0.897, 1.070, 1.070)], G, seg=48, cap=False)
    LF(p, "goldbase", [(0.028, 0.918, 0.918), (0.036, 0.938, 0.938), (0.07, 0.964, 0.964), (0.08, 0.962, 0.962)], G, seg=48, cap=False)
    # jets
    for k in range(6):
        a = R(30 + 60 * k)
        ca, sa = math.cos(a), math.sin(a)
        CY(p, "jet", 0.052, 0.04, (0.972 * ca, 0.972 * sa, 0.80), G, v=20, rot=(0, R(90), a), b=0.008)
        CY(p, "jetf", 0.034, 0.05, (0.972 * ca, 0.972 * sa, 0.80), BM, v=16, rot=(0, R(90), a))
    for k in range(4):
        a = R(45 + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        CY(p, "jet2", 0.045, 0.04, (0.955 * ca, 0.955 * sa, 0.64), G, v=18, rot=(0, R(90), a), b=0.008)
        CY(p, "jet2f", 0.03, 0.05, (0.955 * ca, 0.955 * sa, 0.64), BM, v=14, rot=(0, R(90), a))
    # foam clusters
    for i in range(30):
        a = 2 * math.pi * _fr(i * 1.31 + 0.7)
        rr = 0.22 + 0.70 * _fr(i * 2.17 + 0.3)
        fr = 0.045 + 0.05 * _fr(i * 3.7)
        SP(p, "foam", fr, (rr * math.cos(a), rr * math.sin(a), 0.76 + fr * 0.2), "MAT_SuiteFoam", s=(1, 1, 0.62), sg=10, rg=6)
    for i in range(8):
        a = R(30 + 45 * i)
        SP(p, "foam2", 0.07, (0.80 * math.cos(a), 0.80 * math.sin(a), 0.775), "MAT_SuiteFoam", s=(1.25, 1.25, 0.55), sg=10, rg=6)
    # two steps at front-left
    B(p, "st1", (0.54, 0.20, 0.30), (-0.72, -1.10, 0.15), WG, b=0.03, sg=2)
    B(p, "st1g", (0.55, 0.21, 0.014), (-0.72, -1.097, 0.296), G, b=0.004, sg=1)
    B(p, "st1t", (0.56, 0.215, 0.036), (-0.72, -1.095, 0.318), TEAK, b=0.01, sg=1)
    B(p, "st2", (0.50, 0.16, 0.60), (-0.72, -0.94, 0.30), WG, b=0.03, sg=2)
    B(p, "st2g", (0.51, 0.17, 0.014), (-0.72, -0.943, 0.594), G, b=0.004, sg=1)
    B(p, "st2t", (0.52, 0.185, 0.036), (-0.72, -0.947, 0.618), TEAK, b=0.01, sg=1)
    finish("jacuzzi", p, (2.4, 2.4, 0.95))


# ---------------------------------------------------------------- 17. spa_bed
def build_spa_bed():
    p = []
    CS = "MAT_FabricVelvetCream"; SG = "MAT_FabricSage"
    for sx in (-1, 1):
        for sy in (-1, 1):
            CY(p, "leg", 0.044, 0.44, (sx * 0.80, sy * 0.29, 0.24), TEAK, v=16, r2=0.03, b=0.008)
            CY(p, "lcap", 0.038, 0.045, (sx * 0.80, sy * 0.29, 0.0225), G, v=16, b=0.008)
            TO(p, "lring", 0.038, 0.008, (sx * 0.80, sy * 0.29, 0.40), G, sm=16, sn=5)
        B(p, "sbeam", (0.06, 0.58, 0.06), (sx * 0.80, 0, 0.12), TEAK, b=0.014, sg=1)
    for sy in (-1, 1):
        B(p, "lbeam", (1.60, 0.06, 0.065), (0, sy * 0.29, 0.15), TEAK, b=0.014, sg=1)
    B(p, "frame", (1.92, 0.74, 0.10), (0, 0, 0.50), TEAK, b=0.028, sg=2)
    B(p, "pad", (1.94, 0.76, 0.14), (0, 0, 0.62), CS, b=0.06, sg=3)
    B(p, "band", (0.46, 0.775, 0.15), (0.44, 0, 0.622), SG, b=0.06, sg=3)
    for dx in (-0.232, 0.232):
        B(p, "bandg", (0.016, 0.778, 0.142), (0.44 + dx, 0, 0.618), G, b=0.004)
    # face hole + U headrest at -X
    FX = -0.70
    TO(p, "fring", 0.095, 0.036, (FX, 0, 0.70), CS, sm=28, sn=10)
    CY(p, "fhole", 0.082, 0.02, (FX, 0, 0.652), "MAT_FabricBlack", v=24)
    B(p, "uf", (0.085, 0.36, 0.062), (-0.905, 0, 0.734), CS, b=0.03, sg=2)
    for sy in (-1, 1):
        B(p, "us", (0.25, 0.085, 0.062), (-0.795, sy * 0.135, 0.734), CS, b=0.03, sg=2)
    # knee bolster, towels, tray, candles, bowls
    CY(p, "bolster", 0.05, 0.5, (-0.10, 0, 0.738), TOW, v=20, rot=(0, R(90), 0), b=0.012)
    folded_stack(p, 0.16, -0.12, 0.69, 3, [TOW, "MAT_FabricTeal", TOW], 0.3, 0.22, 0.04)
    B(p, "tray", (0.30, 0.52, 0.024), (0.74, 0.0, 0.702), TEAK, b=0.01, sg=1)
    for sy in (-1, 1):
        B(p, "trayg", (0.31, 0.03, 0.02), (0.74, sy * 0.235, 0.716), G, b=0.006, sg=1)
    TY = 0.714
    for sy in (-1, 1):
        CY(p, "cdis", 0.048, 0.012, (0.74, sy * 0.13, TY + 0.006), G, v=20)
        CY(p, "cnd", 0.036, 0.085, (0.74, sy * 0.13, TY + 0.054), "MAT_Candle", v=20, b=0.008)
    CY(p, "ob", 0.03, 0.11, (0.74, 0.0, TY + 0.055), "MAT_SuiteSoap", v=18, b=0.01)
    CY(p, "obc", 0.014, 0.03, (0.74, 0.0, TY + 0.125), G, v=12)
    # flower bowl
    BX, BY3 = -0.40, 0.23
    LF(p, "bowl", [(0.0, 0.04, 0.04), (0.025, 0.075, 0.075), (0.05, 0.097, 0.097), (0.056, 0.09, 0.09)], CER, seg=22, l=(BX, BY3, 0.69))
    CY(p, "bwlw", 0.084, 0.008, (BX, BY3, 0.736), WATER, v=22)
    for i in range(6):
        a = R(60 * i + 15)
        SP(p, "pet", 0.021, (BX + 0.055 * math.cos(a), BY3 + 0.055 * math.sin(a), 0.744), "MAT_PetalPink", s=(1, 1, 0.5), sg=10, rg=6)
    for i in range(5):
        a = R(72 * i)
        SP(p, "flp", 0.02, (BX - 0.015 + 0.026 * math.cos(a), BY3 - 0.01 + 0.026 * math.sin(a), 0.748), "MAT_PetalWhite", s=(1, 1, 0.6), sg=8, rg=5)
    SP(p, "flc", 0.014, (BX - 0.015, BY3 - 0.01, 0.752), "MAT_PetalYellow", sg=8, rg=5)
    finish("spa_bed", p, (2.0, 0.82, 0.8))


# ---------------------------------------------------------------- 18. telescope
def _eul(d):
    return tuple(Vector(d).to_track_quat('Z', 'Y').to_euler())


def build_telescope():
    p = []
    mids = []
    for adeg in (90, 210, 330):
        a = R(adeg)
        ca, sa = math.cos(a), math.sin(a)
        top = Vector((0.045 * ca, 0.045 * sa, 1.0))
        bot = Vector((0.40 * ca, 0.40 * sa, 0.0))
        TB(p, "tleg", top, bot, 0.025, WAL, v=12, r2=0.017)
        dirv = (bot - top).normalized()
        TB(p, "tfoot", bot, bot - dirv * 0.09, 0.022, G, v=12, r2=0.019)
        mid = top.lerp(bot, 0.56)
        mids.append(mid)
        p.append(C.torus("tclamp", 0.027, 0.009, mid, GB, rot=_eul(dirv), seg_major=16, seg_minor=6))
    for i in range(3):
        TB(p, "spr", mids[i], mids[(i + 1) % 3], 0.011, WAL, v=8)
        TB(p, "sprc", mids[i].lerp(mids[(i + 1) % 3], 0.5), mids[(i + 1) % 3], 0.007, G, v=6)
    CY(p, "tray", 0.145, 0.016, (0, 0, 0.425), TEAK, v=28, b=0.006)
    TO(p, "trayg", 0.145, 0.008, (0, 0, 0.435), G, sm=28, sn=6)
    CY(p, "hub", 0.056, 0.10, (0, 0, 0.985), GB, v=20, b=0.012)
    CY(p, "hubc", 0.05, 0.06, (0, 0, 0.915), G, v=20, r2=0.032)
    CY(p, "col", 0.032, 0.10, (0, 0, 1.07), GB, v=18)
    for sx in (-1, 1):
        B(p, "yoke", (0.03, 0.065, 0.15), (sx * 0.085, 0, 1.13), GB, b=0.01, sg=1)
    CY(p, "axis", 0.024, 0.24, (0, 0, 1.13), G, v=16, rot=(0, R(90), 0), b=0.006)
    a = R(55)
    P0 = Vector((0, 0, 1.13))
    d = Vector((0, -math.sin(a), math.cos(a)))
    u = Vector((0, math.cos(a), math.sin(a)))
    rot = (a, 0, 0)
    CY(p, "tube", 0.064, 0.56, P0, GB, v=24, rot=rot, b=0.008)
    c = P0 + d * 0.34
    CY(p, "dew", 0.072, 0.17, c, G, v=24, rot=rot, r2=0.078, b=0.006)
    c = P0 + d * 0.432
    CY(p, "lens", 0.066, 0.014, c, BG, v=24, rot=rot)
    TO(p, "lensr", 0.074, 0.01, c, G, rot=rot, sm=24, sn=6)
    c = P0 - d * 0.30
    CY(p, "cell", 0.058, 0.06, c, G, v=20, rot=rot, r2=0.036)
    c = P0 - d * 0.37
    CY(p, "eye", 0.028, 0.09, c, BM, v=16, rot=rot)
    c = P0 - d * 0.43
    CY(p, "eyec", 0.035, 0.035, c, G, v=16, rot=rot, b=0.006)
    for s in (-0.18, 0.16):
        TO(p, "tring", 0.068, 0.013, P0 + d * s, G, rot=rot, sm=24, sn=6)
        B(p, "tbrk", (0.06, 0.05, 0.09), P0 + d * s - u * 0.075, GB, b=0.01, sg=1, r=rot)
    # finder scope
    P0f = P0 + u * 0.105 + d * 0.05
    CY(p, "fsc", 0.02, 0.27, P0f, G, v=16, rot=rot)
    CY(p, "fscf", 0.026, 0.035, P0f + d * 0.145, G, v=16, rot=rot, b=0.005)
    CY(p, "fscr", 0.016, 0.045, P0f - d * 0.155, BM, v=12, rot=rot)
    for dd in (-0.06, 0.07):
        TB(p, "fsb", P0 + d * dd + u * 0.05, P0f + d * dd, 0.011, GB, v=8)
    # focus knobs
    kc = P0 - d * 0.22
    for sx in (-1, 1):
        CY(p, "fkn", 0.03, 0.04, kc + Vector((sx * 0.082, 0, 0)), G, v=18, rot=(0, R(90), 0), b=0.008)
        CY(p, "fkn2", 0.014, 0.025, kc + Vector((sx * 0.11, 0, 0)), GB, v=12, rot=(0, R(90), 0))
    finish("telescope", p, (0.9, 0.9, 1.45))


# ---------------------------------------------------------------- 19. sculpture_gold
def build_sculpture_gold():
    p = []
    B(p, "step", (0.70, 0.70, 0.06), (0, 0, 0.03), MARB, b=0.012, sg=2)
    B(p, "stepg", (0.655, 0.655, 0.02), (0, 0, 0.068), G, b=0.005, sg=1)
    B(p, "plinth", (0.60, 0.60, 0.95), (0, 0, 0.54), MARB, b=0.015, sg=2)
    B(p, "inlay", (0.61, 0.61, 0.022), (0, 0, 0.955), G, b=0.005, sg=1)
    B(p, "cap", (0.585, 0.585, 0.032), (0, 0, 1.02), G, b=0.008, sg=1)
    ZA = 1.335
    TO(p, "ringA", 0.25, 0.05, (0, 0, ZA), G, rot=(R(90), 0, 0), sm=44, sn=14)
    TO(p, "ringB", 0.155, 0.04, (0, 0, 1.535), G, rot=(R(90), 0, R(90)), sm=40, sn=12)
    TO(p, "ringC", 0.15, 0.035, (-0.02, 0.0, 1.46), G, rot=(R(90) + R(24), R(32), R(12)), sm=36, sn=12)
    SP(p, "sph1", 0.048, (0.20, -0.20, 1.078), G, sg=20, rg=12)
    SP(p, "sph2", 0.034, (-0.21, -0.19, 1.068), G, sg=18, rg=10)
    finish("sculpture_gold", p, (0.7, 0.7, 1.75))


# ---------------------------------------------------------------- 20. greenhouse_bench
def orchid(p, x, y, z, h=0.25, petal="MAT_PetalPink", pr=0.07, ph=0.105, potm="MAT_Ceramic", seed=0.3):
    potted(p, x, y, z, pr, ph, potm, "MAT_LeafDark", 5, pr * 1.45, 0.115, seed)
    top = z + ph
    for sgn in (-1, 1):
        b0 = Vector((x + sgn * 0.02, y, top))
        b1 = Vector((x + sgn * 0.07, y + 0.01, top + h * 0.55))
        b2 = Vector((x + sgn * 0.155, y - 0.03, top + h))
        TB(p, "ost", b0, b1, 0.008, "MAT_LeafDark", v=6)
        TB(p, "ost", b1, b2, 0.006, "MAT_LeafDark", v=6)
        for px_, py_, pz_ in [(0.058, 0.0, 0.64), (0.108, -0.012, 0.87), (0.152, -0.03, 1.0)]:
            bx_, by_, bz_ = x + sgn * px_, y + py_, top + h * pz_
            for j in range(5):
                a = R(72 * j + 18)
                SP(p, "opet", 0.03, (bx_ + 0.03 * math.cos(a), by_ + 0.03 * math.sin(a), bz_), petal, s=(1, 1, 0.55), rot=(0.35, 0, a), sg=8, rg=5)
            SP(p, "oeye", 0.014, (bx_, by_, bz_ + 0.008), "MAT_PetalYellow", sg=8, rg=5)


def build_greenhouse_bench():
    p = []
    TT = 0.755
    for sx in (-1, 1):
        B(p, "fleg", (0.065, 0.065, 0.70), (sx * 1.03, -0.25, 0.35), TEAK, b=0.012, sg=1)
        B(p, "bleg", (0.065, 0.065, 0.95), (sx * 1.03, 0.25, 0.475), TEAK, b=0.012, sg=1)
        B(p, "sap", (0.05, 0.50, 0.07), (sx * 1.03, 0, 0.66), TEAK, b=0.012, sg=1)
        B(p, "sap2", (0.05, 0.50, 0.055), (sx * 1.03, 0, 0.265), TEAK, b=0.012, sg=1)
        B(p, "fg", (0.075, 0.075, 0.03), (sx * 1.03, -0.25, 0.015), G, b=0.008, sg=1)
        B(p, "bg", (0.075, 0.075, 0.03), (sx * 1.03, 0.25, 0.015), G, b=0.008, sg=1)
        B(p, "topg", (0.05, 0.60, 0.014), (sx * 1.072, 0, 0.752), G, b=0.004, sg=1)
    for sy in (-1, 1):
        B(p, "ap", (1.98, 0.05, 0.07), (0, sy * 0.25, 0.66), TEAK, b=0.012, sg=1)
        B(p, "ap2", (1.98, 0.05, 0.05), (0, sy * 0.25, 0.255), TEAK, b=0.012, sg=1)
    B(p, "rail", (2.06, 0.045, 0.06), (0, 0.25, 0.935), TEAK, b=0.012, sg=1)
    for x in (-0.52, 0.0, 0.52):
        TB(p, "rbal", (x, 0.25, 0.72), (x, 0.25, 0.91), 0.016, TEAK, v=8)
    for yy in (-0.18, 0.0, 0.18):
        B(p, "lsl", (2.0, 0.155, 0.035), (0, yy, 0.30), TEAK, b=0.008, sg=1)
    for yy in (-0.24, -0.08, 0.08, 0.24):
        B(p, "topb", (2.2, 0.15, 0.04), (0, yy, 0.735), TEAK, b=0.012, sg=1)
    # hanging seed packets
    for px_, cm, shp in [(-0.82, "MAT_SuiteCoral", 1.0), (-0.64, "MAT_PetalYellow", 1.2), (-0.46, "MAT_LeafGreen", 0.9), (-0.28, "MAT_SuiteLabelRed", 1.1)]:
        B(p, "pk", (0.105, 0.014, 0.15), (px_, 0.215, 0.80), "MAT_SuiteLabel", b=0.004, sg=1)
        B(p, "pkb", (0.107, 0.018, 0.045), (px_, 0.215, 0.848), cm, b=0.003, sg=1)
        SP(p, "pkc", 0.022, (px_, 0.204, 0.792), cm, s=(1, 0.4, shp), sg=10, rg=6)
        TO(p, "pkh", 0.016, 0.004, (px_, 0.232, 0.895), G, rot=(R(90), 0, 0), sm=10, sn=5)
    # top tier
    orchid(p, -0.82, 0.05, TT, 0.25, "MAT_PetalPink", 0.075, 0.11, "MAT_Ceramic", 0.3)
    potted(p, -0.45, -0.10, TT, 0.065, 0.10, "MAT_SuiteTerracotta", "MAT_LeafGreen", 8, 0.115, 0.16, 1.5)
    potted(p, -0.14, 0.11, TT, 0.05, 0.072, "MAT_Ceramic", "MAT_LeafLight", 9, 0.075, 0.085, 2.4)
    orchid(p, 0.93, 0.05, TT, 0.22, "MAT_PetalWhite", 0.065, 0.10, "MAT_SuiteTerracotta", 0.9)
    # watering can
    CX, CY2 = 0.36, 0.03
    CY(p, "wcb", 0.075, 0.15, (CX, CY2, TT + 0.075), GB, v=22, r2=0.066, b=0.01)
    CY(p, "wct", 0.048, 0.012, (CX, CY2, TT + 0.155), G, v=22)
    TB(p, "wcs", (CX + 0.06, CY2, TT + 0.045), (CX + 0.20, CY2, TT + 0.155), 0.014, GB, v=10)
    CY(p, "wcr", 0.034, 0.022, (CX + 0.215, CY2, TT + 0.168), G, v=18, rot=(0, R(-52), 0), b=0.005)
    TO(p, "wch", 0.06, 0.011, (CX - 0.072, CY2, TT + 0.08), G, rot=(R(90), 0, 0), sm=22, sn=6)
    # nested terracotta pots
    CY(p, "np1", 0.075, 0.11, (0.64, 0.14, TT + 0.055), "MAT_SuiteTerracotta", v=20, r2=0.058, b=0.006)
    CY(p, "np1r", 0.078, 0.022, (0.64, 0.14, TT + 0.105), "MAT_SuiteTerracotta", v=20)
    CY(p, "np2", 0.056, 0.085, (0.635, 0.135, TT + 0.15), "MAT_SuiteTerracotta", v=18, r2=0.044, b=0.006)
    # trowel + twine
    TB(p, "trh", (0.06, -0.09, TT + 0.022), (0.16, -0.168, TT + 0.022), 0.016, TEAK, v=10)
    CY(p, "trf", 0.02, 0.035, (0.168, -0.174, TT + 0.02), G, v=12, rot=(0, R(90), -0.66))
    B(p, "trb", (0.068, 0.15, 0.01), (0.228, -0.222, TT + 0.012), SILV, b=0.006, sg=1, r=(0, 0, -0.66))
    SP(p, "twine", 0.042, (-0.27, 0.19, TT + 0.042), "MAT_Rope", sg=14, rg=8)
    # lower shelf
    potted(p, -0.74, 0.0, 0.3175, 0.10, 0.14, "MAT_Ceramic", "MAT_LeafGreen", 9, 0.17, 0.15, 0.6)
    potted(p, -0.27, 0.02, 0.3175, 0.08, 0.125, "MAT_SuiteTerracotta", "MAT_LeafDark", 8, 0.14, 0.16, 1.2)
    CY(p, "ep1", 0.088, 0.13, (0.16, 0.0, 0.3175 + 0.065), "MAT_SuiteTerracotta", v=20, r2=0.066, b=0.008)
    CY(p, "ep2", 0.07, 0.11, (0.16, 0.0, 0.3175 + 0.125), "MAT_SuiteTerracotta", v=20, r2=0.052, b=0.008)
    B(p, "soilbag", (0.24, 0.30, 0.2), (0.60, 0.0, 0.3175 + 0.10), "MAT_FabricBeige", b=0.04, sg=2)
    B(p, "soilbgl", (0.15, 0.02, 0.09), (0.60, -0.152, 0.3175 + 0.10), "MAT_LeafDark", b=0.006, sg=1)
    potted(p, 0.93, 0.0, 0.3175, 0.062, 0.10, "MAT_Ceramic", "MAT_LeafGreen", 7, 0.095, 0.12, 3.3)
    finish("greenhouse_bench", p, (2.2, 0.65, 1.0))


# ---------------------------------------------------------------- main + previews
BUILDERS = [("bed_king", build_bed_king), ("nightstand", build_nightstand), ("wardrobe", build_wardrobe),
            ("vanity_mirror", build_vanity_mirror), ("bathtub", build_bathtub), ("shower_stall", build_shower_stall),
            ("vanity_sink", build_vanity_sink), ("bookcase", build_bookcase), ("desk", build_desk),
            ("office_chair", build_office_chair), ("dumbbell_rack", build_dumbbell_rack), ("treadmill", build_treadmill),
            ("yoga_mat", build_yoga_mat), ("wine_rack", build_wine_rack), ("wine_barrel", build_wine_barrel),
            ("jacuzzi", build_jacuzzi), ("spa_bed", build_spa_bed), ("telescope", build_telescope),
            ("sculpture_gold", build_sculpture_gold), ("greenhouse_bench", build_greenhouse_bench)]


def make_preview(builder, cam, target, lens, bg, light, filename):
    C.reset_scene()
    builder()
    C.setup_cycles(samples=20, res=(480, 360), transparent=False, bg_hex=bg, bg_strength=0.9)
    C.box("studio_floor", (16, 16, 0.02), (0, 0, -0.011), "MAT_SuiteStudio", bevel=0.0)
    C.add_area_light("key", (cam[0] * 0.7 + 0.8, cam[1] * 0.75, cam[2] + 1.5), target, energy=light, size=3.4, color=(1.0, 0.92, 0.82))
    C.add_area_light("fill", (-cam[0] * 0.9, cam[1] * 0.85, cam[2] * 0.85), target, energy=light * 0.42, size=5.0, color=(0.76, 0.86, 1.0))
    C.add_area_light("rim", (-cam[0] * 0.25, -cam[1] * 0.95, cam[2] * 1.4 + 1.6), target, energy=light * 0.55, size=2.6, color=(1.0, 0.85, 0.68))
    C.add_camera("cam", cam, target, lens=lens)
    os.makedirs(RENDERS, exist_ok=True)
    C.render_to(os.path.join(RENDERS, filename), (480, 360))


def do_previews():
    make_preview(build_bed_king, (2.85, -3.35, 2.30), (0, 0, 0.66), 50, "#1d2742", 430, "prev_suite_1.png")
    make_preview(build_bathtub, (2.05, -2.35, 1.55), (0.04, 0.0, 0.46), 50, "#20304a", 260, "prev_suite_2.png")
    make_preview(build_jacuzzi, (3.15, -3.55, 2.75), (-0.05, -0.10, 0.42), 46, "#1c2a44", 560, "prev_suite_3.png")


if __name__ == "__main__":
    reg_mats()
    for key, fn in BUILDERS:
        C.reset_scene()
        fn()
    if "--previews" in sys.argv or True:
        do_previews()
    print("ALL DONE")

