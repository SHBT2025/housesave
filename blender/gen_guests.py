"""Party guests: 8 adult female influencer variants with a joint hierarchy for procedural animation.

Blender front = -Y, origin on ground. Nominal build height 1.70 m; each guest Root empty carries uniform
scale = height/1.70. Hierarchy per guest:
  Root (empty, scale S)
    Hips (empty @ z 0.95)
      Body   (mesh: torso, swimwear, sarong, jewelry)        origin = Hips
      Head   (mesh: head, face, hair, hat/glasses/earrings)  origin @ neck top z 1.50
      ArmL   (mesh upper arm, origin @ shoulder)  -> ForearmL (mesh, origin @ elbow)
      ArmR   -> ForearmR
      ThighL (mesh, origin @ hip joint)           -> CalfL    (mesh incl. foot, origin @ knee)
      ThighR  -> CalfR
glTF Y-up: limb forward/back swing = rotation.x; hands/feet follow parents.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import common as C
from palette import M, register_material

HIP_Z = 0.95
HEAD_Z = 1.50
HIPS_HEAD = (0.0, 0.0, HEAD_Z - HIP_Z)
SHO_X, SHO_Z = 0.150, 0.465
ELB = (0.0457, 0.0, -0.266)
FORE_LEN = 0.24
THIGH_LEN = 0.45
CALF_LEN = 0.385
HIPJ = (0.085, 0.0, -0.030)

for _n, _c, _r, _co in [
    ("MAT_SkinPorcelain", "#f7d7c3", 0.52, 0.04), ("MAT_SkinFair", "#f1c6a6", 0.52, 0.04),
    ("MAT_SkinLightTan", "#e5b089", 0.52, 0.04), ("MAT_SkinTan", "#d39b6e", 0.52, 0.04),
    ("MAT_SkinGolden", "#cb8f61", 0.52, 0.04), ("MAT_SkinLatin", "#bf8055", 0.52, 0.04),
    ("MAT_SkinBrown", "#9a6542", 0.52, 0.04), ("MAT_SkinDeep", "#7a4e33", 0.52, 0.04),
    ("MAT_SkinEbony", "#583826", 0.52, 0.04),
    ("MAT_HairBlack", "#18120f", 0.32, 0.1), ("MAT_HairBrown", "#4b2d19", 0.34, 0.1),
    ("MAT_HairAuburn", "#7c3418", 0.34, 0.1), ("MAT_HairCopper", "#b84f22", 0.34, 0.1),
    ("MAT_HairBlonde", "#e2bb62", 0.36, 0.1), ("MAT_HairPlatinum", "#efe2c0", 0.36, 0.1),
    ("MAT_HairPink", "#ff6fa5", 0.36, 0.1),
    ("MAT_SwimCoral", "#ff6f61", 0.42, 0.3), ("MAT_SwimTeal", "#10b3ae", 0.42, 0.3),
    ("MAT_SwimEmerald", "#0e9a70", 0.42, 0.3), ("MAT_SwimNavy", "#1f3272", 0.42, 0.3),
    ("MAT_SwimRose", "#e2467e", 0.42, 0.3), ("MAT_SwimYellow", "#ffc43d", 0.42, 0.3),
    ("MAT_SwimLilac", "#9b6cf0", 0.42, 0.3), ("MAT_SwimRed", "#d8343f", 0.42, 0.3),
    ("MAT_SwimWhite", "#f5f0e6", 0.42, 0.3), ("MAT_SwimBlack", "#17181f", 0.38, 0.3),
    ("MAT_SwimMint", "#7fe3c4", 0.42, 0.3), ("MAT_SwimOrange", "#ff8a3d", 0.42, 0.3),
    ("MAT_LipRose", "#d84a63", 0.3, 0.2), ("MAT_LipNude", "#c26a62", 0.3, 0.2),
    ("MAT_LipRed", "#d1303f", 0.3, 0.2), ("MAT_LipBerry", "#a8375a", 0.3, 0.2),
]:
    register_material(_n, _c, 0.0, _r, coat=_co)
register_material("MAT_EyeDark", "#241814", 0.0, 0.18, coat=0.4)
register_material("MAT_EyeWhite", "#efe9e0", 0.0, 0.20, coat=0.5)
register_material("MAT_EyeIris", "#5a3a1e", 0.0, 0.16, coat=0.6)
register_material("MAT_LensBlack", "#0c0d11", 0.5, 0.06, coat=0.5)
register_material("MAT_GemPink", "#ff5fb0", 0.1, 0.05, coat=0.6)
register_material("MAT_GemAqua", "#39e0e8", 0.1, 0.05, coat=0.6)

ROSTER = [
    dict(key="aria", height=1.72, skin="MAT_SkinPorcelain", hair="MAT_HairPlatinum", hair_style="wavy",
         suit="MAT_SwimCoral", trim="MAT_SwimWhite", suit_style="halter", lip="MAT_LipRose",
         flower=("MAT_PetalWhite", "MAT_PetalYellow", 0.95, 0.35, -0.45), flower_at=(0.088, -0.048, 0.158),
         necklace="MAT_GemAqua", sarong="MAT_CanvasStripe", bangles=True, hoops=False),
    dict(key="luna", height=1.68, skin="MAT_SkinLightTan", hair="MAT_HairBlack", hair_style="long",
         suit="MAT_SwimTeal", trim="MAT_Gold", suit_style="halter", lip="MAT_LipRed",
         sunglasses="MAT_Gold", hoops=True, belly=True, necklace=None, sarong=None),
    dict(key="zara", height=1.74, skin="MAT_SkinGolden", hair="MAT_HairAuburn", hair_style="curls",
         suit="MAT_SwimEmerald", trim="MAT_Gold", suit_style="bandeau", lip="MAT_LipNude",
         hoops=True, necklace="MAT_Gold", armband=True, anklet=True, sarong="MAT_SwimOrange", short_sarong=True),
    dict(key="sienna", height=1.70, skin="MAT_SkinTan", hair="MAT_HairBrown", hair_style="ponytail",
         suit="MAT_SwimNavy", trim="MAT_SwimWhite", suit_style="halter", lip="MAT_LipRose",
         sunglasses="MAT_SwimWhite", bangles=True, anklet=True, necklace=None, sarong=None),
    dict(key="mei", height=1.64, skin="MAT_SkinFair", hair="MAT_HairBlack", hair_style="bob",
         suit="MAT_SwimRose", trim="MAT_Gold", suit_style="bikini", lip="MAT_LipBerry",
         flower=("MAT_PetalPink", "MAT_PetalYellow", 0.0, 1.0, 0.0), flower_at=(-0.082, -0.052, 0.160),
         necklace="MAT_GemPink", hoops=True, sarong=None),
    dict(key="bella", height=1.76, skin="MAT_SkinDeep", hair="MAT_HairBlack", hair_style="bun",
         suit="MAT_SwimYellow", trim="MAT_Gold", suit_style="bandeau", lip="MAT_LipRed",
         hoops=True, necklace="MAT_Gold", bangles=True, belly=True, sarong=None),
    dict(key="amara", height=1.73, skin="MAT_SkinEbony", hair="MAT_HairBlack", hair_style="curls",
         suit="MAT_SwimLilac", trim="MAT_SwimWhite", suit_style="halter", lip="MAT_LipBerry",
         hoops=True, necklace="MAT_GemPink", belly=True, anklet=True, sarong=None),
    dict(key="elsa", height=1.67, skin="MAT_SkinPorcelain", hair="MAT_HairCopper", hair_style="long",
         suit="MAT_SwimWhite", trim="MAT_Gold", suit_style="bandeau", lip="MAT_LipRed",
         hat=("MAT_Rattan", "MAT_SwimCoral"), necklace="MAT_Gold", bangles=True, sarong="MAT_SwimTeal",
         short_sarong=True, sunglasses=None),
]

_uid = [0]


def _n(p):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def at_origin(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def T(z):
    return z - HIP_Z


TORSO_RINGS = [
    (0.836, 0.076, 0.052, 0.0, 0.006),
    (0.860, 0.132, 0.088, 0.0, 0.008),
    (0.895, 0.157, 0.105, 0.0, 0.011),
    (0.935, 0.155, 0.103, 0.0, 0.008),
    (0.980, 0.140, 0.095, 0.0, 0.004),
    (1.030, 0.120, 0.083, 0.0, 0.000),
    (1.070, 0.114, 0.080, 0.0, 0.000),
    (1.120, 0.121, 0.088, 0.0, -0.002),
    (1.180, 0.133, 0.099, 0.0, -0.004),
    (1.240, 0.146, 0.108, 0.0, -0.004),
    (1.300, 0.150, 0.102, 0.0, -0.002),
    (1.350, 0.150, 0.094, 0.0, 0.002),
    (1.395, 0.148, 0.083, 0.0, 0.004),
    (1.424, 0.128, 0.072, 0.0, 0.006),
    (1.444, 0.090, 0.060, 0.0, 0.005),
    (1.462, 0.056, 0.052, 0.0, 0.004),
    (1.506, 0.046, 0.048, 0.0, 0.002),
]

# teardrop swim cup: (z, rx, ry, |dx|, dy)
CUP_RINGS = [
    (1.194, 0.026, 0.018, 0.062, -0.092),
    (1.208, 0.044, 0.030, 0.061, -0.100),
    (1.232, 0.057, 0.039, 0.059, -0.105),
    (1.260, 0.062, 0.042, 0.057, -0.107),
    (1.286, 0.059, 0.037, 0.056, -0.102),
    (1.306, 0.048, 0.027, 0.055, -0.092),
    (1.318, 0.030, 0.016, 0.055, -0.084),
]

BOTTOM_CLASSIC = [
    (0.826, 0.066, 0.048, 0.0, 0.006), (0.846, 0.128, 0.088, 0.0, 0.008),
    (0.876, 0.163, 0.108, 0.0, 0.011), (0.915, 0.173, 0.118, 0.0, 0.011),
    (0.950, 0.168, 0.114, 0.0, 0.009), (0.985, 0.154, 0.106, 0.0, 0.005),
    (0.998, 0.143, 0.098, 0.0, 0.004), (1.004, 0.124, 0.082, 0.0, 0.003),
]
BOTTOM_HIGH = [
    (0.826, 0.066, 0.048, 0.0, 0.006), (0.846, 0.128, 0.088, 0.0, 0.008),
    (0.876, 0.163, 0.108, 0.0, 0.011), (0.915, 0.173, 0.118, 0.0, 0.011),
    (0.950, 0.168, 0.114, 0.0, 0.009), (0.985, 0.154, 0.106, 0.0, 0.005),
    (1.010, 0.142, 0.099, 0.0, 0.004), (1.032, 0.133, 0.094, 0.0, 0.002),
    (1.054, 0.130, 0.093, 0.0, 0.000), (1.062, 0.110, 0.076, 0.0, 0.000),
]


def _band(vals, mat, cap=False):
    return C.loft(_n("band"), [(T(z), rx, ry, dx, dy) for z, rx, ry, dx, dy in vals], mat, segments=28, cap=cap)


def build_body(cfg):
    skin, suit, trim = cfg["skin"], cfg["suit"], cfg["trim"]
    style = cfg["suit_style"]
    p = []
    p.append(C.loft(_n("torso"), [(T(z), rx, ry, dx, dy) for z, rx, ry, dx, dy in TORSO_RINGS], skin, segments=28))
    for sx in (-1, 1):
        p.append(C.tube(_n("clav"), (sx * 0.022, -0.0715, T(1.411)), (sx * 0.094, -0.028, T(1.427)), 0.0046, skin, verts=10, r2=0.0032))
        p.append(C.sphere(_n("trap"), 0.048, (sx * 0.092, 0.006, T(1.432)), skin, scale=(1.16, 0.72, 0.50), seg=16, rings=10))

    # ---------- swimwear top ----------
    if style == "bandeau":
        p.append(_band([(1.196, 0.138, 0.098, 0, -0.002), (1.212, 0.152, 0.128, 0, -0.015),
                        (1.250, 0.157, 0.133, 0, -0.016), (1.296, 0.152, 0.120, 0, -0.010),
                        (1.320, 0.143, 0.102, 0, -0.002)], suit))
        p.append(_band([(1.190, 0.139, 0.101, 0, -0.003), (1.199, 0.152, 0.129, 0, -0.015), (1.207, 0.152, 0.129, 0, -0.015)], trim))
        p.append(_band([(1.312, 0.148, 0.110, 0, -0.006), (1.323, 0.145, 0.104, 0, -0.003), (1.329, 0.141, 0.100, 0, -0.002)], trim))
        p.append(C.sphere(_n("twist"), 0.026, (0, -0.150, T(1.260)), trim, scale=(1.15, 0.45, 0.72), seg=14, rings=8))
    else:
        for sx in (-1, 1):
            p.append(C.loft(_n("cup"), [(T(z), rx, ry, sx * cx, cy) for z, rx, ry, cx, cy in CUP_RINGS], suit, segments=22))
        p.append(_band([(1.180, 0.135, 0.101, 0, -0.004), (1.194, 0.140, 0.110, 0, -0.006),
                        (1.220, 0.142, 0.111, 0, -0.006), (1.228, 0.135, 0.100, 0, -0.003)], trim))
        if style == "halter":
            for sx in (-1, 1):
                p.append(C.tube(_n("hstrap"), (sx * 0.048, -0.126, T(1.304)), (sx * 0.022, -0.052, T(1.452)), 0.0062, trim, verts=10))
                p.append(C.tube(_n("hstrap2"), (sx * 0.022, -0.052, T(1.452)), (sx * 0.020, 0.050, T(1.470)), 0.0062, trim, verts=10))
                p.append(C.sphere(_n("ring"), 0.013, (sx * 0.050, -0.124, T(1.303)), "MAT_Gold" if trim == "MAT_Gold" else trim, scale=(0.8, 0.5, 0.8), seg=12, rings=8))
            p.append(C.torus(_n("neckband"), 0.044, 0.0062, (0, 0.004, T(1.466)), trim, rot=(0.16, 0, 0), seg_major=22, seg_minor=8))
        else:  # bikini triangle-ish
            for sx in (-1, 1):
                p.append(C.tube(_n("bstrap"), (sx * 0.050, -0.122, T(1.306)), (sx * 0.062, -0.040, T(1.440)), 0.0058, trim, verts=10))
                p.append(C.tube(_n("bstrap2"), (sx * 0.062, -0.040, T(1.440)), (sx * 0.050, 0.062, T(1.418)), 0.0058, trim, verts=10))
            p.append(C.torus(_n("underbust"), 0.044, 0.0060, (0, 0.004, T(1.452)), trim, rot=(0.2, 0, 0), seg_major=22, seg_minor=8))

    # ---------- swimwear bottom ----------
    if style == "bandeau":
        p.append(C.loft(_n("bottom"), [(T(z), rx, ry, dx, dy) for z, rx, ry, dx, dy in BOTTOM_HIGH], suit, segments=28))
        p.append(_band([(1.034, 0.137, 0.097, 0, 0.001), (1.052, 0.137, 0.097, 0, 0.001), (1.062, 0.131, 0.092, 0, 0.0), (1.066, 0.112, 0.078, 0, 0.0)], trim))
    else:
        p.append(C.loft(_n("bottom"), [(T(z), rx, ry, dx, dy) for z, rx, ry, dx, dy in BOTTOM_CLASSIC], suit, segments=28))
        for sx in (-1, 1):
            if style == "bikini":
                p.append(C.torus(_n("sideRing"), 0.024, 0.0045, (sx * 0.162, 0.004, T(0.990)), "MAT_Gold", rot=(0, math.pi / 2, 0), seg_major=18, seg_minor=6))
                p.append(C.torus(_n("sideRing2"), 0.024, 0.0045, (sx * 0.150, 0.004, T(0.990)), "MAT_Gold", rot=(0, math.pi / 2, 0), seg_major=18, seg_minor=6))
            else:
                p.append(C.sphere(_n("bow"), 0.017, (sx * 0.166, 0.006, T(0.992)), trim, scale=(0.55, 1.15, 0.9), seg=12, rings=8))
                p.append(C.box(_n("tail1"), (0.006, 0.016, 0.052), (sx * 0.170, 0.010, T(0.958)), trim, bevel=0.002, rot=(0.15, 0, sx * 0.28)))
                p.append(C.box(_n("tail2"), (0.006, 0.014, 0.044), (sx * 0.171, -0.004, T(0.962)), trim, bevel=0.002, rot=(-0.20, 0, sx * 0.20)))

    # ---------- sarong ----------
    smat = cfg.get("sarong")
    if smat:
        if cfg.get("sarong_long"):
            rings = [(0.50, 0.206, 0.190, 0.012, 0.0), (0.62, 0.196, 0.174, 0.010, 0.0), (0.76, 0.186, 0.156, 0.008, 0.002),
                     (0.88, 0.178, 0.138, 0.006, 0.004), (0.97, 0.172, 0.122, 0.004, 0.006), (1.052, 0.130, 0.094, 0.0, 0.0),
                     (1.058, 0.112, 0.078, 0.0, 0.0)]
            hem = [(0.50, 0.210, 0.194, 0.012, 0.0), (0.535, 0.207, 0.190, 0.012, 0.0)]
        else:
            rings = [(0.63, 0.204, 0.186, 0.012, 0.0), (0.72, 0.192, 0.170, 0.008, 0.0), (0.84, 0.178, 0.146, 0.006, 0.004),
                     (0.96, 0.172, 0.122, 0.004, 0.006), (1.052, 0.130, 0.094, 0.0, 0.0),
                     (1.058, 0.112, 0.078, 0.0, 0.0)]
            hem = [(0.63, 0.209, 0.191, 0.012, 0.0), (0.665, 0.206, 0.187, 0.012, 0.0)]
        p.append(C.loft(_n("sarong"), [(T(z), rx, ry, dx, dy) for z, rx, ry, dx, dy in rings], smat, segments=28, cap=False))
        p.append(_band(hem, trim))
        p.append(C.sphere(_n("knot"), 0.024, (0.150, 0.012, T(1.030)), smat, scale=(0.8, 1.2, 0.7), seg=12, rings=8))
        p.append(C.box(_n("sash"), (0.010, 0.020, 0.10), (0.160, 0.010, T(0.975)), smat, bevel=0.004, rot=(0.05, 0, 0.12)))

    # ---------- jewelry ----------
    if cfg.get("necklace"):
        p.append(C.torus(_n("chain"), 0.060, 0.0032, (0, 0.004, T(1.462)), "MAT_Gold", rot=(0.30, 0, 0), seg_major=26, seg_minor=6))
        p.append(C.cyl(_n("bail"), 0.003, 0.012, (0, -0.070, T(1.438)), "MAT_Gold", verts=8))
        p.append(C.sphere(_n("pend"), 0.0115, (0, -0.071, T(1.422)), cfg["necklace"], scale=(1.0, 0.55, 1.25), seg=14, rings=10))
    if cfg.get("belly"):
        if style == "bandeau":
            p.append(_band([(1.072, 0.124, 0.089, 0, 0), (1.084, 0.124, 0.089, 0, 0)], "MAT_Gold"))
            p.append(C.sphere(_n("charm"), 0.010, (0, -0.095, T(1.066)), "MAT_Gold", scale=(1, 0.6, 1.2), seg=12, rings=8))
        else:
            p.append(_band([(1.034, 0.127, 0.090, 0, 0), (1.046, 0.127, 0.090, 0, 0)], "MAT_Gold"))
            p.append(C.sphere(_n("charm"), 0.010, (0, -0.096, T(1.028)), "MAT_Gold", scale=(1, 0.6, 1.2), seg=12, rings=8))
    return p


# head local frame: origin = neck top (world z 1.50), front = -Y, z up
HEAD_RINGS = [
    (0.002, 0.022, 0.026, 0.0, -0.022),
    (0.012, 0.038, 0.044, 0.0, -0.020),
    (0.028, 0.052, 0.062, 0.0, -0.015),
    (0.048, 0.066, 0.077, 0.0, -0.011),
    (0.070, 0.078, 0.088, 0.0, -0.006),
    (0.094, 0.085, 0.096, 0.0, -0.003),
    (0.120, 0.088, 0.100, 0.0, -0.001),
    (0.146, 0.089, 0.099, 0.0, 0.002),
    (0.170, 0.080, 0.090, 0.0, 0.005),
    (0.190, 0.056, 0.064, 0.0, 0.009),
    (0.202, 0.026, 0.030, 0.0, 0.011),
]
NECK_RINGS = [
    (-0.070, 0.050, 0.050, 0.0, 0.016),
    (-0.030, 0.041, 0.043, 0.0, 0.010),
    (0.010, 0.037, 0.040, 0.0, 0.004),
    (0.040, 0.038, 0.044, 0.0, -0.002),
]
NOSE_RINGS = [
    (0.0610, 0.0076, 0.0088, 0.0, -0.1002),
    (0.0660, 0.0092, 0.0112, 0.0, -0.1008),
    (0.0740, 0.0080, 0.0104, 0.0, -0.0992),
    (0.0850, 0.0060, 0.0088, 0.0, -0.0960),
    (0.0960, 0.0052, 0.0078, 0.0, -0.0932),
    (0.1060, 0.0046, 0.0070, 0.0, -0.0912),
]
# single soft lip band: waist at the mouth line, fuller lower lip, gently lifted upper lip
LIP_RINGS = [
    (0.0235, 0.0070, 0.0026, 0.0, -0.0775),
    (0.0280, 0.0140, 0.0060, 0.0, -0.0802),
    (0.0320, 0.0170, 0.0064, 0.0, -0.0810),
    (0.0358, 0.0160, 0.0036, 0.0, -0.0798),
    (0.0395, 0.0176, 0.0050, 0.0, -0.0814),
    (0.0425, 0.0180, 0.0056, 0.0, -0.0818),
    (0.0455, 0.0135, 0.0040, 0.0, -0.0800),
    (0.0480, 0.0065, 0.0022, 0.0, -0.0788),
]


def _face_part(p, name, r, loc, mat, scale=(1, 1, 1), rot=(0, 0, 0), seg=14, rings=10):
    p.append(C.sphere(_n(name), r, loc, mat, scale=scale, rot=rot, seg=seg, rings=rings))


def build_head(cfg):
    skin, hair, lip = cfg["skin"], cfg["hair"], cfg["lip"]
    brow = hair if hair in ("MAT_HairBlack", "MAT_HairBrown", "MAT_HairAuburn", "MAT_HairCopper") else "MAT_HairBrown"
    p = []
    # --- sculpted head base (chin -> jaw -> cheeks -> brow -> crown) ---
    p.append(C.loft(_n("head"), [(z, rx, ry, dx, dy) for z, rx, ry, dx, dy in HEAD_RINGS], skin, segments=28))
    p.append(C.loft(_n("neck"), [(z, rx, ry, dx, dy) for z, rx, ry, dx, dy in NECK_RINGS], skin, segments=20))

    # --- ears ---
    for sx in (-1, 1):
        _face_part(p, "ear", 0.021, (sx * 0.089, 0.004, 0.078), skin, scale=(0.42, 0.75, 1.15), seg=14, rings=10)
        p.append(C.torus(_n("earrim"), 0.0155, 0.0042, (sx * 0.0965, 0.006, 0.081), skin, rot=(0, math.pi / 2, 0), seg_major=16, seg_minor=6))
        _face_part(p, "earlobe", 0.0085, (sx * 0.093, 0.000, 0.057), skin, scale=(0.6, 0.85, 0.95), seg=10, rings=8)
        _face_part(p, "earin", 0.0080, (sx * 0.0935, 0.008, 0.081), skin, scale=(0.45, 0.55, 0.85), seg=10, rings=8)

    # --- nose: bridge/tip loft + alar wings ---
    p.append(C.loft(_n("nose"), [(z, rx, ry, dx, dy) for z, rx, ry, dx, dy in NOSE_RINGS], skin, segments=14))
    for sx in (-1, 1):
        _face_part(p, "alar", 0.0052, (sx * 0.0088, -0.0988, 0.0635), skin, scale=(0.85, 0.95, 0.78), seg=10, rings=8)

    # --- lips: one smooth band lofted across the mouth ---
    p.append(C.loft(_n("lips"), [(z, rx, ry, dx, dy) for z, rx, ry, dx, dy in LIP_RINGS], lip, segments=22))

    # --- eyes: sclera + iris + pupil + glint, lids, lashes, brows ---
    for sx in (-1, 1):
        _face_part(p, "eyew", 0.0170, (sx * 0.0355, -0.0855, 0.0955), "MAT_EyeWhite", scale=(1.08, 0.62, 0.80), seg=18, rings=12)
        ix = sx * 0.0342
        _face_part(p, "iris", 0.0090, (ix, -0.0940, 0.0952), "MAT_EyeIris", scale=(1.0, 0.50, 1.0), seg=16, rings=10)
        _face_part(p, "pupil", 0.0046, (ix, -0.0968, 0.0954), "MAT_EyeDark", scale=(1.0, 0.50, 1.0), seg=12, rings=8)
        _face_part(p, "glint", 0.0020, (ix - 0.0028, -0.0985, 0.0985), "MAT_LEDWhite", seg=8, rings=6)
        _face_part(p, "lid", 0.0200, (sx * 0.0358, -0.0865, 0.1055), skin, scale=(1.10, 0.50, 0.36), seg=16, rings=10)
        _face_part(p, "lash1", 0.0058, (sx * 0.0290, -0.0968, 0.1012), "MAT_EyeDark", scale=(1.35, 0.55, 0.42), seg=10, rings=6)
        _face_part(p, "lash2", 0.0062, (sx * 0.0378, -0.0967, 0.1022), "MAT_EyeDark", scale=(1.35, 0.55, 0.42), seg=10, rings=6)
        _face_part(p, "lash3", 0.0052, (sx * 0.0480, -0.0918, 0.1036), "MAT_EyeDark", scale=(1.35, 0.50, 0.36), rot=(0, sx * -0.45, 0), seg=10, rings=6)
        # brow: two touching tapered tubes following the brow ridge (inner -> arch -> tail)
        b_in = (sx * 0.0130, -0.1002, 0.1155)
        b_pk = (sx * 0.0420, -0.0894, 0.1225)
        b_out = (sx * 0.0660, -0.0675, 0.1145)
        p.append(C.tube(_n("brow"), b_in, b_pk, 0.0030, brow, verts=10, r2=0.0034))
        p.append(C.tube(_n("brow2"), b_pk, b_out, 0.0034, brow, verts=10, r2=0.0014))
        _face_part(p, "browhead", 0.0032, b_in, brow, seg=10, rings=8)

    _add_hair(p, cfg)
    _add_face_extras(p, cfg)
    return p


def _add_hair(p, cfg):
    hair, style = cfg["hair"], cfg["hair_style"]
    p.append(C.sphere(_n("haircap"), 0.111, (0, 0.020, 0.104), hair, scale=(0.92, 1.0, 1.0), seg=28, rings=16))
    # dome hugging the skull top so the crown / upper forehead never shows bare skin
    p.append(C.loft(_n("topcap"), [(0.158, 0.090, 0.101, 0.0, 0.000), (0.170, 0.086, 0.096, 0.0, 0.004),
                                   (0.190, 0.063, 0.072, 0.0, 0.008), (0.204, 0.034, 0.038, 0.0, 0.010),
                                   (0.212, 0.005, 0.005, 0.0, 0.010)], hair, segments=24))

    if style in ("long", "wavy"):
        if style == "long":
            p.append(C.loft(_n("drape"), [(-0.44, 0.112, 0.026, 0.0, 0.094), (-0.34, 0.126, 0.034, 0.0, 0.092),
                                          (-0.22, 0.132, 0.042, 0.0, 0.086), (-0.08, 0.130, 0.054, 0.0, 0.072),
                                          (0.04, 0.118, 0.066, 0.0, 0.048), (0.13, 0.104, 0.080, 0.0, 0.022),
                                          (0.185, 0.080, 0.076, 0.0, 0.012)], hair, segments=24))
        else:
            p.append(C.loft(_n("drape"), [(-0.36, 0.120, 0.030, 0.0, 0.096), (-0.24, 0.142, 0.040, 0.0, 0.090),
                                          (-0.10, 0.146, 0.052, 0.0, 0.074), (0.03, 0.130, 0.066, 0.0, 0.050),
                                          (0.13, 0.108, 0.082, 0.0, 0.022), (0.185, 0.082, 0.076, 0.0, 0.012)], hair, segments=24))
            for sx in (-1, 1):
                for (dy, dz, dx) in [(0.060, 0.100, 0.090), (0.095, 0.020, 0.116), (0.105, -0.070, 0.126),
                                     (0.090, -0.160, 0.124), (0.080, -0.250, 0.116), (0.088, -0.330, 0.098)]:
                    _face_part(p, "wave", 0.046, (sx * dx, dy, dz), hair, scale=(0.9, 0.85, 1.15), seg=14, rings=10)
            for (x, z) in [(-0.070, -0.365), (0.0, -0.380), (0.070, -0.365)]:
                _face_part(p, "curl", 0.048, (x, 0.104, z), hair, scale=(1.0, 0.72, 1.0), seg=14, rings=10)
        for sx in (-1, 1):
            p.append(C.loft(_n("hlayer"), [(-0.405, 0.040, 0.020, sx * 0.094, 0.050), (-0.35, 0.050, 0.026, sx * 0.090, 0.062),
                                           (-0.24, 0.058, 0.032, sx * 0.084, 0.068), (-0.10, 0.058, 0.042, sx * 0.082, 0.058),
                                           (0.03, 0.052, 0.052, sx * 0.074, 0.040), (0.13, 0.044, 0.058, sx * 0.062, 0.024),
                                           (0.185, 0.034, 0.050, sx * 0.046, 0.014)], hair, segments=16))
            p.append(C.loft(_n("lock"), [(-0.20, 0.010, 0.016, sx * 0.104, -0.098), (-0.10, 0.011, 0.018, sx * 0.102, -0.094),
                                         (0.02, 0.012, 0.020, sx * 0.098, -0.070), (0.11, 0.012, 0.022, sx * 0.090, -0.030),
                                         (0.165, 0.011, 0.019, sx * 0.078, -0.008)], hair, segments=14))
        for sx in (-1, 1):
            _face_part(p, "fringe", 0.030, (sx * 0.030, -0.046, 0.180), hair, scale=(1.30, 0.58, 0.40), rot=(0.42, 0, sx * 0.18), seg=16, rings=10)
        if style == "wavy":
            for (x, y, z, r, sc, ry, rz) in [(0.006, -0.058, 0.184, 0.028, (1.30, 0.62, 0.44), 0.35, -0.16),
                                             (0.046, -0.046, 0.170, 0.028, (1.15, 0.72, 0.50), 0.35, 0.38),
                                             (0.078, -0.026, 0.150, 0.026, (0.80, 0.80, 0.62), 0.20, 0.30)]:
                _face_part(p, "fringe", r, (x, y, z), hair, scale=sc, rot=(0, ry, rz), seg=16, rings=10)

    elif style == "ponytail":
        p.append(C.loft(_n("tail"), [(-0.30, 0.018, 0.020, 0.0, 0.128), (-0.22, 0.026, 0.026, 0.0, 0.136),
                                     (-0.12, 0.036, 0.038, 0.0, 0.140), (-0.02, 0.046, 0.046, 0.0, 0.140),
                                     (0.07, 0.050, 0.050, 0.0, 0.130), (0.14, 0.044, 0.046, 0.0, 0.110),
                                     (0.185, 0.032, 0.034, 0.0, 0.086)], hair, segments=20))
        for sx in (-1, 1):
            p.append(C.loft(_n("tail2"), [(-0.245, 0.014, 0.016, sx * 0.030, 0.146), (-0.15, 0.020, 0.022, sx * 0.036, 0.150),
                                          (-0.04, 0.026, 0.028, sx * 0.034, 0.148), (0.07, 0.028, 0.030, sx * 0.026, 0.138),
                                          (0.14, 0.026, 0.028, sx * 0.020, 0.118), (0.180, 0.020, 0.024, sx * 0.014, 0.092)], hair, segments=12))
        p.append(C.torus(_n("scrun"), 0.036, 0.011, (0, 0.106, 0.180), cfg["trim"], rot=(0.95, 0, 0), seg_major=18, seg_minor=8))
        for sx in (-1, 1):
            p.append(C.loft(_n("lock"), [(-0.11, 0.009, 0.013, sx * 0.098, -0.078), (-0.04, 0.010, 0.015, sx * 0.098, -0.070),
                                         (0.05, 0.011, 0.017, sx * 0.096, -0.052), (0.13, 0.011, 0.018, sx * 0.088, -0.024),
                                         (0.17, 0.010, 0.016, sx * 0.076, -0.006)], hair, segments=14))
            _face_part(p, "htop", 0.030, (sx * 0.031, 0.034, 0.204), hair, scale=(0.74, 1.75, 0.44), seg=14, rings=8)
            _face_part(p, "hside", 0.030, (sx * 0.062, 0.040, 0.184), hair, scale=(0.62, 1.70, 0.50), seg=14, rings=8)
            _face_part(p, "htemple", 0.030, (sx * 0.070, -0.022, 0.154), hair, scale=(0.72, 0.95, 0.74), seg=14, rings=8)
            _face_part(p, "hfront", 0.028, (sx * 0.030, -0.046, 0.180), hair, scale=(1.32, 0.54, 0.40), rot=(0.42, 0, sx * 0.15), seg=14, rings=10)

    elif style == "bob":
        p.append(C.loft(_n("bob"), [(-0.072, 0.080, 0.055, 0.0, 0.046), (-0.038, 0.092, 0.072, 0.0, 0.036),
                                    (0.02, 0.098, 0.088, 0.0, 0.028), (0.08, 0.101, 0.097, 0.0, 0.024),
                                    (0.14, 0.097, 0.098, 0.0, 0.020), (0.192, 0.080, 0.084, 0.0, 0.014)], hair, segments=24))
        for sx in (-1, 1):
            _face_part(p, "bobcurl", 0.028, (sx * 0.076, 0.014, -0.060), hair, scale=(0.70, 0.95, 0.78), seg=14, rings=10)
        for (x, y, z, r) in [(0.000, -0.0950, 0.1440, 0.027), (-0.023, -0.0930, 0.1455, 0.027), (0.023, -0.0930, 0.1455, 0.027),
                             (-0.044, -0.0855, 0.1400, 0.027), (0.044, -0.0855, 0.1400, 0.027),
                             (-0.064, -0.0680, 0.1260, 0.025), (0.064, -0.0680, 0.1260, 0.025)]:
            _face_part(p, "bang", r, (x, y, z), hair, scale=(1.0, 0.40, 1.0), seg=14, rings=10)

    elif style == "bun":
        p.append(C.sphere(_n("bun"), 0.058, (0, 0.048, 0.206), hair, scale=(1.05, 1.0, 0.95), seg=20, rings=14))
        p.append(C.torus(_n("bunw"), 0.048, 0.010, (0, 0.042, 0.188), hair, rot=(0.25, 0, 0), seg_major=20, seg_minor=8))
        p.append(C.tube(_n("pin"), (-0.060, 0.060, 0.222), (0.060, 0.048, 0.206), 0.0035, "MAT_Gold", verts=10))
        p.append(C.sphere(_n("pinb"), 0.008, (0.062, 0.047, 0.205), "MAT_Gold", seg=12, rings=8))
        for sx in (-1, 1):
            _face_part(p, "wisp", 0.020, (sx * 0.098, -0.020, 0.078), hair, scale=(0.42, 0.8, 1.9), seg=12, rings=8)
            _face_part(p, "htop", 0.030, (sx * 0.031, 0.034, 0.204), hair, scale=(0.74, 1.75, 0.44), seg=14, rings=8)
            _face_part(p, "hside", 0.030, (sx * 0.062, 0.040, 0.184), hair, scale=(0.62, 1.70, 0.50), seg=14, rings=8)
            _face_part(p, "htemple", 0.030, (sx * 0.070, -0.022, 0.154), hair, scale=(0.72, 0.95, 0.74), seg=14, rings=8)
            _face_part(p, "hfront", 0.028, (sx * 0.030, -0.046, 0.180), hair, scale=(1.32, 0.54, 0.40), rot=(0.42, 0, sx * 0.15), seg=14, rings=10)

    elif style == "curls":
        for sx in (-1, 1):
            for (dx, dy, dz, r) in [(0.088, 0.040, 0.150, 0.048), (0.112, 0.030, 0.095, 0.050), (0.120, 0.036, 0.040, 0.050),
                                    (0.118, 0.052, -0.015, 0.048), (0.104, 0.070, -0.070, 0.046), (0.086, 0.082, -0.125, 0.042)]:
                _face_part(p, "curl", r, (sx * dx, dy, dz), hair, scale=(0.96, 0.92, 1.08), seg=16, rings=12)
            for (dx, dy, dz, r) in [(0.048, -0.056, 0.170, 0.034), (0.076, -0.034, 0.156, 0.036),
                                    (0.094, -0.014, 0.118, 0.034), (0.096, 0.002, 0.070, 0.034),
                                    (0.090, 0.014, 0.022, 0.032)]:
                _face_part(p, "curl2", r, (sx * dx, dy, dz), hair, scale=(0.95, 0.90, 1.05), seg=14, rings=10)
        for (x, dy, dz, r) in [(0.0, 0.107, 0.165, 0.052), (-0.055, 0.101, 0.160, 0.050), (0.055, 0.101, 0.160, 0.050),
                               (0.0, 0.108, 0.105, 0.054), (-0.062, 0.104, 0.100, 0.052), (0.062, 0.104, 0.100, 0.052),
                               (0.0, 0.112, 0.045, 0.054), (-0.060, 0.108, 0.040, 0.052), (0.060, 0.108, 0.040, 0.052),
                               (0.0, 0.108, -0.018, 0.050), (-0.052, 0.100, -0.025, 0.048), (0.052, 0.100, -0.025, 0.048),
                               (0.0, 0.096, -0.075, 0.046), (-0.045, 0.090, -0.080, 0.044), (0.045, 0.090, -0.080, 0.044)]:
            _face_part(p, "curl", r, (x, dy, dz), hair, scale=(1.0, 0.90, 1.05), seg=16, rings=12)


def _add_face_extras(p, cfg):
    if cfg.get("sunglasses"):
        m = cfg["sunglasses"]
        for sx in (-1, 1):
            p.append(C.cyl(_n("lens"), 0.030, 0.006, (sx * 0.040, -0.104, 0.096), "MAT_LensBlack", verts=20, rot=(math.pi / 2, 0, 0)))
            p.append(C.torus(_n("rim"), 0.030, 0.0034, (sx * 0.040, -0.106, 0.096), m, rot=(math.pi / 2, 0, 0), seg_major=20, seg_minor=6))
            p.append(C.tube(_n("garm"), (sx * 0.070, -0.104, 0.103), (sx * 0.101, 0.006, 0.096), 0.0034, m, verts=8))
        p.append(C.box(_n("bridge"), (0.024, 0.005, 0.005), (0, -0.106, 0.102), m, bevel=0.001))
    if cfg.get("hat"):
        straw, ribbon = cfg["hat"]
        p.append(C.cyl(_n("brim"), 0.225, 0.012, (0, 0.006, 0.196), straw, verts=32, bevel=0.005))
        p.append(C.cyl(_n("crown"), 0.112, 0.075, (0, 0.006, 0.236), straw, verts=28, r2=0.098, bevel=0.008))
        p.append(C.torus(_n("ribbon"), 0.109, 0.011, (0, 0.006, 0.208), ribbon, seg_major=28, seg_minor=8))
        p.append(C.sphere(_n("hatbow"), 0.024, (0.086, -0.062, 0.209), ribbon, scale=(1.1, 0.6, 0.8), seg=12, rings=8))
    if cfg.get("flower"):
        pm, cm, rx, ry, rz = cfg["flower"]
        fx, fy, fz = cfg["flower_at"]
        fp = []
        for i in range(5):
            a = 2 * math.pi * i / 5
            fp.append(C.sphere(_n("pet"), 0.030, (0.032 * math.cos(a), 0.032 * math.sin(a), 0.008), pm, scale=(1.0, 0.62, 0.24), rot=(0, 0, a), seg=14, rings=8))
        fp.append(C.sphere(_n("fcore"), 0.016, (0, 0, 0.014), cm, scale=(1.0, 1.0, 0.7), seg=12, rings=8))
        fp.append(C.sphere(_n("bleaf"), 0.034, (0.010, -0.014, -0.004), "MAT_LeafGreen", scale=(1.2, 0.9, 0.3), seg=12, rings=8))
        fl = C.join(fp, _n("flower"))
        fl.location = (fx, fy, fz)
        fl.rotation_euler = (rx, ry, rz)
        p.append(fl)
    if cfg.get("hoops") and cfg.get("hair_style") not in ("bob", "curls"):
        for sx in (-1, 1):
            p.append(C.torus(_n("hoop"), 0.026, 0.0034, (sx * 0.098, 0.002, 0.030), "MAT_Gold", rot=(0, math.pi / 2, 0), seg_major=18, seg_minor=6))
            p.append(C.sphere(_n("stud"), 0.006, (sx * 0.096, -0.001, 0.058), "MAT_Gold", seg=10, rings=8))


TILT = 0.17
_S, _C = math.sin(TILT), math.cos(TILT)


def arm_pt(sx, t):
    return (sx * t * _S, 0.0, -t * _C)


def build_arm(cfg, sx):
    skin = cfg["skin"]
    p = []
    prof = [(-0.020, 0.034, 0.038), (0.020, 0.041, 0.045), (0.075, 0.040, 0.043),
            (0.150, 0.037, 0.040), (0.235, 0.032, 0.034), (0.268, 0.030, 0.032)]
    p.append(C.loft(_n("uarm"), [(-t * _C, rx, ry, sx * t * _S, 0.0) for t, rx, ry in prof], skin, segments=18))
    p.append(C.sphere(_n("delt"), 0.046, (sx * 0.006, 0.0, -0.004), skin, scale=(0.97, 0.98, 1.04), seg=20, rings=14))
    if cfg.get("armband") and sx == 1:
        p.append(C.torus(_n("armband"), 0.039, 0.0046, arm_pt(sx, 0.125), "MAT_Gold", rot=(0, -sx * TILT, 0), seg_major=20, seg_minor=6))
    return p


def _finger(name, sx, y0, z0, length, r0, r1, curl, splay, skin):
    segs = 5
    rings = []
    for i in range(segs, -1, -1):
        t = i / segs
        z = z0 - length * t
        rr = r0 + (r1 - r0) * t
        rings.append((z, rr * 0.92, rr, -sx * curl * (t ** 2), splay * t))
    return C.loft(name, rings, skin, segments=10)


def build_forearm(cfg, sx):
    skin, trim = cfg["skin"], cfg["trim"]
    p = []
    p.append(C.sphere(_n("elb"), 0.035, (0, 0.004, 0.002), skin, seg=16, rings=10))
    prof = [(0.010, 0.033, 0.035), (-0.055, 0.038, 0.041), (-0.135, 0.033, 0.035),
            (-0.210, 0.027, 0.028), (-0.246, 0.0225, 0.0235), (-0.262, 0.0205, 0.0230)]
    p.append(C.loft(_n("farm"), [(t, rx, ry, 0.0, 0.0) for t, rx, ry in prof], skin, segments=18))
    # palm
    p.append(C.loft(_n("palm"), [(-0.334, 0.0130, 0.0355, 0.0, -0.010), (-0.318, 0.0155, 0.0390, 0.0, -0.010),
                                 (-0.296, 0.0170, 0.0370, 0.0, -0.009), (-0.276, 0.0165, 0.0310, 0.0, -0.006),
                                 (-0.262, 0.0150, 0.0230, 0.0, -0.002)], skin, segments=16))
    p.append(C.sphere(_n("thenar"), 0.013, (-sx * 0.006, -0.026, -0.284), skin, scale=(0.72, 0.90, 1.10), seg=12, rings=8))
    # four fingers: index toward front (-Y), pinky toward back (+Y)
    for (y0, ln, r0, r1, curl, splay) in [(-0.0340, 0.070, 0.0084, 0.0062, 0.006, -0.006),
                                          (-0.0170, 0.078, 0.0088, 0.0064, 0.008, -0.002),
                                          (0.0005, 0.072, 0.0084, 0.0061, 0.009, 0.002),
                                          (0.0170, 0.056, 0.0076, 0.0056, 0.008, 0.006)]:
        p.append(_finger(_n("finger"), sx, y0, -0.318, ln, r0, r1, curl, splay, skin))
    # thumb
    p.append(C.loft(_n("thumb"), [(-0.322, 0.0058, 0.0060, -sx * 0.019, -0.050), (-0.310, 0.0086, 0.0090, -sx * 0.016, -0.047),
                                  (-0.296, 0.0104, 0.0108, -sx * 0.011, -0.040), (-0.282, 0.0116, 0.0122, -sx * 0.005, -0.030),
                                  (-0.268, 0.0118, 0.0126, 0.0, -0.019), (-0.258, 0.0092, 0.0100, sx * 0.002, -0.012)], skin, segments=12))
    if cfg.get("bangles"):
        for k, zz in enumerate((-0.212, -0.226, -0.240)):
            p.append(C.torus(_n("bangle"), 0.033, 0.0042, (0, 0, zz), "MAT_Gold" if k != 1 else trim, seg_major=18, seg_minor=6))
    if cfg.get("watch") and sx == -1:
        p.append(C.torus(_n("watch"), 0.035, 0.006, (0, 0, -0.222), trim, seg_major=18, seg_minor=6))
        p.append(C.cyl(_n("watchf"), 0.016, 0.008, (sx * -0.030, -0.010, -0.222), "MAT_Gold", verts=14, rot=(0, math.pi / 2, 0)))
    return p


def build_thigh(cfg, sx):
    skin = cfg["skin"]
    p = []
    p.append(C.sphere(_n("hipj"), 0.080, (0, 0.002, 0.0), skin, scale=(0.96, 1.02, 0.92), seg=18, rings=12))
    prof = [(0.010, 0.082, 0.089), (-0.070, 0.081, 0.089), (-0.180, 0.073, 0.081),
            (-0.300, 0.062, 0.068), (-0.400, 0.053, 0.057), (-0.450, 0.048, 0.052)]
    p.append(C.loft(_n("thigh"), [(t, rx, ry, 0.0, 0.0) for t, rx, ry in prof], skin, segments=20))
    return p


# foot loft: rings along forward axis (local +z -> world -Y after rot x = +90deg); heel back at y = +0.058
# (t forward, half width, half height, dx, z center)
FOOT_RINGS = [
    (0.000, 0.014, 0.014, 0.0, -0.426),
    (0.008, 0.028, 0.032, 0.0, -0.427),
    (0.030, 0.033, 0.036, 0.0, -0.424),
    (0.058, 0.031, 0.038, 0.0, -0.422),
    (0.088, 0.034, 0.033, 0.0, -0.428),
    (0.120, 0.039, 0.027, 0.0, -0.434),
    (0.152, 0.043, 0.023, 0.0, -0.438),
    (0.178, 0.044, 0.020, 0.0, -0.441),
    (0.196, 0.041, 0.017, 0.0, -0.443),
    (0.206, 0.028, 0.012, 0.0, -0.445),
]
_FOOT_ROT = (math.pi / 2, 0, 0)
_FOOT_LOC = (0, 0.058, 0)


def build_calf(cfg, sx):
    skin, suit, trim = cfg["skin"], cfg["suit"], cfg["trim"]
    p = []
    rings = [(0.022, 0.048, 0.051, 0.0, 0.0), (-0.020, 0.050, 0.055, 0.0, 0.002),
             (-0.100, 0.056, 0.063, 0.0, 0.007), (-0.190, 0.050, 0.056, 0.0, 0.005),
             (-0.280, 0.038, 0.041, 0.0, 0.001), (-0.340, 0.032, 0.035, 0.0, 0.0),
             (-0.372, 0.030, 0.033, 0.0, 0.0)]
    p.append(C.loft(_n("calf"), rings, skin, segments=20))
    p.append(C.sphere(_n("knee"), 0.045, (0, -0.014, -0.002), skin, scale=(0.95, 0.92, 1.02), seg=16, rings=10))
    p.append(C.sphere(_n("patella"), 0.022, (0, -0.047, -0.002), skin, scale=(1.0, 0.55, 1.15), seg=14, rings=8))
    # ankle column + malleoli
    p.append(C.loft(_n("ankle"), [(-0.425, 0.029, 0.036, 0.0, 0.012), (-0.405, 0.027, 0.033, 0.0, 0.009),
                                  (-0.384, 0.028, 0.033, 0.0, 0.006), (-0.352, 0.030, 0.033, 0.0, 0.001),
                                  (-0.330, 0.032, 0.034, 0.0, 0.0)], skin, segments=18))
    p.append(C.sphere(_n("malleo"), 0.0135, (sx * 0.029, 0.008, -0.398), skin, scale=(0.65, 0.90, 1.12), seg=10, rings=8))
    p.append(C.sphere(_n("mallei"), 0.0130, (-sx * 0.025, 0.004, -0.391), skin, scale=(0.65, 0.90, 1.15), seg=10, rings=8))
    # sculpted foot
    p.append(C.loft(_n("foot"), FOOT_RINGS, skin, segments=20, loc=_FOOT_LOC, rot=_FOOT_ROT))
    # five toes (big toe on medial side = -sx)
    for (dx, yy, zz, rr, sy) in [(-sx * 0.0250, -0.147, -0.4515, 0.0135, 1.45),
                                 (-sx * 0.0055, -0.149, -0.4530, 0.0108, 1.42),
                                 (sx * 0.0098, -0.146, -0.4540, 0.0100, 1.38),
                                 (sx * 0.0238, -0.143, -0.4540, 0.0092, 1.33),
                                 (sx * 0.0358, -0.137, -0.4530, 0.0082, 1.28)]:
        p.append(C.sphere(_n("toe"), rr, (dx, yy, zz), skin, scale=(0.95, sy, 0.85), seg=12, rings=8))
    # sandal: flat sole (bottom z = -0.470) + contoured straps + ankle band
    p.append(C.box(_n("sole"), (0.092, 0.224, 0.020), (0, -0.053, -0.460), suit, bevel=0.006, seg=2))
    p.append(C.loft(_n("strap1"), [(0.172, 0.0462, 0.0225, 0.0, -0.4400), (0.181, 0.0462, 0.0225, 0.0, -0.4410)], trim,
                    segments=20, loc=_FOOT_LOC, rot=_FOOT_ROT, cap=False))
    p.append(C.loft(_n("strap2"), [(0.100, 0.0392, 0.0335, 0.0, -0.4305), (0.110, 0.0392, 0.0335, 0.0, -0.4315)], trim,
                    segments=20, loc=_FOOT_LOC, rot=_FOOT_ROT, cap=False))
    p.append(C.torus(_n("ankleband"), 0.0315, 0.0048, (0, 0.005, -0.384), trim, seg_major=20, seg_minor=6))
    if cfg.get("anklet") and sx == 1:
        p.append(C.torus(_n("anklet"), 0.0315, 0.0028, (0, 0.0, -0.350), "MAT_Gold", seg_major=18, seg_minor=6))
    return p


def build_guest(cfg):
    body = at_origin(C.join(build_body(cfg), "Body"))
    head = at_origin(C.join(build_head(cfg), "Head"))
    armL, armR = at_origin(C.join(build_arm(cfg, 1), "ArmL")), at_origin(C.join(build_arm(cfg, -1), "ArmR"))
    foreL, foreR = at_origin(C.join(build_forearm(cfg, 1), "ForearmL")), at_origin(C.join(build_forearm(cfg, -1), "ForearmR"))
    thighL, thighR = at_origin(C.join(build_thigh(cfg, 1), "ThighL")), at_origin(C.join(build_thigh(cfg, -1), "ThighR"))
    calfL, calfR = at_origin(C.join(build_calf(cfg, 1), "CalfL")), at_origin(C.join(build_calf(cfg, -1), "CalfR"))
    root = C.empty("Root", (0, 0, 0))
    hips = C.empty("Hips", (0, 0, HIP_Z))
    C.parent_local(hips, root, (0, 0, HIP_Z))
    C.parent_local(body, hips, (0, 0, 0))
    C.parent_local(head, hips, HIPS_HEAD)
    C.parent_local(armL, hips, (SHO_X, 0, SHO_Z))
    C.parent_local(armR, hips, (-SHO_X, 0, SHO_Z))
    C.parent_local(foreL, armL, ELB)
    C.parent_local(foreR, armR, (-ELB[0], ELB[1], ELB[2]))
    C.parent_local(thighL, hips, HIPJ)
    C.parent_local(thighR, hips, (-HIPJ[0], HIPJ[1], HIPJ[2]))
    C.parent_local(calfL, thighL, (0, 0, -THIGH_LEN))
    C.parent_local(calfR, thighR, (0, 0, -THIGH_LEN))
    s = cfg["height"] / 1.70
    root.scale = (s, s, s)
    return root


def main():
    C.reset_scene()
    built = {}
    for cfg in ROSTER:
        root = build_guest(cfg)
        faces = sum(len(o.data.polygons) for o in root.children_recursive if o.type == 'MESH')
        print(f"GUEST {cfg['key']} h={cfg['height']} faces={faces}")
        C.label_asset("guest_" + cfg["key"], (0.44, 0.36, cfg["height"]), {"height": cfg["height"], "scale": round(cfg["height"] / 1.70, 4)})
        C.export_glb("guest_" + cfg["key"] + ".glb", [root])
        built[cfg["key"]] = root
    C.save_blend("guests")

    # ---------- lineup preview ----------
    register_material("MAT_StudioFloor2", "#d8d0c4", 0.0, 0.55)
    C.box("studio_floor", (16, 10, 0.02), (0, 0, -0.01), "MAT_StudioFloor2")
    C.box("studio_back", (16, 0.1, 6), (0, 3.2, 3.0), "MAT_PlasterWarm")
    xs = [-2.03, -1.45, -0.87, -0.29, 0.29, 0.87, 1.45, 2.03]
    for cfg, x in zip(ROSTER, xs):
        built[cfg["key"]].location = Vector((x, 0, 0))
    C.setup_cycles(samples=22, res=(1080, 620), transparent=False, bg_hex="#232a3d", bg_strength=0.6)
    C.add_area_light("key", (-2.6, -5.2, 4.4), (0, 0, 1.05), energy=620, size=4.5, color=(1.0, 0.95, 0.88))
    C.add_area_light("fill", (3.4, -4.2, 2.6), (0, 0, 1.0), energy=260, size=4.0, color=(0.85, 0.9, 1.0))
    C.add_area_light("rim", (0.6, 2.6, 4.0), (0, 0, 1.2), energy=360, size=3.0, color=(1.0, 0.88, 0.74))
    cam = C.add_camera("cam", (0, -6.15, 1.62), (0, 0.05, 1.00), lens=46)
    C.render_to(os.path.join(C.RENDERS, "prev_guests_1.png"))
    cam.location = Vector((-2.03 + 0.95, -2.55, 1.46))
    cam.data.lens = 50
    C.look_at(cam, (-2.03 + 0.04, 0, 1.16))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_2.png"))
    cam.location = Vector((0.87 - 0.95, -2.55, 1.46))
    C.look_at(cam, (0.87 + 0.02, 0, 1.16))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_3.png"))
    # face close-ups: aria (wavy), mei (bob), sienna (ponytail), bella (bun)
    cam.data.lens = 80
    cam.location = Vector((-2.03, -1.20, 1.50))
    C.look_at(cam, (-2.03, 0, 1.53))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_4.png"))
    cam.location = Vector((0.29, -1.20, 1.44))
    C.look_at(cam, (0.29, 0, 1.48))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_5.png"))
    cam.location = Vector((-0.29, -1.20, 1.50))
    C.look_at(cam, (-0.29, 0, 1.53))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_6.png"))
    cam.data.lens = 62
    cam.location = Vector((0.87, -0.98, 0.24))
    C.look_at(cam, (0.87, 0, 0.13))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_7.png"))
    cam.location = Vector((2.32, -0.56, 0.86))
    C.look_at(cam, (1.88, 0, 0.78))
    C.render_to(os.path.join(C.RENDERS, "prev_guests_8.png"))


main()
