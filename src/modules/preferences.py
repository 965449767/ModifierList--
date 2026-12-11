import json
import math
import os

import bpy
# import rna_keymap_ui
from bpy.props import *
from bpy.types import AddonPreferences, PropertyGroup
from mathutils import Vector

from .icons import load_icons
from .modifier_categories import ALL_MODIFIERS_NAMES_ICONS_TYPES, MODIFIER_NAME_OLD_TO_NEW
from .ui.properties_editor import register_DATA_PT_modifiers, reregister_DATA_PT_modifiers
from .ui.ui_common import box_with_header, favourite_modifiers_configuration_layout
from .ui.sidebar import update_sidebar_category
from .. import __package__ as base_package

# Property reading
# ======================================================================

def ensure_valid_read_value(value):
    if isinstance(value, list):
        if not value or isinstance(value[0], str):
            return set(value)
    elif isinstance(value, dict) and value["type"] == "Vector":
        return Vector(value["value"])

    return value


def fill_prefs(prefs_dict, prefs):
    for prop in prefs_dict.keys():
        if prop not in prefs.__annotations__:
            continue
        
        if prop == "flip_axis" and prefs_dict[prop] == []: # Workaround error if old prefs are used in 4.4
            continue

        prop_in_prefs = getattr(prefs, prop)

        if isinstance(prop_in_prefs, PropertyGroup):
            fill_prefs(prefs_dict[prop], prop_in_prefs)
        else:
            value = ensure_valid_read_value(prefs_dict[prop])
            # 收藏夹里旧配置存的是英文修改器名，读入时换成中文名。
            if prop.startswith("modifier_") and prop[-1].isdigit() and isinstance(value, str):
                value = MODIFIER_NAME_OLD_TO_NEW.get(value, value)
            try:
                setattr(prefs, prop, value)
            except (TypeError, ValueError) as e:
                # A value saved by another Blender version can have a
                # different type (e.g. Mesh Cache's flip_axis is a set
                # before 4.4 and a bool vector after). Skip it instead of
                # failing to enable the addon.
                print(f"Modifier List: skipped preference '{prop}': {e}")


def read_prefs(prefs_file):
    """Read preferences from a json"""
    if not os.path.exists(prefs_file) or not prefs_file.endswith(".json"):
        return

    with open(prefs_file) as f:
        try:
            prefs_dict = json.load(f)
        except json.decoder.JSONDecodeError:
            return

    prefs = bpy.context.preferences.addons[base_package].preferences
    fill_prefs(prefs_dict, prefs)


# Property writing
# ======================================================================

def ensure_valid_write_value(value):
    if isinstance(value, set):
        return list(value)
    elif isinstance(value, Vector):
        return {
            "type": "Vector",
            "value": value.to_tuple()
        }
    elif type(value).__name__ == "bpy_prop_array":
        return list(value)

    return value


def create_prefs_dict():
    prefs = bpy.context.preferences.addons[base_package].preferences
    prefs_dict = {}
    fill_prefs_dict(prefs, prefs_dict)
    return prefs_dict


def fill_prefs_dict(prefs, prefs_dict):
    for prop in prefs.__annotations__:
        prop_in_prefs = getattr(prefs, prop)
        if isinstance(prop_in_prefs, PropertyGroup):
            prefs_dict[prop] = {}
            fill_prefs_dict(prop_in_prefs, prefs_dict[prop])
        else:
            prefs_dict[prop] = ensure_valid_write_value(prop_in_prefs)


def write_prefs():
    """Write preferences into a json"""
    prefs_dict = create_prefs_dict()
    config_dir = bpy.utils.user_resource('CONFIG')
    ml_config_dir = os.path.join(config_dir, base_package)

    if not os.path.exists(ml_config_dir):
        os.makedirs(ml_config_dir, exist_ok=True)

    prefs_file = os.path.join(ml_config_dir, "preferences.json")

    with open(prefs_file, 'w', encoding='utf-8') as f:
        json.dump(prefs_dict, f, ensure_ascii=False, indent=4)


# Callbacks
# ======================================================================


# On registering the addon, triggering the update function for every
# property would be very slow, so in that case that should be skipped.
skip_writing_prefs = False


def prefs_callback(self, context):
    if not skip_writing_prefs:
        write_prefs()


