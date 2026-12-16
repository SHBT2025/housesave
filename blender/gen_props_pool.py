# -*- coding: utf-8 -*-
# gen_props_pool.py -- kitchen / pool-party / tropical plants prop factory (Blender 5.2 LTS)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import common as C
from palette import M, register_material

PI = math.pi
V = Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.path.join(ROOT, "docs", "renders")
RND = random.Random(20261214)

for _n, _h, _m, _r, _c in [
    ("MAT_PoolCoralGloss", "#ff5a48", 0.0, 0.22, 0.6),
    ("MAT_PoolWhiteGloss", "#f7f3ec", 0.0, 0.20, 0.5),
    ("MAT_PoolGoldGloss", "#e8ad46", 0.85, 0.24, 0.4),
    ("MAT_PoolPinkGloss", "#ff7ba6", 0.0, 0.24, 0.55),
    ("MAT_PoolPinkWing", "#ff93b6", 0.0, 0.26, 0.5),
    ("MAT_PoolBeakYellow", "#ffc22c", 0.0, 0.26, 0.4),
    ("MAT_PoolLeafMid", "#2f8f52", 0.0, 0.42, 0.0),
    ("MAT_PoolLeafDeep", "#1c6b3e", 0.0, 0.42, 0.0),
    ("MAT_PoolLeafFresh", "#6fbc4c", 0.0, 0.45, 0.0),
    ("MAT_PoolPebble", "#ded8cc", 0.0, 0.55, 0.0),
    ("MAT_PoolPebbleGrey", "#9aa2a4", 0.0, 0.55, 0.0),
    ("MAT_PoolSteel", "#b9bec4", 0.88, 0.30, 0.0),
]:
    register_material(_n, _h, metallic=_m, roughness=_r, coat=_c)


# ---------------------------------------------------------------- geometry helpers
def raw(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(float(v[0]), float(v[1]), float(v[2])) for v in verts], [],
                   [tuple(int(i) for i in f) for f in faces])
    me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.materials.append(M(mat))
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sweep(name, pts, radii, mat, sides=8, cap=True):
    """Round tube swept along a polyline (parallel-transport frames)."""
    pts = [V(p) for p in pts]
    n = len(pts)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    tang = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        tang.append(t.normalized())
    t0 = tang[0]
    ref = V((0, 0, 1)) if abs(t0.z) < 0.9 else V((1, 0, 0))
    nrm = t0.cross(ref).normalized()
    verts, faces = [], []
    prev = t0
    for i in range(n):
        t = tang[i]
        ax = prev.cross(t)
        if ax.length > 1e-7:
            nrm = Matrix.Rotation(prev.angle(t), 3, ax.normalized()) @ nrm
        nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm).normalized()
        r = radii[i]
        for j in range(sides):
            a = 2 * PI * j / sides
            verts.append(pts[i] + (nrm * math.cos(a) + b * math.sin(a)) * r)
        prev = t
    for i in range(n - 1):
        for j in range(sides):
            nj = (j + 1) % sides
            faces.append((i * sides + j, i * sides + nj, (i + 1) * sides + nj, (i + 1) * sides + j))
    if cap:
        faces.append(tuple(reversed(range(sides))))
        faces.append(tuple(range((n - 1) * sides, n * sides)))
    return raw(name, verts, faces, mat, True)


def slab(name, rows, th, mat, smooth=True):
    """Thick sheet from a grid of points rows[i][j] (world coords)."""
    R, Cn = len(rows), len(rows[0])
    P = [[V(p) for p in row] for row in rows]
    N = [[None] * Cn for _ in range(R)]
    for i in range(R):
        for j in range(Cn):
            i0, i1 = max(i - 1, 0), min(i + 1, R - 1)
            j0, j1 = max(j - 1, 0), min(j + 1, Cn - 1)
            nv = (P[i1][j] - P[i0][j]).cross(P[i][j1] - P[i][j0])
            N[i][j] = nv.normalized() if nv.length > 1e-9 else V((0, 0, 1))
    verts, faces = [], []
    for lay, sg in ((0, 0.5), (1, -0.5)):
        for i in range(R):
            for j in range(Cn):
                verts.append(P[i][j] + N[i][j] * (th * sg))
    off = R * Cn
    idx = lambda i, j, l: l * off + i * Cn + j
    for i in range(R - 1):
        for j in range(Cn - 1):
            faces.append((idx(i, j, 0), idx(i, j + 1, 0), idx(i + 1, j + 1, 0), idx(i + 1, j, 0)))
            faces.append((idx(i, j, 1), idx(i + 1, j, 1), idx(i + 1, j + 1, 1), idx(i, j + 1, 1)))
    for j in range(Cn - 1):
        faces.append((idx(0, j, 0), idx(0, j + 1, 0), idx(0, j + 1, 1), idx(0, j, 1)))
        faces.append((idx(R - 1, j, 0), idx(R - 1, j, 1), idx(R - 1, j + 1, 1), idx(R - 1, j + 1, 0)))
    for i in range(R - 1):
        faces.append((idx(i, 0, 0), idx(i, 0, 1), idx(i + 1, 0, 1), idx(i + 1, 0, 0)))
        faces.append((idx(i, Cn - 1, 0), idx(i + 1, Cn - 1, 0), idx(i + 1, Cn - 1, 1), idx(i, Cn - 1, 1)))
    return raw(name, verts, faces, mat, smooth)


def pleat_loft(name, rings, mat, folds=6, amp=0.18, seg=28, phase=0.0):
    """Fluted / gathered column: rings = [(z, r, dx, dy), ...]."""
    verts, faces = [], []
    for (z, r, dx, dy) in rings:
        for i in range(seg):
            a = 2 * PI * i / seg
            rr = r * (1.0 + amp * math.cos(folds * a + phase))
            verts.append((dx + rr * math.cos(a), dy + rr * math.sin(a), z))
    for k in range(len(rings) - 1):
        for i in range(seg):
            ni = (i + 1) % seg
            faces.append((k * seg + i, k * seg + ni, (k + 1) * seg + ni, (k + 1) * seg + i))
    faces.append(tuple(reversed(range(seg))))
    last = (len(rings) - 1) * seg
    faces.append(tuple(range(last, last + seg)))
    return raw(name, verts, faces, mat, True)


def frame(origin, xdir, ydir):
    x = V(xdir).normalized()
    y = V(ydir) - x * V(ydir).dot(x)
    if y.length < 1e-6:
        y = x.cross(V((0, 0, 1)))
    y.normalize()
    z = x.cross(y).normalized()
    return V(origin), x, y, z


def local_rows(origin, xdir, ydir, rows):
    o, x, y, z = frame(origin, xdir, ydir)
    return [[o + x * p[0] + y * p[1] + z * p[2] for p in row] for row in rows]


def dir_ae(az, el):
    return (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))


def leaflet(name, origin, az, el, L, W, mat, droop=0.28, fold=0.30, th=0.007, wprof=(0.5, 1.0, 0.06), tprof=(0.0, 0.5, 1.0), bend_up=0.0, curl=0.0):
    """Pointed blade from 3x3 rows: centre rib raised, tip drooping."""
    xd = dir_ae(az, el)
    yd = (-math.sin(az), math.cos(az), 0.0)
    rows = []
    for t, wf in zip(tprof, wprof):
        w = W * wf
        cx = L * t
        cz = bend_up * L * t - droop * L * t * t
        rows.append([(cx, -0.5 * w, cz - fold * w * 0.45 + curl * t), (cx, 0.0, cz + fold * w * 0.30),
                     (cx, 0.5 * w, cz - fold * w * 0.45 + curl * t)])
    return slab(name, local_rows(origin, xd, yd, rows), th, mat)


def petal_ring(name, center, normal, updir, count, plen, pw, mat, tilt=0.35, th=0.006, start=0.0):
    """Ring of oval petals facing `normal`."""
    o, x, y, z = frame(center, V(updir).cross(V(normal)) or V((1, 0, 0)), V(normal))
    parts = []
    for k in range(count):
        a = start + 2 * PI * k / count
        px, py = math.cos(a), math.sin(a)
        rows = []
        for t, wf in ((0.0, 0.25), (0.35, 0.95), (0.72, 0.90), (1.0, 0.08)):
            cx = 0.012 + plen * t
            w = pw * wf
            cz = tilt * plen * t - 0.22 * plen * t * t
            rows.append([(cx, -0.5 * w, cz), (cx, 0.0, cz + 0.16 * w), (cx, 0.5 * w, cz)])
        wrows = [[o + x * (px * p[0] - py * p[1]) + y * (py * p[0] + px * p[1]) + z * p[2] for p in row] for row in rows]
        parts.append(slab(name + "_p%d" % k, wrows, th, mat))
    return parts


def blossom(name, center, normal, updir, size, mat_petal, mat_mid, npet=5, parts=None):
    """Simple 5-petal flower: flattened petals + centre bead."""
    out = [] if parts is None else parts
    for k in range(npet):
        a = 2 * PI * k / npet + 0.2
        d = dir_ae(a, 0.55)
        rr = V(normal).cross(V(updir))
        rr = rr.normalized() if rr.length > 1e-5 else V((1, 0, 0))
        uu = V(normal).normalized()
        rows = []
        for t, wf in ((0.0, 0.3), (0.45, 1.0), (1.0, 0.1)):
            w = size * 0.42 * wf
            rows.append([(size * t * 0.95, -0.5 * w, 0.0), (size * t * 0.95, 0.0, 0.25 * w + 0.12 * size * t),
                         (size * t * 0.95, 0.5 * w, 0.0)])
        xd = rr * math.cos(a) + uu.cross(rr).normalized() * math.sin(a)
        yd = uu
        out.append(slab(name + "_pt%d" % k, local_rows(center, xd, yd, rows), 0.006, mat_petal))
    out.append(C.sphere(name + "_mid", size * 0.24, tuple(V(center) + V(normal).normalized() * size * 0.12), mat_mid, scale=(1, 1, 0.7), seg=10, rings=6))
    return out


# short aliases --------------------------------------------------------------
def bx(P, name, size, loc, mat, bevel=0.012, seg=2, rot=(0, 0, 0)):
    P.append(C.box(name, size, loc, mat, bevel=bevel, seg=seg, rot=rot))


def cy(P, name, r, h, loc, mat, verts=24, rot=(0, 0, 0), r2=None, bevel=0.0, seg=2):
    P.append(C.cyl(name, r, h, loc, mat, verts=verts, rot=rot, r2=r2, bevel=bevel, seg=seg))


def sp(P, name, r, loc, mat, scale=(1, 1, 1), rot=(0, 0, 0), seg=16, rings=10):
    P.append(C.sphere(name, r, loc, mat, scale=scale, rot=rot, seg=seg, rings=rings))


def tr(P, name, R, r, loc, mat, rot=(0, 0, 0), sm=24, sn=8):
    P.append(C.torus(name, R, r, loc=loc, mat=mat, rot=rot, seg_major=sm, seg_minor=sn))


def tb(P, name, p1, p2, r, mat, verts=12, r2=None, bevel=0.0):
    P.append(C.tube(name, p1, p2, r, mat, verts=verts, r2=r2, bevel=bevel))


def finish(key, parts, export=True):
    mesh = C.join(parts, key)
    ws = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    xs = [p.x for p in ws]; ys = [p.y for p in ws]; zs = [p.z for p in ws]
    tris = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
    if export:
        C.export_glb(key + ".glb", [mesh])
    print("ASSET %s size=(%.2f, %.2f, %.2f) x[%.2f,%.2f] y[%.2f,%.2f] z[%.3f,%.2f] tris=%d mats=%d" % (
        key, max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), min(xs), max(xs), min(ys), max(ys),
        min(zs), max(zs), tris, len(mesh.data.materials)))
    return mesh

