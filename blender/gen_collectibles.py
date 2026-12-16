"""Blender 5.2 generator: 15 luxury "collectible" hidden-object props for the villa party game.
Run:  "D:/blender/blender.exe" -b --factory-startup --python blender/gen_collectibles.py
Optional filter for quick tests:  ... -- golden_pineapple diamond_ring
Outputs: public/assets/models/<key>.glb  +  public/assets/thumbs/<key>.png (Cycles, 480x480 RGBA PNG master;
scripts/optimize_assets.py resizes + converts it to the 256 px .webp thumbnail the game loads)
Conventions: Z up, front faces -Y, origin at footprint centre on the ground (z=0), sizes 0.10-0.22 m.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import common as C
from palette import M, register_material

rad = math.radians
TAU = 2 * math.pi
SAMPLES = 36

# ---------------------------------------------------------------- custom materials
for _n, _a in {
    "MAT_GemDiamond": ("#e8f7ff", 0.15, 0.02, "#bfeaff", 0.7, 1, 0.9),
    "MAT_GemRuby": ("#e8244a", 0.1, 0.05, "#ff3355", 0.35, 1, 0.8),
    "MAT_GemSapphire": ("#2a6cff", 0.1, 0.05, "#3f7dff", 0.3, 1, 0.8),
    "MAT_GemPink": ("#ff5fa2", 0.1, 0.05, "#ff4f9a", 0.3, 1, 0.8),
    "MAT_Pearl": ("#f7f0e3", 0.35, 0.16, None, 0, 1, 0.6),
    "MAT_PearlGlow": ("#fff4e0", 0.1, 0.1, "#ffdfae", 1.4, 1, 0.7),
    "MAT_DuckYellow": ("#ffd21f", 0.0, 0.22, None, 0, 1, 0.5),
    "MAT_BeakOrange": ("#ff8a1f", 0.0, 0.28, None, 0, 1, 0.4),
    "MAT_ColEye": ("#0a0a0c", 0.0, 0.05, None, 0, 1, 0.8),
    "MAT_ColPineLeaf": ("#c8b23a", 0.75, 0.28, None, 0, 1, 0.2),
    "MAT_ColPineLeafDark": ("#5f8a2e", 0.45, 0.32, None, 0, 1, 0.2),
    "MAT_ColLens": ("#07222c", 0.45, 0.03, "#1fbdd0", 0.45, 1, 0.85),
    "MAT_ColLensHi": ("#9ff2ff", 0.0, 0.1, "#8fe9ff", 1.6, 1, 0.5),
    "MAT_ColMicBlack": ("#101116", 0.35, 0.24, None, 0, 1, 0.5),
    "MAT_ColMarble": ("#23222b", 0.0, 0.14, None, 0, 1, 0.5),
    "MAT_ColFoam": ("#fff4e0", 0.0, 0.32, None, 0, 1, 0.45),
    "MAT_ColBubble": ("#fff2c0", 0.0, 0.04, "#ffe9a8", 0.6, 0.5, 0.8),
    "MAT_ColPerfume": ("#ff6fa5", 0.0, 0.12, "#ff4f95", 0.3, 0.85, 0.5),
    "MAT_ColMint": ("#93e6cd", 0.0, 0.26, None, 0, 1, 0.35),
    "MAT_ColCream": ("#fff2da", 0.0, 0.3, None, 0, 1, 0.3),
    "MAT_ColLEDGreen": ("#6dffa6", 0.0, 0.3, "#39ff7a", 5.0, 1, 0.0),
    "MAT_ColDialBlue": ("#122a5c", 0.55, 0.22, None, 0, 1, 0.6),
    "MAT_ColShellPink": ("#ffc9dc", 0.3, 0.16, "#ff8fc0", 0.05, 1, 0.7),
    "MAT_ColShellGold": ("#ffd9a0", 0.75, 0.2, None, 0, 1, 0.4),
    "MAT_ColShellWhite": ("#fff3f6", 0.2, 0.16, None, 0, 1, 0.7),
    "MAT_ColShellInner": ("#ffe3ec", 0.25, 0.2, None, 0, 1, 0.6),
    "MAT_ColIvory": ("#f7eedc", 0.05, 0.24, None, 0, 1, 0.6),
    "MAT_ColPipDark": ("#3b2412", 0.2, 0.35, None, 0, 1, 0.2),
    "MAT_ColGoldGlow": ("#ffcf6a", 1.0, 0.16, "#ffb84a", 0.08, 1, 0.2),
    "MAT_ColDroneGray": ("#2b2f38", 0.5, 0.3, None, 0, 1, 0.3),
    "MAT_ColBlade": ("#1a1c22", 0.2, 0.3, None, 0, 1, 0.3),
}.items():
    register_material(_n, *_a)

# ---------------------------------------------------------------- geometry helpers
def poly_mesh(name, verts, faces, mat, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False, band_mats=None, face_mat=None):
    """Raw mesh from verts/faces (flat shaded by default -> crisp facets)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(loc); ob.rotation_euler = Euler(rot, 'XYZ')
    mats = list(band_mats) if band_mats else [mat]
    for m in mats:
        me.materials.append(M(m) if isinstance(m, str) else m)
    if face_mat:
        for p in me.polygons:
            p.material_index = face_mat[p.index]
    for p in me.polygons:
        p.use_smooth = smooth
    return ob


