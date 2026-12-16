"""Generate shared/floorplan.json — single source of truth for Blender architecture and Three.js runtime."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shared", "floorplan.json")

HALF_W, HALF_D = 19.0, 12.0
OUTER_T, INNER_T, WALL_H = 0.4, 0.3, 3.5
COR_HALF = 2.1
COR_WALL = COR_HALF + INNER_T / 2  # 2.25


def make_rooms(floor_id, defs):
    """defs: list of (id, name, template, row, col, floorMat)."""
    inner_x = HALF_W - OUTER_T
    inner_z = HALF_D - OUTER_T
    north_w = (2 * inner_x - 3 * INNER_T) / 4
    south_w = (2 * inner_x - 2 * INNER_T) / 3
    rooms = []
    for rid, name, template, row, col, floor_mat in defs:
        if row == "north":
            x0 = -inner_x + col * (north_w + INNER_T)
            x1 = x0 + north_w
            z0, z1 = -inner_z, -(COR_HALF + INNER_T)
            door_w = 2.2
            door_z = -COR_WALL
        else:
            x0 = -inner_x + col * (south_w + INNER_T)
            x1 = x0 + south_w
            z0, z1 = COR_HALF + INNER_T, inner_z
            door_w = 2.6
            door_z = COR_WALL
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        rooms.append({
            "id": rid, "name": name, "template": template, "row": row, "col": col,
            "x0": round(x0, 3), "x1": round(x1, 3), "z0": round(z0, 3), "z1": round(z1, 3),
            "cx": round(cx, 3), "cz": round(cz, 3), "w": round(x1 - x0, 3), "d": round(z1 - z0, 3),
            "floorMat": floor_mat,
            "door": {"x": round(cx, 3), "z": round(door_z, 3), "width": door_w},
        })
    return rooms


def corridor(floor_id, name, floor_mat, runner_mat):
    inner_x = HALF_W - OUTER_T
    return {
        "id": f"{floor_id}_corridor", "name": name, "template": "corridor", "row": "corridor",
        "x0": round(-inner_x, 3), "x1": round(inner_x, 3), "z0": -COR_HALF, "z1": COR_HALF,
        "cx": 0.0, "cz": 0.0, "w": round(2 * inner_x, 3), "d": round(2 * COR_HALF, 3),
        "floorMat": floor_mat, "runnerMat": runner_mat,
        "elevator": {"x": 16.6, "z": 0.0},
        "stair": {"x0": -18.6, "x1": -13.2, "z0": -0.98, "z1": 0.98, "rise": 2.5},
    }


def windows_for_room(room, floor_idx):
    """Return window openings on outer walls (only for above-ground floors)."""
    out = []
    if floor_idx == 0:
        return out  # basement: no exterior windows
    rid, tmpl = room["id"], room["template"]
    if room["row"] == "north":
        wall_z = -HALF_D + OUTER_T / 2
        side = "north"
        if tmpl in ("closet", "ktv", "cellar", "bathroom"):
            if tmpl == "bathroom":
                out.append({"side": side, "center": room["cx"], "width": 2.0, "sill": 1.55, "top": 2.95})
            return out
        if tmpl in ("cinema", "vip_lounge"):
            return out
        span = 2.35
        gap = min(1.3, room["w"] * 0.12)
        for k in (-1, 1):
            out.append({"side": side, "center": round(room["cx"] + k * (span + gap) / 2, 3),
                        "width": span, "sill": 0.55, "top": 2.95})
    else:
        wall_z = HALF_D - OUTER_T / 2
        side = "south"
        if tmpl in ("pool",):
            if floor_idx == 1 and rid == "pool_terrace":
                # middle pane becomes the garden door; keep two windows flanking it
                for k in (-1, 1):
                    out.append({"side": side, "center": round(room["cx"] + k * 4.0, 3), "width": 2.6,
                                "sill": 0.12, "top": 3.05})
            else:
                n = 3
                span = min(3.1, room["w"] / 4.2)
                spread = room["w"] - 2.2
                for k in range(n):
                    c = room["cx"] + (k - (n - 1) / 2) * (spread / n)
                    out.append({"side": side, "center": round(c, 3), "width": round(span, 3), "sill": 0.12, "top": 3.05})
        elif tmpl in ("suite", "salon", "sunroom", "spa", "garden", "glasshouse", "deck", "studio", "afterparty"):
            n = 2
            span = min(4.0, room["w"] * 0.34)
            off = room["w"] * 0.235
            for k in (-1, 1):
                out.append({"side": side, "center": round(room["cx"] + k * off, 3), "width": round(span, 3),
                            "sill": 0.28 if tmpl not in ("bathroom",) else 1.5, "top": 3.0})
        else:
            span = 3.4
            off = room["w"] * 0.25
            for k in (-1, 1):
                out.append({"side": side, "center": round(room["cx"] + k * off, 3), "width": span, "sill": 0.6, "top": 2.95})
    return out


FLOORS = [
    {
        "id": "B1", "index": 0, "short": "B1", "name": "地下一层 · 地下狂欢基地", "theme": "basement", "sky": "neonNight",
        "wallMat": "plaster_warm", "ceilingMat": "plaster_warm", "runnerMat": "velvet_burgundy",
        "corridor": ("霓虹长廊", "concrete_floor", "velvet_burgundy"),
        "rooms": [
            ("garage", "改装车库", "garage", "north", 0, "concrete_floor"),
            ("cinema", "私人影院", "cinema", "north", 1, "carpet_plum"),
            ("cellar", "藏酒窖", "cellar", "north", 2, "stone_slate"),
            ("gym", "霓虹健身房", "gym", "north", 3, "concrete_floor"),
            ("arcade", "街机电玩城", "arcade", "south", 0, "terrazzo_dark"),
            ("spa", "地下汤泉馆", "spa", "south", 1, "stone_slate"),
            ("dessert", "甜品工坊", "dessert", "south", 2, "terrazzo_cream"),
        ],
    },
    {
        "id": "1F", "index": 1, "short": "1F", "name": "一层 · 泳池派对大厅", "theme": "poolside", "sky": "afternoon",
        "wallMat": "plaster_white", "ceilingMat": "plaster_white", "runnerMat": "runner_aqua",
        "corridor": ("水晶长廊", "marble_white", "runner_aqua"),
        "rooms": [
            ("lobby", "水晶玄关", "lobby", "north", 0, "marble_white"),
            ("living", "环幕客厅", "living", "north", 1, "marble_white"),
            ("kitchen", "开放厨房", "kitchen", "north", 2, "terrazzo_cream"),
            ("dining", "香槟餐厅", "dining", "north", 3, "marble_white"),
            ("bar", "池畔酒吧", "bar", "south", 0, "terrazzo_cream"),
            ("pool_terrace", "无边泳池露台", "pool", "south", 1, "wood_teak"),
            ("sunroom", "阳光花房", "sunroom", "south", 2, "terrazzo_cream"),
        ],
    },
    {
        "id": "2F", "index": 2, "short": "2F", "name": "二层 · 名流套房层", "theme": "suite", "sky": "goldenHour",
        "wallMat": "plaster_cream", "ceilingMat": "plaster_cream", "runnerMat": "runner_rose",
        "corridor": ("星光长廊", "wood_walnut", "runner_rose"),
        "rooms": [
            ("master", "总统主卧", "bedroom_master", "north", 0, "wood_walnut"),
            ("closet", "高定衣帽间", "closet", "north", 1, "carpet_blush"),
            ("bath", "主卫水疗", "bathroom", "north", 2, "marble_white"),
            ("study", "书香书房", "study", "north", 3, "wood_walnut"),
            ("suite_a", "玫瑰套房", "suite", "south", 0, "wood_oak"),
            ("suite_b", "海景套房", "suite", "south", 1, "wood_oak"),
            ("salon", "名媛美妆沙龙", "salon", "south", 2, "marble_white"),
        ],
    },
    {
        "id": "3F", "index": 3, "short": "3F", "name": "三层 · 狂欢娱乐层", "theme": "neonClub", "sky": "nightCity",
        "wallMat": "plaster_charcoal", "ceilingMat": "plaster_charcoal", "runnerMat": "runner_magenta",
        "corridor": ("霓虹长廊", "marble_black", "runner_magenta"),
        "rooms": [
            ("club", "主舞池", "club", "north", 0, "marble_black"),
            ("ktv", "KTV 包厢", "ktv", "north", 1, "carpet_plum"),
            ("glam_bar", "霓虹酒吧", "bar", "north", 2, "marble_black"),
            ("vip", "雪茄休息室", "vip_lounge", "north", 3, "wood_walnut"),
            ("billiard", "桌球俱乐部", "billiard", "south", 0, "wood_walnut"),
            ("studio", "网红摄影棚", "photo_studio", "south", 1, "terrazzo_cream"),
            ("afterparty", "余兴派对厅", "afterparty", "south", 2, "terrazzo_dark"),
        ],
    },
    {
        "id": "4F", "index": 4, "short": "4F", "name": "四层 · 天际水疗花园", "theme": "skyGarden", "sky": "sunset",
        "wallMat": "plaster_white", "ceilingMat": "plaster_white", "runnerMat": "runner_sand",
        "corridor": ("天际长廊", "terrazzo_cream", "runner_sand"),
        "rooms": [
            ("sky_bar", "天际酒吧", "sky_bar", "north", 0, "wood_teak"),
            ("garden", "空中花园", "garden", "north", 1, "stone_slate"),
            ("glasshouse", "玻璃花房", "glasshouse", "north", 2, "terrazzo_cream"),
            ("tea", "下午茶廊", "tea_lounge", "north", 3, "marble_white"),
            ("sky_pool", "天际无边泳池", "pool", "south", 0 - 0 + 0, "wood_teak"),
            ("spa_sky", "云端水疗馆", "spa", "south", 1, "stone_slate"),
            ("sunset_deck", "日落观景台", "deck", "south", 2, "wood_teak"),
        ],
    },
]
# Fix sky_pool placement (center of south row)
for r in FLOORS[4]["rooms"]:
    if r[0] == "sky_pool":
        pass
# sky_pool uses south col 1 for a panoramic central pool: rebuild floor def with custom order
FLOORS[4]["rooms"] = [
    ("sky_bar", "天际酒吧", "sky_bar", "north", 0, "wood_teak"),
    ("garden", "空中花园", "garden", "north", 1, "stone_slate"),
    ("glasshouse", "玻璃花房", "glasshouse", "north", 2, "terrazzo_cream"),
    ("tea", "下午茶廊", "tea_lounge", "north", 3, "marble_white"),
    ("sunset_deck", "日落观景台", "deck", "south", 0, "wood_teak"),
    ("sky_pool", "天际无边泳池", "pool", "south", 1, "wood_teak"),
    ("spa_sky", "云端水疗馆", "spa", "south", 2, "stone_slate"),
]

OUT_FLOORS = []
for fi, f in enumerate(FLOORS):
    rooms = make_rooms(f["id"], f["rooms"])
    win_room_map = {}
    for room in rooms:
        ws = windows_for_room(room, fi)
        if ws:
            win_room_map[room["id"]] = ws
    cor_name, cor_floor, cor_runner = f["corridor"]
    cor = corridor(f["id"], cor_name, cor_floor, cor_runner)
    pools = []
    for room in rooms:
        if room["template"] == "pool":
            if f["id"] == "1F":
                pools.append({"room": room["id"], "x0": -3.6, "x1": 3.6, "z0": 5.1, "z1": 9.7,
                              "depth": 1.25, "waterY": -0.14, "kind": "main", "coping": 0.34})
            elif f["id"] == "4F":
                pools.append({"room": room["id"], "x0": -3.4, "x1": 3.4, "z0": 4.9, "z1": 9.5,
                              "depth": 1.15, "waterY": -0.12, "kind": "sky", "coping": 0.34})
        if room["id"] == "spa" and f["id"] == "B1":
            pools.append({"room": room["id"], "x0": -2.0, "x1": 2.0, "z0": 7.6, "z1": 10.2,
                          "depth": 0.9, "waterY": -0.16, "kind": "onsen", "coping": 0.26})
    extra = {}
    if f["id"] == "1F":
        extra["yardDoor"] = {"x": round(rooms[5]["cx"], 3), "width": 2.6, "height": 2.7}
    OUT_FLOORS.append({
        "id": f["id"], "index": f["index"], "short": f["short"], "name": f["name"], "theme": f["theme"], "sky": f["sky"],
        "wallMat": f["wallMat"], "ceilingMat": f["ceilingMat"], "runnerMat": f["runnerMat"],
        "corridor": cor, "rooms": rooms, "pools": pools, "windows": win_room_map, **extra,
    })

data = {
    "villa": {
        "name": "蔚蓝湾 · 派对别墅", "halfW": HALF_W, "halfD": HALF_D, "wallH": WALL_H,
        "outerWall": OUTER_T, "innerWall": INNER_T, "corridorHalf": COR_HALF, "corridorWall": COR_WALL,
        "innerHalfW": HALF_W - OUTER_T, "innerHalfD": HALF_D - OUTER_T,
        "elevatorPad": {"x": 16.6, "z": 0.0, "radius": 1.05},
        "yard": {"x0": -13.5, "x1": 13.5, "z0": 12.0, "z1": 30.0, "doorX": 0.0, "doorWidth": 2.6},
    },
    "floors": OUT_FLOORS,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fp:
    json.dump(data, fp, ensure_ascii=False, indent=2)

total_rooms = sum(len(f["rooms"]) for f in OUT_FLOORS)
print(f"Wrote {OUT}: {len(OUT_FLOORS)} floors, {total_rooms} rooms, {sum(len(f['pools']) for f in OUT_FLOORS)} pools")
for f in OUT_FLOORS:
    print(" ", f["id"], [r["id"] for r in f["rooms"]], "windows:", {k: len(v) for k, v in f["windows"].items()}, "pools:", [p["kind"] for p in f["pools"]])