def build_kitchen_island(key="kitchen_island", export=True):
    P = []
    MARB, WOOD, BEIGE, GOLD, LED = "MAT_TEX_marble_white", "MAT_WoodOak", "MAT_FabricSand", "MAT_GoldBrushed", "MAT_LEDWarm"
    bx(P, "isl_kick", (2.70, 0.86, 0.09), (0, 0.04, 0.045), "MAT_WoodDark", 0.01)
    bx(P, "isl_body", (2.92, 1.00, 0.79), (0, 0, 0.475), WOOD, 0.012)
    for side in (-1, 1):
        yy = side * 0.506
        for i, cx in enumerate((-0.98, 0.0, 0.98)):
            bx(P, "isl_door_%d_%d" % (side, i), (0.93, 0.028, 0.68), (cx, yy, 0.48), BEIGE, 0.012)
            bx(P, "isl_pan_%d_%d" % (side, i), (0.76, 0.016, 0.50), (cx, yy + side * 0.014, 0.48), "MAT_FabricBeige", 0.006)
            hy = yy + side * 0.045
            bx(P, "isl_h_%d_%d" % (side, i), (0.34, 0.020, 0.020), (cx, hy, 0.752), GOLD, 0.007)
            for dxh in (-0.13, 0.13):
                bx(P, "isl_hs_%d_%d_%d" % (side, i, int(dxh * 100)), (0.020, 0.030, 0.016),
                   (cx + dxh, hy - side * 0.018, 0.752), GOLD, 0.005)
    # waterfall marble top with sink opening x[0.36,0.98] y[-0.17,0.23]
    zt = 0.91
    bx(P, "isl_top_l", (1.91, 1.15, 0.06), (-0.595, 0, zt), MARB, 0.008)
    bx(P, "isl_top_r", (0.57, 1.15, 0.06), (1.265, 0, zt), MARB, 0.008)
    bx(P, "isl_top_f", (0.62, 0.405, 0.06), (0.67, -0.3725, zt), MARB, 0.008)
    bx(P, "isl_top_b", (0.62, 0.345, 0.06), (0.67, 0.4025, zt), MARB, 0.008)
    for sx in (-1, 1):
        bx(P, "isl_water_%d" % sx, (0.06, 1.15, 0.88), (sx * 1.52, 0, 0.44), MARB, 0.008)
    # dark inset sink basin
    SINK = "MAT_BlackMetal"
    bx(P, "sink_bot", (0.62, 0.40, 0.016), (0.67, 0.03, 0.742), SINK, 0.004)
    bx(P, "sink_l", (0.014, 0.40, 0.20), (0.367, 0.03, 0.84), SINK, 0.004)
    bx(P, "sink_r", (0.014, 0.40, 0.20), (0.973, 0.03, 0.84), SINK, 0.004)
    bx(P, "sink_f", (0.62, 0.014, 0.20), (0.67, -0.163, 0.84), SINK, 0.004)
    bx(P, "sink_k", (0.62, 0.014, 0.20), (0.67, 0.223, 0.84), SINK, 0.004)
    cy(P, "sink_drain", 0.032, 0.010, (0.67, 0.03, 0.752), GOLD, 18, bevel=0.003)
    # gold gooseneck faucet
    fx, fy = 0.67, 0.40
    cy(P, "fc_base", 0.032, 0.014, (fx, fy, 0.947), GOLD, 20, bevel=0.004)
    sweep("fc_goose", [(fx, fy, 0.945), (fx, fy, 1.14), (fx, fy, 1.24), (fx, fy - 0.012, 1.30), (fx, fy - 0.045, 1.328),
                       (fx, fy - 0.082, 1.305), (fx, fy - 0.098, 1.265), (fx, fy - 0.10, 1.225)], 0.019, GOLD, sides=12)
    cy(P, "fc_tip", 0.024, 0.038, (fx, fy - 0.10, 1.208), GOLD, 16, bevel=0.006)
    cy(P, "fc_leverbase", 0.016, 0.055, (fx + 0.058, fy, 0.972), GOLD, 14, bevel=0.004)
    tb(P, "fc_lever", (fx + 0.058, fy, 1.0), (fx + 0.118, fy, 1.058), 0.010, GOLD, 10)
    # walnut cutting board
    bx(P, "board", (0.48, 0.30, 0.026), (-0.95, -0.19, 0.953), "MAT_WoodWalnut", 0.011, rot=(0, 0, 0.10))
    bx(P, "board_in", (0.40, 0.22, 0.010), (-0.95, -0.19, 0.966), "MAT_WoodTeak", 0.004, rot=(0, 0, 0.10))
    # fruit bowl
    P.append(C.loft("bowl", [(0.0, 0.085, 0.085), (0.012, 0.10, 0.10), (0.045, 0.155, 0.155), (0.088, 0.19, 0.19),
                             (0.118, 0.196, 0.196), (0.122, 0.182, 0.182)], "MAT_WhiteGloss", segments=28, loc=(-1.15, 0.10, 0.94)))
    for nm, rr, lc, mt, sc in [
        ("fr1", 0.050, (-1.21, 0.05, 1.078), "MAT_FoodOrange", (1, 1, 0.93)),
        ("fr2", 0.050, (-1.09, 0.06, 1.078), "MAT_FoodOrange", (1, 1, 0.93)),
        ("fr3", 0.050, (-1.15, 0.165, 1.072), "MAT_FoodOrange", (1, 1, 0.93)),
        ("fr4", 0.044, (-1.055, 0.155, 1.072), "MAT_FoodYellow", (1.18, 1, 0.92)),
        ("fr5", 0.040, (-1.205, 0.16, 1.070), "MAT_FoodGreen", (1, 1, 0.95)),
        ("fr6", 0.046, (-1.125, 0.10, 1.125), "MAT_FoodRed", (1, 1, 0.94)),
    ]:
        sp(P, nm, rr, lc, mt, scale=sc, seg=16, rings=10)
    tb(P, "fr6_stem", (-1.125, 0.10, 1.165), (-1.118, 0.10, 1.20), 0.004, "MAT_WoodDark", 6)
    # wine bottles
    for i, (bx_, by_) in enumerate([(1.22, 0.21), (1.36, 0.10)]):
        P.append(C.loft("bottle_%d" % i, [(0.0, 0.044, 0.044), (0.015, 0.047, 0.047), (0.20, 0.047, 0.047), (0.238, 0.03, 0.03),
                                          (0.275, 0.016, 0.016), (0.335, 0.015, 0.015)], "MAT_GlassBottle", segments=16, loc=(bx_, by_, 0.94)))
        cy(P, "bottle_lbl_%d" % i, 0.0485, 0.09, (bx_, by_, 1.045), "MAT_Paper", 16)
        cy(P, "bottle_foil_%d" % i, 0.0178, 0.055, (bx_, by_, 1.245), GOLD, 12, bevel=0.003)
        cy(P, "bottle_cap_%d" % i, 0.019, 0.012, (bx_, by_, 1.278), GOLD, 12, bevel=0.003)
    # LED strips under counter overhang front + back
    for side in (-1, 1):
        bx(P, "isl_led_%d" % side, (2.86, 0.014, 0.014), (0, side * 0.512, 0.874), LED, 0.003)
    return finish(key, P, export)


def build_fridge(key="fridge", export=True):
    P = []
    ST, GOLD, BLK = "MAT_PoolSteel", "MAT_GoldBrushed", "MAT_BlackMetal"
    bx(P, "fr_kick", (0.86, 0.57, 0.115), (0, 0.095, 0.058), BLK, 0.012)
    bx(P, "fr_body", (0.95, 0.61, 1.96), (0, 0.075, 1.08), ST, 0.02)
    bx(P, "fr_top", (0.95, 0.635, 0.03), (0, 0.068, 2.065), ST, 0.012)
    bx(P, "fr_gasket", (0.014, 0.06, 1.86), (0, -0.225, 1.11), "MAT_Rubber", 0.004)
    for sx in (-1, 1):
        cx = sx * 0.2365
        bx(P, "fr_door_%d" % sx, (0.466, 0.085, 1.90), (cx, -0.2645, 1.11), ST, 0.026, seg=3)
        # long vertical handle + standoffs
        tb(P, "fr_handle_%d" % sx, (sx * 0.048, -0.355, 0.70), (sx * 0.048, -0.355, 1.54), 0.017, GOLD, 14, bevel=0.006)
        for hz in (0.80, 1.44):
            tb(P, "fr_hstand_%d_%d" % (sx, int(hz * 100)), (sx * 0.048, -0.30, hz), (sx * 0.048, -0.35, hz), 0.013, GOLD, 10)
        bx(P, "fr_hcap_t_%d" % sx, (0.03, 0.05, 0.045), (sx * 0.455, -0.262, 2.005), GOLD, 0.01)
        bx(P, "fr_hcap_b_%d" % sx, (0.03, 0.05, 0.045), (sx * 0.455, -0.262, 0.215), GOLD, 0.01)
    # water / ice dispenser recess on left door
    bx(P, "fr_disp_frame", (0.25, 0.032, 0.37), (-0.25, -0.318, 1.36), BLK, 0.014, seg=3)
    bx(P, "fr_disp_cav", (0.19, 0.016, 0.24), (-0.25, -0.331, 1.325), "MAT_BlackGloss", 0.006)
    bx(P, "fr_disp_pad", (0.17, 0.012, 0.045), (-0.25, -0.332, 1.495), "MAT_BlackGloss", 0.005)
    bx(P, "fr_disp_led1", (0.036, 0.008, 0.014), (-0.285, -0.338, 1.495), "MAT_LEDCool", 0.003)
    bx(P, "fr_disp_led2", (0.036, 0.008, 0.014), (-0.24, -0.338, 1.495), "MAT_LEDCool", 0.003)
    bx(P, "fr_disp_tray", (0.21, 0.055, 0.016), (-0.25, -0.342, 1.205), "MAT_Silver", 0.006)
    for k in range(3):
        bx(P, "fr_disp_bar_%d" % k, (0.17, 0.008, 0.007), (-0.25, -0.348, 1.212 + k * 0.0), "MAT_Silver", 0.002)
    bx(P, "fr_disp_trim", (0.20, 0.010, 0.010), (-0.25, -0.327, 1.47), GOLD, 0.003)
    # bottom ventilation grille (front)
    bx(P, "fr_grille", (0.88, 0.032, 0.105), (0, -0.238, 0.075), BLK, 0.008)
    for k in range(4):
        bx(P, "fr_grille_s%d" % k, (0.84, 0.014, 0.011), (0, -0.256, 0.046 + k * 0.020), "MAT_Silver", 0.004)
    # rear ventilation grille
    bx(P, "fr_rgrille", (0.80, 0.024, 0.10), (0, 0.378, 0.075), BLK, 0.008)
    for k in range(3):
        bx(P, "fr_rgrille_s%d" % k, (0.76, 0.012, 0.009), (0, 0.389, 0.053 + k * 0.022), "MAT_Silver", 0.003)
    # brand badge
    bx(P, "fr_badge", (0.11, 0.008, 0.022), (0.27, -0.31, 1.955), GOLD, 0.004)
    return finish(key, P, export)

