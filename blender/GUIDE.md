# Blender 资产工厂协作契约（所有生成脚本必须遵守）

Blender 5.2.3 LTS，命令：`"D:/blender/blender.exe" -b --factory-startup --python blender/<script>.py`
脚本必须可从零重建资产；`.blend` 只写入 `build/blend/`（中间产物，不交付依赖）。

## 坐标系与原点（重要）
- Blender：**Z 向上，正面朝 -Y**，X 为宽度方向。导出 glTF 后自动变为 Y 向上、正面朝 +Z（Three.js）。
- 静态道具：原点位于**占地中心、地面 z=0**。脚在 ±X / ±Y 对称分布；正面（沙发坐面、屏幕、柜门）朝 **-Y**；靠墙的背面在 +Y。
- 所有尺寸指 Blender 中的 `(X 宽, Y 深, Z 高)`，单位为米（真实别墅尺度；遥控车仅 0.22m 长）。
- 角色、汽车等分件资产的原点/层级在各自任务里单独说明。

## 公共库（只读，不要修改）
`blender/common.py`：
- `reset_scene()`, `load_floorplan()`
- `box(name, size, loc=(0,0,0), mat, bevel=0.0, seg=2, rot=(0,0,0))` — 倒角盒
- `cyl(name, r, h, loc, mat, verts=24, rot=(0,0,0), r2=None, bevel=0.0, seg=2)` — 圆柱/圆台（Z 轴）
- `sphere(name, r, loc, mat, scale=(1,1,1), rot, seg=20, rings=12)`
- `torus(name, R, r, loc, mat, rot, seg_major=28, seg_minor=10)`
- `tube(name, p1, p2, r, mat, verts=12, r2=None)` — 任意两点间的圆杆
- `loft(name, rings, mat, segments=20, loc, rot, cap=True)` — 椭圆截面放样；rings=[(z, rx, ry) 或 (z, rx, ry, dx, dy), ...]
- `text_mesh(name, body, size, extrude, loc, rot, mat, align_x='CENTER', align_y='CENTER')` — 文字转网格
- `box_uv(obj, scale)` — 世界尺度 UV（仅建筑/需要贴图的大面使用）
- `join(objs, name)` — 应用修改器并合并为单一网格（多材质槽保留）；**导出的每个静态道具最终是一个 mesh**
- `empty(name, loc)`, `parent_local(child, parent, local_loc, local_rot)`
- `export_glb(filename, objs, subdir="models")` — 导出到 `public/assets/models/<filename>`
- `save_blend(name)` — 中间 `.blend`
- `setup_cycles(samples, res, transparent, bg_hex, bg_strength)`, `add_area_light(...)`, `add_camera(...)`, `render_to(path, res)`
- `look_at`, `bounds_of`, `register_material(name, hex, metallic, roughness, emission_hex, emission_strength, alpha, coat)`

