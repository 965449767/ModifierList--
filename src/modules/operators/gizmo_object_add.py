from bpy.props import *
from bpy.types import Operator

from ..utils import assign_gizmo_object_to_modifier


class OBJECT_OT_ml_gizmo_object_add(Operator):
    bl_idname = "object.ml_gizmo_object_add"
    bl_label = "添加控制物体"
    bl_description = ("给修改器添加控制物体。\n\n放置位置：\nShift：3D 光标。\nCtrl：世界原点。\n如果处于编辑模式且有选中内容：选中元素的平均位置。\n否则：活动物体的原点")
    bl_options = {'REGISTER', 'INTERNAL', 'UNDO'}

    modifier: StringProperty()
    placement: EnumProperty(default='NONE', items=(
        ('NONE', "无", ''),
        ('CURSOR', "3D 游标", ''),
        ('WORLD_ORIGIN', "世界原点", ''),
        ('OBJECT', "物体原点", ''),
    ),
    options={'HIDDEN', 'SKIP_SAVE'})
    individual: BoolProperty(default=False, options={'SKIP_SAVE'})

    def execute(self, context):
        self.placement = "OBJECT" if self.placement == 'NONE' else self.placement
        assign_gizmo_object_to_modifier(self, context, self.modifier, placement=self.placement)

        return {'FINISHED'}

    def invoke(self, context, event):
        if self.placement == 'NONE':
            if event.shift:
                self.placement = 'CURSOR'
            elif event.ctrl:
                self.placement = 'WORLD_ORIGIN'
            # elif event.alt:
            #     self.individual = True
            else:
                self.placement = 'OBJECT'

        return self.execute(context)