def build_kitchen_counter(key="kitchen_counter", export=True):
    P = []
    MARB, WOOD, GOLD, LED, BLK = "MAT_TEX_marble_white", "MAT_WoodOak", "MAT_GoldBrushed", "MAT_LEDWarm", "MAT_BlackMetal"
    bx(P, "kc_kick", (3.08, 0.52, 0.09), (0, 0.06, 0.045), "MAT_WoodDark", 0.01)
    bx(P, "kc_body", (3.20, 0.60, 0.78), (0, 0.04, 0.47), "MAT_FabricBeige", 0.012)
    bx(P, "kc_top", (3.20, 0.68, 0.05), (0, 0, 0.885), MARB, 0.008)
    bx(P, "kc_splash", (3.20, 0.03, 0.58), (0, 0.325, 1.20), MARB, 0.006)
    bx(P, "kc_upper", (3.20, 0.36, 0.70), (0, 0.16, 1.86), "MAT_FabricBeige", 0.012)
    bx(P, "kc_crown", (3.20, 0.42, 0.042), (0, 0.13, 2.229), WOOD, 0.012)

    def base_handle(name, cx, cz, w):
        bx(P, name, (w, 0.020, 0.020), (cx, -0.318, cz), GOLD, 0.007)
        for s in (-1, 1):
            bx(P, name + "_s%d" % s, (0.020, 0.032, 0.016), (cx + s * w * 0.36, -0.297, cz), GOLD, 0.005)

    # base doors (left run) + shaker panels
    for i, cx in enumerate((-1.37, -0.92, -0.47)):
        bx(P, "kc_door_%d" % i, (0.44, 0.028, 0.70), (cx, -0.274, 0.47), WOOD, 0.012)
        bx(P, "kc_pan_%d" % i, (0.34, 0.014, 0.56), (cx, -0.29, 0.47), WOOD, 0.007)
        base_handle("kc_h_%d" % i, cx, 0.765, 0.26)
    # drawer stack
    for i, (cz, hh) in enumerate(((0.735, 0.17), (0.545, 0.19), (0.285, 0.28))):
        bx(P, "kc_dr_%d" % i, (0.42, 0.028, hh), (0.0, -0.274, cz), WOOD, 0.012)
        base_handle("kc_dh_%d" % i, 0.0, cz + hh * 0.5 - 0.05, 0.26)
    # built-in oven at x = 0.555
    ox = 0.555
    bx(P, "ov_frame", (0.64, 0.03, 0.74), (ox, -0.273, 0.49), BLK, 0.012)
    bx(P, "ov_glass", (0.54, 0.016, 0.36), (ox, -0.291, 0.365), "MAT_BlackGloss", 0.007)
    bx(P, "ov_ctrl", (0.56, 0.012, 0.10), (ox, -0.292, 0.745), "MAT_BlackGloss", 0.005)
    bx(P, "ov_clock", (0.10, 0.008, 0.024), (ox, -0.301, 0.745), "MAT_LEDCool", 0.003)
    tb(P, "ov_handle", (ox - 0.265, -0.345, 0.635), (ox + 0.265, -0.345, 0.635), 0.013, GOLD, 12, bevel=0.004)
    for s in (-1, 1):
        tb(P, "ov_hstand_%d" % s, (ox + s * 0.24, -0.287, 0.635), (ox + s * 0.24, -0.345, 0.635), 0.010, GOLD, 10)
        cy(P, "ov_knob_%d" % s, 0.021, 0.028, (ox + s * 0.165, -0.30, 0.745), GOLD, 16, rot=(PI / 2, 0, 0), bevel=0.005)
    bx(P, "ov_towel", (0.16, 0.030, 0.25), (ox + 0.08, -0.352, 0.515), "MAT_FabricCoral", 0.012)
    bx(P, "ov_towel_s", (0.165, 0.034, 0.035), (ox + 0.08, -0.352, 0.45), "MAT_TowelWhite", 0.008)
    # base doors right
    for i, cx in enumerate((1.075, 1.425)):
        bx(P, "kc_door_r%d" % i, (0.34, 0.028, 0.70), (cx, -0.274, 0.47), WOOD, 0.012)
        bx(P, "kc_pan_r%d" % i, (0.25, 0.014, 0.56), (cx, -0.29, 0.47), WOOD, 0.007)
        base_handle("kc_hr_%d" % i, cx, 0.765, 0.20)
    # upper cabinet doors + vertical handles
    for i, cx in enumerate((-1.20, -0.40, 0.40, 1.20)):
        bx(P, "up_door_%d" % i, (0.78, 0.028, 0.64), (cx, -0.034, 1.86), WOOD, 0.012)
        bx(P, "up_pan_%d" % i, (0.64, 0.014, 0.50), (cx, -0.05, 1.86), WOOD, 0.007)
    for i, hx in enumerate((-0.845, -0.755, 0.045, 0.845)):
        bx(P, "up_h_%d" % i, (0.018, 0.020, 0.30), (hx, -0.072, 1.665), GOLD, 0.006)
        for hz in (1.565, 1.765):
            bx(P, "up_hs_%d_%d" % (i, int(hz * 100)), (0.016, 0.030, 0.016), (hx, -0.058, hz), GOLD, 0.005)
    bx(P, "kc_led", (3.0, 0.022, 0.014), (0, -0.012, 1.502), LED, 0.003)
    # cooktop + pots
    bx(P, "ct_glass", (0.76, 0.48, 0.014), (-0.58, -0.02, 0.917), "MAT_BlackGloss", 0.006)
    for i, (rx, ry) in enumerate(((-0.75, 0.07), (-0.41, 0.07), (-0.75, -0.11), (-0.41, -0.11))):
        tr(P, "ct_ring_%d" % i, 0.085, 0.005, (rx, ry, 0.926), BLK, sm=22, sn=6)
    # stock pot
    cy(P, "pot_body", 0.115, 0.15, (-0.75, 0.07, 1.0), "MAT_Silver", 24, bevel=0.012)
    cy(P, "pot_lid", 0.122, 0.02, (-0.75, 0.07, 1.085), "MAT_Silver", 24, bevel=0.007)
    tr(P, "pot_lidrim", 0.118, 0.008, (-0.75, 0.07, 1.072), "MAT_Silver", sm=24, sn=6)
    cy(P, "pot_knob", 0.02, 0.028, (-0.75, 0.07, 1.108), GOLD, 14, bevel=0.005)
    sp(P, "pot_knobtop", 0.024, (-0.75, 0.07, 1.13), GOLD, scale=(1, 1, 0.7), seg=12, rings=8)
    for s in (-1, 1):
        bx(P, "pot_ear_%d" % s, (0.03, 0.055, 0.02), (-0.75 + s * 0.128, 0.07, 1.045), GOLD, 0.007)
    # saucepan with soup + handle
    cy(P, "pan_body", 0.10, 0.075, (-0.41, 0.07, 0.9625), BLK, 24, bevel=0.01)
    cy(P, "pan_soup", 0.088, 0.008, (-0.41, 0.07, 1.0), "MAT_FoodOrange", 22)
    tb(P, "pan_handle", (-0.315, 0.07, 0.995), (-0.19, 0.035, 1.02), 0.013, "MAT_BlackGloss", 10)
    sp(P, "pan_hcap", 0.016, (-0.185, 0.034, 1.021), GOLD, seg=10, rings=6)
    # espresso machine
    ex, ey = 1.22, 0.06
    bx(P, "cm_body", (0.30, 0.32, 0.36), (ex, ey, 1.09), BLK, 0.02, seg=3)
    bx(P, "cm_top", (0.32, 0.34, 0.018), (ex, ey, 1.279), GOLD, 0.005)
    bx(P, "cm_head", (0.20, 0.09, 0.07), (ex, ey - 0.175, 1.21), "MAT_Silver", 0.012)
    cy(P, "cm_basket", 0.04, 0.03, (ex, ey - 0.20, 1.165), "MAT_Silver", 16, bevel=0.005)
    tb(P, "cm_pf", (ex, ey - 0.22, 1.152), (ex, ey - 0.31, 1.132), 0.014, "MAT_BlackGloss", 10)
    bx(P, "cm_tray", (0.30, 0.17, 0.028), (ex, ey - 0.17, 0.924), "MAT_Silver", 0.007)
    for k in range(4):
        bx(P, "cm_grid_%d" % k, (0.25, 0.010, 0.006), (ex, ey - 0.225 + k * 0.036, 0.941), BLK, 0.002)
    cy(P, "cm_cup", 0.034, 0.055, (ex, ey - 0.17, 0.983), "MAT_WhiteGloss", 18, bevel=0.006)
    tr(P, "cm_cuph", 0.020, 0.005, (ex + 0.04, ey - 0.17, 0.985), "MAT_WhiteGloss", rot=(PI / 2, 0, 0), sm=14, sn=6)
    cy(P, "cm_coffee", 0.029, 0.004, (ex, ey - 0.17, 1.012), "MAT_FoodChoc", 16)
    tb(P, "cm_wand", (ex + 0.15, ey - 0.10, 1.21), (ex + 0.16, ey - 0.19, 1.05), 0.008, "MAT_Silver", 8)
    cy(P, "cm_gauge", 0.03, 0.016, (ex + 0.10, ey - 0.158, 1.245), GOLD, 18, rot=(PI / 2, 0, 0), bevel=0.004)
    cy(P, "cm_gface", 0.023, 0.006, (ex + 0.10, ey - 0.168, 1.245), "MAT_WhiteMatte", 16, rot=(PI / 2, 0, 0))
    bx(P, "cm_steam_knob", (0.028, 0.028, 0.028), (ex - 0.158, ey - 0.06, 1.21), GOLD, 0.007, rot=(0, PI / 4, 0))
    # spice jars on counter
    for i, (jx, jy, jm) in enumerate(((0.03, -0.20, "MAT_FoodRed"), (0.13, -0.165, "MAT_FoodYellow"), (0.23, -0.21, "MAT_FoodGreen"))):
        cy(P, "jar_%d" % i, 0.034, 0.105, (jx, jy, 0.9625), "MAT_Glass", 16)
        cy(P, "jar_c%d" % i, 0.028, 0.065, (jx, jy, 0.95), jm, 14)
        cy(P, "jar_lid%d" % i, 0.036, 0.026, (jx, jy, 1.028), WOOD, 16, bevel=0.006)
        sp(P, "jar_knob%d" % i, 0.012, (jx, jy, 1.047), GOLD, seg=10, rings=6)
    # backsplash shelf with herb pot + oil bottles
    bx(P, "sh_shelf", (0.70, 0.11, 0.026), (-1.25, 0.275, 1.14), WOOD, 0.008)
    for s in (-1, 1):
        tb(P, "sh_br_%d" % s, (-1.25 + s * 0.28, 0.315, 1.08), (-1.25 + s * 0.28, 0.255, 1.128), 0.010, GOLD, 8)
    cy(P, "sh_pot", 0.055, 0.085, (-1.42, 0.285, 1.196), "MAT_Ceramic", 18, bevel=0.008)
    cy(P, "sh_soil", 0.048, 0.01, (-1.42, 0.285, 1.238), "MAT_Soil", 16)
    for i in range(7):
        az = i * 0.9 + 0.3
        el = 0.85 + 0.12 * math.sin(i * 1.7)
        leaflet("sh_leaf_%d" % i, (-1.42, 0.285, 1.235), az, el, 0.09 + 0.02 * (i % 3), 0.034,
                ("MAT_PoolLeafFresh", "MAT_LeafGreen", "MAT_PoolLeafMid")[i % 3], droop=0.45, fold=0.35, th=0.005)
        P.append(bpy.data.objects["sh_leaf_%d" % i])
    for i, (bx_, by_) in enumerate(((-1.12, 0.28), (-1.03, 0.275))):
        P.append(C.loft("sh_oil_%d" % i, [(0.0, 0.030, 0.030), (0.02, 0.034, 0.034), (0.11, 0.034, 0.034), (0.15, 0.015, 0.015),
                                          (0.185, 0.014, 0.014)], "MAT_GlassBottle", segments=14, loc=(bx_, by_, 1.153)))
        cy(P, "sh_oilcap_%d" % i, 0.016, 0.028, (bx_, by_, 1.35), GOLD, 12, bevel=0.004)
    return finish(key, P, export)

