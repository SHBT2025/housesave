"""Shared PBR material palette for every Blender generator and runtime override mapping.

Spec tuple: (hex, metallic, roughness, emission_hex, emission_strength, alpha, coat)
Materials named MAT_TEX_* are re-bound to baked PBR textures at runtime (public/assets/textures).
"""
import bpy

TEX_SETS = [
    "marble_white", "marble_black", "terrazzo_cream", "concrete_floor",
    "wood_walnut", "wood_oak", "wood_teak", "stone_slate", "pool_tile", "wallpaper_tropical",
]

# name: (hex, metallic, roughness, emission_hex, emission_strength, alpha, coat)
S = {
    # --- structural / architectural (non-textured planes & trims) ---
    "MAT_PlasterWhite": ("#f2eee6", 0.0, 0.86, None, 0, 1.0, 0.0),
    "MAT_PlasterCream": ("#ecdfcb", 0.0, 0.86, None, 0, 1.0, 0.0),
    "MAT_PlasterWarm": ("#c7ad93", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_PlasterCharcoal": ("#2a2934", 0.0, 0.82, None, 0, 1.0, 0.0),
    "MAT_CeilingWhite": ("#f7f4ee", 0.0, 0.9, None, 0, 1.0, 0.0),
    "MAT_CeilingCream": ("#efe4d2", 0.0, 0.9, None, 0, 1.0, 0.0),
    "MAT_CeilingDark": ("#211f28", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_MoldingWhite": ("#f7f3eb", 0.0, 0.38, None, 0, 1.0, 0.0),
    "MAT_MoldingGold": ("#d9aa52", 0.92, 0.26, None, 0, 1.0, 0.0),
    "MAT_PoolCoping": ("#e9e0cf", 0.0, 0.38, None, 0, 1.0, 0.0),
    "MAT_PoolStep": ("#f3ece0", 0.0, 0.4, None, 0, 1.0, 0.0),
    # --- solid floors / runners (texture-free) ---
    "MAT_F_terrazzo_dark": ("#41434d", 0.0, 0.32, None, 0, 1.0, 0.15),
    "MAT_F_carpet_plum": ("#3c2548", 0.0, 0.96, None, 0, 1.0, 0.0),
    "MAT_F_carpet_blush": ("#d9a3a6", 0.0, 0.96, None, 0, 1.0, 0.0),
    "MAT_F_velvet_burgundy": ("#5c1b2d", 0.0, 0.94, None, 0, 1.0, 0.0),
    "MAT_F_runner_aqua": ("#3fb6c2", 0.0, 0.9, None, 0, 1.0, 0.0),
    "MAT_F_runner_rose": ("#d58a99", 0.0, 0.9, None, 0, 1.0, 0.0),
    "MAT_F_runner_magenta": ("#c72482", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_F_runner_sand": ("#d9c29c", 0.0, 0.9, None, 0, 1.0, 0.0),
    # --- transparent ---
    "MAT_Glass": ("#cdeef5", 0.0, 0.05, None, 0, 0.24, 0.3),
    "MAT_GlassFrost": ("#e6f2f4", 0.0, 0.45, None, 0, 0.56, 0.0),
    "MAT_GlassBlue": ("#7fd4e8", 0.0, 0.04, None, 0, 0.36, 0.3),
    "MAT_GlassBottle": ("#1d4a33", 0.0, 0.06, None, 0, 0.86, 0.4),
    "MAT_GlassClear": ("#e8f4f6", 0.0, 0.04, None, 0, 0.22, 0.4),
    "MAT_CurtainSheer": ("#f8f1e4", 0.0, 0.9, None, 0, 0.72, 0.0),
    "MAT_Water": ("#2ec2d8", 0.05, 0.04, None, 0, 0.6, 0.4),
    "MAT_Ice": ("#d6f1ff", 0.0, 0.1, None, 0, 0.45, 0.3),
    "MAT_Steam": ("#ffffff", 0.0, 1.0, None, 0, 0.16, 0.0),
    # --- metals / hard surfaces ---
    "MAT_Chrome": ("#e9edf1", 1.0, 0.07, None, 0, 1.0, 0.0),
    "MAT_Gold": ("#ffc55a", 1.0, 0.2, None, 0, 1.0, 0.0),
    "MAT_GoldBrushed": ("#d6a244", 1.0, 0.36, None, 0, 1.0, 0.0),
    "MAT_GoldRose": ("#e8a184", 1.0, 0.24, None, 0, 1.0, 0.0),
    "MAT_Copper": ("#c47a4a", 1.0, 0.28, None, 0, 1.0, 0.0),
    "MAT_Silver": ("#cfd4da", 1.0, 0.16, None, 0, 1.0, 0.0),
    "MAT_BlackMetal": ("#22252c", 0.8, 0.33, None, 0, 1.0, 0.0),
    "MAT_BlackGloss": ("#0f1014", 0.25, 0.1, None, 0, 1.0, 0.5),
    "MAT_Carbon": ("#15171c", 0.45, 0.3, None, 0, 1.0, 0.2),
    "MAT_WhiteGloss": ("#f4f1ea", 0.0, 0.16, None, 0, 1.0, 0.4),
    "MAT_WhiteMatte": ("#f1eee7", 0.0, 0.66, None, 0, 1.0, 0.0),
    "MAT_Ceramic": ("#fbfaf6", 0.0, 0.12, None, 0, 1.0, 0.5),
    "MAT_CeramicGold": ("#f3e2c0", 0.1, 0.18, None, 0, 1.0, 0.4),
    "MAT_Rubber": ("#15161a", 0.0, 0.86, None, 0, 1.0, 0.0),
    "MAT_PlasticWhite": ("#f0eee8", 0.0, 0.36, None, 0, 1.0, 0.1),
    "MAT_PlasticBlack": ("#181a20", 0.0, 0.4, None, 0, 1.0, 0.1),
    "MAT_PlasticRed": ("#e33c3c", 0.0, 0.32, None, 0, 1.0, 0.1),
    "MAT_PlasticBlue": ("#2788df", 0.0, 0.32, None, 0, 1.0, 0.1),
    "MAT_PlasticPink": ("#ff5a9c", 0.0, 0.32, None, 0, 1.0, 0.1),
    "MAT_PlasticMint": ("#6fe0be", 0.0, 0.32, None, 0, 1.0, 0.1),
    "MAT_PlasticYellow": ("#ffcb3d", 0.0, 0.32, None, 0, 1.0, 0.1),
    "MAT_ScreenOff": ("#090b10", 0.3, 0.07, None, 0, 1.0, 0.4),
    "MAT_SpeakerCone": ("#121318", 0.05, 0.62, None, 0, 1.0, 0.0),
    "MAT_SpeakerRing": ("#b7bcc6", 0.85, 0.28, None, 0, 1.0, 0.0),
    "MAT_BilliardFelt": ("#147a56", 0.0, 0.95, None, 0, 1.0, 0.0),
    "MAT_Mirror": ("#e9f0f5", 1.0, 0.02, None, 0, 1.0, 0.6),
    "MAT_Candle": ("#fff3dc", 0.0, 0.5, "#ffcf8a", 0.7, 1.0, 0.0),
    "MAT_Sand": ("#e2cfa9", 0.0, 0.95, None, 0, 1.0, 0.0),
    # --- woods ---
    "MAT_WoodOak": ("#b68857", 0.0, 0.55, None, 0, 1.0, 0.05),
    "MAT_WoodWalnut": ("#5c3b29", 0.0, 0.46, None, 0, 1.0, 0.08),
    "MAT_WoodTeak": ("#a06e3e", 0.0, 0.56, None, 0, 1.0, 0.0),
    "MAT_WoodDark": ("#2b1e18", 0.0, 0.5, None, 0, 1.0, 0.05),
    "MAT_WoodBirch": ("#d7b98b", 0.0, 0.55, None, 0, 1.0, 0.0),
    "MAT_Rattan": ("#c3955c", 0.0, 0.74, None, 0, 1.0, 0.0),
    # --- fabrics / leathers ---
    "MAT_LeatherTan": ("#ad7748", 0.0, 0.5, None, 0, 1.0, 0.0),
    "MAT_LeatherWhite": ("#ece4d6", 0.0, 0.5, None, 0, 1.0, 0.0),
    "MAT_LeatherCognac": ("#874828", 0.0, 0.48, None, 0, 1.0, 0.0),
    "MAT_FabricCream": ("#eee4d2", 0.0, 0.92, None, 0, 1.0, 0.0),
    "MAT_FabricBeige": ("#d3bd9f", 0.0, 0.92, None, 0, 1.0, 0.0),
    "MAT_FabricSand": ("#c8b08a", 0.0, 0.92, None, 0, 1.0, 0.0),
    "MAT_FabricBlush": ("#e4aeb1", 0.0, 0.92, None, 0, 1.0, 0.0),
    "MAT_FabricCoral": ("#ff7862", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_FabricTeal": ("#1da8a2", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_FabricEmerald": ("#17795c", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_FabricNavy": ("#233461", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_FabricVelvetRose": ("#bd4168", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_FabricVelvetNavy": ("#222b53", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_FabricVelvetEmerald": ("#0e5747", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_FabricVelvetCream": ("#e9dfcf", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_FabricVelvetCoral": ("#e7594c", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_FabricYellow": ("#f4c043", 0.0, 0.86, None, 0, 1.0, 0.0),
    "MAT_FabricLilac": ("#b498dd", 0.0, 0.86, None, 0, 1.0, 0.0),
    "MAT_FabricSage": ("#99af96", 0.0, 0.9, None, 0, 1.0, 0.0),
    "MAT_FabricRed": ("#c42a38", 0.0, 0.86, None, 0, 1.0, 0.0),
    "MAT_FabricBlack": ("#1a1a20", 0.0, 0.9, None, 0, 1.0, 0.0),
    "MAT_FabricStripe": ("#f5ecd9", 0.0, 0.88, None, 0, 1.0, 0.0),
    "MAT_TowelWhite": ("#f8f5ee", 0.0, 0.96, None, 0, 1.0, 0.0),
    # --- plants / nature ---
    "MAT_LeafGreen": ("#3d8c3a", 0.0, 0.58, None, 0, 1.0, 0.1),
    "MAT_LeafDark": ("#235a2d", 0.0, 0.6, None, 0, 1.0, 0.1),
    "MAT_LeafLight": ("#6cae47", 0.0, 0.58, None, 0, 1.0, 0.1),
    "MAT_Trunk": ("#765336", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_Soil": ("#3a291d", 0.0, 0.95, None, 0, 1.0, 0.0),
    "MAT_PetalPink": ("#ff7ea6", 0.0, 0.62, None, 0, 1.0, 0.0),
    "MAT_PetalWhite": ("#fff6ea", 0.0, 0.62, None, 0, 1.0, 0.0),
    "MAT_PetalYellow": ("#ffd34a", 0.0, 0.62, None, 0, 1.0, 0.0),
    "MAT_PetalPurple": ("#9a6bff", 0.0, 0.62, None, 0, 1.0, 0.0),
    "MAT_PetalOrange": ("#ff8845", 0.0, 0.62, None, 0, 1.0, 0.0),
    "MAT_PetalRed": ("#ef3f56", 0.0, 0.62, None, 0, 1.0, 0.0),
    # --- food & drinks ---
    "MAT_FoodOrange": ("#ff9a2b", 0.0, 0.5, None, 0, 1.0, 0.0),
    "MAT_FoodYellow": ("#ffd24a", 0.0, 0.5, None, 0, 1.0, 0.0),
    "MAT_FoodGreen": ("#6bbf49", 0.0, 0.55, None, 0, 1.0, 0.0),
    "MAT_FoodRed": ("#de3636", 0.0, 0.38, None, 0, 1.0, 0.0),
    "MAT_FoodBerry": ("#c0356c", 0.0, 0.42, None, 0, 1.0, 0.0),
    "MAT_FoodCream": ("#fff0d0", 0.0, 0.55, None, 0, 1.0, 0.0),
    "MAT_FoodChoc": ("#57301f", 0.0, 0.42, None, 0, 1.0, 0.0),
    "MAT_FoodPink": ("#ff8fb1", 0.0, 0.5, None, 0, 1.0, 0.0),
    "MAT_Champagne": ("#f0cb69", 0.1, 0.04, "#f0cb69", 0.15, 0.78, 0.4),
    # --- emissive lights & neon ---
    "MAT_NeonPink": ("#ff3d98", 0.0, 0.3, "#ff2f8e", 6.0, 1.0, 0.0),
    "MAT_NeonCyan": ("#33f2ff", 0.0, 0.3, "#1feeff", 6.0, 1.0, 0.0),
    "MAT_NeonPurple": ("#a858ff", 0.0, 0.3, "#9b45ff", 6.0, 1.0, 0.0),
    "MAT_NeonGold": ("#ffd27a", 0.0, 0.3, "#ffc65c", 5.0, 1.0, 0.0),
    "MAT_NeonMint": ("#5cffbd", 0.0, 0.3, "#3dffb0", 5.0, 1.0, 0.0),
    "MAT_NeonRed": ("#ff5468", 0.0, 0.3, "#ff3d55", 5.0, 1.0, 0.0),
    "MAT_NeonBlue": ("#5b8dff", 0.0, 0.3, "#4a7dff", 5.0, 1.0, 0.0),
    "MAT_NeonWarm": ("#ffd9a3", 0.0, 0.3, "#ffc984", 5.0, 1.0, 0.0),
    "MAT_LEDWarm": ("#ffe2b8", 0.0, 0.4, "#ffd9a6", 3.0, 1.0, 0.0),
    "MAT_LEDCool": ("#d8ecff", 0.0, 0.4, "#cfe6ff", 3.0, 1.0, 0.0),
    "MAT_LEDWhite": ("#ffffff", 0.0, 0.4, "#ffffff", 3.5, 1.0, 0.0),
    "MAT_LampShade": ("#ffe6c2", 0.0, 0.7, "#ffcf96", 1.8, 1.0, 0.0),
    "MAT_ScreenOn": ("#5f8fff", 0.0, 0.16, "#5a8cff", 2.6, 1.0, 0.0),
    "MAT_ScreenMagenta": ("#ff4bb5", 0.0, 0.16, "#ff3fae", 2.4, 1.0, 0.0),
    "MAT_ScreenSunset": ("#ff9a6c", 0.0, 0.16, "#ff8b5c", 2.2, 1.0, 0.0),
    "MAT_DanceTile": ("#ff4bb5", 0.0, 0.25, "#ff4bb5", 2.0, 1.0, 0.0),
    "MAT_Headlight": ("#fff3d6", 0.0, 0.2, "#fff0c8", 8.0, 1.0, 0.0),
    "MAT_TailLight": ("#ff3344", 0.0, 0.2, "#ff2233", 5.0, 1.0, 0.0),
    "MAT_Underglow": ("#ffb347", 0.0, 0.2, "#ff9f2e", 5.0, 1.0, 0.0),
    # --- car ---
    "MAT_CarPaint": ("#ff5a1f", 0.65, 0.22, None, 0, 1.0, 0.85),
    "MAT_CarStripe": ("#fff1d6", 0.1, 0.3, None, 0, 1.0, 0.6),
    "MAT_CarGraphic": ("#1b1d24", 0.2, 0.35, None, 0, 1.0, 0.4),
    "MAT_CarGlass": ("#0b1520", 0.3, 0.05, None, 0, 0.9, 0.6),
    "MAT_RimGold": ("#e0a44a", 0.95, 0.24, None, 0, 1.0, 0.2),
    "MAT_Spring": ("#ffcc33", 0.6, 0.3, None, 0, 1.0, 0.1),
    # --- decor ---
    "MAT_Rope": ("#d8c49a", 0.0, 0.95, None, 0, 1.0, 0.0),
    "MAT_CanvasWhite": ("#f5f1e8", 0.0, 0.92, None, 0, 1.0, 0.0),
    "MAT_CanvasStripe": ("#ef7f66", 0.0, 0.92, None, 0, 1.0, 0.0),
    "MAT_Paper": ("#f5efe2", 0.0, 0.85, None, 0, 1.0, 0.0),
    "MAT_Wax": ("#f2ead8", 0.0, 0.42, None, 0, 1.0, 0.0),
    "MAT_Chalk": ("#f2e8d8", 0.0, 0.95, None, 0, 1.0, 0.0),
    "MAT_Cork": ("#b98a5c", 0.0, 0.9, None, 0, 1.0, 0.0),
}

# Placeholder PBR for materials rebound to baked textures at runtime.
for _t, _c, _m, _r in [
    ("marble_white", "#f0ede7", 0.0, 0.16), ("marble_black", "#1e1d23", 0.0, 0.16),
    ("terrazzo_cream", "#e8e0d0", 0.0, 0.32), ("concrete_floor", "#a7a39b", 0.0, 0.78),
    ("wood_walnut", "#5c3b29", 0.0, 0.46), ("wood_oak", "#b68857", 0.0, 0.55),
    ("wood_teak", "#a06e3e", 0.0, 0.56), ("stone_slate", "#777b82", 0.0, 0.72),
    ("pool_tile", "#3ec2d4", 0.0, 0.22), ("wallpaper_tropical", "#e6e0cf", 0.0, 0.85),
]:
    S["MAT_TEX_" + _t] = (_c, _m, _r, None, 0, 1.0, 0.0 if "wood" not in _t else 0.05)


def srgb_to_linear(v):
    v /= 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def hex_lin(h):
    h = h.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def register_material(name, hex_color, metallic=0.0, roughness=0.5, emission_hex=None,
                      emission_strength=0.0, alpha=1.0, coat=0.0):
    S[name] = (hex_color, metallic, roughness, emission_hex, emission_strength, alpha, coat)
    return M(name)


def M(name):
    """Get or create a Principled material from the shared palette (cached by name)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if name not in S:
        raise KeyError(f"Unknown material {name}; add it to palette.py or call register_material()")
    hex_color, metallic, roughness, emission_hex, emit, alpha, coat = S[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    r, g, b = hex_lin(hex_color)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    if emission_hex:
        er, eg, eb = hex_lin(emission_hex)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    m.diffuse_color = (r, g, b, alpha)
    m.use_backface_culling = False
    return m
