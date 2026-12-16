"""Lounge / dining / bar props - procedural Blender assets (offline GLB factory)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from palette import M, register_material
from mathutils import Vector, Matrix, Euler

PI = math.pi
GOLD = "MAT_Gold"
GOLDB = "MAT_GoldBrushed"
MARBLE = "MAT_TEX_marble_white"

_CUSTOM = [
    ("MAT_LoungeWoodPanel", "#4a2c1f", 0.0, 0.42),
    ("MAT_LoungeWoodSlat", "#9a643c", 0.0, 0.5),
    ("MAT_LoungeWineRed", "#7c1526", 0.05, 0.08),
    ("MAT_LoungeWineBlue", "#1c3f86", 0.05, 0.08),
    ("MAT_LoungeWineGreen", "#2c6b3c", 0.05, 0.08),
    ("MAT_LoungeWineAmber", "#c9862a", 0.05, 0.08),
    ("MAT_LoungeWineRose", "#e8899f", 0.0, 0.1),
    ("MAT_LoungeLabelCream", "#f3e6cc", 0.0, 0.6),
    ("MAT_LoungeLabelGold", "#d9b25e", 0.6, 0.3),
    ("MAT_LoungeLinen", "#f2e7d3", 0.0, 0.9),
    ("MAT_LoungeRugCream", "#efe2cd", 0.0, 0.97),
    ("MAT_LoungeRugBlush", "#e7b0ad", 0.0, 0.97),
    ("MAT_LoungeRugRose", "#d98f93", 0.0, 0.97),
    ("MAT_LoungeRugFringe", "#e9d5ae", 0.0, 0.95),
    ("MAT_LoungeCakePink", "#f4b3c2", 0.0, 0.55),
    ("MAT_LoungeCakeCream", "#fff1dc", 0.0, 0.5),
    ("MAT_LoungeBun", "#d99a4e", 0.0, 0.55),
    ("MAT_LoungeMint", "#8fe0c0", 0.0, 0.5),
    ("MAT_LoungeFloor", "#262c40", 0.0, 0.75),
]
for _n, _hx, _mt, _rg in _CUSTOM:
    register_material(_n, _hx, _mt, _rg)


def soft(n, size, loc, mat, bevel=0.05, seg=3, rot=(0, 0, 0)):
    return C.box(n, size, loc, mat, bevel=bevel, seg=seg, rot=rot)


def sph(n, r, loc, mat, scale=(1, 1, 1), rot=(0, 0, 0), seg=14, rings=8):
    return C.sphere(n, r, loc, mat, scale=scale, rot=rot, seg=seg, rings=rings)


def cy(n, r, h, loc, mat, verts=16, rot=(0, 0, 0), r2=None, bevel=0.0, seg=2):
    return C.cyl(n, r, h, loc, mat, verts=verts, rot=rot, r2=r2, bevel=bevel, seg=seg)


def place(objs, loc, rot=(0, 0, 0)):
    m = Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
    for o in objs:
        w = m @ (Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4())
        l, q, s = w.decompose()
        o.location, o.rotation_euler = l, q.to_euler()
    return objs


def shift(objs, loc):
    v = Vector(loc)
    for o in objs:
        o.location = Vector(o.location) + v
    return objs


def finish(parts, key, do_export=True):
    mesh = C.join(parts, key)
    mw = Matrix.Translation(mesh.location) @ mesh.rotation_euler.to_matrix().to_4x4()
    mesh.data.transform(mw)
    mesh.data.update()
    mesh.location = (0, 0, 0)
    mesh.rotation_euler = Euler((0, 0, 0), 'XYZ')
    import bpy
    bpy.context.view_layer.update()
    mn, mx = C.bounds_of([mesh])
    tris = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
    print(f"BOUNDS {key}: {mx.x-mn.x:.3f} x {mx.y-mn.y:.3f} x {mx.z-mn.z:.3f} m | "
          f"x[{mn.x:.2f},{mx.x:.2f}] y[{mn.y:.2f},{mx.y:.2f}] z[{mn.z:.3f},{mx.z:.3f}] | tris={tris}")
    if do_export:
        C.export_glb(key + ".glb", [mesh])
    return mesh


def leg(parts, x, y, z0, z1, rb, rt, mat=GOLD, foot=True, verts=12):
    parts.append(C.cyl("leg", rb, z1 - z0, (x, y, (z0 + z1) / 2), mat, verts=verts, r2=rt))
    if foot:
        parts.append(C.cyl("foot", rb * 1.08, 0.012, (x, y, 0.006), GOLDB, verts=verts, bevel=0.003))


def bottle(parts, x, y, z, h=0.30, r=0.042, mat="MAT_LoungeWineRed", foil=GOLD,
           label="MAT_LoungeLabelCream", rot=(0, 0, 0)):
    t = [C.loft("bt", [(0, r * 0.92, r * 0.92), (0.026, r, r), (h * 0.56, r, r),
                       (h * 0.70, r * 0.60, r * 0.60), (h * 0.80, r * 0.33, r * 0.33),
                       (h * 0.97, r * 0.33, r * 0.33)], mat, segments=14)]
    if label:
        t.append(cy("bl", r * 1.02, h * 0.24, (0, 0, h * 0.36), label, verts=14))
    t.append(cy("bf", r * 0.36, h * 0.10, (0, 0, h - h * 0.05), foil, verts=12, bevel=0.003))
    t.append(cy("br", r * 0.44, 0.008, (0, 0, h * 0.795), foil, verts=12))
    if rot != (0, 0, 0):
        place(t, (x, y, z), rot)
    else:
        shift(t, (x, y, z))
    parts.extend(t)


def coupe(parts, x, y, z, s=1.0, glass="MAT_GlassClear", fill=True, rot=(0, 0, 0)):
    t = [C.cyl("cf", 0.040 * s, 0.008 * s, (0, 0, 0.004 * s), glass, verts=14),
         C.cyl("cs", 0.006 * s, 0.050 * s, (0, 0, 0.033 * s), glass, verts=8),
         C.loft("cb", [(0.058 * s, 0.008 * s, 0.008 * s), (0.066 * s, 0.042 * s, 0.042 * s),
                       (0.090 * s, 0.070 * s, 0.070 * s), (0.118 * s, 0.082 * s, 0.082 * s),
                       (0.125 * s, 0.080 * s, 0.080 * s)], glass, segments=16)]
    if fill:
        t.append(C.cyl("chf", 0.066 * s, 0.008 * s, (0, 0, 0.110 * s), "MAT_Champagne", verts=14))
    if rot != (0, 0, 0):
        place(t, (x, y, z), rot)
    else:
        shift(t, (x, y, z))
    parts.extend(t)


def tumbler(parts, x, y, z, r=0.035, h=0.10, mat="MAT_GlassClear", fill=None):
    parts.append(cy("tb", r, h, (x, y, z + h / 2), mat, verts=16, r2=r * 1.12, bevel=0.003))
    if fill:
        parts.append(cy("tf", r * 0.88, h * 0.55, (x, y, z + h * 0.275), fill, verts=14))


def flower(parts, x, y, z, petal="MAT_PetalPink", r=0.03, n=5, center="MAT_FoodYellow"):
    for i in range(n):
        a = 2 * PI * i / n
        parts.append(sph("fp", r * 0.62, (x + math.cos(a) * r * 0.60, y + math.sin(a) * r * 0.60, z),
                         petal, scale=(1, 1, 0.5), rot=(0, 0, a), seg=10, rings=6))
    parts.append(sph("fc", r * 0.40, (x, y, z + 0.006), center, seg=10, rings=6))


def macaron(parts, x, y, z, col="MAT_FoodPink", r=0.026):
    parts.append(cy("m1", r, 0.008, (x, y, z + 0.004), col, verts=12))
    parts.append(cy("mf", r * 0.92, 0.007, (x, y, z + 0.0115), "MAT_LoungeCakeCream", verts=12))
    parts.append(cy("m2", r, 0.008, (x, y, z + 0.019), col, verts=12))


def candle(parts, x, y, z, r=0.022, h=0.075):
    parts.append(cy("wax", r, h, (x, y, z + h / 2), "MAT_Wax", verts=14, bevel=0.004))
    parts.append(cy("wick", 0.0025, 0.012, (x, y, z + h + 0.004), "MAT_BlackMetal", verts=6))
    parts.append(sph("flame", 0.010, (x, y, z + h + 0.022), "MAT_Candle", scale=(1, 1, 2.0), seg=10, rings=6))

def build_sofa(key, fabric="MAT_FabricBeige", pillows=None, accent=GOLDB, do_export=True):
    pillows = pillows or ["MAT_FabricVelvetCoral", "MAT_FabricTeal", "MAT_FabricYellow"]
    parts = []
    for lx in (-1.12, 0.0, 1.12):
        for ly in (-0.31, 0.33):
            leg(parts, lx, ly, 0.0, 0.135, 0.021, 0.033)
    parts.append(soft("base", (2.44, 0.92, 0.17), (0, 0.01, 0.215), fabric, 0.045, 3))
    parts.append(soft("pipe", (2.34, 0.03, 0.03), (0, -0.452, 0.302), accent, 0.012, 2))
    for sx in (-1, 1):
        parts.append(soft("arm", (0.21, 0.92, 0.44), (sx * 1.19, 0.01, 0.52), fabric, 0.065, 3))
        parts.append(C.cyl("armroll", 0.102, 0.86, (sx * 1.19, 0.0, 0.724), fabric, verts=24,
                           rot=(PI / 2, 0, 0), bevel=0.03, seg=2))
    parts.append(soft("backfrm", (2.16, 0.16, 0.56), (0, 0.40, 0.58), fabric, 0.05, 3))
    cx = (-0.712, 0.0, 0.712)
    for i, x in enumerate(cx):
        parts.append(soft("seat", (0.70, 0.66, 0.17), (x, -0.128, 0.385), fabric, 0.055, 3))
        parts.append(soft("backc", (0.70, 0.15, 0.46), (x, 0.262, 0.625), fabric, 0.055, 3, rot=(-0.07, 0, 0)))
        for dx in (-0.165, 0.165):
            for dz in (-0.13, 0.0, 0.13):
                bx = x + dx
                by = 0.262 - 0.0778 + 0.0699 * dz - 0.004
                bz = 0.625 + 0.0055 + 0.9976 * dz
                parts.append(sph("btn", 0.017, (bx, by, bz), accent, scale=(1, 0.6, 1), seg=10, rings=6))
    p_specs = [((0.42, 0.15, 0.40), (-0.74, 0.075, 0.645), (-0.32, 0.10, 0.14)),
               ((0.42, 0.15, 0.40), (0.74, 0.075, 0.645), (-0.32, -0.10, -0.14)),
               ((0.34, 0.13, 0.32), (0.30, 0.02, 0.60), (-0.36, 0.0, -0.24))]
    for (sz, lc, rt), col in zip(p_specs, pillows):
        parts.append(soft("pillow", sz, lc, col, 0.06, 3, rot=rt))
    return finish(parts, key, do_export)


def build_armchair(key, fabric="MAT_FabricVelvetCream", pillow="MAT_FabricVelvetCoral", accent=GOLD, do_export=True):
    parts = []
    parts.append(soft("plinth", (0.86, 0.84, 0.05), (0, -0.01, 0.155), accent, 0.015, 2))
    for lx in (-0.38, 0.38):
        for ly in (-0.36, 0.34):
            leg(parts, lx, ly, 0.0, 0.13, 0.02, 0.028)
    parts.append(soft("base", (0.90, 0.88, 0.19), (0, -0.015, 0.265), fabric, 0.06, 3))
    parts.append(soft("pipe", (0.84, 0.025, 0.025), (0, -0.45, 0.352), accent, 0.01, 2))
    for sx in (-1, 1):
        parts.append(soft("arm", (0.17, 0.80, 0.44), (sx * 0.405, -0.03, 0.53), fabric, 0.07, 3))
        parts.append(C.cyl("armroll", 0.085, 0.78, (sx * 0.405, -0.03, 0.735), fabric, verts=24,
                           rot=(PI / 2, 0, 0), bevel=0.028, seg=2))
    parts.append(soft("backfrm", (0.80, 0.17, 0.56), (0, 0.375, 0.59), fabric, 0.065, 3))
    parts.append(C.cyl("backroll", 0.075, 0.64, (0, 0.355, 0.80), fabric, verts=24,
                       rot=(0, PI / 2, 0), bevel=0.025, seg=2))
    parts.append(soft("seat", (0.63, 0.62, 0.16), (0, -0.135, 0.43), fabric, 0.055, 3))
    parts.append(soft("backc", (0.62, 0.15, 0.45), (0, 0.245, 0.635), fabric, 0.055, 3, rot=(-0.08, 0, 0)))
    for dx in (-0.15, 0.15):
        for dz in (-0.09, 0.09):
            parts.append(sph("btn", 0.015, (dx, 0.245 - 0.0748 + 0.0799 * dz - 0.003, 0.641 + dz),
                             accent, scale=(1, 0.6, 1), seg=10, rings=6))
    parts.append(soft("lumbar", (0.38, 0.13, 0.27), (0, 0.085, 0.615), pillow, 0.055, 3, rot=(-0.30, 0, 0)))
    return finish(parts, key, do_export)

def build_coffee_table(key="coffee_table", do_export=True):
    parts = []
    for lx in (-0.67, 0.67):
        for ly in (-0.33, 0.33):
            parts.append(soft("cleg", (0.042, 0.042, 0.372), (lx, ly, 0.192), GOLD, 0.012, 2))
            parts.append(soft("cfoot", (0.052, 0.052, 0.014), (lx, ly, 0.007), GOLDB, 0.004, 2))
    for sy in (-1, 1):
        parts.append(soft("apron", (1.34, 0.03, 0.04), (0, sy * 0.33, 0.362), GOLD, 0.01, 2))
    for sx in (-1, 1):
        parts.append(soft("apron", (0.03, 0.64, 0.04), (sx * 0.67, 0, 0.362), GOLD, 0.01, 2))
    parts.append(soft("top", (1.45, 0.78, 0.035), (0, 0, 0.4025), MARBLE, 0.012, 3))
    parts.append(soft("shelf", (1.24, 0.60, 0.026), (0, 0, 0.160), MARBLE, 0.008, 2))
    parts.append(soft("shelftrim", (1.25, 0.022, 0.032), (0, -0.302, 0.160), GOLDB, 0.008, 2))
    for sx in (-1, 1):
        parts.append(soft("sheifrail", (0.03, 0.60, 0.034), (sx * 0.622, 0, 0.154), GOLD, 0.008, 2))
    zs = 0.173
    parts.append(soft("book1", (0.32, 0.24, 0.032), (-0.36, 0.01, zs + 0.016), "MAT_FabricVelvetCoral", 0.006, 2, rot=(0, 0, 0.12)))
    parts.append(soft("book2", (0.28, 0.21, 0.028), (-0.35, -0.01, zs + 0.046), "MAT_FabricTeal", 0.006, 2, rot=(0, 0, -0.09)))
    parts.append(cy("tray", 0.17, 0.018, (0.32, 0.0, zs + 0.009), GOLD, verts=28, bevel=0.005))
    parts.append(C.torus("trayrim", 0.165, 0.007, (0.32, 0.0, zs + 0.019), GOLD, seg_major=28, seg_minor=6))
    zt = zs + 0.028
    parts.append(C.loft("vase", [(0, 0.034, 0.034), (0.02, 0.044, 0.044), (0.07, 0.052, 0.052),
                                 (0.105, 0.026, 0.026), (0.125, 0.034, 0.034)], "MAT_CeramicGold", segments=16, loc=(0.245, -0.05, zt)))
    for i, (fx, fy, col) in enumerate([(0.225, -0.05, "MAT_PetalPink"), (0.275, -0.04, "MAT_PetalWhite"), (0.25, -0.085, "MAT_PetalOrange")]):
        parts.append(C.tube("stem", (0.245, -0.05, zt + 0.118), (fx, fy, zt + 0.148), 0.004, "MAT_LeafGreen", verts=6))
        flower(parts, fx, fy, zt + 0.152, col, 0.021, 5)
    for cfx, cfy in ((0.405, 0.035), (0.335, 0.078)):
        parts.append(cy("cup", 0.028, 0.046, (cfx, cfy, zt + 0.023), "MAT_GlassFrost", verts=14))
        parts.append(cy("wax", 0.022, 0.028, (cfx, cfy, zt + 0.020), "MAT_Wax", verts=12))
        parts.append(sph("flame", 0.009, (cfx, cfy, zt + 0.050), "MAT_Candle", scale=(1, 1, 2.0), seg=10, rings=6))
    return finish(parts, key, do_export)


def build_side_table(key="side_table", do_export=True):
    parts = []
    parts.append(cy("base", 0.175, 0.024, (0, 0, 0.012), GOLD, verts=32, bevel=0.006))
    parts.append(cy("base2", 0.12, 0.016, (0, 0, 0.030), GOLDB, verts=28, bevel=0.004))
    parts.append(cy("col", 0.030, 0.475, (0, 0, 0.2625), GOLD, verts=18, bevel=0.006))
    parts.append(C.torus("ring", 0.072, 0.014, (0, 0, 0.20), GOLD, seg_major=24, seg_minor=8))
    parts.append(cy("collar", 0.155, 0.03, (0, 0, 0.515), GOLDB, verts=32, r2=0.17, bevel=0.006))
    parts.append(cy("top", 0.26, 0.03, (0, 0, 0.545), MARBLE, verts=40, bevel=0.008, seg=3))
    cx, cyy = -0.05, 0.035
    parts.append(cy("coaster", 0.062, 0.01, (cx, cyy, 0.565), GOLD, verts=24, bevel=0.003))
    parts.append(cy("glasscup", 0.044, 0.05, (cx, cyy, 0.595), "MAT_GlassFrost", verts=20, bevel=0.004))
    parts.append(cy("wax", 0.034, 0.03, (cx, cyy, 0.588), "MAT_Wax", verts=16))
    parts.append(sph("flame", 0.011, (cx, cyy, 0.622), "MAT_Candle", scale=(1, 1, 2.0), seg=10, rings=6))
    parts.append(cy("dish", 0.075, 0.01, (0.085, -0.06, 0.565), "MAT_Ceramic", verts=24, bevel=0.004))
    macaron(parts, 0.065, -0.05, 0.570, "MAT_FoodPink", 0.026)
    macaron(parts, 0.105, -0.075, 0.570, "MAT_FoodYellow", 0.026)
    return finish(parts, key, do_export)


def build_rug_rect(key="rug_rect", do_export=True):
    parts = []
    parts.append(soft("base", (3.50, 2.40, 0.020), (0, 0, 0.010), "MAT_FabricCoral", 0.005, 2))
    parts.append(soft("field", (3.22, 2.12, 0.022), (0, 0, 0.0115), "MAT_LoungeRugCream", 0.004, 2))
    for sy in (-1, 1):
        parts.append(soft("gline", (3.06, 0.05, 0.026), (0, sy * 1.02, 0.013), GOLDB, 0.006, 2))
        parts.append(soft("cline", (2.92, 0.03, 0.024), (0, sy * 0.78, 0.0125), "MAT_FabricCoral", 0.005, 2))
    for sx in (-1, 1):
        parts.append(soft("gline", (0.05, 1.99, 0.026), (sx * 1.57, 0, 0.013), GOLDB, 0.006, 2))
        parts.append(soft("cline", (0.03, 1.50, 0.024), (sx * 1.445, 0, 0.0125), "MAT_FabricCoral", 0.005, 2))
        for i in range(24):
            ty = -1.15 + i * 0.10
            parts.append(soft("tassel", (0.065, 0.03, 0.011), (sx * 1.773, ty, 0.0055), "MAT_LoungeRugFringe", 0.003, 1))
    return finish(parts, key, do_export)


def build_rug_round(key="rug_round", do_export=True):
    parts = []
    layers = [(1.30, 0.020, "MAT_LoungeRugBlush"), (1.10, 0.022, "MAT_LoungeRugCream"),
              (0.88, 0.024, "MAT_LoungeRugRose"), (0.60, 0.026, "MAT_LoungeRugCream"),
              (0.36, 0.028, "MAT_LoungeRugBlush")]
    for r, h, mat in layers:
        parts.append(cy("ring", r, h, (0, 0, h / 2), mat, verts=56, bevel=0.006, seg=2))
    parts.append(C.torus("gring", 0.985, 0.007, (0, 0, 0.0225), GOLDB, seg_major=48, seg_minor=6))
    parts.append(C.torus("gring2", 0.49, 0.007, (0, 0, 0.0275), GOLDB, seg_major=36, seg_minor=6))
    return finish(parts, key, do_export)


def build_dining_table(key="dining_table", do_export=True):
    parts = []
    parts.append(soft("top", (2.9, 1.15, 0.05), (0, 0, 0.745), MARBLE, 0.014, 3))
    parts.append(soft("apron", (2.80, 1.05, 0.03), (0, 0, 0.705), GOLDB, 0.01, 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(soft("dleg", (0.07, 0.07, 0.69), (sx * 1.08, sy * 0.40, 0.345), GOLD, 0.016, 2))
            parts.append(soft("dfoot", (0.085, 0.085, 0.016), (sx * 1.08, sy * 0.40, 0.008), GOLDB, 0.005, 2))
        parts.append(soft("dbeam", (0.05, 0.86, 0.06), (sx * 1.08, 0, 0.655), GOLD, 0.014, 2))
    parts.append(soft("stretch", (2.16, 0.05, 0.045), (0, 0, 0.13), GOLD, 0.012, 2))
    parts.append(cy("hub", 0.042, 0.07, (0, 0, 0.13), GOLDB, verts=16, rot=(0, PI / 2, 0), bevel=0.008))
    zt = 0.77
    parts.append(C.loft("vase", [(0, 0.085, 0.085), (0.012, 0.095, 0.095), (0.05, 0.058, 0.058),
                                 (0.12, 0.044, 0.044), (0.19, 0.066, 0.066), (0.225, 0.095, 0.095)],
                        GOLD, segments=24, loc=(0, 0, zt)))
    fspec = [(0.13, 0.03, 0.295, "MAT_PetalPink"), (-0.12, 0.05, 0.305, "MAT_PetalWhite"),
             (0.02, 0.13, 0.315, "MAT_PetalOrange"), (-0.04, -0.13, 0.290, "MAT_PetalPink"),
             (0.09, -0.10, 0.345, "MAT_PetalWhite"), (-0.09, -0.05, 0.355, "MAT_PetalPink")]
    for fx, fy, fz, col in fspec:
        parts.append(C.tube("stem", (0, 0, zt + 0.17), (fx, fy, zt + fz - 0.01), 0.006, "MAT_LeafGreen", verts=6))
        flower(parts, fx, fy, zt + fz, col, 0.048, 6)
    for lx, ly, lz, rz in [(0.06, 0.09, 0.25, 0.4), (-0.08, 0.02, 0.26, -0.5), (0.10, -0.04, 0.27, 1.0),
                           (-0.03, -0.09, 0.24, -1.1), (0.02, 0.03, 0.36, 0.2)]:
        parts.append(sph("leaf", 0.052, (lx, ly, zt + lz), "MAT_LeafGreen", scale=(1.0, 0.45, 0.18), rot=(0.3, 0, rz), seg=12, rings=6))
    for sx in (-1, 1):
        cxx = sx * 0.46
        parts.append(cy("csbase", 0.055, 0.016, (cxx, 0, zt + 0.008), GOLD, verts=20, bevel=0.004))
        parts.append(cy("cstem", 0.012, 0.17, (cxx, 0, zt + 0.10), GOLD, verts=12, bevel=0.003))
        parts.append(sph("cknob", 0.024, (cxx, 0, zt + 0.10), GOLD, seg=14, rings=8))
        parts.append(cy("ccup", 0.024, 0.028, (cxx, 0, zt + 0.20), GOLD, verts=16, r2=0.044, bevel=0.004))
        parts.append(cy("cndl", 0.02, 0.11, (cxx, 0, zt + 0.268), "MAT_Wax", verts=14))
        parts.append(sph("flame", 0.011, (cxx, 0, zt + 0.338), "MAT_Candle", scale=(1, 1, 2.2), seg=10, rings=6))
    return finish(parts, key, do_export)


def build_dining_chair(key="dining_chair", do_export=True):
    parts = []
    velvet = "MAT_FabricVelvetRose"
    parts.append(soft("seat", (0.50, 0.50, 0.11), (0, -0.02, 0.475), velvet, 0.045, 3))
    parts.append(soft("rail", (0.46, 0.46, 0.035), (0, -0.02, 0.4025), GOLD, 0.01, 2))
    for sx in (-1, 1):
        leg(parts, sx * 0.20, -0.22, 0.0, 0.39, 0.016, 0.024, verts=10)
        leg(parts, sx * 0.20, 0.20, 0.0, 0.39, 0.016, 0.024, verts=10)
        parts.append(C.tube("post", (sx * 0.20, 0.205, 0.39), (sx * 0.19, 0.245, 0.90), 0.017, GOLD, verts=10))
        parts.append(sph("pcap", 0.02, (sx * 0.19, 0.245, 0.905), GOLD, seg=12, rings=8))
        parts.append(soft("wing", (0.10, 0.062, 0.32), (sx * 0.215, 0.21, 0.735), velvet, 0.03, 3, rot=(0, 0, -sx * 0.50)))
        parts.append(sph("bbtn", 0.012, (sx * 0.085, 0.205, 0.74), GOLD, scale=(1, 0.6, 1), seg=10, rings=6))
    parts.append(soft("back", (0.40, 0.065, 0.34), (0, 0.243, 0.735), velvet, 0.035, 3))
    return finish(parts, key, do_export)

def build_bar_counter(key="bar_counter", do_export=True):
    parts = []
    parts.append(soft("plinth", (2.80, 0.48, 0.04), (0, 0.06, 0.02), "MAT_BlackGloss", 0.008, 2))
    parts.append(soft("carcass", (2.88, 0.54, 1.03), (0, 0.06, 0.535), "MAT_LoungeWoodPanel", 0.015, 2))
    for i in range(26):
        sx = -1.40 + i * 0.112
        parts.append(soft("slat", (0.058, 0.03, 0.96), (sx, -0.241, 0.535), "MAT_LoungeWoodSlat", 0.008, 2))
    parts.append(soft("led1", (2.80, 0.012, 0.022), (0, -0.219, 0.995), "MAT_LEDWarm", 0.003, 1))
    parts.append(soft("led2", (2.80, 0.012, 0.022), (0, -0.219, 0.075), "MAT_LEDWarm", 0.003, 1))
    parts.append(soft("trim", (2.94, 0.60, 0.035), (0, 0.03, 1.04), GOLDB, 0.008, 2))
    parts.append(soft("ledtop", (2.86, 0.02, 0.016), (0, -0.344, 1.056), "MAT_LEDWarm", 0.003, 1))
    parts.append(soft("top", (3.0, 0.72, 0.06), (0, 0, 1.09), MARBLE, 0.014, 3))
    parts.append(cy("foorail", 0.022, 2.74, (0, -0.33, 0.17), GOLD, verts=16, rot=(0, PI / 2, 0), bevel=0.006))
    for sx in (-1, 1):
        parts.append(sph("railcap", 0.03, (sx * 1.375, -0.33, 0.17), GOLD, seg=14, rings=8))
        for bx in (0.45, 1.15):
            parts.append(C.tube("brk", (sx * bx, -0.235, 0.17), (sx * bx, -0.312, 0.17), 0.014, GOLD, verts=10))
            parts.append(soft("bplate", (0.045, 0.012, 0.055), (sx * bx, -0.215, 0.17), GOLD, 0.004, 1))
    zt = 1.12
    sx0 = -0.84
    parts.append(cy("shk1", 0.050, 0.13, (sx0, 0.05, zt + 0.065), "MAT_Silver", verts=20, r2=0.036, bevel=0.005))
    parts.append(C.torus("shk2", 0.047, 0.006, (sx0, 0.05, zt + 0.132), "MAT_Silver", seg_major=20, seg_minor=6))
    parts.append(cy("shk3", 0.036, 0.05, (sx0, 0.05, zt + 0.160), "MAT_Silver", verts=20, r2=0.026, bevel=0.004))
    parts.append(sph("shk4", 0.017, (sx0, 0.05, zt + 0.196), "MAT_Silver", seg=12, rings=8))
    bottle(parts, -0.52, 0.02, zt, 0.28, 0.036, "MAT_LoungeWineGreen", GOLD, "MAT_LoungeLabelCream")
    bottle(parts, -0.30, 0.05, zt, 0.30, 0.039, "MAT_LoungeWineRed", "MAT_GoldRose", "MAT_LoungeLabelCream")
    bottle(parts, -0.42, 0.12, zt, 0.33, 0.042, "MAT_LoungeWineAmber", GOLD, "MAT_LoungeLabelGold")
    for i, cx in enumerate((-0.08, 0.06, 0.20)):
        coupe(parts, cx, -0.15 + (i % 2) * 0.05, zt, 1.0)
    tumbler(parts, 0.42, -0.10, zt, 0.036, 0.11, "MAT_GlassClear", "MAT_FoodOrange")
    tumbler(parts, 0.53, 0.0, zt, 0.032, 0.10, "MAT_GlassClear", "MAT_FoodYellow")
    gx, gy = 0.88, 0.07
    parts.append(cy("gtray", 0.15, 0.016, (gx, gy, zt + 0.008), GOLD, verts=28, bevel=0.005))
    parts.append(C.torus("gtrayr", 0.146, 0.006, (gx, gy, zt + 0.017), GOLD, seg_major=28, seg_minor=6))
    for dx, dy, rz, col, r in [(-0.055, -0.035, 0.4, "MAT_FoodYellow", 0.036), (0.045, -0.045, -0.3, "MAT_FoodYellow", 0.036),
                               (0.0, 0.035, 1.2, "MAT_FoodYellow", 0.036), (-0.045, 0.06, 0.8, "MAT_FoodGreen", 0.028),
                               (0.06, 0.055, -0.6, "MAT_FoodGreen", 0.028)]:
        parts.append(sph("fruit", r, (gx + dx, gy + dy, zt + 0.016 + r * 0.86), col, scale=(1.28, 1.0, 1.0), rot=(0, 0, rz), seg=14, rings=8))
    return finish(parts, key, do_export)


def build_bar_stool(key="bar_stool", do_export=True):
    parts = []
    velvet = "MAT_FabricVelvetEmerald"
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = (sx * 0.155, sy * 0.155, 0.012)
            p1 = (sx * 0.122, sy * 0.122, 0.715)
            parts.append(C.tube("sleg", p0, p1, 0.016, GOLD, verts=12, r2=0.024))
            parts.append(sph("sfoot", 0.021, (sx * 0.155, sy * 0.155, 0.016), GOLDB, seg=12, rings=8))
    parts.append(C.torus("fring", 0.143, 0.011, (0, 0, 0.28), GOLD, seg_major=28, seg_minor=8))
    parts.append(cy("plate", 0.185, 0.028, (0, 0, 0.716), GOLD, verts=32, bevel=0.008))
    parts.append(cy("seat", 0.20, 0.09, (0, 0, 0.775), velvet, verts=32, bevel=0.036, seg=3))
    parts.append(C.torus("piping", 0.196, 0.010, (0, 0, 0.736), GOLD, seg_major=32, seg_minor=6))
    return finish(parts, key, do_export)


def build_bar_backshelf(key="bar_backshelf", do_export=True):
    parts = []
    wood = "MAT_LoungeWoodPanel"
    parts.append(soft("plinth", (2.28, 0.30, 0.03), (0, 0.01, 0.015), "MAT_BlackGloss", 0.006, 1))
    parts.append(soft("cab", (2.36, 0.36, 0.42), (0, 0.005, 0.23), wood, 0.02, 2))
    for x in (-0.58, 0.0, 0.58):
        parts.append(soft("inlay", (0.012, 0.006, 0.37), (x, -0.173, 0.235), GOLDB, 0.003, 1))
    for x in (-0.29, 0.29):
        parts.append(cy("hnd", 0.009, 0.24, (x, -0.192, 0.25), GOLD, verts=10, bevel=0.003))
        for hz in (0.145, 0.355):
            parts.append(C.tube("hpost", (x, -0.172, hz), (x, -0.192, hz), 0.007, GOLD, verts=8))
    parts.append(soft("counter", (2.38, 0.37, 0.028), (0, 0.005, 0.454), MARBLE, 0.008, 2))
    parts.append(soft("backpanel", (2.32, 0.03, 1.80), (0, 0.175, 1.36), wood, 0.005, 2))
    parts.append(soft("mirror", (2.06, 0.012, 1.50), (0, 0.153, 1.43), "MAT_Mirror", 0.003, 1))
    for sx in (-1, 1):
        parts.append(soft("side", (0.05, 0.37, 2.20), (sx * 1.175, 0.005, 1.16), GOLDB, 0.012, 2))
    parts.append(soft("crown", (2.40, 0.38, 0.06), (0, 0.005, 2.27), GOLD, 0.014, 2))
    parts.append(soft("topled", (2.16, 0.014, 0.014), (0, -0.10, 2.222), "MAT_LEDWarm", 0.003, 1))
    for z in (0.92, 1.36, 1.80):
        parts.append(soft("shelf", (2.28, 0.28, 0.026), (0, 0.03, z), wood, 0.006, 2))
        parts.append(soft("shelflip", (2.28, 0.016, 0.034), (0, -0.115, z), GOLDB, 0.005, 2))
        parts.append(soft("led", (2.16, 0.014, 0.014), (0, -0.085, z - 0.024), "MAT_LEDWarm", 0.003, 1))
    R, G, A, B, P = "MAT_LoungeWineRed", "MAT_LoungeWineGreen", "MAT_LoungeWineAmber", "MAT_LoungeWineBlue", "MAT_LoungeWineRose"
    z0 = 0.468
    bottle(parts, -0.98, 0.09, z0, 0.38, 0.045, R, GOLD, "MAT_LoungeLabelCream")
    bottle(parts, -0.74, 0.09, z0, 0.36, 0.044, G, GOLD, "MAT_LoungeLabelGold")
    bottle(parts, -0.44, 0.09, z0, 0.40, 0.046, A, "MAT_GoldRose", "MAT_LoungeLabelCream")
    bottle(parts, 0.62, 0.09, z0, 0.37, 0.044, B, GOLD, "MAT_LoungeLabelGold")
    bottle(parts, 0.92, 0.09, z0, 0.39, 0.042, P, "MAT_GoldRose", "MAT_LoungeLabelCream")
    for i, tx in enumerate((-0.14, 0.0, 0.14)):
        tumbler(parts, tx, 0.06, z0, 0.036, 0.105 + i * 0.004, "MAT_GlassClear")
    coupe(parts, 0.32, 0.05, z0, 1.0)
    coupe(parts, 0.44, 0.07, z0, 1.0)
    z1 = 0.933
    bottle(parts, -1.00, 0.09, z1, 0.32, 0.042, A, GOLD, "MAT_LoungeLabelCream")
    bottle(parts, -0.77, 0.09, z1, 0.30, 0.040, R, "MAT_GoldRose", "MAT_LoungeLabelCream")
    bottle(parts, 0.42, 0.09, z1, 0.31, 0.040, G, GOLD, "MAT_LoungeLabelGold")
    bottle(parts, 0.66, 0.09, z1, 0.33, 0.042, B, GOLD, "MAT_LoungeLabelCream")
    bottle(parts, 0.91, 0.09, z1, 0.29, 0.038, P, "MAT_GoldRose", "MAT_LoungeLabelGold")
    for tx in (-0.34, -0.22, -0.10):
        coupe(parts, tx, 0.05, z1, 1.0)
    z2 = 1.373
    bottle(parts, -0.88, 0.09, z2, 0.32, 0.042, B, GOLD, "MAT_LoungeLabelGold")
    bottle(parts, -0.61, 0.09, z2, 0.30, 0.040, A, GOLD, "MAT_LoungeLabelCream")
    bottle(parts, 0.50, 0.09, z2, 0.33, 0.043, R, "MAT_GoldRose", "MAT_LoungeLabelCream")
    bottle(parts, 0.78, 0.09, z2, 0.31, 0.040, G, GOLD, "MAT_LoungeLabelGold")
    parts.append(C.loft("decanter", [(0, 0.062, 0.062), (0.02, 0.078, 0.078), (0.09, 0.072, 0.072),
                                     (0.13, 0.026, 0.026), (0.17, 0.024, 0.024), (0.19, 0.034, 0.034)],
                        "MAT_GlassClear", segments=18, loc=(0.02, 0.07, z2)))
    parts.append(sph("stopp", 0.03, (0.02, 0.07, z2 + 0.21), "MAT_GlassClear", seg=14, rings=8))
    z3 = 1.813
    bottle(parts, -0.86, 0.09, z3, 0.30, 0.040, P, "MAT_GoldRose", "MAT_LoungeLabelCream")
    bottle(parts, -0.60, 0.09, z3, 0.32, 0.042, R, GOLD, "MAT_LoungeLabelGold")
    bottle(parts, 0.88, 0.09, z3, 0.30, 0.040, A, GOLD, "MAT_LoungeLabelCream")
    for tx in (0.12, 0.26, 0.40):
        coupe(parts, tx, 0.05, z3, 1.0)
    for tx in (-0.30, -0.17):
        tumbler(parts, tx, 0.06, z3, 0.034, 0.10, "MAT_GlassClear")
    return finish(parts, key, do_export)

def build_buffet_table(key="buffet_table", do_export=True):
    parts = []
    linen = "MAT_LoungeLinen"
    parts.append(soft("cloth", (3.0, 0.95, 0.86), (0, 0, 0.51), linen, 0.025, 3))
    parts.append(soft("top", (3.0, 0.95, 0.03), (0, 0, 0.935), linen, 0.012, 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(cy("bffoot", 0.03, 0.08, (sx * 1.42, sy * 0.40, 0.04), GOLD, verts=12, bevel=0.004))
    for z, hh in ((0.115, 0.045), (0.86, 0.028)):
        for sy in (-1, 1):
            parts.append(soft("band", (3.012, 0.012, hh), (0, sy * 0.478, z), GOLDB, 0.004, 1))
        for sx in (-1, 1):
            parts.append(soft("band", (0.012, 0.962, hh), (sx * 1.503, 0, z), GOLDB, 0.004, 1))
    rx = -0.68
    parts.append(soft("runner", (0.40, 0.962, 0.012), (rx, 0, 0.952), "MAT_FabricVelvetCoral", 0.004, 1))
    for sy in (-1, 1):
        parts.append(soft("rdrop", (0.40, 0.014, 0.28), (rx, sy * 0.478, 0.82), "MAT_FabricVelvetCoral", 0.005, 1))
        parts.append(soft("rtrim", (0.40, 0.02, 0.02), (rx, sy * 0.480, 0.685), GOLDB, 0.005, 1))
    zt = 0.95
    # sushi tray (gold)
    tx, ty = -1.13, 0.0
    parts.append(soft("sushitray", (0.46, 0.30, 0.016), (tx, ty, zt + 0.008), GOLD, 0.005, 2))
    zb = zt + 0.016
    for i, (dx, dy) in enumerate([(-0.16, -0.07), (-0.055, -0.07), (0.055, -0.07), (0.16, -0.07),
                                  (-0.16, 0.07), (-0.055, 0.07), (0.055, 0.07), (0.16, 0.07)]):
        px, py = tx + dx, ty + dy
        if i % 2 == 0:
            parts.append(cy("rice", 0.028, 0.026, (px, py, zb + 0.013), "MAT_Ceramic", verts=14, bevel=0.008))
            topc = ["MAT_FoodOrange", "MAT_FoodRed", "MAT_FoodGreen", "MAT_FoodYellow"][(i // 2) % 4]
            parts.append(soft("neta", (0.058, 0.034, 0.013), (px, py, zb + 0.030), topc, 0.005, 2, rot=(0, 0.08, 0.15 * (1 if i % 4 == 0 else -1))))
            parts.append(soft("nori", (0.016, 0.036, 0.03), (px, py, zb + 0.02), "MAT_BlackGloss", 0.003, 1))
        else:
            parts.append(cy("nori", 0.028, 0.034, (px, py, zb + 0.017), "MAT_BlackGloss", verts=14))
            parts.append(cy("rice", 0.024, 0.008, (px, py, zb + 0.036), "MAT_Ceramic", verts=14))
            parts.append(sph("fill", 0.014, (px, py, zb + 0.041), "MAT_FoodOrange" if i % 4 == 1 else "MAT_FoodGreen", scale=(1, 1, 0.6), seg=10, rings=6))
    # sliders tray
    sx0, sy0 = -0.24, 0.03
    parts.append(soft("slidertray", (0.44, 0.30, 0.016), (sx0, sy0, zt + 0.008), GOLD, 0.005, 2))
    for dx, dy in [(-0.105, -0.07), (0.105, -0.07), (-0.105, 0.07), (0.105, 0.07)]:
        px, py, z = sx0 + dx, sy0 + dy, zb
        parts.append(cy("bunb", 0.042, 0.022, (px, py, z + 0.011), "MAT_LoungeBun", verts=16, bevel=0.006))
        parts.append(cy("patty", 0.045, 0.016, (px, py, z + 0.030), "MAT_FoodChoc", verts=16, bevel=0.005))
        parts.append(soft("cheese", (0.072, 0.072, 0.006), (px, py, z + 0.040), "MAT_FoodYellow", 0.002, 1, rot=(0, 0, 0.6)))
        parts.append(sph("lettuce", 0.048, (px, py, z + 0.046), "MAT_FoodGreen", scale=(1, 1, 0.28), seg=14, rings=6))
        parts.append(sph("bunt", 0.043, (px, py, z + 0.046), "MAT_LoungeBun", scale=(1, 1, 0.66), seg=16, rings=10))
        parts.append(C.tube("pick", (px, py, z + 0.07), (px, py, z + 0.125), 0.003, GOLDB, verts=6))
        parts.append(sph("olive", 0.011, (px, py, z + 0.115), "MAT_FoodGreen", seg=10, rings=6))
    # fruit platter
    fx0, fy0 = 0.36, 0.0
    parts.append(cy("fruitplate", 0.17, 0.018, (fx0, fy0, zt + 0.009), "MAT_Ceramic", verts=32, bevel=0.006))
    zp = zt + 0.018
    for dx, dy, r, col in [(-0.06, 0.055, 0.044, "MAT_FoodOrange"), (0.065, -0.05, 0.044, "MAT_FoodOrange"),
                           (0.065, 0.06, 0.042, "MAT_FoodGreen"), (-0.075, -0.04, 0.042, "MAT_FoodGreen"),
                           (-0.005, 0.085, 0.036, "MAT_FoodOrange")]:
        parts.append(sph("fruit", r, (fx0 + dx, fy0 + dy, zp + r * 0.92), col, seg=16, rings=10))
    parts.append(sph("fruit", 0.038, (fx0 - 0.005, fy0 + 0.005, zp + 0.102), "MAT_FoodGreen", seg=16, rings=10))
    for dx, dy in [(0.0, -0.095), (0.115, 0.0), (-0.12, 0.02), (0.03, -0.12), (-0.04, -0.115)]:
        parts.append(sph("berry", 0.018, (fx0 + dx, fy0 + dy, zp + 0.016), "MAT_FoodBerry", scale=(1, 1, 1.3), seg=12, rings=8))
    for dx, dy in [(0.01, 0.115), (-0.125, -0.02), (0.12, 0.02)]:
        parts.append(sph("straw", 0.016, (fx0 + dx, fy0 + dy, zp + 0.02), "MAT_FoodRed", scale=(1, 1, 1.35), seg=12, rings=8))
    # dessert platter
    dx0, dy0 = 1.08, 0.0
    parts.append(cy("desplate", 0.17, 0.018, (dx0, dy0, zt + 0.009), "MAT_Ceramic", verts=32, bevel=0.006))
    for dx, dy, col in [(-0.09, -0.06, "MAT_FoodPink"), (-0.03, -0.06, "MAT_FoodYellow"), (0.03, -0.06, "MAT_LoungeMint"),
                        (0.09, -0.06, "MAT_FoodPink"), (-0.06, 0.0, "MAT_LoungeMint"), (0.0, 0.0, "MAT_FoodBerry"),
                        (0.06, 0.0, "MAT_FoodYellow")]:
        macaron(parts, dx0 + dx, dy0 + dy, zp, col, 0.027)
    for dx, dy in [(-0.07, 0.085), (0.02, 0.09), (0.095, 0.075)]:
        parts.append(sph("truffle", 0.023, (dx0 + dx, dy0 + dy, zp + 0.021), "MAT_FoodChoc", seg=14, rings=8))
    # back row: cupcake stand, coupes, plates, vase
    csx, csy = -0.22, 0.325
    parts.append(cy("csfoot", 0.07, 0.014, (csx, csy, zt + 0.007), GOLD, verts=20, bevel=0.004))
    parts.append(cy("csstem", 0.013, 0.17, (csx, csy, zt + 0.09), GOLD, verts=12))
    parts.append(cy("csplate", 0.135, 0.014, (csx, csy, zt + 0.18), GOLD, verts=28, bevel=0.005))
    zc = zt + 0.187
    for a, (dx, dy) in enumerate([(0.0, 0.0), (0.075, 0.0), (-0.075, 0.0), (0.038, 0.065), (-0.038, 0.065), (0.038, -0.065), (-0.038, -0.065)]):
        px, py = csx + dx, csy + dy
        parts.append(cy("cupc", 0.028, 0.032, (px, py, zc + 0.016), "MAT_FabricBeige", verts=12, r2=0.036))
        fcol = ["MAT_FoodPink", "MAT_LoungeCakeCream", "MAT_FoodBerry"][a % 3]
        parts.append(sph("frost", 0.034, (px, py, zc + 0.046), fcol, scale=(1, 1, 0.8), seg=12, rings=8))
        parts.append(sph("cherry", 0.011, (px, py, zc + 0.077), "MAT_FoodRed", seg=10, rings=6))
    coupe(parts, 0.06, 0.33, zt, 0.9)
    coupe(parts, 0.19, 0.34, zt, 0.9)
    for i in range(4):
        parts.append(cy("plate", 0.085, 0.012, (-1.42, 0.335, zt + 0.006 + i * 0.013), "MAT_Ceramic", verts=24, bevel=0.004))
    vx, vy = 1.38, 0.27
    parts.append(C.loft("bvase", [(0, 0.036, 0.036), (0.02, 0.048, 0.048), (0.10, 0.05, 0.05),
                                  (0.15, 0.026, 0.026), (0.17, 0.034, 0.034)], "MAT_CeramicGold", segments=16, loc=(vx, vy, zt)))
    for dx, dy, fz, col in [(0.03, 0.0, 0.20, "MAT_PetalPink"), (-0.03, 0.02, 0.21, "MAT_PetalWhite"), (0.0, -0.035, 0.24, "MAT_PetalPink")]:
        parts.append(C.tube("bstem", (vx, vy, zt + 0.16), (vx + dx, vy + dy, zt + fz), 0.004, "MAT_LeafGreen", verts=6))
        flower(parts, vx + dx, vy + dy, zt + fz + 0.004, col, 0.028, 5)
    return finish(parts, key, do_export)


def build_champagne_tower(key="champagne_tower", do_export=True):
    parts = []
    parts.append(cy("base", 0.13, 0.03, (0, 0, 0.015), GOLDB, verts=32, bevel=0.008))
    parts.append(cy("tray", 0.31, 0.03, (0, 0, 0.045), GOLD, verts=40, bevel=0.01))
    parts.append(C.torus("trayrim", 0.30, 0.011, (0, 0, 0.061), GOLD, seg_major=40, seg_minor=8))
    for i in range(6):
        a = PI / 6 + i * PI / 3
        coupe(parts, 0.185 * math.cos(a), 0.185 * math.sin(a), 0.06, 1.0)
    for i in range(3):
        a = PI / 2 + i * 2 * PI / 3
        coupe(parts, 0.098 * math.cos(a), 0.098 * math.sin(a), 0.185, 1.0)
    coupe(parts, 0.0, 0.0, 0.31, 1.0)
    bottle(parts, 0.0, 0.0, 0.405, 0.39, 0.043, "MAT_GlassBottle", GOLD, "MAT_LoungeLabelGold")
    return finish(parts, key, do_export)


def build_ice_bucket(key="ice_bucket", do_export=True):
    parts = []
    S = "MAT_Silver"
    parts.append(cy("bbase", 0.106, 0.016, (0, 0, 0.008), S, verts=24, bevel=0.004))
    parts.append(C.loft("bucket", [(0, 0.112, 0.112), (0.016, 0.124, 0.124), (0.195, 0.159, 0.159), (0.215, 0.167, 0.167)],
                        S, segments=32, loc=(0, 0, 0.015)))
    parts.append(C.torus("brim", 0.161, 0.011, (0, 0, 0.228), S, seg_major=32, seg_minor=8))
    for sx in (-1, 1):
        parts.append(C.torus("handle", 0.023, 0.006, (sx * 0.168, 0, 0.185), S, rot=(PI / 2, 0, 0), seg_major=16, seg_minor=6))
    parts.append(cy("icefill", 0.154, 0.02, (0, 0, 0.222), "MAT_Ice", verts=28))
    for x, y, z, rz in [(-0.085, -0.055, 0.238, 0.5), (0.0, 0.0, 0.243, 0.3), (0.088, -0.035, 0.236, 0.9),
                        (-0.02, -0.095, 0.236, 0.2), (-0.095, 0.035, 0.238, 0.7), (0.04, 0.085, 0.238, 0.4)]:
        parts.append(soft("cube", (0.052, 0.05, 0.044), (x, y, z), "MAT_Ice", 0.01, 2, rot=(0.15, 0.1, rz)))
    for x, y, z in [(0.075, 0.045, 0.244), (-0.045, 0.075, 0.242), (0.06, -0.075, 0.242)]:
        parts.append(sph("iceball", 0.035, (x, y, z), "MAT_Ice", seg=14, rings=8))
    bottle(parts, 0.075, 0.055, 0.170, 0.32, 0.043, "MAT_GlassBottle", GOLD, "MAT_LoungeLabelGold", rot=(0.30, -0.50, 0.0))
    return finish(parts, key, do_export)

def build_cake_stand(key="cake_stand", do_export=True):
    parts = []
    pink, cream = "MAT_LoungeCakePink", "MAT_LoungeCakeCream"
    parts.append(cy("foot", 0.115, 0.022, (0, 0, 0.011), GOLD, verts=32, bevel=0.006))
    parts.append(cy("foot2", 0.085, 0.016, (0, 0, 0.029), GOLDB, verts=28, bevel=0.004))
    parts.append(C.loft("stem", [(0.03, 0.07, 0.07), (0.06, 0.045, 0.045), (0.12, 0.028, 0.028), (0.30, 0.024, 0.024),
                                 (0.42, 0.04, 0.04), (0.462, 0.10, 0.10), (0.475, 0.15, 0.15)], GOLD, segments=24))
    parts.append(cy("tray", 0.25, 0.02, (0, 0, 0.485), GOLD, verts=44, bevel=0.006))
    parts.append(C.torus("trayrim", 0.243, 0.009, (0, 0, 0.492), GOLD, seg_major=44, seg_minor=8))
    z0 = 0.495
    tiers = [(0.195, 0.112, z0, pink, 16), (0.138, 0.092, z0 + 0.112, cream, 14), (0.09, 0.082, z0 + 0.204, pink, 12)]
    for r, h, zb, mat, nd in tiers:
        parts.append(cy("cake", r, h, (0, 0, zb + h / 2), mat, verts=36, bevel=0.01, seg=2))
        fr = cream if mat == pink else pink
        parts.append(C.torus("frost", r - 0.008, 0.012, (0, 0, zb + h - 0.002), fr, seg_major=36, seg_minor=8))
        for i in range(nd):
            a = 2 * PI * i / nd
            parts.append(sph("dot", 0.014, ((r - 0.004) * math.cos(a), (r - 0.004) * math.sin(a), zb + 0.014), fr, scale=(1, 1, 1.15), seg=10, rings=6))
    ztop = z0 + 0.286
    for i in range(5):
        a = 2 * PI * i / 5 + 0.3
        rr = 0.042 if i else 0.0
        parts.append(sph("strb", 0.021, (rr * math.cos(a), rr * math.sin(a), ztop + 0.014 + (0.012 if i == 0 else 0.0)), "MAT_FoodRed", scale=(1, 1, 1.3), seg=12, rings=8))
    for i in range(4):
        a = 2 * PI * i / 4 + 0.9
        parts.append(sph("blu", 0.013, (0.064 * math.cos(a), 0.064 * math.sin(a), ztop + 0.010), "MAT_FoodBerry", seg=10, rings=6))
    parts.append(cy("trod", 0.004, 0.14, (0, 0, ztop + 0.085), GOLD, verts=8))
    parts.append(C.torus("tstar", 0.036, 0.007, (0, 0, ztop + 0.170), GOLD, seg_major=20, seg_minor=6))
    parts.append(sph("tcore", 0.016, (0, 0, ztop + 0.170), GOLD, seg=12, rings=8))
    for a, col in [(0.6, "MAT_PetalPink"), (2.2, "MAT_PetalWhite"), (3.8, "MAT_PetalPink"), (5.4, "MAT_PetalWhite")]:
        flower(parts, 0.218 * math.cos(a), 0.218 * math.sin(a), 0.505, col, 0.026, 5)
    for a, col in [(1.4, "MAT_FoodPink"), (3.0, "MAT_FoodYellow"), (4.6, "MAT_LoungeMint")]:
        macaron(parts, 0.216 * math.cos(a), 0.216 * math.sin(a), 0.495, col, 0.023)
    return finish(parts, key, do_export)


def build_fruit_bowl(key="fruit_bowl", do_export=True):
    parts = []
    gl = "MAT_GlassClear"
    parts.append(cy("bfoot", 0.09, 0.012, (0, 0, 0.006), gl, verts=28))
    parts.append(C.loft("bowl", [(0, 0.080, 0.080), (0.012, 0.094, 0.094), (0.055, 0.147, 0.147), (0.10, 0.192, 0.192),
                                 (0.118, 0.210, 0.210), (0.118, 0.198, 0.198), (0.095, 0.180, 0.180), (0.045, 0.128, 0.128)],
                        gl, segments=28, loc=(0, 0, 0.012)))

    def fruit(x, y, z, r, mat, apple=False, scale=(1, 1, 1), rotz=0.0):
        parts.append(sph("fr", r, (x, y, z), mat, scale=scale, rot=(0, 0, rotz), seg=18, rings=10))
        if apple:
            parts.append(C.tube("stem", (x, y, z + r - 0.004), (x + 0.006, y, z + r + 0.016), 0.003, "MAT_Trunk", verts=6))
            parts.append(sph("fleaf", 0.018, (x + 0.022, y + 0.004, z + r + 0.014), "MAT_LeafGreen",
                             scale=(1.0, 0.5, 0.16), rot=(0.2, 0.3, 0.5), seg=10, rings=6))
        else:
            parts.append(sph("nub", 0.008, (x, y, z + r * scale[2] - 0.004), "MAT_FoodGreen", seg=8, rings=6))

    fruit(0.058, 0.050, 0.170, 0.048, "MAT_FoodOrange")
    fruit(-0.072, -0.035, 0.165, 0.048, "MAT_FoodOrange")
    fruit(-0.055, 0.078, 0.168, 0.046, "MAT_FoodGreen", apple=True)
    fruit(0.088, -0.050, 0.164, 0.045, "MAT_FoodGreen", apple=True)
    fruit(0.008, 0.008, 0.200, 0.038, "MAT_FoodGreen", apple=True)
    fruit(-0.02, -0.115, 0.138, 0.034, "MAT_FoodYellow", scale=(1.35, 1.0, 1.0), rotz=0.95)
    pts = [(-0.155, 0.005, 0.146), (-0.118, -0.060, 0.160), (-0.045, -0.108, 0.164), (0.030, -0.122, 0.160), (0.092, -0.098, 0.150)]
    for i in range(len(pts) - 1):
        parts.append(C.tube("ban", pts[i], pts[i + 1], 0.0165, "MAT_FoodYellow", verts=10))
        if i:
            parts.append(sph("banj", 0.0165, pts[i], "MAT_FoodYellow", seg=10, rings=6))
    parts.append(sph("bantip", 0.007, pts[0], "MAT_Trunk", seg=8, rings=6))
    parts.append(sph("bantip", 0.007, pts[-1], "MAT_Trunk", seg=8, rings=6))
    for x, y, z in [(0.118, -0.032, 0.160), (0.138, -0.045, 0.150), (0.100, -0.058, 0.156),
                    (0.148, -0.012, 0.148), (0.084, -0.018, 0.172), (0.126, 0.006, 0.160)]:
        parts.append(sph("berry", 0.016, (x, y, z), "MAT_FoodBerry", seg=10, rings=6))
    for x, y, z in [(0.060, -0.088, 0.160), (-0.098, -0.082, 0.150)]:
        parts.append(sph("straw", 0.021, (x, y, z), "MAT_FoodRed", scale=(1, 1, 1.3), seg=12, rings=8))
    return finish(parts, key, do_export)


def preview(key, builder, out, target=(0, 0, 0.5), lens=45):
    C.reset_scene()
    C.box("pfloor", (18, 18, 0.02), (0, 0, -0.01), "MAT_LoungeFloor")
    builder(do_export=False)
    C.setup_cycles(samples=20, res=(480, 360), transparent=False, bg_hex="#20263a", bg_strength=0.8)
    C.add_area_light("key", (2.6, -3.2, 3.4), (0, 0, 0.6), energy=480, size=3.0, color=(1.0, 0.95, 0.88))
    C.add_area_light("fill", (-3.2, -2.4, 2.2), (0, 0, 0.6), energy=220, size=3.5, color=(0.82, 0.90, 1.0))
    C.add_area_light("rim", (0.6, 3.4, 3.0), (0, 0, 0.8), energy=260, size=2.5, color=(1.0, 0.88, 0.78))
    C.add_camera("cam", (2.8, -3.4, 2.1), target, lens=lens)
    C.render_to(os.path.join(C.RENDERS, out), res=(480, 360))


def main():
    C.reset_scene(); build_sofa("sofa_mod", "MAT_FabricBeige", ["MAT_FabricVelvetCoral", "MAT_FabricTeal", "MAT_FabricYellow"])
    C.reset_scene(); build_sofa("sofa_coral", "MAT_FabricVelvetCoral", ["MAT_FabricVelvetCream", "MAT_FabricTeal", "MAT_FabricVelvetNavy"])
    C.reset_scene(); build_sofa("sofa_teal", "MAT_FabricTeal", ["MAT_FabricVelvetCoral", "MAT_FabricVelvetCream", "MAT_FabricYellow"])
    C.reset_scene(); build_sofa("sofa_navy", "MAT_FabricVelvetNavy", ["MAT_FabricVelvetCream", "MAT_FabricVelvetCoral", "MAT_FabricBlush"])
    C.reset_scene(); build_armchair("armchair_mod", "MAT_FabricVelvetCream", "MAT_FabricVelvetCoral", GOLD)
    C.reset_scene(); build_armchair("armchair_coral", "MAT_FabricVelvetCoral", "MAT_FabricVelvetCream", GOLD)
    simple = [(build_coffee_table, "coffee_table"), (build_side_table, "side_table"), (build_rug_rect, "rug_rect"),
              (build_rug_round, "rug_round"), (build_dining_table, "dining_table"), (build_dining_chair, "dining_chair"),
              (build_bar_counter, "bar_counter"), (build_bar_stool, "bar_stool"), (build_bar_backshelf, "bar_backshelf"),
              (build_buffet_table, "buffet_table"), (build_champagne_tower, "champagne_tower"), (build_ice_bucket, "ice_bucket"),
              (build_cake_stand, "cake_stand"), (build_fruit_bowl, "fruit_bowl")]
    for fn, key in simple:
        C.reset_scene()
        fn(key)
    if "--no-prev" in sys.argv:
        return
    sofa_cols = ["MAT_FabricVelvetCoral", "MAT_FabricTeal", "MAT_FabricYellow"]
    preview("sofa_mod", lambda do_export=False: build_sofa("sofa_mod", "MAT_FabricBeige", sofa_cols, do_export=do_export),
            "prev_lounge_1.png", (0, 0, 0.45), 44)
    preview("bar_counter", lambda do_export=False: build_bar_counter("bar_counter", do_export),
            "prev_lounge_2.png", (0, 0, 0.75), 40)
    preview("buffet_table", lambda do_export=False: build_buffet_table("buffet_table", do_export),
            "prev_lounge_3.png", (0, 0, 0.62), 40)


if __name__ == "__main__":
    main()
