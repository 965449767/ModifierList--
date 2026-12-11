import bpy


BLENDER_VERSION_MAJOR_POINT_MINOR = float(bpy.app.version_string[0:4].strip("."))

_mods_enum = bpy.types.Modifier.bl_rna.properties['type'].enum_items
# There's' a modifier called "Surface" which needs to be filtered out
# because it's not meant to be seen by users.
auto_smooth = ('Auto Smooth', 'MOD_EDGESPLIT', 'AUTO_SMOOTH')
edit_mesh = ('Edit Mesh', 'EDITMODE_HLT', 'EDIT_MESH')
_mods =[(mod.name, mod.icon, mod.identifier) for mod in _mods_enum
                                   if mod.name != "Surface" and "GREASE_PENCIL" not in mod.identifier]
_mods.insert(next(_mods.index(mod) for mod in _mods if mod[0] == "Array"), auto_smooth)
_mods.insert(next(_mods.index(mod) for mod in _mods if mod[0] == "Array"), edit_mesh)

ALL_MODIFIERS_NAMES_ICONS_TYPES = _mods

# === All modifier by categories ===
_edit_end = next(_mods.index(mod) + 1 for mod in _mods if mod[0] == "Edit Mesh")
_gen_start = next(_mods.index(mod) for mod in _mods if mod[0] == "Array")
_gen_end = next(_mods.index(mod) + 1 for mod in _mods if mod[0] == "Wireframe")
_def_start = next(_mods.index(mod) for mod in _mods if mod[0] == "Armature")
_def_end = next(_mods.index(mod) + 1 for mod in _mods if mod[0] == "Wave")
_sim_start = next(_mods.index(mod) for mod in _mods if mod[0] == "Cloth")
_sim_end = next(_mods.index(mod) + 1 for mod in _mods if mod[0] == "Soft Body")

ALL_EDIT_NAMES_ICONS_TYPES = [mod for mod in _mods[0:_edit_end]]
ALL_GENERATE_NAMES_ICONS_TYPES = [mod for mod in _mods[_gen_start:_gen_end]]
ALL_DEFORM_NAMES_ICONS_TYPES = [mod for mod in _mods[_def_start:_def_end]]
ALL_SIMULATE_NAMES_ICONS_TYPES = [mod for mod in _mods[_sim_start:_sim_end]]

# === Mesh modifiers by categories ===
# Modifiers that don't apply to meshes need to be filtered out

MESH_EDIT_NAMES_ICONS_TYPES = ALL_EDIT_NAMES_ICONS_TYPES
MESH_GENERATE_NAMES_ICONS_TYPES = [mod for mod in ALL_GENERATE_NAMES_ICONS_TYPES
                                   if mod[0] != "Mesh to Volume"]
MESH_DEFORM_NAMES_ICONS_TYPES = [mod for mod in ALL_DEFORM_NAMES_ICONS_TYPES
                                 if mod[0] != "Volume Displace"]
MESH_SIMULATE_NAMES_ICONS_TYPES = ALL_SIMULATE_NAMES_ICONS_TYPES

MESH_ALL_NAMES_ICONS_TYPES = (
    MESH_EDIT_NAMES_ICONS_TYPES
    + MESH_GENERATE_NAMES_ICONS_TYPES
    + MESH_DEFORM_NAMES_ICONS_TYPES
    + MESH_SIMULATE_NAMES_ICONS_TYPES
)

# === Curve, surface and text modifiers by categories ===
CURVE_SURFACE_TEXT_EDIT_NAMES_ICONS_TYPES = [
    ('Mesh Cache', 'MOD_MESHDEFORM', 'MESH_CACHE'),
    ('Mesh Sequence Cache', 'MOD_MESHDEFORM', 'MESH_SEQUENCE_CACHE'),
    ('Auto Smooth', 'MOD_EDGESPLIT', 'AUTO_SMOOTH'),
]