def use_properties_editor_callback(self, context):
    register_DATA_PT_modifiers(self, context)
    prefs_callback(self, context)


def properties_editor_style_callback(self, context):
    # Ensure stack layout won't stay visible when switching from stack
    # to list.
    reregister_DATA_PT_modifiers(self, context)
    prefs_callback(self, context)


def sidebar_category_callback(self, context):
    update_sidebar_category()
    prefs_callback(self, context)


def icon_color_callback(self, context):
    load_icons()
    prefs_callback(self, context)


# Modifier default settings
# ======================================================================

MODIFIER_CLASS_MAP = {
    "ARMATURE": "ArmatureModifier",
    "ARRAY": "ArrayModifier",
    "BEVEL": "BevelModifier",
    "BOOLEAN": "BooleanModifier",
    "BUILD": "BuildModifier",
    "CAST": "CastModifier",
    "CLOTH": "ClothModifier",
    "COLLISION": "CollisionModifier",
    "CORRECTIVE_SMOOTH": "CorrectiveSmoothModifier",
    "CURVE": "CurveModifier",
    "DATA_TRANSFER": "DataTransferModifier",
    "DECIMATE": "DecimateModifier",
    "DISPLACE": "DisplaceModifier",
    "DYNAMIC_PAINT": "DynamicPaintModifier",
    "EDGE_SPLIT": "EdgeSplitModifier",
    "EXPLODE": "ExplodeModifier",
    "FLUID": "FluidModifier",
    "HOOK": "HookModifier",
    "LAPLACIANDEFORM": "LaplacianDeformModifier",
    "LAPLACIANSMOOTH": "LaplacianSmoothModifier",
    "LATTICE": "LatticeModifier",
    "MASK": "MaskModifier",
    "MESH_CACHE": "MeshCacheModifier",
    "MESH_DEFORM": "MeshDeformModifier",
    "MESH_SEQUENCE_CACHE": "MeshSequenceCacheModifier",
    "MESH_TO_VOLUME": "MeshToVolumeModifier",
    "MIRROR": "MirrorModifier",
    "MULTIRES": "MultiresModifier",
    "NODES": "NodesModifier",
    "NORMAL_EDIT": "NormalEditModifier",
    "OCEAN": "OceanModifier",
    "PARTICLE_INSTANCE": "ParticleInstanceModifier",
    "PARTICLE_SYSTEM": "ParticleSystemModifier",
    "REMESH": "RemeshModifier",
    "SCREW": "ScrewModifier",
    "SHRINKWRAP": "ShrinkwrapModifier",
    "SIMPLE_DEFORM": "SimpleDeformModifier",
    "SKIN": "SkinModifier",
    "SMOOTH": "SmoothModifier",
    "SOFT_BODY": "SoftBodyModifier",
    "SOLIDIFY": "SolidifyModifier",
    "SUBSURF": "SubsurfModifier",
    "SURFACE_DEFORM": "SurfaceDeformModifier",
    "TRIANGULATE": "TriangulateModifier",
    "UV_PROJECT": "UVProjectModifier",
    "UV_WARP": "UVWarpModifier",
    "VERTEX_WEIGHT_EDIT": "VertexWeightEditModifier",
    "VERTEX_WEIGHT_MIX": "VertexWeightMixModifier",
    "VERTEX_WEIGHT_PROXIMITY": "VertexWeightProximityModifier",
    "VOLUME_DISPLACE": "VolumeDisplaceModifier",
    "VOLUME_TO_MESH": "VolumeToMeshModifier",
    "WARP": "WarpModifier",
    "WAVE": "WaveModifier",
    "WEIGHTED_NORMAL": "WeightedNormalModifier",
    "WELD": "WeldModifier",
    "WIREFRAME": "WireframeModifier"
}


