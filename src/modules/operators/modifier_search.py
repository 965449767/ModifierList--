import bpy
from bpy.props import *
from bpy.types import Operator

from ..utils import get_ml_active_object, object_type_has_modifiers


# Blender keeps the strings of dynamic enum items only as long as Python
# holds a reference to them, so the last items are stored here.
_enum_items_cache = []


def modifier_enum_items(self, context):
    global _enum_items_cache

    # The callback can be called without a context, e.g. when the keymap
    # editor draws the operator's properties.
    if context is None:
        return _enum_items_cache

    ob = get_ml_active_object()

    if ob is None:
        _enum_items_cache = []
        return _enum_items_cache

    ml_props = context.window_manager.modifier_list

    if ob.type == 'MESH':
        mods = ml_props.mesh_modifiers
    elif ob.type in {'CURVE', 'FONT'}:
        mods = ml_props.curve_text_modifiers
    elif ob.type == 'CURVES':
        mods = ml_props.curves_modifiers
    elif ob.type == 'LATTICE':
        mods = ml_props.lattice_modifiers
    elif ob.type == 'POINTCLOUD':
        mods = ml_props.pointcloud_modifiers
    elif ob.type == 'SURFACE':
        mods = ml_props.surface_modifiers
    elif ob.type == 'VOLUME':
        mods = ml_props.volume_modifiers
    else:
        _enum_items_cache = []
        return _enum_items_cache

    _enum_items_cache = [(name, name, "") for name in mods.keys()]
    return _enum_items_cache


class OBJECT_OT_ml_add_modifier_from_search(Operator):
    bl_idname = "object.ml_modifier_add_from_search"
    bl_label = "从搜索添加修改器"
    bl_description = "搜索修改器并添加到活动物体。"
    bl_options = {'REGISTER', 'UNDO'}
    bl_property = "modifier_name"

    modifier_name: EnumProperty(items=modifier_enum_items, options={'HIDDEN'})

    @classmethod
    def poll(cls, context):
        ob = get_ml_active_object()

        if not ob:
            return False

        if not object_type_has_modifiers(ob):
            return False

        return ob.library is None or ob.override_library is not None

    def execute(self, context):
        ml_props = context.window_manager.modifier_list
        mod_type = ml_props.all_modifiers[self.modifier_name].value
        bpy.ops.object.ml_modifier_add('INVOKE_DEFAULT', modifier_type=mod_type)

        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.invoke_search_popup(self)
        return {'CANCELLED'}