def _cabana_shell(P):
    WH, GOLD, SHEER = "MAT_WhiteMatte", "MAT_GoldBrushed", "MAT_CurtainSheer"
    px_, py_ = 1.63, 1.23
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * px_, sy * py_
            bx(P, "cab_post_%d%d" % (sx, sy), (0.11, 0.11, 2.42), (x, y, 1.21), WH, 0.018)
            bx(P, "cab_plinth_%d%d" % (sx, sy), (0.14, 0.14, 0.12), (x, y, 0.06), WH, 0.024, seg=3)
            bx(P, "cab_colb_%d%d" % (sx, sy), (0.126, 0.126, 0.022), (x, y, 0.135), GOLD, 0.006)
            bx(P, "cab_colt_%d%d" % (sx, sy), (0.126, 0.126, 0.022), (x, y, 2.385), GOLD, 0.006)
    for sy in (-1, 1):
        bx(P, "cab_beamx_%d" % sy, (3.40, 0.12, 0.14), (0, sy * py_, 2.49), WH, 0.016)
    for sx in (-1, 1):
        bx(P, "cab_beamy_%d" % sx, (0.12, 2.46, 0.14), (sx * px_, 0, 2.49), WH, 0.016)
    bx(P, "cab_shade", (3.0, 2.1, 0.022), (0, 0, 2.575), "MAT_CanvasWhite", 0.005)
    for i in range(13):
        bx(P, "cab_slat_%d" % i, (0.065, 2.52, 0.06), (-1.5 + i * 0.25, 0, 2.615), WH, 0.012)
    # gathered sheer curtains at the four posts, tied at z=1.05
    for sx in (-1, 1):
        for sy in (-1, 1):
            cbx, cby = sx * 1.52, sy * 1.12
            rings = [(0.03, 0.150, cbx, cby), (0.25, 0.138, cbx, cby), (0.55, 0.122, cbx - sx * 0.02, cby - sy * 0.02),
                     (0.85, 0.098, cbx - sx * 0.015, cby - sy * 0.015), (1.00, 0.070, cbx, cby), (1.10, 0.084, cbx, cby),
                     (1.35, 0.110, cbx - sx * 0.01, cby - sy * 0.01), (1.70, 0.130, cbx, cby), (2.02, 0.138, cbx, cby),
                     (2.28, 0.130, cbx, cby), (2.42, 0.118, cbx, cby)]
            P.append(pleat_loft("cab_curt_%d%d" % (sx, sy), rings, SHEER, folds=6, amp=0.17, seg=28, phase=0.5 * (sx + sy)))
            tr(P, "cab_tie_%d%d" % (sx, sy), 0.088, 0.015, (cbx, cby, 1.05), GOLD, sm=22, sn=8)
            sp(P, "cab_tassel_%d%d" % (sx, sy), 0.028, (cbx - sx * 0.085, cby - sy * 0.085, 0.985), GOLD, scale=(1, 1, 1.25), seg=12, rings=8)
    # warm festoon bulbs along front and back beams
    for sy in (-1, 1):
        for i in range(7):
            bxp = -1.2 + i * 0.4
            cy(P, "cab_sock_%d_%d" % (sy, i), 0.016, 0.042, (bxp, sy * py_, 2.405), GOLD, 10)
            sp(P, "cab_bulb_%d_%d" % (sy, i), 0.034, (bxp, sy * py_, 2.352), "MAT_LampShade", scale=(1, 1, 1.15), seg=14, rings=8)
    # bed platform on gold legs, mattress, sheet, topper, headboard
    for sx in (-1, 1):
        for sy in (-1, 1):
            cy(P, "cab_leg_%d%d" % (sx, sy), 0.042, 0.28, (sx * 1.16, sy * 0.82, 0.14), GOLD, 16, bevel=0.006)
            cy(P, "cab_foot_%d%d" % (sx, sy), 0.056, 0.018, (sx * 1.16, sy * 0.82, 0.009), GOLD, 16, bevel=0.005)
    bx(P, "cab_plat", (2.56, 1.96, 0.16), (0, 0, 0.36), WH, 0.03, seg=3)
    bx(P, "cab_platband", (2.585, 1.985, 0.024), (0, 0, 0.295), GOLD, 0.007)
    bx(P, "cab_matt", (2.44, 1.84, 0.26), (0, -0.05, 0.57), "MAT_FabricCream", 0.105, seg=4)
    bx(P, "cab_sheet", (2.465, 1.865, 0.06), (0, -0.05, 0.492), "MAT_TowelWhite", 0.026, seg=3)
    bx(P, "cab_topper", (2.36, 1.74, 0.055), (0, -0.06, 0.7275), "MAT_FabricCream", 0.025, seg=3)
    bx(P, "cab_head", (2.20, 0.09, 0.60), (0, 0.86, 1.0), "MAT_FabricBeige", 0.045, seg=3)
    for i in range(5):
        sp(P, "cab_headbtn_%d" % i, 0.018, (-0.80 + i * 0.40, 0.812, 1.11), GOLD, scale=(1, 0.55, 1), seg=10, rings=6)


def _pil(P, name, size, loc, mat, rot=(0, 0, 0), but=None, seg=3, rnd=False):
    if rnd:
        P.append(C.sphere(name, size[0] * 0.5, loc, mat, scale=(1.0, 0.42, 1.0), rot=rot, seg=20, rings=12))
    else:
        bx(P, name, size, loc, mat, bevel=min(size) * 0.44, seg=seg, rot=rot)
    if but:
        R = Euler(rot, 'XYZ').to_matrix()
        p = V(loc) + R @ V((0, -size[1] * 0.5 - 0.002, 0))
        sp(P, name + "_btn", 0.022, tuple(p), but, scale=(1, 0.6, 1), rot=(rot[0], rot[1], rot[2]), seg=12, rings=6)

def _cabana_dress(P):
    GOLD = "MAT_GoldBrushed"
    # sleeping pillows leaning on headboard
    _pil(P, "cab_sp1", (0.64, 0.17, 0.42), (-0.55, 0.68, 0.955), "MAT_TowelWhite", rot=(-0.32, 0, 0.04))
    _pil(P, "cab_sp2", (0.64, 0.17, 0.42), (0.55, 0.68, 0.955), "MAT_TowelWhite", rot=(-0.32, 0, -0.05))
    # decorative cushions
    _pil(P, "cab_coral", (0.46, 0.17, 0.46), (-0.80, 0.46, 0.945), "MAT_FabricCoral", rot=(-0.42, 0, 0.22), but=GOLD)
    _pil(P, "cab_teal", (0.44, 0.16, 0.44), (0.78, 0.44, 0.94), "MAT_FabricTeal", rot=(-0.45, 0, -0.24), but=GOLD)
    _pil(P, "cab_stripe", (0.42, 0.15, 0.42), (0.38, 0.56, 0.935), "MAT_FabricStripe", rot=(-0.52, 0, 0.12), but=GOLD)
    _pil(P, "cab_lumb", (0.52, 0.15, 0.30), (-0.34, 0.58, 0.885), "MAT_FabricYellow", rot=(-0.50, 0, -0.08))
    _pil(P, "cab_round", (0.33, 0.14, 0.33), (-0.05, 0.40, 0.90), "MAT_FabricVelvetRose", rot=(-0.42, 0, 0.15), rnd=True)
    _pil(P, "cab_sage", (0.36, 0.14, 0.36), (0.14, 0.22, 0.89), "MAT_FabricSage", rot=(-0.35, 0, 0.30), but=GOLD)
    # teal throw draped over the foot of the mattress
    bx(P, "cab_throw", (1.30, 0.58, 0.05), (0.05, -0.665, 0.777), "MAT_FabricTeal", 0.022, seg=3, rot=(0.025, 0, 0.015))
    bx(P, "cab_throw_d", (1.30, 0.05, 0.35), (0.05, -0.987, 0.605), "MAT_FabricTeal", 0.022, seg=3)
    cy(P, "cab_throw_fold", 0.036, 1.30, (0.05, -0.968, 0.765), "MAT_FabricTeal", 16, rot=(0, PI / 2, 0), bevel=0.01)
    bx(P, "cab_throw_st", (1.304, 0.056, 0.05), (0.05, -0.987, 0.52), "MAT_TowelWhite", 0.016)
    # gold tray with champagne + coupes
    tx, ty, tz = 0.62, -0.16, 0.777
    bx(P, "cab_tray", (0.48, 0.34, 0.022), (tx, ty, 0.766), GOLD, 0.014)
    for sy in (-1, 1):
        bx(P, "cab_tray_rx%d" % sy, (0.48, 0.016, 0.032), (tx, ty + sy * 0.162, 0.778), GOLD, 0.006)
    for sx in (-1, 1):
        bx(P, "cab_tray_ry%d" % sx, (0.016, 0.31, 0.032), (tx + sx * 0.232, ty, 0.778), GOLD, 0.006)
    bx_ = tx - 0.13
    by_ = ty + 0.07
    P.append(C.loft("cab_chamb", [(0.0, 0.045, 0.045), (0.03, 0.048, 0.048), (0.16, 0.048, 0.048), (0.20, 0.032, 0.032),
                                  (0.235, 0.017, 0.017), (0.29, 0.016, 0.016)], "MAT_GlassBottle", segments=16, loc=(bx_, by_, tz)))
    cy(P, "cab_chamb_foil", 0.019, 0.07, (bx_, by_, tz + 0.258), GOLD, 12, bevel=0.004)
    cy(P, "cab_chamb_label", 0.0495, 0.075, (bx_, by_, tz + 0.092), "MAT_Paper", 16)
    for i, (gx, gy) in enumerate(((tx + 0.05, ty - 0.055), (tx + 0.15, ty + 0.045))):
        cy(P, "cab_cp_base%d" % i, 0.036, 0.008, (gx, gy, tz + 0.004), "MAT_Glass", 16)
        cy(P, "cab_cp_stem%d" % i, 0.006, 0.075, (gx, gy, tz + 0.045), "MAT_Glass", 8)
        P.append(C.loft("cab_cp_bowl%d" % i, [(0.0, 0.012, 0.012), (0.02, 0.042, 0.042), (0.045, 0.050, 0.050),
                                              (0.07, 0.052, 0.052)], "MAT_Glass", segments=18, loc=(gx, gy, tz + 0.082)))
        P.append(C.loft("cab_cp_wine%d" % i, [(0.0, 0.010, 0.010), (0.02, 0.038, 0.038), (0.040, 0.045, 0.045)],
                        "MAT_Champagne", segments=16, loc=(gx, gy, tz + 0.083)))
    # gold pedestal side table with bud vase and candle
    sx_, sy_ = 1.22, -1.12
    cy(P, "cab_tb_base", 0.13, 0.024, (sx_, sy_, 0.012), GOLD, 24, bevel=0.007)
    cy(P, "cab_tb_stem", 0.022, 0.47, (sx_, sy_, 0.257), GOLD, 16, bevel=0.004)
    sp(P, "cab_tb_knob", 0.048, (sx_, sy_, 0.31), GOLD, scale=(1, 1, 0.6), seg=16, rings=10)
    cy(P, "cab_tb_top", 0.17, 0.026, (sx_, sy_, 0.512), GOLD, 28, bevel=0.008)
    zt2 = 0.525
    P.append(C.loft("cab_vase", [(0.0, 0.040, 0.040), (0.02, 0.056, 0.056), (0.07, 0.050, 0.050), (0.11, 0.026, 0.026),
                                 (0.14, 0.023, 0.023)], "MAT_WhiteGloss", segments=18, loc=(sx_ - 0.06, sy_ + 0.04, zt2)))
    for i, (az, el, ln, ww, mm) in enumerate(((-0.7, 1.12, 0.21, 0.075, "MAT_LeafGreen"), (2.3, 0.98, 0.17, 0.07, "MAT_PoolLeafMid"),
                                              (4.1, 1.22, 0.18, 0.068, "MAT_PoolLeafDeep"))):
        P.append(leaflet("cab_vleaf_%d" % i, (sx_ - 0.06, sy_ + 0.04, zt2 + 0.125), az, el, ln, ww, mm, droop=0.42, fold=0.34, th=0.007))
    cy(P, "cab_cnd_hold", 0.036, 0.05, (sx_ + 0.075, sy_ - 0.05, zt2 + 0.025), GOLD, 18, bevel=0.008)
    cy(P, "cab_candle", 0.027, 0.10, (sx_ + 0.075, sy_ - 0.05, zt2 + 0.10), "MAT_Candle", 16, bevel=0.006)
    sp(P, "cab_flame", 0.012, (sx_ + 0.075, sy_ - 0.05, zt2 + 0.168), "MAT_LEDWarm", scale=(1, 1, 1.9), seg=10, rings=6)


def build_cabana(key="cabana", export=True):
    P = []
    bx(P, "cab_root", (0.2, 0.2, 0.02), (0, 0, 0.01), "MAT_WhiteMatte", 0.0)
    _cabana_shell(P)
    _cabana_dress(P)
    P.pop(0)  # drop dummy root helper box
    return finish(key, P, export)