CURVE_TEXT_GENERATE_NAMES_ICONS_TYPES = [
    ('Array', 'MOD_ARRAY', 'ARRAY'),
    ('Bevel', 'MOD_BEVEL', 'BEVEL'),
    ('Build', 'MOD_BUILD', 'BUILD'),
    ('Decimate', 'MOD_DECIM', 'DECIMATE'),
    ('Edge Split', 'MOD_EDGESPLIT', 'EDGE_SPLIT'),
    ('Mirror', 'MOD_MIRROR', 'MIRROR'),
    ('Remesh', 'MOD_REMESH', 'REMESH'),
    ('Screw', 'MOD_SCREW', 'SCREW'),
    ('Solidify', 'MOD_SOLIDIFY', 'SOLIDIFY'),
    ('Subdivision Surface', 'MOD_SUBSURF', 'SUBSURF'),
    ('Triangulate', 'MOD_TRIANGULATE', 'TRIANGULATE'),
    ('Weld', 'AUTOMERGE_OFF', 'WELD')
]

if BLENDER_VERSION_MAJOR_POINT_MINOR >= 3.3:
    CURVE_TEXT_GENERATE_NAMES_ICONS_TYPES.insert(5, ('Geometry Nodes', 'GEOMETRY_NODES', 'NODES'))
elif BLENDER_VERSION_MAJOR_POINT_MINOR >= 3.0:
    CURVE_TEXT_GENERATE_NAMES_ICONS_TYPES.insert(5, ('Geometry Nodes', 'NODETREE', 'NODES'))

SURFACE_GENERATE_NAMES_ICONS_TYPES = [
    ('Array', 'MOD_ARRAY', 'ARRAY'),
    ('Bevel', 'MOD_BEVEL', 'BEVEL'),
    ('Build', 'MOD_BUILD', 'BUILD'),
    ('Decimate', 'MOD_DECIM', 'DECIMATE'),
    ('Edge Split', 'MOD_EDGESPLIT', 'EDGE_SPLIT'),
    ('Mirror', 'MOD_MIRROR', 'MIRROR'),
    ('Remesh', 'MOD_REMESH', 'REMESH'),
    ('Screw', 'MOD_SCREW', 'SCREW'),
    ('Solidify', 'MOD_SOLIDIFY', 'SOLIDIFY'),
    ('Subdivision Surface', 'MOD_SUBSURF', 'SUBSURF'),
    ('Triangulate', 'MOD_TRIANGULATE', 'TRIANGULATE'),
    ('Weld', 'AUTOMERGE_OFF', 'WELD')
]

CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES = [
    ('Armature', 'MOD_ARMATURE', 'ARMATURE'),
    ('Cast', 'MOD_CAST', 'CAST'),
    ('Curve', 'MOD_CURVE', 'CURVE'),
    ('Hook', 'HOOK', 'HOOK'),
    ('Lattice', 'MOD_LATTICE', 'LATTICE'),
    ('Mesh Deform', 'MOD_MESHDEFORM', 'MESH_DEFORM'),
    ('Shrinkwrap', 'MOD_SHRINKWRAP', 'SHRINKWRAP'),
    ('Simple Deform', 'MOD_SIMPLEDEFORM', 'SIMPLE_DEFORM'),
    ('Smooth', 'MOD_SMOOTH', 'SMOOTH'),
    ('Warp', 'MOD_WARP', 'WARP'),
    ('Wave', 'MOD_WAVE', 'WAVE')
]

CURVE_SURFACE_TEXT_SIMULATE_NAMES_ICONS_TYPES = [
    ('Soft Body', 'MOD_SOFT', 'SOFT_BODY')
]

CURVE_TEXT_ALL_NAMES_ICONS_TYPES = (
    CURVE_SURFACE_TEXT_EDIT_NAMES_ICONS_TYPES
    + CURVE_TEXT_GENERATE_NAMES_ICONS_TYPES
    + CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES
    + CURVE_SURFACE_TEXT_SIMULATE_NAMES_ICONS_TYPES
)

