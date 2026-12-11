import bpy
from bpy.props import *
from bpy.types import Operator

from ..utils import get_ml_active_object, is_modifier_local

target = None
source_object_name = ""
modifier_name = ""

class OBJECT_OT_ml_modifier_copy(Operator):
    bl_idname = "object.ml_modifier_copy"
    bl_label = "复制修改器"
    bl_description = "在队列中的相同位置上复制修改器"
    bl_options = {'REGISTER', 'INTERNAL', 'UNDO'}

    copy: bpy.props.BoolProperty(default=False, options={'SKIP_SAVE'})  # type: ignore
    past: bpy.props.BoolProperty(default=False, options={'SKIP_SAVE'})  # type: ignore

    @classmethod
    def poll(cls, context):
        ob = get_ml_active_object()

        if not ob:
            return False

        if ob.override_library:
            return True
        
        if ob.modifiers:
            mod = ob.modifiers[ob.ml_modifier_active_index]
            return is_modifier_local(ob, mod)
        else:
            return True
     
    def execute(self, context):
        global target, modifier_name, source_object_name

        if not self.past:
            ob = get_ml_active_object()
            mod = ob.modifiers[ob.ml_modifier_active_index]

        if self.past or self.copy:
            if context.space_data.context == 'MODIFIER':
                if self.past:
                    if source_object_name and modifier_name:
                        source = bpy.data.objects.get(source_object_name)

                        if source == context.active_object:
                            bpy.ops.object.modifier_copy(modifier=modifier_name)

                        if source:
                            target = context.selected_objects

                            try:
                                with bpy.context.temp_override(object=source, selected_objects=(target)):
                                    bpy.ops.object.modifier_copy_to_selected(modifier=modifier_name)
                                self.report({'INFO'}, "已粘贴修改器：" + str(modifier_name))
                            except:
                                pass
                                self.report({'WARNING'}, "粘贴失败：修改器 " + str(modifier_name) + " - 物体：" + str(source_object_name) + " 不存在或已更改名称")
                                return {'CANCELLED'}
                            return {'FINISHED'}
                        else:
                            self.report({'WARNING'}, "粘贴失败：修改器 " + str(modifier_name) + " - 物体：" + str(source_object_name) + " 不存在或已更改名称")
                            return {'CANCELLED'}
                    else:
                        self.report({'WARNING'}, "剪贴板中没有修改器")
                        return {'CANCELLED'}

                elif self.copy:
                    modifier_name = mod.name
                    source_object_name = ob.name
                    self.report({'INFO'}, "已复制修改器：" + str(mod.name))
                    return {'FINISHED'}
            else:
                print("Copy/Past Modifiers, not in Modifier Tab - CANCELLED")
                return {'PASS_THROUGH'}
                    
        # Make copying modifiers possible when an object is pinned
        
        ### Draise - removed for Blender 4.0.0 compatibility

        #override = context.copy()
        #override['object'] = ob

        with context.temp_override(id=ob): ### Draise - added "with" for Blender 4.0.0 compatibility
            bpy.ops.object.modifier_copy('INVOKE_DEFAULT', modifier=mod.name)
        return {'FINISHED'}