def build_sun_lounger(key="sun_lounger", export=True):
    P = []
    TE, GOLD, CR = "MAT_WoodTeak", "MAT_GoldBrushed", "MAT_FabricCream"
    # teak frame: side rails, legs, stretchers, slats
    for sy in (-1, 1):
        bx(P, "sl_rail_%d" % sy, (1.46, 0.06, 0.075), (0.235, sy * 0.355, 0.235), TE, 0.014)
        bx(P, "sl_stretch_%d" % sy, (0.86, 0.05, 0.045), (0.235, sy * 0.355, 0.062), TE, 0.01)
        for lx in (-0.46, 0.36, 0.93):
            bx(P, "sl_leg_%d_%d" % (sy, int(lx * 100)), (0.07, 0.07, 0.20), (lx, sy * 0.355, 0.10), TE, 0.012)
    for lx in (-0.46, 0.93):
        bx(P, "sl_cross_%d" % int(lx * 100), (0.05, 0.62, 0.045), (lx, 0, 0.062), TE, 0.01)
    for i, sx_ in enumerate((-0.38, -0.14, 0.10, 0.34, 0.58, 0.82)):
        bx(P, "sl_slat_%d" % i, (0.075, 0.62, 0.022), (sx_, 0, 0.262), TE, 0.006)
    # seat cushion + piping
    bx(P, "sl_seat", (1.40, 0.69, 0.145), (0.23, 0, 0.3475), CR, 0.058, seg=3)
    for sy in (-1, 1):
        bx(P, "sl_pipe_y%d" % sy, (1.39, 0.016, 0.014), (0.23, sy * 0.346, 0.352), "MAT_FabricBeige", 0.005)
    for sx_ in (-0.47, 0.93):
        bx(P, "sl_pipe_x%d" % int(sx_ * 100), (0.016, 0.675, 0.014), (sx_, 0, 0.352), "MAT_FabricBeige", 0.005)
    # gold hinge rod
    cy(P, "sl_hinge", 0.028, 0.79, (-0.50, 0, 0.295), GOLD, 18, rot=(PI / 2, 0, 0), bevel=0.006)
    # raised backrest (tilt 0.60 rad about Y)
    th = 0.60
    bx(P, "sl_bboard", (0.62, 0.69, 0.045), (-0.7476, 0, 0.4694), TE, 0.014, rot=(0, th, 0))
    bx(P, "sl_back", (0.60, 0.69, 0.13), (-0.7038, 0, 0.5511), CR, 0.055, seg=3, rot=(0, th, 0))
    cy(P, "sl_bolster", 0.085, 0.48, (-0.5471, 0, 0.5322), "MAT_FabricTeal", 20, rot=(PI / 2, th, 0), bevel=0.03, seg=3)
    for sy in (-1, 1):
        tb(P, "sl_arm_%d" % sy, (-0.50, sy * 0.364, 0.255), (-0.70, sy * 0.364, 0.455), 0.018, TE, 10)
        sp(P, "sl_armcap1_%d" % sy, 0.025, (-0.50, sy * 0.364, 0.255), GOLD, seg=12, rings=8)
        sp(P, "sl_armcap2_%d" % sy, 0.025, (-0.70, sy * 0.364, 0.455), GOLD, seg=12, rings=8)
        tb(P, "sl_rearleg_%d" % sy, (-0.87, sy * 0.33, 0.01), (-0.81, sy * 0.33, 0.478), 0.024, TE, 12)
        cy(P, "sl_rearfoot_%d" % sy, 0.030, 0.014, (-0.87, sy * 0.33, 0.007), GOLD, 14, bevel=0.004)
    # rolled coral towel with bands
    cy(P, "sl_towel", 0.072, 0.46, (0.70, 0, 0.492), "MAT_FabricCoral", 22, rot=(PI / 2, 0, 0), bevel=0.026, seg=3)
    for sy in (-1, 1):
        cy(P, "sl_towel_end%d" % sy, 0.055, 0.012, (0.70, sy * 0.231, 0.492), "MAT_FabricBlush", 18, rot=(PI / 2, 0, 0), bevel=0.003)
    for sy, yy in ((1, 0.11), (-1, -0.11)):
        cy(P, "sl_towel_b%d" % sy, 0.0755, 0.05, (0.70, yy, 0.492), "MAT_FabricCream", 22, rot=(PI / 2, 0, 0), bevel=0.006)
    # gold tray with drinks
    tx, ty = 0.22, 0.10
    bx(P, "sl_tray", (0.34, 0.24, 0.018), (tx, ty, 0.429), GOLD, 0.012)
    for sy in (-1, 1):
        bx(P, "sl_tray_y%d" % sy, (0.34, 0.012, 0.026), (tx, ty + sy * 0.116, 0.437), GOLD, 0.005)
    for sx in (-1, 1):
        bx(P, "sl_tray_x%d" % sx, (0.012, 0.224, 0.026), (tx + sx * 0.166, ty, 0.437), GOLD, 0.005)
    cy(P, "sl_juice", 0.033, 0.10, (tx - 0.06, ty + 0.03, 0.488), "MAT_GlassFrost", 18, bevel=0.006)
    cy(P, "sl_juice_in", 0.029, 0.07, (tx - 0.06, ty + 0.03, 0.478), "MAT_FoodOrange", 16)
    tb(P, "sl_straw", (tx - 0.066, ty + 0.024, 0.46), (tx - 0.09, ty + 0.0, 0.565), 0.004, GOLD, 6)
    gx, gy = tx + 0.07, ty - 0.03
    cy(P, "sl_cp_base", 0.030, 0.007, (gx, gy, 0.4415), "MAT_Glass", 16)
    cy(P, "sl_cp_stem", 0.005, 0.065, (gx, gy, 0.477), "MAT_Glass", 8)
    P.append(C.loft("sl_cp_bowl", [(0.0, 0.011, 0.011), (0.018, 0.038, 0.038), (0.04, 0.045, 0.045), (0.062, 0.047, 0.047)],
                    "MAT_Glass", segments=18, loc=(gx, gy, 0.505)))
    P.append(C.loft("sl_cp_wine", [(0.0, 0.009, 0.009), (0.018, 0.034, 0.034), (0.035, 0.040, 0.040)],
                    "MAT_Champagne", segments=16, loc=(gx, gy, 0.506)))
    # magazine
    bx(P, "sl_mag", (0.24, 0.32, 0.012), (-0.14, -0.16, 0.427), "MAT_FabricTeal", 0.005, rot=(0, 0, 0.22))
    bx(P, "sl_mag_pg", (0.23, 0.31, 0.008), (-0.132, -0.154, 0.431), "MAT_Paper", 0.003, rot=(0, 0, 0.30))
    return finish(key, P, export)


def build_beach_umbrella(key="beach_umbrella", export=True):
    P = []
    GOLD = "MAT_GoldBrushed"
    cy(P, "um_base", 0.30, 0.05, (0, 0, 0.025), "MAT_TEX_concrete_floor", 32, bevel=0.012)
    cy(P, "um_weight", 0.21, 0.11, (0, 0, 0.10), "MAT_TEX_stone_slate", 28, bevel=0.022, seg=3)
    cy(P, "um_collar", 0.062, 0.10, (0, 0, 0.195), GOLD, 20, bevel=0.014, seg=3)
    cy(P, "um_pole", 0.028, 2.26, (0, 0, 1.33), GOLD, 18, bevel=0.004)
    for i, zz in enumerate((0.95, 1.72)):
        cy(P, "um_ring_%d" % i, 0.036, 0.03, (0, 0, zz), GOLD, 18, bevel=0.006)
    cy(P, "um_runner", 0.055, 0.075, (0, 0, 2.34), GOLD, 18, bevel=0.01)
    cy(P, "um_hub", 0.078, 0.10, (0, 0, 2.44), GOLD, 20, bevel=0.014, seg=3)
    sp(P, "um_finial", 0.048, (0, 0, 2.525), GOLD, scale=(1, 1, 0.9), seg=16, rings=10)
    cy(P, "um_tip", 0.020, 0.06, (0, 0, 2.568), GOLD, 14, r2=0.004, bevel=0.002)

    def pnt(t, u, k, flap=0.0):
        a = (k - 0.5 + u) * (2 * PI / 8)
        r = 0.045 + 1.13 * t + 0.022 * math.sin(PI * u) * t ** 3 - 0.012 * flap
        z = 2.455 - 0.36 * t ** 1.08 - 0.028 * math.sin(PI * t) - 0.075 * math.sin(PI * u) * t ** 4
        if flap:
            z -= 0.105 + 0.022 * math.sin(PI * u)
        return (r * math.cos(a), r * math.sin(a), z)

    ts = (0.0, 0.10, 0.24, 0.40, 0.57, 0.74, 0.88, 0.97, 1.0)
    us = [j / 8.0 for j in range(9)]
    for k in range(8):
        rows = [[pnt(t, u, k) for u in us] for t in ts]
        rows.append([pnt(1.0, u, k, flap=1.0) for u in us])
        mat = "MAT_FabricCoral" if k % 2 == 0 else "MAT_FabricCream"
        P.append(slab("um_panel_%d" % k, rows, 0.02, mat))
    for k in range(8):
        a = (k - 0.5) * (2 * PI / 8)
        ca, sa = math.cos(a), math.sin(a)
        tb(P, "um_rib_%d" % k, (0.06 * ca, 0.06 * sa, 2.40), (1.16 * ca, 1.16 * sa, 2.098), 0.010, GOLD, 8)
        tb(P, "um_str_%d" % k, (0.05 * ca, 0.05 * sa, 2.36), (0.62 * ca, 0.62 * sa, 2.252), 0.008, GOLD, 8)
        sp(P, "um_ribtip_%d" % k, 0.019, (1.175 * ca, 1.175 * sa, 2.086), GOLD, seg=10, rings=6)
    return finish(key, P, export)

