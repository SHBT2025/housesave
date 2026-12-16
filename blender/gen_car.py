"""Hero asset: 1:24 scale RC off-road truck (car.glb) with node hierarchy for runtime animation.

Hierarchy (Blender, front = -Y, ground = z0):
  CarRoot (empty) -> Body (empty, pivot z=0.060) -> CarBody (mesh)
                  -> Wheel_FL / Wheel_FR / Wheel_RL / Wheel_RR (mesh, origin at wheel centre, spin axis = X)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import common as C
from palette import M, register_material

register_material("MAT_SuspArm", "#3c404b", 0.75, 0.38)
register_material("MAT_CarSeat", "#b83a28", 0.0, 0.62)
register_material("MAT_Flag", "#ffd447", 0.0, 0.72)

PIV_Z = 0.060
OZ = -PIV_Z
WHEEL_Z = 0.0325
WX, WYF, WYR = 0.063, -0.070, 0.068
ROTX = (0, math.pi / 2, 0)

_uid = [0]


def _n(prefix):
    _uid[0] += 1
    return f"{prefix}_{_uid[0]}"


def bx(size, loc, mat, bevel=0.0, seg=2, rot=(0, 0, 0)):
    return C.box(_n("b"), size, (loc[0], loc[1], loc[2] + OZ), mat, bevel=bevel, seg=seg, rot=rot)


def cy(r, h, loc, mat, verts=20, rot=(0, 0, 0), r2=None, bevel=0.0, seg=2):
    return C.cyl(_n("c"), r, h, (loc[0], loc[1], loc[2] + OZ), mat, verts=verts, rot=rot, r2=r2, bevel=bevel, seg=seg)


def sp(r, loc, mat, scale=(1, 1, 1), rot=(0, 0, 0)):
    return C.sphere(_n("s"), r, (loc[0], loc[1], loc[2] + OZ), mat, scale=scale, rot=rot, seg=16, rings=10)


def tb(p1, p2, r, mat, verts=12, r2=None):
    return C.tube(_n("t"), (p1[0], p1[1], p1[2] + OZ), (p2[0], p2[1], p2[2] + OZ), r, mat, verts=verts, r2=r2)


def tr(R, r, loc, mat, rot=(0, 0, 0), sm=18, sn=8):
    return C.torus(_n("r"), R, r, (loc[0], loc[1], loc[2] + OZ), mat, rot=rot, seg_major=sm, seg_minor=sn)


def tx(body, size, loc, rot, mat, extrude=0.0006, ax='CENTER'):
    return C.text_mesh(_n("x"), body, size, extrude, (loc[0], loc[1], loc[2] + OZ), rot, mat, align_x=ax)


def bake_origin(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def mesh_from(name, verts, faces, mat, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    me.materials.append(M(mat))
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    return obj


def fender(cy_c, mat="MAT_CarPaint", cx_sign=1, r_in=0.0395, r_out=0.0505, width=0.035, a0=0.05, a1=math.pi - 0.05):
    w2, b = width / 2, 0.004
    cross = [(r_in + b, -w2), (r_out - b, -w2), (r_out, -w2 + b), (r_out, w2 - b),
             (r_out - b, w2), (r_in + b, w2), (r_in, w2 - b), (r_in, -w2 + b)]
    steps = 9
    verts, faces = [], []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ca, sa = math.cos(a), math.sin(a)
        for rad, px in cross:
            verts.append((px, -rad * ca, WHEEL_Z + rad * sa))
    m = len(cross)
    for i in range(steps):
        for j in range(m):
            nj = (j + 1) % m
            faces.append((i * m + j, i * m + nj, (i + 1) * m + nj, (i + 1) * m + j))
    faces.append(tuple(range(m)))
    faces.append(tuple(reversed(range(steps * m, (steps + 1) * m))))
    return mesh_from(_n("fender"), verts, faces, mat, loc=(cx_sign * WX, cy_c, 0.0))


def spring(p1, p2, coils=6, R=0.0062, r=0.0015, mat="MAT_Spring"):
    a, b = Vector(p1), Vector(p2)
    d = b - a
    q = d.to_track_quat('Z', 'Y').to_euler()
    out = []
    for i in range(coils):
        t = (i + 0.5) / coils
        p = a.lerp(b, t)
        out.append(C.torus(_n("coil"), R, r, (p.x, p.y, p.z + OZ), mat, rot=q, seg_major=14, seg_minor=6))
    return out


def build_wheel(tag):
    """Wheel centred at local origin, axle along X."""
    p = []
    p.append(C.cyl(tag + "_tire", 0.0258, 0.028, (0, 0, 0), "MAT_Rubber", verts=28, rot=ROTX, bevel=0.0046, seg=2))
    for sx in (-0.0130, 0.0130):
        p.append(C.torus(tag + "_sh", 0.0226, 0.0036, (sx, 0, 0), "MAT_Rubber", rot=ROTX, seg_major=24, seg_minor=8))
    n = 13
    for row, ox in enumerate((-0.0073, 0.0073)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * row) / n
            p.append(C.box(tag + "_lug", (0.0140, 0.0090, 0.0074),
                           (ox, -0.0296 * math.sin(a), 0.0296 * math.cos(a)), "MAT_Rubber",
                           bevel=0.0013, seg=1, rot=(a, 0, 0)))
    # rim
    p.append(C.cyl(tag + "_barrel", 0.0180, 0.0270, (0, 0, 0), "MAT_BlackGloss", verts=24, rot=ROTX))
    p.append(C.cyl(tag + "_disc", 0.0162, 0.0296, (0, 0, 0), "MAT_RimGold", verts=24, rot=ROTX, bevel=0.0012, seg=2))
    for i in range(6):
        a = 2 * math.pi * i / 6
        # dark window pockets + raised gold spokes between them
        p.append(C.box(tag + "_win", (0.0306, 0.0074, 0.0082),
                       (0, -0.0102 * math.sin(a), 0.0102 * math.cos(a)), "MAT_BlackGloss",
                       bevel=0.0008, seg=1, rot=(a, 0, 0)))
        b = a + math.pi / 6
        p.append(C.box(tag + "_spk", (0.0314, 0.0052, 0.0104),
                       (0, -0.0098 * math.sin(b), 0.0098 * math.cos(b)), "MAT_GoldBrushed",
                       bevel=0.0008, seg=1, rot=(b, 0, 0)))
    for sx in (-0.0152, 0.0152):
        p.append(C.torus(tag + "_lock", 0.0159, 0.0017, (sx, 0, 0), "MAT_RimGold", rot=ROTX, seg_major=24, seg_minor=6))
    for sx in (-0.0159, 0.0159):
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            p.append(C.cyl(tag + "_bolt", 0.0011, 0.0030, (sx, -0.0143 * math.sin(a), 0.0143 * math.cos(a)),
                           "MAT_Chrome", verts=8, rot=ROTX))
    p.append(C.cyl(tag + "_cap", 0.0054, 0.0332, (0, 0, 0), "MAT_Chrome", verts=16, rot=ROTX, bevel=0.0012, seg=2))
    w = C.join(p, tag)
    return bake_origin(w)


def build_body():
    p = []
    # ---------- chassis / running gear ----------
    p.append(bx((0.064, 0.196, 0.005), (0, 0.0, 0.031), "MAT_Silver", bevel=0.0015))
    p.append(bx((0.076, 0.176, 0.020), (0, 0.0, 0.044), "MAT_BlackMetal", bevel=0.004))
    for sx in (-1, 1):
        p.append(bx((0.006, 0.186, 0.008), (sx * 0.033, 0.0, 0.040), "MAT_Carbon", bevel=0.0015))
    for wy in (WYF, WYR):
        p.append(cy(0.0056, 0.120, (0, wy, WHEEL_Z), "MAT_SuspArm", verts=14, rot=ROTX, bevel=0.0012))
        p.append(sp(0.0125, (0, wy, WHEEL_Z), "MAT_SuspArm", scale=(1.2, 0.95, 0.95)))
        p.append(cy(0.0092, 0.007, (0, wy, WHEEL_Z), "MAT_Chrome", verts=16, rot=ROTX, bevel=0.0015))
        for k in range(5):
            a = 2 * math.pi * k / 5
            p.append(cy(0.0015, 0.031, (0, wy + 0.0098 * math.cos(a), WHEEL_Z + 0.0098 * math.sin(a)), "MAT_Chrome", verts=8, rot=ROTX))
        for sx in (-1, 1):
            # lower link + drive shaft
            p.append(tb((sx * 0.032, wy * 0.45, 0.040), (sx * 0.043, wy, WHEEL_Z + 0.001), 0.0027, "MAT_SuspArm"))
            p.append(tb((sx * 0.034, wy * 0.50, 0.041), (sx * 0.043, wy, WHEEL_Z + 0.006), 0.0022, "MAT_Chrome"))
            # coil-over shock
            base = (sx * 0.0425, wy, WHEEL_Z + 0.002)
            top = (sx * 0.0412, wy * 0.90, 0.062)
            p.append(tb(base, top, 0.0026, "MAT_Chrome"))
            a, b = Vector(base), Vector(top)
            p.extend(spring(a.lerp(b, 0.10), a.lerp(b, 0.90)))
    p.append(tb((0, -0.008, 0.038), (0, WYF, WHEEL_Z + 0.004), 0.0032, "MAT_Chrome"))
    p.append(tb((0, 0.010, 0.038), (0, WYR, WHEEL_Z + 0.004), 0.0032, "MAT_Chrome"))

    # ---------- painted body shell ----------
    p.append(bx((0.094, 0.190, 0.036), (0, 0.002, 0.070), "MAT_CarPaint", bevel=0.011, seg=3))
    p.append(bx((0.086, 0.062, 0.016), (0, -0.062, 0.082), "MAT_CarPaint", bevel=0.007, seg=3))
    p.append(bx((0.092, 0.104, 0.020), (0, 0.022, 0.092), "MAT_CarPaint", bevel=0.006, seg=3))
    p.append(bx((0.094, 0.090, 0.011), (0, 0.025, 0.128), "MAT_CarPaint", bevel=0.005, seg=3))
    # fender flares + dark liners
    for wy in (WYF, WYR):
        for sx in (-1, 1):
            p.append(fender(wy, "MAT_CarPaint", sx))
            p.append(fender(wy, "MAT_Carbon", sx, r_in=0.0335, r_out=0.0400, width=0.032))
    # cream racing stripes
    for sx in (-1, 1):
        p.append(bx((0.016, 0.060, 0.0028), (sx * 0.017, -0.062, 0.0906), "MAT_CarStripe", bevel=0.0008))
        p.append(bx((0.016, 0.086, 0.0028), (sx * 0.017, 0.025, 0.1340), "MAT_CarStripe", bevel=0.0008))
    # hood scoop
    p.append(bx((0.030, 0.028, 0.008), (0, -0.056, 0.0942), "MAT_CarGraphic", bevel=0.003, rot=(0.07, 0, 0)))
    for k in range(3):
        p.append(bx((0.024, 0.003, 0.004), (0, -0.0665 + k * 0.0045, 0.0962), "MAT_Chrome", bevel=0.0008, rot=(0.07, 0, 0)))

    # ---------- greenhouse ----------
    p.append(bx((0.074, 0.003, 0.0262), (0, -0.02625, 0.1125), "MAT_CarGlass", bevel=0.0012, rot=(-0.463, 0, 0)))
    for sx in (-1, 1):
        p.append(bx((0.0085, 0.0075, 0.030), (sx * 0.0392, -0.02625, 0.1125), "MAT_CarPaint", bevel=0.002, rot=(-0.463, 0, 0)))
        p.append(bx((0.0028, 0.028, 0.019), (sx * 0.0448, -0.002, 0.1125), "MAT_CarGlass", bevel=0.001))
        p.append(bx((0.0028, 0.028, 0.019), (sx * 0.0448, 0.030, 0.1125), "MAT_CarGlass", bevel=0.001))
        p.append(bx((0.0052, 0.0075, 0.021), (sx * 0.0452, 0.014, 0.1125), "MAT_CarPaint", bevel=0.0015))
        p.append(bx((0.0028, 0.020, 0.017), (sx * 0.0448, 0.056, 0.112), "MAT_CarGlass", bevel=0.001))
        p.append(bx((0.0095, 0.010, 0.023), (sx * 0.0435, 0.0690, 0.1125), "MAT_CarPaint", bevel=0.002, rot=(0.14, 0, 0)))
        p.append(bx((0.003, 0.010, 0.0035), (sx * 0.0472, 0.040, 0.0965), "MAT_Chrome", bevel=0.001))
    p.append(bx((0.066, 0.003, 0.022), (0, 0.0705, 0.1125), "MAT_CarGlass", bevel=0.001, rot=(0.14, 0, 0)))
    p.append(bx((0.072, 0.014, 0.004), (0, 0.0005, 0.1022), "MAT_BlackGloss", bevel=0.0012))  # belt trim
    # interior
    for sx in (-1, 1):
        p.append(bx((0.026, 0.030, 0.008), (sx * 0.019, 0.008, 0.107), "MAT_CarSeat", bevel=0.003))
        p.append(bx((0.026, 0.009, 0.019), (sx * 0.019, 0.028, 0.1105), "MAT_CarSeat", bevel=0.0035, rot=(-0.12, 0, 0)))
        p.append(bx((0.014, 0.007, 0.006), (sx * 0.019, 0.030, 0.121), "MAT_CarSeat", bevel=0.0025))
    p.append(bx((0.078, 0.020, 0.012), (0, -0.017, 0.107), "MAT_BlackGloss", bevel=0.003))
    p.append(tr(0.0085, 0.0018, (-0.019, -0.006, 0.112), "MAT_BlackGloss", rot=(1.15, 0, 0), sm=16, sn=6))
    p.append(tb((-0.019, -0.018, 0.106), (-0.019, -0.006, 0.112), 0.0018, "MAT_BlackMetal"))
    return p


def build_details():
    p = []
    # ---------- front fascia / lights ----------
    p.append(bx((0.088, 0.008, 0.026), (0, -0.0945, 0.068), "MAT_CarGraphic", bevel=0.003))
    p.append(bx((0.030, 0.006, 0.014), (0, -0.0965, 0.070), "MAT_BlackGloss", bevel=0.0015))
    for k in range(3):
        p.append(bx((0.027, 0.003, 0.0022), (0, -0.0998, 0.0652 + k * 0.0048), "MAT_Chrome", bevel=0.0006))
    for sx in (-1, 1):
        p.append(cy(0.0128, 0.008, (sx * 0.031, -0.0965, 0.074), "MAT_BlackGloss", verts=22, rot=(math.pi / 2, 0, 0), bevel=0.0015))
        p.append(cy(0.0098, 0.006, (sx * 0.031, -0.0998, 0.074), "MAT_Headlight", verts=22, rot=(math.pi / 2, 0, 0)))
        p.append(tr(0.0108, 0.0016, (sx * 0.031, -0.1022, 0.074), "MAT_LEDWhite", rot=(math.pi / 2, 0, 0), sm=22, sn=6))
        p.append(bx((0.008, 0.004, 0.006), (sx * 0.041, -0.0968, 0.0585), "MAT_Underglow", bevel=0.001))
    # bull bar
    bm = "MAT_BlackMetal"
    p.append(tb((-0.050, -0.108, 0.064), (0.050, -0.108, 0.064), 0.0042, bm))
    p.append(tb((-0.038, -0.105, 0.086), (0.038, -0.105, 0.086), 0.0038, bm))
    for sx in (-1, 1):
        p.append(tb((sx * 0.038, -0.108, 0.064), (sx * 0.038, -0.105, 0.086), 0.0038, bm))
        p.append(tb((sx * 0.050, -0.108, 0.064), (sx * 0.045, -0.094, 0.056), 0.0036, bm))
        p.append(tb((sx * 0.038, -0.105, 0.086), (sx * 0.035, -0.090, 0.089), 0.0034, bm))
        p.append(cy(0.0092, 0.010, (sx * 0.027, -0.108, 0.076), bm, verts=16, rot=(math.pi / 2, 0, 0), bevel=0.0015))
        p.append(cy(0.0068, 0.006, (sx * 0.027, -0.114, 0.076), "MAT_Headlight", verts=16, rot=(math.pi / 2, 0, 0)))
        p.append(tr(0.0058, 0.0016, (sx * 0.030, -0.113, 0.048), "MAT_Gold", rot=(math.pi / 2, 0, 0), sm=14, sn=6))
    p.append(bx((0.080, 0.022, 0.004), (0, -0.100, 0.040), "MAT_Silver", bevel=0.0012, rot=(0.32, 0, 0)))
    p.append(cy(0.0085, 0.030, (0, -0.101, 0.054), "MAT_Silver", verts=14, rot=ROTX))
    for sx in (-1, 1):
        p.append(bx((0.004, 0.012, 0.016), (sx * 0.017, -0.101, 0.054), bm, bevel=0.0012))

    # ---------- tailgate / rear ----------
    for sx in (-1, 1):
        p.append(bx((0.017, 0.004, 0.024), (sx * 0.036, 0.0962, 0.071), "MAT_CarGraphic", bevel=0.0015))
        p.append(bx((0.012, 0.005, 0.019), (sx * 0.036, 0.0978, 0.071), "MAT_TailLight", bevel=0.0018))
    p.append(tb((-0.046, 0.103, 0.050), (0.046, 0.103, 0.050), 0.0042, bm))
    for sx in (-1, 1):
        p.append(tb((sx * 0.030, 0.103, 0.050), (sx * 0.028, 0.092, 0.048), 0.0036, bm))
    p.append(tr(0.0062, 0.0018, (0, 0.108, 0.050), "MAT_Gold", rot=(math.pi / 2, 0, 0), sm=14, sn=6))
    p.append(bx((0.032, 0.008, 0.032), (0, 0.0975, 0.088), bm, bevel=0.002))
    p.append(bx((0.058, 0.004, 0.010), (0, 0.0975, 0.050), "MAT_CarStripe", bevel=0.001))

    # mud flaps
    for sx in (-1, 1):
        p.append(bx((0.026, 0.004, 0.030), (sx * 0.063, 0.117, 0.047), "MAT_Rubber", bevel=0.001))

    # ---------- roof rack + LED light bar ----------
    for sx in (-1, 1):
        p.append(tb((sx * 0.040, -0.016, 0.139), (sx * 0.040, 0.064, 0.139), 0.0022, bm))
        p.append(tb((sx * 0.038, -0.014, 0.132), (sx * 0.038, -0.014, 0.139), 0.0024, bm))
        p.append(tb((sx * 0.038, 0.062, 0.132), (sx * 0.038, 0.062, 0.139), 0.0024, bm))
        p.append(bx((0.004, 0.004, 0.011), (sx * 0.030, -0.018, 0.136), bm, bevel=0.001))
    for yy in (-0.016, 0.064, 0.012, 0.040):
        p.append(tb((-0.040, yy, 0.139), (0.040, yy, 0.139), 0.0022, bm))
    p.append(bx((0.072, 0.012, 0.009), (0, -0.024, 0.1415), bm, bevel=0.002))
    for i in range(6):
        p.append(cy(0.0040, 0.004, (-0.030 + i * 0.012, -0.0305, 0.1415), "MAT_Headlight", verts=14, rot=(math.pi / 2, 0, 0)))
    # rolled beach mat on rack
    p.append(cy(0.009, 0.078, (0.0, 0.042, 0.1465), "MAT_CanvasStripe", verts=16, rot=ROTX, bevel=0.002))
    for yy in (0.016, 0.068):
        p.append(tr(0.0095, 0.0014, (0.0, yy, 0.1465), "MAT_Rope", rot=ROTX, sm=16, sn=6))

    # ---------- rear wing ----------
    for sx in (-1, 1):
        p.append(tb((sx * 0.034, 0.060, 0.1315), (sx * 0.034, 0.088, 0.1435), 0.0026, bm))
        p.append(bx((0.004, 0.042, 0.024), (sx * 0.052, 0.092, 0.1465), "MAT_CarStripe", bevel=0.0015, rot=(0.18, 0, 0)))
    p.append(bx((0.104, 0.038, 0.005), (0, 0.092, 0.145), "MAT_CarPaint", bevel=0.0018, rot=(0.18, 0, 0)))
    p.append(bx((0.050, 0.0392, 0.0012), (0, 0.092, 0.1482), "MAT_CarStripe", bevel=0.0005, rot=(0.18, 0, 0)))

    # ---------- side exhausts / mirrors / sliders ----------
    for sx in (-1, 1):
        a = (sx * 0.045, 0.080, 0.062)
        b = (sx * 0.058, 0.096, 0.100)
        p.append(tb(a, b, 0.0044, "MAT_Chrome"))
        va, vb = Vector(a), Vector(b)
        p.append(tb(va.lerp(vb, 0.88), va.lerp(vb, 1.06), 0.0056, "MAT_Chrome"))
        p.append(tb((sx * 0.046, -0.028, 0.103), (sx * 0.057, -0.027, 0.107), 0.0018, bm))
        p.append(bx((0.005, 0.011, 0.008), (sx * 0.060, -0.027, 0.107), "MAT_BlackGloss", bevel=0.002))
        p.append(tb((sx * 0.055, -0.017, 0.044), (sx * 0.055, 0.015, 0.044), 0.0038, bm))
        for yy in (-0.010, 0.008):
            p.append(tb((sx * 0.055, yy, 0.044), (sx * 0.043, yy, 0.050), 0.0032, bm))

    # ---------- antenna + flag ----------
    p.append(tb((0.041, 0.058, 0.133), (0.048, 0.078, 0.190), 0.0013, bm))
    p.append(sp(0.0024, (0.048, 0.078, 0.1905), "MAT_Gold"))
    p.append(bx((0.0016, 0.024, 0.015), (0.0462, 0.092, 0.180), "MAT_Flag", bevel=0.0006, rot=(0.25, 0, 0)))

    # ---------- underglow ----------
    for sx in (-1, 1):
        p.append(bx((0.010, 0.140, 0.003), (sx * 0.030, 0.0, 0.0262), "MAT_Underglow", bevel=0.001))
    for yy in (-0.074, 0.068):
        p.append(bx((0.062, 0.010, 0.003), (0, yy, 0.0262), "MAT_Underglow", bevel=0.001))

    # ---------- decals ----------
    p.append(tx("24", 0.018, (0.0464, 0.0005, 0.0925), (math.pi / 2, 0, math.pi / 2), "MAT_CarStripe", extrude=0.0007))
    p.append(tx("24", 0.018, (-0.0464, 0.0005, 0.0925), (math.pi / 2, 0, -math.pi / 2), "MAT_CarStripe", extrude=0.0007))
    return p


def main():
    C.reset_scene()
    parts = build_body() + build_details()
    spare = build_wheel("_spare")
    spare.location = (0, 0.1135, 0.088 + OZ)
    spare.rotation_euler = (0, 0, math.pi / 2)
    parts.append(spare)
    body_mesh = C.join(parts, "CarBody")
    bake_origin(body_mesh)
    root = C.empty("CarRoot", (0, 0, 0))
    body_e = C.empty("Body", (0, 0, PIV_Z))
    C.parent_local(body_e, root, (0, 0, PIV_Z))
    C.parent_local(body_mesh, body_e, (0, 0, 0))
    for name, (wx, wy, wz) in [("Wheel_FL", (WX, WYF, WHEEL_Z)), ("Wheel_FR", (-WX, WYF, WHEEL_Z)),
                               ("Wheel_RL", (WX, WYR, WHEEL_Z)), ("Wheel_RR", (-WX, WYR, WHEEL_Z))]:
        w = build_wheel(name)
        C.parent_local(w, root, (wx, wy, wz))
    bpy.context.view_layer.update()
    mn, mx = C.bounds_of([root])
    dims = [mx.x - mn.x, mx.y - mn.y, mx.z - mn.z]
    faces = sum(len(c.data.polygons) for c in root.children_recursive if c.type == 'MESH')
    print("CAR_BOUNDS", [round(v, 4) for v in mn], [round(v, 4) for v in mx], "faces", faces)
    C.label_asset("car", dims)
    C.save_blend("car")
    C.export_glb("car.glb", [root])

    # ---------- studio preview ----------
    register_material("MAT_StudioFloor", "#232838", 0.12, 0.24)
    C.box("studio_floor", (1.6, 1.6, 0.012), (0, 0, -0.006), "MAT_StudioFloor")
    C.setup_cycles(samples=24, res=(720, 520), transparent=False, bg_hex="#171b2a", bg_strength=0.55)
    C.add_area_light("key", (0.42, -0.42, 0.55), (0, 0, 0.07), energy=52, size=0.5)
    C.add_area_light("fill", (-0.52, -0.28, 0.30), (0, 0, 0.06), energy=17, size=0.7, color=(0.85, 0.9, 1.0))
    C.add_area_light("rim", (0.05, 0.52, 0.44), (0, 0, 0.06), energy=38, size=0.4, color=(1.0, 0.86, 0.72))
    cam = C.add_camera("cam", (0.31, -0.38, 0.205), (0, 0.0, 0.058), lens=58)
    C.render_to(os.path.join(C.RENDERS, "prev_car_1.png"))
    cam.location = Vector((-0.30, 0.36, 0.215))
    C.look_at(cam, (0, 0.012, 0.06))
    C.render_to(os.path.join(C.RENDERS, "prev_car_2.png"))
    cam.location = Vector((0.165, -0.275, 0.078))
    cam.data.lens = 46
    C.look_at(cam, (0, -0.03, 0.062))
    C.render_to(os.path.join(C.RENDERS, "prev_car_3.png"))


main()