def bev(ob, w, seg=2, ang=35):
    md = ob.modifiers.new("Bevel", 'BEVEL')
    md.width = float(w); md.segments = int(seg)
    md.limit_method = 'ANGLE'; md.angle_limit = rad(ang); md.use_clamp_overlap = True
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def stack(name, rings, mat, band_mats=None, cap=True, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Lofted mesh through arbitrary rings (each a list of 3D pts of equal length), per-band materials allowed."""
    n = len(rings[0]); verts, faces, fm = [], [], []
    for r in rings:
        verts.extend(r)
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
            fm.append(k if band_mats else 0)
    if cap:
        faces.append(tuple(reversed(range(n)))); fm.append(0)
        last = (len(rings) - 1) * n
        faces.append(tuple(range(last, last + n))); fm.append(len(rings) - 2 if band_mats else 0)
    return poly_mesh(name, verts, faces, mat, loc=loc, rot=rot, smooth=smooth,
                     band_mats=([mat] + list(band_mats)) if band_mats else None, face_mat=fm if band_mats else None)


def sweep(name, pts, radii, mat, sides=8, closed=False, smooth=True, up=(0, 0, 1)):
    """Tube swept along a 3D polyline with (optionally varying) radius."""
    pts = [Vector(p) for p in pts]; n = len(pts)
    rr = list(radii) if isinstance(radii, (list, tuple)) else [radii] * n
    verts, faces = [], []
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        else:
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = Vector(up)
        if abs(t.dot(u)) > 0.93:
            u = Vector((1, 0, 0))
        a = t.cross(u).normalized(); b = t.cross(a).normalized()
        for k in range(sides):
            ang = TAU * k / sides
            verts.append(p + rr[i] * (math.cos(ang) * a + math.sin(ang) * b))
    m = n if closed else n - 1
    for i in range(m):
        i2 = (i + 1) % n
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((i * sides + k, i * sides + k2, i2 * sides + k2, i2 * sides + k))
    if not closed:
        faces.append(tuple(reversed(range(sides))))
        faces.append(tuple(range((n - 1) * sides, n * sides)))
    return poly_mesh(name, verts, faces, mat, smooth=smooth)


def plate(name, pts, thick, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=2, smooth=False):
    """Extrude a 2D outline given in the XZ plane along Y (front = -Y)."""
    n = len(pts); h = thick * 0.5
    verts = [(x, -h, z) for x, z in pts] + [(x, h, z) for x, z in pts]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    ob = poly_mesh(name, verts, faces, mat, loc=loc, rot=rot, smooth=smooth)
    if bevel > 0:
        bev(ob, bevel, seg)
    return ob


def circle_pts(R, n=24, cx=0, cz=0):
    return [(cx + R * math.cos(TAU * i / n), cz + R * math.sin(TAU * i / n)) for i in range(n)]


def superellipse(a, b, n=24, p=0.62, q=0.72, cx=0, cz=0, top=1.0):
    pts = []
    for i in range(n):
        t = TAU * i / n
        c, s = math.cos(t), math.sin(t)
        x = a * (abs(c) ** p) * (1 if c >= 0 else -1)
        z = b * (abs(s) ** q) * (1 if s >= 0 else -1) * (top if s > 0 else 1.0)
        pts.append((cx + x, cz + z))
    return pts


def brilliant(name, r, loc, mat="MAT_GemDiamond", cut=8, rot=(0, 0, 0), depth=1.0, crown=0.4, table=0.56):
    """Round brilliant-cut gem, girdle at local z=0, table up (+Z), culet down."""
    verts, faces = [], []
    a = TAU / cut
    for i in range(cut):
        ang = a * i
        verts.append((r * math.cos(ang), r * math.sin(ang), 0.0))                       # 0 girdle
    for i in range(cut):
        ang = a * (i + 0.5)
        verts.append((r * 0.80 * math.cos(ang), r * 0.80 * math.sin(ang), crown * 0.55 * r))  # 1 star
    for i in range(cut):
        ang = a * (i + 0.25) - 0.125 * a
        ang = a * i + 0.25 * a
        verts.append((r * table * math.cos(ang), r * table * math.sin(ang), crown * r))     # 2 table
    for i in range(cut):
        ang = a * (i + 0.5)
        verts.append((r * 0.62 * math.cos(ang), r * 0.62 * math.sin(ang), -depth * 0.5 * r))  # 3 pav mid
    verts.append((0, 0, -(depth * 0.5 + 0.42) * r))                                          # apex
    ap = len(verts) - 1
    for i in range(cut):
        j = (i + 1) % cut
        faces += [(i, j, cut + j, cut + i), (cut + i, cut + j, 2 * cut + j, 2 * cut + i),
                  (i, 3 * cut + i, 3 * cut + j, j),
                  (3 * cut + i, ap, 3 * cut + j)]
    faces.append(tuple(range(2 * cut, 3 * cut)))
    return poly_mesh(name, verts, faces, mat, loc=loc, rot=rot, smooth=False)


def octa_at(name, loc, n, sx, sy, sz, mat, roll=0.0, up=(0, 0, 1), peak=1.35):
    """Faceted diamond-shaped scale: X=sx (tangent), Y=sy (outward along normal n), Z=sz (up tangent)."""
    n = Vector(n).normalized(); u = Vector(up)
    if abs(n.dot(u)) > 0.95:
        u = Vector((0, -1, 0))
    t1 = n.cross(u).normalized(); t2 = t1.cross(n).normalized()
    verts = [Vector((0, 0, 0)) + (sx * 0.5) * t1, Vector((0, 0, 0)) - (sx * 0.5) * t1,
             Vector((0, 0, 0)) + (sz * 0.5) * t2, Vector((0, 0, 0)) - (sz * 0.5) * t2,
             Vector((0, 0, 0)) + sy * n, Vector((0, 0, 0)) - sy * 0.25 * n]
    faces = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    if roll:
        ca, sa = math.cos(roll), math.sin(roll)
        verts = [Vector((v.x * ca - v.z * sa, v.y, v.x * sa + v.z * ca)) for v in verts]
    return poly_mesh(name, verts, faces, mat, loc=loc, smooth=False)


def xform(objs, mat4):
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = mat4 @ o.matrix_world
    bpy.context.view_layer.update()


def settle(objs, center_xy=True, z0=0.0):
    """Shift parts so the AABB bottom sits on z0 and (optionally) the XY footprint is centred on origin."""
    bpy.context.view_layer.update()
    mn, mx = C.bounds_of(objs)
    off = Vector((-(mn.x + mx.x) * 0.5 if center_xy else 0.0, -(mn.y + mx.y) * 0.5 if center_xy else 0.0, z0 - mn.z))
    for o in objs:
        o.matrix_world = Matrix.Translation(off) @ o.matrix_world
    bpy.context.view_layer.update()
    return off


# ---------------------------------------------------------------- registry / studio
BUILDERS = []
def item(key):
    def deco(fn):
        BUILDERS.append((key, fn)); return fn
    return deco


def render_thumb(key, mesh):
    C.setup_cycles(samples=SAMPLES, res=(480, 480), transparent=True, bg_hex="#dfe9ff", bg_strength=0.9)
    mn, mx = C.bounds_of([mesh])
    ctr = (mn + mx) * 0.5
    size = max((mx - mn).x, (mx - mn).y, (mx - mn).z, 0.08)
    f = max(size, 0.09) / 0.15
    d = size * 2.18
    dv = Vector((0.60, -0.80, 0.50)).normalized()
    C.add_camera("Cam_" + key, Vector(ctr) + dv * d, ctr, lens=60)
    c = Vector(ctr)
    C.add_area_light("Key_" + key, c + Vector((1.15, -1.30, 1.55)) * f * 0.62, c, energy=24 * f * f, size=0.50 * f, color=(1.0, 0.92, 0.80))
    C.add_area_light("Fill_" + key, c + Vector((-1.55, -1.05, 0.65)) * f * 0.62, c, energy=7 * f * f, size=0.75 * f, color=(0.78, 0.89, 1.0))
    C.add_area_light("Rim_" + key, c + Vector((-0.65, 1.50, 1.15)) * f * 0.62, c, energy=30 * f * f, size=0.40 * f, color=(1.0, 0.95, 0.88))
    C.add_area_light("Top_" + key, c + Vector((0.10, 0.15, 2.20)) * f * 0.62, c, energy=6 * f * f, size=1.2 * f, color=(0.92, 0.96, 1.0))
    path = os.path.join(C.THUMBS, key + ".png")
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", key, os.path.relpath(path, C.ROOT).replace("\\", "/"))


def main():
    argv = sys.argv
    only = set(argv[argv.index("--") + 1:]) if "--" in argv else set()
    for key, fn in BUILDERS:
        if only and key not in only:
            continue
        C.reset_scene()
        parts = fn()
        mesh = C.join(parts, key)
        mesh.data.calc_loop_triangles()
        print("TRIS", key, len(mesh.data.loop_triangles), "PARTS", len(parts))
        C.export_glb(key + ".glb", [mesh])
        render_thumb(key, mesh)
    print("DONE", len(BUILDERS), "collectibles")


def lerp_tab(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + (ys[i + 1] - ys[i]) * t
    return ys[-1]


def leaf_mesh(name, L, w, mat, loc, ang=0.0, tilt=0.5):
    """Pointed leaf growing +Z, tilted outward (+X) by `tilt`, then spun by `ang` around Z."""
    b = Vector((0, 0, 0)); m1 = Vector((-w, 0, 0.42 * L)); m2 = Vector((w, 0, 0.42 * L)); t = Vector((0, 0, L))
    f = Vector((0, -w * 0.62, 0.46 * L)); k = Vector((0, w * 0.55, 0.46 * L))
    faces = [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (0, 5, 1), (0, 3, 5), (1, 5, 4), (3, 4, 5)]
    ob = poly_mesh(name, [b, m1, f, m2, t, k], faces, mat)
    ob.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
    return ob


@item("golden_pineapple")
def golden_pineapple():
    P = []
    prof = [(0.008, 0.010, 0.010), (0.016, 0.024, 0.024), (0.028, 0.036, 0.036), (0.044, 0.043, 0.043),
            (0.060, 0.0465, 0.0465), (0.076, 0.046, 0.046), (0.091, 0.041, 0.041), (0.104, 0.032, 0.032),
            (0.114, 0.019, 0.019), (0.119, 0.007, 0.007)]
    P.append(C.loft("pine_body", prof, "MAT_GoldBrushed", segments=28))
    P.append(C.sphere("pine_core", 0.040, (0, 0, 0.062), "MAT_Gold", scale=(1, 1, 1.18), seg=24, rings=14))
    P.append(C.torus("pine_base", 0.019, 0.0028, (0, 0, 0.018), "MAT_Gold", seg_major=28, seg_minor=8))
    rows = [(0.024, 0.030, 0.0095, 12, 0.0), (0.035, 0.038, 0.0105, 16, 0.5), (0.047, 0.044, 0.0115, 18, 0.0),
            (0.059, 0.0465, 0.012, 20, 0.5), (0.071, 0.0465, 0.012, 20, 0.0), (0.083, 0.044, 0.0115, 18, 0.5),
            (0.094, 0.0385, 0.0105, 16, 0.0), (0.104, 0.030, 0.0095, 12, 0.5), (0.112, 0.019, 0.008, 9, 0.0)]
    for ri, (z, r, sc, n, off) in enumerate(rows):
        for i in range(n):
            a = TAU * (i + off) / n
            nrm = Vector((math.cos(a), math.sin(a), 0.30 + 0.03 * ri)).normalized()
            loc = Vector((r * math.cos(a) * 0.965, r * math.sin(a) * 0.965, z))
            mat = "MAT_ColGoldGlow" if (i + ri) % 2 == 0 else "MAT_Gold"
            P.append(octa_at(f"sc_{ri}_{i}", loc, nrm, sc * 1.15, sc * 0.46, sc * 1.5, mat, roll=0.785 if ri % 2 else -0.785))
            if (i + ri) % 2 == 0:
                bz = z + 0.006
                P.append(octa_at(f"bd_{ri}_{i}", Vector((r * math.cos(a + 0.5) * 0.97, r * math.sin(a + 0.5) * 0.97, bz)),
                                 nrm, 0.0042, 0.0022, 0.0052, "MAT_GoldBrushed", roll=0.785))
    # crown of gold-green leaves
    specs = [(8, 0.011, 0.108, 0.92, 0.052, "MAT_ColPineLeaf", 22.5), (8, 0.010, 0.110, 0.66, 0.054, "MAT_ColPineLeafDark", 0.0),
             (6, 0.009, 0.112, 0.40, 0.050, "MAT_ColPineLeaf", 30.0), (3, 0.008, 0.114, 0.16, 0.050, "MAT_GoldBrushed", 0.0)]
    for k, (n, w, z0, tilt, L, mat, off) in enumerate(specs):
        for i in range(n):
            ang = rad(off + 360.0 * i / n)
            r0 = 0.004 if k == 0 else 0.002
            P.append(leaf_mesh(f"lf_{k}_{i}", L, w, mat, (r0 * math.cos(ang), r0 * math.sin(ang), z0), ang, tilt))
    P.append(C.sphere("pine_stem", 0.010, (0, 0, 0.113), "MAT_GoldBrushed", scale=(1, 1, 0.9), seg=16, rings=10))
    for i in range(6):
        a = TAU * i / 6
        P.append(C.sphere(f"pine_tip{i}", 0.0032, (0.026 * math.cos(a), 0.026 * math.sin(a), 0.122), "MAT_Gold", seg=8, rings=6))
    return P


@item("diamond_shades")
def diamond_shades():
    P = []; zf = 0.040; yf = -0.004
    for sx in (-1, 1):
        cx = 0.036 * sx
        lens = superellipse(0.0295, 0.0195, 28, p=0.55, q=0.70, cx=cx, cz=zf)
        P.append(plate(f"lens{sx}", lens, 0.003, "MAT_ColLens", loc=(0, yf, 0)))
        rim = superellipse(0.0338, 0.0238, 28, p=0.55, q=0.70, cx=cx, cz=zf)
        P.append(sweep(f"rim{sx}", [(x, yf, z) for x, z in rim], 0.0036, "MAT_Gold", sides=10, closed=True, up=(0, 1, 0)))
        inn = superellipse(0.0308, 0.0208, 28, p=0.55, q=0.70, cx=cx, cz=zf)
        P.append(sweep(f"rimi{sx}", [(x, yf - 0.0024, z) for x, z in inn], 0.0013, "MAT_GoldBrushed", sides=6, closed=True, up=(0, 1, 0)))
        P.append(C.box(f"hi{sx}", (0.019, 0.0008, 0.0032), (cx - 0.005 * sx, yf - 0.0021, zf + 0.0055), "MAT_ColLensHi", rot=(0, rad(32), 0)))
        P.append(C.box(f"hi2{sx}", (0.007, 0.0008, 0.002), (cx + 0.004 * sx, yf - 0.0021, zf + 0.0092), "MAT_ColLensHi", rot=(0, rad(32), 0)))
        # hinge block + temple arm sweeping back to rest on the ground
        P.append(C.box(f"hinge{sx}", (0.007, 0.011, 0.011), (0.0705 * sx, -0.004, zf + 0.011), "MAT_Gold", bevel=0.0015, seg=2))
        tp = [(0.071 * sx, -0.004, zf + 0.011), (0.0745 * sx, 0.012, zf + 0.009), (0.0755 * sx, 0.032, zf - 0.005),
              (0.0745 * sx, 0.050, zf - 0.021), (0.071 * sx, 0.061, zf - 0.030), (0.068 * sx, 0.066, zf - 0.031)]
        P.append(sweep(f"temple{sx}", tp, [0.0036, 0.0036, 0.0034, 0.0032, 0.0034, 0.0046], "MAT_Gold", sides=8, up=(1, 0, 0)))
        P.append(C.sphere(f"tip{sx}", 0.0046, tp[-1], "MAT_Gold", seg=12, rings=8))
        # brow-corner diamonds in bezels
        gx = 0.0635 * sx
        P.append(brilliant(f"gcor{sx}", 0.0062, (gx, yf - 0.0062, zf + 0.0245), "MAT_GemDiamond", cut=8, rot=(rad(80), 0, 0)))
        P.append(C.torus(f"gcor_r{sx}", 0.0076, 0.0016, (gx, yf - 0.003, zf + 0.0242), "MAT_Gold", rot=(rad(80), 0, 0), seg_major=18, seg_minor=6))
        for k, dx in enumerate((0.011, 0.0175, 0.024)):
            P.append(brilliant(f"gdot{sx}{k}", 0.0032, ((gx - sx * dx), yf - 0.0042, zf + 0.0242), "MAT_GemDiamond", cut=6, rot=(rad(80), 0, 0)))
        # inner-corner accent diamonds
        P.append(brilliant(f"gin{sx}", 0.0038, (0.0075 * sx, yf - 0.0042, zf + 0.0185), "MAT_GemDiamond", cut=6, rot=(rad(80), 0, rad(90))))
    # bridge
    P.append(sweep("bridge", [(-0.0085, yf, zf + 0.0155), (-0.0045, yf - 0.001, zf + 0.0195), (0, yf - 0.001, zf + 0.0208),
                              (0.0045, yf - 0.001, zf + 0.0195), (0.0085, yf, zf + 0.0155)], 0.0032, "MAT_Gold", sides=8, up=(0, 1, 0)))
    brow = [(-0.0675 + 0.135 * i / 14, yf - 0.0005, zf + 0.0185 + 0.0075 * math.cos(((-0.0675 + 0.135 * i / 14) / 0.072) * math.pi * 0.5)) for i in range(15)]
    P.append(sweep("brow", brow, 0.0026, "MAT_Gold", sides=8, up=(0, 1, 0)))
    settle(P)
    return P


@item("retro_mic")
def retro_mic():
    P = []
    P.append(C.loft("mic_base", [(0.0, 0.043, 0.043), (0.003, 0.047, 0.047), (0.011, 0.046, 0.046),
                                 (0.017, 0.040, 0.040), (0.020, 0.030, 0.030)], "MAT_ColMicBlack", segments=32))
    P.append(C.torus("mic_bgold1", 0.0455, 0.0028, (0, 0, 0.010), "MAT_Gold", seg_major=36, seg_minor=8))
    P.append(C.torus("mic_bgold2", 0.040, 0.0022, (0, 0, 0.0175), "MAT_GoldBrushed", seg_major=32, seg_minor=8))
    P.append(C.cyl("mic_bplate", 0.031, 0.003, (0, 0, 0.0205), "MAT_Gold", verts=28, bevel=0.001))
    P.append(C.loft("mic_handle", [(0.020, 0.018, 0.018), (0.030, 0.0165, 0.0165), (0.052, 0.0145, 0.0145),
                                   (0.076, 0.0138, 0.0138), (0.094, 0.0155, 0.0155)], "MAT_ColMicBlack", segments=28))
    for z, R, m in ((0.031, 0.0172, "MAT_Gold"), (0.048, 0.0156, "MAT_GoldBrushed"), (0.066, 0.0152, "MAT_GoldBrushed"), (0.083, 0.0158, "MAT_Gold")):
        P.append(C.torus(f"mic_gr{z}", R, 0.0021, (0, 0, z), m, seg_major=28, seg_minor=8))
    P.append(C.box("mic_sw", (0.011, 0.004, 0.020), (0, -0.0142, 0.057), "MAT_Gold", bevel=0.0018, seg=2))
    P.append(C.sphere("mic_swgem", 0.0028, (0, -0.0168, 0.062), "MAT_GemRuby", seg=12, rings=8))
    P.append(C.cyl("mic_swled", 0.0018, 0.002, (0, -0.0166, 0.052), "MAT_ColLEDGreen", verts=12, rot=(rad(90), 0, 0)))
    # gold collar
    P.append(C.loft("mic_collar", [(0.090, 0.015, 0.015), (0.094, 0.022, 0.022), (0.100, 0.0275, 0.0275),
                                   (0.106, 0.0245, 0.0245), (0.110, 0.0235, 0.0235)], "MAT_Gold", segments=32))
    P.append(C.torus("mic_col_r1", 0.0272, 0.0026, (0, 0, 0.100), "MAT_GoldBrushed", seg_major=36, seg_minor=8))
    P.append(C.torus("mic_col_r2", 0.0238, 0.0022, (0, 0, 0.109), "MAT_Gold", seg_major=32, seg_minor=8))
    # capsule head
    hc, hr, hz = 0.145, 0.0305, 1.32
    P.append(C.sphere("mic_head", hr, (0, 0, hc), "MAT_Silver", scale=(1, 1, hz), seg=36, rings=20))
    for k, z in enumerate((0.124, 0.133, 0.142, 0.151, 0.159, 0.166)):
        rr = math.sqrt(max(hr * hr - ((z - hc) / hz) ** 2, 1e-6)) + 0.0006
        P.append(C.torus(f"mic_hgr{k}", rr, 0.0017, (0, 0, z), "MAT_Chrome", seg_major=36, seg_minor=6))
    for j in range(16):
        phi = TAU * j / 16
        az = Vector((-math.sin(phi), math.cos(phi), 0))
        pts = []
        for i in range(11):
            t = rad(-68 + 136 * i / 10)
            pts.append((0.0312 * math.cos(t) * math.cos(phi), 0.0312 * math.cos(t) * math.sin(phi), hc + hz * 0.0312 * math.sin(t)))
        P.append(sweep(f"mic_vbar{j}", pts, 0.0015, "MAT_Chrome", sides=6, up=az))
    P.append(C.torus("mic_headband", 0.0312, 0.0022, (0, 0, hc), "MAT_Chrome", seg_major=36, seg_minor=8))
    P.append(C.sphere("mic_finial", 0.0055, (0, 0, hc + hz * hr - 0.0005), "MAT_Gold", seg=14, rings=8))
    return P


@item("gold_trophy")
def gold_trophy():
    P = []
    P.append(C.box("tr_b1", (0.088, 0.088, 0.022), (0, 0, 0.011), "MAT_ColMarble", bevel=0.0045, seg=3))
    P.append(C.box("tr_b2", (0.074, 0.074, 0.010), (0, 0, 0.027), "MAT_ColMarble", bevel=0.0028, seg=2))
    P.append(C.box("tr_b3", (0.066, 0.066, 0.006), (0, 0, 0.035), "MAT_Gold", bevel=0.0018, seg=2))
    P.append(C.box("tr_plaque", (0.040, 0.003, 0.013), (0, -0.0448, 0.0115), "MAT_Gold", bevel=0.0012, seg=2))
    P.append(plate("tr_plaque_star", [((0.0046 if i % 2 == 0 else 0.002) * math.cos(rad(90 + i * 36)), 0.0055 * math.sin(rad(90 + i * 36))) for i in range(10)],
                   0.002, "MAT_GoldBrushed", loc=(0, -0.0466, 0.0115), bevel=0.0004, seg=1))
    P.append(C.loft("tr_stem", [(0.036, 0.030, 0.030), (0.041, 0.024, 0.024), (0.048, 0.0125, 0.0125), (0.055, 0.0085, 0.0085),
                                (0.061, 0.013, 0.013), (0.068, 0.021, 0.021), (0.075, 0.019, 0.019), (0.082, 0.026, 0.026)],
                   "MAT_Gold", segments=28))
    P.append(C.sphere("tr_knop", 0.012, (0, 0, 0.056), "MAT_Gold", scale=(1, 1, 0.62), seg=20, rings=12))
    zs = [0.080, 0.090, 0.105, 0.125, 0.150, 0.170, 0.180, 0.1845]
    rs = [0.016, 0.028, 0.038, 0.045, 0.048, 0.0475, 0.046, 0.0465]
    P.append(C.loft("tr_cup", list(zip(zs, rs, rs)), "MAT_Gold", segments=32))
    P.append(C.torus("tr_rim", 0.0465, 0.0034, (0, 0, 0.184), "MAT_GoldBrushed", seg_major=36, seg_minor=10))
    P.append(C.loft("tr_inner", [(0.1838, 0.0425, 0.0425), (0.170, 0.044, 0.044), (0.150, 0.0445, 0.0445),
                                 (0.125, 0.041, 0.041), (0.105, 0.034, 0.034), (0.088, 0.020, 0.020)], "MAT_ColGoldGlow", segments=32))
    for j in range(16):
        phi = TAU * j / 16
        pts = []
        for z in (0.090, 0.104, 0.122, 0.142, 0.162, 0.178):
            rr = lerp_tab(z, zs, rs) + 0.0008
            pts.append((rr * math.cos(phi), rr * math.sin(phi), z))
        P.append(sweep(f"tr_fl{j}", pts, 0.0015, "MAT_ColGoldGlow", sides=6, up=(0, 0, 1)))
    # medallion with star on the cup front
    my = -(lerp_tab(0.140, zs, rs) + 0.001)
    P.append(C.cyl("tr_med", 0.0175, 0.005, (0, my, 0.140), "MAT_GoldBrushed", verts=24, rot=(rad(90), 0, 0), bevel=0.0012))
    star = [((0.0125 if i % 2 == 0 else 0.0052) * math.cos(rad(90 + i * 36)), 0.0125 * (1 if i % 2 == 0 else 0.42) * math.sin(rad(90 + i * 36))) for i in range(10)]
    P.append(plate("tr_star", star, 0.005, "MAT_ColGoldGlow", loc=(0, my - 0.0038, 0.140), bevel=0.0008, seg=1))
    for sx in (-1, 1):
        hp = [(0.044 * sx, 0, 0.166), (0.058 * sx, 0, 0.177), (0.070 * sx, 0, 0.178), (0.075 * sx, 0, 0.165),
              (0.073 * sx, 0, 0.146), (0.062 * sx, 0, 0.126), (0.046 * sx, 0, 0.112), (0.040 * sx, 0, 0.110)]
        P.append(sweep(f"tr_h{sx}", hp, [0.0042, 0.0038, 0.0040, 0.0038, 0.0036, 0.0036, 0.0040, 0.0044], "MAT_Gold", sides=10, up=(0, 1, 0)))
        P.append(C.sphere(f"tr_hb1{sx}", 0.006, (0.044 * sx, 0, 0.166), "MAT_GoldBrushed", seg=14, rings=8))
        P.append(C.sphere(f"tr_hb2{sx}", 0.006, (0.041 * sx, 0, 0.1105), "MAT_GoldBrushed", seg=14, rings=8))
    return P


def gem_at(name, r, loc, axis, mat="MAT_GemDiamond", cut=8, depth=1.0, crown=0.42, table=0.56):
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    return brilliant(name, r, loc, mat, cut=cut, rot=tuple(q.to_euler()), depth=depth, crown=crown, table=table)


def oct_ring(z, s=1.0, a=0.030, b=0.017, c=0.011, spin=0.0):
    pts = [(a - c, b), (a, b - c), (a, -(b - c)), (a - c, -b), (-(a - c), -b), (-a, -(b - c)), (-a, b - c), (-(a - c), b)]
    out = []
    for x, y in pts:
        x, y = x * s, y * s
        if spin:
            x, y = x * math.cos(spin) - y * math.sin(spin), x * math.sin(spin) + y * math.cos(spin)
        out.append((x, y, z))
    return out


def ngon_ring(z, r, n=8, off=0.0):
    return [(r * math.cos(off + TAU * i / n), r * math.sin(off + TAU * i / n), z) for i in range(n)]


@item("champagne")
def champagne():
    P = []
    bz = [0.0, 0.003, 0.010, 0.060, 0.096, 0.112, 0.126, 0.138, 0.148, 0.158, 0.172, 0.176]
    br = [0.033, 0.0365, 0.0372, 0.0372, 0.0368, 0.035, 0.029, 0.021, 0.0155, 0.0135, 0.0135, 0.0125]
    P.append(C.loft("ch_bottle", list(zip(bz, br, br)), "MAT_GlassBottle", segments=32))
    P.append(C.torus("ch_foot", 0.0345, 0.0022, (0, 0, 0.0035), "MAT_Gold", seg_major=32, seg_minor=8))
    P.append(C.cyl("ch_label", 0.0384, 0.048, (0, 0, 0.053), "MAT_Gold", verts=36))
    for z in (0.0305, 0.0755):
        P.append(C.torus(f"ch_lring{z}", 0.0384, 0.0016, (0, 0, z), "MAT_GoldBrushed", seg_major=36, seg_minor=8))
    P.append(plate("ch_shield", [(-0.012, 0.015), (0.012, 0.015), (0.012, -0.006), (0, -0.017), (-0.012, -0.006)], 0.0035,
                   "MAT_GoldBrushed", loc=(0, -0.0385, 0.053), bevel=0.001, seg=2))
    P.append(brilliant("ch_gem", 0.0052, (0, -0.0422, 0.054), "MAT_GemSapphire", cut=8, rot=(rad(90), 0, 0)))
    P.append(sweep("ch_crest", [(-0.008, -0.0412, 0.0475), (-0.004, -0.042, 0.0455), (0, -0.0422, 0.0445), (0.004, -0.042, 0.0455), (0.008, -0.0412, 0.0475)],
                   0.0011, "MAT_Gold", sides=6, up=(0, 1, 0)))
    # gold foil neck + capsule
    P.append(C.loft("ch_foil", [(0.150, 0.0165, 0.0165), (0.153, 0.0178, 0.0178), (0.160, 0.0166, 0.0166), (0.171, 0.0162, 0.0162),
                                 (0.179, 0.0168, 0.0168), (0.192, 0.0172, 0.0172), (0.196, 0.0156, 0.0156), (0.199, 0.0166, 0.0166),
                                 (0.202, 0.0135, 0.0135)], "MAT_Gold", segments=28))
    for z, R in ((0.154, 0.0178), (0.171, 0.0166), (0.186, 0.0176)):
        P.append(C.torus(f"ch_fring{z}", R, 0.0016, (0, 0, z), "MAT_GoldBrushed", seg_major=28, seg_minor=6))
    # overflowing foam crown
    foam = [((0, 0, 0.198), 0.016, (1.0, 0.96, 0.78)), ((0.007, -0.011, 0.201), 0.0105, (1, 1, 0.85)), ((0.015, -0.008, 0.190), 0.0082, (1, 1, 0.9)),
            ((0.0185, -0.003, 0.178), 0.0062, (0.9, 0.9, 1.05)), ((0.017, -0.007, 0.166), 0.0046, (0.9, 0.9, 1.1)),
            ((-0.010, -0.012, 0.195), 0.0085, (1, 1, 0.9)), ((-0.016, -0.006, 0.184), 0.0062, (0.9, 0.9, 1.05)),
            ((-0.014, -0.011, 0.171), 0.0044, (0.9, 0.9, 1.1)), ((0.002, -0.016, 0.205), 0.0068, (1, 1, 0.85)),
            ((0.001, 0.001, 0.208), 0.0092, (1.05, 1.0, 0.8)), ((-0.0075, 0.005, 0.211), 0.0052, (1, 1, 0.85)),
            ((0.008, 0.004, 0.210), 0.0048, (1, 1, 0.85)), ((0.001, -0.006, 0.2145), 0.0042, (1, 1, 0.9)),
            ((0.012, 0.009, 0.199), 0.0064, (1, 1, 0.85)), ((-0.012, 0.008, 0.200), 0.006, (1, 1, 0.85))]
    for i, (loc, r, sc) in enumerate(foam):
        P.append(C.sphere(f"ch_foam{i}", r, loc, "MAT_ColFoam", scale=sc, seg=16, rings=10))
    # rising bubbles on the glass
    for i in range(18):
        a = TAU * (i * 0.381966)
        z = 0.016 + 0.094 * ((i * 0.618034) % 1.0)
        rb = lerp_tab(z, bz, br) + 0.0002
        r = 0.0022 + 0.0018 * ((i * 0.37) % 1.0)
        P.append(C.sphere(f"ch_bub{i}", r, (rb * math.cos(a), rb * math.sin(a), z), "MAT_ColBubble", scale=(1, 1, 1.15), seg=10, rings=6))
    xform(P, Matrix.Rotation(rad(17), 4, 'Y'))
    settle(P)
    return P


@item("diamond_ring")
def diamond_ring():
    P = []; cz = 0.036; R = 0.0305
    ry = (rad(90), 0, 0)
    P.append(C.torus("rg_band", R, 0.0048, (0, 0, cz), "MAT_Gold", rot=ry, seg_major=56, seg_minor=14))
    P.append(C.torus("rg_e1", R + 0.0036, 0.0016, (0, 0, cz), "MAT_GoldBrushed", rot=ry, seg_major=56, seg_minor=8))
    P.append(C.torus("rg_e2", R - 0.0036, 0.0016, (0, 0, cz), "MAT_GoldBrushed", rot=ry, seg_major=56, seg_minor=8))
    P.append(C.loft("rg_basket", [(0.064, 0.007, 0.007), (0.070, 0.012, 0.012), (0.078, 0.016, 0.016),
                                  (0.086, 0.019, 0.019), (0.0925, 0.0208, 0.0208)], "MAT_Gold", segments=24))
    P.append(C.torus("rg_rail", 0.0218, 0.0021, (0, 0, 0.0925), "MAT_Gold", seg_major=36, seg_minor=8))
    for j in range(6):
        a = TAU * j / 6 + rad(30)
        c, s = math.cos(a), math.sin(a)
        pts = [(0.0205 * c, 0.0205 * s, 0.086), (0.0245 * c, 0.0245 * s, 0.0965), (0.0232 * c, 0.0232 * s, 0.102),
               (0.019 * c, 0.019 * s, 0.1045)]
        P.append(sweep(f"rg_prong{j}", pts, [0.0023, 0.0021, 0.0019, 0.0016], "MAT_Gold", sides=8, up=(0, 0, 1)))
    # centre stone
    P.append(brilliant("rg_stone", 0.022, (0, 0, 0.094), "MAT_GemDiamond", cut=10, depth=0.9, crown=0.52, table=0.56))
    # halo of small brilliants
    P.append(C.torus("rg_halo_r", 0.0312, 0.0019, (0, 0, 0.0935), "MAT_Gold", seg_major=40, seg_minor=8))
    for j in range(12):
        a = TAU * j / 12 + rad(15)
        axis = (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.93)
        P.append(gem_at(f"rg_h{j}", 0.0052, (0.0298 * math.cos(a), 0.0298 * math.sin(a), 0.0945), axis, "MAT_GemDiamond", cut=8, depth=0.8))
    for j in range(12):
        a = TAU * (j + 0.5) / 12 + rad(15)
        axis = (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.66)
        P.append(gem_at(f"rg_h2{j}", 0.0034, (0.0345 * math.cos(a), 0.0345 * math.sin(a), 0.0925), axis, "MAT_GemDiamond", cut=6, depth=0.7))
    # shoulder pavé stones following the band
    for sx in (-1, 1):
        for k, deg in enumerate((26, 42, 58)):
            t = rad(deg)
            x = sx * (R + 0.001) * math.sin(t); z = cz + (R + 0.001) * math.cos(t)
            P.append(gem_at(f"rg_sh{sx}{k}", 0.0046 if k < 2 else 0.0038, (x, -0.0048, z), (sx * 0.25 * math.sin(t), -0.95, 0.25 * math.cos(t)),
                            "MAT_GemDiamond", cut=8, depth=0.7))
            P.append(C.torus(f"rg_shb{sx}{k}", 0.0024, 0.001, (x, -0.003, z), "MAT_Gold", rot=(rad(90), 0, 0), seg_major=12, seg_minor=6))
    settle(P)
    return P


@item("rubber_duck")
def rubber_duck():
    P = []
    Y = "MAT_DuckYellow"; B = "MAT_BeakOrange"
    P.append(C.sphere("dk_body", 0.040, (0, 0.008, 0.035), Y, scale=(0.98, 1.22, 0.85), seg=28, rings=18))
    P.append(C.sphere("dk_neck", 0.026, (0, -0.018, 0.056), Y, scale=(0.95, 0.95, 1.0), seg=20, rings=12))
    P.append(C.sphere("dk_head", 0.0275, (0, -0.024, 0.080), Y, scale=(1.0, 1.05, 0.98), seg=28, rings=18))
    P.append(sweep("dk_tail", [(0, 0.042, 0.052), (0, 0.052, 0.060), (0, 0.058, 0.072), (0, 0.058, 0.086)],
                   [0.019, 0.013, 0.007, 0.0022], Y, sides=14))
    P.append(C.sphere("dk_bill_u", 0.015, (0, -0.047, 0.0755), B, scale=(1.28, 1.18, 0.42), seg=20, rings=12))
    P.append(C.sphere("dk_bill_l", 0.012, (0, -0.0455, 0.0695), B, scale=(1.18, 1.08, 0.34), seg=18, rings=10))
    for sx in (-1, 1):
        P.append(C.sphere(f"dk_wing{sx}", 0.028, (0.0365 * sx, 0.012, 0.043), Y, scale=(0.30, 0.95, 0.62), rot=(0, rad(-16 * sx), 0), seg=20, rings=12))
        P.append(C.sphere(f"dk_eye{sx}", 0.0043, (0.017 * sx, -0.0452, 0.0883), "MAT_ColEye", seg=14, rings=10))
        P.append(C.sphere(f"dk_eyehl{sx}", 0.0015, (0.0182 * sx, -0.0482, 0.0898), "MAT_WhiteGloss", seg=8, rings=6))
        P.append(C.sphere(f"dk_cheek{sx}", 0.005, (0.0225 * sx, -0.0395, 0.0775), "MAT_ColPerfume", scale=(0.9, 0.5, 0.7), seg=10, rings=6))
    settle(P)
    return P


@item("perfume")
def perfume():
    P = []
    P.append(stack("pf_glass", [oct_ring(0.004, 0.88), oct_ring(0.009, 0.97), oct_ring(0.012, 1.0), oct_ring(0.072, 1.0),
                                oct_ring(0.080, 0.95), oct_ring(0.087, 0.72), oct_ring(0.091, 0.50)], "MAT_GlassClear"))
    P.append(stack("pf_liquid", [oct_ring(0.010, 0.83), oct_ring(0.013, 0.88), oct_ring(0.055, 0.88), oct_ring(0.061, 0.81),
                                 oct_ring(0.0635, 0.74)], "MAT_ColPerfume"))
    P.append(stack("pf_tray", [oct_ring(0.0, 0.84), oct_ring(0.003, 0.93), oct_ring(0.010, 0.93), oct_ring(0.0135, 0.89)], "MAT_Gold"))
    P.append(C.cyl("pf_neck", 0.0115, 0.018, (0, 0, 0.096), "MAT_Gold", verts=24, bevel=0.0015))
    P.append(C.torus("pf_nr1", 0.012, 0.0022, (0, 0, 0.0905), "MAT_Gold", seg_major=28, seg_minor=8))
    P.append(C.torus("pf_nr2", 0.012, 0.0022, (0, 0, 0.1025), "MAT_GoldBrushed", seg_major=28, seg_minor=8))
    # faceted golden cap (8-sided, flat shaded)
    off = rad(22.5)
    P.append(stack("pf_cap", [ngon_ring(0.104, 0.0155, 8, off), ngon_ring(0.108, 0.0195, 8, off), ngon_ring(0.127, 0.0195, 8, off),
                              ngon_ring(0.133, 0.015, 8, off), ngon_ring(0.137, 0.0085, 8, off)], "MAT_Gold"))
    P.append(C.torus("pf_capring", 0.0196, 0.0018, (0, 0, 0.1275), "MAT_GoldBrushed", seg_major=28, seg_minor=8))
    P.append(brilliant("pf_capgem", 0.006, (0, 0, 0.136), "MAT_GemPink", cut=8, rot=(0, 0, off)))
    # gold bow at the neck front
    for sx in (-1, 1):
        P.append(C.torus(f"pf_bow{sx}", 0.0072, 0.0018, (0.0105 * sx, -0.014, 0.096), "MAT_Gold", rot=(rad(90), rad(28 * sx), rad(12 * sx)), seg_major=20, seg_minor=6))
        P.append(sweep(f"pf_bowtail{sx}", [(0.002 * sx, -0.0135, 0.094), (0.0055 * sx, -0.016, 0.083), (0.0075 * sx, -0.0172, 0.072)],
                       0.0017, "MAT_Gold", sides=6, up=(0, 1, 0)))
    P.append(C.sphere("pf_knot", 0.0034, (0, -0.0138, 0.096), "MAT_GoldBrushed", seg=12, rings=8))
    # hanging tag with ruby
    P.append(sweep("pf_chain", [(0.006, -0.0165, 0.090), (0.011, -0.0175, 0.075), (0.0135, -0.018, 0.061)], 0.0012, "MAT_Gold", sides=6, up=(0, 1, 0)))
    tag = [(0.0135 + 0.0068 * math.cos(TAU * i / 16), 0.0525 + 0.0078 * math.sin(TAU * i / 16)) for i in range(16)]
    P.append(plate("pf_tag", tag, 0.0024, "MAT_Gold", loc=(0, -0.018, 0), bevel=0.0006, seg=1))
    P.append(brilliant("pf_taggem", 0.0032, (0.0135, -0.0205, 0.0525), "MAT_GemRuby", cut=6, rot=(rad(90), 0, 0)))
    # gold corner brackets, front medal and bubbles floating in the perfume
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(C.box(f"pf_trim{sx}{sy}", (0.0038, 0.0038, 0.058), (0.0252 * sx, 0.0132 * sy, 0.042), "MAT_Gold", bevel=0.0012, seg=2))
    P.append(C.box("pf_medal", (0.017, 0.003, 0.019), (0, -0.0182, 0.040), "MAT_Gold", bevel=0.0012, seg=2))
    P.append(plate("pf_medal_d", [(0, 0.0064), (0.0048, 0), (0, -0.0064), (-0.0048, 0)], 0.0025, "MAT_GoldBrushed",
                   loc=(0, -0.0200, 0.040), bevel=0.0006, seg=1))
    for i in range(8):
        a = TAU * (i * 0.3819)
        P.append(C.sphere(f"pf_bub{i}", 0.0018 + 0.0006 * (i % 3), (0.017 * math.cos(a), 0.008 * math.sin(a), 0.017 + 0.0055 * i),
                          "MAT_ColBubble", seg=10, rings=6))
    settle(P)
    return P


@item("retro_camera")
def retro_camera():
    P = []; MINT = "MAT_PlasticMint"; CRM = "MAT_ColCream"
    P.append(C.box("cam_body", (0.134, 0.046, 0.086), (0, 0.004, 0.050), MINT, bevel=0.013, seg=4))
    P.append(C.box("cam_face", (0.130, 0.008, 0.078), (0, -0.019, 0.050), CRM, bevel=0.0038, seg=3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(C.cyl(f"cam_foot{sx}{sy}", 0.005, 0.008, (0.045 * sx, 0.010 + 0.016 * sy, 0.004), "MAT_Rubber", verts=12))
    # lens barrel pointing -Y
    rx = (rad(90), 0, 0)
    P.append(C.cyl("cam_lbase", 0.030, 0.008, (0, -0.026, 0.054), CRM, verts=32, rot=rx, bevel=0.002, seg=2))
    P.append(C.cyl("cam_lbarrel", 0.026, 0.014, (0, -0.034, 0.054), "MAT_Chrome", verts=32, rot=rx, bevel=0.0018, seg=2))
    P.append(C.torus("cam_lgold", 0.0266, 0.0018, (0, -0.031, 0.054), "MAT_Gold", rot=rx, seg_major=32, seg_minor=8))
    P.append(C.cyl("cam_lstep", 0.0225, 0.008, (0, -0.043, 0.054), "MAT_BlackGloss", verts=28, rot=rx, bevel=0.0015))
    P.append(C.torus("cam_lring", 0.0205, 0.0024, (0, -0.047, 0.054), "MAT_Chrome", rot=rx, seg_major=32, seg_minor=8))
    P.append(C.cyl("cam_lglass", 0.0182, 0.004, (0, -0.0465, 0.054), "MAT_ColLens", verts=28, rot=rx))
    P.append(C.torus("cam_lap", 0.0105, 0.0015, (0, -0.0487, 0.054), "MAT_BlackGloss", rot=rx, seg_major=24, seg_minor=6))
    P.append(C.box("cam_lhi", (0.011, 0.0008, 0.0028), (-0.006, -0.0491, 0.0605), "MAT_ColLensHi", rot=(0, rad(35), 0)))
    P.append(C.box("cam_lhi2", (0.004, 0.0008, 0.0018), (0.004, -0.0491, 0.0625), "MAT_ColLensHi", rot=(0, rad(35), 0)))
    # rainbow stripe under the lens
    cols = ("MAT_PlasticRed", "MAT_FoodOrange", "MAT_PlasticYellow", "MAT_LeafGreen", "MAT_PlasticBlue")
    for i, cm in enumerate(cols):
        P.append(C.box(f"cam_rb{i}", (0.0195, 0.009, 0.0065), (-0.040 + i * 0.020, -0.0235, 0.0175), cm, bevel=0.0012, seg=2))
    # viewfinder + flash + shutter
    P.append(C.box("cam_vf", (0.023, 0.007, 0.016), (-0.042, -0.0235, 0.077), "MAT_Chrome", bevel=0.002, seg=2))
    P.append(C.box("cam_vfg", (0.016, 0.004, 0.0095), (-0.042, -0.0262, 0.077), "MAT_ColLens", bevel=0.001, seg=1))
    P.append(C.box("cam_flash", (0.030, 0.006, 0.017), (0.040, -0.0235, 0.077), "MAT_Chrome", bevel=0.0018, seg=2))
    P.append(C.box("cam_flashw", (0.024, 0.004, 0.011), (0.040, -0.0262, 0.077), "MAT_LEDWhite", bevel=0.001, seg=1))
    P.append(C.cyl("cam_sensor", 0.0045, 0.006, (0.057, -0.0245, 0.061), "MAT_Chrome", verts=14, rot=rx, bevel=0.001))
    P.append(C.torus("cam_shcol", 0.0082, 0.0018, (-0.052, -0.024, 0.062), "MAT_Chrome", rot=rx, seg_major=20, seg_minor=6))
    P.append(C.cyl("cam_shut", 0.0068, 0.010, (-0.052, -0.0265, 0.062), "MAT_PlasticRed", verts=20, rot=rx, bevel=0.002, seg=2))
    # top details
    P.append(C.box("cam_slot", (0.104, 0.012, 0.005), (0.0, 0.010, 0.094), "MAT_BlackGloss", bevel=0.0018, seg=2))
    P.append(C.cyl("cam_topbtn", 0.0075, 0.006, (-0.050, 0.000, 0.095), "MAT_Chrome", verts=18, bevel=0.0015))
    P.append(C.cyl("cam_topred", 0.0045, 0.003, (-0.050, 0.000, 0.099), "MAT_PlasticRed", verts=16, bevel=0.001))
    P.append(C.cyl("cam_dial", 0.0065, 0.005, (0.038, -0.002, 0.095), "MAT_BlackGloss", verts=18, bevel=0.0012))
    P.append(C.torus("cam_dialr", 0.0052, 0.0011, (0.038, -0.002, 0.098), "MAT_Gold", seg_major=16, seg_minor=6))
    P.append(C.box("cam_lug", (0.007, 0.013, 0.009), (0.066, 0.014, 0.072), "MAT_Chrome", bevel=0.0018, seg=2))
    # leather wrist strap looping down to the table
    sp = [(0.069, 0.014, 0.072), (0.077, 0.014, 0.062), (0.082, 0.016, 0.042), (0.081, 0.020, 0.022), (0.075, 0.026, 0.008),
          (0.064, 0.032, 0.0045), (0.050, 0.036, 0.0045), (0.038, 0.034, 0.005), (0.030, 0.028, 0.008)]
    P.append(sweep("cam_strap", sp, 0.0028, "MAT_LeatherTan", sides=8))
    P.append(C.box("cam_buckle", (0.008, 0.006, 0.003), (0.029, 0.027, 0.008), "MAT_Gold", bevel=0.0012, seg=2, rot=(0, rad(-20), rad(25))))
    settle(P)
    return P


@item("mini_drone")
def mini_drone():
    P = []; G = "MAT_ColDroneGray"
    P.append(C.box("dr_body", (0.068, 0.054, 0.026), (0, -0.004, 0.040), G, bevel=0.010, seg=3))
    P.append(C.sphere("dr_canopy", 0.024, (0, -0.004, 0.0525), "MAT_BlackGloss", scale=(1.18, 1.08, 0.42), seg=24, rings=12))
    P.append(C.box("dr_stripe", (0.050, 0.004, 0.0025), (0, -0.030, 0.046), "MAT_Gold", bevel=0.001, seg=1))
    P.append(C.sphere("dr_nose", 0.005, (0, -0.032, 0.041), "MAT_Gold", seg=14, rings=8))
    motors = [(0.058, 0.050, 25), (-0.058, 0.050, 115), (-0.058, -0.050, 70), (0.058, -0.050, 160)]
    for k, (mx, my, pang) in enumerate(motors):
        sx, sy = (1 if mx > 0 else -1), (1 if my > 0 else -1)
        P.append(C.tube(f"dr_arm{k}", (0.022 * sx, 0.015 * sy - 0.004, 0.040), (mx * 0.95, my * 0.95, 0.041), 0.0056, "MAT_Carbon", verts=12))
        P.append(C.tube(f"dr_slv{k}", (mx * 0.78, my * 0.78, 0.0405), (mx * 0.95, my * 0.95, 0.041), 0.0066, "MAT_GoldBrushed", verts=12))
        P.append(C.cyl(f"dr_mbot{k}", 0.0065, 0.010, (mx, my, 0.036), "MAT_BlackGloss", verts=16, bevel=0.0015))
        P.append(C.cyl(f"dr_motor{k}", 0.010, 0.022, (mx, my, 0.050), "MAT_BlackMetal", verts=20, bevel=0.0015))
        P.append(C.cyl(f"dr_mcap{k}", 0.0115, 0.004, (mx, my, 0.0615), "MAT_Gold", verts=20, bevel=0.0012))
        P.append(C.cyl(f"dr_hub{k}", 0.005, 0.009, (mx, my, 0.066), "MAT_Chrome", verts=14, bevel=0.001))
        for b in (0, 1):
            a = rad(pang + 180 * b)
            dx, dy = math.cos(a), math.sin(a)
            P.append(C.sphere(f"dr_blade{k}{b}", 0.023, (mx + dx * 0.021, my + dy * 0.021, 0.0665), "MAT_ColBlade",
                              scale=(1.0, 0.20, 0.055), rot=(rad(12), 0, a), seg=18, rings=8))
            P.append(C.sphere(f"dr_tip{k}{b}", 0.006, (mx + dx * 0.0415, my + dy * 0.0415, 0.0665), "MAT_PlasticWhite",
                              scale=(1.0, 0.55, 0.22), rot=(rad(12), 0, a), seg=10, rings=6))
        # prop guard ring + struts
        P.append(C.torus(f"dr_guard{k}", 0.047, 0.0022, (mx, my, 0.066), G, seg_major=30, seg_minor=6))
        for s in (0, 1, 2):
            sa = rad(90 + s * 120 + pang)
            P.append(C.tube(f"dr_gs{k}{s}", (mx + 0.009 * math.cos(sa), my + 0.009 * math.sin(sa), 0.061),
                            (mx + 0.0455 * math.cos(sa), my + 0.0455 * math.sin(sa), 0.0655), 0.0016, G, verts=6))
        # landing legs
        P.append(C.tube(f"dr_leg{k}", (mx * 0.86, my * 0.86, 0.034), (mx * 1.02, my * 1.02, 0.005), 0.0028, "MAT_Carbon", verts=8))
        P.append(C.sphere(f"dr_foot{k}", 0.0048, (mx * 1.02, my * 1.02, 0.0048), "MAT_Rubber", seg=12, rings=8))
    # gimbal camera facing -Y
    rx = (rad(90), 0, 0)
    P.append(C.box("dr_gmount", (0.012, 0.012, 0.010), (0, -0.026, 0.032), G, bevel=0.002, seg=2))
    P.append(C.box("dr_gimbal", (0.024, 0.020, 0.022), (0, -0.038, 0.027), "MAT_BlackGloss", bevel=0.0045, seg=3))
    P.append(C.cyl("dr_glens", 0.0085, 0.008, (0, -0.048, 0.027), "MAT_BlackMetal", verts=22, rot=rx, bevel=0.0012))
    P.append(C.cyl("dr_gglass", 0.0064, 0.003, (0, -0.052, 0.027), "MAT_ColLens", verts=20, rot=rx))
    P.append(C.torus("dr_gring", 0.0086, 0.0013, (0, -0.051, 0.027), "MAT_Gold", rot=rx, seg_major=22, seg_minor=6))
    for sx in (-1, 1):
        P.append(C.sphere(f"dr_led{sx}", 0.0036, (0.022 * sx, -0.030, 0.034), "MAT_ColLEDGreen", seg=14, rings=8))
        P.append(C.sphere(f"dr_ledr{sx}", 0.0028, (0.020 * sx, 0.021, 0.045), "MAT_NeonRed", seg=12, rings=6))
    settle(P)
    return P


@item("pearl_necklace")
def pearl_necklace():
    P = []; V = "MAT_FabricVelvetNavy"
    P.append(C.box("pn_base", (0.134, 0.092, 0.013), (0, 0, 0.0075), V, bevel=0.005, seg=3))
    P.append(C.box("pn_pillow", (0.122, 0.080, 0.020), (0, 0, 0.021), V, bevel=0.0095, seg=4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(C.sphere(f"pn_foot{sx}{sy}", 0.0046, (0.054 * sx, 0.034 * sy, 0.0038), "MAT_Gold", seg=12, rings=8))
    N = 31; rx, ry, cy, zt = 0.046, 0.027, -0.003, 0.0312
    for i in range(N):
        a = TAU * i / N
        c = math.cos(a)
        r = 0.0037 + 0.0041 * (0.5 + 0.5 * c)
        P.append(C.sphere(f"pn_pearl{i}", r, (rx * math.sin(a), cy - ry * c, zt + r * 0.78), "MAT_Pearl", scale=(1, 1, 0.96), seg=16, rings=10))
        a2 = TAU * (i + 0.5) / N; c2 = math.cos(a2)
        r2 = 0.0037 + 0.0041 * (0.5 + 0.5 * c2)
        P.append(C.sphere(f"pn_sp{i}", 0.0017, (rx * math.sin(a2), cy - ry * c2, zt + r2 * 0.4), "MAT_Gold", seg=8, rings=6))
    # gold clasp at the back
    by = cy + ry
    P.append(C.cyl("pn_clasp", 0.0042, 0.015, (0, by, zt + 0.0055), "MAT_Gold", verts=18, rot=(0, rad(90), 0), bevel=0.0012))
    for sx in (-1, 1):
        P.append(C.torus(f"pn_clsr{sx}", 0.0042, 0.0014, (0.0085 * sx, by, zt + 0.0055), "MAT_GoldBrushed", rot=(0, rad(90), 0), seg_major=16, seg_minor=6))
    P.append(sweep("pn_chain", [(0.012, by, zt + 0.0055), (0.017, by + 0.002, zt + 0.0045), (0.021, by + 0.004, zt + 0.003),
                                (0.024, by + 0.005, zt + 0.0012)], 0.0012, "MAT_Gold", sides=6, up=(0, 0, 1)))
    P.append(C.sphere("pn_chainbead", 0.0022, (0.0245, by + 0.005, zt + 0.0012), "MAT_Gold", seg=10, rings=6))
    # ruby pendant hanging over the front edge
    fy = cy - ry
    P.append(sweep("pn_pchain", [(0, fy, zt + 0.006), (0, fy - 0.006, 0.034), (0, -0.040, 0.031), (0, -0.0465, 0.021)], 0.0013, "MAT_Gold", sides=6, up=(1, 0, 0)))
    P.append(C.torus("pn_bezel", 0.0082, 0.0018, (0, -0.0488, 0.0125), "MAT_Gold", rot=(rad(90), 0, 0), seg_major=24, seg_minor=8))
    P.append(brilliant("pn_gem", 0.0068, (0, -0.0498, 0.0125), "MAT_GemRuby", cut=8, rot=(rad(90), 0, 0), depth=0.7, crown=0.45))
    P.append(C.sphere("pn_bail", 0.0024, (0, -0.0472, 0.0212), "MAT_Gold", seg=10, rings=6))
    for a in (rad(35), rad(-35)):
        P.append(brilliant(f"pn_sg{a:.2f}", 0.0028, (0.012 * math.sin(a) * 3.2, -0.0405 - 0.011 * math.cos(a) * 0.9, 0.0095),
                           "MAT_GemDiamond", cut=6, rot=(rad(75), 0, 0)))
    settle(P)
    return P


@item("gold_watch")
def gold_watch():
    P = []; cz = 0.038; rxe, rze = 0.050, 0.034; NL = 26
    for i in range(NL):
        t = TAU * i / NL
        x = rxe * math.cos(t); z = cz + rze * math.sin(t)
        tx = -rxe * math.sin(t); tz = rze * math.cos(t)
        th = math.atan2(-tz, tx)
        mat = "MAT_Gold" if i % 2 == 0 else "MAT_GoldBrushed"
        P.append(C.box(f"gw_link{i}", (0.0138, 0.026, 0.0088), (x, 0, z), mat, bevel=0.0022, seg=2, rot=(0, th, 0)))
        if i % 2 == 0:
            P.append(C.sphere(f"gw_pin{i}", 0.0022, (x * 1.058, 0, cz + (z - cz) * 1.08), "MAT_ColGoldGlow", seg=8, rings=6))
    cc = (0, -0.004, 0.080); rx = (rad(90), 0, 0)
    P.append(C.cyl("gw_case", 0.027, 0.014, cc, "MAT_Gold", verts=40, rot=rx, bevel=0.002, seg=2))
    P.append(C.torus("gw_bezel", 0.0262, 0.003, (0, -0.0142, 0.080), "MAT_Gold", rot=rx, seg_major=44, seg_minor=10))
    P.append(C.torus("gw_bezel2", 0.0292, 0.0013, (0, -0.0105, 0.080), "MAT_GoldBrushed", rot=rx, seg_major=44, seg_minor=6))
    P.append(C.cyl("gw_dial", 0.0228, 0.002, (0, -0.0118, 0.080), "MAT_ColDialBlue", verts=40, rot=rx))
    P.append(C.torus("gw_track", 0.0198, 0.0007, (0, -0.0130, 0.080), "MAT_GoldBrushed", rot=rx, seg_major=40, seg_minor=6))
    P.append(C.cyl("gw_crystal", 0.0238, 0.0022, (0, -0.0158, 0.080), "MAT_GlassClear", verts=40, rot=rx))
    for h in range(12):
        th = TAU * h / 12
        big = h % 3 == 0
        P.append(C.box(f"gw_idx{h}", (0.0028 if big else 0.002, 0.0016, 0.0062 if big else 0.004),
                       (0.0178 * math.sin(th), -0.0132, 0.080 + 0.0178 * math.cos(th)),
                       "MAT_ColGoldGlow" if big else "MAT_Gold", bevel=0.0005, seg=1, rot=(0, th, 0)))
    P.append(C.box("gw_date", (0.0052, 0.0015, 0.0042), (0.0105, -0.0134, 0.080), "MAT_WhiteGloss", bevel=0.0006, seg=1))
    for nm, ang, ln, wd, mt in (("gw_hand_h", 305, 0.0105, 0.0030, "MAT_Gold"), ("gw_hand_m", 60, 0.0158, 0.0022, "MAT_ColGoldGlow"),
                                ("gw_hand_s", 168, 0.0172, 0.0009, "MAT_ColGoldGlow")):
        a = rad(ang); dx, dz = math.sin(a), math.cos(a)
        P.append(C.box(nm, (wd, 0.0012, ln), (dx * (ln * 0.5 - 0.0018), -0.0144, 0.080 + dz * (ln * 0.5 - 0.0018)), mt,
                       bevel=0.0004, seg=1, rot=(0, a, 0)))
    P.append(C.cyl("gw_pin_c", 0.0026, 0.004, (0, -0.0148, 0.080), "MAT_Gold", verts=14, rot=rx, bevel=0.0008))
    P.append(C.cyl("gw_crown", 0.0046, 0.007, (0.0305, -0.004, 0.080), "MAT_Gold", verts=18, rot=(0, rad(90), 0), bevel=0.0012))
    P.append(C.torus("gw_crownr", 0.0046, 0.0012, (0.0332, -0.004, 0.080), "MAT_GoldBrushed", rot=(0, rad(90), 0), seg_major=16, seg_minor=6))
    for dz in (-0.0105, 0.0105):
        P.append(C.cyl(f"gw_push{dz}", 0.003, 0.006, (0.0295, -0.004, 0.080 + dz), "MAT_GoldBrushed", verts=14, rot=(0, rad(90), 0), bevel=0.0008))
    settle(P)
    return P


@item("golden_key")
def golden_key():
    P = []; ry = (0, rad(90), 0)
    bx = -0.050
    P.append(C.torus("ky_bow", 0.026, 0.0052, (bx, 0, 0), "MAT_Gold", seg_major=44, seg_minor=12))
    for i, (dx, dy) in enumerate(((0.011, 0), (-0.011, 0), (0, 0.011), (0, -0.011))):
        P.append(C.torus(f"ky_q{i}", 0.0105, 0.0031, (bx + dx, dy, 0), "MAT_GoldBrushed", seg_major=26, seg_minor=8))
    P.append(C.torus("ky_gemring", 0.0056, 0.0018, (bx, 0, 0.0035), "MAT_Gold", seg_major=18, seg_minor=8))
    P.append(brilliant("ky_ruby", 0.0056, (bx, 0, 0.0035), "MAT_GemRuby", cut=8))
    for i in range(4):
        a = rad(45 + 90 * i)
        P.append(C.sphere(f"ky_knob{i}", 0.0032, (bx + 0.0285 * math.cos(a), 0.0285 * math.sin(a), 0.0015), "MAT_ColGoldGlow", seg=12, rings=8))
    # collar between bow and shaft
    P.append(C.cyl("ky_col1", 0.0082, 0.009, (-0.0225, 0, 0), "MAT_Gold", verts=22, rot=ry, bevel=0.0022, seg=2))
    P.append(C.torus("ky_colr1", 0.0086, 0.0022, (-0.0225, 0, 0), "MAT_GoldBrushed", rot=ry, seg_major=24, seg_minor=8))
    P.append(C.sphere("ky_bead", 0.0068, (-0.0145, 0, 0), "MAT_Gold", seg=18, rings=10))
    P.append(C.cyl("ky_col2", 0.0062, 0.008, (-0.0075, 0, 0), "MAT_Gold", verts=20, rot=ry, bevel=0.0018, seg=2))
    P.append(C.torus("ky_colr2", 0.0066, 0.0019, (-0.004, 0, 0), "MAT_GoldBrushed", rot=ry, seg_major=20, seg_minor=8))
    for sy in (-1, 1):
        P.append(C.torus(f"ky_scroll{sy}", 0.0048, 0.0018, (-0.0225, 0.0105 * sy, 0), "MAT_Gold", seg_major=18, seg_minor=6))
    P.append(brilliant("ky_sapph", 0.0034, (-0.0135, 0, 0.006), "MAT_GemSapphire", cut=6, rot=(0, rad(90), 0)))
    # shaft with twisted mid-section and collars
    P.append(C.cyl("ky_shaft", 0.0048, 0.080, (0.032, 0, 0), "MAT_Gold", verts=20, rot=ry))
    P.append(C.cyl("ky_shaft2", 0.0056, 0.012, (0.070, 0, 0), "MAT_Gold", verts=20, rot=ry, r2=0.0048))
    for x, R in ((0.010, 0.0058), (0.046, 0.0056), (0.062, 0.0062)):
        P.append(C.torus(f"ky_ring{x}", R, 0.0017, (x, 0, 0), "MAT_GoldBrushed", rot=ry, seg_major=20, seg_minor=6))
    helix = [(0.022 + 0.018 * i / 26, 0.0060 * math.cos(TAU * 2.2 * i / 26), 0.0060 * math.sin(TAU * 2.2 * i / 26)) for i in range(27)]
    P.append(sweep("ky_helix", helix, 0.0013, "MAT_ColGoldGlow", sides=6, up=(1, 0, 0)))
    P.append(octa_at("ky_tip", (0.0785, 0, 0), (1, 0, 0), 0.0135, 0.0075, 0.0135, "MAT_Gold"))
    # ornate stepped bit (teeth)
    P.append(C.box("ky_bit0", (0.023, 0.011, 0.0056), (0.0625, 0.008, 0), "MAT_Gold", bevel=0.0016, seg=2))
    P.append(C.box("ky_toothA", (0.0072, 0.013, 0.0052), (0.0555, 0.0185, 0), "MAT_Gold", bevel=0.0016, seg=2))
    P.append(C.box("ky_toothB", (0.0072, 0.018, 0.0052), (0.0645, 0.021, 0), "MAT_Gold", bevel=0.0016, seg=2))
    P.append(C.box("ky_toothC", (0.0045, 0.009, 0.0050), (0.0715, 0.0165, 0), "MAT_GoldBrushed", bevel=0.0014, seg=2))
    P.append(C.box("ky_bitgem", (0.0052, 0.0042, 0.0062), (0.060, 0.0045, 0), "MAT_ColGoldGlow", bevel=0.0014, seg=2))
    for dx in (-0.009, 0.009):
        P.append(C.sphere(f"ky_bitdot{dx}", 0.0022, (0.0625 + dx, 0.008, 0.003), "MAT_GemRuby", seg=10, rings=6))
    xform(P, Matrix.Rotation(rad(-24), 4, 'Z'))
    settle(P)
    return P


@item("gem_shell")
def gem_shell():
    P = []; tilt = rad(-15); org = Vector((0, 0.016, 0.012))
    Rm = Matrix.Rotation(tilt, 4, 'X')
    def world(lp):
        return org + (Rm @ Vector(lp))
    A = rad(68); R0 = 0.075; RIBS = 9; NU = RIBS * 8; NV = 9
    def sp(u, v, off=0.0):
        R = R0 * v * (1 + 0.05 * math.cos(RIBS * math.pi * u) * v)
        a = u * A
        ridge = 0.5 + 0.5 * math.cos(RIBS * math.pi * u)
        y = 0.030 * (v ** 1.7) + 0.0045 * v * (ridge ** 1.4) - 0.007 * (u * u) * v + off
        return (R * math.sin(a), y, R * math.cos(a))
    verts, faces, fm = [], [], []
    for j in range(NV + 1):
        v = (j / NV) ** 0.92
        for i in range(NU + 1):
            u = -1 + 2 * i / NU
            verts.append(sp(u, v))
    for j in range(NV):
        bm_ = 0 if j < 5 else (1 if j < 8 else 2)
        for i in range(NU):
            a0 = j * (NU + 1) + i
            faces.append((a0, a0 + 1, a0 + NU + 2, a0 + NU + 1)); fm.append(bm_)
    mats = ["MAT_ColShellPink", "MAT_ColShellGold", "MAT_ColShellWhite"]
    mats = ["MAT_ColShellPink", "MAT_ColShellInner", "MAT_ColShellWhite"]
    bands = ["MAT_ColShellPink", "MAT_ColShellInner", "MAT_ColShellWhite"]
    shell = poly_mesh("sh_shell", verts, faces, "MAT_ColShellPink", band_mats=bands, face_mat=fm, smooth=True)
    md = shell.modifiers.new("Solidify", 'SOLIDIFY'); md.thickness = 0.0034; md.offset = 0.0
    shell.matrix_world = Matrix.Translation(org) @ Rm
    P.append(shell)
    # raised gold / pearl ribs along the crests
    for k in range(-4, 5):
        u = 2 * k / RIBS
        pts = [world(sp(u, 0.06 + 0.94 * (i / 7), -0.0022)) for i in range(8)]
        rads = [0.0012, 0.0026, 0.0032, 0.0030, 0.0026, 0.0022, 0.0018, 0.0011]
        mat = "MAT_Gold" if k == 0 else ("MAT_ColShellGold" if k % 2 else "MAT_GoldBrushed")
        P.append(sweep(f"sh_rib{k}", pts, rads, mat, sides=8, up=(0, 1, 0)))
    # hinge / stand at the base
    P.append(C.box("sh_stand", (0.032, 0.014, 0.007), (0, 0.020, 0.0055), "MAT_GoldBrushed", bevel=0.0022, seg=2))
    P.append(C.torus("sh_hinge", 0.0075, 0.0032, (0, 0.019, 0.011), "MAT_Gold", rot=(0, rad(90), 0), seg_major=22, seg_minor=8))
    for sx in (-1, 1):
        P.append(C.sphere(f"sh_ear{sx}", 0.0048, (0.0105 * sx, 0.019, 0.0105), "MAT_Gold", seg=14, rings=8))
        P.append(C.torus(f"sh_curl{sx}", 0.0055, 0.0018, (0.016 * sx, 0.022, 0.0075), "MAT_Gold", rot=(rad(70), 0, rad(20 * sx)), seg_major=16, seg_minor=6))
    # glowing pearl cradled inside
    pc = Vector((0, 0.0185, 0.041))
    P.append(C.sphere("sh_pearl", 0.0128, pc, "MAT_PearlGlow", scale=(1, 1, 0.97), seg=28, rings=16))
    P.append(C.torus("sh_cradle", 0.0112, 0.0019, (pc.x, pc.y + 0.0042, pc.z - 0.0015), "MAT_Gold", rot=(rad(75), 0, 0), seg_major=28, seg_minor=8))
    P.append(C.torus("sh_cradle2", 0.0086, 0.0015, (pc.x, pc.y + 0.0072, pc.z - 0.0032), "MAT_GoldBrushed", rot=(rad(75), 0, 0), seg_major=24, seg_minor=6))
    P.append(brilliant("sh_cgem", 0.0034, (0, 0.0205, 0.064), "MAT_GemPink", cut=6, rot=(rad(75), 0, 0)))
    settle(P)
    return P


@item("lucky_dice")
def lucky_dice():
    P = []; S = 0.100; h = S / 2
    P.append(C.box("dc_body", (S, S, S), (0, 0, h), "MAT_ColIvory", bevel=0.014, seg=4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                P.append(C.sphere(f"dc_cn{sx}{sy}{sz}", 0.0102, (0.0392 * sx, 0.0392 * sy, h + 0.0108 * sz), "MAT_Gold", seg=16, rings=10))
    g = 0.0238
    pats = {1: [(0, 0)], 2: [(-g, -g), (g, g)], 3: [(-g, g), (0, 0), (g, -g)], 4: [(-g, -g), (g, -g), (-g, g), (g, g)],
            5: [(-g, -g), (g, -g), (0, 0), (-g, g), (g, g)], 6: [(-g, -g), (-g, 0), (-g, g), (g, -g), (g, 0), (g, g)]}
    faces = [((0, 0, h), (0, 0, 1), (1, 0, 0), (0, -1, 0), 1),
             ((0, 0, 0), (0, 0, -1), (1, 0, 0), (0, 1, 0), 6),
             ((0, -h, h), (0, -1, 0), (1, 0, 0), (0, 0, 1), 5),
             ((0, h, h), (0, 1, 0), (-1, 0, 0), (0, 0, 1), 2),
             ((h, 0, h), (1, 0, 0), (0, 1, 0), (0, 0, 1), 3),
             ((-h, 0, h), (-1, 0, 0), (0, -1, 0), (0, 0, 1), 4)]
    for fi, (c, n, u, v, num) in enumerate(faces):
        n = Vector(n); u = Vector(u); v = Vector(v); c = Vector(c)
        er = tuple(n.to_track_quat('Z', 'Y').to_euler())
        for pi, (du, dv) in enumerate(pats[num]):
            p = c + u * du + v * dv
            if num == 1:
                P.append(C.torus(f"dc_r{fi}_{pi}", 0.0165, 0.0028, p + n * 0.0008, "MAT_Gold", rot=er, seg_major=28, seg_minor=8))
                P.append(gem_at(f"dc_g{fi}_{pi}", 0.0128, p + n * 0.0012, n, "MAT_GemRuby", cut=10, depth=0.55, crown=0.42, table=0.55))
            else:
                P.append(C.cyl(f"dc_d{fi}_{pi}", 0.0082, 0.0018, p + n * 0.0002, "MAT_ColPipDark", verts=20, rot=er))
                P.append(C.torus(f"dc_r{fi}_{pi}", 0.0088, 0.0017, p + n * 0.0012, "MAT_Gold", rot=er, seg_major=22, seg_minor=6))
                P.append(C.sphere(f"dc_g{fi}_{pi}", 0.0064, p + n * 0.0012, "MAT_ColGoldGlow" if (pi + fi) % 2 else "MAT_Gold",
                                  scale=(1, 1, 0.62), rot=er, seg=14, rings=9))
    xform(P, Matrix.Rotation(rad(17), 4, 'Z'))
    settle(P)
    return P


if __name__ == "__main__":
    main()