`blender/palette.py`：材质名全部以 `MAT_` 开头，用 `M("MAT_Gold")` 取得。**禁止自行用 bpy 新建重复材质**；缺颜色时调用 `register_material("MAT_MyColor", "#ff8800", ...)` 注册后使用。
- 常用材质：`MAT_Gold`, `MAT_GoldBrushed`, `MAT_GoldRose`, `MAT_Chrome`, `MAT_Silver`, `MAT_BlackMetal`, `MAT_BlackGloss`, `MAT_Carbon`, `MAT_WhiteGloss`, `MAT_WhiteMatte`, `MAT_Ceramic`, `MAT_CeramicGold`, `MAT_Rubber`, `MAT_Glass`, `MAT_GlassFrost`, `MAT_GlassBlue`, `MAT_GlassClear`, `MAT_GlassBottle`, `MAT_Ice`, `MAT_Mirror`, `MAT_Water`, `MAT_Steam`, `MAT_Candle`
- 木/石：`MAT_WoodOak`, `MAT_WoodWalnut`, `MAT_WoodTeak`, `MAT_WoodDark`, `MAT_WoodBirch`, `MAT_Rattan`, `MAT_MarbleWhite`(用 `MAT_TEX_marble_white` 更好), `MAT_TEX_marble_white`, `MAT_TEX_marble_black`, `MAT_TEX_terrazzo_cream`, `MAT_TEX_concrete_floor`, `MAT_TEX_wood_walnut`, `MAT_TEX_wood_oak`, `MAT_TEX_wood_teak`, `MAT_TEX_stone_slate`, `MAT_TEX_pool_tile`, `MAT_TEX_wallpaper_tropical`
- 织物/皮革：`MAT_FabricCream`, `MAT_FabricBeige`, `MAT_FabricSand`, `MAT_FabricBlush`, `MAT_FabricCoral`, `MAT_FabricTeal`, `MAT_FabricEmerald`, `MAT_FabricNavy`, `MAT_FabricVelvetRose`, `MAT_FabricVelvetNavy`, `MAT_FabricVelvetEmerald`, `MAT_FabricVelvetCream`, `MAT_FabricVelvetCoral`, `MAT_FabricYellow`, `MAT_FabricLilac`, `MAT_FabricSage`, `MAT_FabricRed`, `MAT_FabricBlack`, `MAT_FabricStripe`, `MAT_TowelWhite`, `MAT_LeatherTan`, `MAT_LeatherWhite`, `MAT_LeatherCognac`
- 发光/霓虹：`MAT_NeonPink`, `MAT_NeonCyan`, `MAT_NeonPurple`, `MAT_NeonGold`, `MAT_NeonMint`, `MAT_NeonRed`, `MAT_NeonBlue`, `MAT_NeonWarm`, `MAT_LEDWarm`, `MAT_LEDCool`, `MAT_LEDWhite`, `MAT_LampShade`, `MAT_ScreenOn`, `MAT_ScreenMagenta`, `MAT_ScreenSunset`, `MAT_ScreenOff`, `MAT_SpeakerCone`, `MAT_SpeakerRing`, `MAT_DanceTile`
- 植物/花：`MAT_LeafGreen`, `MAT_LeafDark`, `MAT_LeafLight`, `MAT_PetalPink/White/Yellow/Purple/Orange/Red`, `MAT_Trunk`, `MAT_Soil`, `MAT_Sand`
- 食物/饮料：`MAT_FoodOrange/Yellow/Green/Red/Berry/Cream/Choc/Pink`, `MAT_Champagne`, `MAT_GlassBottle`
- 塑料：`MAT_PlasticWhite/Black/Red/Blue/Pink/Mint/Yellow`
- 泳池：`MAT_F_Terrazzo_*` 等地面材质已由建筑脚本使用；道具内可用 `MAT_PoolCoping`, `MAT_Water`

## 导出与质量要求
- 每个成品必须 `join(parts, key)` 成一个 mesh 后导出，**几何/倒角/圆角必须存在**，不能是粗糙的裸盒子堆叠：
  - 软体家具用多层圆角块（坐垫、靠背、抱枕、扶手）＋缝线/纽扣/细腿等细节；
  - 家具腿、边框、把手、灯具用倒角/金属细件；避免浮空、穿模；
  - 曲线物体 `seg` 适中（20–32），总三角形建议 < 25k / 件，保证运行时流畅。
- 每个道具导出后再做预览：`setup_cycles(samples=20, res=(480,360), transparent=False, bg_hex="#20263a", bg_strength=0.8)`，相机 `(2.6,-3.2,2.2)` 看向 `(0,0,h*0.5)`，主光 300–500W 面积光 + 补光；预览图存 `docs/renders/prev_<group>_<n>.png`（每组 2–4 张即可，用 Read 自查模型是否成形，再决定是否修正）。
- 不要动别人的文件；不要改 `common.py` / `palette.py` / `shared/floorplan.json`；不要修改 `package.json`。
- 修复报错后重新运行脚本直到全部导出成功。结束时汇报：导出的 GLB 清单、预览图路径、已知问题（<200字）。

## 示例骨架
```python
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from palette import M, register_material

def build_sofa(key, fabric="MAT_FabricVelvetCream"):
    parts = []
    parts.append(C.box("base", (2.5, 0.9, 0.28), (0, 0, 0.3), fabric, bevel=0.06, seg=3))
    # ... arms, cushions, pillows, legs ...
    mesh = C.join(parts, key)
    C.export_glb(key + ".glb", [mesh])

C.reset_scene()
build_sofa("sofa_mod")
# preview: render_to(...)
```