# For some reason some modifier properties' RNA defaults are different
# than the actual initial values the modifier has when it's added, so
# these need to be listed here.
ACTUAL_MODIFIER_DEFAULTS_PER_MODIFIER = {
    "BEVEL": {
        "loop_slide": True,
        "use_clamp_overlap": True
    },
    "DATA_TRANSFER": {
        "data_types_edges": set(),
        "data_types_loops": set(),
        "data_types_polys": set(),
        "data_types_verts": set(),
        "mix_factor": 1.0
    },
    "DECIMATE": {"delimit": set()},
    "HOOK": {"matrix_inverse": (
                0.0, 0.0, 0.0, 0.0,
                0.0, 0.0, 0.0, 0.0,
                0.0, 0.0, 0.0, 0.0,
                0.0, 0.0, 0.0, 0.0
            )
    },
    "MESH_CACHE": {"flip_axis": set() if bpy.app.version < (4, 4, 0) else (False, False, False)},
    "MESH_SEQUENCE_CACHE": {"read_data": {'VERT', 'UV', 'POLY', 'COLOR'}},
    "MESH_TO_VOLUME": {
        "density": 1.0,
        "exterior_band_width": 0.1,
        "interior_band_width": 0.1,
        "use_fill_volume": True,
        "voxel_amount": 32,
        "voxel_size": 0.1
    },
    "MIRROR": {
        "use_axis": (True, False, False),
        "use_mirror_merge": True
    },
    "NORMAL_EDIT": {"use_direction_parallel": False},
    "SUBSURF": {"use_limit_surface": True},
    "VERTEX_WEIGHT_PROXIMITY": {
        "proximity_geometry": {'VERTEX'},
        "proximity_mode": 'OBJECT'
    },
    "VOLUME_DISPLACE": {
        "strength": 0.5,
        "texture_mid_level": (0.5, 0.5, 0.5),
        "texture_sample_radius": 1.0},
    "VOLUME_TO_MESH": {
        "threshold": 0.1,
        "voxel_amount": 32,
        "voxel_size": 0.1
    },
}


SETTINGS_TO_IGNORE_PER_MODIFIER = {
    "DATA_TRANSFER": {
        # These are enums whose items depend on the source object and
        # can't therefore be set beforehand. Or, actually, one of the
        # items in enum_items seems to be 'ACTIVE' but then it doesn't
        # seem to be a valid option for the modifier.
        "layers_vgroup_select_src",
        "layers_vcol_select_src",
        "layers_vcol_loop_select_src",
        "layers_vcol_vert_select_src",
        "layers_uv_select_src",
        # As with the settings above, these settings' enum_items also
        # include the option 'ACTIVE' but again it's not a valid option
        # to set for the modifier. Other options are 'NAME' and 'INDEX'
        # and the data layer names of the destination object. The
        # simplest thing is to just ignore these as well.
        "layers_vgroup_select_dst",
        "layers_vcol_select_dst",
        "layers_vcol_loop_select_dst",
        "layers_vcol_vert_select_dst",
        "layers_uv_select_dst",
        # For some reason, setting data_types_polys to any value
        # disables the 'UV' option in data_types_loops enum, so it has
        # to be ignored.
        "data_types_polys"
    },
    "HOOK": {
        # It shouldn't be useful to set a default for this, this isn't
        # even shown in the modifier's UI.
        "matrix_inverse"
    },
    "MULTIRES": {
        # levels, sculpt_levels or render_levels can't be set directly,
        # which wouldn't make sense anyway.
        "levels",
        "sculpt_levels",
        "render_levels"
    }
}


class ModifierDefaults(PropertyGroup):
    pass


def add_modifier_defaults_groups():
    modifier_defaults_groups = []

    ModifierDefaults.__annotations__ = dict()

    for identifier, class_name in MODIFIER_CLASS_MAP.items():
        specific_modifier_group = type(identifier + "_Defaults", (PropertyGroup,), {})
        modifier_defaults_groups.append(specific_modifier_group)
        ModifierDefaults.__annotations__[identifier] = PointerProperty(
            type=specific_modifier_group)
        cls = getattr(bpy.types, class_name)
        add_modifier_defaults_group_props(identifier, cls, specific_modifier_group)

    return modifier_defaults_groups


