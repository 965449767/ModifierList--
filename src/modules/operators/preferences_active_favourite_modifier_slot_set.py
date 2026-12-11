import bpy
from bpy.props import *
from bpy.types import Operator


class UI_OT_ml_active_favourite_modifier_slot_set(Operator):
    bl_idname = "ui.ml_active_favourite_modifier_slot_set"
    bl_label = "设置活动收藏修改器槽位"
    bl_description = "设置活动收藏修改器槽位"
    bl_options = {'INTERNAL'}

    index: IntProperty()

    def execute(self, context):
        context.window_manager.modifier_list.active_favourite_modifier_slot_index = self.index

        return {'FINISHED'}