SURFACE_ALL_NAMES_ICONS_TYPES = (
    CURVE_SURFACE_TEXT_EDIT_NAMES_ICONS_TYPES
    + SURFACE_GENERATE_NAMES_ICONS_TYPES
    + CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES
    + CURVE_SURFACE_TEXT_SIMULATE_NAMES_ICONS_TYPES
)

# === Curves modifiers by categories ===
if BLENDER_VERSION_MAJOR_POINT_MINOR >= 3.3:
    CURVES_GENERATE_NAMES_ICONS_TYPES = (
        ("Geometry Nodes", 'GEOMETRY_NODES', 'NODES'),
    )
else:
    CURVES_GENERATE_NAMES_ICONS_TYPES = (
        ("Geometry Nodes", 'NODETREE', 'NODES'),
    )

CURVES_ALL_NAMES_ICONS_TYPES = CURVES_GENERATE_NAMES_ICONS_TYPES

# === Lattice modifiers by categories ===
LATTICE_EDIT_NAMES_ICONS_TYPES = (
    ('Mesh Cache', 'MOD_MESHDEFORM', 'MESH_CACHE'),
)

LATTICE_DEFORM_NAMES_ICONS_TYPES = (
    ('Armature', 'MOD_ARMATURE', 'ARMATURE'),
    ('Cast', 'MOD_CAST', 'CAST'),
    ('Curve', 'MOD_CURVE', 'CURVE'),
    ('Hook', 'HOOK', 'HOOK'),
    ('Lattice', 'MOD_LATTICE', 'LATTICE'),
    ('Mesh Deform', 'MOD_MESHDEFORM', 'MESH_DEFORM'),
    ('Shrinkwrap', 'MOD_SHRINKWRAP', 'SHRINKWRAP'),
    ('Simple Deform', 'MOD_SIMPLEDEFORM', 'SIMPLE_DEFORM'),
    ('Warp', 'MOD_WARP', 'WARP'),
    ('Wave', 'MOD_WAVE', 'WAVE'),
)

LATTICE_SIMULATE_NAMES_ICONS_TYPES = (
    ('Soft Body', 'MOD_SOFT', 'SOFT_BODY'),
)

LATTICE_ALL_NAMES_ICONS_TYPES = (
    LATTICE_EDIT_NAMES_ICONS_TYPES
    + LATTICE_DEFORM_NAMES_ICONS_TYPES
    + LATTICE_SIMULATE_NAMES_ICONS_TYPES
)

# === Point Cloud modifiers by categories ===
if BLENDER_VERSION_MAJOR_POINT_MINOR >= 3.3:
    POINTCLOUD_GENERATE_NAMES_ICONS_TYPES = (
        ("Geometry Nodes", 'GEOMETRY_NODES', 'NODES'),
    )
else:
    POINTCLOUD_GENERATE_NAMES_ICONS_TYPES = (
        ("Geometry Nodes", 'NODETREE', 'NODES'),
    )

POINTCLOUD_ALL_NAMES_ICONS_TYPES = (
    POINTCLOUD_GENERATE_NAMES_ICONS_TYPES
)

# === Volume modifiers by categories ===
VOLUME_GENERATE_NAMES_ICONS_TYPES = (
    ('Mesh to Volume', 'VOLUME_DATA', 'MESH_TO_VOLUME'),
)

VOLUME_DEFORM_NAMES_ICONS_TYPES = (
    ('Volume Displace', 'VOLUME_DATA', 'VOLUME_DISPLACE'),
)

VOLUME_ALL_NAMES_ICONS_TYPES = (
    VOLUME_GENERATE_NAMES_ICONS_TYPES
    + VOLUME_DEFORM_NAMES_ICONS_TYPES
)


