import bpy
from bpy.props import *
from bpy.types import Operator
from ..utils import force_show_object

class OBJECT_OT_ml_toggle_visibility_on_view_layer(Operator):
    bl_idname = "object.ml_toggle_visibility_on_view_layer"
    bl_label = "切换可见性"
    bl_description = "在活动视图图层中显示/隐藏该物体"
    bl_options = {'REGISTER', 'UNDO', 'INTERNAL'}

    object_name: StringProperty(options={'HIDDEN'})

    def execute(self, context):
        ob = bpy.data.objects[self.object_name]
        hide = ob.hide_get()
        if hide:
            force_show_object(ob, select=False)
        else:
            ob.hide_set(True)

        return {'FINISHED'}