def add_modifier_defaults_group_props(identifier, cls, property_group):
    attrs_to_filter = {
        "show_render",
        "show_viewport",
        "show_in_editmode",
        "show_on_cage",
        "use_apply_on_spline",
        "show_expanded",
        "is_active",
        "debug_options",
        "use_pin_to_last"
    }
    all_mod_attrs = cls.bl_rna.properties.values()
    mod_settings = [attr for attr in all_mod_attrs
                    if attr.identifier not in attrs_to_filter
                    and not attr.identifier.startswith("_")]

    property_group.__annotations__ = dict()

    for setting in mod_settings:
        if setting.is_readonly:
            continue

        if identifier in SETTINGS_TO_IGNORE_PER_MODIFIER.keys():
            if setting.identifier in SETTINGS_TO_IGNORE_PER_MODIFIER[identifier]:
                continue

        prop_class_name = type(setting).__name__

        if prop_class_name in {"CollectionProperty", "PointerProperty", "StringProperty"}:
            continue

        kwargs = {
            "name": setting.name,
            "description": setting.description
        }

        if prop_class_name == "EnumProperty":
            enum_items = [(s.identifier, s.name, s.description, s.value)
                            for s in setting.enum_items.values()]
            kwargs["items"] = enum_items
            if setting.is_enum_flag:
                kwargs["options"] = {'ENUM_FLAG'}
                kwargs["default"] = setting.default_flag
            else:
                kwargs["default"] = setting.default
        elif prop_class_name in {"FloatProperty", "IntProperty"}:
            kwargs["min"] = setting.hard_min
            kwargs["max"] = setting.hard_max
            kwargs["soft_min"] = setting.soft_min
            kwargs["soft_max"] = setting.soft_max

            # Some modifier properties have a wrong subtype, which need
            # to be worked around. Also, even reading some would cause
            # warnings in the console.
            # https://developer.blender.org/T89213
            # Shrkinwrap's "offset" and "project_limit" and Warp's
            # "falloff_radius" have been fixed in Blender 3.0.
            if ((identifier == 'SHRINKWRAP' and setting.identifier in {"offset", "project_limit"})
                    or (identifier == 'WARP' and setting.identifier == "falloff_radius")):
                kwargs["subtype"] = 'DISTANCE'
            elif identifier == 'NORMAL_EDIT' and setting.identifier == "offset":
                kwargs["subtype"] = 'COORDINATES'
            elif not (identifier == 'OCEAN' and setting.identifier == "wind_velocity"):
                kwargs["subtype"] = setting.subtype

            if prop_class_name == "FloatProperty":
                kwargs["unit"] = setting.unit

        if hasattr(setting, "is_array") and setting.is_array:
            kwargs["size"] = setting.array_length
            kwargs["default"] = setting.default_array
            if prop_class_name == "FloatProperty":
                prop = FloatVectorProperty
            elif prop_class_name == "IntProperty":
                prop = IntVectorProperty
            elif prop_class_name == "BoolProperty":
                prop = BoolVectorProperty
        else:
            prop = getattr(bpy.props, prop_class_name)
            if prop_class_name != "EnumProperty":
                kwargs["default"] = setting.default

        # Override the RNA default with the actual default if they don't
        # match.
        if identifier in ACTUAL_MODIFIER_DEFAULTS_PER_MODIFIER.keys():
            actual_defaults = ACTUAL_MODIFIER_DEFAULTS_PER_MODIFIER[identifier]
            if setting.identifier in actual_defaults.keys():
                kwargs["default"] = actual_defaults[setting.identifier]

        kwargs["update"] = prefs_callback

        property_group.__annotations__[setting.identifier] = prop(**kwargs)


# Preferences
# ======================================================================

