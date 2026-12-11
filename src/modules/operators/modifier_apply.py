import numpy as np

import bpy
from bpy.props import *
from bpy.types import Operator
from ... import __package__ as base_package

from . import lattice_toggle_editmode, lattice_toggle_editmode_prop_editor
from ..modifier_categories import CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES
from ..multiuser_data_modifier_apply_utils import LinkedObjectDataChanger
from ..utils import (
    delete_gizmo_object,
    delete_ml_vertex_group,
    get_gizmo_object_from_modifier,
    get_ml_active_object,
)


class OBJECT_OT_ml_modifier_apply_multi_user_data_dialog(Operator):
    bl_idname = "object.ml_modifier_apply_multi_user_data_dialog"
    bl_label = "应用修改器对话框"
    bl_options = {'INTERNAL'}

    op_name: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        return {'FINISHED'}

    def invoke(self, context, event):
        ml_active_ob = get_ml_active_object()
        active_mod_index = ml_active_ob.ml_modifier_active_index
        self.modifier_name = ml_active_ob.modifiers[active_mod_index].name

        return context.window_manager.invoke_popup(self, width=360)

    def draw(self, context):
        ml_active_ob = get_ml_active_object()

        layout = self.layout

        # Popups can't be closed manually, so just show a label after
        # the modifier has been applied.
        try:
            ml_active_ob.modifiers[self.modifier_name]
        except KeyError:
            layout.label(text="完成")
            return

        layout.label(text="该物体的数据被多个物体共用，你想怎么做？")

        layout.separator()

        op = layout.operator(self.op_name, text="仅应用到活动物体（断开链接）")
        op.multi_user_data_apply_method = 'APPLY_TO_SINGLE'

        op = layout.operator(self.op_name, text="应用到所有物体")
        op.multi_user_data_apply_method = 'APPLY_TO_ALL'