# === Don't support show_in_editmode ===
DONT_SUPPORT_SHOW_IN_EDITMODE = {
    'MESH_SEQUENCE_CACHE',
    'BUILD',
    'DECIMATE',
    'MULTIRES',
    'CLOTH',
    'COLLISION',
    'DYNAMIC_PAINT',
    'EXPLODE',
    'FLUID_SIMULATION',
    'PARTICLE_SYSTEM',
    'SMOKE',
    'SOFT_BODY',
    'VOLUME_TO_MESH',
    'MESH_TO_VOLUME',
    'VOLUME_DISPLACE'
}

# === Support show_on_cage ===
_deform_mods = {mod for _, _, mod in ALL_DEFORM_NAMES_ICONS_TYPES}
_other_show_on_cage_mods = {
    'DATA_TRANSFER',
    'NORMAL_EDIT',
    'WEIGHTED_NORMAL',
    'UV_PROJECT',
    'VERTEX_WEIGHT_EDIT',
    'VERTEX_WEIGHT_MIX',
    'VERTEX_WEIGHT_PROXIMITY',
    'ARRAY',
    'EDGE_SPLIT',
    'MASK',
    'MIRROR',
    'SOLIDIFY',
    'SUBSURF',
    'TRIANGULATE',
    'WELD',
    'NODES',
}
SUPPORT_SHOW_ON_CAGE = _deform_mods.union(_other_show_on_cage_mods)

# === Support use_apply_on_spline ===
SUPPORT_USE_APPLY_ON_SPLINE = {
    'ARMATURE',
    'CAST',
    'CURVE',
    'LATTICE',
    'SHRINKWRAP',
    'SIMPLE_DEFORM',
    'SMOOTH',
    'WARP',
    'WAVE',
}

# === Support apply_as_shape_key ===
_deform_mods = {mod for name, icon, mod in ALL_DEFORM_NAMES_ICONS_TYPES}
_other_shape_key_mods = {'CLOTH', 'SOFT_BODY', 'MESH_CACHE'}
SUPPORT_APPLY_AS_SHAPE_KEY = _deform_mods.union(_other_shape_key_mods)

# === Don't support copy ===
DONT_SUPPORT_COPY = {
    'CLOTH',
    'COLLISION',
    'DYNAMIC_PAINT',
    'FLUID',  # From 2.82 onwards
    'FLUID_SIMULATION',  # Before 2.82
    'PARTICLE_SYSTEM',
    'SMOKE',  # Before 2.82
    'SOFT_BODY'
}

# === Have the ability to use an object to define the center of the effect ===
HAVE_GIZMO_PROPERTY = {
    'NORMAL_EDIT': "target",
    'VERTEX_WEIGHT_PROXIMITY': "target",
    'ARRAY': "offset_object",
    'MIRROR': "mirror_object",
    'SCREW': "object",
    'CAST': "object",
    'HOOK': "object",
    'LATTICE': "object",
    'SIMPLE_DEFORM': "origin",
    'WAVE': "start_position_object"
}


# === 几何节点资产（Blender 5.0 起部分内置修改器改由资产提供） ===
# Blender 自带的 Generate 菜单里，这些 essentials 资产和内置修改器并列。
if BLENDER_VERSION_MAJOR_POINT_MINOR >= 5.0:
    ESSENTIALS_GENERATE_ASSETS = (
        ("Array", 'MOD_ARRAY'),
        ("Curve to Tube", 'MOD_CURVE_TO_TUBE'),
        ("Scatter on Surface", 'MOD_SCATTER_ON_SURFACE'),
    )
else:
    ESSENTIALS_GENERATE_ASSETS = ()

# 已被资产版本取代的内置修改器，在菜单里加后缀区分。
LEGACY_MODIFIER_TYPES = {'ARRAY'} if ESSENTIALS_GENERATE_ASSETS else set()
LEGACY_MODIFIER_SUFFIX_ZH = "（旧版）"