def build_outdoor_shower(key="outdoor_shower", export=True):
    P = []
    GOLD, BLK, TE = "MAT_GoldBrushed", "MAT_BlackMetal", "MAT_WoodTeak"
    for sy in (-1, 1):
        bx(P, "osh_runner_%d" % sy, (0.86, 0.055, 0.035), (0, sy * 0.29, 0.0175), "MAT_WoodDark", 0.006)
    for i in range(7):
        bx(P, "osh_slat_%d" % i, (0.86, 0.10, 0.036), (0, -0.36 + i * 0.12, 0.053), TE, 0.009)
    # post + base + gold bands
    bx(P, "osh_plate", (0.15, 0.15, 0.03), (0, 0.34, 0.086), BLK, 0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cy(P, "osh_bolt_%d%d" % (sx, sy), 0.010, 0.014, (sx * 0.058, 0.34 + sy * 0.058, 0.105), GOLD, 8)
    bx(P, "osh_post", (0.09, 0.09, 2.26), (0, 0.34, 1.20), BLK, 0.016)
    bx(P, "osh_cap", (0.11, 0.11, 0.025), (0, 0.34, 2.342), GOLD, 0.008)
    for i, zz in enumerate((0.20, 1.46)):
        bx(P, "osh_band_%d" % i, (0.098, 0.098, 0.024), (0, 0.34, zz), GOLD, 0.006)
    # overhead arm + round rain head
    sweep("osh_arm", [(0, 0.34, 2.16), (0, 0.34, 2.27), (0, 0.30, 2.325), (0, 0.20, 2.335), (0, 0.10, 2.31),
                      (0, 0.02, 2.265), (0, -0.02, 2.22)], 0.024, GOLD, sides=12)
    sp(P, "osh_joint", 0.036, (0, -0.02, 2.215), GOLD, seg=14, rings=10)
    cy(P, "osh_head", 0.20, 0.032, (0, -0.04, 2.175), GOLD, 32, bevel=0.010)
    cy(P, "osh_face", 0.172, 0.014, (0, -0.04, 2.156), BLK, 32, bevel=0.004)
    cy(P, "osh_face_c", 0.032, 0.010, (0, -0.04, 2.146), GOLD, 16, bevel=0.003)
    for k in range(8):
        a = 2 * PI * k / 8
        sp(P, "osh_noz_o%d" % k, 0.011, (0.125 * math.cos(a), -0.04 + 0.125 * math.sin(a), 2.147), GOLD, scale=(1, 1, 0.7), seg=8, rings=6)
    for k in range(6):
        a = 2 * PI * k / 6 + 0.3
        sp(P, "osh_noz_i%d" % k, 0.011, (0.062 * math.cos(a), -0.04 + 0.062 * math.sin(a), 2.147), GOLD, scale=(1, 1, 0.7), seg=8, rings=6)
    # gold mixer valve with lever
    cy(P, "osh_escut", 0.082, 0.022, (0, 0.288, 0.95), GOLD, 24, rot=(PI / 2, 0, 0), bevel=0.006)
    cy(P, "osh_valve", 0.068, 0.055, (0, 0.30, 0.95), GOLD, 24, rot=(PI / 2, 0, 0), bevel=0.012, seg=3)
    tb(P, "osh_lever", (0, 0.27, 0.95), (0.045, 0.255, 1.05), 0.014, GOLD, 10)
    sp(P, "osh_leverknob", 0.024, (0.045, 0.255, 1.05), GOLD, seg=12, rings=8)
    sp(P, "osh_hot", 0.009, (-0.052, 0.276, 1.008), "MAT_NeonRed", seg=8, rings=6)
    sp(P, "osh_cold", 0.009, (0.052, 0.276, 1.008), "MAT_NeonBlue", seg=8, rings=6)
    # slide bar + hand shower + hose
    tb(P, "osh_slide", (0.23, 0.315, 1.18), (0.23, 0.315, 1.86), 0.012, GOLD, 10)
    for zz in (1.24, 1.80):
        tb(P, "osh_sbr_%d" % int(zz * 100), (0.045, 0.33, zz), (0.23, 0.315, zz), 0.010, GOLD, 8)
    bx(P, "osh_clamp", (0.052, 0.052, 0.032), (0.23, 0.29, 1.70), GOLD, 0.010)
    tb(P, "osh_hshandle", (0.23, 0.30, 1.50), (0.23, 0.272, 1.70), 0.019, GOLD, 12, bevel=0.004)
    bx(P, "osh_hshead", (0.080, 0.030, 0.14), (0.23, 0.262, 1.775), GOLD, 0.013, seg=3, rot=(-0.18, 0, 0))
    bx(P, "osh_hsface", (0.062, 0.012, 0.105), (0.23, 0.248, 1.778), BLK, 0.004, rot=(-0.18, 0, 0))
    for dx in (-0.018, 0.0, 0.018):
        for dz in (-0.030, 0.0, 0.030):
            sp(P, "osh_hsnoz_%d_%d" % (int(dx * 1000), int(dz * 1000)), 0.0075, (0.23 + dx, 0.242 + dz * 0.179, 1.778 + dz * 0.984), GOLD, seg=8, rings=6)
    cy(P, "osh_hconn", 0.018, 0.04, (0.23, 0.303, 1.492), GOLD, 12, rot=(0.14, 0, 0), bevel=0.004)
    sweep("osh_hose", [(0.23, 0.305, 1.49), (0.238, 0.35, 1.40), (0.26, 0.405, 1.20), (0.27, 0.44, 0.95), (0.24, 0.445, 0.72),
                       (0.17, 0.425, 0.55), (0.08, 0.39, 0.47), (0.02, 0.35, 0.50), (0.0, 0.325, 0.62), (0.0, 0.31, 0.78),
                       (0.0, 0.30, 0.875)], 0.012, "MAT_Silver", sides=8)
    cy(P, "osh_vconn", 0.020, 0.04, (0.0, 0.30, 0.885), GOLD, 12, bevel=0.004)
    # teak shelf with toiletries
    bx(P, "osh_shelf", (0.38, 0.16, 0.026), (0, 0.235, 1.27), TE, 0.008)
    for sx in (-1, 1):
        tb(P, "osh_shen_%d" % sx, (sx * 0.14, 0.295, 1.20), (sx * 0.14, 0.175, 1.257), 0.009, GOLD, 8)
    zs = 1.283
    cy(P, "osh_b1", 0.036, 0.17, (-0.115, 0.235, zs + 0.085), "MAT_PlasticMint", 18, bevel=0.008)
    cy(P, "osh_b1_lbl", 0.037, 0.06, (-0.115, 0.235, zs + 0.075), "MAT_Paper", 18)
    cy(P, "osh_b1_neck", 0.012, 0.03, (-0.115, 0.235, zs + 0.185), GOLD, 10)
    bx(P, "osh_b1_pump", (0.05, 0.018, 0.016), (-0.10, 0.235, zs + 0.208), GOLD, 0.005)
    bx(P, "osh_b1_noz", (0.016, 0.014, 0.012), (-0.078, 0.228, zs + 0.202), GOLD, 0.004)
    cy(P, "osh_b2", 0.031, 0.135, (0.0, 0.235, zs + 0.0675), "MAT_PlasticWhite", 18, bevel=0.008)
    cy(P, "osh_b2_cap", 0.024, 0.035, (0.0, 0.235, zs + 0.152), "MAT_FabricCoral", 14, bevel=0.006)
    cy(P, "osh_b3", 0.030, 0.065, (0.105, 0.235, zs + 0.0325), "MAT_GlassFrost", 16, bevel=0.006)
    cy(P, "osh_b3_lid", 0.032, 0.020, (0.105, 0.235, zs + 0.075), "MAT_WoodOak", 16, bevel=0.005)
    # rolled towel on the slats
    cy(P, "osh_towel", 0.05, 0.28, (-0.25, -0.20, 0.121), "MAT_TowelWhite", 18, rot=(PI / 2, 0, 0), bevel=0.018)
    cy(P, "osh_towel_b", 0.053, 0.04, (-0.25, -0.20, 0.121), "MAT_FabricCoral", 18, rot=(PI / 2, 0, 0), bevel=0.006)
    return finish(key, P, export)


def build_pool_float_ring(key="pool_float_ring", export=True):
    P = []
    R, rr, rh, zc = 0.435, 0.138, 0.134, 0.140
    n = 16
    mats = ["MAT_PoolCoralGloss", "MAT_PoolWhiteGloss", "MAT_PoolCoralGloss", "MAT_PoolGoldGloss"]
    for k in range(n):
        a0 = 2 * PI * k / n - 0.020
        a1 = 2 * PI * (k + 1) / n + 0.020
        steps, minor = 5, 10
        verts, faces = [], []
        for i in range(steps + 1):
            f = i / steps
            a = a0 + (a1 - a0) * f
            bg = 1.0 + 0.05 * math.sin(PI * f)
            for j in range(minor):
                b = 2 * PI * j / minor
                rad = R + rr * bg * math.cos(b)
                verts.append((rad * math.cos(a), rad * math.sin(a), zc + rh * bg * math.sin(b)))
        c0 = len(verts); verts.append((R * math.cos(a0), R * math.sin(a0), zc))
        c1 = len(verts); verts.append((R * math.cos(a1), R * math.sin(a1), zc))
        for i in range(steps):
            for j in range(minor):
                nj = (j + 1) % minor
                faces.append((i * minor + j, i * minor + nj, (i + 1) * minor + nj, (i + 1) * minor + j))
        for j in range(minor):
            nj = (j + 1) % minor
            faces.append((c0, nj, j))
            faces.append((c1, steps * minor + j, steps * minor + nj))
        P.append(raw("ring_seg_%d" % k, verts, faces, mats[k % 4]))
    # inflation valve on top
    va = 2 * PI * 2.5 / n
    vx, vy = (R + rr * 1.045) * math.cos(va), (R + rr * 1.045) * math.sin(va)
    cy(P, "ring_valve", 0.028, 0.028, (vx, vy, 0.281), "MAT_PoolWhiteGloss", 16, bevel=0.006)
    cy(P, "ring_valvecap", 0.031, 0.012, (vx, vy, 0.300), "MAT_PoolGoldGloss", 16, bevel=0.004)
    tr(P, "ring_valve_ring", 0.034, 0.006, (vx, vy, 0.273), "MAT_PoolCoralGloss", sm=18, sn=6)
    return finish(key, P, export)

def build_pool_float_flamingo(key="pool_float_flamingo", export=True):
    P = []
    PK, WING = "MAT_PoolPinkGloss", "MAT_PoolPinkWing"
    # elliptical inflatable ring body
    Rxc, Ryc, cy0, rrad, rvert, zc = 0.38, 0.26, 0.04, 0.15, 0.16, 0.165
    nm, nn = 32, 14
    verts, faces = [], []
    for i in range(nm):
        a = 2 * PI * i / nm
        nx, ny = math.cos(a) / Rxc, math.sin(a) / Ryc
        nl = math.hypot(nx, ny); nx, ny = nx / nl, ny / nl
        cx, cyc = Rxc * math.cos(a), cy0 + Ryc * math.sin(a)
        for j in range(nn):
            b = 2 * PI * j / nn
            verts.append((cx + nx * rrad * math.cos(b), cyc + ny * rrad * math.cos(b), zc + rvert * math.sin(b)))
    for i in range(nm):
        ni = (i + 1) % nm
        for j in range(nn):
            nj = (j + 1) % nn
            faces.append((i * nn + j, ni * nn + j, ni * nn + nj, i * nn + nj))
    P.append(raw("fl_body", verts, faces, PK))
    # tail
    P.append(C.loft("fl_tail", [(0.0, 0.105, 0.085), (0.06, 0.088, 0.072), (0.11, 0.058, 0.048), (0.15, 0.026, 0.022), (0.175, 0.010, 0.010)],
                    PK, segments=16, loc=(0, 0.38, 0.275), rot=(-0.75, 0, 0)))
    # S-curved neck
    sweep("fl_neck", [(0, -0.19, 0.24), (0, -0.26, 0.30), (0, -0.305, 0.40), (0, -0.30, 0.50), (0, -0.26, 0.60),
                      (0, -0.225, 0.70), (0, -0.215, 0.79), (0, -0.24, 0.86), (0, -0.28, 0.90)],
          [0.115, 0.102, 0.088, 0.080, 0.074, 0.069, 0.065, 0.062, 0.060], PK, sides=14)
    # head
    sp(P, "fl_head", 0.095, (0, -0.34, 0.935), PK, scale=(0.92, 1.22, 0.98), rot=(0.18, 0, 0), seg=20, rings=14)
    # beak: yellow base + black tip
    sweep("fl_beak1", [(0, -0.405, 0.948), (0, -0.45, 0.94), (0, -0.478, 0.922), (0, -0.494, 0.896)],
          [0.054, 0.050, 0.044, 0.037], "MAT_PoolBeakYellow", sides=12)
    sweep("fl_beak2", [(0, -0.486, 0.904), (0, -0.504, 0.88), (0, -0.518, 0.85), (0, -0.524, 0.818)],
          [0.040, 0.034, 0.024, 0.010], "MAT_BlackGloss", sides=12)
    # eyes
    for sx in (-1, 1):
        sp(P, "fl_eye_%d" % sx, 0.021, (sx * 0.076, -0.378, 0.962), "MAT_WhiteGloss", scale=(0.55, 1, 1), seg=12, rings=8)
        sp(P, "fl_pupil_%d" % sx, 0.012, (sx * 0.088, -0.382, 0.964), "MAT_BlackGloss", seg=10, rings=6)
    # sculpted wing relief on both flanks + feather bumps
    for sx in (-1, 1):
        sp(P, "fl_wing_%d" % sx, 0.17, (sx * 0.452, 0.035, 0.215), WING, scale=(0.40, 1.18, 0.80), rot=(0, 0, sx * 0.10), seg=18, rings=12)
        for k, yy in enumerate((-0.075, 0.005, 0.085, 0.165)):
            sp(P, "fl_feather_%d_%d" % (sx, k), 0.032, (sx * 0.508, yy, 0.222), PK, scale=(0.45, 1.35, 0.80), seg=10, rings=6)
    return finish(key, P, export)


def build_towel_stack(key="towel_stack", export=True):
    P = []
    TE, GOLD = "MAT_WoodTeak", "MAT_GoldBrushed"
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(P, "ts_leg_%d%d" % (sx, sy), (0.046, 0.046, 0.165), (sx * 0.235, sy * 0.155, 0.0825), TE, 0.008)
            bx(P, "ts_foot_%d%d" % (sx, sy), (0.052, 0.052, 0.014), (sx * 0.235, sy * 0.155, 0.007), GOLD, 0.004)
        bx(P, "ts_stretch_%d" % sx, (0.046, 0.36, 0.028), (sx * 0.235, 0, 0.055), TE, 0.008)
    bx(P, "ts_tray", (0.55, 0.40, 0.04), (0, 0, 0.18), TE, 0.014)
    for sy in (-1, 1):
        bx(P, "ts_rim_x%d" % sy, (0.55, 0.022, 0.04), (0, sy * 0.189, 0.216), TE, 0.008)
    for sx in (-1, 1):
        bx(P, "ts_rim_y%d" % sx, (0.022, 0.356, 0.04), (sx * 0.264, 0, 0.216), TE, 0.008)
    # folded white + coral towels
    bx(P, "ts_fold_w", (0.46, 0.32, 0.07), (0, 0, 0.235), "MAT_TowelWhite", 0.03, seg=3)
    bx(P, "ts_fold_w2", (0.42, 0.30, 0.058), (0.004, 0.004, 0.288), "MAT_TowelWhite", 0.026, seg=3, rot=(0, 0, 0.05))
    bx(P, "ts_fold_c", (0.43, 0.30, 0.058), (-0.006, 0, 0.334), "MAT_FabricCoral", 0.026, seg=3, rot=(0, 0, -0.06))
    # rolled teal + striped towels
    for i, (rx, rm, em) in enumerate(((-0.115, "MAT_FabricTeal", "MAT_TowelWhite"), (0.115, "MAT_FabricStripe", "MAT_FabricCream"))):
        cy(P, "ts_roll_%d" % i, 0.056, 0.30, (rx, 0, 0.392), rm, 22, rot=(PI / 2, 0, 0), bevel=0.02, seg=3)
        for sy in (-1, 1):
            cy(P, "ts_roll_end%d_%d" % (i, sy), 0.043, 0.012, (rx, sy * 0.154, 0.392), em, 18, rot=(PI / 2, 0, 0), bevel=0.004)
        tr(P, "ts_roll_band%d" % i, 0.059, 0.008, (rx, 0, 0.392), GOLD, rot=(PI / 2, 0, 0), sm=22, sn=6)
    return finish(key, P, export)

def build_palm_pot(key="palm_pot", export=True):
    P = []
    GOLD = "MAT_GoldBrushed"
    P.append(C.loft("palm_pot", [(0.0, 0.235, 0.235), (0.015, 0.25, 0.25), (0.40, 0.305, 0.305), (0.435, 0.322, 0.322)],
                    "MAT_PlasterWhite", segments=32))
    cy(P, "palm_pband", 0.262, 0.022, (0, 0, 0.035), GOLD, 32, bevel=0.005)
    cy(P, "palm_prim", 0.334, 0.038, (0, 0, 0.452), GOLD, 32, bevel=0.010, seg=3)
    cy(P, "palm_soil", 0.305, 0.03, (0, 0, 0.462), "MAT_Soil", 28)
    # curved trunk with leaf-scar rings
    tp = [(0, 0, 0.46), (0.02, 0.01, 0.60), (0.035, 0.02, 0.76), (0.005, 0.03, 0.93), (-0.025, 0.02, 1.08), (-0.015, 0, 1.22), (0, 0, 1.32)]
    P.append(sweep("palm_trunk", tp, [0.088, 0.079, 0.071, 0.065, 0.059, 0.056, 0.060], "MAT_Trunk", sides=12))
    for i, (tx, ty, tz, R_) in enumerate(((0.027, 0.014, 0.68, 0.078), (0.024, 0.024, 0.85, 0.072), (-0.008, 0.027, 1.00, 0.066), (-0.023, 0.016, 1.13, 0.061))):
        tr(P, "palm_scar_%d" % i, R_, 0.013, (tx, ty, tz), "MAT_Trunk", sm=18, sn=6)
    sp(P, "palm_tuft", 0.085, (0, 0, 1.305), "MAT_Trunk", scale=(1, 1, 1.15), seg=14, rings=10)
    z0 = 1.32

    def fpos(t, az, lf, dr, rm):
        r = 0.03 + (rm - 0.03) * (1 - (1 - t) ** 1.6)
        if t <= 0.62:
            z = z0 + lf * (1 - math.cos(PI * t / 0.62)) / 2
        else:
            z = z0 + lf - dr * ((t - 0.62) / 0.38) ** 1.4
        return V((r * math.cos(az), r * math.sin(az), z))

    def frond(idx, az, lf, dr, rm, mat, nst=11, lscale=1.0):
        ts = [0.0, 0.1, 0.22, 0.36, 0.5, 0.62, 0.74, 0.86, 0.95, 1.0]
        pts = [fpos(t, az, lf, dr, rm) for t in ts]
        P.append(sweep("palm_rach_%d" % idx, pts, [0.021 - 0.016 * (i / 9.0) for i in range(10)], "MAT_LeafLight", sides=6))
        for j in range(nst):
            t = 0.14 + (0.93 - 0.14) * j / (nst - 1.0)
            p = fpos(t, az, lf, dr, rm)
            tg = (fpos(t + 0.02, az, lf, dr, rm) - fpos(t - 0.02, az, lf, dr, rm)).normalized()
            side = tg.cross(V((0, 0, 1)))
            if side.length < 1e-4:
                side = V((1, 0, 0))
            side.normalize()
            ln = (0.20 - 0.105 * t) * (0.86 + 0.28 * (((j * 3 + idx) % 5) / 4.0)) * lscale
            wd = 0.042 * (1.0 - 0.30 * t) * lscale
            for s in (-1, 1):
                d = (tg * 0.42 + side * (s * 0.82) + V((0, 0, -0.40 - 0.25 * t))).normalized()
                P.append(leaflet("palm_lf_%d_%d_%d" % (idx, j, s), tuple(p + side * (s * 0.010)), math.atan2(d.y, d.x),
                                 math.asin(max(-1.0, min(1.0, d.z))), ln, wd, mat, droop=0.22, fold=0.32, th=0.006,
                                 wprof=(0.5, 1.0, 0.05)))

    pal = ["MAT_PoolLeafMid", "MAT_PoolLeafDeep", "MAT_LeafGreen", "MAT_LeafDark", "MAT_PoolLeafFresh", "MAT_LeafGreen"]
    rach = ["MAT_LeafGreen", "MAT_PoolLeafMid", "MAT_PoolLeafFresh", "MAT_LeafGreen", "MAT_PoolLeafMid", "MAT_PoolLeafDeep"]
    for k in range(13):
        az = 2 * PI * k / 13 + 0.18 * math.sin(k * 2.1)
        lf = 0.52 + 0.30 * (((k * 5) % 13) / 12.0)
        dr = 0.34 + 0.26 * (((k * 7) % 13) / 12.0)
        rm = 0.360 + 0.040 * (((k * 3) % 13) / 12.0)
        frond(k, az, lf, dr, rm, pal[k % 6])
    for k in range(3):
        frond(20 + k, 0.6 + k * 2.1, 0.62 + 0.05 * k, 0.10, 0.075, pal[(k + 4) % 6], nst=8, lscale=0.8)
    return finish(key, P, export)


def monstera_leaf(name, base, az, el, L, W, mat):
    o, x, y, z = frame(base, dir_ae(az, el), (-math.sin(az), math.cos(az), 0.0))
    ts = (0.0, 0.12, 0.25, 0.38, 0.50, 0.62, 0.75, 0.88, 1.0)
    us = (-1.0, -0.66, -0.33, 0.0, 0.33, 0.66, 1.0)
    rows = []
    for i, t in enumerate(ts):
        hw = W * (max(0.0, math.sin(PI * (0.04 + 0.96 * t))) ** 0.62) * (1.0 - 0.10 * t)
        if t >= 0.999:
            hw = 0.012
        row = []
        for j, u in enumerate(us):
            kk = 1.0
            if abs(u) > 0.5:
                if i in (3, 6):
                    kk = 0.40
                elif i in (1, 2, 4, 5, 7):
                    kk = 0.72 if abs(u) > 0.9 else 0.86
            yy = u * hw * kk
            zz = (0.05 * L * math.sin(PI * t) * (1.0 - abs(u)) - 0.10 * L * t * t
                  - 0.13 * W * u * u * (0.4 + 0.6 * t) + 0.012 * (1.0 - abs(u)))
            row.append((L * t, yy, zz))
        rows.append(row)
    wr = [[o + x * p[0] + y * p[1] + z * p[2] for p in row] for row in rows]
    out = [slab(name, wr, 0.011, mat)]
    out.append(sweep(name + "_rib", [wr[i][3] + z * 0.005 for i in range(0, 8)], [0.008, 0.007, 0.006, 0.005, 0.004, 0.0035, 0.003, 0.0025], "MAT_LeafLight", sides=5))
    for s in (-1, 1):
        for (i0, i1) in ((1, 3), (3, 5), (5, 7)):
            a_ = tuple(wr[i0][3] + z * 0.004)
            b_ = tuple(wr[i1][3 + 2 * s] + z * 0.004)
            out.append(C.tube(name + "_v%d%d" % (s, i1), a_, b_, 0.0038, "MAT_LeafLight", verts=5))
    return out


def build_monstera_pot(key="monstera_pot", export=True):
    P = []
    P.append(C.loft("mon_pot", [(0.0, 0.19, 0.19), (0.015, 0.205, 0.205), (0.30, 0.245, 0.245), (0.335, 0.258, 0.258), (0.35, 0.252, 0.252)],
                    "MAT_WhiteMatte", segments=28))
    for i, (R_, zz) in enumerate(((0.201, 0.07), (0.216, 0.15), (0.232, 0.23))):
        tr(P, "mon_potrib_%d" % i, R_, 0.008, (0, 0, zz), "MAT_WhiteGloss", sm=28, sn=6)
    cy(P, "mon_soil", 0.235, 0.03, (0, 0, 0.338), "MAT_Soil", 24)
    G, M_, D, PD = "MAT_LeafGreen", "MAT_PoolLeafMid", "MAT_LeafDark", "MAT_PoolLeafDeep"
    leaves = [(12, 0.115, 0.84, 62, 0.36, 0.28, G), (58, 0.120, 0.70, 58, 0.33, 0.26, M_), (104, 0.110, 0.90, 68, 0.34, 0.27, D),
              (152, 0.120, 0.66, 57, 0.33, 0.26, G), (200, 0.115, 0.80, 64, 0.36, 0.28, PD), (246, 0.120, 0.62, 56, 0.32, 0.25, M_),
              (294, 0.110, 0.86, 67, 0.35, 0.27, G), (338, 0.095, 0.97, 74, 0.33, 0.25, D), (30, 0.050, 1.04, 81, 0.30, 0.23, M_),
              (210, 0.045, 1.02, 79, 0.30, 0.23, G)]
    for i, (azd, br, bz, eld, L, W, mat) in enumerate(leaves):
        az, el = math.radians(azd), math.radians(eld)
        base = V((br * math.cos(az), br * math.sin(az), bz))
        a2 = az + 0.7
        p0 = V((0.035 * math.cos(a2), 0.035 * math.sin(a2), 0.335))
        p1 = V((br * 0.42 * math.cos(az + 0.15), br * 0.42 * math.sin(az + 0.15), 0.335 + (bz - 0.335) * 0.55))
        p2 = base - V(dir_ae(az, el)) * 0.05
        P.append(sweep("mon_stem_%d" % i, [p0, p1, p2, base], [0.018, 0.015, 0.012, 0.010], "MAT_LeafGreen", sides=8))
        P.extend(monstera_leaf("mon_leaf_%d" % i, base, az, el, L, W, mat))
    return finish(key, P, export)

def build_flower_planter(key="flower_planter", export=True):
    P = []
    GOLD = "MAT_GoldBrushed"
    bx(P, "fp_base", (1.26, 0.41, 0.03), (0, 0, 0.015), "MAT_WoodDark", 0.006)
    bx(P, "fp_body", (1.34, 0.49, 0.47), (0, 0, 0.245), "MAT_WhiteMatte", 0.025, seg=3)
    bx(P, "fp_rim", (1.40, 0.55, 0.065), (0, 0, 0.5025), "MAT_WhiteMatte", 0.02, seg=3)
    bx(P, "fp_soil", (1.30, 0.45, 0.03), (0, 0, 0.532), "MAT_Soil", 0.006)
    for i, gx in enumerate((-0.42, 0.0, 0.42)):
        bx(P, "fp_inlay_%d" % i, (0.014, 0.008, 0.40), (gx, -0.247, 0.245), GOLD, 0.003)
    for sx in (-1, 1):
        bx(P, "fp_foot_%d" % sx, (0.08, 0.36, 0.016), (sx * 0.52, 0, 0.008), GOLD, 0.005)

    def add_leaf(idx, bx_, by_, az, el, L, W, mat):
        ex = bx_ + L * math.cos(el) * math.cos(az) * 0.95
        ey = by_ + L * math.cos(el) * math.sin(az) * 0.95
        sc = 1.0
        if abs(ex) > 0.685:
            sc = min(sc, (0.685 - abs(bx_)) / max(1e-4, abs(ex - bx_)))
        if abs(ey) > 0.255:
            sc = min(sc, (0.255 - abs(by_)) / max(1e-4, abs(ey - by_)))
        L = L * max(0.5, sc)
        P.append(leaflet("fp_lf_%d" % idx, (bx_, by_, 0.540), az, el, L, W, mat, droop=0.26, fold=0.30, th=0.008,
                         wprof=(0.35, 1.0, 0.82, 0.10), tprof=(0.0, 0.30, 0.65, 1.0)))

    lmat = ["MAT_LeafGreen", "MAT_PoolLeafMid", "MAT_LeafDark", "MAT_PoolLeafDeep", "MAT_PoolLeafFresh", "MAT_LeafGreen"]
    rng = random.Random(77)
    idx = 0
    for ci, cx in enumerate((-0.42, 0.0, 0.42)):
        nl = 10 if ci != 1 else 11
        for j in range(nl):
            az = 2 * PI * j / nl + ci * 0.55 + rng.uniform(-0.18, 0.18)
            el = math.radians(82 - 14 * ((j * 3 + ci * 2) % 5) / 4.0)
            L = 0.43 - 0.09 * ((j * 7 + ci) % 4) / 3.0
            W = 0.115 - 0.025 * ((j + ci) % 3) / 2.0
            add_leaf(idx, cx + rng.uniform(-0.045, 0.045), rng.uniform(-0.04, 0.04), az, el, L, W, lmat[(j + ci) % 6])
            idx += 1
    # blossoms tucked on top of the foliage
    fl = [(-0.56, 0.03, 0.775, 0.095, "MAT_PetalPink"), (-0.41, -0.10, 0.760, 0.085, "MAT_PetalOrange"),
          (-0.30, 0.10, 0.785, 0.090, "MAT_PetalYellow"), (-0.14, 0.02, 0.800, 0.098, "MAT_PetalPink"),
          (-0.02, -0.12, 0.770, 0.085, "MAT_PetalWhite"), (0.09, 0.10, 0.800, 0.092, "MAT_PetalOrange"),
          (0.22, -0.03, 0.785, 0.088, "MAT_PetalPink"), (0.34, 0.12, 0.770, 0.084, "MAT_PetalYellow"),
          (0.45, -0.09, 0.785, 0.092, "MAT_PetalOrange"), (0.57, 0.04, 0.775, 0.088, "MAT_PetalPink"),
          (-0.47, 0.13, 0.755, 0.074, "MAT_PetalWhite"), (0.52, -0.13, 0.750, 0.078, "MAT_PetalOrange"),
          (-0.20, -0.07, 0.790, 0.078, "MAT_PetalPink"), (0.15, 0.05, 0.795, 0.078, "MAT_PetalYellow")]
    for i, (fx, fy, fz, fs, fm) in enumerate(fl):
        tb(P, "fp_fstem_%d" % i, (fx * 0.9, fy * 0.8, 0.66), (fx, fy, fz - 0.01), 0.006, "MAT_LeafGreen", 6)
        P.extend(blossom("fp_fl_%d" % i, (fx, fy, fz), (0.15 * math.sin(i * 1.7), -0.36, 1.0), (0, 0, 1), fs, fm, "MAT_FoodYellow"))
    return finish(key, P, export)


def orchid_leaf(name, base, az, L, W, rise, drop, mat):
    xd = V((math.cos(az), math.sin(az), 0.0))
    hv = V((-math.sin(az), math.cos(az), 0.0))
    up = V((0, 0, 1))
    rows = []
    for t in (0.0, 0.15, 0.32, 0.50, 0.68, 0.84, 1.0):
        r = L * 0.94 * (t ** 0.9)
        zc = rise * math.sin(PI * 0.60 * t) - drop * t * t
        hw = W * (max(0.0, math.sin(PI * (0.08 + 0.90 * t))) ** 0.65)
        if t >= 0.999:
            hw = 0.012
        rows.append([base + xd * r + hv * (u * hw) + up * (zc - 0.30 * W * u * u * (0.5 + 0.5 * t) + 0.018 * (1.0 - abs(u)))
                     for u in (-1.0, -0.5, 0.0, 0.5, 1.0)])
    return slab(name, rows, 0.009, mat)


def orchid_flower(name, pos, face, size, m_sep, m_pet, m_lip):
    fn = V(face).normalized()
    o, x, y, z = frame(pos, V((0, 0, 1)).cross(fn), (0, 0, 1))
    if z.dot(fn) < 0:
        x = -x
    out = []
    specs = [(0, 1.0, 0.62, m_sep, 0.10), (125, 1.0, 0.60, m_sep, 0.10), (-125, 1.0, 0.60, m_sep, 0.10),
             (78, 1.05, 0.98, m_pet, 0.12), (-78, 1.05, 0.98, m_pet, 0.12), (180, 0.52, 0.46, m_lip, -0.12)]
    for a_deg, lf, wf, mat, cup in specs:
        a = math.radians(a_deg)
        dv = x * math.sin(a) + y * math.cos(a)
        sv = x * math.cos(a) - y * math.sin(a)
        ln, wd = size * lf, size * wf
        rows = []
        for t, k in ((0.0, 0.24), (0.36, 0.95), (0.74, 1.0), (1.0, 0.32)):
            w = wd * k
            cc = o + dv * (0.012 + ln * t) + z * (cup * ln * math.sin(PI * t) - 0.06 * ln * t)
            rows.append([cc - sv * (0.5 * w) - z * (0.10 * w), cc + z * (0.26 * w) + dv * (0.04 * w), cc + sv * (0.5 * w) - z * (0.10 * w)])
        out.append(slab(name + "_%d" % a_deg, rows, 0.006, mat))
    sp(out, name + "_bead", size * 0.15, tuple(o + z * 0.022), "MAT_FoodYellow", scale=(1, 1, 0.7), seg=10, rings=6)
    return out


def build_orchid_pot(key="orchid_pot", export=True):
    P = []
    GOLD = "MAT_GoldBrushed"
    P.append(C.loft("orch_pot", [(0.0, 0.10, 0.10), (0.012, 0.108, 0.108), (0.10, 0.135, 0.135), (0.14, 0.148, 0.148),
                                 (0.154, 0.146, 0.146), (0.158, 0.128, 0.128)], "MAT_WhiteGloss", segments=28))
    cy(P, "orch_band", 0.151, 0.014, (0, 0, 0.139), GOLD, 28, bevel=0.003)
    cy(P, "orch_soil", 0.124, 0.012, (0, 0, 0.152), "MAT_Soil", 24)
    rng = random.Random(5)
    for i in range(15):
        ang = i * 2.4 + rng.uniform(-0.2, 0.2)
        rr = 0.016 + 0.085 * math.sqrt((i + 0.5) / 15.0)
        pr = 0.017 + 0.010 * rng.random()
        sp(P, "orch_peb_%d" % i, pr, (rr * math.cos(ang), rr * math.sin(ang), 0.164), ("MAT_PoolPebble", "MAT_PoolPebbleGrey")[i % 2],
           scale=(1.0, 0.85, 0.58), rot=(0, 0, ang), seg=10, rings=6)
    # arching broad leaves
    for i, (azd, L, W, rise, drop, mat) in enumerate(((20, 0.195, 0.105, 0.17, 0.150, "MAT_LeafGreen"), (100, 0.185, 0.10, 0.16, 0.150, "MAT_PoolLeafMid"),
                                                      (190, 0.195, 0.105, 0.17, 0.145, "MAT_LeafDark"), (280, 0.185, 0.10, 0.16, 0.150, "MAT_LeafGreen"),
                                                      (340, 0.170, 0.09, 0.15, 0.140, "MAT_PoolLeafMid"))):
        az = math.radians(azd)
        P.append(orchid_leaf("orch_leaf_%d" % i, V((0.035 * math.cos(az), 0.035 * math.sin(az), 0.153)), az, L, W, rise, drop, mat))
    # flower stems (arching) + stake
    sweep("orch_stem1", [(0.015, 0.0, 0.155), (0.025, 0.0, 0.28), (0.02, -0.012, 0.42), (-0.02, -0.02, 0.54), (-0.07, -0.028, 0.62),
                         (-0.115, -0.032, 0.655), (-0.15, -0.034, 0.655)], [0.008, 0.0075, 0.007, 0.0065, 0.006, 0.005, 0.004], "MAT_LeafGreen", sides=7)
    sweep("orch_stem2", [(0.0, 0.02, 0.155), (0.015, 0.045, 0.28), (0.05, 0.07, 0.40), (0.10, 0.085, 0.47), (0.14, 0.09, 0.50), (0.17, 0.09, 0.495)],
          [0.007, 0.0065, 0.006, 0.0055, 0.005, 0.004], "MAT_LeafGreen", sides=7)
    tb(P, "orch_stake", (0.012, 0.022, 0.155), (-0.055, -0.022, 0.60), 0.004, "MAT_WoodBirch", 6)
    for i, (cx_, cy_, cz_) in enumerate(((0.022, 0.0, 0.36), (-0.005, -0.02, 0.52))):
        tr(P, "orch_clip_%d" % i, 0.010, 0.0035, (cx_, cy_, cz_), GOLD, sm=10, sn=5)
    PK, WH, LIP = "MAT_PetalPink", "MAT_PetalWhite", "MAT_FabricCoral"
    PP = "MAT_PetalPurple"
    fls = [((-0.045, -0.032, 0.588), (-0.35, -0.80, 0.45), 0.047, PK, WH, LIP),
           ((-0.105, -0.038, 0.636), (-0.15, -0.90, 0.30), 0.045, WH, PK, PP),
           ((-0.152, -0.042, 0.650), (-0.55, -0.70, 0.25), 0.044, PK, WH, LIP),
           ((-0.020, -0.048, 0.628), (0.55, -0.75, 0.30), 0.043, WH, PK, LIP),
           ((0.068, 0.062, 0.436), (0.45, -0.65, 0.55), 0.044, PK, WH, PP),
           ((0.126, 0.085, 0.492), (0.55, -0.70, 0.40), 0.043, WH, PK, LIP),
           ((0.172, 0.085, 0.497), (0.80, -0.50, 0.25), 0.040, PK, WH, PP)]
    for i, (pos, face, sz, ms, mp, ml) in enumerate(fls):
        P.extend(orchid_flower("orch_fl_%d" % i, pos, face, sz, ms, mp, ml))
    sp(P, "orch_bud1", 0.016, (-0.182, -0.034, 0.652), "MAT_PoolLeafFresh", scale=(0.85, 0.85, 1.25), seg=10, rings=6)
    sp(P, "orch_bud2", 0.013, (-0.205, -0.034, 0.645), "MAT_PoolLeafFresh", scale=(0.85, 0.85, 1.2), seg=10, rings=6)
    return finish(key, P, export)

BUILDERS = [
    ("kitchen_island", build_kitchen_island), ("kitchen_counter", build_kitchen_counter), ("fridge", build_fridge),
    ("cabana", build_cabana), ("sun_lounger", build_sun_lounger), ("beach_umbrella", build_beach_umbrella),
    ("outdoor_shower", build_outdoor_shower), ("pool_float_ring", build_pool_float_ring),
    ("pool_float_flamingo", build_pool_float_flamingo), ("towel_stack", build_towel_stack),
    ("palm_pot", build_palm_pot), ("monstera_pot", build_monstera_pot),
    ("flower_planter", build_flower_planter), ("orchid_pot", build_orchid_pot),
]

PREVIEWS = [
    ("cabana", "prev_pool_1.png", (3.5, -4.35, 2.95), (0.05, -0.05, 1.18), 42, 520, (2.6, -3.6, 3.8), 3.2),
    ("palm_pot", "prev_pool_2.png", (1.95, -2.55, 1.72), (0, 0, 1.08), 36, 260, (1.6, -2.2, 2.4), 2.0),
    ("kitchen_island", "prev_pool_3.png", (2.75, -3.35, 1.85), (0, -0.02, 0.62), 46, 420, (2.2, -2.6, 2.8), 2.8),
]


def render_preview(key, builder, out_name, cam, target, lens, energy, key_loc, size):
    C.reset_scene()
    builder(key, export=False)
    C.setup_cycles(samples=20, res=(480, 360), transparent=False, bg_hex="#16222c", bg_strength=0.75)
    C.box("prev_floor", (30, 30, 0.1), (0, 0, -0.05), "MAT_PlasterWarm", bevel=0.0)
    C.add_area_light("p_key", key_loc, target, energy=energy, size=size)
    C.add_area_light("p_fill", (-cam[0] - 0.8, -1.6, 1.5), target, energy=energy * 0.32, size=size * 1.2, color=(0.90, 0.95, 1.0))
    C.add_area_light("p_rim", (-1.2, 3.0, 2.8), target, energy=energy * 0.5, size=size * 0.8, color=(1.0, 0.92, 0.84))
    C.add_camera("p_cam", cam, target, lens=lens)
    out = os.path.join(RENDERS, out_name)
    C.render_to(out, (480, 360))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if a not in ("preview", "nopreview")]
    do_prev = ("nopreview" not in args) and (("preview" in args) or not args)
    C.reset_scene()
    for key, fn in BUILDERS:
        if names and key not in names:
            continue
        fn(key)
    if do_prev:
        os.makedirs(RENDERS, exist_ok=True)
        bmap = dict(BUILDERS)
        for pv in PREVIEWS:
            if names and pv[0] not in names:
                continue
            render_preview(pv[0], bmap[pv[0]], *pv[1:])
    print("ALL DONE props_pool")

