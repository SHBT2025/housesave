"""Scan every GLB in public/assets/models and write shared/asset_manifest.json.

For each model: world-space bounding box (glTF coords, Y up), size, materials, node names, triangle count.
Runtime uses the boxes for automatic prop colliders and placement sanity checks.
"""
import json, os, struct, sys, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "public", "assets", "models")
OUT = os.path.join(ROOT, "shared", "asset_manifest.json")


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def quat_to_mat(q):
    x, y, z, w = q
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 0],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 0],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), 0],
        [0, 0, 0, 1],
    ]


def node_mat(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    s = n.get("scale", [1, 1, 1])
    r = quat_to_mat(n.get("rotation", [0, 0, 0, 1]))
    t = n.get("translation", [0, 0, 0])
    m = [[r[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)]
    m.append([0, 0, 0, 1])
    return m


def xform(m, p):
    return [m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3)]


def scan(path):
    data = open(path, "rb").read()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF"
    clen, ctype = struct.unpack_from("<I4s", data, 12)
    g = json.loads(data[20:20 + clen].decode("utf-8"))
    mats = [m.get("name", "?") for m in g.get("materials", [])]
    accs = g.get("accessors", [])
    nodes = g.get("nodes", [])
    mn = [1e9] * 3
    mx = [-1e9] * 3
    tris = 0
    node_mats = {}
    for m in g.get("meshes", []):
        for p in m.get("primitives", []):
            a = accs[p["attributes"]["POSITION"]]
            if "indices" in p:
                tris += accs[p["indices"]]["count"] // 3
            node_mats.setdefault(m.get("name", "mesh"), set()).add(mats[p["material"]] if "material" in p else "none")

    def walk(i, parent):
        nonlocal tris
        n = nodes[i]
        wm = mat_mul(parent, node_mat(n))
        if "mesh" in n:
            mesh = g["meshes"][n["mesh"]]
            for p in mesh["primitives"]:
                a = accs[p["attributes"]["POSITION"]]
                lo, hi = a["min"], a["max"]
                for cx in (lo[0], hi[0]):
                    for cy in (lo[1], hi[1]):
                        for cz in (lo[2], hi[2]):
                            w = xform(wm, (cx, cy, cz))
                            for k in range(3):
                                mn[k] = min(mn[k], w[k])
                                mx[k] = max(mx[k], w[k])
        for c in n.get("children", []):
            walk(c, wm)

    ident = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    scene = g.get("scenes", [{}])[g.get("scene", 0)]
    for ni in scene.get("nodes", []):
        walk(ni, ident)
    if mn[0] > 1e8:
        mn, mx = [0, 0, 0], [0, 0, 0]
    return {
        "bbox": [round(v, 3) for v in mn + mx],
        "size": [round(mx[i] - mn[i], 3) for i in range(3)],
        "mats": sorted(set(mats)),
        "nodes": [n.get("name", "?") for n in nodes],
        "tris": tris,
    }


def main():
    out = {}
    for fn in sorted(os.listdir(MODELS)):
        if fn.lower().endswith(".glb"):
            out[fn[:-4]] = scan(os.path.join(MODELS, fn))
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    tot = sum(v["tris"] for v in out.values())
    print(f"manifest: {len(out)} models, {tot} tris total -> {OUT}")
    for k, v in out.items():
        if not k.startswith(("guest_", "arch_", "car", "neon")):
            print(f"  {k:22s} size={v['size']} bbox={v['bbox']}")


main()