# 资产名本身要保持英文（Blender 靠它找资产），这里只是按钮上的中文显示名。
ESSENTIALS_ASSET_NAMES_ZH = {
    "Array": "阵列",
    "Curve to Tube": "曲线转管",
    "Scatter on Surface": "表面散布",
}


# === 中文显示名 ===
# 修改器显示名使用 Blender 官方简体中文译名，界面其余文字见各文件。
MODIFIER_NAMES_ZH = {
    "Armature": "骨架",
    "Array": "阵列",
    "Auto Smooth": "自动平滑",
    "Bevel": "倒角",
    "Boolean": "布尔",
    "Build": "建形",
    "Cast": "铸型",
    "Cloth": "布料",
    "Collision": "碰撞",
    "Curve": "曲线",
    "Data Transfer": "数据传递",
    "Decimate": "精简",
    "Displace": "置换",
    "Dynamic Paint": "动态绘画",
    "Edge Split": "拆边",
    "Edit Mesh": "编辑网格",
    "Explode": "爆破",
    "Fluid": "流体",
    "Geometry Nodes": "几何节点",
    "Hook": "钩挂",
    "Laplacian Deform": "拉普拉斯形变",
    "Lattice": "晶格",
    "Mask": "遮罩",
    "Mesh Cache": "网格缓存",
    "Mesh Deform": "网格形变",
    "Mesh Sequence Cache": "网格序列缓存",
    "Mesh to Volume": "网格 转为 体积",
    "Mirror": "镜像",
    "Multires": "多级精度",
    "Multiresolution": "多级精度",
    "Normal Edit": "法线编辑",
    "Ocean": "洋面",
    "Particle Instance": "粒子实例",
    "Particle System": "粒子系统",
    "Remesh": "重构网格",
    "Screw": "螺旋",
    "Shrinkwrap": "缩裹",
    "Simple Deform": "简易形变",
    "Skin": "蒙皮",
    "Smooth": "平滑",
    "Smooth Corrective": "矫正平滑",
    "Smooth Laplacian": "拉普拉斯平滑",
    "Soft Body": "软体",
    "Solidify": "实体化",
    "Subdivision Surface": "表面细分",
    "Surface": "表(曲)面",
    "Surface Deform": "表面形变",
    "Triangulate": "三角化",
    "UV Project": "UV 投射",
    "UV Warp": "UV 偏移",
    "Vertex Weight Edit": "顶点权重编辑",
    "Vertex Weight Mix": "顶点权重混合",
    "Vertex Weight Proximity": "顶点权重邻近",
    "Volume Displace": "体积置换",
    "Volume to Mesh": "体积 转为 网格",
    "Warp": "弯绕",
    "Wave": "波浪",
    "Weighted Normal": "加权法向",
    "Weld": "焊接",
    "Wireframe": "线框",
}

# 汉化前保存的偏好设置（收藏夹等）里存的是英文名，读取时映射成中文名。
MODIFIER_NAME_OLD_TO_NEW = dict(MODIFIER_NAMES_ZH)

_MODIFIER_NAME_NEW_TO_OLD = {zh: en for en, zh in MODIFIER_NAMES_ZH.items()}


def modifier_sort_key(mod):
    """按英文名排序，保持汉化前的菜单顺序。"""
    return _MODIFIER_NAME_NEW_TO_OLD.get(mod[0], mod[0])


def _translate_names(mods):
    return [(MODIFIER_NAMES_ZH.get(name, name), icon, mod) for name, icon, mod in mods]