class ApplyModifier:
    """Base operator for applying a modifier"""
    bl_idname = "object.ml_modifier_apply"
    bl_label = "应用修改器"
    bl_description = ("应用修改器并把它从堆栈中移除。\n\n按住 Shift 同时删除它的控制物体（如果有）")
    bl_options = {'REGISTER', 'INTERNAL', 'UNDO'}

    multi_user_data_apply_method_items = [
        ('NONE', "无", ""),
        ("APPLY_TO_SINGLE", "应用到单个", ""),
        ("APPLY_TO_ALL", "应用到全部", "")
    ]
    multi_user_data_apply_method: EnumProperty(
        items=multi_user_data_apply_method_items,
        default='NONE',
        options={'HIDDEN', 'SKIP_SAVE'})
    delete_gizmo: BoolProperty(default=False, options={'HIDDEN', 'SKIP_SAVE'})

    apply_as: None
    keep_modifier_when_applying_as_shapekey = False

    @classmethod
    def poll(cls, context):
        ob = get_ml_active_object()

        if not ob:
            return False

        data = ob.data
        mod = ob.modifiers[ob.ml_modifier_active_index]

        if ob.library:
            return False
        elif ob.override_library and (data.library or data.override_library):
            return False
        elif ob.override_library and not (data.library or data.override_library):
            if not mod.is_property_overridable_library("name"):
                return False

        return True

    def execute(self, context):
        prefs = bpy.context.preferences.addons[base_package].preferences
        ob = context.active_object
        ml_active_ob = get_ml_active_object()
        ml_active_ob_init_data_name = ml_active_ob.data.name
        active_mod_index = ml_active_ob.ml_modifier_active_index
        mod = ml_active_ob.modifiers[active_mod_index]
        mod_name = mod.name

        # Get the gizmo object and the vertex group, so they can be
        # deleted after applying the modifier. Also get the modifier
        # type for that.
        gizmo_ob = get_gizmo_object_from_modifier(mod)
        vert_group = mod.vertex_group if hasattr(mod, "vertex_group") else None
        mod_type = mod.type

        is_editmode = context.mode.startswith("EDIT")

        if is_editmode:
            bpy.ops.object.editmode_toggle()
            # Add an undo step to avoid problems with undo
            bpy.ops.ed.undo_push(message="Toggle Editmode")

        # Make applying modifiers possible when the object's data is
        # used by other objects too.
        if self.multi_user_data_apply_method != 'NONE':
            self.linked_object_data_changer = LinkedObjectDataChanger(ml_active_ob)
            self.linked_object_data_changer.make_active_instance_data_unique()

        success = self.apply_modifier(context, ml_active_ob, is_editmode)

        if not success:
            return {'CANCELLED'}

        if is_editmode:
            # Add an undo step to avoid problems with undo
            bpy.ops.ed.undo_push(message="Apply Modifier")
            if ob.type == 'LATTICE':
                self.ensure_correct_mode_after_applying_lattice(context)
            else:
                bpy.ops.object.editmode_toggle()

        # Apply the modifier to all instances
        if self.multi_user_data_apply_method == 'APPLY_TO_ALL':
            self.remove_modifier_from_instances(ml_active_ob_init_data_name, mod_name, mod_type)
            self.linked_object_data_changer.assign_new_data_to_other_instances()

        # Report if the modifier was not first
        if active_mod_index != 0:
            self.report({'INFO'}, "应用的修改器不是第一个，可能导致不可预料的结果")

        # Delete the gizmo object and the vertex group
        if self.delete_gizmo or prefs.always_delete_gizmo:
            if not self.keep_modifier_when_applying_as_shapekey:
                self.delete_gizmo_and_vertex_group(context, ml_active_ob, mod_type, gizmo_ob,
                                                   vert_group)

        return {'FINISHED'}

    def invoke(self, context, event):
        self.delete_gizmo = self.delete_gizmo or event.shift
        ml_active_ob = get_ml_active_object()
        active_mod_index = ml_active_ob.ml_modifier_active_index
        active_mod = ml_active_ob.modifiers[active_mod_index]
        prefs = bpy.context.preferences.addons[base_package].preferences
        disallow_applying_hidden_modifiers = (
            not prefs.disallow_applying_hidden_modifiers if event.alt
            else prefs.disallow_applying_hidden_modifiers)

        if disallow_applying_hidden_modifiers:

            if not active_mod.show_viewport:
                self.report({'INFO'}, "修改器在视口中隐藏，已跳过应用")
                return {'CANCELLED'}

        if self.apply_as == 'SHAPE':
            return self.execute(context)

        if self.multi_user_data_apply_method == 'NONE' and ml_active_ob.data.users > 1:
            bpy.ops.object.ml_modifier_apply_multi_user_data_dialog('INVOKE_DEFAULT',
                                                                    op_name=self.bl_idname)
            return {'CANCELLED'}

        return self.execute(context)

    def apply_modifier(self, context, ml_active_object, init_mode_is_editmode):
        # Make applying modifiers possible when an object is pinned
        
        ### Draise - removed for Blender 4.0.0 compatibility

        #override = context.copy()
        #override['object'] = ml_active_object
        
        active_mod_index = ml_active_object.ml_modifier_active_index
        mod = ml_active_object.modifiers[active_mod_index]
        mod_type = mod.type
        mod_name = mod.name

        try:
            if self.apply_as == 'DATA':
                with context.temp_override(id=ml_active_object): ### Draise - added "with" for Blender 4.0.0 compatibility
                    bpy.ops.object.modifier_apply('INVOKE_DEFAULT', modifier=mod_name)
            elif self.apply_as == 'SHAPE':
                    with context.temp_override(id=ml_active_object): 
                        bpy.ops.object.modifier_apply_as_shapekey(
                            'INVOKE_DEFAULT', modifier=mod_name,
                            keep_modifier=self.keep_modifier_when_applying_as_shapekey)

            if ml_active_object.type in {'CURVE', 'SURFACE'}:
                self.curve_modifier_apply_report(mod_type)

            return True

        except RuntimeError as rte:
            message = str(rte).replace("Error: ", "")
            message = message[:-1]
            self.report(type={'ERROR'}, message=message)

            if self.multi_user_data_apply_method != 'NONE':
                self.linked_object_data_changer.reassign_old_data_to_active_instance()

            if init_mode_is_editmode:
                bpy.ops.object.editmode_toggle()

            return False

    def remove_modifier_from_instances(self, data_name, modifier_name, modifier_type):
        obs_with_same_data = [ob for ob in bpy.data.objects
                              if ob.data and ob.data.name == data_name]

        for ob in obs_with_same_data:
            mod = ob.modifiers.get(modifier_name)
            if mod and mod.type == modifier_type:
                ob.modifiers.remove(mod)

    def curve_modifier_apply_report(self, modifier_type):
        curve_deform_mods = [mod[2] for mod in CURVE_SURFACE_TEXT_DEFORM_NAMES_ICONS_TYPES]
        if modifier_type in curve_deform_mods:
            self.report({'INFO'}, "应用修改器仅更改控制点, 而不影响细分/倒角点")

    def ensure_correct_mode_after_applying_lattice(self, context):
        # When using lattice_toggle_editmode(_prop_editor)
        # operator, the mode the user was in before that is
        # stored inside that module. That can also be utilised
        # here.
        if context.area.type == 'PROPERTIES':
            if lattice_toggle_editmode_prop_editor.init_mode == 'EDIT_MESH':
                bpy.ops.object.editmode_toggle()
        elif lattice_toggle_editmode.init_mode == 'EDIT_MESH':
            bpy.ops.object.editmode_toggle()

    def delete_gizmo_and_vertex_group(self, context, ml_active_object, modifier_type, gizmo_object,
                                      vertex_group):
        delete_gizmo_object(self, gizmo_object)
        context.view_layer.objects.active = ml_active_object
        if modifier_type == 'LATTICE':
            delete_ml_vertex_group(ml_active_object, vertex_group)


class OBJECT_OT_ml_modifier_apply(Operator, ApplyModifier):
    bl_idname = "object.ml_modifier_apply"
    bl_label = "应用修改器"
    bl_description = ("应用修改器并把它从堆栈中移除。\n\n按住 Shift 同时删除它的控制物体（如果有）")

    apply_as = 'DATA'


class OBJECT_OT_ml_modifier_apply_as_shapekey(Operator, ApplyModifier):
    bl_idname = "object.ml_modifier_apply_as_shapekey"
    bl_label = "应用修改器为形态键"
    bl_description = ("把修改器应用为形态键并从堆栈中移除。\n\n按住 Shift 同时删除它的控制物体（如果有）")

    apply_as = 'SHAPE'


class OBJECT_OT_ml_modifier_save_as_shapekey(Operator, ApplyModifier):
    bl_idname = "object.ml_modifier_save_as_shapekey"
    bl_label = "保存修改器为形态键"
    bl_description = "把修改器应用为新的形态键，并保留在堆栈中"

    apply_as = 'SHAPE'
    keep_modifier_when_applying_as_shapekey = True
