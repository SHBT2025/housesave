"""Generate five architectural shells (arch_B1.glb ... arch_4F.glb) from shared/floorplan.json.

Each floor is one joined mesh (multiple material primitives): floors, cut-out pools with tiled basins,
interior/exterior walls with doorways, windows + frames + glass + curtains, baseboards, crown/cove LEDs,
ceiling beams, accent wallpaper panels. Runtime adds water, furniture, guests, lights and collision.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import common as C
from palette import TEX_SETS

PLAN = C.load_floorplan()
V = PLAN["villa"]
HW, HD, H = V["halfW"], V["halfD"], V["wallH"]
OT, IT = V["outerWall"], V["innerWall"]
IHW, IHD, CH, CW = V["innerHalfW"], V["innerHalfD"], V["corridorHalf"], V["corridorWall"]

WALL_MAP = {"plaster_white": "MAT_PlasterWhite", "plaster_cream": "MAT_PlasterCream",
            "plaster_warm": "MAT_PlasterWarm", "plaster_charcoal": "MAT_PlasterCharcoal"}
THEMES = {
    "basement": dict(ceiling="MAT_CeilingDark", trim="MAT_GoldBrushed", base="MAT_WoodDark", led="MAT_LEDWarm", frame="MAT_GoldBrushed", sill="MAT_WoodDark", beam=True),
    "poolside": dict(ceiling="MAT_CeilingWhite", trim="MAT_MoldingGold", base="MAT_MoldingWhite", led="MAT_LEDWarm", frame="MAT_BlackMetal", sill="MAT_PoolCoping", beam=False),
    "suite": dict(ceiling="MAT_CeilingCream", trim="MAT_MoldingGold", base="MAT_MoldingWhite", led="MAT_LEDWarm", frame="MAT_MoldingGold", sill="MAT_PoolCoping", beam=False),
    "neonClub": dict(ceiling="MAT_CeilingDark", trim="MAT_GoldBrushed", base="MAT_BlackMetal", led="MAT_NeonPurple", frame="MAT_BlackMetal", sill="MAT_BlackGloss", beam=True),
    "skyGarden": dict(ceiling="MAT_CeilingWhite", trim="MAT_MoldingGold", base="MAT_MoldingWhite", led="MAT_LEDWarm", frame="MAT_BlackMetal", sill="MAT_WoodTeak", beam=False),
}
CURTAIN_TEMPLATES = {"suite", "bedroom_master", "salon", "living", "dining", "study", "tea_lounge", "sky_bar", "spa"}
WALLPAPER_TEMPLATES = {"lobby", "living", "sunroom", "tea_lounge", "salon", "glasshouse", "photo_studio", "suite"}


def fmat(name):
    if name in TEX_SETS:
        return "MAT_TEX_" + name
    return "MAT_F_" + name


def add(parts, obj):
    parts.append(obj)
    return obj


def sbox(parts, name, axis, const, u_c, u_len, v_len, z0, z1, mat):
    """Wall-aligned box. axis 'x': runs along X at plan-z=const; axis 'y': runs along Y at x=const."""
    zc, h = (z0 + z1) * 0.5, max(z1 - z0, 1e-4)
    if axis == 'x':
        return add(parts, C.box(name, (u_len, v_len, h), (u_c, const, zc), mat))
    return add(parts, C.box(name, (v_len, u_len, h), (const, u_c, zc), mat))


def floor_slab(parts, name, x0, x1, y0, y1, ztop, thick, mat, uv=True):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4:
        return None
    obj = C.box(name, (x1 - x0, y1 - y0, thick), ((x0 + x1) / 2, (y0 + y1) / 2, ztop - thick / 2), mat, bevel=0.0)
    if uv:
        C.box_uv(obj, 1.0, offset=((x0 + x1) / 2, (y0 + y1) / 2))
    return add(parts, obj)


def build_wall(parts, name, axis, const, start, end, thick, mat, openings=None, z0=0.0, z1=H):
    ops = sorted(openings or [], key=lambda o: o["c"])
    cur = start
    idx = 0

    def seg(u0, u1, za, zb):
        nonlocal idx
        if u1 - u0 > 1e-4 and zb - za > 1e-4:
            sbox(parts, f"{name}_{idx}", axis, const, (u0 + u1) / 2, u1 - u0, thick, za, zb, mat)
            idx += 1

    for op in ops:
        a, b = max(start, op["c"] - op["w"] / 2), min(end, op["c"] + op["w"] / 2)
        if a > cur:
            seg(cur, a, z0, z1)
        ob, ot = op.get("b", 0.0), op.get("t", 2.6)
        if ob > z0 + 0.002:
            seg(a, b, z0, ob)
        if ot < z1 - 0.002:
            seg(a, b, ot, z1)
        cur = b
    if cur < end:
        seg(cur, end, z0, z1)


def add_window(parts, axis, const, center, width, sill, top, thick, frame_mat, sill_mat, glass_mat="MAT_Glass"):
    def loc_box(nm, u_c, u_len, v_len, za, zb, mat):
        sbox(parts, nm, axis, const, u_c, u_len, v_len, za, zb, mat)
    loc_box("win_glass", center, width - 0.06, 0.026, sill + 0.03, top - 0.03, glass_mat)
    fv = thick + 0.10
    for s in (-1, 1):
        loc_box("win_jamb", center + s * (width / 2 - 0.045), 0.09, fv, sill, top, frame_mat)
    loc_box("win_head", center, width, fv, top - 0.075, top, frame_mat)
    loc_box("win_base", center, width, fv, sill, sill + 0.075, frame_mat)
    nm = max(1, int(round(width / 1.25)) - 1)
    for k in range(nm):
        uc = center - width / 2 + (k + 1) * width / (nm + 1)
        loc_box("win_mullion", uc, 0.05, thick + 0.04, sill + 0.06, top - 0.06, frame_mat)
    if top - sill > 2.4:
        loc_box("win_transom", center, width - 0.06, thick + 0.04, top - 0.62, top - 0.56, frame_mat)
    # interior sill ledge
    loc_box("win_ledge", center, width + 0.22, thick + 0.26, sill - 0.055, sill + 0.005, sill_mat)


def curtain_sheet(parts, name, x0, x1, z0, z1, y, mat, nx=14, amp=0.05, waves=2.4):
    verts, faces = [], []
    for ix in range(nx + 1):
        t = ix / nx
        x = x0 + (x1 - x0) * t
        off = amp * math.sin(t * math.pi * 2 * waves + 0.3) + 0.35 * amp * math.sin(t * math.pi * 5.1)
        verts.append((x, y + off, z0))
        verts.append((x, y + off, z1))
    for ix in range(nx):
        faces.append((ix * 2, ix * 2 + 2, ix * 2 + 3, ix * 2 + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    from palette import M
    me.materials.append(M(mat))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    add(parts, ob)


def baseboard(parts, name, axis, const, offsets, start, end, thick, mat, openings=None, height=0.13, thick_bb=0.045):
    ops = sorted(openings or [], key=lambda o: o["c"])
    for side_i, off in enumerate(offsets):
        cur = start
        segs = []
        for op in ops:
            a, b = op["c"] - op["w"] / 2, op["c"] + op["w"] / 2
            if a > cur:
                segs.append((cur, a))
            cur = max(cur, b)
        if cur < end:
            segs.append((cur, end))
        for j, (u0, u1) in enumerate(segs):
            sbox(parts, f"{name}_bb", axis, const + off, (u0 + u1) / 2, u1 - u0, thick_bb, 0.0, height, mat)


def build_pool(parts, th, pool, room):
    x0, x1, y0, y1, depth, water_y = pool["x0"], pool["x1"], pool["z0"], pool["z1"], pool["depth"], pool["waterY"]
    cop = pool.get("coping", 0.34)
    # deck floor pieces around the pool cut-out
    fm = fmat(room["floorMat"])
    floor_slab(parts, "deck_w", room["x0"], x0, room["z0"], room["z1"], 0, 0.24, fm)
    floor_slab(parts, "deck_e", x1, room["x1"], room["z0"], room["z1"], 0, 0.24, fm)
    floor_slab(parts, "deck_n", x0, x1, room["z0"], y0, 0, 0.24, fm)
    floor_slab(parts, "deck_s", x0, x1, y1, room["z1"], 0, 0.24, fm)
    # basin tile
    tile = "MAT_TEX_pool_tile"
    b = floor_slab(parts, "pool_bottom", x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, -depth, 0.14, tile)
    wt = 0.10
    walls = [
        ("pool_w_wall", (wt, y1 - y0, depth), (x0 + wt / 2, (y0 + y1) / 2, -depth / 2)),
        ("pool_e_wall", (wt, y1 - y0, depth), (x1 - wt / 2, (y0 + y1) / 2, -depth / 2)),
        ("pool_n_wall", (x1 - x0, wt, depth), ((x0 + x1) / 2, y0 + wt / 2, -depth / 2)),
        ("pool_s_wall", (x1 - x0, wt, depth), ((x0 + x1) / 2, y1 - wt / 2, -depth / 2)),
    ]
    for nm, size, loc in walls:
        o = C.box(nm, size, loc, tile)
        C.box_uv(o, 1.0, offset=(loc[0], loc[1]))
        add(parts, o)
    # gold waterline inlay around inner walls (just above water level)
    wl = water_y + 0.01
    gz0, gz1 = wl, wl + 0.045
    sbox(parts, "wl_n", 'x', y0 + wt + 0.006, (x0 + x1) / 2, x1 - x0 - 2 * wt, 0.012, gz0, gz1, "MAT_MoldingGold")
    sbox(parts, "wl_s", 'x', y1 - wt - 0.006, (x0 + x1) / 2, x1 - x0 - 2 * wt, 0.012, gz0, gz1, "MAT_MoldingGold")
    sbox(parts, "wl_w", 'y', x0 + wt + 0.006, (y0 + y1) / 2, y1 - y0 - 2 * wt, 0.012, gz0, gz1, "MAT_MoldingGold")
    sbox(parts, "wl_e", 'y', x1 - wt - 0.006, (y0 + y1) / 2, y1 - y0 - 2 * wt, 0.012, gz0, gz1, "MAT_MoldingGold")
    # entry steps at the west end (wide, centered toward north half)
    n_steps = 3
    step_top0 = water_y - 0.12
    step_w = 0.42
    sx = x0 + wt
    sy_c = y0 + 1.35
    for k in range(n_steps):
        top_z = step_top0 - k * (abs(step_top0) + depth) / (n_steps + 0.6)
        x_a = sx + k * step_w
        ob = C.box("pool_step", (step_w + 0.02, 1.5, top_z + depth),
                   (x_a + step_w / 2, sy_c, -depth + (top_z + depth) / 2), "MAT_PoolStep")
        add(parts, ob)
    # coping stones (sit just above the deck around the cut-out)
    ch, ctop = 0.055, 0.03
    sbox(parts, "cope_n", 'x', y0 - cop / 2, (x0 + x1) / 2, x1 - x0 + 2 * cop, cop, ctop - ch, ctop, "MAT_PoolCoping")
    sbox(parts, "cope_s", 'x', y1 + cop / 2, (x0 + x1) / 2, x1 - x0 + 2 * cop, cop, ctop - ch, ctop, "MAT_PoolCoping")
    sbox(parts, "cope_w", 'y', x0 - cop / 2, (y0 + y1) / 2, y1 - y0, cop, ctop - ch, ctop, "MAT_PoolCoping")
    sbox(parts, "cope_e", 'y', x1 + cop / 2, (y0 + y1) / 2, y1 - y0, cop, ctop - ch, ctop, "MAT_PoolCoping")
    # chrome pool ladder at east end
    lx = x1 - 0.55
    for dy in (-0.27, 0.27):
        ly = (y0 + y1) / 2 + dy
        add(parts, C.tube("ladder_rail", (lx, ly, -0.55), (lx, ly, 0.86), 0.026, "MAT_Chrome", verts=12))
        add(parts, C.tube("ladder_grip", (lx, ly, 0.86), (lx + 0.18, ly, 0.93), 0.026, "MAT_Chrome", verts=12))
    for rz in (-0.25, 0.1):
        add(parts, C.tube("ladder_rung", (lx, (y0 + y1) / 2 - 0.27, rz), (lx, (y0 + y1) / 2 + 0.27, rz), 0.022, "MAT_Chrome", verts=10))
    # infinity-edge spill strip outside the far (south) edge
    if pool.get("kind") == "sky":
        ob = C.box("infinity_strip", (x1 - x0 - 0.2, 0.11, 0.035), ((x0 + x1) / 2, y1 + cop + 0.055, 0.038), "MAT_GlassBlue")
        add(parts, ob)


def build_floor(fl):
    fid, ti = fl["id"], fl["index"]
    th = THEMES[fl["theme"]]
    parts = []
    wall_mat = WALL_MAP.get(fl["wallMat"], "MAT_PlasterWhite")
    ceil_mat, trim_mat, base_mat = th["ceiling"], th["trim"], th["base"]
    led_mat, frame_mat, sill_mat = th["led"], th["frame"], th["sill"]

    # ---------------- floors
    corridor = fl["corridor"]
    if ti >= 1:
        # stairwell opening in the slab (west end): lanes + half landings are built at runtime
        hx1, hz = -13.2, 0.98
        floor_slab(parts, "corridor_floor", hx1, IHW, -CH, CH, 0, 0.24, fmat(corridor["floorMat"]))
        floor_slab(parts, "corridor_floor_n", -IHW, hx1, -CH, -hz, 0, 0.24, fmat(corridor["floorMat"]))
        floor_slab(parts, "corridor_floor_s", -IHW, hx1, hz, CH, 0, 0.24, fmat(corridor["floorMat"]))
    else:
        floor_slab(parts, "corridor_floor", -IHW, IHW, -CH, CH, 0, 0.24, fmat(corridor["floorMat"]))
    # corridor runner + gold border (stops before the stairwell)
    rlen = 27.1
    rx0 = -12.6
    runner = C.box("runner", (rlen, 1.65, 0.022), (rx0 + rlen / 2, 0, 0.011), fmat(corridor["runnerMat"]))
    add(parts, runner)
    for sy in (-1, 1):
        add(parts, C.box("runner_edge", (rlen, 0.07, 0.024), (rx0 + rlen / 2, sy * 0.86, 0.012), trim_mat))
    for ex in (rx0, rx0 + rlen):
        add(parts, C.box("runner_end", (0.07, 1.74, 0.024), (ex, 0, 0.012), trim_mat))

    pools_by_room = {}
    for p in fl["pools"]:
        pools_by_room.setdefault(p["room"], []).append(p)

    for room in fl["rooms"]:
        if room["id"] in pools_by_room:
            for p in pools_by_room[room["id"]]:
                build_pool(parts, th, p, room)
        else:
            floor_slab(parts, "room_floor_" + room["id"], room["x0"], room["x1"], room["z0"], room["z1"], 0, 0.24, fmat(room["floorMat"]))

    # ---------------- ceilings
    def ceiling_slab(x0, x1, y0, y1, mat):
        add(parts, C.box("ceiling", (x1 - x0, y1 - y0, 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, H + 0.1), mat))
    ceiling_slab(-IHW, IHW, -CH, CH, ceil_mat)
    for room in fl["rooms"]:
        ceiling_slab(room["x0"], room["x1"], room["z0"], room["z1"], ceil_mat)
        # recessed cove LED strip ring
        inset = 0.55
        ax0, ax1, ay0, ay1 = room["x0"] + inset, room["x1"] - inset, room["z0"] + inset, room["z1"] - inset
        for sy in (ay0, ay1):
            add(parts, C.box("cove_led", (ax1 - ax0, 0.075, 0.035), ((ax0 + ax1) / 2, sy, H - 0.028), led_mat))
        for sx in (ax0, ax1):
            add(parts, C.box("cove_led", (0.075, ay1 - ay0, 0.035), (sx, (ay0 + ay1) / 2, H - 0.028), led_mat))
        # beams for basement / club
        if th["beam"]:
            span = room["d"] if room["row"] == "north" else room["d"]
            nb = 4
            for k in range(nb):
                bx = room["x0"] + (k + 0.5) * room["w"] / nb
                add(parts, C.box("beam", (0.16, room["d"] - 0.1, 0.22), (bx, room["cz"], H - 0.11), "MAT_WoodDark"))
        # teak slat ceiling accent in the pool rooms
        if room["template"] == "pool":
            for k in range(9):
                by = room["z0"] + 0.9 + k * (room["d"] - 1.8) / 8
                add(parts, C.box("slat", (room["w"] - 1.0, 0.075, 0.07), (room["cx"], by, H - 0.055), "MAT_WoodTeak"))
    # corridor cove LEDs
    for sy in (-1.35, 1.35):
        add(parts, C.box("corr_led", (35.0, 0.07, 0.035), (-0.3, sy, H - 0.028), led_mat))

    # ---------------- outer walls + windows
    wins = []
    for room in fl["rooms"]:
        for w in fl["windows"].get(room["id"], []):
            wins.append((room, w))
    n_ops = [dict(c=w["center"], w=w["width"], b=w["sill"], t=w["top"]) for _, w in wins if w["side"] == "north"]
    s_ops = [dict(c=w["center"], w=w["width"], b=w["sill"], t=w["top"]) for _, w in wins if w["side"] == "south"]
    # 1F garden doorway in the south outer wall (pool terrace -> yard)
    yard_door = fl.get("yardDoor")
    if yard_door:
        s_ops.append(dict(c=yard_door["x"], w=yard_door["width"], b=0.0, t=yard_door["height"]))
    outer_y_n, outer_y_s = -HD + OT / 2, HD - OT / 2
    build_wall(parts, "outer_n", 'x', outer_y_n, -HW, HW, OT, wall_mat, n_ops)
    build_wall(parts, "outer_s", 'x', outer_y_s, -HW, HW, OT, wall_mat, s_ops)
    w_ops = []
    build_wall(parts, "outer_w", 'y', -HW + OT / 2, -IHD - OT, IHD + OT, OT, wall_mat, w_ops)
    build_wall(parts, "outer_e", 'y', HW - OT / 2, -IHD - OT, IHD + OT, OT, wall_mat, [])
    for room, w in wins:
        if w["side"] == "north":
            add_window(parts, 'x', outer_y_n, w["center"], w["width"], w["sill"], w["top"], OT, frame_mat, sill_mat)
        else:
            add_window(parts, 'x', outer_y_s, w["center"], w["width"], w["sill"], w["top"], OT, frame_mat, sill_mat)
    if yard_door:
        c, w, h = yard_door["x"], yard_door["width"], yard_door["height"]
        fw = 0.12
        for sgn in (-1, 1):
            sbox(parts, "yd_jamb", 'x', outer_y_s, c + sgn * (w / 2 - fw / 2), fw, OT + 0.16, 0.0, h + 0.14, frame_mat)
        sbox(parts, "yd_head", 'x', outer_y_s, c, w + 0.1, OT + 0.16, h, h + 0.14, frame_mat)
        sbox(parts, "yd_sill", 'x', outer_y_s, c, w, OT + 0.2, 0.0, 0.02, "MAT_PoolCoping")
        # two glass leaves slid open to the sides of the doorway
        gy0, gy1 = outer_y_s + 0.003, outer_y_s + 0.006
        for sgn in (-1, 1):
            lx = c + sgn * (w / 2 + 0.62)
            sbox(parts, "yd_glass", 'x', outer_y_s - 0.02, lx, 1.14, 0.03, 0.04, h - 0.02, "MAT_Glass")
            sbox(parts, "yd_gframe_t", 'x', outer_y_s - 0.02, lx, 1.18, 0.05, h - 0.06, h - 0.01, frame_mat)
            sbox(parts, "yd_gframe_b", 'x', outer_y_s - 0.02, lx, 1.18, 0.05, 0.0, 0.06, frame_mat)
            for sg2 in (-1, 1):
                sbox(parts, "yd_gframe_s", 'x', outer_y_s - 0.02, lx + sg2 * 0.57, 0.05, 0.05, 0.0, h, frame_mat)
            sbox(parts, "yd_handle", 'x', outer_y_s - 0.075, lx - sgn * 0.5, 0.035, 0.05, 0.9, 1.25, "MAT_GoldBrushed")

    # ---------------- corridor walls with room doors
    n_doors = [dict(c=room["door"]["x"], w=room["door"]["width"], b=0.0, t=2.6) for room in fl["rooms"] if room["row"] == "north"]
    s_doors = [dict(c=room["door"]["x"], w=room["door"]["width"], b=0.0, t=2.6) for room in fl["rooms"] if room["row"] == "south"]
    build_wall(parts, "corr_n", 'x', -CW, -IHW, IHW, IT, wall_mat, n_doors)
    build_wall(parts, "corr_s", 'x', CW, -IHW, IHW, IT, wall_mat, s_doors)
    # door frames + thresholds
    for doors, const in ((n_doors, -CW), (s_doors, CW)):
        for d in doors:
            c, w = d["c"], d["w"]
            fw = 0.11
            for s in (-1, 1):
                sbox(parts, "dframe_jamb", 'x', const, c + s * (w / 2 - fw / 2), fw, IT + 0.07, 0.0, 2.62, trim_mat)
            sbox(parts, "dframe_head", 'x', const, c, w, IT + 0.07, 2.62, 2.74, trim_mat)
            sbox(parts, "threshold", 'x', const, c, w, IT + 0.10, 0.0, 0.016, "MAT_PoolCoping")

    # ---------------- internal room partition walls (north & south rows)
    north = sorted([r for r in fl["rooms"] if r["row"] == "north"], key=lambda r: r["col"])
    south = sorted([r for r in fl["rooms"] if r["row"] == "south"], key=lambda r: r["col"])
    n_part_xs, s_part_xs = [], []
    for a, b in zip(north, north[1:]):
        xb = (a["x1"] + b["x0"]) / 2
        build_wall(parts, "part_n", 'y', xb, a["z0"], a["z1"], IT, wall_mat, [])
        n_part_xs.append(xb)
    for a, b in zip(south, south[1:]):
        xb = (a["x1"] + b["x0"]) / 2
        build_wall(parts, "part_s", 'y', xb, a["z0"], a["z1"], IT, wall_mat, [])
        s_part_xs.append(xb)

    # ---------------- baseboards
    bb = IT / 2 + 0.024
    ob = OT / 2 + 0.024
    n_cn = [dict(d, w=d["w"] + 0.02) for d in n_doors]
    s_cn = [dict(d, w=d["w"] + 0.02) for d in s_doors]
    # corridor faces + room faces of corridor walls
    baseboard(parts, "bb_cn", 'x', -CW, (+bb, -bb), -IHW, IHW, IT, base_mat, n_cn)
    baseboard(parts, "bb_cs", 'x', CW, (+bb, -bb), -IHW, IHW, IT, base_mat, s_cn)
    # outer walls inner faces
    baseboard(parts, "bb_on", 'x', -IHD, (+(OT / 2 + 0.024),), -IHW, IHW, OT, base_mat)
    bb_os_ops = [dict(c=yard_door["x"], w=yard_door["width"] + 0.1)] if yard_door else None
    baseboard(parts, "bb_os", 'x', IHD, (-(OT / 2 + 0.024),), -IHW, IHW, OT, base_mat, bb_os_ops)
    baseboard(parts, "bb_ow", 'y', -IHW, (+(OT / 2 + 0.024),), -IHD, IHD, OT, base_mat)
    baseboard(parts, "bb_oe", 'y', IHW, (-(OT / 2 + 0.024),), -IHD, IHD, OT, base_mat)
    # internal partitions both faces
    for xb in n_part_xs:
        baseboard(parts, "bb_pn", 'y', xb, (+bb, -bb), north[0]["z0"], north[0]["z1"], IT, base_mat)
    for xb in s_part_xs:
        baseboard(parts, "bb_ps", 'y', xb, (+bb, -bb), south[0]["z0"], south[0]["z1"], IT, base_mat)

    # ---------------- crown strips along corridor walls (both faces)
    for const in (-CW, CW):
        for off in (-(IT / 2 + 0.03), +(IT / 2 + 0.03)):
            sbox(parts, "crown", 'x', const + off, 0, 2 * IHW, 0.065, H - 0.12, H - 0.005, trim_mat)

    # ---------------- curtains + wallpaper accents
    for room, w in wins:
        if room["template"] in CURTAIN_TEMPLATES:
            y_wall = outer_y_n if w["side"] == "north" else outer_y_s
            sign_in = 1 if w["side"] == "north" else -1
            y_cur = y_wall + sign_in * (OT / 2 + 0.16)
            c, wd = w["center"], w["width"]
            z0, z1 = max(0.06, w["sill"] - 0.18), min(H - 0.12, w["top"] + 0.2)
            curtain_sheet(parts, "curt_l", c - wd / 2 - 0.12, c - wd / 2 + 0.48, z0, z1, y_cur, "MAT_CurtainSheer", nx=10, amp=0.05)
            curtain_sheet(parts, "curt_r", c + wd / 2 - 0.48, c + wd / 2 + 0.12, z0, z1, y_cur, "MAT_CurtainSheer", nx=10, amp=0.05)
            # rod
            add(parts, C.tube("curt_rod", (c - wd / 2 - 0.28, y_cur + sign_in * 0.02, min(H - 0.08, w["top"] + 0.26)),
                              (c + wd / 2 + 0.28, y_cur + sign_in * 0.02, min(H - 0.08, w["top"] + 0.26)), 0.024, "MAT_GoldBrushed", verts=10))
    for room in fl["rooms"]:
        if room["template"] in WALLPAPER_TEMPLATES:
            is_n = room["row"] == "north"
            sgn = -1 if is_n else 1
            wall_face_y = sgn * (CH + IT / 2)      # room-side face of corridor wall
            dz = sgn * (0.014)                      # proud into room
            py = wall_face_y + dz
            d = room["door"]
            spans = [(room["x0"] + 0.14, d["x"] - d["width"] / 2 - 0.16), (d["x"] + d["width"] / 2 + 0.16, room["x1"] - 0.14)]
            for (xa, xb) in spans:
                if xb - xa < 0.4:
                    continue
                ob = C.box("wallpaper", (xb - xa, 0.026, 2.45), ((xa + xb) / 2, py, 1.68), "MAT_TEX_wallpaper_tropical")
                C.box_uv(ob, 1.0, offset=((xa + xb) / 2, 1.68))
                add(parts, ob)
                # gold frame strips around the accent panel
                add(parts, C.box("wp_trim_t", (xb - xa, 0.04, 0.045), ((xa + xb) / 2, py, 2.92), trim_mat))
                add(parts, C.box("wp_trim_b", (xb - xa, 0.04, 0.045), ((xa + xb) / 2, py, 0.44), trim_mat))
                for xx in (xa, xb):
                    add(parts, C.box("wp_trim_s", (0.045, 0.04, 2.52), (xx, py, 1.68), trim_mat))

    # ---------------- join + export
    mesh = C.join(parts, f"Arch_{fid}")
    # plan z was authored as Blender +Y, but glTF export maps +Y to -Z; mirror Y so rooms land on their plan side in three.js
    from mathutils import Matrix
    mesh.data.transform(Matrix.Diagonal((1.0, -1.0, 1.0, 1.0)))
    mesh.data.flip_normals()
    mesh.data.update()
    C.export_glb(f"arch_{fid}.glb", [mesh])
    C.save_blend(f"arch_{fid}")
    mn, mx = C.bounds_of([mesh])
    print(f"ARCH {fid}: parts={len(parts)} mats={len(mesh.data.materials)} bounds=({mn.x:.1f},{mn.y:.1f},{mn.z:.1f})..({mx.x:.1f},{mx.y:.1f},{mx.z:.1f})")


def main():
    for fl in PLAN["floors"]:
        C.reset_scene()
        build_floor(fl)
    print("ARCH_DONE")


if __name__ == "__main__":
    main()
