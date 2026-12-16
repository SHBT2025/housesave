"""Geometry, export, preview helpers shared by every Blender generator (Blender 5.2, headless)."""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from palette import M, register_material, TEX_SETS  # noqa: E402

OUT_MODELS = os.path.join(ROOT, "public", "assets", "models")
TEX_DIR = os.path.join(ROOT, "public", "assets", "textures")
THUMBS = os.path.join(ROOT, "public", "assets", "thumbs")
RENDERS = os.path.join(ROOT, "docs", "renders")
BLEND_DIR = os.path.join(ROOT, "build", "blend")
SHARED = os.path.join(ROOT, "shared")
for _d in (OUT_MODELS, TEX_DIR, THUMBS, RENDERS, BLEND_DIR):
    os.makedirs(_d, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def load_floorplan():
    with open(os.path.join(SHARED, "floorplan.json"), "r", encoding="utf-8") as fp:
        return json.load(fp)


def _mat(m):
    return M(m) if isinstance(m, str) else m


def _link(name, bm, mat=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, 'XYZ')
    if mat is not None:
        me.materials.append(_mat(mat))
    return obj


def _finish(obj, bevel=0.0, seg=2, smooth=True, sharp_angle=38.0):
    me = obj.data
    if bevel and bevel > 0:
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = float(bevel)
        mod.segments = int(seg)
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(30)
        mod.use_clamp_overlap = True
        try:
            mod.harden_normals = True
        except Exception:
            pass
        for p in me.polygons:
            p.use_smooth = True
        try:
            wn = obj.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
            wn.keep_sharp = True
            wn.weight = 50
        except Exception:
            pass
    elif smooth:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(sharp_angle))
        except Exception:
            pass
    return obj


def box(name, size, loc=(0, 0, 0), mat="MAT_WhiteMatte", bevel=0.0, seg=2, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _link(name, bm, mat, loc, rot)
    return _finish(obj, bevel, seg)


def cyl(name, r, h, loc=(0, 0, 0), mat="MAT_WhiteMatte", verts=24, rot=(0, 0, 0),
        r2=None, bevel=0.0, seg=2, smooth=True, sharp_angle=38.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=int(verts),
                          radius1=float(r), radius2=float(r if r2 is None else r2), depth=float(h))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _link(name, bm, mat, loc, rot)
    return _finish(obj, bevel, seg, smooth, sharp_angle)


def sphere(name, r, loc=(0, 0, 0), mat="MAT_WhiteMatte", scale=(1, 1, 1), rot=(0, 0, 0),
           seg=20, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=int(seg), v_segments=int(rings), radius=float(r))
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _link(name, bm, mat, loc, rot)
    return _finish(obj, 0.0, 1, True)


def torus(name, R, r, loc=(0, 0, 0), mat="MAT_WhiteMatte", rot=(0, 0, 0), seg_major=28, seg_minor=10):
    verts, faces = [], []
    for i in range(seg_major):
        a = 2 * math.pi * i / seg_major
        for j in range(seg_minor):
            b = 2 * math.pi * j / seg_minor
            verts.append(((R + r * math.cos(b)) * math.cos(a),
                          (R + r * math.cos(b)) * math.sin(a),
                          r * math.sin(b)))
    for i in range(seg_major):
        ni = (i + 1) % seg_major
        for j in range(seg_minor):
            nj = (j + 1) % seg_minor
            faces.append((i * seg_minor + j, ni * seg_minor + j, ni * seg_minor + nj, i * seg_minor + nj))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, 'XYZ')
    me.materials.append(_mat(mat))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return _finish(obj, 0.0, 1, True)


def tube(name, p1, p2, r, mat="MAT_WhiteMatte", verts=12, r2=None, bevel=0.0):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    length = max(d.length, 1e-5)
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return cyl(name, r, length, loc=(p1 + p2) * 0.5, mat=mat, verts=verts, rot=rot, r2=r2, bevel=bevel)


def loft(name, rings, mat="MAT_WhiteMatte", segments=20, loc=(0, 0, 0), rot=(0, 0, 0), cap=True, smooth=True):
    """rings: [(z, rx, ry) or (z, rx, ry, dx, dy)] from bottom to top; creates an elliptical tube surface."""
    n = int(segments)
    verts, faces = [], []
    rs = []
    for ring in rings:
        z, rx, ry = ring[0], ring[1], ring[2]
        dx = ring[3] if len(ring) > 3 else 0.0
        dy = ring[4] if len(ring) > 4 else 0.0
        rs.append((z, rx, ry, dx, dy))
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((dx + rx * math.cos(a), dy + ry * math.sin(a), z))
    for k in range(len(rs) - 1):
        for i in range(n):
            ni = (i + 1) % n
            a0, a1 = k * n + i, k * n + ni
            b0, b1 = (k + 1) * n + i, (k + 1) * n + ni
            faces.append((a0, a1, b1, b0))
    if cap:
        faces.append(tuple(reversed(range(n))))
        last = (len(rs) - 1) * n
        faces.append(tuple(range(last, last + n)))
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
    obj.rotation_euler = Euler(rot, 'XYZ')
    me.materials.append(_mat(mat))
    return _finish(obj, 0.0, 1, smooth, sharp_angle=55.0)