# 所有对外导出的列表都换成中文显示名（内部计算仍用上面的英文列表）。
ALL_MODIFIERS_NAMES_ICONS_TYPES = _translate_names(ALL_MODIFIERS_NAMES_ICONS_TYPES)
ALL_EDIT_NAMES_ICONS_TYPES = _translate_names(ALL_EDIT_NAMES_ICONS_TYPES)
ALL_GENERATE_NAMES_ICONS_TYPES = _translate_names(ALL_GENERATE_NAMES_ICONS_TYPES)
ALL_DEFORM_NAMES_ICONS_TYPES = _translate_names(ALL_DEFORM_NAMES_ICONS_TYPES)
ALL_SIMULATE_NAMES_ICONS_TYPES = _translate_names(ALL_SIMULATE_NAMES_ICONS_TYPES)
MESH_EDIT_NAMES_ICONS_TYPES = _translate_names(MESH_EDIT_NAMES_ICONS_TYPES)
MESH_GENERATE_NAMES_ICONS_TYPES = _translate_names(MESH_GENERATE_NAMES_ICONS_TYPES)
MESH_DEFORM_NAMES_ICONS_TYPES = _translate_names(MESH_DEFORM_NAMES_ICONS_TYPES)
MESH_SIMULATE_NAMES_ICONS_TYPES = _translate_names(MESH_SIMULATE_NAMES_ICONS_TYPES)
MESH_ALL_NAMES_ICONS_TYPES = _translate_names(MESH_ALL_NAMES_ICONS_TYPES)
CURVE_SURFACE_TEXT_EDIT_NAMES_ICONS_TYPES = _translate_names(CURVE_SURFACE_TEXT_EDIT_NAMES_ICONS_TYPES)
CURVE_TEXT_GENERATE_NAMES_ICONS_TYPES = _translate_names(CURVE_TEXT_GENERATE_NAMES_ICONS_TYPES)
SURFACE_GENERATE_NAMES_ICONS_TYPES = _translate_names(SURFACE_GENERATE_NAMES_ICONS_TYPES)
CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES = _translate_names(CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES)
CURVE_SURFACE_TEXT_SIMULATE_NAMES_ICONS_TYPES = _translate_names(CURVE_SURFACE_TEXT_SIMULATE_NAMES_ICONS_TYPES)
CURVE_TEXT_ALL_NAMES_ICONS_TYPES = _translate_names(CURVE_TEXT_ALL_NAMES_ICONS_TYPES)
SURFACE_ALL_NAMES_ICONS_TYPES = _translate_names(SURFACE_ALL_NAMES_ICONS_TYPES)
CURVES_GENERATE_NAMES_ICONS_TYPES = _translate_names(CURVES_GENERATE_NAMES_ICONS_TYPES)
CURVES_ALL_NAMES_ICONS_TYPES = _translate_names(CURVES_ALL_NAMES_ICONS_TYPES)
LATTICE_EDIT_NAMES_ICONS_TYPES = _translate_names(LATTICE_EDIT_NAMES_ICONS_TYPES)
LATTICE_DEFORM_NAMES_ICONS_TYPES = _translate_names(LATTICE_DEFORM_NAMES_ICONS_TYPES)
LATTICE_SIMULATE_NAMES_ICONS_TYPES = _translate_names(LATTICE_SIMULATE_NAMES_ICONS_TYPES)
LATTICE_ALL_NAMES_ICONS_TYPES = _translate_names(LATTICE_ALL_NAMES_ICONS_TYPES)
POINTCLOUD_GENERATE_NAMES_ICONS_TYPES = _translate_names(POINTCLOUD_GENERATE_NAMES_ICONS_TYPES)
POINTCLOUD_ALL_NAMES_ICONS_TYPES = _translate_names(POINTCLOUD_ALL_NAMES_ICONS_TYPES)
VOLUME_GENERATE_NAMES_ICONS_TYPES = _translate_names(VOLUME_GENERATE_NAMES_ICONS_TYPES)
VOLUME_DEFORM_NAMES_ICONS_TYPES = _translate_names(VOLUME_DEFORM_NAMES_ICONS_TYPES)
VOLUME_ALL_NAMES_ICONS_TYPES = _translate_names(VOLUME_ALL_NAMES_ICONS_TYPES)