class Preferences(AddonPreferences):
    bl_idname = base_package

    # === General settings ===
    use_sidebar: BoolProperty(
        name="侧栏",
        description="启用/禁用侧边栏标签页",
        default=True,
        update=prefs_callback)

    use_properties_editor: BoolProperty(
        name="属性编辑器",
        description="启用/禁用属性编辑器内的界面",
        default=True,
        update=use_properties_editor_callback)

    style_items = [
        ("LIST", "列表", "", 1),
        ("STACK", "堆栈", "", 2)
    ]

    properties_editor_style: EnumProperty(
        items=style_items,
        name="属性编辑器样式",
        description="在属性编辑器中显示修改器的方式",
        update=properties_editor_style_callback)
    
    show_search_and_menu_bar: BoolProperty(
        name="搜索与添加菜单",
        description="在属性编辑器中显示搜索栏与菜单栏",
        default=True,
        update=use_properties_editor_callback)
    
    show_apply_copy_pin_bar: BoolProperty(
        name="操作栏",
        description="在属性编辑器中显示应用、复制和固定栏",
        default=True,
        update=use_properties_editor_callback)
    
    classic_display_order: BoolProperty(
        name="经典可见性按钮顺序",
        description="按经典顺序显示修改器的可见性按钮",
        default=False,
        update=prefs_callback)
    

    sidebar_style: EnumProperty(
        items=style_items,
        name="侧边栏样式",
        description="在侧边栏中显示修改器的方式",
        update=prefs_callback)

    popup_style: EnumProperty(
        items=style_items,
        name="弹窗样式",
        description="在弹窗中显示修改器的方式",
        update=prefs_callback)

    keep_sidebar_visible: BoolProperty(
        name="保持侧边栏面板可见",
        description="始终保持侧边栏面板可见",
        update=prefs_callback)

    sidebar_category: StringProperty(
        name="侧边栏分类",
        default="Modifier List",
        update=sidebar_category_callback)

    favourites_per_row_items = [
        ("2", "2", "", 1),
        ("3", "3", "", 2),
        ("4", "4", "", 3),
    ]
    favourites_per_row: EnumProperty(
        items=favourites_per_row_items,
        name="每行收藏数",
        description="每行显示的收藏修改器数量",
        default="3",
        update=prefs_callback)

    auto_sort_favourites_when_choosing_from_menu: BoolProperty(
        name="从菜单选择时自动排序收藏",
        description="从菜单选择收藏修改器时自动排序，并移除收藏之间的空位",
        update=prefs_callback)

    modifier_01: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_02: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_03: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_04: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_05: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_06: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_07: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_08: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_09: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_10: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_11: StringProperty(description="添加收藏的修改器", update=prefs_callback)
    modifier_12: StringProperty(description="添加收藏的修改器", update=prefs_callback)

    use_icons_in_favourites: BoolProperty(
        name="在收藏中显示图标",
        description="在收藏修改器按钮上显示图标",
        default=True,
        update=prefs_callback)

    insert_modifier_after_active: BoolProperty(
        name="在活动修改器之后插入新修改器",
        description="添加新修改器时，插入到活动修改器之后。\n按住 Ctrl 可临时反转此行为。（关闭时行为相反）。\n注意：在面数很多的网格上会非常慢",
        update=prefs_callback)

    disallow_applying_hidden_modifiers: BoolProperty(
        name="禁止应用隐藏的修改器",
        description="禁止应用在视口中隐藏的修改器。\n按住 Alt 可临时反转。（关闭时行为相反）",
        update=prefs_callback)
    
    alwayse_show_use_pin_to_last: BoolProperty(
        name="始终显示「固定到上一个」选项",
        description="始终显示「固定到上一个」选项的图标",
        default=False,
        update=prefs_callback)

    icon_color_items = [
        ("black", "Black", "", 1),
        ("white", "White", "", 2)
    ]
    icon_color: EnumProperty(
        items=icon_color_items,
        name="图标颜色",
        description="插件自定义图标的颜色",
        default="white",
        update=icon_color_callback)

    reverse_list: BoolProperty(
        name="反转列表",
        description="永久反转列表顺序",
        update=prefs_callback)

    show_general_settings_region: BoolProperty(
        name="修改器选项栏",
        description="隐藏显示修改器名称和显示设置的区域。同样的设置也位于修改器列表中",
        update=prefs_callback, default=True)

    show_confirmation_popups: BoolProperty(
        name="确认弹窗",
        description="为「应用所有修改器」和「移除所有修改器」操作显示确认弹窗",
        default=True,
        update=prefs_callback)

    show_batch_ops_in_main_layout_with_stack_style: BoolProperty(
        name="堆栈样式下在主布局显示批量操作",
        description="使用堆栈布局时，在主布局中单独一行显示批量操作。否则它们位于「修改器扩展」弹出面板中",
        default=True,
        update=prefs_callback)

    batch_ops_reports_items = [
        ("APPLY", "应用", ""),
        ("REMOVE", "移除", ""),
        ("TOGGLE_VISIBILITY", "切换可见性", "")
    ]
    batch_ops_reports: EnumProperty(
        items=batch_ops_reports_items,
        name="显示信息提示的对象",
        description="显示批量操作的信息提示",
        default={'APPLY', 'REMOVE', 'TOGGLE_VISIBILITY'},
        options={'ENUM_FLAG'},
        update=prefs_callback)

    # === Popup settings ===
    popup_width: IntProperty(
        name="宽度",
        description="弹窗宽度（不含导航栏）",
        default=300,
        update=prefs_callback)

    mod_list_def_len: IntProperty(
        name="",
        description="弹窗中修改器列表默认/最少显示的行数",
        default=7,
        update=prefs_callback)

    use_props_dialog: BoolProperty(
        name="使用对话框式弹窗",
        description="使用对话框式弹窗，鼠标移出时不会关闭",
        update=prefs_callback)

    # === Gizmo object settings ===
    parent_new_gizmo_to_object: BoolProperty(
        name="自动将控制物体父级设为活动物体",
        description="添加控制物体时自动将其父级设为活动物体",
        update=prefs_callback)

    match_gizmo_size_to_object: BoolProperty(
        name="让控制物体尺寸匹配活动物体",
        description="自动将控制物体的尺寸匹配到活动物体（应用修改器前）的最大尺寸。\n注意：在面数多的网格上可能有点慢",
        update=prefs_callback)

    always_delete_gizmo: BoolProperty(
        name="始终删除控制物体",
        description="应用或移除修改器时始终删除控制物体。关闭时只有按住 Shift 才会删除",
        update=prefs_callback)

    # === Modifier defaults ===
    modifier_defaults: PointerProperty(type=ModifierDefaults)

    def draw(self, context):
        layout = self.layout
        wm = context.window_manager

        ml_props = wm.modifier_list
        prefs_ui_props = ml_props.preferences_ui_props

        # === Info ===
        col = layout.column()
        col.label(icon='INFO',
                  text="偏好设置自动保存在 Blender 的配置文件夹中")

        # === Import ===
        row = layout.row(align=True)
        filepath = os.path.dirname(bpy.utils.resource_path('USER')) + os.path.sep
        row.operator("ml.open_preferences_folder", icon='FILE_FOLDER')
        row.operator("wm.ml_preferences_import", icon='IMPORT').filepath = filepath

        layout.separator()

        # === Enable/disable in Properties Editor and sidebar ===
        row = layout.row()
        row.label(text="显示于：")
        row.prop(self, "use_properties_editor")
        row.prop(self, "use_sidebar")


        # === UI style ===
        row = layout.row()
  
        row.label(text="界面样式：")
        row.row().prop(self, "properties_editor_style", expand=True)

        row = layout.row()
        row = layout.row()
        row = layout.row()
        row.label(text="显示界面元素：")
        row = layout.row()

        row.prop(self, "show_search_and_menu_bar")
        row.prop(self, "alwayse_show_use_pin_to_last")

        if self.properties_editor_style == 'LIST':
            row = layout.row()
            row.prop(self, "show_apply_copy_pin_bar")
        row.prop(self, "show_general_settings_region")


        # template_modifiers() doesn't currently work outside of
        # Properties Editor, so sidebar_style and popup_style are
        # disabled. https://developer.blender.org/T88655.
        # layout.label(text="The next two settings are currently disabled because of a bug in "
        #              "Blender (T88655)", icon='INFO')

        # split = layout.split()
        # split.label(text="Sidebar")
        # row = split.row()
        # row.enabled = False
        # row.prop(self, "sidebar_style", expand=True)

        # split = layout.split()
        # split.label(text="Popup")
        # row = split.row()
        # row.enabled = False
        # row.prop(self, "popup_style", expand=True)

        # === Sidebar ===
        if self.use_sidebar:
            layout.separator()

            layout.prop(self, "keep_sidebar_visible")
            split = layout.split()
            split.label(text="侧边栏分类")
            split.prop(self, "sidebar_category", text="")

        layout.separator()

        # === Favourite modifiers ===
        _, box = box_with_header(layout, "Favourite Modifiers", prefs_ui_props,
                                 "favourite_modifiers_expand")

        if prefs_ui_props.favourite_modifiers_expand:
            split = box.split()
            split.label(text="每行收藏数")
            split.row().prop(self, "favourites_per_row", expand=True)

            # box.separator()

            favourite_modifiers_configuration_layout(context, box)

            # box.separator() # wasted space

            # box.prop(self, "use_icons_in_favourites")

        # === General ===
        _, box = box_with_header(layout, "General", prefs_ui_props, "general_expand")

        if prefs_ui_props.general_expand:
            box.prop(self, "insert_modifier_after_active")
            box.prop(self, "disallow_applying_hidden_modifiers")

            split = box.split()
            split.label(text="图标颜色")
            split.row().prop(self, "icon_color", expand=True)

            box.prop(self, "classic_display_order")
            box.prop(self, "reverse_list")
    
            split = box.split()
            split.label(text="显示")
            box.prop(self, "show_confirmation_popups")
            box.prop(self, "show_batch_ops_in_main_layout_with_stack_style")

            split = box.split()
            split.label(text="显示信息提示的对象")
            split.row().prop(self, "batch_ops_reports", expand=True)

        # === Popup ===
        _, box = box_with_header(layout, "Popup", prefs_ui_props, "popup_expand")

        if prefs_ui_props.popup_expand:
            row = box.row()
            import rna_keymap_ui
            # Draw the user keyconfig's copy of the keymap item. Changes
            # made to the addon keyconfig's item aren't saved, so they
            # would be lost on restart.
            kc = bpy.context.window_manager.keyconfigs.user
            from ..keymap import addon_keymaps

            for addon_km, addon_kmi in addon_keymaps:
                if addon_kmi.name != "Modifier Popup":
                    continue

                km = kc.keymaps.get(addon_km.name)
                if km is None:
                    continue

                kmi = next((item for item in km.keymap_items
                            if item.idname == addon_kmi.idname), None)
                if kmi is None:
                    continue

                row = box.row()
                row.context_pointer_set("keymap", km)
                rna_keymap_ui.draw_kmi([], kc, km, kmi, row, 0)

            row = box.row()
            row.label(text="宽度")
            row.prop(self, "popup_width", text="")

            row = box.row()
            row.label(text="修改器列表默认/最小高度")
            row.prop(self, "mod_list_def_len")

            box.prop(self, "use_props_dialog")

        # === Gizmo object ===
        _, box = box_with_header(layout, "Gizmo", prefs_ui_props, "gizmo_expand")

        if prefs_ui_props.gizmo_expand:
            box.prop(self, "parent_new_gizmo_to_object")
            box.prop(self, "match_gizmo_size_to_object")
            box.prop(self, "always_delete_gizmo")

        # === Modifier Defaults ===
        _, box = box_with_header(layout, "Modifier Defaults", prefs_ui_props,
                                 "modifier_defaults_expand")

        if prefs_ui_props.modifier_defaults_expand:
            row = box.row()
            row.prop_search(prefs_ui_props, "modifier_to_show_defaults_for", ml_props,
                            "all_modifiers", text="", icon='MODIFIER')

            sub = row.row()
            sub.scale_x = 0.7
            sub.operator("wm.ml_modifier_defaults_reset", text="重置为默认值",
                         icon='LOOP_BACK')

            mod_name = prefs_ui_props.modifier_to_show_defaults_for

            if not mod_name:
                box.label(text="选择一个修改器以显示其默认设置")
                return

            if mod_name == "Geometry Nodes":
                box.label(text="没有可用的设置")
                return

            box.separator(factor=0.1)

            sub = box.box()

            mod_type = ml_props.all_modifiers[mod_name].value
            prop_group = getattr(self.modifier_defaults, mod_type)

            for prop in prop_group.__annotations__.keys():
                sub.prop(prop_group, prop)


# Registering
# ======================================================================

classes = None


def register_ml_prefrences():
    defaults_groups = add_modifier_defaults_groups()

    global classes
    classes = [
        *defaults_groups,
        ModifierDefaults,
        Preferences
    ]

    for cls in classes:
        bpy.utils.register_class(cls)

    # === Read preferences from a json ===
    config_dir = bpy.utils.user_resource('CONFIG')
    prefs_file = os.path.join(config_dir, base_package, "preferences.json")

    global skip_writing_prefs
    skip_writing_prefs = True
    read_prefs(prefs_file)
    skip_writing_prefs = False

def unregister_ml_preferences():
    # === Write preferences into a json ===
    write_prefs()

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