def text_mesh(name, body, size=0.1, extrude=0.004, loc=(0, 0, 0), rot=(0, 0, 0),
              mat="MAT_Gold", align_x='CENTER', align_y='CENTER'):
    cu = bpy.data.curves.new(name + "_curve", type='FONT')
    cu.body = body
    cu.size = float(size)
    cu.extrude = float(extrude)
    cu.align_x = align_x
    cu.align_y = align_y
    cu.resolution_u = 4
    ob = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target='MESH')
    ob.name = name
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(rot, 'XYZ')
    if ob.data.materials:
        ob.data.materials[0] = _mat(mat)
    else:
        ob.data.materials.append(_mat(mat))
    return ob


def box_uv(obj, scale=1.0, offset=(0.0, 0.0)):
    """World-unit box-projected UVs (1 UV unit == scale metres) for baked texture tiling."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    data = me.uv_layers.active.data
    for poly in me.polygons:
        n = poly.normal
        ax = 0 if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z) else (1 if abs(n.y) >= abs(n.z) else 2)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 2:
                u, v = co.x, co.y
            elif ax == 0:
                u, v = co.y, co.z
            else:
                u, v = co.x, co.z
            data[li].uv = (u / scale + offset[0], v / scale + offset[1])


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = 0.05
    e.location = Vector(loc)
    e.rotation_euler = Euler(rot, 'XYZ')
    return e


def parent_local(child, parent, local_loc=(0, 0, 0), local_rot=(0, 0, 0)):
    """Parent while keeping child's location/rotation relative to the parent (clean glTF hierarchy)."""
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.location = Vector(local_loc)
    child.rotation_euler = Euler(local_rot, 'XYZ')
    return child


def apply_modifiers(objs):
    meshes = [o for o in objs if o and o.type == 'MESH']
    if not meshes:
        return
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.convert(target='MESH')


def join(objs, name):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    if len(objs) == 1:
        objs[0].name = name
        return objs[0]
    apply_modifiers(objs)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.view_layer.objects.active
    res.name = name
    res.data.name = name
    return res


def join_mats(objs, name):
    """Join a list of mesh parts, then separate by material and rejoin into one mesh (applies modifiers)."""
    return join(objs, name)


def _collect(objs):
    out = []
    for o in objs:
        if isinstance(o, str):
            o = bpy.data.objects[o]
        out.append(o)
        out.extend(list(o.children_recursive))
    seen, uniq = set(), []
    for o in out:
        if o.name not in seen:
            seen.add(o.name)
            uniq.append(o)
    return uniq


def export_glb(filename, objs, subdir="models"):
    if not filename.endswith(".glb"):
        filename += ".glb"
    folder = OUT_MODELS if subdir == "models" else os.path.join(ROOT, "public", "assets", subdir)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    objs = _collect(objs)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    kwargs = dict(
        filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_animations=False, export_cameras=False, export_lights=False, export_materials='EXPORT',
        export_image_format='NONE', export_extras=True, export_normals=True, export_texcoords=True,
        check_existing=False,
    )
    try:
        bpy.ops.export_scene.gltf(**kwargs)
    except TypeError as exc:
        print("GLTF kw fallback:", exc)
        for k in ("export_image_format", "export_extras", "export_texcoords"):
            kwargs.pop(k, None)
        bpy.ops.export_scene.gltf(**kwargs)
    size = os.path.getsize(path)
    print(f"EXPORTED {filename} [{len(objs)} nodes, {size/1024:.1f} KB]")
    return path


def save_blend(name):
    path = os.path.join(BLEND_DIR, name + ".blend")
    try:
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True, compress=True)
    except Exception as exc:
        print("save_blend skipped:", exc)
    return path


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def setup_cycles(samples=48, res=(512, 512), transparent=True, bg_hex="#1c2030", bg_strength=0.7):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(samples)
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1])
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Punchy'):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            pass
    world = bpy.data.worlds.new("StudioWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    from palette import hex_lin
    r, g, b = hex_lin(bg_hex)
    bg.inputs[0].default_value = (r, g, b, 1.0)
    bg.inputs[1].default_value = bg_strength
    sc.world = world
    return sc


def add_area_light(name, loc, target, energy=300, size=3.0, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    look_at(ob, target)
    return ob


def add_camera(name, loc, target, lens=55):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    look_at(ob, target)
    bpy.context.scene.camera = ob
    return ob


def render_to(filepath, res=None):
    sc = bpy.context.scene
    if res:
        sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1])
    sc.render.filepath = filepath
    bpy.ops.render.render(write_still=True)
    print("RENDERED", os.path.relpath(filepath, ROOT))
    return filepath


def bounds_of(objs):
    """Approximate world AABB of objects, returns (min, max) as Vectors."""
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in _collect(objs):
        if o.type != 'MESH':
            continue
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            mn = Vector((min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)))
            mx = Vector((max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)))
    return mn, mx


def label_asset(name, dims, extra=None):
    """Print an ASSET_META line consumed by the asset manifest script."""
    info = {"id": name, "size": [round(float(x), 3) for x in dims]}
    if extra:
        info.update(extra)
    print("ASSET_META " + json.dumps(info, ensure_ascii=False))
